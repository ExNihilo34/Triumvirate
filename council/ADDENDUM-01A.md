# ADDENDUM 01A: corrections to DOSSIER 01

**Wins over DOSSIER-01-triumvirate-v1-0-before-its-first-paid-b.md and earlier addenda where they conflict.** Corrections and
measurements only. No member's position, vote or reasoning appears here.

Items are numbered on from the previous addendum so every correction has one stable number. Each item names who found it
(the verifier, or a seat) and which dossier question or option it affects. Every reproduced defect below was re-checked by the persona-free verifier (pass 2, VERIFICATION.md rows V38-V87) against the
code, by repeating the reproduction in a scratch copy, or against the vendors' own pages; none was contradicted.

## 1. OpenAI prices in F8 and in the configuration are stale (third-party source)

- **The dossier said:** GPT-5.6 Sol $5/$30, Terra $2.50/$15, Luna $1/$6 per 1M tokens (input/output), from a third-party article;
  the same numbers are in `config/triumvirate.toml` lines 194-210 and in the User Guide.
- **Correct:** OpenAI's own model pages, read 2026-10-25: **gpt-5.6-sol $4.00 input / $0.40 cached / $20.00 output**, with
  "promotional pricing available at least through November 21, 2026" (the price after that date is not stated anywhere reached);
  **gpt-5.6-terra $2.00 / $0.20 / $12.00**; **gpt-5.6-luna $0.20 / $0.02 / $1.20**. Cache writes cost 1.25x uncached input.
  The dossier's figures are the pre-2026-07-30 list prices. Direction of the error: Triumvirate over-prices every OpenAI role
  (Terra +25%, Luna 5x, Sol +25% in / +50% out), so estimates, the weekly-cap arithmetic (E3) and the recorded cost report
  (computed from configured prices, `pricing.py:49-56`) overstate OpenAI spend.
- **Also:** `gpt-5.6-terra` and `gpt-5.6-luna` do not appear on OpenAI's models catalogue or pricing page, which present the
  GPT-6 family (`gpt-6-astra`, `gpt-6.1-sol` $2/$0.10/$10, `gpt-6-luna` $0.10/$0.01/$0.50) as the flagship line; the October 2026
  deprecation notices name gpt-6 models as replacements. All three gpt-5.6 IDs still have first-party model pages labelled
  "Default" and are in the installed openai SDK 3.37.0 model list. Whether they resolve on the owner's account is untested.
- **Source:** developers.openai.com/api/docs/models/gpt-5.6-{sol,terra,luna}; developers.openai.com/api/docs/pricing;
  community.openai.com thread 1388484 (2026-07-30 price change). Anthropic and Google prices in F8 are confirmed exactly,
  including cache prices and the Gemini promotion end dates (2026-11-30 Argon, 2026-12-31 Flash).
- **Found by:** verifier (V17); also finance and maintainer seats independently.
- **Matters because:** F7/F8, E1, E3, question 4 (are the estimates fit to show), and the first paid call of every build.

## 2. F7's independence rule covers six named pairs, not every checker

- **The dossier said:** "Config refuses setups where a checker shares a vendor with the author it checks."
- **Correct:** `INDEPENDENCE_RULES` (`config.py:16-23`) lists six pairs: builder/reviewer, builder/resolution_verifier,
  remediator/resolution_verifier, builder/acceptance_author, debugger/final_reviewer, builder/debugger. Not covered:
  coverage_checker vs acceptance_author, spec_checker vs spec_writer, feasibility_checker, resolution_verifier vs debugger,
  the three council members. The shipped defaults satisfy all six; a config change such as `coverage_checker.provider = "openai"`
  is accepted without error.
- **Source:** `config.py:16-23, 177-196`.
- **Found by:** verifier (V14).
- **Matters because:** question 2 (which changes), and any future model-ID change (item 1).

## 3. F12: the environment is stripped, the files are not; generated code can read the owner's `.env`

- **The dossier said:** generated code runs "with an environment stripped of variables whose names match KEY/TOKEN/...";
  "no network or filesystem isolation".
- **Correct, two parts.** (a) The mechanism is stronger than described: `sandbox.clean_env` (`sandbox.py:23-44`) passes only an
  allow-list of about 30 system variables and then drops any of those matching the secret pattern. (b) The protection does not
  extend to files: the sandbox working directory is `<Triumvirate>/runs/<run>/workspace` (`config.py:69`, `pipeline.py:123`),
  three levels below `<Triumvirate>/.env`, which holds all three vendor keys (`runtime.py:29`). A test file run through the real
  `Sandbox` class read `../../../.env` directly, and python-dotenv's default `load_dotenv()` (which the builder is told to use,
  `pipeline.py` CONVENTIONS line 48) walked up the folder tree and loaded the key into the generated code's environment while the
  environment variable itself was stripped. Reproduced independently by three seats with canary values and repeated by the
  verifier through the real `Sandbox` class (python-dotenv 1.2.3; 3 of 3 canary tests). The folder depth quoted by seats
  (2, 3 or 4 levels) differs only by the starting directory; the layout is the same.
- **Also:** `Triumvirate_User_Guide.txt` lines 395-396 and the `sandbox.py` module docstring tell the owner the keys "are never
  sent to the generated code: every test and backtest runs with keys removed". The second half of that sentence is not true in
  effect.
- **Source:** `sandbox.py`, `config.py`, `pipeline.py:48,123`; reproductions in the security, architect and maintainer reports.
- **Found by:** security, architect and maintainer seats (independently); confirmed by the verifier (V38-V40).
- **Matters because:** question 3 (risks the owner must accept), success measure "no leaked secrets", options A and D.

## 4. F12: "system site packages visible" means the base interpreter's packages, not Triumvirate's `.venv`

- **The dossier said:** agents with dependencies get a venv "(system site packages visible)".
- **Correct:** `Sandbox.ensure_env` creates the agent venv with `system_site_packages=True` (`sandbox.py:141`); the config comment
  (`triumvirate.toml:222`) says this "lets generated agents reuse Triumvirate's pytest". But `setup_triumvirate.bat` installs
  pytest only into Triumvirate's `.venv`, and `start_triumvirate.bat` runs from that `.venv`. A venv created from inside a venv
  points `home` at the base interpreter, so the "system" packages it sees are the base Python's, not `.venv`'s. Reproduced on
  Linux by three seats (a package installed only in the outer venv is not importable from the inner one). Whether the owner's
  base Windows Python has pytest is unknown (python.org installs do not include it), so "pytest missing on the owner's PC" is
  an estimate; the nested-venv behaviour itself is confirmed by experiment (verifier V41-V43: the inner venv's `pyvenv.cfg`
  points `home` at the base interpreter and a package installed only in the outer venv is not importable). This path (venv
  creation + `pip install`) is executed by no test and no mock run on any platform: `tests/test_sandbox.py` only asserts the
  no-dependency shortcut and the mock agent's `requirements.txt` is a comment.
- **Source:** `sandbox.py:123-152`, `setup_triumvirate.bat`, `start_triumvirate.bat`, `tests/test_sandbox.py:32`,
  `providers/mock.py:155`.
- **Found by:** qa-lead, architect, maintainer seats (independently); confirmed by the verifier.
- **Matters because:** options A and D (all three of the owner's real agents have dependencies), question 2.

## 5. F10 overstates what "unreadable output" does; the truncation signal is discarded

- **The dossier said:** on "unreadable output ... the run escalates".
- **Correct:** that holds for JSON answers (`extract_json` raises). File-protocol defects do not raise: blocks without `<<<END>>>`,
  header variants such as `<<<FILE: path>>>` or `<<< FILE path >>>`, and cut-off blocks are dropped and the stage continues
  (`protocol.py:85-147`; `_apply_tests` ignores `parsed.incomplete`). `Completion.truncated` is computed by all three adapters
  (`anthropic_provider.py:59`, `openai_provider.py:57-60`, `gemini_provider.py:54-59`) and read nowhere in `pipeline.py`,
  `council.py` or `llm.py` (only cached). A reviewer answer that is a bare JSON array (or an aside object before the real one) is
  recorded as zero findings and the run proceeds to verification (`pipeline.py:646-654`). A plain `resume <run>` (no `--note`)
  after an unreadable-response escalation replays the cached answer: 0 new model calls, identical re-escalation
  (`llm.py:58`, `cli.py:228`).
- **Source:** the cited lines; offline reproductions in the llm-eng and qa-lead reports.
- **Found by:** llm-eng, qa-lead, architect, maintainer seats; confirmed by the verifier (grep, and the bare-array and
  plain-resume cases reproduced: 8 calls before and after a plain resume; 14 and a release with `--note`).
- **Matters because:** E2, options A and D, question 2.

## 6. New fact: the test gate does not check that the locked tests ran

- **The dossier did not say:** `TestResult.ok` (`sandbox.py:78-81`) is `total > 0 and failed == 0 and errors == 0`; skipped
  tests are ignored and nothing compares the tests that executed against the locked acceptance/held-out inventory. Consequences
  reproduced in mock mode with no change to Triumvirate's code: acceptance files whose names do not match `test_*.py` are locked
  but never collected ("3/3 passed", contract violated); tests marked skip pass the gate ("3/9 passed, 6 skipped",
  "Verification passed"); an acceptance-author output cut off inside the held-out block locks the contract with **0** hidden
  files (only acceptance files are required, `pipeline.py:386`); a builder-written `tests/conftest.py` (not under the locked
  prefix) with `collect_ignore_glob` removes the locked tests from collection. Acceptance tests are never collected or executed
  before they are locked (`compile()` and a URL regex only, `pipeline.py:384-394, 425-438`).
- **Also:** the escalation text "accept the risk in a note" (`pipeline.py:758`) has no code path behind it: `stage_remediate`
  exits only when no blocker/major finding remains and checks pass, so a wrong locked test re-escalates identically on
  `resume --note`.
- **Source:** cited lines; experiments A-D in the qa-lead report.
- **Found by:** qa-lead; confirmed by the verifier at sandbox level (skipped tests ok=True; `acceptance_x.py` never
  collected; a builder `conftest.py` with `collect_ignore_glob` hides the locked tests).
- **Matters because:** success measure (1), question 3, options A and D.

## 7. `doctor --ping` tests three cheap models, not the eight in use

- **The dossier said (§6):** whether the vendors accept every parameter sent is unknown; the guide offers `doctor --ping` as the
  readiness check.
- **Correct:** `cmd_doctor --ping` calls only `council_claude`, `council_gemini`, `council_openai` (Sonnet, Flash, Luna) with a
  200-token cap and prints "ok" for any non-exception (`cli.py:382-394`). Opus, Argon, Terra, Sol and Haiku, and the `effort`,
  `thinking_level`, `prompt_cache_key` and `store=false` parameters, are never exercised before a build spends money on them.
- **Source:** `cli.py:382-394`.
- **Found by:** owner, qa-lead, llm-eng, finance, maintainer seats.
- **Matters because:** §6 unknowns, option D's definition, question 5.

## 8. New fact: a simulated run resumed with the printed command uses the real, paid providers

- **The dossier did not say:** escalation and interruption screens print `python -m triumvirate resume <run> --note "..."`
  without `--mock`; `state.json` records no mock flag (only `ledger.jsonl` does, per call); `cmd_resume` builds real providers
  unless `--mock` is given (`cli.py:215-236`). Demonstrated by the owner seat with placeholder keys (the request was rejected
  with HTTP 401; nothing was charged).
- **Source:** `cli.py:215-236`, `pipeline.py:199-220`.
- **Found by:** owner seat.
- **Matters because:** question 3 (surprise bills), option A.

## 9. New fact: two owner-facing commands run generated tests beside a live `.env`

- **The dossier did not say:** `triumvirate backtest <agent_dir>` runs the released agent's tests and backtest with the working
  directory set to the agent's own folder, where the owner's filled `.env` for that agent sits (`backtest.py:14-35`); the guide
  tells the owner to run it "any time" (`guides.py:242-243`). The released `setup_and_test.bat` runs pytest and the held-out
  suite in that folder with the owner's full environment and no sandbox (`guides.py:133-152`), labelled "safe to run again".
- **Source:** cited lines.
- **Found by:** security seat.
- **Matters because:** question 3, the trading-agent upgrade path.

## 10. E1 omits Claude's thinking tokens, and all three vendors count reasoning inside the output cap

- **The dossier said:** E1's method uses "fixed reasoning-token overheads per effort level".
- **Correct:** every Anthropic role has no `effort` in the config, so `estimate.py:13,68` adds zero reasoning overhead to every
  Claude line, and the Anthropic adapter sends no thinking or effort parameter (`anthropic_provider.py:42-47`). Anthropic's
  documentation (read 2026-10-25) says adaptive thinking is on by default on Opus/Sonnet/Haiku 5.5, cannot be disabled on Opus
  5.5, is controlled by `output_config.effort`, defaults to medium (Opus/Haiku) or high (Sonnet), is billed as output and counts
  toward `max_tokens`. OpenAI's `max_output_tokens` and Gemini's `max_output_tokens` likewise include reasoning/thought tokens.
  Re-running the estimator with its own overhead constants applied to the Claude roles raises WordCount from $0.91 to about
  $1.18 and the medium benchmark from $1.12 to about $1.44 (estimate; the constants are uncalibrated). Separately, the Anthropic
  pricing page notes that Claude 4.7-and-later tokenisers produce about 30% more tokens than earlier models for the same text,
  so the chars/4 rule (`pricing.py:62-64`) under-counts Claude input in both the estimator and the live budget projection.
  Model output limits were verified as safe for the configured caps: Opus 5.5 128K, Argon 65,536 default, GPT-5.6 128,000.
- **Source:** platform.claude.com/docs/en/build-with-claude/thinking, .../effort, .../pricing; developers.openai.com reasoning
  guide; ai.google.dev/gemini-api/docs/thinking; `estimate.py`, `anthropic_provider.py`. All confirmed by the verifier from the
  first-party pages, with one exception: whether Gemini's statement applies to the `generate_content` call Triumvirate uses (it
  is documented for the Interactions API) could not be reached and stays UNVERIFIED. The verifier also withdraws part of its own
  pass-1 wording in V33 ("no thinking parameter is sent" implied no thinking occurs; thinking is on by default and billed).
- **Found by:** llm-eng, maintainer, finance seats; confirmed by the verifier.
- **Matters because:** E1, E4, question 4.

## 11. E4 and the weekly caps: the bound holds per sequential call; parallel calls and new models are outside it

- **The dossier said:** overspend is bounded to roughly one call's output beyond the projection; the falsifier is a path
  bypassing `Router.call`.
- **Correct:** no bypass exists (`provider.complete` has one call site, `llm.py:64`). But `Budget.check` and `Budget.add` are
  separate critical sections with the API call between them (`usage.py:132-142`, `llm.py:54-71`), and the planning conversation
  calls three advisers and two spec checkers in parallel (`council.py:225, 338`): three parallel calls passed a budget sized for
  one (demonstrated offline; exposure today about $0.02 per turn because those roles have small caps). A model that has a
  `[pricing]` entry but no `[weekly_limits_usd]` line has no weekly cap and no validation error (`usage.py:106-108`,
  `config.py:185-187`). `improve auto` gives each benchmark build its own fresh $15 budget (8 builds by default, ceiling
  8 x $15, bounded in practice by the weekly caps, sum $77) and its confirmation shows the expected figure only
  (`improve.py:144, 164-177`, `cli.py:327-337`). `build --spec` does not apply `confirm_if_estimate_over` (the chat path does).
  A cached (free) response is still refused by the budget check because the check runs before the cache lookup
  (`llm.py:51-61`).
- **Source:** cited lines; finance and architect reproductions.
- **Found by:** finance, architect, maintainer seats.
- **Matters because:** question 4.

## 12. Option D as written would not exercise what the owner's real agents need

- **The dossier said:** D = "a tiny benchmark build under a low cap".
- **Correct:** both bundled benchmark specs (`benchmarks/wordcount.json`, `benchmarks/anomaly_flagger.json`) declare
  `dependencies: []` and `side_effect_tier: 0`. A build of either does not exercise the venv/pip path (item 4), dotenv (item 3),
  the dry-run and limit requirements (R-SAFE-3/4, `spec.py:142-147`) or a mocked external adapter, which all three of the owner's
  stated agents need. The dossier's Option A cost should read "$1-2 expected, up to the $15 run cap plus $1.50 conversation plus
  about one call's overshoot, uncalibrated".
- **Source:** the two benchmark files; `spec.py`.
- **Found by:** qa-lead, architect, security, maintainer, owner seats.
- **Matters because:** option D's definition, question 5.

## 13. F16: the mock total is labelled as real cost; smaller measurements

- **The dossier said:** the simulated build reported $0.08.
- **Correct:** $0.08 is conversation plus build; the build alone reports $0.06 (12 calls, the figure varies with injected
  lessons). The release report labels mock figures "(MOCK RUN - no real charges; figures show what a real run would cost)"
  (`report.py:104`); against the estimator's own $0.91 for the same spec that is about 15x low. Other measurements: F1 is
  5,574 lines over the 31 files the dossier names; the 5,521 two seats reported is the 30-file count without
  `triumvirate/prompts/__init__.py` (53 lines), so the two figures agree once the file set is stated. F3's suite took 45-101 s
  depending on the machine; the mock conversation plays the same scripted WordCount build whatever the owner types, and the
  banner does not say so; mock-run lessons and routing stats enter the real `memory/` files (weekly usage is kept separate,
  correctly). The verifier also notes that the reviewer prompt does tell the model which files were summarised rather than
  shown in full; `REVIEW.md` does not record it.
- **Source:** scratch runs by the verifier, finance, owner and maintainer seats; `report.py:104`; `memory/` after a mock run.
- **Found by:** verifier (V25), finance, owner, security, architect seats.
- **Matters because:** question 4; the owner's first impression of cost.

## 14. Smaller owner-facing facts missing from the dossier

- Six printed messages name a bare `triumvirate` command that `setup_triumvirate.bat` never installs (it installs
  `requirements.txt` only; `pyproject.toml`'s script entry is never installed). `--mock` must precede the subcommand; the README's
  "add --mock to any command" fails when it is placed last. The "Interrupted" message omits the run id. The pre-build weekly
  table shows "OVER LIMIT" and a run cap below the estimate but still asks y/n and spends stage 0 before stopping. Provider
  errors that are not transient (400, 401, 404) all receive the recommendation "check your internet connection and API keys".
  No estimate-versus-actual line exists at release or in `COST_REPORT.txt`; the estimate screen does not say it is uncalibrated.
  `setup_triumvirate.bat` prints "Setup finished" regardless of the test exit code, and with `-q -q` pytest prints no summary line.
  Upgrading an existing agent runs the old agent's tests and backtest on the PC as the "champion" baseline without asking.
  `side_effect_tier`, which decides the R-SAFE-5/6/7 requirements, is assigned by the spec-writer model and shown to the owner
  only as a line in the description (`council.py:266-287`, `spec.py:92-158`).
- **Source:** cited files; owner and security reports.
- **Found by:** owner and security seats.
- **Matters because:** question 3 (what the owner sees and does), success measure (4).

## 15. Smaller engineering facts missing from the dossier

- `subprocess.run(timeout=...)` kills only the direct child; a grandchild started by a test survives (reproduced on Linux);
  on Windows the stdlib then waits on the inherited pipes, so a leftover process turns the 600 s timeout into an indefinite hang
  (estimate from the installed stdlib source; not reproduced on Windows). Stage 3 keeps its workspace snapshot in memory, so a
  verifier failure followed by `resume` shows the verifier "(no changes)" (reproduced). A debug hypothesis is appended to
  `debug_log` only after the edit is applied, so a crash in that window loses the record. `Ledger.calls()` does not tolerate a
  truncated last line, so a process killed mid-write makes `resume` and `status` crash before anything runs. The planning
  conversation keeps `draft` and `statements` in memory until `/done` (no checkpoint). The coverage gate is advisory: an
  unreadable coverage reply degrades to `{}` and the stage proceeds after two attempts. Generated code runs in 11 separate pytest
  invocations per mock build (12 with a backtest). The reviewer prompt does not ask whether code or tests read outside the
  project or touch the network; files beyond `max_context_chars` are sent to the reviewer as signature summaries only, silently.
- **Source:** architect, security and llm-eng reports with line citations.
- **Found by:** architect, security, llm-eng seats.
- **Matters because:** question 2 (which changes, in what order).

## Disagreements recorded, not adjudicated

- **Whether pytest is importable from the owner's base Windows Python:** unknown to every seat. If it is, item 4 is a parity
  defect rather than a first-build blocker (architect); if it is not, every dependency-bearing build fails its first dev check
  (maintainer, qa-lead). A one-minute probe on the owner's PC settles it (architect report §5).
- **How often a real model's generated code would load `.env` via dotenv during tests:** security estimates about 1 build in 3
  for agents with an external service; maintainer calls the per-build probability low because harm also needs an un-mocked real
  call; architect labels it an assumption. No measurement exists.
- **Size of E1's bias:** llm-eng about +30% from uncounted Claude thinking; finance adds the tokeniser (about +30% on Claude
  input) and tokens-per-file sensitivity ($1.12 -> $1.49 at 2,500 tokens/file); maintainer accepts the bias but holds that one
  real ledger is the calibration, not re-engineering. All agree the direction is low; the magnitude is unmeasured.

## Standing instruction

Check this record too. Report anything further, and prefer checking a source or running the analysis over arguing about it.
