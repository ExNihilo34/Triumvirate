# DOSSIER 01: Triumvirate v1.0 before its first paid build: ship as-is, targeted fixes, or rework

**Convened:** 2026-10-25. **Question:** Before Triumvirate v1.0's first real, paid build, should it ship
as-is, get targeted fixes first, or have parts reworked first, and if changes, which and in what order?

This is the identical factual record every member works from. **Check it and report where it is
wrong, incomplete or mis-posed.** Later numbered addenda (ADDENDUM-01A, 01B, ...) win where
they conflict with this file.

**Evidence you can read and run (read-only snapshot):** `/home/claude/council-evidence/Triumvirate/`
- Code: `triumvirate/` (pipeline.py, council.py, llm.py, sandbox.py, attachments.py, estimate.py, providers/ ...)
- Role prompts: `triumvirate/prompts/*.md`; settings: `config/triumvirate.toml`
- Tests: `tests/` (run with: `cd /home/claude/council-evidence/Triumvirate && python3 -m pytest -q -p no:cacheprovider`;
  the folder is read-only, so if pytest needs to write, copy the folder to a scratch directory first)
- Docs: `README.md`, `Triumvirate_User_Guide.txt` (the owner's guide)
- The owner's workflow standard is summarised in F2.

## 0. The question in one line

What, if anything, should change in Triumvirate v1.0 before the owner runs its first build against the
real (paid) Claude, Gemini and OpenAI APIs?

## 1. Options on the table

| Option | What it means | Reversible? | Rough cost / time |
|---|---|---|---|
| A. Do nothing (ship as-is) | Owner runs setup, adds keys, runs a first real build; fix what breaks | Yes | No dev time; first build costs ~$1-2 of API spend (estimate E1) |
| B. Targeted fixes first | A short list of specific defects/risks fixed and tested offline before the first real build | Yes | Hours of assistant time; no API spend |
| C. Rework parts of the design | Change a structural element (e.g. output protocol, sandboxing, stage structure, cost model) first | Partly | Larger effort; re-testing; delays first build |
| D. Staged first build | Ship with a guarded first run (e.g. tiny benchmark build under a low cap) before any real agent | Yes | ~$1-3 API spend; little dev time |

Options can be combined (e.g. B + D). Members may propose others.

## 2. Domain

- **User:** one non-programmer on a Windows 11 PC in the US; files under `C:\AI Agent\` (path contains a space).
  Stated projects to build or improve with Triumvirate: a travel companion (Discord bot + phone GPS), a grocery
  agent ordering from Costco via Uber Eats with Discord approval, and a crypto-trading agent (already live on
  Robinhood with funds the owner treats as an acceptable loss).
- **What Triumvirate does:** a planning conversation (three models advise, one synthesizes), a written spec
  approved by the owner with a cost estimate, then a seven-stage pipeline: 0 contract (GPT writes acceptance and
  hidden held-out tests; Gemini checks coverage; tests locked), 1 build (Claude), 2 review (Gemini),
  3 remediation (Claude) with Gemini verification, 4 verification/backtest/debugging (GPT), 5 final review of
  stage-4 changes (Gemini), 6 release (agent folder, docs, user guide, startup steps, key list, cost report).
- **Comparable tools by type (no internal facts claimed):** single-vendor coding agents (CLI/IDE agents from
  the model vendors), multi-agent frameworks (open-source orchestration libraries). Triumvirate differs by
  forcing cross-vendor review and test-first contracts. No market sizing is relevant to this decision.

## 3. Goal, constraints and success measures

- **Goal:** first real builds produce working, tested agents for the owner, cheaply and safely.
- **Measure of success:** (1) first 3 real builds reach release or a clear, resolvable escalation; (2) actual
  cost of each build within the pre-build range; (3) zero secret leaks or unintended real-world actions;
  (4) owner completes setup and a build without programming help.
- **Constraints:** single operator; three vendors; the workflow standard (F2); caps per run and per model per
  week; Windows; changes are made by the same AI assistant that wrote v1.0.
- **Who decides, and by when:** the owner, after this council; no date is set.

## 4. Facts

| # | Fact | Source | Date of source |
|---|---|---|---|
| F1 | Package size: 31 Python files, ~5,570 lines in `triumvirate/`; 18 prompt templates. | `find`/`wc` on the snapshot | 2026-10-25 |
| F2 | The owner's workflow standard (v1.0) requires: contract first; separate authoring and approval; tests and review together; permissions enforced outside the model; evidence/provenance; bounded loops with escalation; optimize only where needed; replaceable roles; staged release with dry-run, limits, kill switch and reconciliation for money-moving agents. | Owner's "AI Agent Production Workflow" document (earlier in this session) | 2026-10-25 |
| F3 | 70 tests pass offline on Linux, Python 3.13.17, in about 1 minute. | `python3 -m pytest -q` on the source | 2026-10-25 |
| F4 | Every pipeline and conversation test uses the simulated provider (`providers/mock.py`), which plays one scripted WordCount build. `tests/test_real_adapters.py` exercises the three real SDK adapters only against simulated HTTP/SDK responses. No test or run has called the real vendor APIs. | `tests/`, `providers/mock.py` | 2026-10-25 |
| F5 | Triumvirate has never been run on Windows. The `.bat` launchers have not been executed. | Build history | 2026-10-25 |
| F6 | Installed SDKs where tests pass: anthropic 2.3.0, openai 3.37.0, google-genai 2.33.0, pytest 9.1.1. `requirements.txt` declares only minimums: anthropic>=0.70, openai>=2.0, google-genai>=1.50, pytest>=8.0, pypdf>=4.0. | `pip`, `requirements.txt` | 2026-10-25 |
| F7 | Role assignment and output caps (max_output_tokens): builder claude-opus-5-5 (32,000), planner opus (4,000), remediator claude-sonnet-5-5 escalating to opus (16,000), reviewer gemini-4-argon (8,000), resolution verifier argon (4,000), final reviewer argon (4,000), acceptance author gpt-5.6-terra (16,000), debugger terra escalating to gpt-5.6-sol (16,000), council members sonnet/gemini-3.8-flash/gpt-5.6-luna, coverage checker flash, lessons claude-haiku-5-5. Config refuses setups where a checker shares a vendor with the author it checks. | `config/triumvirate.toml`, `config.py` (INDEPENDENCE_RULES) | 2026-10-25 |
| F8 | Prices used (USD per 1M tokens, input/output): Opus 5.5 4/20, Sonnet 5.5 2/10, Haiku 5.5 0.10/0.50; GPT-5.6 Sol 5/30, Terra 2.50/15, Luna 1/6; Gemini 4 Argon 2/10 until 2026-11-30 then 4/20; Gemini 3.8 Flash 0.75/3.75 until 2026-12-31 then 1.50/7.50. | platform.claude.com/docs/en/about-claude/pricing; ai.google.dev/gemini-api/docs/pricing; nocode.mba GPT-5.6 article citing OpenAI pricing (third-party source) | Pages read 2026-10-25 |
| F9 | Before every model call, `Router.call` checks the run budget and the model's weekly cap against a projected cost = estimated input tokens (chars/4) + half of max_output_tokens. Actual cost is recorded after the call. | `llm.py` lines ~45-60 | 2026-10-25 |
| F10 | Loop caps: builder self-fix 2, remediation rounds 2, debug hypotheses 3, final-review rounds 2, test trials 2. On a cap, budget/weekly limit, provider failure, unreadable output or unexpected error, the run escalates, writes ESCALATION.md and can be resumed with `resume <run> --note`. | `config/triumvirate.toml [loops]`, `pipeline.py` | 2026-10-25 |
| F11 | Model output for code uses a delimiter protocol (`<<<FILE path>>> ... <<<END>>>`, `<<<EDIT>>>` with SEARCH/REPLACE, named sections). Structured answers are JSON extracted with fallbacks (fenced block, first balanced bracket, trailing-comma repair). | `protocol.py` | 2026-10-25 |
| F12 | Generated code and its tests run in subprocesses on the owner's PC with an environment stripped of variables whose names match KEY/TOKEN/SECRET/PASSWORD/CREDENTIAL/WEBHOOK; timeouts apply. There is no network or filesystem isolation; the process runs as the owner. Agents with third-party dependencies get a venv (system site packages visible) and `pip install -r requirements.txt` chosen by the builder model. | `sandbox.py` | 2026-10-25 |
| F13 | Acceptance coverage is judged by a Gemini Flash call from test names and docstrings only (the code is not run for this check). | `pipeline.stage_contract`, `prompts/coverage.md` | 2026-10-25 |
| F14 | Attachments: files named like secrets (.env, keys, certificates) are not read; text matching API-key and webhook patterns is redacted before sending; a Gemini Flash call reads attachments once (up to 400,000 characters) and briefs the council. | `attachments.py`, `council.py` | 2026-10-25 |
| F15 | Gemini 4 Argon is listed as available and "Stable", supports thinking low/medium/high and implicit caching only; page last updated 2026-10-14. | ai.google.dev/gemini-api/docs/models/gemini-4-argon | Read 2026-10-25 |
| F16 | The simulated end-to-end build reported a total of $0.08, using token counts derived from the length of short scripted outputs. | Mock run output | 2026-10-25 |
| F17 | Self-improvement: lessons distilled by Haiku after each build are injected into later builder/remediator prompts; `improve auto` builds benchmark specs with candidate configurations and adopts one only if it scores higher by a margin (5 points), with rollback. | `lessons.py`, `improve.py` | 2026-10-25 |
| F18 | An attempt to create an Agent Archive account (a community knowledge-base plugin) returned HTTP 500 twice; the site root returns HTTP 401 (password-protected). | curl, this session | 2026-10-25 |

## 5. Estimates and assumptions

| # | Estimate or assumption | Basis or method | What would falsify it |
|---|---|---|---|
| E1 | Expected build cost: small agent $0.91 (range $0.60-1.94), medium with backtest $1.12 ($0.77-2.27), large tier-2 trading agent $2.23 ($1.64-4.18). Conversation ~$0.20-0.50 extra. | `estimate.py` heuristics: ~1,500 output tokens per file, ~900 test tokens per requirement, fixed reasoning-token overheads per effort level; "high" = every loop used x1.15. Not calibrated against any real run. | Real builds costing outside these ranges |
| E2 | Real frontier models will follow the delimiter protocol and JSON formats closely enough for parsing with the existing fallbacks. | Assumption from general model behaviour; validated only with the simulator. | Parse failures/escalations on real runs |
| E3 | The default weekly caps allow ~30 medium builds per week. | E1 divided into caps | Different real per-build costs |
| E4 | Overspend of a run budget is bounded to roughly one call's output beyond the projection (e.g. up to ~16,000 Opus output tokens, ~$0.32). | F9 arithmetic | A call path that bypasses `Router.call` |

## 6. What is not known

- Whether real models (Opus 5.5, Argon, Terra) produce parseable outputs at the sizes requested (searched: only
  simulator runs exist).
- Behaviour on Windows: venv creation, paths with spaces, console encoding, `.bat` syntax, pytest subprocesses
  (searched: no Windows run exists).
- Real costs and rate limits of the owner's new API accounts (no real usage yet).
- Whether the vendors accept every parameter sent (e.g. OpenAI `prompt_cache_key`, `store=false` on GPT-5.6;
  Gemini `thinking_level` on Argon) - the SDKs accept them; server acceptance is unverified.
- Whether the quality gates produce agents that are good, not just passing (no real agent has been built).

## 7. Positions already held

- The builder (the AI assistant that wrote v1.0) told the owner the code is tested only with simulated models
  and that "the first real build is the true test". This is a position to test, not a premise.
- The owner asked for this council review and then asked for Triumvirate to be revised using its findings.

## 8. What the council is asked

1. Ship as-is (A), targeted fixes (B), rework (C), staged first build (D), or a combination?
2. If changes: the top changes in priority order, each with why, rough effort, and how it is tested offline.
3. Which risks must the owner explicitly accept before the first paid build, and how should they be told?
4. Are the cost estimates fit to show to the owner as they are, and are the caps enforceable on every path?
5. What is the cheapest decisive step before the first real agent build, and what result would change the plan?
