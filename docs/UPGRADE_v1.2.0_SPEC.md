# Triumvirate v1.2.0 — Upgrade Specification

**From:** v1.1.1 (installed October 26, 2026, 119+ tests passing)
**To:** v1.2.0
**Owner's brief (October 31, 2026):**

1. Minimise resource and token usage **without changing any pre-set usage maximum**
   (run cap, conversation cap, confirmation threshold, improve-session cap, weekly per-model limits).
2. Use more precise, more capable models for the **replies to the owner's prompts**, the **council
   reports** (the three advisors' notes) and the **overall synthesis** (the specification written from
   the conversation).
3. Add a **polished, professionally built, hypermodern user interface**.

Everything below is testable; each item names the module it lands in and the test that proves it.

---

## 0. Ground rules

- **No cap changes.** `[budget]`, `[weekly_limits_usd]`, `[limits]`, `[loops]` and `[sandbox]` keep the
  owner's current values byte-for-byte. New models get *no* weekly line unless the owner opts in.
- **No behaviour change for the command line.** Every existing command, batch file and screen keeps
  working; the web UI is an additional front end over the same engine.
- **Independence rules unchanged.** No model family reviews its own work.
- **Backwards compatible run folders.** v1.2.0 resumes v1.1.1 runs; `state.json` gains no required field.
- **Version:** `triumvirate/__init__.py` → `1.2.0`; `pyproject.toml` → `1.2.0`; guide and README updated.

---

## 1. Token and resource economy (caps untouched)

### 1.1 Planning conversation

| # | Change | Where | Saving (typical 15-turn conversation) |
|---|--------|-------|----------------------------------------|
| C1 | **Advisor gating.** A near-free triage (Claude Haiku 5.5, ≤300 output tokens) decides per turn whether the message needs the full council ("council") or is an answer/confirmation the synthesizer can absorb alone ("answer"). Turn 1 always convenes. Code-level fast paths (yes/no/number/skip, `/council`, `/quick`) need no call. `[conversation] advisors = "auto" \| "always" \| "never"` (default `auto`; `always` restores v1.1.1 behaviour). | `council.py`, new role `turn_triager`, prompt `triage.md` | ~40–60% of advisor calls removed; each removed turn saves three top-tier calls. |
| C2 | **Spec patches, not re-emission.** The synthesizer returns `spec_updates` (changed fields only) and `remove_fields` instead of the full `draft_spec` every turn. Triumvirate merges. | `council.py`, prompt `synthesizer.md` | Output tokens per turn fall from ~3–4k to ~0.5–1k. |
| C3 | **Bounded history.** Advisors and the synthesizer receive the last 12 owner statements verbatim (the draft spec carries the earlier ones); `last_reply` excerpt 1500 → 900 chars. The spec writer still receives *every* statement. | `council.py` | Input growth per turn becomes flat instead of linear. |
| C4 | **Cache-friendly ordering.** Attachment digest and system prompts are byte-stable across turns and placed first, so Anthropic (explicit `cache_control`), OpenAI (prefix cache + `prompt_cache_key`) and Gemini (implicit cache) can hit. Already the case in v1.1.1; v1.2 asserts it with a test (`test_v12_upgrade.py::test_advisor_context_is_byte_stable_across_turns`). | `providers/*`, `council.py` | Cached input is 5–10x cheaper than fresh input. |
| C5 | **`/council` and `/quick` commands** let the owner force or skip the advisors for the next message; the UI shows which happened. | `council.py`, UI | Owner control, no guesswork. |

### 1.2 Build pipeline

| # | Change | Where | Saving |
|---|--------|-------|--------|
| P1 | **Relevance-ranked fix context.** `relevant_files()` sends full text for files named in the failure/finding text (and in the previous round's apply errors) and their direct import neighbours (absolute and relative imports), then the rest of the package while the budget lasts; whatever does not fit is sent as a signature summary. Budget `[build] fix_context_chars` (default 60 000, was 80 000) is a soft budget: a file named in the failure is always sent whole even past it (correctness first). A summarised file cannot be rewritten, edited or deleted in that round (the model never saw its real text): `Workspace.apply` refuses, the refusal names the file, and the next round sends it in full; a file the model names in its NOTES is sent in full next round too. Small agents fit whole and lose nothing. | `pipeline.py`, `workspace.py` | 30–50% less input on self-fix, remediate and debug calls (the most repeated calls in a build). |
| P2 | **Repair before regenerate.** When a model's JSON cannot be parsed, or parses to the wrong shape, a cheap repairer (Claude Haiku 5.5, new role `json_repairer`) is asked to re-emit the same content as valid JSON **before** the expensive call is repeated. Guarantees: the expensive call's cache key stays the one an escalation forgets (so resume re-asks the right model); a successful repair is cached under that key (resume replays it free); a repairer that is busy, over its cap or cut off counts as a failed repair and the caller re-asks as in v1.1; a repair may not invent keys or hide a cut-off. Used in review, final review, coverage, resolution verification, planner, oracle, lessons and the conversation. | `llm.py` (`Router.json_from`), prompt `json_repair.md` | A failed Gemini 4 Argon review retry (~40k input tokens) becomes a ~$0.01 repair. |
| P3 | **Spend visibility.** Cost report gains "advisor turns skipped", "repairs" and "trimmed fix prompts" beside the existing total cache saving; the UI shows them live. | `report.py`, UI | Owner can see the economy working. |

### 1.3 What is *not* changed

- Builder, reviewer, remediator, debugger, final reviewer, acceptance author models and efforts (already strong; the council review tuned them).
- All loop counts, caps, timeouts and the network-guard default.
- The run-level response cache (resume never pays twice).

---

## 2. Model routing: precision where the owner reads the result

| Role | v1.1.1 | v1.2.0 | Effort | Why |
|------|--------|--------|--------|-----|
| `council_claude` | claude-sonnet-5-5 | **claude-opus-5-5** | medium | Council report |
| `council_gemini` | gemini-3.8-flash | **gemini-4-argon** | medium | Council report |
| `council_openai` | gpt-5.6-luna | **gpt-5.6-sol** | medium | Council report |
| `synthesizer` | claude-sonnet-5-5 | **claude-opus-5-5** | medium | The reply the owner reads each turn |
| `spec_writer` | claude-sonnet-5-5 (high) | **claude-opus-5-5** | high | Overall synthesis → the binding contract |
| `turn_triager` (new) | – | claude-haiku-5-5 | low | Decides council vs quick reply (≤ $0.001/turn) |
| `json_repairer` (new) | – | claude-haiku-5-5 | low | Repairs malformed JSON instead of re-running big calls |

- **Opt-in precision tier:** a ready-to-uncomment block in `config/triumvirate.toml` moves `spec_writer`
  to `claude-fable-5-1` ($10 / $50 per 1M tokens, cache read $0.25, cache write $12.50 — verified
  October 31, 2026). Pricing entry ships; the weekly line is commented out so no cap is added without
  the owner's say-so.
- Cost per conversation turn with these models **and** the economy measures above is modelled at
  ~$0.15–0.20 (vs ~$0.30 for the same models without them, vs ~$0.05 in v1.1.1). A 15-turn planning
  conversation lands around $2.50–3.00, inside the owner's $5.00 conversation cap.
- The pre-build estimate screen and the weekly table already use the configured roles, so they reflect
  the new routing automatically. The acknowledgement text's weekly total is computed, not hard-coded.

---

## 3. Web user interface

### 3.1 Architecture

- **Server:** `triumvirate/webui/server.py` — Python standard library only (`http.server`,
  `ThreadingHTTPServer`), bound to `127.0.0.1` on a free port. No new dependencies.
- **Security:** a per-launch random token must accompany every API call (`X-Triumvirate-Token`);
  the `Host` header must be loopback (blocks DNS-rebinding and cross-site requests from other pages).
  Nothing is reachable from the network.
- **Sessions:** `triumvirate/webui/sessions.py` runs a planning conversation or a build on a background
  thread through a `WebUI` adapter implementing the same `say/ask/confirm/status/data` interface as
  `ConsoleUI`. `ask` blocks the session thread until the browser answers; every message, question,
  stage change, estimate, escalation and release is an event in an ordered per-session log, streamed
  with Server-Sent Events (with plain polling as fallback).
- **Launcher:** `start_triumvirate_ui.bat` → `python -m triumvirate ui` (prints the URL, opens the
  browser). `--port`, `--no-browser` supported; `--mock` makes every session in that window a simulation
  (the page cannot switch it off).

### 3.2 Screens

1. **Overview** — version, this week's spend per model against limits (meter per model), recent runs
   with status/stage/cost, lessons learned count, calibration sentence, one-click actions (new
   conversation, simulation, usage, doctor).
2. **Plan** (conversation) — chat with Triumvirate; a live "who's in the room" strip showing whether the
   council convened or the synthesizer answered alone (and why); the draft spec as a side panel that
   updates as fields change; attachments (path field + list); `/`-commands as buttons; estimate card
   with stage/model breakdown and weekly impact; the exact confirmation prompts the engine asks
   (acknowledgement, tier question, "Begin building?") rendered as cards with buttons.
3. **Build** — the seven-stage track with the active stage glowing, live log, cost so far against the
   run cap (ring meter), per-model spend for this run, escalation card (reason, evidence, recommended
   next step) with a resume form (note, cap), release card (location, guide, checks, cost vs estimate).
4. **Runs** — every run folder: filter, open, read its documents (CONTRACT, REVIEW, VERIFICATION,
   ESCALATION, COST_REPORT, manifest), resume.
5. **Usage** — weekly spend per model, all-time by session, cache savings, advisor turns skipped.
6. **Learn** (self-improvement) — lessons, routing statistics, adopted overrides, rollback button;
   `improve auto` is launched only through the CLI (it is a $20 session; the UI explains).
7. **Settings** — read-only view of the roles/models/efforts, caps and limits with the path of the
   settings file and a button that opens it in Notepad (Windows has no default program for `.toml`
   files, so Notepad is named explicitly; no edits through the UI, so a typo can never break the file).

### 3.3 Visual direction

Dark graphite base with a faint grid, glass panels, one electric accent gradient (cyan → violet),
tabular numerals for money and tokens, 7-node stage track, ring meters, motion limited to state
changes and honouring `prefers-reduced-motion`. System font stack (Inter → Segoe UI Variable →
system-ui) so it needs no internet. Keyboard accessible; every control labelled.

### 3.4 Tests

- Server unit tests (in-process, mock mode): token enforcement, host check, overview JSON, session
  start → events → answer flow, SSE framing, run listing and document reads, resume.
- UI adapter tests: `ask` round-trip, `confirm` round-trip, ordering of events, cancellation.

---

## 4. Documentation

- `Triumvirate_User_Guide.txt` → version 1.2.0: new section "The web interface", updated sections 2,
  6, 8, 12, 13; new section "What changed in version 1.2".
- `README.md` updated.
- `CHANGELOG.md` added.
- This specification kept at `docs/UPGRADE_v1.2.0_SPEC.md`.

---

## 5. Installation and rollback

- v1.1.1 is archived as `backups/Triumvirate_v1.1.1_<date>.zip` (code, tests, config, docs, memory —
  never `.env` or `.venv`) before any file is replaced.
- v1.2.0 is written over `C:\AI Agent\Triumvirate` so the existing `.env`, `.venv`, `memory/` and
  shortcuts keep working. `setup_triumvirate.bat` is re-run by the owner once (it re-runs the tests on
  the PC; no new packages are needed).
- Rollback: unzip the backup over the folder.

---

## 6. Acceptance criteria

| ID | Criterion | Proof |
|----|-----------|-------|
| A1 | All v1.1.1 tests still pass (two environment-fragile tests made robust). | `pytest tests` |
| A2 | No value under `[budget]`, `[weekly_limits_usd]`, `[limits]`, `[loops]`, `[sandbox]` differs from the installed v1.1.1 file. | `test_v12_upgrade.py::test_caps_unchanged` |
| A3 | A "yes"/"2"/"skip" turn makes zero advisor calls; a new-feature turn convenes all three. | `test_v12_upgrade.py::test_advisor_gating` |
| A4 | The synthesizer's `spec_updates` are merged; `remove_fields` deletes; the draft never loses owner-stated fields. | `test_v12_upgrade.py::test_spec_patch_merge` |
| A5 | `relevant_files` returns full text for mentioned files and their imports and summaries for the rest, within budget; a summarised file cannot be overwritten from its summary. | `test_v12_upgrade.py::test_relevant_files_ranking`, `::test_summarised_files_cannot_be_rewritten_from_signatures` |
| A6 | Malformed JSON triggers one cheap repair call before any expensive re-call; after a failed repair the escalation forgets the expensive call's answer and resume re-asks it; a repairer-vendor failure falls back to the v1.1 re-ask. | `test_v12_upgrade.py::test_json_repair_before_rerun`, `::test_failed_repair_keeps_the_expensive_calls_cache_key`, `::test_repairer_vendor_failure_falls_back_to_reask` |
| A7 | Council/synthesizer/spec roles use the models in §2. | `test_v12_upgrade.py::test_routing` |
| A8 | Web server: rejects missing token and foreign Host; runs a full mock conversation and build to release through the API. | `test_webui.py` |
| A9 | Independent reviewer (fresh agent) finds no blocker, or every blocker/major it finds is fixed and re-verified. | `council/REVIEW_v1.2.0.md`, `council/REVIEW_v1.2.0_FIXES.md` |
