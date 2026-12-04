# What was done about the independent review of v1.2.0

Review: `council/REVIEW_v1.2.0.md` (verdict: fix first). Every blocker, major and minor was fixed; the
suggestions were taken where they cost nothing. Each fix has a regression test. The same reviewer's second pass
("Second pass" in the review file) confirmed every fix, found no regression and gave a SHIP verdict with three
small residuals (R1-R3), which were then fixed as well (last rows of the table). Suite: 214 cases
(213 pass + 1 platform skip).

| Finding | Fix | Test |
|---|---|---|
| **B1** failed repair leaves the repairer's cache key; resume replays the broken answer | `Router.json_from` remembers the expensive call's key and restores `last_cache_key` in a `finally`; a successful repair is cached under that key so a resume replays valid JSON for free | `test_failed_repair_keeps_the_expensive_calls_cache_key`, `test_successful_repair_is_cached_under_the_expensive_key_for_resume`, `test_escalated_review_is_reasked_on_resume_after_a_failed_repair` (end to end: escalation forgets the reviewer's answer, `last_unreadable_response.json` holds the reviewer's text, resume re-asks the reviewer once and releases) |
| **M1** repairer-vendor failure escalates where v1.1 re-asked | `ProviderError`, `WeeklyLimitExceeded`, `OutputCutOff` from the repair call become `ProtocolError` (recorded as `json_repair_failed`); `BudgetExceeded` still propagates; the owner's resume note is no longer appended to the triage/repair prompts | `test_repairer_vendor_failure_falls_back_to_reask`, `test_resume_note_is_not_appended_to_utility_prompts` |
| **M2** summarised files overwritable from signatures; "sent in full next round" not implemented | `Workspace.apply(summarised=...)` refuses FILE, EDIT and DELETE blocks for files the model saw as summaries, with an error naming the file; `relevant_files` keeps `self.summarised`; self-fix, remediation, debugging and the final-review fix feed apply errors and NOTES into the next round's selection text (and apply errors into the remediator's/debugger's prompt); files named in the failure are always sent whole, even past the budget; the top-level package name alone no longer counts as a mention | `test_summarised_files_cannot_be_rewritten_from_signatures`, `test_summarised_file_cannot_be_deleted_and_notes_bring_it_in_full` |
| **m1** duplicate sequence numbers after event-log truncation | monotonic `_seq` counter | `test_event_sequence_numbers_stay_monotonic_after_truncation` |
| **m2** `advisors = "never"` still convened turn 1 | `never` is checked before the first-turn rule; config comment, guide and overview text updated | `test_never_policy_means_never_and_first_turn_rule_otherwise`, `test_advisors_never_setting` |
| **m3** `os.startfile` on a `.toml` has no handler on Windows | `subprocess.Popen(["notepad.exe", path])` on Windows; guide and spec say Notepad is asked for by name | manual (Windows only) |
| **m4** running session unreachable after a reload | `/api/overview` lists sessions; the page seeds its session map at boot and on every overview load; the overview shows "in progress" sessions with links | `test_overview_lists_sessions_for_reloads` + Playwright check (rail link present after reload) |
| **m5** relative imports not resolved | `python_imports(source, module=...)` resolves `.`/`..` against the importing module's package | `test_relative_imports_count_as_neighbours` |
| **m6** repair trusted completely; empty synthesizer reply | on the wrong-shape path every top-level key of the repaired object must occur in the original answer; a repair marked `truncated` fails; the synthesizer requires a non-empty `reply` or falls back to the advisors' questions | `test_repair_may_not_invent_keys_or_hide_a_cutoff`, `test_synthesizer_without_a_reply_falls_back` |
| **m7** rejected POST body not consumed; non-ASCII token crashed the handler | `_discard_body()` before every rejection; token compared as bytes inside a `try` | `test_rejected_post_does_not_poison_a_kept_alive_connection` |
| **m8** inaccurate statements | spec P1/P2/P3/C4, launcher comment, "only enforced number", session count, Notepad wording, `never` wording all corrected; `--mock` on the server now forces every session to a simulation (the page cannot switch it off), so the launcher comment is true | `test_force_mock_server_runs_only_simulations`, `test_advisor_context_is_byte_stable_across_turns` (the C4 claim) |
| **m9** vacuous assertions | the two `or True` assertions and the `== [] or isinstance` assertion replaced with real ones; the static-files test now checks the security headers | — |
| suggestion: `SO_REUSEADDR` on Windows | `allow_reuse_address` is off on Windows and the port probe does not set `SO_REUSEADDR` there; a bind failure prints a plain message naming `--port` | — |
| suggestion: `state.json` replace vs. the web server reading it | `RunState.save` retries the replace six times on `PermissionError` | existing save tests |
| suggestion: "resend your message" after a synthesizer failure | wording changed: the message is kept | — |
| suggestion: simulated dollars | release card says "simulated figures, nothing was charged"; the runs table marks simulated costs "sim." | — |
| suggestion: `doctor --ping` swallowing a Cancel | `UserStop` re-raised | — |
| suggestion: list fields replaced whole | `requirements` are merged by id (update / add; removal only through `remove_requirements`), so a patch that names only the new requirement cannot drop the owner's | `test_requirements_are_merged_by_id_never_silently_dropped` |
| suggestion: unused code | `last_mode`, unused imports removed | pyflakes clean on the changed modules |
| **R1** (second pass) the summary hint told the model to use NOTES but nothing read them; the final-review fix loop did not feed apply errors | the self-fix, remediation, debugging and final-review loops feed the previous answer's NOTES (and apply errors) into the next round's selection text, so a file named there is sent in full; hint reworded | `test_summarised_file_cannot_be_deleted_and_notes_bring_it_in_full` |
| **R2** (second pass) DELETE of a summarised file was not refused | the same guard covers DELETE blocks | same test |
| **R3** (second pass) stale test counts; guide section 3 still described v1.1 routing | README and guide counts updated; the three vendor paragraphs name the v1.2 jobs | — |

Not changed: the economy counters are still appended to `events.jsonl` on a resume replay (the repaired answer is now
cached, so the repair itself is not repeated; only the count line in a cost report can over-state after several
resumes). The backup zip is made by the installer before any file is replaced (see the install receipt).
