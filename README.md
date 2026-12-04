# Triumvirate

Triumvirate builds Python AI agents for you. You describe what you want in a conversation; Claude, Gemini and ChatGPT advise together; you approve a written specification and a cost estimate; then a seven-stage production pipeline writes, reviews, tests, backtests, debugs and packages the agent, with a plain-text user guide.

It follows the **AI Agent Production Workflow v1.0**: no model approves its own work, tests decide every handoff, permissions are enforced in code, and every loop has a cap that escalates to you.

Version 1.1 incorporated the findings of a seven-seat advisory council review of version 1.0 (`council/` holds the full record: dossier, member reports, verification, tally and recommendation). **Version 1.2** adds a local web interface (`start_triumvirate_ui.bat`), moves the planning-conversation roles to each vendor's most capable model, and cuts the tokens a conversation and a build consume without touching any cap or limit (`docs/UPGRADE_v1.2.0_SPEC.md`, `CHANGELOG.md`, user guide sections 6a and 18).

## Verification history

`STAGE4_VERIFICATION.md` and `verification-evidence/` are the archived verification of version 1.1.1 from October 2026: reproductions, fixes, measured savings and known limits. Their test counts, file paths and checksums describe that version, not this release. Offline (simulated-model) checks do not establish production readiness.

## Download and install

1. Click the green **Code** button on this page, then **Download ZIP**, and unzip it (or `git clone` it).
2. Follow the Quick start below: install Python, double-click `setup_triumvirate.bat`, then add your own API keys to `.env`.
3. Try `demo_offline.bat` first: it uses simulated models, needs no keys and costs nothing. Like every build, it needs an internet connection to install pytest into the demo agent's test environment.

Triumvirate runs from the folder you downloaded (`setup_triumvirate.bat`, or `pip install -r requirements.txt` then `python -m triumvirate` inside the folder). Installing it as a package with `pip install .` is not supported: the settings in `config/` are not copied.

The folder layout in the guide (`C:\AI Agent\...`) is only the suggested default; finished agents go to the folder above Triumvirate, wherever you put it.

## Quick start (Windows)

1. Install Python 3.11+ from python.org (tick **Add python.exe to PATH**).
2. Double-click `setup_triumvirate.bat` (creates `.venv`, installs packages, runs the offline tests and says whether they passed, creates `.env`).
3. Open `.env` in Notepad and paste your `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, and `GEMINI_API_KEY`.
4. Double-click `demo_offline.bat` (simulated models, no keys, no cost: it always builds the same small WordCount demo; it needs an internet connection to install pytest for the demo agent's tests), then `check_setup.bat` (pings all eight configured models once, a few cents).
5. Recommended first paid build: `run_pilot.bat` (a tiny rehearsal agent, run cap $4 for that build only; user guide section 5). The first paid build shows a one-time notice and asks you to type `yes`. Then `start_triumvirate.bat` (command line) or `start_triumvirate_ui.bat` (web interface in your browser) for your real agents.

Optional: if you have a Claude plan, the Claude roles can use it instead of `ANTHROPIC_API_KEY`. Double-click `install_claude_code.bat`, then `check_claude_code.bat`, then set `enabled = true` under `[claude_code]` in `config\triumvirate.toml`. It is off by default.

## The web interface (version 1.2)

Double-click `start_triumvirate_ui.bat`. A window prints an address and your browser opens it. Everything the command line does is there: the planning conversation (with a live draft of the specification and a strip showing whether the three advisors or Triumvirate alone answered), the estimate and the confirmation prompts, a seven-stage build track with a live log and cost meters, every run folder with its records, resuming after an escalation, this week's spending per model against your caps, lessons and routing statistics, and a read-only view of the settings. It runs only on your PC (`127.0.0.1`), needs no new packages, and requires a one-time key printed in that window so no other web page can drive it. Keep the window open while you use the interface; a build that is running keeps its saved progress if you close it.

## How a build works

| Stage | Owner (default) | What happens | Gate |
|---|---|---|---|
| Conversation | Claude Opus 5.5 + Gemini 4 Argon + GPT-5.6 Sol advise when a message brings new material (a Haiku triage decides); Claude Opus 5.5 synthesizes every reply and writes the specification | Clarify the agent; attach files; final spec, cost estimate, y/n | You approve |
| 0 Contract | GPT-5.6 Terra writes tests; Gemini Flash checks coverage | Acceptance tests (visible) + held-out tests (hidden from the builder), then locked | Every testable requirement covered |
| 1 Build | Claude Opus 5.5 | Plan, then files in batches with a cached shared prefix; self-fix up to 2x | Code compiles, checks run |
| 2 Review | Gemini 4 Argon | Independent findings (blocker/major/minor/suggestion) | Actionable findings |
| 3 Remediate | Claude Sonnet (escalates to Opus); Gemini verifies | Fix, dispositions, whole-diff re-review, up to 2 rounds | No open blocker/major; checks pass |
| 4 Verify | GPT-5.6 Terra (escalates to Sol) | All suites x2 trials (flaky detection), backtest, debug up to 3 hypotheses | Everything passes, targets met |
| 5 Final review | Gemini 4 Argon | Reviews only what changed in stage 4 (skipped at no cost if nothing changed) | Approved |
| 6 Release | Triumvirate | Agent folder, docs, ledger, manifest, user guide, startup steps, keys list, cost report | Locked tests intact; final run passes |

## Commands

```
python -m triumvirate                         planning conversation, then build
python -m triumvirate chat --attach PATH      attach files/folders at the start (repeatable)
python -m triumvirate upgrade "C:\AI Agent\MyAgent"   build an improved version of an agent
python -m triumvirate build --spec FILE       build from a saved specification
python -m triumvirate resume RUN_ID --note "guidance"   continue after an escalation
python -m triumvirate status [RUN_ID]         runs, stages, costs
python -m triumvirate usage                   this week's spend per model vs your limits
python -m triumvirate estimate --spec FILE    cost estimate only
python -m triumvirate backtest AGENT_DIR      re-check a released agent (no model cost)
python -m triumvirate improve [report|auto|rollback|lessons]
python -m triumvirate doctor [--ping]         check setup and keys
python -m triumvirate ui [--port N] [--no-browser]   the web interface (version 1.2)
```

Put `--mock` **before** the command (`python -m triumvirate --mock doctor --ping`) to use simulated models. A mock run stays mock: it cannot be resumed into the paid models.

In the conversation: `/attach <path>`, `/files`, `/detach <n>`, `/base <n|none>`, `/spec`, `/cost`, `/council` (convene all three advisors on the next message), `/quick` (skip them once), `/done`, `/quit`, and `"""` for multi-line paste.

## Attachments

Attach an **existing agent folder or script** to build an improved version: its code becomes the starting point, its old hidden tests are kept as regression tests, its previous version is measured as the "champion", and the new version must not regress. The result goes into a new folder (`Name_v1.1.0`); your original is never modified.

Attach **documents** (.md, .txt, .pdf, .docx, .html) as reference material and **data** (.csv, .json, ...) that is copied into the new agent's `data/` folder (useful for backtests).

Secret files (`.env`, keys, certificates, session/cookie/pickle/auth files) are never read. In the files that are read, these are redacted before text is sent to the model vendors: API keys and tokens with a known shape (Anthropic, OpenAI, Google, GitHub, Slack, Discord bot tokens), webhook URLs, private-key blocks, and long letter-and-digit values (16 characters or more) of settings named like an API key, token, secret or password, whether written as `NAME=value`, JSON, YAML, TOML, an INI file or Python. Every outgoing message is also checked for the literal text of your own keys. Redaction is a safety net, not a guarantee: a short password, a password with symbols such as `!` or `&`, or a key in an unusual format is not caught, so do not attach files that hold real keys or passwords. A cheap long-context model (Gemini Flash) reads attachments once and briefs the council, so the files are not re-sent every turn.

## Costs and limits

- Before each build: an itemised estimate by stage and model (reasoning tokens included), a model range, how well the estimate has tracked real builds so far (uncalibrated until the first one), the hard ceiling, and how it fits your weekly limits. A build does not start if a needed model is over its weekly limit or the run cap is below the expected cost.
- After each build: the actual total against the estimate, by stage and by model (tokens, cache savings, cut-off answers), and weekly usage per model.
- `[budget]` caps each run, each conversation and each `improve auto` session; `[weekly_limits_usd]` caps each model per week (Triumvirate's own limits, enforced before every call, counting calls in flight; every model in use must have one).
- Prices live in `config/triumvirate.toml` (with dated promotional prices, checked against the vendors' own pages on 2026-10-25) - update them when vendors change prices.

## Token economy

Stable context (contract, tests, plan) goes first and is marked cacheable; builder batches share one cached prefix; files are changed with search/replace edits instead of full rewrites; the council sees a compact running spec instead of the full transcript; reviewers see only diffs in later rounds; the final review is skipped when nothing changed; guides are generated without a model; cheap models handle coverage and lessons; expensive models are used only when an attempt fails (escalation). Responses are cached per run, so resuming never pays twice.

Version 1.2 adds, without changing any cap: **advisor gating** (a near-free triage decides each turn whether the three top-tier advisors are needed or Triumvirate answers directly; turn 1 always convenes them; `[conversation] advisors = "always"` restores the old behaviour), **spec patches** (the synthesizer returns only the fields that changed instead of the whole draft every turn), **bounded history** (the advisors see the last 12 messages verbatim; the specification writer still sees everything), **relevance-ranked fix prompts** (files named in a failure and their direct imports go in full, the rest as signature summaries, `[build] fix_context_chars`), and **repair before re-run** (a malformed JSON answer is re-emitted by Claude Haiku for a fraction of a cent before any expensive call is repeated). The cost report and the web interface show what each measure did.

## Self-improvement

- **Lessons:** after each build, review findings and debugging root causes are distilled into short lessons that are injected into future builder and remediator prompts.
- **Routing statistics:** every build records which models did which job and how it went; `improve report` gives data-driven suggestions.
- **Benchmark-gated changes:** `improve auto` builds the benchmark specs with the current setup and with each candidate variant, and adopts a variant only if it scores better by the configured margin. `improve rollback` undoes the last adoption.
- **Champion/challenger upgrades:** an improved agent must pass the previous version's suites and not regress its backtest metrics.

## Files

```
Triumvirate/
  config/triumvirate.toml   models, prices, budgets, weekly limits, loop caps
  .env                      your API keys (create from .env.example)
  triumvirate/              the program (prompts/ holds the role prompts; webui/ the web interface)
  docs/                     upgrade specifications (v1.2.0)
  tests/                    Triumvirate's own test suite (offline)
  benchmarks/               specs used by `improve auto`
  council/                  the advisory council review of v1.0 (start with RECOMMENDATION.md)
  memory/                   usage history, lessons, routing stats, cost calibration, adopted variants
../Triumvirate_runs/        one folder per session: workspace, hidden tests, docs, ledger, checkpoints
                            (outside the Triumvirate folder on purpose, see the user guide, section 14)
```

Released agents go to the folder above Triumvirate (`C:\AI Agent\<Name>`), guides to `C:\AI Agent\Guides`.

### Windows launchers (double-click)

| File | What it does |
| --- | --- |
| `setup_triumvirate.bat` | One-time setup (safe to run again): creates `.venv`, installs packages, runs the offline tests and creates `.env`. |
| `demo_offline.bat` | A free rehearsal with simulated models: no keys, no cost, always builds the same small WordCount demo. Needs an internet connection to install pytest for the demo agent's tests. |
| `check_setup.bat` | Checks your keys and pings every configured model once (a few cents in total). |
| `run_pilot.bat` | The recommended first paid build: a tiny rehearsal agent with a $4 cap for that build only. |
| `start_triumvirate.bat` | Starts a planning conversation in the command window (extra words pass through, e.g. `status`). |
| `start_triumvirate_ui.bat` | Opens the web interface in your browser; keep the window open while you use it. |
| `resume_run.bat` | Continues a build that stopped to ask you something, optionally with a note of guidance. |
| `upgrade_agent.bat` | Drag an existing agent's folder onto it to build an improved version. |
| `show_weekly_usage.bat` | Shows this week's spending per model against your weekly limits. |
| `install_claude_code.bat` | Installs Claude Code with Anthropic's official installer and starts the sign-in with your Claude plan. |
| `check_claude_code.bat` · `check_claude_code.py` | Makes one tiny test call per Claude model through Claude Code; changes nothing. |

### Other files at the top level

| File | What it is |
| --- | --- |
| `Triumvirate_User_Guide.txt` | The full plain-text user guide (version 1.2.0): setup, costs, every command, safety and troubleshooting. |
| `.env.example` | Template for your API keys. Copy it to `.env`; `.env` is never uploaded. |
| `requirements.txt` · `pyproject.toml` | The Python packages Triumvirate needs, and its package and test settings. |
| `CHANGELOG.md` · `VERSION` | What changed in each version, and the current version number. |
| `SECURITY.md` · `LICENSE` | How keys are kept safe and how to report a problem; the MIT licence. |
| `STAGE4_VERIFICATION.md` | The archived October 2026 verification report for version 1.1.1: reproductions, fixes, measured savings and known limits. |
| `Triumvirate-verification-report.md` | An earlier draft of the same report, kept for the record. |
| `Triumvirate-changes.patch` | The code changes from that verification, as one patch file, kept for reference. |
| `verification-evidence/` | Results kept with that report: environment details, test results (JUnit XML) and file checksums. |
| `.gitleaks.toml` · `.github/workflows/` | The automatic secret scan, which checks every push and pull request and flags any key it finds so it can be removed and the key changed; and the tests, which run on Windows and Linux for every pull request and every push to main. |

### Inside `triumvirate/` (the program)

| File | What it does |
| --- | --- |
| `cli.py` · `__main__.py` | The command line (`python -m triumvirate ...`). |
| `council.py` | The planning conversation: Claude, Gemini and ChatGPT advise, and you get one combined reply per turn. |
| `spec.py` | The written specification you approve before a build. |
| `estimate.py` · `calibration.py` | The cost estimate shown before you approve, and how far past estimates were from real costs. |
| `acknowledgement.py` | The one-time notice before your first paid build. |
| `attachments.py` | Files you attach to the planning conversation. |
| `pipeline.py` | The seven-stage production pipeline that writes, reviews, tests, debugs and packages the agent. |
| `llm.py` · `runtime.py` | Picks the model for each role, enforces budgets, caches replies and records spend. |
| `providers/` | One adapter per AI service (Anthropic, Claude Code, OpenAI, Gemini) plus a free simulated one for demos and tests. |
| `prompts/` | The instructions given to each role (planner, builder, reviewer, debugger and so on). |
| `protocol.py` | Reads the models' answers: files, edits, sections and JSON. |
| `workspace.py` | The agent's project folder: locked files, snapshots and diffs. |
| `sandbox.py` · `sandbox_guard/` | Runs the generated code's installs and tests in isolation, with a network guard. |
| `backtest.py` | Re-checks a released agent against its recorded results, with no model cost. |
| `guides.py` | Writes each agent's plain-text user guide and startup steps (no model cost). |
| `ledger.py` · `usage.py` · `pricing.py` · `report.py` | Per-build records, weekly spending limits, token prices and cost reports. |
| `lessons.py` · `improve.py` | Self-improvement: lessons from past builds, routing statistics and benchmark-tested upgrades with rollback. |
| `config.py` · `envfile.py` | Loads `config/triumvirate.toml` and your `.env`. |
| `ui.py` · `webui/` | The console screens, and the local web interface (`server.py`, `sessions.py`, `static/`). |

## Safety model in one paragraph

Generated code runs on your PC, as you. What Triumvirate guarantees: keys are stripped from the test environment and your key text is redacted from every vendor message; run folders live outside the Triumvirate folder and a placeholder `.env` stops `.env` loaders from walking up; `.env` reads outside the work folder and non-local network connections are recorded and reported at release for everyday agents and refused for agents that spend money or act irreversibly (`[sandbox] network`, default `audit`); each agent's tests run in a clean venv with pytest, in dry-run mode, with a timeout that kills the whole process tree; released agents' `setup_and_test.bat` and `triumvirate backtest` never run tests beside a live `.env`; every locked test must be collected and pass before release. What it does not guarantee: an operating-system boundary. Code written to misbehave can work around these; pip installs come from the public internet.

## Development

```
python -m pytest             # 250 cases; 249 passed + 1 platform skip, offline (simulated models)
```


## License

[MIT](LICENSE). See [SECURITY.md](SECURITY.md) for how keys are kept safe.
