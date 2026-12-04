# Changelog

## Unreleased
- Changed: **Claude Code is now off in the shipped settings**, so the API-key setup the README and user guide describe
  works on a fresh install. To use a Claude plan for the Claude roles, run `install_claude_code.bat`, then
  `check_claude_code.bat`, then set `enabled = true` under `[claude_code]` in `config\triumvirate.toml` (or set
  `TRIUMVIRATE_CLAUDE_CODE=1`).
- Fix: building later from a saved specification (`build --spec`, or Build in the web interface) no longer turns an
  attached agent you marked "reference only" (`/base none`) into an upgrade of that agent.
- Fix: the safety-level question now matches whole words, so "it reads stock fundamentals and sorts them in order"
  no longer raises the agent to tier 2. Common word forms still count ("ordering", "traded", "payouts", "emailed"),
  a plain "none" or "no" keeps the proposed level, and a side effect named after it still raises the level ("no
  money, but it places orders" gives tier 2).
- Fix: `TRIUMVIRATE_CLAUDE_CODE` set in `.env` now applies to builds as well as to `doctor`.
- Fix: on Windows, a quoted argument in a backtest command (for example `--data "data/sample prices.csv"`) no longer
  reaches the agent with the quote marks still attached.
- Fix: with `--config` pointing at a settings file outside a `config` folder, `.env`, memory and runs are no longer
  looked for one folder too high.
- Fix: `install_claude_code.bat` and `check_claude_code.bat` create `..\Triumvirate_runs` before writing their log, so
  the installer also works before setup has run.
- Fix: keys kept in settings files are now redacted before anything is sent to the model vendors, whether the file is
  attached or comes from an agent being upgraded. This covers settings written as JSON (`"api_key": "..."`), YAML
  (`broker_api_key: ...`, also with Windows line endings), TOML, INI files (`api_key = ...`), Python dictionaries and
  typed Python constants (`API_KEY: str = "..."`), setting names with a prefix (`discord_token`, `broker_api_key`),
  Discord bot tokens and private-key blocks (as in a Google service-account file). A setting's value is redacted when
  it has 16 or more letters and digits; one written without quotes must mix letters and digits, so names in code
  (`"max_tokens": settings.max_output_tokens`) still reach the models unchanged. Files named `client_secret*.json`,
  `api_keys.json` (or `.yaml`, `.txt` ...), `.envrc` and `id_ecdsa` are now treated as secret files and never read.
  The README, SECURITY.md and user guide now say plainly what is redacted and that it is a safety net, not a
  guarantee: a short password, or one with symbols such as `!` or `&`, is not caught.
- Fix: an agent that lists no third-party packages is now also tested in its own clean environment with only pytest,
  as its `setup_and_test.bat` will do. Before, its tests ran inside Triumvirate's own environment, so a package the
  agent used but forgot to list (for example `requests` or `anthropic`) passed the build and then failed on the
  first run of `setup_and_test.bat`. Like builds that list packages, such builds (the simulated demo included) now
  need internet access to install pytest. `triumvirate backtest` and the measurement of the old version in an upgrade
  use the same clean environment, so an existing agent that forgot to list a package now shows it there: its tests
  fail on the missing package.
- Fix: when pytest or the agent's packages cannot be installed because the internet, a proxy or a firewall is in the
  way, a build now stops at once with a plain message to check the connection and resume, instead of handing pip's
  output to the models' fix rounds, which cannot fix it and cost money in a real build.
- Changed: Triumvirate runs from its downloaded folder; `pip install .` is not supported, and the `triumvirate`
  command entry that could never find its settings was removed (`python -m triumvirate` is unchanged).
- The help for `doctor --ping` gives the real cost: one tiny call to each configured model, a few cents in total.
- The one-time notice before the first paid build and the user guide are now written for any user, not for one PC
  and its agents. Users who already accepted the notice are not asked again.
- User guide: the default run cap is $20 (as in the settings), the planning-conversation cost and the weekly table
  match the version 1.2 models, the build costs use Gemini 4 Argon's current price (in effect since November 30,
  2026), and the backups/rollback note that only applied to one PC is gone.
- README: the secret scan is described as what it does (it checks every push and pull request and flags any key it
  finds), the test count is current, and the version 1.1.1 verification report is marked as a historical record.
- SECURITY.md: if the "Report a vulnerability" button is not shown, open an issue that only asks for a private
  contact, with no details of the problem.
- The tests now run in GitHub Actions on Windows and Linux, with Python 3.11 and 3.13.
- The `council/` review records and the user guide's examples no longer include private project details.
- `.gitignore` now covers Python build output (`build/`, `dist/`, `*.egg-info/`).

## 1.3.0 — November 30, 2026
- New: **shared settings home (advanced).** If the environment variable `CLAUDIA_HOME` points to a folder containing
  `config/triumvirate.toml`, that file is used instead of the shipped `config/triumvirate.toml`, so caps, weekly limits
  and spending history can be shared with a companion app. Most users can ignore this; without it Triumvirate uses its
  own `config/triumvirate.toml`, exactly as before. Tests never read it.
- Benchmarks fall back to the ones shipped with the code when the settings home has none.
- Safer redaction: every secret-looking setting in the environment (names with KEY, TOKEN, SECRET, PASSWORD or
  WEBHOOK) is now scrubbed from text before it is sent to a model, not only the three model keys.
- Fix: `doctor --mock` no longer reports Claude Code as missing. Practice (mock) runs never call it, the same as the
  API keys.
- Fix: **Claude Code answers that ran past the output cap** were passed on as if whole, although they held only the
  last piece. An answer that took more than one turn is now reported as cut off, so the Router asks again with a
  larger cap or stops with a plain "cut off" message.
- Tests moved to `tests/builder/`.

## 1.2.3 — November 19, 2026
- Fix: **hidden tests now run at release depth.** In an upgrade build the previous version's hidden tests were run from
  `<run folder>\heldout\`, one folder shallower than the `<code folder>\evals\heldout\` they are written for. A hidden test
  that takes `Path(__file__).parents[2]` as the project root and passes it to child processes then looked for the package
  in the folder that holds all runs, and every child process failed (`No module named ...`). Meowth run
  20261119-152922-meowth escalated on this with a correct build: 12 false failures, three debugging hypotheses spent.
  For each full test run the hidden tests are now copied to `<workspace>\<run id>\heldout\` and removed again afterwards
  (also after a crash, and when a run is reopened), so the builder never sees them. Test ids and locks are unchanged.
  The same run re-checked through 1.2.3: 1877/1878 passed, 0 failed. (`triumvirate/pipeline.py`,
  `tests/test_v123_hidden_test_depth.py`; changed in a Claude chat at the owner's request.)

## 1.2.2 — November 9, 2026
- New: **Claude Code provider** (`triumvirate/providers/claude_code_provider.py`). With `[claude_code] enabled = true`
  in `config/triumvirate.toml` (or `TRIUMVIRATE_CLAUDE_CODE=1`), every role whose provider is `anthropic` runs through
  the Claude Code program signed in with the owner's Claude plan (`claude -p`, all tools off, one turn, empty temporary
  folder, no saved session) instead of the Anthropic API key. These calls are recorded at $0 (the API-equivalent price
  is kept in the call's `api_equivalent_usd`), so they do not count against the run cap or the weekly caps. Gemini and
  OpenAI roles are unchanged, so the independence rules (no vendor reviews its own work) still hold.
- The child process never receives `ANTHROPIC_API_KEY`, so the CLI cannot silently bill the API key. When the plan's
  usage limit is reached the run stops with a clear message and can be resumed after the reset.
- `doctor` shows whether Claude Code is on and found; `ANTHROPIC_API_KEY` is not required while it is on.
- `check_claude_code.bat`: one tiny test call through the plan, result in `..\Triumvirate_runs\claude_code_check.txt`.

## 1.2.1 — November 1, 2026
- Fix: a released agent's `setup_and_test.bat` ran plain `pytest`, so two test files sharing a name (an acceptance
  and a unit `test_core.py`) failed to collect on the owner's PC although they passed in the build sandbox. The script
  now runs `--import-mode=importlib -p no:cacheprovider`, exactly as the sandbox does; the agent guide's
  troubleshooting tip says so too.
- Fix: a model wrote `<<<FILE path="tests/unit/test_x.py">>>`; the parser took `path="tests/unit/...` as the file
  name and the remediation stage crashed on Windows (WinError 123). `normalize_path` now strips `path=` / `file:` /
  quotes / trailing comments, refuses names Windows cannot create (`" < > : | ? *`), and `Workspace.apply` records
  any OS error as a per-file error instead of escalating the whole stage. Regression test added (215 cases).

## 1.2.0 — October 31, 2026

Owner's brief: minimise resource and token usage without touching any pre-set maximum; use more precise
models for the replies, the council reports and the overall synthesis; add a polished, hypermodern interface.
Specification: `docs/UPGRADE_v1.2.0_SPEC.md`.

### Model routing (precision where the owner reads the result)
- `council_claude` Sonnet 5.5 → **Opus 5.5**, `council_gemini` 3.8 Flash → **4 Argon**, `council_openai` 5.6 Luna → **5.6 Sol** (all medium effort).
- `synthesizer` Sonnet 5.5 → **Opus 5.5** (medium); `spec_writer` Sonnet 5.5 → **Opus 5.5** (high).
- New tiny roles on Claude Haiku 5.5: `turn_triager` (≤300 output tokens) and `json_repairer`.
- Pricing entry for `claude-fable-5-1` ($10 / $50 per 1M; cache read $0.25, write $12.50) with a commented opt-in for the
  specification writer. No weekly cap line added — the owner adds one if they opt in.
- Builder, reviewer, remediator, debugger, final reviewer, acceptance author: unchanged.

### Token economy (no cap or limit changed — `tests/test_v12_upgrade.py::test_caps_unchanged`)
- **Advisor gating**: code-level fast paths (yes/no/number/skip) and a Haiku triage decide per turn whether the three
  advisors convene; turn 1 always convenes; `/council` and `/quick` override; `[conversation] advisors = auto|always|never`.
- **Spec patches**: the synthesizer returns `spec_updates` + `remove_fields` instead of the full `draft_spec`; the
  old whole-draft shape is still accepted.
- **Bounded history**: advisors and synthesizer get the last `recent_statements` (12) owner messages verbatim; the
  specification writer still gets all of them.
- **Relevance-ranked fix context**: `Pipeline.relevant_files` sends mentioned files (including those named in the
  previous round's apply errors) and their direct import neighbours (absolute and relative) in full, the rest as
  signature summaries once `[build] fix_context_chars` (60 000) is reached; nothing is dropped, and a summarised
  file cannot be rewritten or edited from its summary (`Workspace.apply` refuses; the next round sends it in full).
- **Repair before re-run**: `Router.json_from` asks the repairer to re-emit malformed (or wrong-shaped) JSON before the
  expensive call is repeated; used by review, final review, coverage, resolution verification, planner, oracle,
  lessons and the whole conversation. An empty, invented or truncated repair counts as a failure so the caller still
  re-asks; a repairer that is busy, over its weekly cap or cut off also counts as a failed repair (v1.1 re-ask path);
  the expensive call's cache key is preserved for escalations, and a successful repair is cached under it.
- Cost reports and the interface show advisor turns skipped, repairs and trimmed fix prompts.

### Web interface
- `python -m triumvirate ui` / `start_triumvirate_ui.bat`: standard-library server on 127.0.0.1, per-launch token,
  loopback Host check, CSP; Server-Sent Events with long-poll fallback.
- `triumvirate/webui/sessions.py`: `WebUI` adapter (same interface as the console) and background sessions; `ask`
  blocks the session thread until the browser answers; Cancel is cooperative and treated like Ctrl+C (`UserStop`).
- Screens: Overview (three pillars), Plan (conversation with live draft, room strip, estimate and prompt cards, build
  from saved specs, pilot), Build (stage track, log, ring meter, escalation and release cards), Builds (run folders,
  records viewer, resume), Spending, Lessons (with rollback), Settings (read-only, opens the file).
- `ui.data()` hook: the engine emits structured facts (draft, advisors, cost, spec, estimate, questions, run, stage,
  escalation, release) that front ends render; the console ignores them.

### Independent review
- A fresh reviewer audited the candidate (`council/REVIEW_v1.2.0.md`): one blocker (cache key after a failed repair),
  two majors (repairer-vendor failure coupling; summarised files overwritable) and nine minors, all fixed and
  re-tested (`council/REVIEW_v1.2.0_FIXES.md`).

### Tests
- `tests/test_v12_upgrade.py` and `tests/test_webui.py` added (see the suite count in README).
- Two environment-fragile tests made robust (the run-cap test now reads the owner's cap; the CRLF check skips
  one-off `resume_<run>.bat` files); one council-era assertion updated to the v1.2 routing.

### Install
- v1.1.1 archived to `backups/Triumvirate_v1.1.1_<date>.zip` before replacement; `.env`, `.venv`, `memory/` untouched.

## 1.1.1 — October 26, 2026
Fixes after an outside read-only audit (see `council/EXTERNAL_REVIEW_FIXES.md`).

## 1.1 — October 25–26, 2026
Advisory council review of 1.0 and its two gates (see `council/RECOMMENDATION.md`, user guide section 17).

## 1.0 — October 25, 2026
First build.
