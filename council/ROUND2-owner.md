# ROUND 2: Non-expert owner-operator on Windows (end user) (owner)

**Read:** ROUND1-TALLY.md, every ADDENDUM-01*, and all Round 1 reports.

**Vote:** B
**Changed from round 1:** no
**Confidence:** high

(The vote letter is unchanged: my Round 1 position is the tally's B. One part of my position did change and I name the
cause here so it is on the record: in Round 1 I wanted the pilot to be the bundled WordCount benchmark; I now want a
tier-1 spec with one third-party dependency and one mocked adapter, because of ADDENDUM item 12 (both bundled benchmarks
have `dependencies: []`, tier 0) read together with item 4 (the venv/pip path every one of my real agents needs has
never executed anywhere). Section 6, G2, has the detail.)

## 1. Vote and reason

I am the seat that pays every bill, double-clicks the .bat files, reads the escalation screen and cannot read Python. My
mandate is "it works and I understand what it did", predictable cost, no surprise bills, no agent spending money on its
own, and no code editing. Against that mandate, option B is the smallest option that is honest with me. A is not, and C
delays my agents for things nobody has seen a real model do.

1. **A fails my mandate on three points that a successful first build would not reveal.** These are facts from the
   addendum and the seat reports, each reproduced offline and confirmed by the verifier:
   - "AGENT READY" can be printed for an agent whose locked tests never ran (ADDENDUM item 6; qa-lead experiments A-C and
     the `conftest.py` probe, verifier-confirmed). Nothing on my screen distinguishes that from a real pass. For my grocery
     agent that could mean the dry-run and limit tests (R-SAFE-3/4/5) never executed and I would not know.
   - A demo run resumed with the printed command spends real money finishing a pretend agent (ADDENDUM item 8, my own
     finding, verifier V44 confirmed by reading). Nothing on screen tells me the run changed from free to paid.
   - The one safety sentence the guide gives me about my keys is false in effect (ADDENDUM item 3; guide lines 395-396),
     and two commands the guide tells me to run "any time" run generated tests next to a live `.env` (item 9). My crypto
     agent is live on this PC (fact: dossier §2). "An agent that spends money unexpectedly" is my red line.
   Option A as written in the tally fixes the `.env` folder layout but leaves all three of the above open. The
   maintainer's bound of about $16.50 per run (estimate, F9 arithmetic, verifier V32) caps the money; it does not cap the
   trust. If the first "AGENT READY" is hollow I will build the travel companion on top of it.

2. **C is not justified from my seat.** Every seat rejected rework (fact: tally §B). The items in tally option C are each
   defended by one seat as a good idea, and none of them is something I can see on my screen or that any seat showed would
   fail the pilot. I will say in section 6 which of them I want before my *real* agents, which is a different gate from
   "before the pilot".

3. **B's cost to me is one to two days of waiting and zero dollars** (estimate: the tally's 1.5-2.5 days of assistant
   time; verifier V85 notes the seat effort figures are uncheckable estimates). Its benefit is that every stop I am
   likely to hit in the first weeks is one I can act on from the screen, and that the first paid build measures a system I
   will actually run. I accept that trade. My condition is a time box: if B runs past about two and a half days, the
   assistant ships the floor in section 6 (G7, blocks 1 and 2) and the pilot goes ahead; the rest waits for the ledger.
   Scope creep by the assistant that wrote v1.0 is the risk I fear most under B, and a fixed list with a `--mock`-runnable
   test per item is my guard against it.

4. **Why the vote is conditional on D being a real rehearsal.** The tally's B includes the pilot. I now hold that a
   WordCount pilot would confirm the eight models answer and give me one cost number, and nothing else my real agents
   need (fact: ADDENDUM item 12). Section 6 G2 says what I want instead and who writes it.

## 2. Response to other members

| Member | Point | Agree / disagree | Why |
|---|---|---|---|
| maintainer | The downside of shipping is bounded by code at about $15 + $1.50 + one call | Agree on the arithmetic, disagree on the conclusion | The bound is per run and is money. My losses are also time and trust, and the maintainer's own card says it "loses if shipping as-is burns the owner's trust or money". A hollow "AGENT READY" (ADDENDUM item 6) costs me nothing in that run and everything in the next three. |
| maintainer | "Everything else waits for the first build's ledger and raw outputs" | Disagree for three named items | The ledger and cache of a *successful* build cannot show: (a) that locked tests were skipped or never collected (qa-lead A-C; the gate printed "passed"); (b) that a mock run became a paid one (the ledger records cost, not intent; I would read it as the cost of a build I chose); (c) a review that recorded zero findings from a bare JSON array (llm-eng S1; pipeline.py:646-654) - the ledger shows one cheap reviewer call and a clean stage. These are exactly the failures "the first real build would not have revealed for under $5", which is the maintainer's own test. The maintainer's report predates item 6 and did not examine it (fact: tally §D.5). |
| maintainer | Two patches (pytest in sandbox venv; `runs_dir` out from under `.env`), nine prices, all-model ping | Agree, fully | These are the core of my block 1 too. The maintainer found the two patches I could not have found; I found the two traps (items 7, 8) the maintainer's reading did not. Both lists are needed. |
| maintainer | Changing caps and parameters means the pilot measures a patched system, not v1.0 | Disagree | I will never run v1.0 as designed; I will run whatever ships after this council. A measurement of a configuration I am about to abandon is not calibration for me. What I need from the ledger is in G3. |
| qa-lead | "Passed" must mean every locked test was collected and ran; must-have before any paid build | Agree | This is the single item that most directly protects "it works and I understand what it did". I want it printed on the release screen as counts (collected, ran, skipped) so I can see it, not only enforced. |
| qa-lead | The pilot must be dependency-bearing and tier 1; WordCount is not evidence about the real agents | Agree; this changed my Round 1 choice | ADDENDUM item 12. See G2. |
| qa-lead | Wrong-oracle re-authoring path (fix 5) before the first real agent | Partly disagree | 2-4 hours for a failure nobody has yet seen on a real model. Before the pilot I want only the honest version of the escalation text ("this locked test may be wrong; your assistant must decide; `resume --note` alone cannot close it"), because the current text sends me to a dead end (ADDENDUM item 6, "accept the risk in a note" has no code behind it). The re-authoring path ships when the pilot or the first real agent hits the case. |
| security | The guide sentence about keys is false and must be corrected before any build; `backtest` and the released `.bat` must not run tests beside a filled `.env` | Agree, and I move these up | My trading agent is on this PC. Correcting ten lines of guide text and making `backtest` copy the agent out before running are the two cheapest things on the whole list measured against my worst outcome. |
| security | No-network guard before the first paid build; block mode | Agree on having it, disagree on the default | Audit (detect-and-log) first, with the audit result printed as one line on the release screen, block for tier 2. Reasons in G4. Security's own cheapest decisive step is an audit over three builds, which needs audit mode anyway. |
| security | About 1 build in 3 would load `.env` via dotenv | Neither; it is labelled an estimate and the addendum records it as unmeasured | The audit line in G4 is how it gets measured. I do not need the number to act: the sentinel `.env` and moved `runs_dir` are a config line and a few lines of code either way. |
| security | Owner-confirmed side-effect tier (one plain question) | Agree, but not before the pilot | The pilot's tier is fixed by its spec. Before my first real agent I want to be asked "will this agent spend money, place orders or send messages for you?" because today the model picks the tier that decides whether the dry-run and limit tests exist at all (ADDENDUM item 14), and that is a decision that belongs to me. |
| llm-eng | Honour `truncated`; no replay of cached failures on plain `resume`; a review answer must be a dict with findings | Agree | Each of these turns a stop I cannot act on ("could not be read ... resume to retry", which replays for free and goes nowhere) into one I can. |
| llm-eng | WordCount under $3 as the pilot | I am moving off our shared Round 1 choice | ADDENDUM item 12. The spec in G2 keeps everything llm-eng wanted from WordCount (small, known shape, no real secrets) and adds the paths my agents need. |
| llm-eng | The 36-case parser hardening before the first build | Disagree for now | Take the dict-with-findings check and the lenient `<<<FILE: path>>>` header only; the rest after the pilot's cache files show which deviations real models actually produce (the maintainer is right that those files are the test fixtures). |
| finance | Estimate labelled uncalibrated with the hard ceiling beside it; estimate-vs-actual at release; weekly limit required for every model; pre-build refusal when over limit | Agree, all before the pilot | The pilot is my first calibration point; without the estimate-vs-actual line it calibrates nothing I can see. |
| finance | Soft "estimate" budget with a one-time acknowledgement | Agree, after the pilot and before the first real agent | It is a decision put to me, but a clear one and asked once. For the pilot the $3 cap plays that role. |
| architect | pytest into the agent venv; sentinel `.env`; the one-minute probe on my PC | Agree; I will run the probe and `demo_offline.bat` today | Both cost $0 and need only me at the keyboard; they run in parallel with the assistant's work (G7 block 0). |
| architect | Process-tree kill on timeout before the first paid build | Agree in substance, disagree on the gate | For the pilot (tier 1, no server, mocked adapter) I accept in writing that a hung test run is killed by closing the window, as the architect offered. Before the travel companion it is mandatory: that agent is a Discord bot, and a test that starts the bot is precisely the grandchild case (ADDENDUM item 15: indefinite hang on Windows, estimate). |

## 3. Corrections accepted or disputed

- **Item 3 (`.env` readable through the folder tree; guide says the opposite): accepted.** Reproduced by three seats and
  the verifier. It also corrects my own Round 1 §2, where I said the residual risk was only a credentials file inside an
  attached agent's folder; the bigger exposure is Triumvirate's own `.env`.
- **Item 4 (nested venv sees the base Python, not `.venv`; the path has never executed): accepted.** Whether my base
  Python has pytest is unknown to every seat (fact: addendum "disagreements"); I will run the architect's probe. Either
  result keeps the fix in; it changes only whether the first build would have failed loudly.
- **Item 6 (gate does not check the locked tests ran; "accept the risk in a note" has no code behind it): accepted.** This
  is new to me since Round 1 and is the strongest single reason I will not vote A.
- **Item 7 (`doctor --ping` covers three cheap models): accepted; my finding, verifier V48.**
- **Item 8 (mock run resumed with the printed command uses paid providers): accepted; my finding, verifier V44 (by reading).**
- **Item 9 (two owner-facing commands run tests beside a live `.env`): accepted.** New to me; raises the priority of the
  `backtest` and released-`.bat` fixes above where I had them.
- **Item 10 (Claude thinking always on, billed, absent from the estimate; chars/4 under-counts Claude input): accepted.**
  Direction is low; magnitude unmeasured (addendum "disagreements"). This is why "based on 0 real builds" must be on the
  estimate screen.
- **Item 12 (bundled benchmarks exercise none of the paths the real agents need): accepted, and it changes my pilot choice.**
- **Item 13 (mock label "figures show what a real run would cost" is about 15x low against the estimator's own number):
  accepted.** I ran the demo first and anchored on $0.08; the label should say the figure is simulated and far below a
  real run.
- **Item 14: accepted, including the verifier's correction of my count** (V73: seven printed strings plus one docstring,
  not six).
- **Disputed: none.** One framing note, not a dispute: item 11's statement that `build --spec` skips
  `confirm_if_estimate_over` means the path the pilot will use (`build --spec benchmarks\...`) has one confirmation, not
  two. I want the second applied there before the pilot (finance #7, ten minutes).

## 4. What would reverse this vote

- **To A:** someone shows an existing code path that (a) blocks release when a locked test is skipped or not collected and
  (b) refuses to resume a mock run with real providers. qa-lead searched `pipeline.py` and `sandbox.py` for (a) and found
  none; the verifier confirmed (b) by reading `cli.py:215-236`. Absent those, A is not available to this seat. A pytest
  probe result or a clean `demo_offline.bat` on Windows would not move me to A; they change the severity of item 4, not
  the existence of items 6 and 8.
- **To C:** the pilot's cache files show the delimiter protocol broken on more than one builder batch, or the acceptance
  author or reviewer cut off even at the doubled cap (llm-eng's and the maintainer's own criteria), or any run loses or
  corrupts state. Then I would support structured outputs or chunked test authoring before any tier-2 agent, and I would
  set the first real agent's cap at $5, not $15.
- **To a smaller B:** the probe finds pytest, `demo_offline.bat` completes, the all-model ping passes, and the pilot
  releases inside its printed range with the new gate reporting every locked test collected and 0 skipped. Then the items
  I list in G1 as "before the first real agent" stay there, and nothing more is added before the travel companion.

## 5. Dissent to record

None: this seat votes with the majority. Two things I want carried into the recommendation unweakened, because my seat
carries weight 2 and is the only one that pays:

1. **The B list is a floor with a ceiling, not an open door.** The items in G7 blocks 1 and 2 are the whole of what ships
   before the pilot. If the assistant proposes more, the answer is "after the ledger". If the time box runs out, block 1
   plus the gate, the truncation fix and the labels ship, and the pilot runs.
2. **Nothing in B may make me edit code or run a bare `triumvirate` command.** Every printed command must be runnable as
   printed on Windows, every stop must name the file and line to change or say outright "paste ESCALATION.md to your
   assistant", and the risk-acceptance text in G6 must appear on screen once, not only in a guide I will not read end to end.

## 6. Answers to G1-G7

### G1. Scope: each item in option B beyond option A

| Item (tally option B) | Before the pilot? | If waited, the quiet failure I would be accepting |
|---|---|---|
| Execution-integrity gate (skipped or uncollected locked tests block; at least one held-out file; truncated acceptance answer fails the stage; `tests/conftest.py` locked); counts printed at release | **Yes** | A released agent whose contract tests never ran, shown to me as "AGENT READY". Not acceptable: the pilot's "passed" would then prove nothing. |
| `truncated` honoured in `Router.call` (one retry with a larger cap, then an escalation naming the cut-off); no replay of truncated or unparseable answers on plain `resume` | **Yes** | "Could not be read ... resume to retry" that replays for free forever; a second paid attempt at the same cap. Not acceptable: it is the one stop I cannot act on at all. |
| Reviewer answer must be a dict with findings or the call is retried | **Yes** (small) | A review stage silently skipped. |
| `output_config.effort` for Anthropic roles, reasoning-inclusive caps, estimate counts thinking | **Yes**, see G3 | Council Claude seat returning no visible text at 700 tokens; estimate about 30% low on Claude lines (estimate, ADDENDUM item 10). |
| Mock flag in `state.json`; `resume` refuses to switch a mock run to paid providers; printed resume line carries `--mock` | **Yes** | Real money spent finishing a demo. My own finding; not acceptable. |
| `backtest` and released `setup_and_test.bat` never run tests beside a filled `.env`; guide §13 corrected | **Yes** | For the pilot: none (fake URL, no real keys). For the trading agent: an order placed by a test. I move it before the pilot because it is under an hour and the guide text is ten minutes. |
| Pre-build screen refuses when a needed model is over its weekly limit or the run cap is below the expected cost | **Yes** | Stage 0 paid for a build the program already knew would stop (my Round 1 §1.3). |
| Every model in use must have a weekly limit (`config.validate`) | **Yes** (minutes) | A newly added model with no weekly cap. |
| Estimate-versus-actual at release and in `COST_REPORT.txt`; estimate screen says "based on 0 real builds"; hard ceiling beside it; mock label corrected | **Yes** | The pilot gives me a cost figure with nothing to compare it to; I keep trusting an uncalibrated number. |
| Printed commands runnable as printed on Windows; run id in the Interrupted message; one sentence saying where to type; README `--mock` placement | **Yes** | I cannot resume the pilot without my assistant. |
| Provider errors sorted into key rejected / request or model rejected / busy or offline | **Yes** (should; small) | A rejected model id after the OpenAI changes (ADDENDUM item 1) sends me to "check your internet connection". |

Items from tally option C, and where I put them: process-tree kill on timeout, owner-confirmed side-effect tier, soft
"estimate" budget with one-time acknowledgement, and the honest wrong-oracle escalation text: **before the first real
agent** (the travel companion), not before the pilot. Stage-3 snapshot persistence, hypothesis recorded before edit,
ledger tolerant of a truncated line, cache lookup before the budget check, run lock, the rest of the parser hardening,
acceptance re-authoring path, atomic budget reservation, `improve auto` session budget (before the first `improve auto`),
dependency allowlist, key-literal redaction, conversation checkpoints: **after the pilot, decided from its ledger.** The
quiet failures I accept by waiting on those: a verifier shown "(no changes)" after a transient error and resume; a lost
debug record; a crash mid-write making `status` traceback; a $0.02 parallel over-spend per conversation turn; a wrong
locked test needing my assistant rather than the pipeline. All of these are loud or cheap, and all of them I can describe
to my assistant from the screen.

### G2. The pilot spec

**A tier-1 spec with one third-party dependency and one mocked external adapter, not WordCount.** Reason: fact, ADDENDUM
item 12 - both bundled benchmarks are tier 0 with no dependencies, so a WordCount pilot exercises none of venv creation,
`pip install`, dotenv, the dry-run and limit requirements, or a mocked adapter, and all three of my real agents need all
of them. It keeps what I wanted from WordCount: small, known shape, no real secrets, no real network.

- **Shape (my proposal; the assistant writes it):** a "webhook notifier" or "price alert" toy: reads one setting from
  `.env` (a fake webhook URL), uses one small real package (for example `requests` or `python-dotenv`), posts a message
  through an adapter that must refuse real calls when `DRY_RUN=1`, with a tiny backtest over a bundled CSV. Tier 1 so
  R-SAFE-3/4 apply. Under ten requirements so the acceptance suite stays inside the cap.
- **Who writes it:** the assistant, as a spec JSON, in the same session, before the Windows steps. Not me: writing a spec
  by hand is code editing in all but name.
- **Bundled benchmark:** yes, add it as `benchmarks/<name>.json` beside the other two, so `improve auto` can reuse it and so
  the build command is one line I can type: `start_triumvirate.bat build --spec benchmarks\<name>.json`. If a bundled
  spec needs a schema change, bundle it anyway; a one-off file on my PC is a file I will lose.
- **Cap:** $3 if the printed high estimate (after G3's changes) is under $3, otherwise $4. Estimate: the medium benchmark
  recomputes to about $1.44 with thinking counted (ADDENDUM item 10); a tier-1 spec adds safety requirements and test
  tokens, so I expect $1.50-2.50 and a high figure near $3-4. Assumption: no truncation retries.
- **Order on my PC:** `setup_triumvirate.bat` (fixed to say in words whether its tests passed), the one-minute pytest probe,
  `demo_offline.bat`, `doctor --ping` for all models (must print eight "ok" lines), then the pilot. If any ping line says
  FAILED, no build.

### G3. Claude thinking and caps

**Ship `output_config.effort` for the Anthropic roles, the reasoning-inclusive caps, and the estimate counting thinking
before the pilot.** My reasons: (1) I will never run v1.0's parameters again after this council, so a ledger of them is not
calibration of anything I own; (2) a cap that is too small costs me a wasted call and an escalation I cannot read, while
a cap that is larger costs nothing unless used (fact: the budget projection uses half the cap, `llm.py:51-53`, so the
larger caps raise the projection, not the bill; at a $3 pilot cap, half of 32,000 Terra tokens projects about $0.19 at
the corrected price - estimate, ADDENDUM item 1 prices); (3) the three vendors' own pages say reasoning sits inside the
cap (fact, ADDENDUM item 10), so the small Claude caps (700, 600) are a known defect, not a hypothesis.

Where I side with the maintainer: no prompt text changes before the pilot; parameters and caps only.

What I need to see in the ledger afterwards, in plain columns I can read or my assistant can: per call, model, role,
input tokens, output tokens, visible text length, `truncated` yes/no, cost; and at the bottom "estimated $X, actual $Y".
From that: the thinking share per Claude role (output tokens against visible text), whether any call was cut off, and
the actual-over-estimate ratio. Decision rule I will apply: if actual is inside the printed range and no call truncated,
caps stay; if any call truncated at the doubled cap, llm-eng's chunking question goes to the top before my first tier-2
agent; if actual exceeds the high figure, the estimator is re-based on this ledger before my real agents are estimated
(finance's rule, which I adopt).

### G4. Network guard

**Before the first paid build, in audit (detect-and-log) mode by default, with the result printed as one line on the
release screen; block mode becomes the default for any tier-2 build and before the trading agent is ever attached.**

- Why before the pilot: it is prototyped and offline-testable (security §3), and security's own cheapest decisive step
  (an audit over the first three builds) needs it running from build one. If the time box runs out it is the one block-2
  item I would let slip to "before the travel companion".
- Why audit, not block, first: block mode adds a new class of stop ("network disabled during Triumvirate tests") on a
  platform where the guard has never run, with a known Windows gap (Proactor literal-IP connections; estimate, security
  §6 caveat). During the pilot I do not want a guard problem and a model problem arriving as one escalation. In audit
  mode a hit is information; in block mode during the pilot it is a stop I cannot diagnose.
- My condition, without which audit mode is a log nobody reads: the release screen and `COST_REPORT.txt`'s neighbour print
  one line, "Sandbox audit: N network attempts, M file reads outside the workspace (details: reports\sandbox_audit.jsonl)".
  Zero and zero means I move on; anything else I paste to my assistant before the next build.
- Why block for tier 2: my red line is an agent that spends money unexpectedly; for a build whose tests touch an order
  adapter I would rather have a loud stop than a log entry.

### G5. Test-gate integrity

No seat argues against it, and I do not. It is not in tally option A as written, and that is the main reason A is not
available to me: a pilot run under A would print "passed" without meaning it. It belongs in the floor. I also want it
visible: the release screen says "acceptance N collected / N ran / 0 skipped; hidden M collected / M ran / 0 skipped".

### G6. What I must accept, in what words, and where

**Where:** both. (1) The User Guide's "Honest limitations" section and §13, corrected. (2) Once, on screen, before the
first paid call of the first paid build (and again the first time a tier-2 spec is confirmed), as a prompt that requires
typing `yes`; the acceptance is recorded in `memory/` with the date so it is not asked every build. Not in the pre-build
y/n, which I already click through, and not only in the guide, which I will not read end to end.

**The exact text I want to see (plain words, nothing else on the screen above the prompt):**

> Before your first paid build, five things you should know.
>
> 1. **Cost.** The estimate on the next screen has been checked against 0 real builds. It is probably low for the Claude
>    parts. The numbers that actually stop a build are the run cap ($15 unless you change it) and the weekly caps
>    ($77 in total). You will see "estimated vs actual" when the build finishes.
> 2. **Your keys and your PC.** Code written by the AI runs on this PC as you while it is being tested. Your API keys are
>    removed from its environment, but it can read your files and use your internet connection. Triumvirate blocks the
>    common accidents and three companies' models check each other; nothing stops code that is written to misbehave.
>    Keep your trading agent's passwords outside the C:\AI Agent folder tree. A second Windows user account for
>    Triumvirate is the only real wall Windows offers; it is optional.
> 3. **Packages.** The AI chooses Python packages and installs them from the public internet into a folder for each agent.
> 4. **When a build stops for quality reasons** (findings remain, tests still fail), the screen will give you evidence you
>    cannot judge alone. Paste ESCALATION.md to your AI assistant. Money, key and limit stops you can fix yourself; the
>    screen names the file and line.
> 5. **Windows.** Triumvirate has never run on a Windows PC before yours. Run demo_offline.bat first (free). If a test
>    run hangs, closing the window is safe; progress is saved.
>
> Type yes to continue, or anything else to stop: 

Two sentences in that text become false the moment the fixes land and must then be removed, not left: the second half of
item 2's first sentence about files (once `runs_dir` is moved and the sentinel `.env` exists, say "it can read files
outside Triumvirate's run folder"), and item 5's hang sentence (once the process-tree kill ships). I want the guide §13
sentence replaced with security's wording: "Keys are removed from the environment of every test; generated code still
runs as you, on your PC, and can read your files and use your network. Triumvirate blocks the common accidents; it cannot
stop code that is written to misbehave."

### G7. Order of work: one order for the assistant's day (and mine)

**Block 0 - me, at the PC, $0, in parallel with everything below:** run the architect's one-minute pytest probe and
report the result; run `setup_triumvirate.bat` and `demo_offline.bat` on Windows and paste any error. Set the monthly
spending limits in all three vendor consoles (finance's tip, promoted to a step). Move the trading agent's credentials
out of `C:\AI Agent\`.

**Block 1 - anything that makes a paid call wrong, dangerous or accidental (before any paid call; about half a day,
estimate):**
1. Nine OpenAI prices corrected; `doctor --ping` extended to every model in `models_in_use()` with each role's own
   parameters, printing model / ok or FAILED with the vendor's words / tokens / truncated / cost; `--mock` lists eight.
2. Mock flag in `state.json`; `resume` refuses to switch; printed resume lines carry `--mock`; every printed command is
   `python -m triumvirate ...`; run id in the Interrupted message; one sentence on where to type; README `--mock` placement.
3. `runs_dir` out from under `.env`, sentinel `.env` in the run folder, `.env` excluded from workspace listing and release
   copy; guide §13 and the `sandbox.py` docstring corrected; `backtest` copies the agent out before running; released
   `setup_and_test.bat` sets `DRY_RUN=1` and `TRIUMVIRATE_SANDBOX=1` before pytest.
4. pytest installed into the agent venv (and the config comment corrected).
5. Weekly limit required for every model in use; `build --spec` applies `confirm_if_estimate_over`.

**Block 2 - anything that makes "passed" or the estimate lie to me (before the pilot; about a day, estimate):**
6. Execution-integrity gate with counts printed at release (qa-lead fix 1, four regression tests from experiments A-C
   and the `conftest.py` probe).
7. `truncated` honoured; no replay on plain `resume`; reviewer answer must be a dict with findings; the lenient
   `<<<FILE: path>>>` header; raw output written beside ESCALATION.md on an unreadable answer.
8. `output_config.effort` for Anthropic roles; reasoning-inclusive caps; estimate counts thinking.
9. Pre-build screen refuses on OVER LIMIT or run cap below expected, one sentence above the prompt.
10. Labels: "based on 0 real builds" and the hard ceiling on the estimate screen; estimate-vs-actual at release and in
    `COST_REPORT.txt`; mock label corrected; demo banner says it always builds WordCount; `setup_triumvirate.bat` says in
    words whether the tests passed.
11. Provider errors sorted into three classes with a fitting recommendation; the wrong-oracle escalation text made honest.
12. The G6 acceptance prompt and guide text.
13. Network guard in audit mode with the one-line release summary (the one item allowed to slip to "before the travel
    companion" if the day runs out).

**Block 3 - the pilot:** the assistant writes the bundled tier-1 dependency-bearing spec (G2). On my PC, in order:
`setup_triumvirate.bat`, `demo_offline.bat`, `start_triumvirate.bat doctor --ping` (eight ok lines or stop), then the
pilot under its cap. Read the ledger against G3's decision rule and the audit line against G4.

**Block 4 - before the travel companion, decided from the pilot's ledger:** process-tree kill on timeout (the Discord bot
is the grandchild case), owner-confirmed side-effect tier, the soft "estimate" budget, and whatever the cache files show
the parsers actually need. Everything else in tally option C after that, or never.

The ordering rule behind the blocks, for the record: first what can cost or endanger me without my choosing it, then what
can lie to me about cost or quality, then the rehearsal, then the comforts. The first real agent starts only when I have
seen one real cost figure beside one real estimate, eight models answering, and a release screen whose test counts I can
read.
