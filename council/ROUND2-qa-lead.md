# ROUND 2: QA and test lead (qa-lead)

**Read:** ROUND1-TALLY.md, every ADDENDUM-01*, and all Round 1 reports.

**Vote:** B
**Changed from round 1:** no
**Confidence:** high

## 1. Vote and reason

Option B (core fixes, then a dependency-bearing pilot) is my Round 1 position with the other seats' must-haves
added, and I hold it. Not A, because option A ships a verifier that the thing it verifies can hollow out: with
no change to Triumvirate's code I released a contract-violating agent four ways in mock mode (uncollected file
names, skipped tests, a truncated held-out block, a builder-written `conftest.py`), and the verifier reproduced
three of them at sandbox level and confirmed the fourth by reading (fact: ADDENDUM item 6; VERIFICATION V40-V43).
Not C, because nothing I found touches the stage structure, the lock, the checkpoint model or the protocol core;
the defects are gate honesty and sandbox details, each a small change with an offline test, and every second-tier
item in C is either unobserved on a real model or is better decided from the pilot's ledger.

The reason from my mandate, stated once: my red line is a release claim the evidence does not support. Today
"Verification passed" and "AGENT READY" can be printed when none of the locked tests ran (fact: `TestResult.ok`,
`sandbox.py:78-81`, ignores skipped tests and nothing compares executed ids with the locked inventory). That is
not a probability argument about real models; it is a property of the gate, and it holds on every build,
simulated or paid. The maintainer's criterion for a pre-build fix is "a defect the first build would not reveal
for under $5". A green pilot's ledger, cache files and `ESCALATION.md` contain nothing about which tests were
collected or skipped (fact: `Ledger` records calls and tokens; `RELEASE_MANIFEST` records hashes and totals,
`pipeline.py:920-934`). So the gate defect passes the maintainer's own test for inclusion, and I ask that it be
read that way rather than as my seat demanding more testing than one person can afford.

Conditions on the vote: (1) each fix in B lands with a regression test that fails before and passes after
(my experiments A-D and the conftest probe are the tests for the gate); (2) the pilot is a tier-1 spec with at
least one third-party dependency and one mocked external adapter, run on the owner's Windows PC after
`demo_offline.bat` and the all-model ping; (3) B is scoped to the list in the tally and nothing from option C is
pulled forward without a failing test from the pilot behind it. If (3) is not honoured, the maintainer's
"churn by the same assistant against the same simulator" objection becomes correct, and I would rather have
A plus the gate fix than an open-ended B.

Effort, as an estimate (method: lines touched per fix plus one regression test each, the author of v1.0 working
in the same session): my gate fix 2-3 h; the sandbox pytest fix under 1 h; the whole of option B 1.5-2 days,
which matches the tally's figure and is more than the "about a day" I said in Round 1 for my four fixes alone.

## 2. Response to other members

| Member | Point | Agree / disagree | Why |
|---|---|---|---|
| maintainer | Ship after two patches, prices and the ping; everything else waits for the ledger | Disagree on scope, agree on method | The maintainer's test ("would the first build reveal it for under $5?") is the right test. Applied honestly it admits more than two patches: a hollow gate (item 6), a mock run resumed into paid providers (item 8), a bare-array review recorded as zero findings (item 5) and tests run beside a live `.env` by the released-agent commands (item 9) are all invisible in a *successful* build's ledger and raw outputs. The maintainer's report predates item 6 and did not examine it; its card names "risks that are cheap to prevent but costly when they happen once" as its blind spot, and the gate is exactly that. |
| maintainer | One real build is a complete test fixture (every raw response cached on disk); fix only observed protocol violations | Agree | This is the strongest argument in the council and I adopt it for the parser hardening (36-case probe), the wrong-oracle re-authoring path and the cap tuning: those wait for real outputs as fixtures. It does not apply to the gate, the mock flag or the `.env` paths, which are not model behaviour. |
| maintainer | Changing caps and parameters means the pilot measures a patched system, not v1.0 | Partly agree | True, and it is a reason to send `effort` at today's vendor defaults for the pilot (see G3), not a reason to leave `truncated` unread. A pilot whose first failure is reported as "could not be read" with no cut-off count teaches less than the same pilot with the truncation fix, at the same price. |
| maintainer | The downside is bounded by code at about $16.50 per run | Agree for money, disagree for the claim | The bound holds (fact: single call site `llm.py:64`; I confirmed it in Round 1). It bounds spend, not the honesty of "passed". An agent that ships with its dry-run and limit tests (R-SAFE-3/4/5) skipped is bounded by nothing in Triumvirate. |
| architect | Fix sandbox parity, `.env` reachability, process-tree kill, two resume gaps, ledger/cache robustness before the pilot | Agree on 1-2, defer 3-5 to after the pilot | Parity and `.env` are must-haves and shared by every seat. The process-tree kill matters for Windows and I want it before the first *real agent* (whose tests may start a bot), but the pilot spec can be written to spawn nothing; the stage-3 snapshot and ledger robustness are real defects with offline tests, but neither changes what the pilot can teach. I would accept them in B if time allows, and not delay the pilot for them. |
| architect | The one-minute probe on the owner's PC settles the pytest question for $0 | Agree, and it should be step one on the PC | It changes severity, not inclusion; `ensure_env` should install or verify pytest regardless, because the released agent's own `setup_and_test.bat` already does (`guides.py:143`) and the build-time sandbox should match it. |
| llm-eng | Honour `truncated` with one retry at a larger cap; reviewer answer must be a dict with findings or retried; no replay of unusable answers on plain `resume` | Agree, all three before the pilot | Each has a misbehaving-mock test. The reviewer-dict check is a gate-skip (S1, V46) of the same family as my item 6; the plain-`resume` replay turns the owner's only recovery action into a no-op (V47). The retry should write a ledger/event line so the pilot can tell a first-attempt cut-off from a retry. |
| llm-eng | WordCount under $3 is an acceptable pilot | Disagree as the pilot, accept as a smoke run | WordCount exercises none of venv/pip, dotenv, dry-run, mocked adapter (fact: ADDENDUM item 12). I will accept it as a $1-2 smoke run before the tier-1 pilot if the owner wants a known-size first bill; it does not count as evidence about the real agents (my Round 1 red line, unchanged). |
| security | Close the two accidental key paths, stop `backtest` and the released `.bat` running beside a filled `.env`, correct the guide; network guard in detect-and-log mode | Agree | The guide sentence at lines 395-396 is a "verified" claim with no test behind it, which is my red-line class as much as security's. The audit log the guard writes is also a test oracle I want: it tells me whether generated tests mocked their externals, which no gate checks today. |
| owner | Mock flag persisted; `resume` refuses to switch a mock run to paid; pre-build screen refuses when over limit; printed commands runnable; estimate-vs-actual at release | Agree on the first two and the last as must-haves; the pre-build refusal can wait | The mock-to-paid resume is quiet and not revealed by a successful build. The pre-build "OVER LIMIT" table costing stage 0 is loud and bounded to cents; the pilot would reveal it, so it can follow. |
| finance | Nine prices; weekly limit required for every model; estimate labelled uncalibrated with thinking counted; soft "estimate" budget; atomic reservation | Agree on the first three before the pilot; the soft budget and atomic reservation after | The soft budget's threshold cannot be set sensibly until one real ledger exists; the parallel-call race is $0.02 per turn today (fact: ADDENDUM item 11) and is a correctness fix, not a pilot blocker. |

## 3. Corrections accepted or disputed

- **Item 6 (test gate does not check that locked tests ran):** accepted; it is my finding, re-checked by the verifier
  (V40-V43). One sharpening: the verifier confirmed experiment C (zero held-out files) by reading only; my
  end-to-end reproduction stands as my report and I am content with that.
- **Item 4 (nested venv sees the base interpreter's packages):** accepted. I note the addendum's own labelling: the
  nested-venv behaviour is fact (three seats and the verifier), "pytest missing on the owner's PC" is an estimate
  until the probe runs. My fix (verify `import pytest` and install on failure) is correct in both cases.
- **Item 5 (truncation signal discarded; bare-array review; plain `resume` replays):** accepted. It raises the
  reviewer-dict check from "llm-eng's item" to a shared must-have for me, because it is a gate that passes on an
  answer it did not parse.
- **Item 12 (the bundled benchmarks exercise none of what the real agents need):** accepted; it is the basis of my
  pilot position in G2.
- **Item 3 (`.env` readable through the folder tree) and item 9 (two owner-facing commands run tests beside a live
  `.env`):** accepted; I did not find these in Round 1 and they change my order of work (G7): key paths go first,
  because the pilot runs generated code on the owner's PC with real keys present.
- **Item 8 (mock run resumed with the printed command uses paid providers):** accepted; quiet, cheap, offline-testable.
- **Item 10 (Claude thinking always on and uncounted):** accepted as fact from the vendor pages (V52). I treat the
  size of the bias as an estimate until the ledger exists, as the addendum does.
- **Item 13 (F3 timing 45-101 s):** accepted; my 72 s is inside the range. No effect on the action.
- **Nothing disputed.** One correction to my own Round 1: I listed a wrong-oracle re-authoring path (my fix 5) as
  "should have before the first real agent". The tally correctly places it in option C. I keep it out of B: whether
  wrong locked tests occur often enough to justify a new prompt and a lock re-hash is exactly what the pilot
  measures, and the maintainer is right that a prompt change without a real-output fixture is speculative.
  Experiment D still stands as the reason the owner must be told that "accept the risk in a note" currently does
  nothing (ADDENDUM item 6, "Also"); the text should be corrected in B even if the path is not built.

## 4. What would reverse this vote

- **To A (minimal patches):** someone shows an existing code path that blocks release when a locked acceptance or
  held-out test is skipped or not collected. I searched `pipeline.py`, `sandbox.py` and `workspace.py` and the
  verifier searched again (V40: grep for `failed_ids`, `skipped`); none exists. Short of that, I would accept A
  only with the gate fix, the mock flag and the reviewer-dict check added to it, at which point it is B with a
  shorter list, and I would call it that.
- **To C (full hardening):** the pilot shows the acceptance author cut off at a doubled cap, or more than one wrong
  locked test in a single build, or a locked test that is skipped by a real model's own `importorskip` despite the
  new gate's plain message. Any of those means the contract stage needs a structural change (chunked test
  authoring, a re-authoring path with a lock re-hash) before any real agent, and I would support that part of C.
- **Downgrade within B:** if the probe finds pytest in the owner's base Python, `demo_offline.bat` completes, and the
  pilot shows every locked test collected with 0 skipped, the venv/pip path working on Windows and actual cost
  inside the printed range, I move the truncation retry, the process-tree kill and the owner-facing text fixes to
  "before the first tier-2 agent" and support starting the travel companion immediately after the pilot.

## 5. Dissent to record

None on the vote: B carries six seats of seven (weighted 7 of 8). One point I want carried unweakened into the
recommendation, because it is where the majority could quietly drift toward the maintainer under schedule
pressure: **the execution-integrity gate is not optional in any option, including A.** Without it, every success
measure in the dossier that rests on "tested" (measure 1, the dry-run and limit requirements for the grocery and
trading agents, the release manifest) is unsupported by evidence, on every build, regardless of what the real
models do. It costs 2-3 hours and has four ready-made regression tests. If the recommendation lists one change
as non-negotiable, it should be this one, with the sandbox pytest fix and the `.env` path beside it.

## 6. Answers to G1-G7

**G1. Scope: each item in B beyond A.**

| Item | Before the first paid build? | Quiet failure accepted by waiting |
|---|---|---|
| Execution-integrity gate (skipped/uncollected locked tests block; >=1 held-out file; truncated acceptance answer fails the stage; `tests/conftest.py` locked) | Must | Green release of an agent whose locked tests never ran; invisible in ledger and manifest |
| `truncated` recorded and named in escalations; no replay of truncated or unparseable answers on plain `resume` | Must (recording, naming, no-replay) | Owner's only recovery action is a free no-op; first failure undiagnosable |
| One retry at a larger cap on truncation | Should; include if the event is logged so the pilot can tell | None quiet; a wasted call at the same price |
| Reviewer answer must be a dict with `findings` or the call is retried | Must | Review gate passes on an unparsed answer; remediation skipped (V46) |
| `output_config.effort` for Anthropic roles; reasoning-inclusive caps; thinking counted in the estimate | Split: see G3 | Estimate low by an unmeasured amount; 600-700-token Claude calls may return no text |
| Mock flag in `state.json`; `resume` refuses to switch a mock run to paid | Must | Real money on a toy, with no screen telling the owner |
| `backtest` and released `setup_and_test.bat` never beside a filled `.env`; guide section 13 corrected | Must | Tests run with live credentials in cwd; the owner follows instructions when it happens |
| Pre-build screen refuses when a model is over its weekly limit or the cap is below the expected cost | Can wait | Loud, bounded to stage-0 spend (cents); the pilot reveals it |
| Every model in use must have a weekly limit | Must (15 minutes) | A new model id is uncapped weekly; the first OpenAI id change triggers it |
| Estimate-versus-actual at release and in `COST_REPORT.txt` | Must before the pilot | The pilot is the calibration point; without the line the owner cannot read it |
| Printed commands runnable as printed on Windows | Should; text-only changes first | Owner stuck at the Interrupted screen; cheap, no quiet failure |

To the question put to the maintainer (which of my four gate experiments and the owner's mock-to-paid resume it
would leave open): none of the five is revealed by a successful build, and each has a fix of under an hour with an
offline test. I would ask the maintainer seat to name which it leaves open and what evidence a green pilot would
provide about it; I cannot construct any.

**G2. The pilot spec.** A tier-1 spec with one third-party dependency and one mocked external adapter, not
WordCount. Concretely (proposal, not a fact about the code): a "webhook notifier" that reads `WEBHOOK_URL` from
`.env`, posts a short message with `requests`, prints instead of posting when `DRY_RUN=1`, and halts on a STOP
file; `dependencies: ["requests", "python-dotenv"]`, `side_effect_tier: 1`, so R-SAFE-3/4 apply and the acceptance
tests must mock the HTTP call. That one spec exercises venv/pip, the nested-interpreter pytest fix, the dotenv
walk-up against the sentinel `.env`, the dry-run requirement, a mocked adapter, and the network audit log, in one
$3-capped run. Who writes it: the assistant, as a bundled `benchmarks/*.json`, so `improve auto` can reuse it and
so it stays versioned with the code; the mock provider does not need a second script for it (the mock would play
WordCount regardless, ADDENDUM item 13), and that is acceptable because this spec's purpose is the real run.
If the owner wants a known-size first bill, a $1-2 WordCount smoke run may precede it; it does not replace it.
Pass criteria read from the pilot, decided now: all locked tests collected, 0 skipped, >=1 held-out file; venv
created and `requests` importable inside it; sentinel `.env` found by dotenv and the real key not loaded; no
non-loopback connection attempt in the audit log; actual cost inside the printed range; no escalation the owner
cannot act on from the screen.

**G3. Claude thinking.** Send `output_config.effort` for Anthropic roles, but set it to today's vendor defaults for
the pilot (Opus medium, Sonnet high, Haiku medium; fact from V52), so the ledger measures what v1.0 was already
paying for while making it explicit and tunable; raise only the caps that are below 2,000 tokens (council_claude
700, lesson_distiller 600) because a call that returns no visible text is a defect, not a measurement; count
thinking in the estimate at the estimator's own constants and label the result uncalibrated. The larger caps for
the acceptance author, reviewer and debugger wait for the pilot. This gives the maintainer its "designed system"
ledger for the roles that matter and gives llm-eng the control it needs. What I need in the ledger to set the caps
afterwards: per call, output tokens, visible text length, `truncated`, and the role; from that the thinking share
per role and the cut-off rate per role are one script.

**G4. Network guard.** Default **audit** (detect-and-log) before the first paid build, since security has a
prototype; **block** only after three builds show the false-positive rate is zero. Reasons from this seat: block
mode before any real-model run produces failures we cannot yet classify (a refused `getaddrinfo` inside a
library's import path would look like a code defect at Opus prices), the Windows Proactor caveat means block mode
is not a boundary anyway (security's own caveat), and the audit log is the measurement security asked for and the
test oracle I want. The audit log should be read as part of the pilot's pass criteria (G2). For the trading
agent's backtest, block mode from the start regardless, because the harm is asymmetric.

**G5. Test-gate integrity.** No seat argued against it, and the maintainer did not examine it. It belongs in
option A as well as B: it meets the maintainer's own inclusion criterion (not revealed by a cheap first build;
cheap and offline-testable), and without it "passed" is a word, not a result. If option A is recommended in any
form, it must include this item.

**G6. Risks the owner must accept, in words and where.** I endorse security's residual-risk text and the owner's
list, and add one sentence from my seat for the guide's "Honest limitations" and the first-paid-build confirmation
prompt (shown once, acknowledgement recorded in `RunState` so resume does not re-ask): *"'Tested' means the
acceptance and hidden tests the models wrote were run on your PC against the generated code and passed. It does
not mean the agent is good, that the tests are the right tests, or that it will behave the same with real
services; the first run of any agent that spends money or sends messages must be in dry-run."* Also to be said
before the pilot, once, on screen: the estimate has never been checked against a real bill and probably
undercounts Claude; generated code runs on this PC with file and network access during tests; the hard stop is the
$15 run cap; Windows behaviour is untested until setup runs. Both places: the guide for reference, the prompt
because the owner does not re-read guides.

**G7. Order of work for the assistant.** Ordered by: what makes the pilot's result readable first, what makes it
safe to run next, then polish; each block ends with its tests green.

1. **Keys and truth (about 1.5 h):** `runs_dir` out from under `.env` plus sentinel `.env` in `run_dir`; guide
   lines 395-396 and the `sandbox.py` docstring corrected; `backtest` copies the agent out before running; released
   `setup_and_test.bat` sets `DRY_RUN=1`; canary tests in `tests/`.
2. **Sandbox parity (under 1 h):** `ensure_env` verifies `import pytest` and installs it on failure; config comment
   fixed; unit test capturing the pip command.
3. **Execution-integrity gate (2-3 h):** `parse_junit` records executed and skipped ids; locked inventory compared
   in `run_dev_checks`, `run_full_suite`, `stage_release`; `stage_contract` rejects non-`test_*.py` names, requires
   >=1 held-out file, fails on `parsed.incomplete`; `tests/conftest.py` locked; the "accept the risk in a note"
   sentence removed; experiments A-D and the conftest probe as e2e tests.
4. **Money (1 h):** nine OpenAI prices; weekly limit required for every model in use; estimate labelled
   uncalibrated with thinking counted; estimate-versus-actual line at release and in `COST_REPORT.txt`; mock-run
   label corrected.
5. **Mock stays mock (30 min):** mock flag in `state.json`; `resume` refuses to switch; printed resume command
   includes `--mock` for mock runs.
6. **Integration (2 h):** `truncated` recorded, named in escalations, one logged retry; reviewer answer must be a
   dict with findings; no replay of unusable answers on plain `resume`; raw output written on escalation.
7. **Thinking (1 h):** `output_config.effort` at vendor defaults; sub-2,000 caps raised; adapter test asserts the
   field.
8. **Owner text and ping (1 h):** `doctor --ping` for every model in use with each role's parameters and a
   truncation/parse status; `python -m triumvirate` in every printed message; run id in the Interrupted message;
   `--mock` placement in the README; setup `.bat` reports its own test result.
9. **Network audit (45 min, security's prototype):** `sitecustomize` in detect-and-log mode for pytest and
   backtest runs, writing `reports/sandbox_audit.jsonl`.
10. **Pilot spec (30 min):** the tier-1 benchmark from G2, bundled.

Then on the owner's PC, in order: the one-minute probe; `setup_triumvirate.bat` and `demo_offline.bat`; the
all-model ping (under $0.05); optionally WordCount at $2; the tier-1 pilot at $3; read the ledger, the gate's
collected/skipped counts, the audit log and the estimate-versus-actual line against the G2 pass criteria; only then
the travel companion, in dry-run. Blocks 1-3 and 5 are the ones I would not let the pilot start without; 4 and 6-8
make the pilot readable and should ship with it; 9-10 are small and needed for the pilot to teach anything about
the real agents. Everything in option C waits for the pilot's outputs as fixtures.
