# Independent review of the EXTERNAL_REVIEW_FIXES change set (v1.1 -> fixed tree)

Reviewer: independent (did not write the change). Everything below was verified by reading
`/home/claude/review2/changes.diff` (653 lines) against the `after` tree and by running code; nothing was taken
from the author's account on trust. Paths are under `/home/claude/review2/after/` unless stated.

## Verdict

**PASS WITH NOTES** - every one of the 15 fixes does what EXTERNAL_REVIEW_FIXES.md says on the normal build path
(143/143 tests, mock build ends in AGENT READY), but the generated `setup_and_test.bat` (REQ-GAP-1) has an abort
scenario the author did not test in which the start-of-run repair does not fire and a re-entered `.env` is
overwritten, and the widened redaction (SEC-2) now scrubs ordinary identifiers out of code excerpts sent to the
builder/debugger. Neither leaks a secret or breaks a build; both should be fixed before the next release.

## Suite and mock build

| Check | Command | Result |
|---|---|---|
| Full suite, `after` copy | `python3 -m pytest -p no:cacheprovider -o addopts= -q` | **143 passed** in 146.26 s (exit 0); expected 143 |
| Mock end-to-end build | `printf 'Build me a small word counting tool\n/done\nnone\ny\n' \| python3 -m triumvirate --mock --config config/triumvirate.toml` | exit 0; log line 160 `AGENT READY: WordCount v1.0.0`; `remediation round 1/2: 1 open finding(s)` -> `Remediation closed` -> `Final review approved.`; no `Warning:` lines; wrote `/home/claude/review2/WordCount`, `Guides`, `Triumvirate_runs` as expected |
| Reviewer's extra tests (`/home/claude/review2/extra_tests/`) | `python3 -m pytest -p no:cacheprovider -o addopts= -q extra_tests --rootdir=extra_tests` | 20 tests: **17 passed, 3 failed**; all three failures are defects/limits in the fix, not in the tests (see below) |

## Hunk-by-hunk

| File (after) | Finding | Confirmed? / concern |
|---|---|---|
| `README.md:100` | docs | Confirmed: count updated to 143. Note: `triumvirate/__init__.py:3` still says `1.1.0` although behaviour changed; consider 1.1.1 so the installed copy can be told apart from the audited one. |
| `Triumvirate_User_Guide.txt:729-759` | docs | Confirmed; matches the code. The sentence "puts it back ... if a window is closed mid-run" is only true in the narrow case shown below (REQ-GAP-1). |
| `tests/test_external_review_fixes.py` (new) | all | 17 tests, one per finding. They pass. Gaps: REQ-GAP-1 test checks line order only; CORR-9 test does not exercise concurrent takeover; CORR-3 test does not run a held-out file by absolute path (the shape that pytest reports differently, see below). |
| `triumvirate/calibration.py:8,32`, `lessons.py:10,29`, `improve.py:10,57,132` | MAINT-4 | Confirmed: all four memory files go through `atomic_write_text`. |
| `triumvirate/workspace.py:23-29` | MAINT-4 | Confirmed: temp file + `Path.replace` (atomic on POSIX; `MoveFileEx(REPLACE_EXISTING)` on Windows). Fixed temp name `<file>.tmp` means two windows writing the same memory file at once can collide on Windows (`PermissionError`), but the in-place write had the same exposure; not a regression. |
| `triumvirate/workspace.py:154-158` | MAINT-2 | Confirmed: a file with any failed SEARCH part is left untouched and the error names it. Per file, not per batch (other files in the same answer still apply) - verified by my test; that is the sensible scope. |
| `triumvirate/cli.py:91-92` | CORR-7 | Confirmed: `cfg.warnings` printed once after load. |
| `triumvirate/config.py:52,147-187` | CORR-7 | Confirmed. `_finish` runs inside the try so a validation failure caused by an override is caught; `raw` is reset to the deep-copied base and `_finish` is called again, so a partially filled role table cannot survive. Catches `json.JSONDecodeError, ConfigError, OSError, AttributeError, TypeError`; I verified `active` as a string, a number, and a top-level list all fall back with a warning. A bad `--override` on the command line still raises (correct: that is the owner's own typo). |
| `triumvirate/improve.py:92-108,119-122` | CORR-7 | Confirmed: unreadable `overrides.json` is renamed `overrides.json.damaged` and `rollback` on an empty set saves a clean file. On Windows the rename fails if a `.damaged` file already exists; it is swallowed and `_save` still overwrites the bad file, so rollback works either way. |
| `triumvirate/improve.py:27-43` | CORR-6 | Confirmed: per-role spend from `cost_by_role`; whole-run `cost` kept in `runs[]`. |
| `triumvirate/pipeline.py:1394-1404` | CORR-6 | Confirmed: per-role sums from `router.ledger.calls()`. Roles outside the five tracked ones (planner, acceptance author, verifier, lesson distiller) are simply not charged anywhere, which is what `improve auto` wants. |
| `triumvirate/council.py:7,99,117-118` | CORR-8 | Confirmed; two-line lock. |
| `triumvirate/pipeline.py:122-142` (`RunLock.acquire`) | CORR-9 | **Confirmed for the reported race** (fresh lock: `O_CREAT\|O_EXCL` is atomic on POSIX and on Windows, where `os.open` maps `O_EXCL` to `CREATE_NEW` and raises `FileExistsError`). My 8-process races on a fresh and on a stale lock each produced exactly one holder. **Concern (secondary race, both OSes):** the stale-takeover path is read-then-unlink. If two windows both read the stale pid before either unlinks, the second one's `unlink()` (line 134) removes the lock the first has *just created* and both acquire. My test `test_stale_takeover_can_unlink_a_lock_another_window_just_created` replays that interleaving deterministically and gets two holders. On Windows the unlink fails only while the first window still has the fd open, i.e. for microseconds (line 138-139 closes it). Also `holder()` returns 0 for an empty file (line 118), so the instant between create and pid-write is itself a takeover window on POSIX. Needs two windows started within milliseconds *and* a stale `.lock`; low probability, but it is exactly the scenario the finding was about. Suggested fix: hold an OS lock on the file (`msvcrt.locking` / `fcntl.flock`) for the life of the run, or at least re-read the pid immediately before `unlink` and refuse if it changed or is non-empty. |
| `triumvirate/pipeline.py:445-446` | MAINT-3 | Confirmed: `tests/unit/*.py` in the fallback list. |
| `triumvirate/pipeline.py:683-713` (`_measure_champion`) | REQ-GAP-2 / SEC-1 | Confirmed: sentinel `.env` written into `run/base`, baseline sandbox created with `network=self.sandbox.network`, hidden checks copied to `run/base/evals/heldout` and run from there. `write_sentinel_env` overwrites a copied live `.env` (author's test asserts no `real` left); verified by reading the test and the helper. |
| `triumvirate/pipeline.py:992-1000` (remediation loop) | CORR-5 | **Confirmed, with a cost note.** Normal path unchanged: plain mock build still takes one round (my test). When minors remain and `r < rounds-1` the loop continues instead of deferring. Only blocker/major/minor reach `still_open` (suggestions are filtered at 868 and 988), so a suggestion cannot trigger a spare round. Consequence the author did not mention: previously a run with leftover minors cost one remediation round; now it costs `review_rounds` rounds, and round 2+ calls the remediator with `escalate=r > 0` (line 949), i.e. the escalation model (`claude-opus-5-5` instead of `claude-sonnet-5-5` in the shipped config) just for minors. My test `test_a_minor_that_keeps_being_raised_uses_every_round_and_the_escalation_model` shows 2 rounds and the escalation model on the second. Consider `escalate=bool(blocking)` or deferring minors unless at least one is new this round. |
| `triumvirate/pipeline.py:1026-1030` (`_locked_failures`) | CORR-3 | Confirmed: single helper. A unit test that shares a function name with a locked test is no longer treated as locked. |
| `triumvirate/pipeline.py:1043-1051,1066-1074` (`_try_oracle_fix`) | CORR-2 | Confirmed: guard is now `path not in wrong or path not in files` and a rewrite must parse (`list_test_cases` returns a `(syntax error ...)` entry) and still contain `test_*` functions. `key = is_locked_nodeid(...)`; `None` is skipped instead of a `KeyError` that the old `stems[...]` lookup could raise. Pre-existing imprecision left in place: `wrong` is keyed by the verdict's path as written, so a verdict naming `tests/heldout/x.py` and a write naming `heldout/x.py` do not match (the write is then ignored, which is the safe direction). |
| `triumvirate/pipeline.py:1220-1256` (final review) | CORR-4 / REQ-GAP-3 | Confirmed: gate is `not blocking and tests_ok`; `approved: true` no longer overrides a listed blocker/major. Owner acceptances are applied at the top of the stage and `accepted` filters findings by normalised id; escalation sets `open_findings = blocking` so a resume with `accept <id>` finds them. The set includes stage-3 acceptances too (an id reused by the final reviewer would be filtered - unlikely with the `Z` prefix, but note it). My test confirms a guidance-only resume re-runs a bounded `rounds+1` reviewer loop and escalates again rather than looping. On the resume the reviewer must reuse the same id for the acceptance to match (ids come from the model, or `Z<r>-<n>` when absent) - inherent to the design. |
| `triumvirate/sandbox.py:422-497` (`_module_parts`, `_file_parts`, `_same_module`, `executed_locked`, `missing_required`, `is_locked_nodeid`) | CORR-3 / TEST-2 | **Confirmed.** My cases: nested classes (`...test_orders.TestOrders.TestInner` -> module), Windows other-drive classname (`D:.x.heldout.test_h.TestA` keeps `D:` because only *trailing* CamelCase parts are stripped), required file with `./` and `//` (normalised by `Path.parts`), held-out file by absolute path. Real pytest 9.1.1 run (my `test_real_pytest_heldout_outside_rootdir_...`): a held-out file given as an absolute initial path is reported with classname `test_hidden` / `test_hidden.TestHidden` (bare stem, *not* `..heldout.test_h` as the docstring at line 427 says); the code handles both because `_same_module` compares only as many trailing parts as both sides have. With that shape, a `tests/unit/test_hidden.py::test_h` (`tests.unit.test_hidden`) cannot stand in because its three known parts disagree, and a skipped parametrised case marks the test not run. Known limit (documented by my `test_dotted_directory_in_a_relative_nodeid_is_a_known_limitation`): a directory with a dot in a *relative* nodeid would desynchronise the split; it cannot arise with the run layout. Pytest's default `python_classes = Test*` means a lowercase-named test class is not collected, so the CamelCase heuristic is safe unless an agent reconfigures that. |
| `triumvirate/llm.py:38-55` (`redact_keys`) | SEC-2 | **Confirmed, with a precision regression.** No circular import: `attachments` -> `workspace` -> `protocol`, none of which import `llm`; the in-function import is simply unnecessary (could be top-level). Performance: all eight patterns are linear; 1.3 MB of prompt in well under 2 s (my test). The last attachment pattern `(api_key\|secret\|token\|password\|passwd\|bearer)\s*[=:]\s*['"]?([A-Za-z0-9_\-./+]{16,})` now runs on every system prompt, context, prompt and code excerpt. It turns `self.token = settings.slack_bot_token_value` into `self.token = [REDACTED]` and `TOKEN = load_token_from_dotenv()` into `TOKEN = [REDACTED]()` (my failing test `test_redaction_no_longer_mangles_plain_code_...`). A debugger shown that text can emit a SEARCH block that no longer matches (now rejected whole-file by MAINT-2) or write `[REDACTED]` back into the agent. Suggest excluding values that look like identifiers (contain `.`/`(` or no digit) from the generic pattern when scrubbing prompts, or keeping the generic `password=` rule for attachments only. |
| `triumvirate/guides.py:134-174` (`setup_bat`) | REQ-GAP-1 | **cmd.exe syntax is correct**: `if exist A if not exist B ren A B` (chained ifs, no else), `type nul > .env` (creates or truncates), `del .env`, parentheses balanced, `RESULT` survives `endlocal` via the `endlocal & set RESULT=%RESULT%` idiom. Normal run and no-`.env`-at-all run both end with the folder as it started (my test). **Defect in the abort handling:** the window is realistically closed (or Ctrl-C'd, "Terminate batch job? Y") *during pytest*, i.e. after line 159 `type nul > .env` has created the empty placeholder. The folder is then `{.env: empty, .env.parked: real}`. On the next run the repair at line 150 is guarded by `if not exist .env`, so it does nothing; line 158 `ren .env .env.parked` fails ("A duplicate file name exists") and prints an error; line 159 then **truncates whatever `.env` contains**; tests run; line 166-167 delete the placeholder and restore the parked file. So (a) the "repaired at the start of the next run" claim holds only for an abort in the microseconds between lines 158 and 159, and the agent runs key-less until the owner completes a full setup run (fail-safe, not a leak); and (b) if the owner has meanwhile re-entered keys into the empty `.env` (the natural reaction), those keys are destroyed and the older parked copy comes back - a silent rollback of rotated keys. Both shown by my failing tests in `test_setup_bat_scenarios.py` (cmd semantics simulated; cmd.exe is not available here). One-line hardening: make line 150 also handle an empty placeholder (`for %%A in (.env) do if %%~zA==0 del .env` before the existing repair), and make line 159 `if not exist .env type nul > .env` so a failed `ren` can never be followed by a truncation. |

## Your extra tests

Location: `/home/claude/review2/extra_tests/` (conftest adds `after/` to `sys.path`; nothing written into the tree).

| Test | What it checks | Result |
|---|---|---|
| `test_junit_matching_extra.py::test_module_parts_strips_only_trailing_camelcase_components` | nested classes, drive letter, `..` components, bare stem | pass |
| `::test_file_parts_normalises_dot_slash_and_drive_letters` | `./`, `//`, absolute, `D:/` required paths | pass |
| `::test_heldout_by_absolute_path_matches_but_unit_file_with_same_stem_does_not` | pytest-9 bare-stem classname vs `tests.unit.*` and `tests.*` twins; nested class in held-out; other-drive nodeid | pass |
| `::test_a_module_whose_stem_looks_like_a_class_is_not_stripped` | CamelCase directories kept; lowercase class not stripped | pass |
| `::test_dotted_directory_in_a_relative_nodeid_is_a_known_limitation` | documents the split-on-dot limit | pass (documents current behaviour) |
| `::test_real_pytest_heldout_outside_rootdir_with_nested_classes_and_param_skip` | real `Sandbox.run_pytest`: held-out dir outside rootdir by absolute path, class-based skipped hidden test, passing unit twin, half-skipped parametrised acceptance test -> both reported missing, `ok` false | pass |
| `test_lock_config_redaction_extra.py::test_eight_processes_racing_for_a_fresh_lock_yield_exactly_one_holder` | 8 real processes | pass (1 holder) |
| `::test_eight_processes_racing_for_a_stale_lock_yield_exactly_one_holder` | 8 real processes, stale pid present | pass (1 holder) |
| `::test_stale_takeover_can_unlink_a_lock_another_window_just_created` | deterministic replay of read-stale / unlink-after-create | pass = **race reproduced** (two holders); concern, see CORR-9 row |
| `::test_an_empty_lock_file_is_treated_as_stale` | empty `.lock` is taken over | pass = documents the create-to-write window |
| `::test_good_overrides_apply_and_cli_overrides_still_apply_when_memory_overrides_are_bad` | valid override applied silently; bad set dropped whole; CLI override survives; odd JSON shapes; bad CLI override still raises | pass |
| `::test_redaction_no_longer_mangles_plain_code_sent_to_the_builder_or_debugger` | plain credential-handling code survives `redact_keys` | **FAIL** - defect/trade-off in the fix (SEC-2 row); test is correct |
| `::test_redaction_is_linear_on_a_large_prompt` | 1.3 MB prompt under 2 s | pass |
| `::test_all_or_nothing_is_per_file_not_per_batch` | MAINT-2 scope | pass |
| `test_pipeline_loops_extra.py::test_plain_mock_build_still_takes_one_remediation_round` | normal path: 1 remediator + 1 verifier call | pass (first version of this test wrongly assumed no final-reviewer call; that was my error, corrected) |
| `::test_a_minor_that_keeps_being_raised_uses_every_round_and_the_escalation_model` | CORR-5 cost: 2 rounds, round-2 remediator on escalation model | pass = **cost note confirmed** |
| `::test_final_review_escalation_records_open_findings_and_a_guidance_resume_does_not_loop_forever` | CORR-4: `rounds+1` reviewer calls, `open_findings` set, guidance-only resume escalates again | pass |
| `test_setup_bat_scenarios.py::test_normal_run_parks_and_restores_and_no_env_at_all_leaves_nothing_behind` | REQ-GAP-1 happy paths | pass |
| `::test_window_closed_during_tests_is_repaired_at_the_start_of_the_next_run` | the documented repair claim | **FAIL** - defect in the fix (repair guarded by `if not exist .env`); test is correct |
| `::test_refilled_env_after_an_aborted_run_is_not_destroyed` | re-entered keys survive the next run | **FAIL** - defect in the fix (`type nul > .env` after a failed `ren`); test is correct |

## Not-a-defect verdicts (EXTERNAL_REVIEW_FIXES.md section 2)

| Id | My check | Verdict |
|---|---|---|
| CORR-1 | `tomllib.loads(pyproject.toml)` parses; `dependencies = ['anthropic>=0.70', 'openai>=2.0', 'google-genai>=1.50', 'pytest>=8.0']`. `setup_triumvirate.bat`: 13 `(` / 13 `)`, running depth never negative, final depth 0 (ignoring REM/echo lines). | **Agree: not a defect.** |
| SEC-3 | `find after -name .env` -> none; `.env.example` present (787 bytes); `.gitignore` lists `.env`. | **Agree: nothing shipped.** The owner-side lesson stands. |
| MAINT-1 | The `before` tree (never executed by me) has 0 `.pyc`. The `after` tree had 0 at snapshot time (19:08:04); the 49 `.pyc` now present are all timestamped 19:08-19:11 today, i.e. produced by my own suite and mock runs (`cpython-313-pytest-9.1.1`). The diff itself was produced with `-x __pycache__`. | **Agree: not shipped by this tree.** I could not inspect the step that copies the tree to `C:\AI Agent\Triumvirate` (not in scope); whoever performs it should exclude `__pycache__`, as the claim "the installer never copies caches" is about that step. |
| SEC-4 | Not re-checked (design limit, documented); out of scope for a change-set review. | - |

## Anything that should block install

Nothing blocks. The fixes are correct on the normal path, nothing calls a real API, no secret leaks were found,
and the suite and mock build are green. Before (or soon after) install, in priority order:

1. `triumvirate/guides.py:150,159` - harden the park/restore so a failed `ren` is never followed by `type nul > .env`,
   and make the start-of-run repair fire when `.env` is the empty placeholder. Until then, tell the owner: if a
   setup window was closed during the tests, rename `.env.parked` back to `.env` by hand *before* editing `.env`.
   (Section 3 of EXTERNAL_REVIEW_FIXES.md already says this, which is why this is a note and not a FAIL.)
2. `triumvirate/attachments.py:49` / `llm.py:51` - stop the generic `token=`/`api_key=` pattern from scrubbing code
   identifiers in prompts; otherwise expect occasional rejected debugger edits or `[REDACTED]` written into agents.
3. `triumvirate/pipeline.py:949` - do not use the escalation model for a remediation round opened only for minors.
4. `triumvirate/pipeline.py:130-137` - close the stale-lock takeover race (re-read before unlink, or an OS file lock).
5. `triumvirate/sandbox.py:427` - fix the docstring (`test_h`, not `..heldout.test_h`, under pytest 8/9) and bump
   `__version__` so the audited and the fixed installs can be told apart.
