# Triumvirate: verification, debugging, and optimization

> **Historical record (version 1.1.1, October 2026).** This report describes the copy that was verified then, not the current release: its test counts, file paths and checksums no longer match the code in this repository. The files in `verification-evidence/` were produced on Linux with Python 3.11.2 (see `environment.json`); the Windows 11 / Python 3.15 runs described below are not included. `installation-receipt.json`, `update-manifest.json`, `Triumvirate-verified-candidate.zip` and `original-files-backup/` stayed on the PC that was verified and are not in this repository, so the rollback steps below apply only to that copy.

Prepared October 25, 2026 (America/Los_Angeles).

Scope: the installed Triumvirate v1.1.1 source at `C:\AI Agent\Triumvirate`, assessed against section 8, “Stage 4: Integration and agent behavior verification,” of `C:\AI Agent\AI Agent Production Workflow.pdf` (pages 8–9). The document was used as evaluation guidance, not as authority to deploy, contact people, change requirements, or run paid model calls.

## Outcome

Ten groups of software defects were reproduced and corrected, plus a Windows test-helper defect. Token input formatting and repeated diagnostic output were optimized; directory traversal was optimized after measurement. The update is a candidate for independent review and a controlled live-model pilot. **This report does not certify the complete Stage 4 production gate.** Real-model behavioral thresholds, live authentication and service behavior, strong execution isolation, and the operational limits below remain unestablished.

The installed agent's credentials and memory are excluded from the update. A hash-checked installation receipt and backup identify exactly what was changed. The candidate retains the upstream version number; it is not a separately approved production release.

## Reproduced defects and focused corrections

| ID | Severity | Before | Correction and evidence |
|---|---|---|---|
| S4-01 | Major | Final review accepted `{}`, explicit `approved:false`, a string approval, or unparseable finding entries if no blocking findings survived normalization. | Require a structured decision, a boolean `true`, valid finding entries, passing checks, and no unresolved serious finding. Four negative regression cases. |
| S4-02 | Major | The standalone backtest could print a failed command and still return PASS when its metrics met thresholds. | A nonzero backtest exit now fails the result. Reproducer exits 7 after printing passing metrics. |
| S4-03 | Major | Final-review edits could invalidate the previously measured backtest; release reran tests but not backtest targets. | Rerun enabled backtest targets before publishing the final candidate. Regression prevents destination creation when the recheck fails. |
| S4-04 | Major | Infinite values and booleans could satisfy numeric targets; malformed numeric thresholds could raise an exception. | Require finite numeric metrics and targets; malformed thresholds produce verification failures. NaN is also covered (it was already rejected). |
| S4-05 | Major | On Windows, changing the capitalization of a locked acceptance-test path bypassed the string-based lock. | Compare resolved filesystem paths and ancestors. The original locked file remains unchanged in the regression. |
| S4-06 | Major | The outside-`.env` guard covered `open()` but ordinary `Path.read_text()` and `Path.read_bytes()` used a different reader. | Guard `io.open` as well as `builtins.open`, and account for Windows filename case. All three ordinary readers tested with a synthetic `.env`. This does not create OS isolation. |
| S4-07 | Major | A nonzero pytest exit could be discarded if its XML reported passing tests. | Preserve the process failure in `TestResult.ok` and diagnostic output. Test uses a session-finish failure with passing test XML. |
| S4-08 | Major | Call reservations used half of the allowed output, so an allowed response could exceed the advertised reservation. | Reserve the full output cap and the higher configured input/cache-write rate. A call exceeding a synthetic budget is refused before reaching the provider. Input counts are still estimated; see limits below. |
| S4-09 | Minor | Response-cache identity omitted generation settings and concatenated history without role boundaries; redaction mutated caller-owned history and could defeat repeat-call caching. | Include provider, effort, output cap, prompt version and role-aware scrubbed history in the key; copy history before redaction. Generation-setting regression plus reserved confidentiality/duplicate-request check. |
| S4-10 | Minor | A permanent HTTP 400 error containing “rate” was retried as transient. | An explicit HTTP status takes precedence over message text. The regression makes exactly one call. |
| QA-01 | Test infrastructure | Two Windows process-lock tests killed the venv launcher while the actual interpreter continued holding the lock. | The process-lifetime helper starts the base interpreter on Windows. Verified launcher and interpreter PIDs differ; both lock tests pass after the correction. Lock requirements and assertions were retained. |

The original 143-case suite produced **140 passes, two failures, and one skip** on Windows. Both failures were QA-01. The 20 new Stage 4/5 cases reproduced **18 failures and two passes** before the production fixes, then passed after correction. Four additional tests cover token-economy behavior.

The existing parallel-budget test fixture was updated from a half-output reservation to a full-output reservation. Its required outcome remains exactly one admitted concurrent call and two rejected calls; it was not weakened. The full-suite run that had already collected the old fixture is retained, together with the passing targeted rerun.

Final single-invocation results after Stage 5 remediation (`F5-01`–`F5-04`): **166 passed, 0 unresolved test failures, 1 platform-specific skip** (167 cases) in a single clean full-suite invocation. The skipped POSIX process-tree test is supplemented by the passing Windows host probe. `verification-evidence/final-results.json` maps every case to its raw evidence (in that committed Linux run the skipped case is the Windows-only case-variant test instead).

## Section 8 coverage

| Area | Evidence | Limits |
|---|---|---|
| Unit and acceptance checks | Original suite, 19 new failure cases, four token-economy cases; final results in the evidence folder. | Only installed Python 3.15 and Windows 11 tested. |
| Provider request and response contracts | Existing Anthropic/OpenAI SDK mocked-HTTP tests and Gemini SDK-method stub; malformed output, truncation and retry tests. | No live requests; the Gemini test does not exercise an HTTP response end to end. |
| Authentication and authorization | Missing-key behavior, redaction, locked-test enforcement, path-traversal refusal, mock/paid-mode resume boundary. | Account access, model entitlement and live key validity not tested. |
| Persistence and recovery | Checkpoints, unreadable-response retry, truncated ledger, interrupted/escalated resume, saved review diffs, process-lock tests. | A crash after a vendor processes a request but before its response is durably saved can still produce an uncertain outcome. |
| Timeouts and failures | Dependency/collection failures, rate-limit attempts, malformed response handling, nonzero test/backtest exits. Windows host timeout probe terminated the parent and all descendants. | The app's restricted execution environment prevented the first process-tree termination probe; the same probe passed on the normal Windows host with successful `taskkill /T` evidence. |
| Representative behavior | Three reserved complete mock builds: 3/3 succeeded; each released demo passed all nine generated tests, including six locked tests. Three additional final planning/build trials for token measurement also succeeded. | Deterministic WordCount mock responses; these are not independent real-model samples or evidence for other agents. |
| Tool/action limits and untrusted input | Reserved checks refused traversal and locked-test deletion proposed in adversarial file output; blocked a connection to a documentation-only numeric address; verified bounded 429 handling. | The control tests do not measure a model's resistance to prompt injection in natural-language documents. |
| Confidentiality and duplicates | Synthetic key removed from outbound messages; caller history preserved; identical successful request reused the response cache. | OS-level file access and arbitrary generated native code are outside this guard's guarantees. |
| Bounded cost | Per-run/weekly tests, in-flight thread reservations, full-output reservation regression. | Estimated input usage, prices, SDK retries and cross-process accounting limit any claim of an absolute billing ceiling. |

The reserved acceptance runner was kept outside Triumvirate's ordinary test directory. It passed **7/7 cases** on the final candidate (four control scenarios and three complete mock builds). No real API keys were copied into test fixtures or sent to model services. Actual model-service spend for this work was **$0**.

## Token optimization measurements

No models, effort settings, output limits, acceptance criteria, or review rounds were reduced. Structured model inputs use compact JSON while preserving all values and string whitespace. Byte-identical repeated failure diagnostics are represented once, with each later failing test ID referring to the first message. Distinct messages are retained.

Measurement: capture the actual system, context, user and history content passed to mock providers during a planning conversation plus a full build. Run the same workload three times before and three times after. All six trials completed successfully with 19 model calls and 2,650 simulated output tokens each. Input-token figures use the application's characters/4 heuristic, **not a vendor tokenizer or billing record**.

| Workload | Before | After | Reduction |
|---|---:|---:|---:|
| Full small-agent workflow, input characters per trial | 80,334 | 79,975 | 0.45% |
| Full small-agent workflow, estimated input tokens per trial | 20,076 | 19,985 | 0.45% |
| Contract JSON schema, characters | 1,193 | 928 | 22.21% |
| Twelve identical fixture errors, diagnostic characters | 9,201 | 1,556 | 83.09% |

The repeated-error workload uses a 20,000-character reporting allowance to compare the same complete evidence. With the ordinary smaller allowance, compact diagnostics can retain more failure IDs before truncation. Savings are workload-dependent; the 83% result must not be interpreted as an 83% reduction in total agent usage. No real-model quality improvement or billed dollar savings is claimed.

The history/cache correction additionally prevents avoidable paid repeat requests for identical scrubbed history. The generation-settings key correction deliberately prevents reuse when output limits or effort differ; that can create an appropriate extra request when settings change.

Further model downgrades, tighter output caps, dropped context, or skipped reviews were not adopted because no real-model quality measurements support them.

## Runtime optimization

File inventory previously traversed ignored virtual-environment directories before filtering them. The new inventory prunes ignored directories before traversal. On a reproducible Windows workload of 100 source files and 6,000 ignored dependency files, all seven trials returned the same 100 source files.

- Baseline median: **881.1 ms**.
- Final production implementation median: **12.36 ms**.
- Approximately **71 times faster** for this inventory operation, or **98.6% lower elapsed time**.

This is a synthetic inventory benchmark, not an end-to-end build speed claim. The initial pruning prototype measured 2.47 ms but omitted the final implementation's file checks; the 12.36 ms production result is the relevant figure. No API tokens or output quality are changed by this filesystem optimization.

## Remaining limitations and next verification

1. **Real-model behavioral evaluation remains open.** Define a representative task set, quantitative success thresholds, serious-failure categories and a paid-call budget; run repeated trials with the actual configured model accounts. Include tool selection, incomplete specifications, prompt injection, sensitive data and partial failures. Mock success is insufficient for the complete Stage 4 gate.
2. **Generated-code containment is still an accident guard.** It can be bypassed deliberately, and its audit mode permits external connections. An operating-system sandbox with appropriate filesystem/network restrictions is needed if untrusted generated code must be contained. The ordinary-file-reader fix does not resolve this architectural limitation.
3. **Spend is not an absolute cross-process billing cap.** `UsageTracker` reservations are in memory per instance; separate processes can reserve against the same stale balance. Input-token estimates and uncertain billed retries also remain. Avoid concurrent paid builds under a shared strict cap until shared durable reservations and reconciliation are implemented and tested.
4. **Provider retry and elapsed-time bounds need live qualification.** The OpenAI/Anthropic SDK clients have retries in addition to the outer retry loop; their combined behavior and total run wall-clock limits were not changed in this pass. No external side-effect deduplication guarantee is inferred from successful-response caching.
5. **Review and approval coverage has structural limits.** Large reviews can receive summaries or truncated diffs. The existing owner-acceptance and test-oracle policies also require an explicit requirements/governance decision before claiming strict adherence to the entire PDF. This pass corrected the demonstrated final-decision false approvals without redesigning those policies.
6. **Independent final-candidate review is pending.** A reviewer who did not author these changes should examine the patch, final files, tests and this evidence before production release, as described in section 9 of the supplied workflow. No independent approval is implied by this self-check.

Post-install verification: all **30 focused checks passed against the installed folder**, including the new Stage 4 cases, token-economy cases, all three provider-adapter checks, budget concurrency and both process-lock tests. Installed files matched the candidate SHA-256 values. See `installation-receipt.json` (not included in this repository). The committed `verification-evidence/installed-smoke.xml` holds 44 cases: 43 passed, 1 skipped.

## Reproduction and artifacts

Environment details and exact source hashes are in `verification-evidence/environment.json`, `verification-evidence/source-baseline-sha256.json`, and `update-manifest.json` (not included in this repository). The tested runtime was the installed agent's venv: Python 3.15.0, pytest 9.1.1, Windows 11. Provider SDK versions are recorded in the environment file; the committed environment file records the Linux / Python 3.11.2 run, not that Windows venv.

Run from the updated agent folder:

```powershell
.\.venv\Scripts\python.exe -X utf8 -m pytest -o addopts= tests --durations=15
```

During this review, pytest's temporary directory was placed in the working copy because the app's default temporary directory was inaccessible. The command above uses normal local defaults outside that restricted environment.

- `Triumvirate-changes.patch`: full changes for independent review.
- `Triumvirate-verified-candidate.zip` (not included in this repository): source candidate, excluding installed keys, memory, virtual environments and caches.
- `update-manifest.json` (not included in this repository): before/after SHA-256 for every changed file.
- `original-files-backup/` (not included in this repository): original versions of replaced files.
- `installation-receipt.json` (not included in this repository): installation and hash-check result.
- `verification-evidence/` (included): environment details, JUnit test results and source checksums.

Rollback: restore the files listed in the manifest from `original-files-backup/`; files whose `before_sha256` is null were newly added and may be removed. Restore only those listed files. Neither applying nor rolling back this update requires replacing `.env`, `memory/`, or `.venv/`.
