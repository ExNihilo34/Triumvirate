# ROUND 1: tally and options

Written after all 7 voting members reported. Raw reports sit beside this file and are
the record; this file does not replace them. The options below are offered as options, with **no
claim that any one of them satisfies every member's conditions.**

## A. Corrections since the dossier

See ADDENDUM-01A (items 1-15); every reproduced defect in it was confirmed by the verifier's second pass (VERIFICATION.md,
87 claims checked in all: 68 confirmed, 1 contradicted, 4 misleading, 6 unverified, 8 estimates). The ones that changed the
picture for Round 2: item 1 (OpenAI prices in the config are stale;
the Terra/Luna IDs are absent from OpenAI's catalogue though their model pages exist), item 3 (generated code can read the
owner's `.env` through the folder tree; the User Guide says the opposite), item 4 (the agent sandbox's venv sees the base
Python's packages, not Triumvirate's `.venv`, so pytest may be missing on the owner's PC; this path has never executed),
item 5 (truncation is detected and ignored; a bare-array review counts as zero findings; plain `resume` replays a cached
failure), item 6 (skipped or uncollected locked tests pass the gate), item 7 (`doctor --ping` covers three of eight models),
item 8 (a mock run resumed with the printed command uses the paid providers), item 10 (Claude thinking is always on, billed,
and absent from the estimate), item 12 (the bundled benchmarks have no dependencies, so the dossier's "staged build" would not
exercise the paths the real agents need). No positions here.

## B. Positions

| Seat | Weight | Position (own words) | Main reason | Key condition |
|---|---:|---|---|---|
| architect | 1 | "B + D, not C. The stage machine, atomic checkpoints, locked workspace and response cache hold up under the crash cases I tested, so no rework is needed; but five cheap, offline-testable defects should be fixed before the first paid build (sandbox environment parity, `.env` reachable by generated code, process-tree kill on timeout, two resume gaps, ledger/cache robustness), and the staged first build (D) must carry at least one third-party dependency or it rehearses nothing new." | The first paid failures would be environment and state problems that look like model problems; each is 10-30 lines with an offline test | Will not support a paid build while generated code can read `app_root/.env` or a timed-out test can hang the tool on Windows |
| llm-eng | 1 | "B then D: a short, offline-testable set of LLM-integration fixes first (honour truncation, control and count Claude's always-on thinking, raise reasoning-inclusive output caps, harden the two parsers, stop replaying cached bad answers), then one staged real build of the WordCount benchmark under a $3 cap before any real agent. No rework (C): the delimiter protocol and the routing design are sound." | Without the truncation fix the first failure is undiagnosable and the estimate is low; a review can pass silently on an unparsed answer | Will not accept a paid build while `truncated` is discarded, Claude calls under 2,000 tokens with thinking on, or a review stage that records zero findings from an unparsed answer |
| qa-lead | 1 | "B + D, in that order: four small offline-testable fixes to the test gate and the sandbox first (about a day of assistant time), then a staged first paid build on a dependency-bearing tier-1 benchmark under a low cap, and only then a real agent. Shipping as-is (A) is not acceptable to this seat because the pipeline's 'passed' is currently not an honest claim: I made it release contract-violating agents three different ways in mock mode with no test changes to Triumvirate itself." | "Verification passed" does not mean the locked tests ran; the venv path every real agent needs has never executed | Will not call any build "verified" while a skipped or uncollected locked test can pass the gate; will not accept a pilot on the dependency-free benchmarks as evidence |
| security | 1 | "B then D, with a stop condition: do not run the first paid build until the two accidental key-exposure paths are closed, the `backtest` command stops running in live agent folders, and the User Guide's 'keys removed' claim is corrected; the sandbox design itself does not need rework (not C), and A is unacceptable because the tool currently tells a non-programmer something false about his keys." | The one safety sentence the owner relies on is false in effect; the released-agent commands run tests beside live credentials | No build or backtest while the guide says keys are "removed"; no `backtest`/released `.bat` running tests in a folder with a filled `.env`; the canary tests in `tests/` |
| owner | 2 | "B + D. Fix the short list of owner-facing defects I could demonstrate offline (each small, each testable with `--mock`), then make the first *paid* build a $3-capped build of the bundled WordCount benchmark spec, not one of my real agents. Not A (ship as-is): two of the defects are traps the first real build would not reveal. Not C (rework): nothing I can see from my seat justifies delay for structural change." | Two traps real use would not reveal cheaply (mock run resumed into paid models; `doctor --ping` never touches the expensive models); every stop must be actionable from the screen | No paid build a real agent depends on until the all-model ping passes; no change that makes the owner edit code; estimate-vs-actual shown at release |
| finance | 1 | "B + D. Fix the cost controls first (about half a day of assistant time, all testable offline), then make the first paid build a deliberately small one under a $3 run cap as the first calibration point. Not A: the OpenAI model names and prices in the config are not corroborated by the official pages I read today ... Not C: the cost architecture ... is sound and needs calibration and patches, not redesign." | The owner is shown an uncalibrated "likely" estimate while the only enforced number is 13x higher; OpenAI prices/IDs unconfirmed; a new model is uncapped weekly | OpenAI IDs and prices confirmed and every model in use has a weekly limit before any paid call; estimate labelled uncalibrated with the hard ceiling beside it |
| maintainer | 1 | "Ship now (A) plus one $1-2 instrumented calibration build (D), no rework (C), after exactly two small offline-testable patches that the first build would not teach us cheaply (pytest missing from the sandbox venv when Triumvirate runs from `.venv`; the run workspace sitting under the folder that holds `.env`) and a nine-number OpenAI price correction; everything else waits for the first build's ledger and raw outputs." | The downside of shipping is capped by code at about $16.50 per run; one real build yields data (raw responses, ledger) that no offline work can; speculative hardening is tested only against the simulator that already passes | No change that cannot be tested offline, and no prompt change without a failing test from real output behind it; no delay of the first build to write real-provider tests |

Headcount: 7 of 7 reported. Weighted: 8 of 8. Every seat rejects the dossier's option C (rework) and every seat wants a
small, capped, instrumented first paid build before any real agent (the dossier's option D). Six seats of seven (weighted 7 of 8)
want a set of targeted fixes first (the dossier's B); the maintainer seat wants two patches, a price correction and the ping,
then the build.

## C. Where the council agrees

**On the action (7 of 7):**
- No rework of the output protocol, stage structure, checkpoint model, sandbox design or cost architecture before a real build.
- Before the first paid build, at minimum: pytest available inside the agent sandbox venv (named by architect, qa-lead,
  maintainer; nobody opposed); the owner's `.env` made unreachable from generated code by moving `runs_dir` out from under it
  and/or a sentinel `.env`, with the User Guide sentence corrected (architect, security, maintainer; nobody opposed); the nine
  OpenAI prices corrected (finance, maintainer, verifier; nobody opposed); the estimate labelled as uncalibrated (owner, finance,
  maintainer, qa-lead, llm-eng).
- `doctor --ping` extended to every configured model with each role's own parameters, run once for a few cents before any build
  (owner, finance, maintainer, qa-lead, llm-eng; architect's D' includes it).
- The first paid build is a small, capped ($1-3) build on the owner's Windows PC, read from its ledger and raw outputs, before
  the travel companion, grocery or trading agent is attempted.
- The owner should be told in writing, before paying, that the estimate is uncalibrated and probably low for Claude, that
  generated code runs on the PC with file and network access during tests, and that the hard stop is the $15 run cap.

**On the reasons (split):** the maintainer's reason is that the downside is bounded by code and real data beats prediction;
the other six seats' reason is that specific quiet failures (green release with unrun tests, key file readable, truncated
answers reported as "unreadable", a demo run turning into a paid one) would not be revealed cheaply by a first build, or would
cost money or trust before being understood.

## D. Where it splits

1. **How much to fix before the first paid build.** Maintainer: two patches + prices + ping (everything else "waits for the
   ledger"; evidence: single budget chokepoint, atomic checkpoints, free re-runs, $16.50 bound). Six seats: a longer list, each
   seat its own (evidence: offline reproductions in each report; qa-lead's three green releases of a contract-violating agent;
   owner's mock-to-paid resume; llm-eng's silent zero-finding review). **The recommended action depends on this.** Round 2 Q1.
2. **What the pilot build should be.** WordCount benchmark under $3 (owner, llm-eng, finance: known size, no secrets, calibrates
   the estimate) versus a tier-1 spec with one third-party dependency and one mocked external adapter (qa-lead, security,
   architect, maintainer: otherwise the venv/pip, dotenv, dry-run and adapter paths are not rehearsed). Evidence: ADDENDUM item
   12. **The action depends on this.** Round 2 Q2.
3. **Claude thinking and output caps.** llm-eng: send `output_config.effort` for Anthropic roles, raise reasoning-inclusive caps
   and count thinking in the estimate before the first build (evidence: vendor docs; caps of 700-2,000 tokens with thinking on).
   Maintainer: measure first; the ledger's output tokens give the real overhead, and changing parameters means the first build
   measures a patched system. Finance: label and calibrate. **The action depends partly on this** (which config changes ship
   first). Round 2 Q3.
4. **Network refusal during tests.** Security: a `sitecustomize` guard that refuses non-loopback connections during pytest and
   backtests, at least in detect-and-log mode, before the first paid build (prototyped). Maintainer: a project for later, not a
   patch; architect: acceptable to omit for tier 0/1 once the `.env` path is closed. Evidence on both sides is argument, not
   measurement; security's own cheapest step is an audit over the first three builds. **The action depends on this only for
   ordering.** Round 2 Q4.
5. **Test-gate integrity (ADDENDUM item 6).** qa-lead: must-have before any paid build (reproduced three ways). Nobody argued
   against it; the maintainer did not examine it (its report predates the finding). **Round 2 Q5 asks each seat.**
6. **Whether the owner's base Python has pytest** (ADDENDUM "disagreements"): unknown; changes the severity but not the
   inclusion of the sandbox fix. Settled by a one-minute probe on the PC, not by Round 2.
7. **Line count 5,574 vs 5,521:** does not affect the action.

## E. What each seat added

| Seat | A point no other seat made |
|---|---|
| architect | Proved the nested-venv behaviour and the stage-3 snapshot loss on resume; found the grandchild-process timeout leak (Linux) and the Windows hang mechanism; the truncated-ledger-line crash; cache lookup after the budget check; proposed a run lock and conversation checkpoints; a $0 one-minute probe for the owner's PC |
| llm-eng | Read the three vendors' thinking/reasoning pages: Claude 5.5 thinks by default (not disableable on Opus), billed as output, inside `max_tokens`; 36-case parser probe with a 35-line fix prototype; the bare-array review that passes with zero findings; the plain-`resume` replay of a cached failure; the uncounted thinking share (~+30%) in E1 |
| qa-lead | Released a contract-violating agent three ways in mock mode (uncollected names, skipped tests, truncated held-out block) and a fourth via a builder-written `conftest.py`; showed a wrong locked test is a dead end the owner cannot resolve and that the "accept the risk in a note" advice has no code behind it |
| security | Executed the `.env` walk-up through the real sandbox; found the two released-agent commands that run tests beside a live `.env`; counted 11 pytest invocations per build; the model-assigned side-effect tier; key-literal redaction before any vendor call; prototyped the sentinel `.env` and the no-network guard; drafted the residual-risk text for the owner |
| owner | Resumed a mock run into the paid providers with the printed command; showed the pre-build "OVER LIMIT" table is not a gate; six screens name an uninstalled `triumvirate` command; `--mock` placement; no estimate-vs-actual anywhere; PowerShell activation policy; mock lessons entering real memory; a moment-by-moment walk-through of what the owner sees and does |
| finance | Read OpenAI's own price and model pages (prices stale; Terra/Luna not in the catalogue); demonstrated the check-then-add race with three parallel calls; a new model is uncapped weekly; `improve auto` can authorise 8 x $15; `build --spec` skips the second confirmation; the high estimate omits loops the code can run; the tokeniser note; a soft "estimate" budget with one-time acknowledgement |
| maintainer | The bounded-downside argument with the arithmetic ($15 + $1.50 + one call); the observation that every raw response is already cached on disk, so one build is a complete test fixture; verified the models' output limits (Opus 128K, Argon 65,536, GPT-5.6 128K); the "what one $5 build reveals instead" table |

No seat added nothing distinct.

## F. Options for Round 2

These letters are new for Round 2 and replace the dossier's A-D. Every option below includes a staged first paid build (the
dossier's D) and none is a rework (the dossier's C, rejected by all seven seats in Round 1). "Other" is always allowed.

- **A.** *Minimal patches, then calibrate.* Before any paid call: pytest installed into the agent sandbox venv; `runs_dir` moved
  out from under the folder holding `.env` (plus the guide sentence); the nine OpenAI prices corrected; the estimate labelled
  uncalibrated; `doctor --ping` extended to every model in use. Then one $1-2 instrumented build of a small agent with one
  trivial third-party dependency on the owner's PC; every other change is decided from that build's ledger and raw outputs.
  Backed by: maintainer. Cost: about 2-3 hours of assistant time, under $0.05 for the ping, $1-2 for the build. Main risk: the
  quiet failures the other seats reproduced (unrun locked tests passing the gate, truncated answers reported as "unreadable",
  a demo run resumed into paid models, tests run beside a live `.env` by the released-agent commands) stay open through the
  first builds, and nothing in a successful build's ledger would show them.
- **B.** *Core fixes, then a dependency-bearing pilot.* Everything in A plus the items at least two seats named as must-have
  before any paid build, each with an offline test: the execution-integrity test gate (skipped or uncollected locked tests
  block; at least one held-out file required; a truncated acceptance answer fails the stage; `tests/conftest.py` locked);
  `truncated` honoured in `Router.call` (one retry with a larger cap, then an escalation that names the cut-off, no replay of
  truncated or unparseable answers on plain `resume`); the reviewer's answer must be a dict with findings or the call is
  retried; `output_config.effort` sent for Anthropic roles with reasoning-inclusive caps and the estimate counting thinking;
  the mock flag persisted in `state.json` and `resume` refusing to switch a mock run to paid providers; `triumvirate backtest`
  and the released `setup_and_test.bat` never running tests beside a filled `.env`, and User Guide section 13 corrected; the
  pre-build screen refusing when a needed model is over its weekly limit or the run cap is below the expected cost; every
  model in use required to have a weekly limit; estimate-versus-actual printed at release and in `COST_REPORT.txt`; printed
  commands runnable as printed on Windows. Then a $3-capped pilot of a tier-1 spec with one third-party dependency and one
  mocked external adapter, run on the owner's PC after `demo_offline.bat` and the all-model ping. Backed by: qa-lead, security,
  owner, finance, llm-eng, architect (each with its own ordering; the owner and llm-eng would accept WordCount as the pilot).
  Cost: roughly 1.5-2.5 days of assistant time, under $0.05 for the ping, $1-3 for the pilot. Main risk: scope creep by the
  assistant that wrote v1.0; changed caps and parameters mean the pilot measures the revised system, not v1.0 (the maintainer's
  objection); more code written against the same simulator.
- **C.** *Full hardening, then the pilot.* B plus every second-tier item any seat asked for before the first real agent: process-
  tree kill on timeout; stage-3 snapshots persisted and hypotheses recorded before edits; ledger tolerant of a truncated line and
  cache lookup before the budget check; a run lock; the 36-case parser hardening; an acceptance-author re-authoring path for a
  wrong locked test; atomic budget reservation; a soft "estimate" budget with one-time acknowledgement; one session budget for
  `improve auto`; the no-network `sitecustomize` guard (block or detect-and-log); `backtest` copying the agent out before
  running; the dependency allowlist with a pause; owner-confirmed side-effect tier; key-literal redaction before every vendor
  call; conversation checkpoints. Backed by: no seat asked for all of it; architect, security, llm-eng, finance and qa-lead each
  asked for part. Cost: 3-5 days of assistant time before any paid build. Main risk: the first build is delayed by days for
  changes nobody has observed a real model needing; the owner's agents wait; more surface for new defects.

## G. Questions for Round 2

1. **Scope (split 1).** For each item in option B beyond option A, say whether it must ship before the first paid build or can
   wait for the pilot's ledger, and name the quiet failure (if any) you accept by waiting. The maintainer seat is asked to say
   which of qa-lead's four gate experiments and the owner's mock-to-paid resume it would leave open, and why.
2. **The pilot spec (split 2).** WordCount benchmark under $3, or a tier-1 spec with one third-party dependency and one mocked
   adapter? If the latter, who writes it, and does it need to be a bundled benchmark so `improve auto` can reuse it?
3. **Claude thinking (split 3).** Ship `output_config.effort` and the larger reasoning-inclusive caps before the first build, or
   keep v1.0's parameters for the first build so the ledger measures the designed system? What does each seat need to see in the
   ledger to decide the caps afterwards?
4. **Network guard (split 4).** Before the first paid build, after the first three builds' audit, or not for tier 0/1 agents?
   In detect-and-log or block mode?
5. **Test-gate integrity (ADDENDUM item 6).** Does any seat argue against making "passed" mean "every locked test was collected
   and ran"? If not, is it in option A?
6. **Dossier question 3, unanswered in full.** Which risks must the owner explicitly accept before the first paid build, in what
   words, and where (guide, confirmation prompt, both)? Security and owner drafted text; the other seats have not commented.
7. **Order of work.** Owner-facing fixes first (owner), cost controls first (finance), gate and sandbox first (qa-lead,
   architect), key paths first (security), integration fixes first (llm-eng): propose one order for the assistant's day.
