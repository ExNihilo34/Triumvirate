# External review (Gemini) of Triumvirate v1.1 and what was done about it

**Source.** A read-only audit written by Gemini from a zip of the installed `C:\AI Agent\Triumvirate` folder (the owner's copy, 2026-10-25 evening). The zip was truncated part-way through the package's bytecode cache, so the reviewer never saw `tests/`, `config/`, `benchmarks/`, `providers/`, `prompts/` or `sandbox_guard/` and said so. Every claim below was checked against the code before anything was changed. Each fix has a test in `tests/test_external_review_fixes.py`, named after the finding.

**Result.** 15 findings were real and are fixed; 3 were artifacts of the zip, not defects; 1 is the documented design limit. A second independent reader then checked the fixes (section 4) and four of its notes were taken as well. Suite: 143 tests pass (126 before). Version 1.1.1.

## 1. Findings that were real, and the fix

| Id | What the reviewer found | Confirmed? | Fix | Test |
|---|---|---|---|---|
| CORR-2 (blocker) | In `_try_oracle_fix` the guard `if path not in wrong and path not in files` let the test author overwrite a locked test even when its own verdict was "the code is wrong, the test is right"; and a rewrite was locked without checking it parsed or still contained tests | **Yes** | Guard is now `not in wrong or not in files` (only a file judged `test_wrong` may change); a rewrite with no tests or a syntax error is rejected and logged | `test_corr2_oracle_cannot_rewrite_a_locked_test_it_judged_correct`, `test_corr2_oracle_rejects_an_empty_or_broken_rewrite` |
| CORR-3 (major) | Locked tests written as methods of a `class Test…:` were never matched against the junit report (`classname` ends in the class name), so every class-based locked test counted as "did not run" and blocked the build | **Yes** | junit matching rewritten: test-class components are stripped from `classname`, modules are compared by path (as far back as both are known), one helper (`is_locked_nodeid`) is used by the gate, the failure filter and the oracle | `test_corr3_class_based_locked_tests_are_matched` |
| TEST-2 (two gaps) | A builder-written `tests/unit/test_agent.py::test_run` could stand in for a skipped `heldout/test_agent.py::test_run` (same file stem); a parametrised locked test with one skipped case still counted as run | **Yes** | Same rewrite: path-aware matching; any skipped instance of a locked test marks it as not run | `test_test2_module_stem_collision_and_partial_parametrised_skip_are_caught` |
| CORR-4 (major) | Stage 5 approved when the reviewer said `approved: true` even if the same answer listed a blocker/major finding | **Yes** | The gate is `not blocking and tests_ok`; a listed finding wins over the flag | `test_corr4_approved_flag_does_not_override_a_major_finding_and_owner_can_accept_it` |
| REQ-GAP-3 (minor) | Stage 5's escalation told the owner to "accept the risk in a note", but owner acceptances were only honoured in stage 3 | **Yes** | Stage 5 applies `accept <id>:` notes the same way; the escalation text names the form | same test (second half) |
| CORR-5 (major) | After round 1 of remediation, a new *minor* finding raised by the verifier in that very round was deferred without the remediator ever seeing it | **Yes** | Minors that remain (new or old) get one more round before being deferred; deferral happens only on the last round or when nothing is open | `test_corr5_new_minor_finding_is_shown_to_the_remediator_before_being_deferred` |
| CORR-6 (major) | `RoutingStats` charged the whole run's cost to every role, including roles never called, which would mislead `improve auto` | **Yes** | Each role's spend is summed from the run ledger and passed per role | `test_corr6_routing_stats_charge_each_role_its_own_spend`, `test_corr6_pipeline_passes_ledger_costs_per_role` |
| CORR-7 (major) | A bad entry in `memory/overrides.json` (wrong section, broken independence rule, damaged JSON) made `load_config` fail before any command ran, including the `improve rollback` that would fix it | **Yes** | Overrides that do not load are ignored with a one-line warning naming `improve rollback`; a damaged file is set aside as `.json.damaged` and rollback clears it | `test_corr7_bad_overrides_are_ignored_with_a_warning_and_rollback_works` |
| CORR-8 (minor) | `Council.spent += cost` from three threads without a lock | **Yes** | A lock around the addition (the budget object already had one) | — (two lines; covered by the conversation tests) |
| CORR-9 (minor) | `RunLock.acquire` checked `exists()` then wrote: two windows could both pass the check | **Yes** | Atomic `O_CREAT | O_EXCL` create; a stale lock (dead holder) is taken over | `test_corr9_stale_lock_is_taken_over_and_live_lock_refused` |
| REQ-GAP-1 (major) | A released agent's `setup_and_test.bat` ran pytest in the agent's own folder right next to its filled `.env`; the environment was scrubbed, but a `.env` loader in the code would read the file | **Yes** | The script parks `.env` as `.env.parked` and leaves an empty `.env` while the tests run, restores it afterwards, and repairs a parked file at the start of the next run if a window was closed early | `test_reqgap1_released_setup_script_parks_the_env_file_during_tests` |
| REQ-GAP-2 / SEC-1 (major) | When an existing agent is attached for an upgrade, its baseline ("champion") tests ran with the network guard off, without a sentinel `.env`, and its hidden checks were run from the owner's live folder | **Yes** | The baseline sandbox gets the run's guard mode, a sentinel `.env`, and a copy of the hidden checks inside the run folder | `test_seq1_champion_baseline_runs_under_the_guard_with_a_sentinel_env` |
| SEC-2 (major) | Prompts, tracebacks and code excerpts sent to the vendors were scrubbed with 3 key shapes, while attachments were scrubbed with 8 (Slack/GitHub tokens, Discord/Slack webhooks, `password=…`) | **Yes** | One redaction set: the router now applies the attachment reader's patterns too | `test_sec2_router_redaction_covers_webhooks_tokens_and_passwords` |
| MAINT-2 | A multi-part search/replace edit where one part failed still wrote the half-applied file | **Yes** | All or nothing: a file with any failed part is left untouched and the error says so | `test_maint2_failed_edit_pair_leaves_the_file_untouched` |
| MAINT-3 | The fallback list of files shown to the debugger left out `tests/unit/` | **Yes** | Unit tests included | `test_maint3_unit_tests_are_in_the_fallback_file_list` |
| MAINT-4 | `memory/` JSON files (lessons, routing stats, overrides, calibration) were written in place, not atomically | **Yes** | One `atomic_write_text` helper (temp file + replace) used by all four | `test_maint4_memory_files_are_written_atomically` |

## 2. Findings that were not defects

| Id | Claim | Finding |
|---|---|---|
| CORR-1 (blocker) | `setup_triumvirate.bat` has unclosed parentheses; `pyproject.toml` has an unclosed `dependencies = [` | **False.** Both files are well-formed (`tomllib` parses the file; the batch script's parentheses balance). The reviewer's copy was a truncated dump. A test now asserts both. |
| SEC-3 (major) | The archive contains a `.env` file that would overwrite the user's keys on extraction | **Not a distribution defect.** The shipped tree has no `.env` (`.env.example` only); the file in the zip was the owner's own, created by `setup_triumvirate.bat` on their PC. Lesson for the owner: never upload the installed folder with its `.env`; zip the candidate or exclude `.env`. |
| MAINT-1 | Compiled `__pycache__/*.cpython-315.pyc` files are shipped | **Not shipped.** They were created on the owner's PC when setup ran (which also tells us setup has been run, under Python 3.15). The installer never copies caches. |
| SEC-4 (architectural) | Code that spawns Python with `-S`/`-I` or a scrubbed environment bypasses the `sitecustomize` guard | **Known and documented** (User Guide §14, the guard's own docstring, the acknowledgement screen): an accident guard, not an OS boundary. No change. |

## 3. What this changes for the owner

- Nothing in the launch sequence: `setup_triumvirate.bat` → `demo_offline.bat` → `check_setup.bat` → `run_pilot.bat` is unchanged. Since setup has already been run once, run it again after this install so the new files are tested on the PC.
- A released agent's `setup_and_test.bat` now parks the agent's `.env` during its tests; if a window is closed mid-run, the next run puts it back (or rename `.env.parked` to `.env` by hand).
- If `improve auto` ever leaves a bad setting behind, Triumvirate starts anyway and tells you to run `improve rollback`.

## 4. Independent re-check

The fresh reviewer's step from RECONCILIATION §5 was repeated on this change set by a second reader who had not seen it (`council/REVIEW2_REPORT.md`): **PASS WITH NOTES**, 143/143 tests, mock build passes, all fifteen fixes confirmed hunk by hunk, the three not-a-defect verdicts confirmed independently, and 20 extra tests of the reviewer's own. Its notes, and what was done with each before install:

| Reviewer's note | Done |
|---|---|
| The `.env` parking left a trap: a window closed during the tests leaves an empty `.env` beside `.env.parked`; the next run's repair line did not fire, and if the owner had typed new keys into that `.env` they were truncated | The repair now handles all three states at start-up: no `.env` → restore the parked copy; an empty `.env` → replace it with the parked copy; an edited `.env` → keep it and save the parked copy as `.env.previous` with a message. Test updated. |
| The widened redaction also hit code (`self.token = settings.slack_bot_token_value` → `[REDACTED]`), which could corrupt a code excerpt sent to a model | The generic shape now matches only literal secrets: a quoted string, or a whole `NAME=value` line as in a `.env` file. Identifiers are left alone; the test includes the reviewer's examples. |
| Two windows could still both take over a stale lock (both read the dead pid, the second's unlink removed the first's new lock) | The run lock is now an operating-system lock held on an open handle (`fcntl.flock` / `msvcrt.locking`): the OS releases it when the process ends, so there is no stale-pid logic left to race. Test: eight processes racing a held lock, none wins; the lock is free the moment the holder dies. |
| Leftover minor findings consumed the remaining remediation rounds on the remediator's *escalation* model (Opus) | The escalation model is used in later rounds only when a serious finding or a failing check remains; minors use the normal model. |
| `__version__` still said 1.1.0 | Bumped to **1.1.1** (package, pyproject, guide). |
| Second-order race the reviewer kept as low-probability: an empty lock file between create and pid write was treated as stale | No longer applies (OS lock). |

Final suite after these: **143 passed** on Linux.
