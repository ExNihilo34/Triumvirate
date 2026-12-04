# Independent review of Triumvirate v1.2.0 (candidate)

Reviewer: fresh agent, no part in the build. Date: October 31, 2026.
Candidate tree: `/home/claude/tri`; compared file-by-file (`diff -u`) against the installed v1.1.1 at
`/mnt/user-data/uploads/Triumvirate`. Test suite run on Python 3.13.18: **196 passed, 1 skipped, 0 failed**
(197 cases, as the changelog says). The web interface was driven with Playwright/Chromium against the
sandboxed server (`/home/claude/tvserve.sh`): no JavaScript errors on any screen. Every finding below was
reproduced with a script or is pinned to the exact lines; scripts are in `/tmp/rv/`.

## Verdict: FIX FIRST

The three owner requirements are met in substance: no value under `[budget]`, `[weekly_limits_usd]`, `[limits]`,
`[loops]` or `[sandbox]` differs from the installed file (verified by diff and by `test_caps_unchanged`); the five
planning roles use Opus 5.5 / Gemini 4 Argon / GPT-5.6 Sol; the web interface is real, local-only, token-protected
and well built. Cost safety holds: the two new paid calls (triage, JSON repair) go through `Router.call`, so they
are charged to the conversation budget, the run cap and the weekly limits like every other call, and there is no new
path that can spend outside those caps. But the JSON-repair feature introduces one regression that leaves a build
permanently stuck (resume replays the unreadable answer instead of re-asking, contrary to what the escalation tells
the owner) and two further defects that make builds fail or lose code in cases v1.1.1 handled. These are small,
local fixes in `llm.py` / `pipeline.py`; after them, plus a retest, this release can ship.

---

## Blocker

### B1. After a failed JSON repair, the escalation forgets the wrong cache entry; resume replays the broken expensive answer forever
- **Where:** `triumvirate/llm.py:194-195` (`json_from` calls `self.call("json_repairer", ...)`, which overwrites
  `self.last_cache_key` at `llm.py:122`); consumers of `last_cache_key`: `pipeline.py:346`, `:351` (`_run_stages`
  escalations), `:364-374` (`_save_raw_output`), `:961-966` (`stage_review` escalation).
- **What is wrong:** v1.1.1 escalated an unreadable answer with `forget_cache=<key of the expensive call>` so that
  `cmd_resume` (`cli.py:329-330`) drops it and the model is asked again. In v1.2.0 the repair call runs last, so
  `last_cache_key` is the *repairer's* key. The broken reviewer answer stays cached; on resume it is replayed, the
  repairer is re-asked (cheaply, with the same broken input), fails again, and the run escalates again - every time.
  `docs/last_unreadable_response.json` also receives the repairer's text, not the reviewer's. The escalation text
  ("Resume to retry (the model is asked again, not replayed)" / "Resume to retry the review") is therefore false.
  The same applies to the `OutputCutOff` path (`pipeline.py:342-346`) when the repairer itself is cut off.
- **Verified:** `/tmp/rv/exp_resume_loop.py` - full mock pipeline, reviewer returns prose, repairer cannot help:
  first run escalates at `review` (3 reviewer + 3 repair calls); `state.escalation.forget_cache` and
  `last_unreadable_response.json` both hold `role = json_repairer`; two successive resumes re-ask the reviewer
  **0** times and the repairer once each, and escalate again. `/tmp/rv/exp_forget.py` shows the key mismatch at
  router level. In v1.1.1 the same scenario re-asks the reviewer on every resume.
- **Fix:** in `json_from`, remember the primary key before the repair and restore it afterwards (success or
  failure): `primary = completion.meta.get("cache_key") or self.last_cache_key` ... `finally: self.last_cache_key =
  primary`. Make `_save_raw_output` use the same key. Add a test: broken primary + failing repair ->
  `router.last_cache_key == primary key`; and a pipeline test that an escalated review is re-asked on resume.

## Major

### M1. A failure of the *repairer's* vendor now fails stages that only needed a re-ask (new cross-vendor coupling)
- **Where:** `triumvirate/llm.py:194-195`; callers that catch only `ProtocolError`: `pipeline.py:949-954`
  (review), `:1335-1340` (final review), `:1074-1079`, `:1159-1164`, `:637-641`; `_run_stages` maps
  `WeeklyLimitExceeded` / `ProviderError` to escalations (`pipeline.py:331-341`).
- **What is wrong:** `json_from` does not guard the repair call. If Anthropic is overloaded, or Claude Haiku's
  $1.00 weekly line is exhausted (it is now shared by triage, repairs and the lesson distiller), a slightly
  malformed Gemini review raises `ProviderError` / `WeeklyLimitExceeded` out of `json_from`, the review loop's
  `except ProtocolError: continue` does not catch it, and the run escalates ("An AI vendor was busy" / "weekly
  limit ... claude-haiku-5-5") - although v1.1.1 would simply have asked Gemini again. The escalation names a
  model the owner did not associate with the review.
- **Verified:** `/tmp/rv/exp_repair_provider_error.py` - reviewer answers Python-repr "JSON", repairer raises
  `ProviderError("anthropic: 529 ...")`: run escalates at `review` with "An AI vendor was busy or unreachable",
  reviewer asked once. The `WeeklyLimitExceeded` path is identical by code (`usage.check` inside `self.call`).
- **Fix:** wrap the repair call: `except (ProviderError, WeeklyLimitExceeded, OutputCutOff): self._event(stage,
  "json_repair_failed", reason=...); raise ProtocolError(...)` so every caller falls back to its v1.1.1 re-ask path
  (keep `BudgetExceeded` propagating). Also exclude `turn_triager`/`json_repairer` from the `human_note` suffix
  (`llm.py:110-111`): a resume note like "accept F3" is appended to the repair prompt after "BROKEN ANSWER:".

### M2. Files sent as "signatures only" can be overwritten from the signatures; the promised "sent in full next round" is not implemented
- **Where:** `triumvirate/pipeline.py:490-541` (`relevant_files`; docstring `:491-497`; hint text `:533-534`);
  call sites `:866` (`relevant_files(report)`), `:1055` (`json.dumps(open_f) + report`), `:1242`
  (`failures + problems`), `:1380`; `workspace.py:131-140` (`apply` writes any `FILE` block unconditionally).
- **What is wrong:** the docstring and the in-prompt hint promise that if a model edits a summarised file "the apply
  error names it and the next round includes it in full (its name is in `text`)". None of the three fix loops puts
  apply errors into the `text` given to `relevant_files`: self-fix passes the test report only (apply errors go to
  the prompt as `apply_errors`, `:865`), remediation passes findings + report, debugging passes failures + backtest
  problems (`applied.errors` only lands in `debug_log`). Worse, the apply error itself says "resend the whole file
  or exact search text" (`workspace.py:157-158`); a model that obeys and resends a file it only saw as signatures
  replaces the real implementation with a reconstruction, and `apply` accepts it. With the budget lowered to 60 000
  chars and ranking that pushes unrelated package files to the end, summarised files are the normal case for a
  real agent (10-20 files), not the exception.
- **Verified:** by reading the four call sites and `Workspace.apply`; `/tmp/rv/exp_relfiles.py` shows a 1 200-char
  budget summarising three package files with the hint text present.
- **Fix:** (a) feed apply-error file names into the next round's `text` (self-fix: `report + "\n" + apply_errors`;
  remediate/debug: carry `applied.errors` into the next round), (b) have `relevant_files` also return the set of
  summarised paths and make the apply step refuse a `FILE` write to a path that was summarised in that round (error:
  "was sent as a summary; use EDIT, it will be sent in full next round"), (c) correct the docstring.

## Minor

### m1. Event-log truncation in `Session` produces duplicate sequence numbers; the browser then stops receiving events
- **Where:** `triumvirate/webui/sessions.py:90` (`seq = len(self.events) + 1`) with truncation at `:97-99`.
- **What:** after `MAX_EVENTS` (5 000) events, every new event gets `seq == 5001`; `events_since`/`wait_for_events`
  filter `seq > since`, so SSE and long-poll clients never see another event (including `ask`), and the UI appears
  frozen while the engine waits for an answer. A full mock conversation + build emits 79 events
  (`/tmp/rv/exp_count_events.py`), so this needs a very long session, but the code is simply wrong.
- **Verified:** `/tmp/rv/exp_seq.py` (MAX_EVENTS=20): seqs `[1, 7, ..., 21, 21, 21, 21, 21]`, `events_since(21) == []`.
- **Fix:** keep a monotonic `self._seq` counter.

### m2. `[conversation] advisors = "never"` still convenes the council on turn 1; three documents say it does not
- **Where:** `triumvirate/council.py:320-323` (first-turn rule precedes the `never` check);
  `config/triumvirate.toml:29`, `Triumvirate_User_Guide.txt:628`, `webui/static/app.js:277` ("only when you type
  /council"). `tests/test_v12_upgrade.py:133-137` asserts the code's behaviour.
- **Fix:** either test `never` before the first-turn rule, or change the three texts to "the first turn always
  convenes the advisors; afterwards only /council does".

### m3. "Open the settings file" relies on a `.toml` file association; the guide promises Notepad
- **Where:** `triumvirate/webui/server.py:326-332` (`os.startfile(path)`); `Triumvirate_User_Guide.txt:416`,
  `docs/UPGRADE_v1.2.0_SPEC.md:117-119`.
- **What:** Windows has no default handler for `.toml`; `ShellExecute` then fails and `os.startfile` raises
  `OSError [WinError 1155]`, which the UI shows as an error toast. Not reproducible on Linux (here the button
  returns "Open this file in a text editor."), stated from documented Windows behaviour.
- **Fix:** on Windows run `subprocess.Popen(["notepad.exe", str(path)])` (optionally try `os.startfile` first).

### m4. A running or waiting session is unreachable after a page reload on any page but its own
- **Where:** `webui/static/app.js:216-225` (`updateLiveRail` reads the in-memory `sessions` map only),
  `:228-284` (`viewOverview` ignores `ov.active_sessions`), `:794-799` (boot never calls `GET /api/sessions`).
- **Verified:** `/tmp/rv/ui_rail.py` - a conversation waiting for input; reload on Overview: rail hidden, overview
  text has no link, while `/api/overview.active_sessions` lists it. For a build the Builds page then offers
  "Resume this run", which fails on the run lock ("already being worked on by another Triumvirate window").
- **Fix:** seed `sessions` from `/api/sessions` at boot and render `ov.active_sessions` on the overview.

### m5. "Direct import neighbours" are not found for relative imports; `from . import x` is mis-parsed
- **Where:** `triumvirate/workspace.py:280-301` (`python_imports` returns `.util`, `..helpers` for
  `from .util import clean` / `from . import helpers`), `:304-309`; `pipeline.py:508-519` compares against dotted
  absolute names only.
- **Verified:** `/tmp/rv/exp_relfiles.py`: with relative imports, `util.py` and `helpers.py` (imported by the
  failing `core.py`) are summarised while they should rank right after it. Nothing is dropped, so this only weakens
  the token saving, but the spec/changelog/guide claim ("their direct imports in full") is only true for absolute
  imports, which the builder conventions do not require.
- **Fix:** resolve relative imports against the importing file's package before matching; fix the `..x` bug.

### m6. The repair path trusts the repairer's output completely; an empty synthesizer reply is now possible
- **Where:** `triumvirate/llm.py:198-210`; `council.py:384-393`.
- **What:** on the "wrong shape" path the repaired value is accepted as soon as `valid()` passes. A repairer that
  invents a missing `approved: true` or drops findings is not detected (`/tmp/rv/exp_valid.py`, case 1: a final
  review with one blocker becomes `{"findings": [], "approved": true}`). For the synthesizer, prose re-emitted as
  `{"text": ...}` yields `reply == ""` and the owner sees an empty "Triumvirate>" line (case 2); v1.1.1 fell back to
  the advisors' questions here. The prompt is the only guard.
- **Fix:** pass `valid=lambda v: isinstance(v, dict) and str(v.get("reply", "")).strip()` for the synthesizer; on the
  wrong-shape path require every top-level key of the repaired object to occur literally (`"key"`) in the original
  text, and treat a repairer `"truncated": true` as failure rather than returning it to callers that ignore it.

### m7. HTTP hygiene: rejected POST bodies are not consumed; a non-ASCII token crashes the handler thread
- **Where:** `triumvirate/webui/server.py:463-474` (401/403 before `_read_json`), `:387-389` (`compare_digest`).
- **Verified:** `/tmp/rv/exp_http.py`: a 401/403 POST followed by a valid GET on the same keep-alive connection ->
  `[401, 400]` / `[403, 400]` (the body is parsed as the next request); `?token=%C3%A9%C3%A9` -> `TypeError:
  comparing strings with non-ASCII characters` traceback printed in the owner's window, connection dropped.
  Local-only, no security impact; the browser never sends these in normal use.
- **Fix:** read and discard `Content-Length` bytes before rejecting; compare `token.encode()` against the token bytes
  inside a `try`.

### m8. Documentation and UI statements that are not true
- `docs/UPGRADE_v1.2.0_SPEC.md:48` (P3): "cache savings per model" - the cost report shows one total
  (`report.py:175`); the usage page likewise. Spec `:39` (C4): "now asserted by a test" - no new test asserts
  byte-stable prefixes across turns (`tests/test_v12_upgrade.py` has none; `test_token_economy.py` unchanged).
- `start_triumvirate_ui.bat:4`: "--mock (simulation only, free)" - `--mock` only pre-ticks the Simulation box
  (`server.py:625`, `app.js:9-13,325`); an unticked box starts a paid session from a `--mock` server.
- `webui/static/app.js:375`: "hard ceiling (run cap) - the only enforced number" - the weekly limits and the
  conversation cap are enforced too.
- `app.js:727`: "across N session(s)" uses `by_run.length`, which the API caps at 40 (`server.py:195`).
- `Triumvirate_User_Guide.txt:416`, spec `:117-119`: "opens the file in Notepad" (see m3); guide `:628`, toml `:29`,
  `app.js:277`: `"never"` wording (see m2). `pipeline.py:491-497` docstring (see M2).
- `docs/UPGRADE_v1.2.0_SPEC.md:148-153`, `README.md` "backups/" line, guide section 18 "Rolling back": the backup zip
  is an install-time promise; nothing in the tree creates it. Not wrong, but unverifiable here - the installer must
  do it before any file is replaced.

### m9. Tests: vacuous or missing assertions
- `tests/test_v12_upgrade.py:113` and `:325` end in `or True` (always pass). `tests/test_webui.py:224`
  (`== [] or isinstance(..., list)`) is vacuous; `test_static_files_and_security_headers` (`:102-109`) asserts no
  header. No test covers resume after a failed repair (B1), repairer-vendor failure (M1), a `FILE` write to a
  summarised path (M2), or sequence numbers after truncation (m1).
- The edits to `tests/test_round2_reconciliation.py` are justified: the routing assertion follows the owner's
  instruction, the run-cap test reads the owner's cap instead of a stale 15.0, and the CRLF skip only excludes the
  owner's one-off `resume_<run>.bat` scripts (one of which, `resume_T1_20261026-231334.bat`, is LF and is not a
  shipped launcher).

## Suggestions
- `webui/server.py:362`: `allow_reuse_address = True` (also the `http.server` default) plus the `SO_REUSEADDR`
  probe in `free_port` (`:602-609`) lets a second double-click of the launcher bind the same port on Windows
  (Windows `SO_REUSEADDR` semantics); the two servers then answer with different tokens. Consider
  `SO_EXCLUSIVEADDRUSE` on Windows, or probe without `SO_REUSEADDR`. Not reproducible on Linux.
- `pipeline.py:229-232`: `tmp.replace(path)` fails on Windows with `PermissionError` while another thread has
  `state.json` open; the web server reads it on the Builds/run pages. The window is microseconds, but a hit would
  turn into an "Unexpected error" escalation. A short retry loop in `RunState.save` removes it.
- `council.py:395-403`: when the synthesizer fails on an "answer" turn the owner is told to resend the message, but
  it is already in `self.statements`; the spec writer will see it twice.
- Simulation runs show their pretend dollars ($0.10, $0.11) in Recent builds, the session cost box and the release
  card; the "simulation" badge is the only hint. Consider "$0.00 (simulation)".
- `council.py:147,344`: `last_mode` is written and never read. `server.py:43,51`, `tests/test_v12_upgrade.py:12,16`:
  unused imports (pyflakes).
- `cli.py:538` (`doctor --ping`): the broad `except Exception` around `ui.say` would report a web Cancel as a failed
  ping and keep pinging; harmless (fractions of a cent) but `UserStop` should be re-raised.
- Economy counters (`json_repaired`, `fix_context_summarised`) are appended to `events.jsonl` again on every resume
  replay, so the "repairs" figure in the cost report inflates with resumes.
- `apply_spec_patch` replaces list fields whole; a synthesizer that sends only the *new* requirement drops the
  rest from the draft. The prompt says to send the full list; a size-drop warning (or id-wise merge for
  `requirements`) would make A4 ("the draft never loses owner-stated fields") hold in code rather than in the prompt.

---

## Checked and found sound
- **Caps:** `diff -u` of `config/triumvirate.toml` shows only additions (`[conversation]`, two roles, a pricing entry,
  `fix_context_chars`, comments); `[budget]`, `[weekly_limits_usd]`, `[limits]`, `[loops]`, `[sandbox]` are
  byte-identical; no weekly line added for `claude-fable-5-1`.
- **Routing:** council_claude/synthesizer/spec_writer = claude-opus-5-5 (spec_writer high), council_gemini =
  gemini-4-argon, council_openai = gpt-5.6-sol, triager/repairer = claude-haiku-5-5; pipeline roles unchanged.
- **Cost safety:** triage and repair calls go through `Router.call` (budget pre-check with reservation, weekly check,
  ledger, usage file); in the conversation the router's budget *is* the conversation `Budget` (`cli.py:161-162`) and
  `Council._json` adds the repair cost to `self.spent`; the run `Budget` starts at the conversation spend. The
  `BudgetExceeded` swallowed in `decide_mode` (`council.py:337`) is harmless: the advisors' own pre-checks raise
  before any call. No path spends outside the conversation cap, run cap or weekly limits; the web UI's per-build
  "cap" field is the existing `--cap` override and does not touch the settings file.
- **Thread safety:** `Budget`, `UsageTracker`, `Ledger` are locked; advisor threads only call `_call`/`_json` and read
  immutable turn data; the pipeline makes no parallel calls; `Session` uses one condition for events/pending/answers
  with no nested locking.
- **Older settings file:** the v1.1.1 toml loads without warnings; no triager -> "no triage model configured" and the
  council convenes; no repairer -> the old re-ask behaviour (`/tmp/rv/exp_oldcfg.py`, tests).
- **Spec patches / bounded history:** patch merge is correct and non-mutating; the whole-draft shape is still accepted;
  the spec writer receives every statement; prompts updated consistently (synthesizer, council_member, triage,
  json_repair).
- **Cancel:** `WebUI` raises `UserStop` cooperatively; `_run_stages` and `_start_build` treat it like Ctrl+C; a
  cancelled mock build left `status=interrupted, stage=build` and resumed to release through the API
  (`/tmp/rv/exp_cancel.py`).
- **Web server security:** 127.0.0.1 bind; `Host` must be loopback (`127.0.0.1.evil.com`, `localhost.evil.com`,
  empty -> 403); every `/api` call needs the per-launch token (header or query) via `compare_digest`; static names
  are whitelisted (`/../../etc/passwd` -> 404); run ids and document names are regex-checked; CSP
  `script-src 'self'`, `nosniff`, `no-referrer`, `no-store`; the token is removed from the URL after being stored in
  `sessionStorage`; Markdown rendering escapes before adding tags (no XSS from model-written documents).
- **HTTP/1.1:** every response carries `Content-Length` (two requests on one connection answered correctly); SSE
  sends `Connection: close`, `id:`/`data:` frames, pings every 15 s, ends on the session's `end` event; HEAD returns
  no body.
- **Front end:** no console errors on Overview, Plan, Session (conversation through release), Builds, Run, Spending,
  Lessons, Settings; replay on reload renders each message once; questions are rendered as cards with the exact
  prompt text; double-clicks on Yes/No/Send cannot queue a second answer (the card is removed before the request);
  the cost ring includes the conversation spend, consistent with how the run cap is enforced; keyboard access and
  `aria-current`/`aria-live`/`role=log` are present; `prefers-reduced-motion` honoured.
- **Windows:** `start_triumvirate_ui.bat` is CRLF and uses the venv like the other launchers; paths are passed as
  strings and displayed verbatim; `python -m triumvirate --mock ui` parses. Imports are clean under `-W error` on
  3.13; nothing used is deprecated for 3.14/3.15.
- **Versioning/packaging:** `__version__` and `pyproject.toml` are 1.2.0; `webui/static/*` added to package data;
  new prompts are covered by the existing `prompts/*.md` glob.
- **Reports:** `economy_summary`/`economy_lines` counts match the events the engine writes; `cmd_status` and the
  release report pass the event log.

---

## Second pass

Same reviewer, after the fixes recorded in `council/REVIEW_v1.2.0_FIXES.md`. Method: re-read every changed
module (`llm.py`, `pipeline.py`, `workspace.py`, `council.py`, `webui/sessions.py`, `webui/server.py`,
`webui/static/app.js`, `prompts/synthesizer.md`, config comment, docs, the two test files), re-ran the full suite
(**213 cases: 212 passed, 1 platform skip, 0 failed**, Python 3.13.18; pyflakes clean; `app.js` parses; imports
clean under `-W error`), re-ran my first-pass reproduction scripts unchanged against the new tree, drove every screen
with Playwright again (no console errors), and re-diffed `config/triumvirate.toml` against v1.1.1 (the caps are still
byte-identical; only the documented additions differ).

### Verdict: SHIP (after the three small residuals below, none of which is a blocker)

Every finding of the first pass is fixed as described, each by a test that fails on the old code, and I found no
regression from the fixes. Three small residuals remain - two are the same shape as M2 (a hole in the new
summarised-file guard and an instruction to the model that nothing implements), one is stale documentation.

### What the reproduction scripts show now

| Script | First pass | Second pass |
|---|---|---|
| `exp_forget.py` (B1, router level) | `last_cache_key` = repairer's; reviewer's broken answer still cached after `forget`; resume replayed it | `last_cache_key` = reviewer's; `forget` removes the reviewer's answer; resume re-asks the reviewer (`cached_response: False`) |
| `exp_resume_loop.py` (B1, full pipeline) | `forget_cache` and `last_unreadable_response.json` held the **repairer's** text; two resumes re-asked the reviewer 0 times | both hold the **reviewer's** text; each resume re-asks the reviewer once (the repair is replayed from cache because the broken text is identical) |
| `exp_repair_provider_error.py` (M1) | escalated "An AI vendor was busy" after one reviewer call | the repairer's `ProviderError` becomes a failed repair; the reviewer is re-asked 3 times and the run escalates with the v1.1 reason ("could not be read as a list of findings") |
| `exp_seq.py` (m1) | seqs `[... 21, 21, 21, 21, 21]`, `events_since(21) == []` | seqs `[1, 7, ..., 25]`, no duplicates, `events_since(21) == [22, 23, 24, 25]` |
| `exp_http.py` (m7) | rejected POST then GET -> `[401, 400]` / `[403, 400]`; non-ASCII token -> traceback, connection dropped | `[401, 200]` / `[403, 200]`; non-ASCII token -> `401`; no traceback in the server log |
| `ui_rail.py` (m4) | after a reload on Overview: rail hidden, no link to the waiting session | rail visible, overview shows "One session is in progress ... waiting for you" with a link |
| `exp_valid.py` (m6) | invented `approved: true` accepted; synthesizer `{"text": ...}` shown as an empty reply | the invented key is rejected (`ProtocolError`); at router level `{"text": ...}` still comes back, and `council.py:415-416` now treats a missing/empty `reply` as a failure and falls back (`test_synthesizer_without_a_reply_falls_back`) |
| `exp_relfiles.py` (m5) | `util.py`/`helpers.py` (relative imports of the failing file) ranked after unrelated files | ranked directly after the mentioned files, before `cli.py` |
| `exp_cancel.py` | cancel -> interrupted -> resume -> done | unchanged: cancel -> `interrupted`, resume session `done`, run `done` |
| `exp_oldcfg.py` | v1.1.1 settings file works | unchanged |

### Finding-by-finding

- **B1** fixed: `llm.py:193` captures `primary_key` from `completion.meta["cache_key"]`, the `finally` at `:241-243` restores
  it, and a successful repair is cached under that key (`:236-239`) so a resume replays valid JSON for free
  (`test_successful_repair_is_cached_under_the_expensive_key_for_resume`). Verified end to end above.
- **M1** fixed: `llm.py:210-215` turns `ProviderError` / `WeeklyLimitExceeded` / `OutputCutOff` from the repair call into
  `ProtocolError` with a `json_repair_failed` event; `BudgetExceeded` still propagates. `UTILITY_ROLES` (`llm.py:33,111`)
  keeps the owner's resume note out of the triage and repair prompts.
- **M2** fixed in substance: `Workspace.apply(summarised=...)` (`workspace.py:123-177`) refuses FILE and EDIT blocks for
  summarised files with an error naming the file; the self-fix, remediation and debugging loops feed apply errors into
  the next round's selection text (`pipeline.py:882`, `:1074`, `:1259-1266`); files named in the failure are always
  sent whole; a refused rewrite leads to the file in full next round (verified, `/tmp/rv/exp_notes_hint.py`). Two
  residuals, R1 and R2 below.
- **m1** fixed (`sessions.py:80,91-92`, monotonic `_seq`). **m2** fixed (`council.py:352-355`; comment, guide and
  overview text now say "never, from the first turn on"). **m3** fixed (`server.py:330-335`, `notepad.exe` by name on
  Windows; Linux path unchanged). **m4** fixed (`/api/overview.sessions`, `seedSessions` at boot and on every overview
  load, "in progress" notice). **m5** fixed (`workspace.py:294-318`, relative imports resolved against the importing
  module; `from . import x` -> `pkg.x`). **m6** fixed (key-presence check and `truncated` rejection on the wrong-shape
  path; synthesizer reply required). **m7** fixed (`_discard_body` before every rejection, bytes comparison in a `try`).
- **m8** fixed: spec P1/P2/P3/C4 rewritten to match the code; `--mock` on the server now forces every session to a
  simulation (`SessionManager._mock`, applied to chat/build/resume/doctor), the page shows it and disables the switch,
  and the launcher comment is now true; "the only enforced number" replaced; session count uses `sessions_total`;
  Notepad and `never` wording corrected. One stale count remains (R3).
- **m9** fixed: the `or True` and `== [] or isinstance` assertions are gone; the static-files test checks CSP, nosniff
  and no-store. The new tests are real: each asserts the behaviour that was broken (cache key after a failed repair,
  reviewer re-asked on resume, repairer failure -> `ProtocolError`, refused rewrite -> file in full next round,
  monotonic seqs, kept-alive connection after a 401, sessions listed for reloads, `never` policy, byte-stable advisor
  context for C4). Cosmetic: `test_escalated_review_is_reasked_on_resume_after_a_failed_repair` carries dead code
  (`primary_keys = {... for c in []}` / `del primary_keys`).
- **Suggestions** taken: `allow_reuse_address` off and no `SO_REUSEADDR` probe on Windows, with a plain message on a bind
  failure; `RunState.save` retries the replace on `PermissionError`; "Your message is kept" wording; "sim." marker and
  "simulated figures, nothing was charged" on the release card (seen in the screenshot); `UserStop` re-raised in
  `doctor --ping`; `requirements` merged by id with `remove_requirements` in the synthesizer prompt and the merge code;
  `last_mode` and unused imports removed. Not taken (and said so): economy counters on resume replays. Fine.

### Residuals (small; fix before installing if time allows)

- **R1 (minor)** `pipeline.py:549-550`: the summary block now tells the model "do not rewrite or edit this file this
  round; name it in your NOTES and it will be sent in full next round". Nothing implements the NOTES path: no loop puts
  the previous answer's NOTES into the next `relevant_files` text, so a model that follows the instruction never gets
  the file (verified: a NOTES-only answer leaves the file summarised in the next round), while the one route that does
  work - trying to edit it and being refused - is the one the text forbids. Either feed `parsed.sections.get("NOTES",
  "")` into the next round's text in the three loops (the file-name match already does the rest) or reword the hint
  to "if you must change it, issue the EDIT anyway: it is refused this round and sent in full next round". Also, the
  fix record says the final-review fix loop feeds apply errors; it does not (`pipeline.py:1396-1410`,
  `relevant_files(json.dumps(blocking))`) - low impact because findings carry locations, but the record overstates.
- **R2 (minor)** `workspace.py:179-187`: DELETE blocks are not covered by the `summarised` guard - a model may delete a
  file it saw only as signatures (verified: the file is gone, no error). Add the same refusal for deletes.
- **R3 (minor, docs)** Stale counts and routing text: `README.md:113` ("197 cases; 196 passed") and
  `Triumvirate_User_Guide.txt:920` ("197 offline tests") - the suite is 213 (212 + 1 skip). Guide section 4, lines
  125-127, 140-141 and 159-161, still describe v1.1 routing ("conversation advice and the specification (Claude Sonnet
  5.5)", "conversation advice (GPT-5.6 Luna)", "conversation advice (Gemini 3.8 Flash)"); in v1.2 the council seats are
  Opus 5.5 / Sol / Argon and the specification is Opus 5.5. I missed these lines in the first pass.
- **Notes, not defects:** `always_full` (`pipeline.py:543`) makes `fix_context_chars` a soft budget - every file whose
  name appears in the failure text is sent whole even past the limit (correctness first; the spec's "while the budget
  lasts" is slightly off). `REVIEW_v1.2.0_FIXES.md:5` says this second pass "confirmed the fixes (appended below)" -
  it was written before the pass; make it match this section (confirmed, with R1-R3 open).

### Regression check

No regression found in: resume/replay (verified with the pipeline scripts and `test_cancel_from_a_front_end...`),
cost accounting (repair and triage still go through `Router.call`; `on_cost` only after a repair that actually ran),
thread safety (the `finally` in `json_from` only touches `last_cache_key`, which is irrelevant in the un-cached
conversation), the old-settings-file path, the web API flows (chat -> build -> cancel -> resume -> release), the
force-mock path (a `--mock` server refuses to resume a real run: `cmd_resume` exits with "cannot be continued in mock
mode" and spends nothing), SSE/long-poll ordering, and every screen of the interface.
