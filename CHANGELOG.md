# v0.19.7.dev31 — Filename-first metadata review

- Add a local-only Identify from filenames action; online verification remains optional. Recognize track prefixes, known charter suffixes, explicit chart labels, generic MIDI metadata and truncated compact titles from unambiguous Artist - Title names. Preserve legitimate recording qualifiers, ambiguous/conflicting names, manually approved values and original files. Full-album/tier labels are excluded as song pairs. All filename-only suggestions require review. Previous Dev30 full Windows CI passed (593 + 31 tests). Dev31 focused isolated checks passed (15); Windows CI and real-machine validation pending.

# v0.19.7.dev30 — Resilient metadata lookup timing

- MusicBrainz uses a 1.5-second minimum interval, 15-second socket timeout, up to two transient-error retries (3/8-second backoff), and Retry-After-aware persisted cooldowns. Cached results remain useful; negative matches expire after one day. Lookup progress and diagnostic stats report actual network requests, retries, cache hits and service errors. Charter-credit suffix alternatives retain the original title and preserve known recording-version qualifiers; filename estimates still require review. No additional online provider or audio upload. Windows CI and live provider behavior pending.

# v0.19.7.dev29 — Independent metadata review controls

- Metadata identification and reviewed corrections remain available while ordinary chart compatibility settings are pending. Metadata corrections revalidate only affected songs using the last applied chart options; pending Medium generation or other chart changes remain separate, and export stays blocked until applied. Busy, empty or stale shared/adopted queues display an actionable explanation. Added regression for metadata lookup, application and subsequent optional Medium generation. Windows validation pending.

# v0.19.7.dev28 — Filename-assisted metadata review

- Meaningful chart/audio filenames and song folders supply explicit artist/title candidates, with track prefixes and charter annotations handled conservatively. Generic instrument stems and pack/tier labels are excluded. Title-only MusicBrainz suggestions require complete uniquely matching results; possible instrument suffixes are only alternative queries. Explicit unverified filename estimates remain review-only, and conflicting pairs are not guessed. Metadata review displays evidence/confidence and local assessment continues on service failure. No automatic album/year guesses. Windows CI and real-machine confirmation pending.

# v0.19.7.dev27 — Portable bytecode cache safety and metadata service diagnostics

- Portable ZIP timestamps now use the source commit timestamp instead of a fixed date for every release. Startup clears only project bytecode caches before verifying changed source, avoiding stale version labels or mixed code when extracting over older releases. Metadata lookup retains completed matches and surfaces/logs the actual service failure and unchecked rows instead of a generic error. No changes to chart handling or metadata matching policy. Includes Dev26 model-view song-list redesign; real-machine rendering and Windows CI validation remain pending.

# v0.19.7.dev26 — Stable song-list model and row interaction

- Replaces moved-header QTableWidget sorting with a QTableView backed by a stable source model and sort/filter proxy. All worker, metadata, issue and check operations stay keyed to source row identity. Filtering commits once per batch; right-click, double-click and keyboard selection map visual indexes back to the source. Removes the previous repaint timer workaround and uses a square table surface. Adds 1,232-row regression exercising viewport rendering, click/keyboard interaction, sorting, filtering and docking. Existing compatibility and export rules unchanged. Windows CI and real-machine rendering confirmation pending.

# v0.19.7.dev25 — Streamlined review controls

- One Apply settings & update review button travels with the docked or popped-out list. Shared Song actions menu and right-click actions replace separate metadata/audio/chart/timing/report buttons. Metadata batch controls live in Metadata review; choosing Metadata required opens that tab. Consolidated selection updates and skipped redundant row-visibility updates; view filters still do not change check marks. All export approval and compatibility safeguards retained. Dev24 Windows CI: 578 passed, one offscreen paint-event assertion failed; regression now checks actual scheduled refresh delivery without assuming that a clipped offscreen viewport is painted. Real-machine repaint verification remains pending.

# v0.19.7.dev24 — Missing Medium issue selection and song-list repaint

- Select by issue now includes all positively flagged, nonduplicate Missing Medium songs, including songs with other issues. Selection preserves authored Medium and existing generation approval. Return to the full list when no missing Medium remains. Queue viewport refreshes once after population, sorting, filtering, resize, show and docking, without reinspection or changing selections. Added regression coverage; the reported Windows hover-only display needs real-machine confirmation.

# v0.19.7.dev23 — Online metadata review and approval feedback

- Report matched, unresolved, and unchecked metadata results; show per-song lookup outcome in review tooltips. Apply only valid title/artist corrections, verify reinspection retained them, report remaining blockers, and reset an empty Metadata required filter. Restore previous human-approved metadata for identical chart/audio bytes on later scans; originals remain untouched. Added mocked online lookup through approval and fresh-scan regression test. Windows CI/public download verification pending.

# v0.19.7.dev22 — Clean detects missing Medium and offers optional generation

- Clean flags empty or absent Medium guitar tracks and shows a missing-Medium queue filter and count. Opt into challenging four-fret Medium from the hardest authored track; applies only to affected songs via the existing Apply settings & update review workflow without rediscovery. Existing Medium and other difficulty slots are not regenerated; source files unchanged. Generated tracks need gameplay review. Windows CI/public release validation pending.

# v0.19.7.dev21 — Discoverable song list pop-out

- Dedicated Song List header and short Pop Out button in both workspaces; Dock List when detached; right-click Pop Out Song List even over blank list space. Existing resize, maximize and session geometry retained. No scan or review changes when docking. Added tests for state preservation and context menu. Windows CI/public download verification required.

# v0.19.7.dev20 — One collection export

- Normal exports from multiple source roots now share one destination with song folders directly underneath; one batch-wide collision reservation, cleanup log and summary. Single-source defaults unchanged. Combined default: GH3 output / Combined Songs. Validate destination against every source root. Time-signature and high-note-count experimental exports remain segregated. Preserve Dev19 changes. Windows CI and anonymous public download verification required.
- Deferred: privacy audit and pseudonymous independent repository migration; dedicated project contact and respectful invitation to Nanook/TheGHOST; companion tool integrations, not a rewrite of TheGHOST. No migration, outreach or stable merge without approval.

# v0.19.7.dev19 — Review list pops out; scans pre-check routine songs; select by issue

- **Pop-out review list:** "Open list in its own window" moves the search/filter, list, details tabs and song tools (`CleanerPanel.queue_area`) into a separate resizable, maximizable window (`ReviewWindow`). Closing it or "Bring list back" docks it again; its size is remembered for the session. Export, approval and status stay in the main window.
- **After a scan only songs needing no special handling are checked** (`special_handling(row)==''`); duplicates, blocked songs and special-handling songs (SysEx removal, high-note-count tests, Wii note reduction) start unchecked; a blocked song that a recheck fixes becomes checked. Automatic time-signature correction (default on) is not special handling but has its own "Ready · time signature converted" group. Re-renders that preserve selection keep the user's choices.
- **Select by issue:** a combo lists every issue type in the review with counts (`selection_group`: issue_category labels, plus "Ready · <special reason>" and "Ready, no special handling"). Choosing one checks only those songs and shows only them; "Show all songs again", the list filter or any selection button returns to the full list.
- Requested by Bob Dec 15 (large batches hard to navigate). Active agent: Claude. Windows CI and public download verification required before link delivery.

# v0.19.7.dev18 — Ready only means no special handling; export always asks where

- **Ready only** now checks only songs that export with routine cleanup. It leaves out songs needing a fix, duplicates, time-signature and high-note-count tests, SysEx removal and time-signature conversion (`cleaner_gui.special_handling`). Open notes are not special: the chosen note-replacement policy handles them automatically. The status line counts what was left out and why.
- **Every export asks where to save** ("Export to this folder?"): the suggested folder, Export here / Choose another folder… / Cancel. It says how many checked songs were exported there before; their exported copies are replaced (same-song folders matched by `validation.json`, unchanged behavior), other folders are left alone, originals never change. A folder inside the sources is refused. Also applies to "Skip N and export M". Tests accept the prompt via a conftest fixture unless marked `real_export_prompt`.
- **Approval checkbox** is clickable whenever a review exists. If it cannot be accepted (option changed and not applied, job running), it unchecks itself and the status line says why, instead of silently ignoring clicks while disabled. Cause found: switching between Clean only and Prepare songs marks the other review as settings-pending; the 0.19.7 approval tests now assert a refused click with the reason instead of a disabled box.
- Reported by Bob Dec 14: approval box "wouldn't do anything", Start cleaning ran without asking for a folder. His cleanup.log was not yet available to confirm what ran.
- Active agent: Claude (dev18). Windows CI and public download verification required before link delivery.

# v0.19.7.dev17 — Game-style preview and slow timing review

- Shared perspective highway for playback and synchronization review; existing horizontal precision chart editor unchanged. Media clock drives note positions at all speeds. 25/50/75/100% playback, first-note pre-roll seek, ±10 ms seek, 1 ms shift increment. No source files modified. Qt backend playback quality and game similarity require user testing.
- ISO video replacement remains research only: inspect original disc files and Bink format first; no ISO writes implemented.
- Windows CI and public download verification required. Dev16 validation may still be running; do not claim it passed without checking.

# v0.19.7.dev16 — Preserve authored difficulties; fill missing only

- Prepare Songs now fills missing/empty Easy, Medium, Hard and Expert from the hardest originally playable track (Expert > Hard > Medium > Easy), with 3/4/5 fret limits. No existing compatible difficulty is replaced. Normal compatibility cleanup still applies. Existing incompatible lower-lane notes are remapped without rebuilding the track. Clean Only retains its explicit no-generation scope; single-song explicit conversion remains available for later experiments.
- Review and export records distinguish generated tracks from existing tracks and report source/counts. Generation is an approximation, not a guarantee of gameplay difficulty; no automatic density escalation. Checkpoint schema 10.
- Dev15 public prerelease passed anonymous ZIP and installer download verification. Dev16 public distribution must pass full Windows CI and download checks before link delivery. No stable merge/release.

# v0.19.7.dev15 — Metadata intelligence first increment

- Offline evidence-based missing-field repair from explicit folder/filename pairs when one existing field proves orientation; reversed pair repair from matching embedded audio tags. No guesses from ambiguous text.
- Local SQLite audit ledger records unresolved identities, local fixes, online suggestions and human approvals; CSV export; content-keyed reuse available during the identification pass.
- Optional cancellable MusicBrainz lookup, exact pair matching only, throttled requests, 30-day successful-result cache, no audio or paths sent. Network errors stop lookup without invalidating chart review. Online results remain suggestions requiring explicit Apply. No statistical confidence claims.
- Metadata review includes proposed values and evidence tooltip. Source files unchanged. Existing manual overrides protected.
- Not yet implemented: automatic online acceptance, audio fingerprinting, richer candidate discovery for titles without artist evidence, undo/rejection management, complete workflow consolidation and independent difficulty options.
- Dev14 Windows CI 49161919373 passed. Dev15 requires full Windows validation; no merge/tag/release.

# v0.19.7.dev14 — Stage 1 workflow and metadata consolidation

**CI follow-up:** run 49156843342 had 546 passed and 1 failed. The remaining regression was that a formerly set-aside meter-test row remained unchecked after repair. Restore selection when a tool-excluded meter-test row becomes eligible, while retaining intentional user exclusions. Regression additionally verifies an unrelated manually unchecked row stays unchecked. New Windows CI required before packaging.

**Validation follow-up:** Windows run 49144790413: 543 passed, 4 failed. Fixed source context controls interfering with metadata dialog field discovery; classified unresolved meter messages explicitly; updated legacy queue assertions for the new selected-for-repair policy and explicitly disabled default meter repair in the manual-mode regression. Export-blocking and untouched-row assertions retained. New CI pending.

**Automatic meter policy (dev14 follow-up):** Collection cleanup now defaults to exact /4 equivalents or a 4/4 fallback for valid non-equivalent meters. Both collection views share this setting. Disable it to retain the existing experimental A/B workflow. Right-click review shows recorded meter changes; no manual per-marker editor. BPM and note ticks are untouched by the meter rewrite itself; gameplay effects remain unverified. Low-level API defaults remain strict for explicit experiments. Windows CI pending.

- Shared collection compatibility settings (SysEx, odd meter, open-note policy, audio preservation) update both workspaces within the same app session without starting a scan. Each existing review still requires Apply settings before export when chart policy changes.
- Correct SysEx error guidance. Queue rows with unresolved issues stay checked except duplicates and separate meter tests; approval/export gates still prevent invalid output. Preserve manual exclusions during rechecks.
- Duplicate flags disable checkboxes and Select All cannot reselect duplicates; export independently filters duplicate rows and logs them.
- Group issues using visual row ordering without changing logical worker indexes; status header groups issues, title/artist headers sort. New metadata/SysEx/audio filters and right-click song actions; double-click common repair statuses. 
- Metadata review tab supports inline title/artist edits, original folder and filename, full-path tooltip, and targeted batch reinspection. Existing individual metadata dialog also shows source context. No source files changed.
- Stage 2 remains: one actual collection workspace, three independently selectable generation operations, persistence across launches, richer metadata suggestions and multi-song repair approval. Retain existing two views for this stage so established conversion paths remain testable.
- Dev13 Windows CI 49141400454 passed. Dev14 CI pending. No merge/tag/release.

# v0.19.7.dev13 — Preserve high-note-count charts for isolated gameplay testing

- User direction: do not thin tracks to meet TheGHOST FAQ's reported ~3500-note freeze threshold. Perform other compatibility fixes as usual. Classify any source or cleaned guitar difficulty above 3500 fret gems (chords count per fret) for separate individual testing; 3500 itself stays normal.
- Collection export places flagged songs in a sibling `<output> - High Note Count Tests` tree, outside normal bulk-import output, with separate per-source folders when applicable. Review queue shows test status/filter, reports and import instructions warn of possible freezes. Preserve source files and prior exports; use a fresh output destination for a clean split.
- Explicit experimental note-count audit bypasses only the count check and requires a marked separate test path. Other structural checks stay active. Single-song and chart-only GUI exports route over-limit output to a sibling test tree. Legacy reducer retained only for explicit lower-level API callers; GUI checkbox removed. Advanced editor remains strict until its routing is updated.
- Checkpoint schema 9; regression tests cover 3500/3501 boundary, note count preservation, other repair, split export, warnings and strict normal audit. QA 09 real-song reference and capacity testing remain pending; no new runtime limit established.
- Prior dev12 Windows CI runs 48596591244, 48895959320 and 48896462297 passed. Dev13 CI pending; no merge/tag/release without explicit user approval.

# v0.19.7.dev12 — Pattern-preserving replacement

## December 11, 2026 — Dev12 user acceptance and QA 08

- Windows CI 48596591244 succeeded on application commit 8df3af6c1ce08845e6c9900d2a64cb519b6e159b. Python artifact 16428824207 SHA-256 05b6c3163dabd817d5467f8488170e6ac88e8f25154109b5a7fbb7d5e8448cc8 independently matched downloaded archive; installer artifact 16430121261 exists.
- Bob reported seven test groups passed: natural HOPO, forced HOPO/strum, sustains/chords, tempo/Star Power, chart opens, MIDI opens, and Orange pattern replacement. QA 01 has no Blue by design. QA 07 initially prompted an audio-versus-note-count question, subsequently reported passed. Individual lettered variants/difficulties were not separately confirmed. Dev12 is the new user-validated baseline for reported scope, not certification of every chart.
- Chrome download permissions were the reported cause of earlier failed downloads. Prefer verified direct application ZIP; keep GitHub run/artifact fallback. No release/tag/merge.
- User-approved next approach: play real songs, reproduce actual anomalies with isolated synthetic charts, add regressions, and batch QA to minimize ISO builds. Avoid unnecessary hypothetical feature changes.
- QA 08 note density threshold pending: see docs/qa/QA08.md and scripts/generate_qa08.py. Chart data, results template, and a reproducible tone-only alternative are in repo; the original spoken-cue ZIP distributed in chat is not stored as a binary in GitHub. No application behavior or version change in this QA-only commit. New regression awaits CI.
- Do not treat player misses as note loss or a game limit. No density cutoff is established. Long-chart capacity is separate.



- Dev11 Windows CI run 48569812139 passed; Python ZIP artifact 16417382534 exists.
- New preferred UI policy: Pattern-preserving replacement. Repeated open events map consistently to Blue (Easy Yellow); actual excluded frets clamp to the nearest available lane (Orange -> Blue on Medium, Blue/Orange -> Yellow on Easy). Duplicate same-fret chord collisions merge with longer hold; normal reviewed sustain repair still applies. Legacy removal, smart, HOPO and green remain selectable, and API defaults unchanged for older callers. Original files untouched.
- Collection and single-song preparation share nearest-fret helper; Clean Only applies the same policy to existing Medium Orange notes. Changing policy queues affected rows, including excluded-fret charts. Checkpoints invalidated. Legacy-specific GUI tests now explicitly select legacy policy, retaining assertions.
- Gameplay QA standard: cumulative bulk import, descriptive unique song titles and matching INI/chart metadata, spoken cues, instructions with expected input and pass/fail, Hard reference for replacement/removal, one results sheet. Original QA binary archives are not in repo; see acceptance update above.
- Windows CI passed; no merge/tag/release without explicit approval.

# v0.19.7.dev11 — Single-song Prepare open-note integration

- Dev10 Windows CI run 48557416946 passed; Python artifact 16409549965 and installer 16410433890 available. Download contents not independently checked.
- One-song Prepare now exposes the shared open-note choices, passes the selected mode through complete_conversion, and retains it when regenerating Orange sustain placement. Open-only Expert/Hard sources become selectable with a replacement mode. Changing open-note mode invalidates old prepared output; original song stays untouched.
- The shared conversion service can apply replacement before source validation and includes the changes in its cleanup report. Collection preprocessing still runs before choosing the source difficulty; no double replacement. Legacy removal remains default.
- GUI and service regressions added. Windows CI and actual gameplay pending. No merge/tag/release.

# v0.19.7.dev10 — Enhanced MIDI opens and single-chart cleanup

- Dev9 Windows run 48412105179 succeeded; source ZIP artifact 16338162662 and installer artifact 16339240721 exist. Download contents not independently inspected. Keep draft PR #2 unmerged.
- Explicit [ENHANCED_OPENS] MIDI guitar-track text allows pitches one below each difficulty's green fret (59/71/83/95) to be retained as timed N 7 markers in cleanup-aware imports; strict ordinary MIDI imports and unmarked MIDI remain blocked. No SysEx open decoding is claimed. Reference: https://github.com/raynebc/editor-on-fire/issues/320.
- The advanced single-chart cleanup dialog shares the existing replacement algorithm and option labels; source file and original in-memory song stay untouched. Collection defaults remain legacy removal. Single-song automatic Prepare integration beyond reviewed cleanup remains to be verified.
- New synthetic MIDI and cleanup regressions; invalidate old scan checkpoints. Windows CI and in-game verification pending. No merge/tag/release.

# v0.19.7.dev9 — Reviewed chart open-note replacement

- Baseline dev8 Windows CI run 48350419301 succeeded; draft PR #2 remains unmerged.
- Collection Clean Only and Prepare share chart N 7 replacement before difficulty generation. Legacy removal remains default; select HOPO-preferred, smart or green and explicitly Apply settings. Only affected rows are recalculated, with source snapshots retained.
- Existing fretted onsets win; replacement G/R/Y lanes retain lower-difficulty onsets. Original timing and available sustains are retained until normal reviewed sustain repair. Natural HOPO estimates use 2.95; no new tap markers or guarantee of in-game HOPO behavior.
- MIDI open encoding and advanced single-chart cleanup dialog are not extended in this candidate. Windows CI and gameplay validation pending. No merge/tag/release.
 
# v0.19.7.dev8 — Incremental addition of source folders

- v0.19.7.dev7 Windows CI 48349431446 was running when this follow-up was prepared; dev6 remains last verified CI baseline, dev5 last user-confirmed.
- Add source now inspects only new disjoint roots and appends results after successful completion, preserving existing row identity, selection, metadata and review. Repeated source selection starts no job; pending settings or an incomplete initial scan must be resolved first. Overlapping ancestor roots require a deliberate new scan. Duplicate marking runs across the combined collection; originals remain untouched. Cancellation or worker failure retains the existing review. New scan still intentionally refreshes everything; incremental detection of edits/removals within an existing source is not implemented yet.
- Correct automatic audio flag on explicit chart change. Three regression tests added. Windows CI and real collection validation pending; no merge or release.

# v0.19.7.dev7 — Share manual corrections between existing reviews

- v0.19.7.dev6 passed Windows CI 48345246167 (526 full-suite, 30 additional tests); large-collection performance still unmeasured.
- Manual metadata, audio, chart and reviewed synchronization choices now queue in the other existing workspace for matching exact source paths. Do not copy generated notes or automatically process. Explicit Apply recalculates affected rows under destination policy; approval/export is gated until then. Empty workspace adoption still carries reviewed choices. Unrelated or ambiguous matches remain independent. Source chart/audio changes invalidate previous sync choices unless explicitly replaced.
- Manual metadata is no longer mutated before successful worker completion. Pending shared corrections are cleared on a new scan; persistence beyond the current review session is not implemented. Add regression coverage for shared metadata and unrelated source isolation. Windows CI and real-world validation pending. No merge/release.

# v0.19.7.dev6 — Parallel settings recalculation

- v0.19.7.dev5 passed Windows workflow 48340284135 (523 full-suite and 30 additional tests); user completed all seven acceptance checks and confirmed final approval fixed.
- Apply settings for 12 or more affected songs now reuses the existing bounded parallel scan engine with exact selected chart paths and per-song metadata, audio, sync review and source snapshot inputs. Small edits keep the existing lightweight path. No new directory search or checkpoint reuse for recalculation; incomplete or failed worker batches retain the old review and pending settings.
- Add recalculation progress, separate diagnostic stage, source reuse metrics, and tests for parity/manual choices, cancellation and worker failure. Windows CI and actual large-collection performance pending. No merge or release. Cross-workspace updates to existing manual edits and incremental refresh remain pending.

# v0.19.7.dev5 — Final approval control and pending settings visibility

- v0.19.7.dev4 passed Windows CI 48320515935 (521 full-suite and 30 additional tests). User confirmed deferred workflow generally works but reported Clean Only final approval cannot be checked.
- Reconcile approval gate when returning to a workspace. Add explicit approval-state explanation and a second Apply pending settings action adjacent to approval, so pending settings can be resolved without finding a button higher up the scroll area. Guard invalid approval and retain stale-export prevention. New tests use actual mouse clicks following scan, Apply, and workspace switching. Exact cause of user's reported inability to click is not independently reproduced yet; Windows CI and real-user verification pending.
- Hard-only source remains strict; Expert then Hard uses the existing fallback. No silent difficulty policy change. Parallel recalc and shared corrections remain pending.

# v0.19.7.dev4 — Explicit collection review updates

- v0.19.7.dev3 passed Windows workflow 48143569406. Settings switches now queue changes without starting a job; Apply settings & update review processes the union of affected charts. Audio-only changes retain the existing instant update.
- Workspace adoption displays source identities without running a worker or presenting the other workspace's generated charts. Apply builds a fresh workspace-specific review using valid source snapshots. Existing queues remain independent; cross-workspace propagation of subsequent manual edits is pending.
- Pending settings gate normal and experimental exports and individual edits; cancellation retains prior review and unapplied options. Progress and reuse summary are reported. Reinspection remains sequential in this candidate; parallel recalc and session diagnostics improvements are pending.
- Existing regression scenarios updated for the explicit Apply workflow, no tests removed. Windows CI and real collection validation pending. Keep draft PR unmerged.

# v0.19.7.dev3 — Reduce chart-copy memory duplication

- v0.19.7.dev2 passed Windows run 48086900694: 518 full-suite tests and 30 additional venv tests; source ZIP artifact 16181130167.
- Frozen Note and Phrase values now reuse themselves under deepcopy. Mutable Song containers remain independently copied, preserving workspace isolation, timing and editing behavior. No new dependencies or serialization format changes.
- Add tests for independent mutable containers, 12,000-note and 3,000-phrase copy identity, pickle and checkpoint round trips. This reduces duplicate value allocation within a process; it does not eliminate duplicates across separate workers or disk checkpoint decoding. Actual large-pack RAM and speed gains remain unmeasured. Windows CI pending.
- Next: batched settings, shared manual edits, incremental refresh, full-collection benchmarking and TheGHOST/Dolphin validation. Keep PR draft; no release without approval.

# v0.19.7.dev2 — Reusable source inspection snapshots (stage 2 candidate)

- Stage 1 Windows run 47928057075 passed 515 full-suite and 30 additional venv tests, installer and ZIP (artifact 16108389434).
- Capture pre-conversion source Song, audio headers, metadata and hashes for successful source inspections. Reuse only with matching source policy and before/after folder/source stat inventory; use independent working copies. Nested explicit stream references conservatively bypass snapshot capture. Export rehash remains mandatory.
- Workspace adoption passes per-song snapshots through existing parallel scan machinery; Prepare setting rechecks and single-row rechecks can reuse matching snapshots. Report actual source snapshot reuse count. Manual choices do not transfer automatically between workspaces yet. Initial source errors, changed files, changed manual inputs and incompatible MIDI SysEx policies fall back to fresh source inspection.
- Source snapshots add memory and checkpoint payload cost; benchmark large collections before calling this fully optimized. Existing workspace queues still require explicit refresh for external changes; shared manual edits, batched settings, and cache size optimization remain pending. New parity/invalidation tests added; Windows validation pending. No merge/release.

# v0.19.7.dev1 — Targeted collection option updates (stage 1)

- Baseline v0.19.6.dev3 passed Windows CI run 47922281853 (512 full-suite tests, 30 additional venv multi-core tests, installer and ZIP). Bob reports successful installation and Clean Only scan; workspace switches and checkboxes still appear to rescan.
- Each compatibility checkbox now selects only rows with its own blocker or prior repair, including disabling the option. A cancelled compatibility recheck discards partial results and restores the previous checkbox. Automatic metadata/audio discovery remains automatic on these targeted rechecks; explicit manual choices and synchronization reviews remain intact.
- Keep original audio updates tag plans from already-inspected metadata/audio headers without chart/audio reads, preserves chart objects and selection, and clears approval. Source verification before export remains unchanged.
- Add operation-count GUI regressions for zero inspection on audio toggles, unrelated compatibility options, affected-only meter rechecks, and cancellation rollback. Windows CI pending; no local runtime test claim. Shared raw-source cache, workspace conversion-only processing, batched settings and shared manual edits remain stage 2/3 work. No merge or release without explicit approval.

# v0.19.6.dev3 — Normalize installer version resource padding

- Windows run 47920784597 for dev2 passed 512 full-suite tests, 30 venv tests, source ZIP packaging/upload and Inno Setup compilation. Numeric EXE version verification passed. The sole failure was textual ProductVersion containing trailing ASCII spaces added by the compiled resource.
- Normalize only trailing ASCII spaces before exact case-sensitive version comparison; retain numeric assertion and reject any actual version mismatch. No application behavior or installer compilation changes. Full dev3 CI and official artifact verification pending. Keep PR #2 draft; no merge or release without approval.

# v0.19.6.dev2 — Windows installer development-version compatibility

- Packaging-only correction. v0.19.6.dev1 (commit dbb7668, Windows run 47918633364) passed all 512 full-suite tests and all 30 additional venv multi-core tests, and generated the Python ZIP. The overall run failed solely at Inno Setup compilation because VersionInfoVersion received the PEP 440 development suffix.
- Keep the exact application version in AppVersion, AppVerName, textual product/file version and the artifact filename. Strip only the .dev suffix for numeric Windows file-version metadata (e.g. 0.19.6.dev2 -> 0.19.6.0). Stable versions keep their original numeric components. Both local builds and CI use the same Inno script; no new dependencies or installer identity changes.
- Add a mandatory Windows CI regression check reading the actual compiled EXE's numeric file version and textual product version before uploading the installer. Do not skip compilation, relax the test suite, or bypass the CI gate.
- No chart processing, playback, encoding, scanning or export behavior changes. Full dev2 CI and independent official Python ZIP verification pending. The dev1 artifact is not independently verified and its overall CI failed; do not treat it as an approved install package.
- Keep draft PR #2 unmerged. Full 1,561-song scan and TheGHOST/Dolphin A/B testing remain pending; no merge or release without explicit user approval. Installer remains unsigned.

# v0.19.6.dev1 — Reconcile local development into draft PR #2

- Incorporates v0.19.3 through v0.19.6.dev0 on top of the existing review branch. All 32 transferred code/test files were checked against local Git blob hashes. Existing v0.19.2 console regression tests and historical documentation are retained. Version references synchronized.
- v0.19.3: exact Fraction prefix tempo-clock snapshots and binary-search natural HOPO signature lookup, with legacy parity checks and large-chart regression benchmarks. Timing snapshots also used by editing, preview, synchronization, export and pattern extraction.
- v0.19.4: odd meters with no exact x/4 equivalent are set aside and skipped by ordinary export unless explicitly reviewed. Separate A/B test exports retain as-charted or 4/4 meter in distinct titles and folders, with preflight note/tempo/phrase/audio/synchronization and modeled HOPO parity checks. Original files untouched. GUI regression opens the actual Clean workspace before testing visibility. Model parity is not Wii gameplay certification.
- v0.19.5: strict shared chart/INI text decoder supports UTF-8, BOM-marked UTF-16 LE/BE, and Windows-1252 fallback. Invalid binary/control data and malformed encodings are rejected with filename. Export remains UTF-8. Synthetic fixtures avoid distributing user charts. Earlier 254-folder field scan showed no new UTF-8 decoding errors after this fix.
- v0.19.6: indexed sustain collision detection for Easy/Medium generation and orange sustain transfer, with randomized legacy collision comparisons and 12,000-note regression. Invalid special phrase diagnostics include difficulty, kind, tick and length; do not silently remove phrases. Scan session/version markers and latest-scan Save As coexist with full log export. Latest-scan extraction assumes a single active application instance. Checkpoint schema 4 invalidates incompatible inspections. Test appdata and Qt settings isolated before collection.
- Verification: 22 focused tests passed locally during reconciliation (Linux Python 3.13; PySide6 unavailable). Full Windows Python 3.11 CI, venv multiprocessing checks and official ZIP artifact verification pending. Prior CI pass: v0.19.1, run 47865448522; v0.19.2 run 47876491353 failed. Never describe this candidate as install-ready until the new Windows run passes and its artifact is checked.
- Pending: full 1,561-song scan, real time-signature A/B import/play in TheGHOST and Dolphin, investigate Guardian special phrase from actual chart, experimental SysEx translation and diagnostic simplification only after validation. Keep source files, original timings, valid chords/sustains and four-fret Medium constraints; prefer copying existing compatible Ogg. Do not merge or publish without explicit user approval.

# v0.19.2 — One live console and explicit log export

- Replaces the separate external View Scan Log action with a **Live Console** in the main footer. The modeless console stays available during scans, worker stalls, cancellation, and after results return.
- The console follows the durable disk-backed scan log every 600ms without blocking the scanner. Default view focuses on progress, warnings, timeouts, restarts, errors and scan results; **Show detailed worker events** reveals full stage messages and Python stack snapshots.
- **Export Log…** opens a Save As dialog so the user chooses the filename and destination. It copies the full persistent diagnostic log, including earlier scan attempts, exactly as recorded. Export does not depend on the scanner finishing.
- Consolidates UI labels: advanced chart converter no longer duplicates scan logging with a separate Save Diagnostic Log button; existing non-scan Application Log remains distinct. The results-folder button now says **Open exported results**.
- Tests cover console log streaming, filtering, Save As export, missing files, and access while a scan is busy.
- December 7, 2026 reduced-size scan (254 folders, 151 restored from checkpoints) shows repeated 30- and 60-second STAGE_SLOW events in **restore-hopo**, especially full-album charts. HOPO's natural state analysis calls song.seconds and scans signatures per note group, creating a likely superlinear scaling issue. This release improves visibility rather than changing the HOPO algorithm.
- Log history can be large; the console limits on-screen text to keep the interface responsive while Export Log preserves everything.

# v0.19.1 — Stage-level stall diagnostics

- Instrumented both process workers and small-collection thread workers, so testing one problematic full-album folder also produces detailed traces. The persistent scan log now records worker-side STAGE_START/STAGE_END for chart parsing, audio discovery/header reading, source hashing, meter/synchronization, difficulty conversion/cleanup, HOPO handling and dense-note reduction.
- Stage entries include source file path and size (bytes), elapsed durations, worker PID and current process memory (Windows working set; other platforms best effort).
- An independent per-worker watchdog emits STAGE_SLOW warnings and full Python thread stack snapshots at 30s and 60s during a stage, then continuing heartbeats on prolonged stalls; traces remain available even if the parent terminates a blocked worker.
- Logs WORKER_RESULT_PREPARED before multiprocessing result transmission and WORKER_RESULT_RECEIVED in the parent, for separating heavy work from inter-process result delivery. SONG_QUEUED records pre-worker submission time. They are not yet exact queue-start timestamps.
- Added tests for stage activity, stack snapshot, error and no-op outside worker tracing.
- This diagnostic release does not assume full-album charts are corrupt, does not increase the timeout and does not alter exported charts or the existing retry limits. Continue using View Scan Log after one targeted test of the suspect song folders.

# 0.19.0 — Resumable, fault-isolated large collection inspection (first milestone)

- **Resume / Retry Failed Songs** control in the guided collection review: one click reuses the previous recursive folder discovery and resumes using disk checkpoints of successfully inspected, unchanged songs.
- Persistent per-folder gzip JSON checkpoints (not pickle) restore parsed charts, note timing, sustains, metadata and review state on subsequent scans when source stat signatures and inspection options are unchanged; exports still rehash original source files. Checkpoint schema and typing are restricted; corrupted cache files are ignored.
- Large scan process pools now restart after a worker stall/failure, preserving completed results. The suspected offending song is flagged as blocked, with its folder/reason logged, while other songs are scanned in a fresh pool. A four-restart limit prevents endless repeated failures; outstanding items are marked for retry rather than silently omitted.
- Per-song worker deadline (90s) applies even if other songs continue completing; whole-pool no-progress watchdog remains 45s. Workers are forcibly shut down when a pool stalls. Original chart/audio folders are never modified by inspection.
- Partial song results now retain correct source-root ownership (mapped by actual song folder, not row position). The UI reports inspection failures, recovered checkpoints and a retry action.
- Corrected Windows test for the View Scan Log URL path to compare normalized Path values. Added tests for worker recovery, interrupted scans, checkpoint validity and corrupt checkpoint handling.
- **Limitations:** a timed-out song may be healthy but slow. It is left blocked and can be retried. Running several manual scan variants uses separate option-specific checkpoints. Very large collections need a real Windows user test; unit tests and CI do not prove Wii/TheGHOST compatibility.

# 0.18.38 — Accessible live scan log and visible hang warning

- Always-visible **View Scan Log** footer button opens the persistent %LOCALAPPDATA%/GH3ChartStudio/scan_diagnostics.log, including while a scan or cancellation is running. If no log has been created, the UI explains its expected location.
- During collection scans, a 45-second lack of progress shows an explicit warning and View Scan Log prompt in the operation status instead of silently leaving the last progress message on screen; the warning clears on progress.
- Errors, cancellations, and partial scan results point users to View Scan Log. When process-pool failure causes incomplete output, the visible status includes the reason and preserves completed rows.
- Added GUI regression test for log access while busy, timeout warning, and access after cancellation.
- This is visibility and diagnostics, not a guarantee the underlying stall is resolved. Real 1,561-song scan and Windows CI must be checked.

# 0.18.37 — Fix Windows recovery test and update CI action runtimes

- Fix the process-fallback regression test: simulate a stuck ProcessPoolExecutor without intercepting waits for real ThreadPoolExecutor futures, which previously prevented simulated recovery from finishing and made the test fail.
- Update Windows workflow to actions/checkout@v5 and actions/setup-python@v6 (Node.js 24) to address GitHub Actions Node.js 20 deprecation warning.
- No changes to on-disk song conversion or large-pack cancellation logic from 0.18.36.
- Windows CI needs to pass before the portable v0.18.37 ZIP can be considered verified.

# 0.18.36 — Responsive cancellation and bounded multi-core scans

- Process inspection now submits only 2×worker-count song tasks at once rather than queuing all 1,561. This reduces pending memory and stops new submissions immediately on cancellation.
- The coordinator polls every 200 ms for cancel requests instead of waiting indefinitely on a single future. On cancel, terminates active subprocesses with a bounded join/kill sequence, writes worker termination diagnostics and returns completed songs in original order.
- Large-pack process-pool failure returns a clearly marked partial scan, retaining completed rows and diagnostics; it no longer automatically restarts all unfinished work in threads that Windows cannot safely terminate. Small collections still have thread fallback.
- Thread scanning uses completion-order progress and bounded submission; requests stop without blocking the GUI on ThreadPoolExecutor.__exit__. Native threads cannot be forcibly terminated and therefore remain a limitation for small-pool scans.
- Closing the app while a scan is active requests cancellation and automatically closes the window after the QThread exits, avoiding the previous repeated-close behavior and Qt's fatal live-thread destruction.
- Added regression tests for 1,561-song bounded queues and cancellation, simulated large-pool failure, and close requests during active jobs.
- Does not guarantee recovery from a native decoder that never returns. Verify Windows CI and real large-pack test.

# 0.18.35 — Live collection scan diagnostics

- New scan_diagnostics.log saved in %LOCALAPPDATA%/GH3ChartStudio on Windows. Logs every completed song, timestamps, worker PIDs, active worker START/END events, scanning stages, fallbacks, exceptions, and GUI render completion.
- Independent watchdog records a heartbeat every 15 seconds. After 45 seconds without scan progress, writes STALL_WARNING with parent Python thread stack traces. It continues even if main scan thread is blocked in an unresolved worker or thread-fallback task.
- Logging is observational: never skips or modifies source songs. If a thread hangs inside a native decoder, diagnostic stacks help identify where; actual recovery needs a separate bounded-task redesign.
- Regression tests cover stalled-scan log entries and worker breadcrumbs. Check Windows CI and a real large-pack scan.

# 0.18.34 — Efficient distribution of persistent hashes to worker processes

- Index cached file fingerprints by their ancestor song folders in one pass before submitting process-scan jobs. The prior per-song scan filtered every entry in the cache again, creating O(song count × cached files) overhead after persistent caching.
- Preserves nested folder hash routing, deterministic collection ordering, thread fallback, and export-time rehashing. No chart/audio conversion changes.
- Adds regression test for ancestor-folder routing and exact parity with existing hash selection.
- Await Windows CI verification and Python ZIP artifact before distribution.

# 0.18.33 — Persistent source fingerprint cache for repeat song scans

- Added bounded per-user SQLite SHA-256 fingerprint cache (max 50,000 entries). Unchanged chart/audio files can reuse previously calculated hashes across app launches; stat signatures include device, inode, size, mtime and ctime.
- User profile location: %LOCALAPPDATA%/GH3ChartStudio/fingerprints.sqlite3 on Windows. Falls back to an ordinary in-memory dictionary when database access fails. GH3_DISABLE_DISK_CACHE=1 disables persistence.
- Cache stores only file paths, signatures and SHA-256 hex digests. It never deserializes arbitrary charts or exports and never bypasses export-time file hashing.
- Both Prepare Songs and Clean Only share the existing collection-session cache; scan completion writes new hashes to SQLite. Added regression tests for cross-instance hits, source changes, corrupt database recovery, and safe opt-out.
- This is the first phase of persistent indexing: parsed chart objects and metadata still undergo reinspection; persistent full-song analysis caching and skip-unchanged exports are not implemented. Check Windows CI and measure time saved before claiming improved throughput.

# 0.18.32 — Completion-order process scanning and partial-result recovery

- Collect process results in completion order, then return results in deterministic original folder order. A single long-running chart no longer blocks progress for finished songs.
- Reset a 45-second no-progress deadline only when a real worker finishes: avoids cumulative 45-second waits for each stalled file.
- On a broken or stalled process pool, terminate outstanding workers and inspect only unfinished song folders using threads. Preserve already-finished rows and source hash cache entries.
- Record `process_completed_before_fallback` in scan metrics for performance diagnostics.
- Add regression coverage for a simulated stalled pool and out-of-order partial completion. CI must validate release; persistent SQLite caching, skip-unchanged exports, and adaptive throughput benchmarks remain future milestones.

# 0.18.31 — Bound multi-core scans and cache verified startup tests

- Adds a 45-second maximum wait per worker result in the Python 3.11 process-pool scan. If a worker freezes, terminates outstanding worker processes and safely retries the scan with threads; logs the reason. An explicit regression simulates a hung pool without actually delaying the tests.
- Limits spawned process count to available song folders for small selections, avoiding needless child interpreter processes. Keeps real multi-core scanning for large packs and real venv Windows CI coverage.
- START_WINDOWS.cmd no longer executes the entire 450+ test suite on every unchanged launch: after a complete successful run, it stores a hash of app code, test code, dependency lock, Python runtime and installed packages. Any changed source/test/dependency invalidates the verification; install/repair and GH3_RUN_TESTS=1 still force full verification.
- New tests cover source-hash invalidation and the hung-worker fallback. The user’s original files, chart output, and audio encoding are not modified. GitHub CI plus real Windows testing required before calling v0.18.31 verified.

# 0.18.30 — Multi-core scanning now works when started from START_WINDOWS.cmd

- **Root cause of the 0.18.29 test failure.** The app runs from its `.venv`, whose `pythonw.exe` only redirects to the real Python. Python's multiprocessing can't start workers through that redirector (CPython bpo-35797), so scan workers died and every scan quietly used threads instead of several CPU cores. Workers now start from the real Python's `pythonw.exe` (still no console windows).
- Windows CI now also runs the multi-core tests from a virtual environment and requires real worker processes there; that step reproduced the failure before this fix.
- If multi-core scanning is ever unavailable, the scan status line now says why.

# 0.18.29 — Windows startup tolerates documented process-scan fallback

- Fixes user-reported startup test failure on Windows Python 3.11.9: `test_process_inspection_matches_threads_and_shares_hashes` expected `parallel=processes` unconditionally even when the application correctly fell back to threads after a process-start failure.
- Test still requires identical song inspection results, shared hash-cache entries, and correct two-worker multiprocess metrics when processes succeed; it accepts `parallel=threads` **only** when a nonempty `process_fallback` diagnostic explains why processes could not run.
- Keeps real production scanner behavior intact, including safe fallback to threads. Regression for explicitly blocked process creation remains in place.
- The user supplied a local Windows startup log showing 451 passed, 1 failed, 1 skipped. CI status for this new version must be checked before sharing its archive.

# 0.18.28 — Several song sources, duplicate songs kept once, audio plan per song

- **Several sources in one review.** "Add another source folder…" adds more song folders to the current review; dropping several folders at once scans them all. Every source is searched with all its subfolders. A folder inside another selected folder is counted once. Already-searched sources aren't searched again when you add one.
- **Output per source.** With several sources, the output folder holds one subfolder per source (for example `GH3 Cleaned Output\Pack A\…` and `GH3 Cleaned Output\Pack B\…`), each with its own cleanup.log. One source works exactly as before.
- **Duplicate songs are kept once.** A song is a duplicate when its files are byte-identical to another's, or when artist and title match (ignoring case, spacing and punctuation). The copy kept is the first one that's ready to export, in source order. Duplicates are unchecked and shown as "Duplicate · skipped (…)"; a new "Duplicates" filter lists them. Check one to export it anyway. Unchecked duplicates are written to cleanup.log as SKIPPED with the reason, so every scanned song is accounted for.
- **Audio plan per song.** Each song's details now say whether its audio will be copied as-is or re-encoded, and why (not Ogg Vorbis, several tracks mixed, timing silence added, or tag rewriting turned on). Re-encoding only happens in those cases while "Keep original song audio" is on (the default since 0.18.27).

# 0.18.27 — Multi-core scans, parallel export, keep original audio

- **Scans use more CPU cores.** Collections of 12 or more songs are checked in separate worker processes (up to 8, one fewer than the CPU's thread count), so chart reading is no longer limited to one core. Smaller scans keep using threads, because starting processes takes about a second. If worker processes can't start, the scan falls back to threads and the scan report says why. Workers run with pythonw.exe, so no console windows appear.
- **Export runs several songs at once** (up to 6). Output folder names are chosen first, in song order, so same-named songs still get "(2)". cleanup.log stays in song order.
- **Keep original song audio when possible** (new checkbox, on by default). An Ogg Vorbis recording that needs no timing change is copied byte-for-byte instead of re-encoded. Before, batch cleaning re-encoded almost every song just to rewrite its title/artist tags, which GH3 and TheGHOST don't read; each re-encode was slower and a second lossy encode. Turn the box off to re-encode and update tags as before. Audio is still re-encoded when it must be: MP3/WAV/FLAC/Opus sources, several instrument tracks mixed into one, added leading silence for timing, or a broken file recovered through FFmpeg.
- **Timing.** Each exported song gets a TIMING line in cleanup.log (source check, audio and whether it was copied or encoded, chart/files, total), and the FINISHED line includes total seconds. Scan reports include time per stage (chart reading, audio checks, hashing, other) and how many songs ran at once.
- The app's start files (`run_app.py`, `gh3studio/__main__.py`) load the interface only when run directly, so worker processes don't load Qt or open windows.
- Edge case: a song that fails during export may leave its planned folder name unused, so a later same-named song in that batch can be "(2)" with no unnumbered folder.

# 0.18.26 — Cancel, reuse scans across workspaces, faster checks

- **Cancel next to the progress bar.** Any operation that can stop early (scans, re-checks, exports) now shows a Cancel button beside the progress bar at the bottom of the window. It changes to "Cancelling…" until the song in progress finishes. The Cancel buttons in each workspace still work.
- **Cancelled scans say so.** A cancelled scan lists the songs it finished and says "Scan cancelled: N of M song folders checked" instead of looking complete.
- **Switch workspaces without rescanning.** Prepare songs and Clean only now share one review session. After scanning a collection in one, opening the other checks the same songs there automatically without searching the folders again, and unchanged files are not re-read for hashing. Switching back keeps each workspace's results. Exports still re-read and verify every source file.
- **Changing Prepare's source difficulty or sustain option** re-checks the songs already in the queue instead of rescanning the folder. Song details or audio you chose yourself are kept; everything else is re-detected as in a new scan.
- **Faster inspection.** Songs are checked up to four at a time; results and their order are the same as checking one at a time. The scan report records how many ran at once.
- Choosing a folder still does a fresh folder search, so new song folders are picked up.

# 0.18.25 — Faster review queue

- After a single-song recheck (Edit song details, choose audio or chart, timing review) or a compatibility-option change, only the changed songs' rows are updated. Before, the whole queue was rebuilt each time.
- The selected song, scroll position, search and filter stay where they were. Before, the selection jumped back to the first song after a compatibility option was changed.
- Check marks behave as before: a blocked song is unchecked, a song keeps your mark when its source is unchanged, and songs newly fixed by a compatibility option are checked for your review.
- No change to scanning, cleanup, export, or original-file protection.

# 0.18.24 — Agent-independent handoff and CI maintenance

- Corrects outdated GUI test assertion after Home buttons were relabeled for clarity, using the new Prepare Songs label.
- Adds a dedicated handoff README for Claude, Codex, and other agents with code locations, workflow, release expectations, safety constraints, and verified vs unverified outcomes.
- User reported that hands-on Prepare Songs/cleanup testing is working as of December 4, 2026. This is user validation, not proof of GH3 Wii gameplay compatibility for every chart.
- The v0.18.23 Windows CI run failed only due to a stale text expectation: 436 passed, 1 failed. Run CI for v0.18.24 before calling the new release verified.

# 0.18.23 — Distinguish Prepare Songs and Clean Only

- Home now presents two equally visible choice cards, clearly differentiating automatic four-fret Medium/three-fret Easy creation from compatibility cleaning without new difficulty patterns.
- Prepare collection view explicitly identifies automatic Medium + Easy generation, the Expert/Hard source selector, and replacement only in exported copies.
- Clean Only collection heading explicitly states it retains existing difficulties; both workflows continue to share the underlying reliable scan/review/export implementation.
- Regression tests assert Home choices lead to distinct panels with mode-specific headings and source controls. No chart conversion or output logic changed.

# 0.18.22 — Correct output destination when Desktop is scanned

- When the selected source collection itself is Desktop, cleaned output now defaults to `Desktop/GH3 Cleaned Output/Desktop/` instead of incorrectly using `<user profile>/GH3 Cleaned Output/Desktop/`. A collection selected *inside* Desktop still defaults to `Desktop/GH3 Cleaned Output/<collection>/`.
- The Desktop-only exception permits output inside the dedicated GH3 Cleaned/Four Fret/Compatibility Test output folder while refusing arbitrary export destinations inside the scanned source tree. The scanner explicitly skips generated GH3 output folders when scanning Desktop to avoid importing its own previous exports.
- New GUI and backend regression tests cover Desktop default path, successful export, original-source preservation, rescanning without duplicate generated charts, and safe-path restrictions. Existing custom destinations outside the scanned root still work.
- Python ZIP continues to be built and uploaded alongside the optional unsigned EXE. Do not advise bypassing Chrome download warnings.

# 0.18.21 — Restore Python ZIP alongside optional Windows installer

- Every Windows CI build now produces a `GH3ChartStudio-Python-<version>.zip` archive containing the tracked app source, `START_WINDOWS.cmd`, requirements and supporting assets. Unzip and run `START_WINDOWS.cmd`; Python 3.11 x64 is bootstrapped as before. This avoids requiring a separately downloaded unsigned installer EXE.
- Existing Inno Setup installer is retained as an alternative, **not claimed to be signed**. No Azure account or signing credentials are required to produce or run the Python package. A successful GitHub test does not guarantee the EXE passes Chrome Safe Browsing.
- GitHub Releases now attach both Python ZIP and EXE when a matching-version release workflow successfully completes. CI artifacts also contain a separate portable Python ZIP.
- Source archives are constructed deterministically from Git-tracked files, never .venv or generated installer outputs. Do not bypass Chrome security warnings to obtain unsigned EXEs; prefer the ZIP while publisher signing is unresolved.

# 0.18.20 — Organize exports by source collection folder

- Default cleaned export destination is now `<source parent>/GH3 Cleaned Output/<source folder name>/`, not a shared flat `GH3 Cleaned Output` folder. For example, scanning `Puppetz 1` creates `GH3 Cleaned Output/Puppetz 1/<artist - song>/notes.chart`.
- Default four-fret export similarly uses `GH3 Four Fret Output/<source folder name>/`. Isolated compatibility test export uses `GH3 Compatibility Test v0.18.20/<source folder name>/`.
- Existing songs remain organized inside their own import folders (TheGHOST requires each song's notes.chart, song.ogg and song.ini together). The source songs remain unchanged. Explicit user-selected output paths are honored, with no forced renaming.
- Added GUI regression for two distinct parent song collections and normal export contents; verify Windows CI before offering installer.

# 0.18.19 — Reviewed Wii note-density test conversion and metadata validation

- Added a default-OFF **Allow reviewed high-note-count Wii test conversion** option. Scans now flag guitar difficulties exceeding 3,500 fret gems; when explicitly enabled, the program creates an altered working copy capped at 3,400 gems and records before/after counts. Whole simultaneous chords are retained or removed together, original note ticks/BPM and audio stay unchanged, and orphaned forced-note markers are removed. Gameplay density and Star Power coverage WILL change; review in TheGHOST and Dolphin before acceptance.
- Extended targeted rechecking and the isolated compatibility-test export to include these density conversions. Dedicated sibling output is now `GH3 Compatibility Test v0.18.19`; originals are never overwritten.
- Correct only a demonstrably reversed artist/title pair where both source values match the opposite parts of an `Artist - Title` song-folder name exactly. Preserve manual song-info edits. Invalid Unicode replacement characters are reported for manual correction; no unreliable guess about original characters.
- Added focused tests for deterministic density reduction, default-blocking/explicit opt-in, source preservation and metadata review. Do not claim GH3 Wii safety solely from the approximate threshold; real-game validation still needed.
- All runtime/package/documentation versions updated for Windows installer build.

# 0.18.18 — Deep subfolder discovery diagnostics

- Explicitly verifies nested song collections through seven or more subdirectory levels with a regression test covering several packs and unrelated files. The scanner already uses recursive os.walk; this patch does not impose or remove a depth limit.
- Counts visited directories, discovered chart candidates and maximum subfolder depth; displays the coverage in the scan summary and saves it to the existing diagnostic report.
- Clearer collection-folder picker and help text; empty result explains that only unpacked .chart/.mid files are recognized (ZIP/.sng are not unpacked automatically).
- Source files remain unchanged and full export integrity checks are preserved. Need Windows CI and a scan of the user's actual nested directory layout before claiming their missing songs are discovered.

# 0.18.17 — Faster audio inspection and measured folder discovery

- The scan inspects the main recording's audio format, metadata, sample rate, channels and frame count using one SoundFile handle, instead of opening the file again for tag filling and sf.info. Validation and SHA-256 source fingerprinting remain in place.
- Recursive discovery uses os.walk to filter chart/MIDI filenames before resolving and statting them. Symlinks are excluded; the same chart-preference and ambiguity rules remain.
- Scan metrics record discovery and inspection durations and appear in the completion status and saved scan report.
- Added regression tests for scan metrics and single audio metadata/header inspection. Actual speed improvements need validation with a real Facelift Pack and Windows CI; TheGHOST/Dolphin acceptance remains pending.
- Runtime, package, README, changelog, and handoff versioned together; no release until tests pass.

# 0.18.16 — Avoid repeated large audio hashes during scan review

- Review-session SHA-256 cache reuses verified digests for unchanged chart, song.ini and audio files after toggling compatibility options or rechecking a song. File identity, size, modification time and change time must match for reuse.
- Export retains the strict uncached SHA-256 comparison and rejects any source changed since the scan. A new full scan clears the cache. First scan still reads each audio file once for hashing.
- Added automated regression test for cached audio, invalidation, and export rejecting modified audio. Windows CI and real pack timing still need confirmation.
- Further opportunities identified but intentionally not yet changed: duplicate opening of audio for tags/validation/samplerate; recursive walking of all files; per-option re-parsing of affected charts.

# 0.18.15 — Targeted review instead of redundant full rescans

- Toggling reviewed MIDI SysEx removal or reviewed odd-meter conversion now re-inspects **only affected song rows**, not the entire recursive source collection. The existing queue, normal export destination, filter and checked ready songs are preserved, and newly unblocked songs are checked for review.
- Review approval resets on changed compatibility options so exporting still requires explicit approval. Full scan remains available when selecting a new source folder; changing Medium difficulty/source remains a deliberate full rescan.
- Corrected isolated test-export folder label to `GH3 Compatibility Test v0.18.15`. Existing v0.18.14 test results remain separate.
- Updates runtime version, package version, README, changelog and handoff. Run Windows GUI regressions and verify TheGHOST/Dolphin before release.

# 0.18.14 — Fix Windows UI width regression in compatibility-test export

- Moved the new Export reviewed fixes for testing button to its own compact row to prevent the crowded footer from widening the entire window. v0.18.13 CI failed nine 1024×700/wide-font GUI layout tests and generated no installer; v0.18.14 requires a fresh CI pass before distribution.
- The compatibility-test export behavior remains: eligible reviewed songs only, outside the source and normal output collections. Published v0.18.11 remains unchanged while review continues.

# 0.18.13 — Separate compatibility-test exports (review branch)

- Added **Export reviewed fixes for testing** to Clean only and Prepare songs. It exports only checked, ready songs with explicitly reviewed guitar MIDI SysEx removal or odd-meter 4/4 changes to a separate sibling folder, `GH3 Compatibility Test v0.18.13`; normal export destination and other selected songs are not affected.
- The test export still requires review approval and retains normal source immutability, scan fingerprint checks, logs, and validation reports. Both conversion options remain OFF by default. No claim of game compatibility until the output is imported in TheGHOST and run in Dolphin.
- Bumped runtime, package, documentation and handoff to 0.18.13; Windows Actions derives installer name from runtime version.

# 0.18.12 — GH3 compatibility review build (not yet released)

- Adds opt-in, review-required cleanup for unsupported guitar-track MIDI SysEx and odd time signatures (converted to 4/4 only in the output). Source files, note/phrase ticks, and BPM are preserved; altered meter grouping and discarded gameplay SysEx may affect playing behavior.
- Adds strict outgoing GH3 chart audit: allowed difficulty markers and HOPO flips, Medium without Orange, supported section/end events, meter checks and conservative gem-count limits. Strips unsupported chart/INI metadata; exports notes.chart rather than notes.mid and removes stale MIDI on replacement.
- Regression tests added; Windows CI previously passed on the earlier review-branch commit. v0.18.12 requires its own fresh Windows CI pass plus TheGHOST import and Dolphin gameplay testing before releasing.
- Version synchronized across package, runtime, installer workflow, README, changelog, and handoff. This is a review-branch build; do not treat it as a published or gameplay-certified release.

# 0.18.11 — Exports no longer include notes.mid

GH3 itself reads neither .chart nor .mid: TheGHOST converts whichever one it is given. Its MIDI importer drops sustains shorter than 160 ticks, so notes.chart was always the recommended file and notes.mid was a redundant second copy.
- Single-song exports (converter, audio drafts, variations, Orange-only copies) now write notes.chart, song.ini, validation.json and settings.json. The collection cleaner already wrote no MIDI.
- Re-exporting into a folder that has an old notes.mid from an earlier version removes it, as before.
- MIDI is still read as an input: songs that only come as notes.mid (Attack Attack!, Machine Head, Frankenstein, Red Hot Chili Peppers, Nothing More) still import and export as notes.chart.

# 0.18.10 — Offer to skip songs that can't be exported

- When checked songs are blocked (a problem found during the scan, such as a 7/8 meter, an unsupported MIDI format or a broken chart), Start cleaning no longer sends them into the export to fail. The Results tab lists each one with its reason, and a "Skip N and export M" button exports the rest. Fix a song instead and it becomes ready.
- Skipped songs are recorded in cleanup.log as "SKIPPED | path | reason" (no error traceback), in cleanup_summary.json with status "skipped", and in the finish message.
- If none of the checked songs can be exported, nothing starts and the reasons are listed.
- Problems that only appear while exporting a song (for example an audio file that can't be written) still mark just that song as failed; the batch continues.

# 0.18.9 — Five Facelift Pack failures fixed

From Bob's 0.18.8 run of Facelift Pack 1 (25 exported, 10 failed):
- Year tags: chart/song.ini years written ", 2008" (an old Frets on Fire habit) now go into song.ogg as "2008". A fuller date already in the recording for the same year (2008-07-07) is kept.
- MIDI files with a data value above 127 ("data byte must be in range 0..127": Attack Attack!, Machine Head, Frankenstein) are read the way Clone Hero and Moonscraper read them: the value becomes 127, with a warning. Other MIDI errors still stop the song.
- Chart events with quotes inside their text ("Events, tick 19920: Extra data": Joan Jett) are read like Clone Hero does: the text between the first and last quote, inner quotes turned into single quotes, with a warning. Unquoted event text is accepted too.
- Time signatures: TheGHOST reads every signature as x/4, so 6/8 would play as 6/4 bars, twice too long. Meters with an exact x/4 form are rewritten with the same bar length (6/8 -> 3/4, 12/8 -> 6/4, 2/2 -> 4/4) and listed in the song's changes; notes and tempo are untouched. Meters with no x/4 form (7/8, 5/8, 3/8) still stop the song, now naming the meter and tick.
- "Ogg Vorbis audio read-back mismatch" (Slash Guitar Battle): one likely cause, a recording whose header states a length that doesn't match the audio that decodes, is now handled. The error now names the expected and actual frames, sample rate and channels, so any remaining cause is visible in cleanup.log. The full-decode check on every exported song.ogg now counts frames as they really decode (it previously trusted the stated length). Up to one second of difference at the end is accepted with a warning (the start, and chart sync, are unchanged); larger differences go to FFmpeg recovery and are refused if it can't match the header.
- Not changed: Guitar SysEx in MIDI (Nothing More - Fat Kid) is still unsupported.

# 0.18.8 — Install-time tests pass on PCs that block PowerShell scripts

Bob's install of 0.18.7 stopped at the test check: 399 passed, 1 skipped, 1 failed. test_powershell_installer_entry_points_parse ran PowerShell without -ExecutionPolicy Bypass, and his PC's execution policy blocks scripts ("running scripts is disabled on this system"). GitHub's Windows runner allows scripts, so CI passed. The installer, uninstaller shortcut, .exe installer and the other PowerShell test already pass Bypass; the test now does too. No app behavior changed.

# 0.18.7 — Blank audio tags no longer block a song; all song info edits in one list

Bob's Facelift Pack batch: Zakk Wylde Guitar Battle failed with "Audio write Ogg metadata failed … Error : bad string." Its song.ogg (an FL Studio export) has Title, Artist, Genre, Comment and Contact tags that exist but are empty. Export filled Title/Artist/Genre from song.ini but copied the empty Comment into the new song.ogg, and the audio library refuses to write an empty tag.
- Empty or blank audio tags are now removed when song.ogg is written. They hold no information and the game and TheGHOST don't read them; the audio is unchanged. Title, artist, album, year, genre, track and copyright still come from the chart/song.ini; any other tag with text is kept.
- An Ogg that is copied unchanged keeps its tags as they are (a blank tag there is harmless), so no extra re-encoding is done just to drop blanks.
- New "Song info changes" tab in the collection review lists every song-info edit for every scanned song at once: song, field, old value, new value and why (audio tags filled from song details, blank tags removed, track-number prefixes removed). Click a row to select that song; use Edit song details… to change a value.
- Each exported song's validation.json lists audio_export.tag_changes, and cleanup.log adds a SONG INFO line per song.
- Verified on Bob's real Zakk Wylde song.ogg with libsndfile 1.2.2: the old tag set fails with "bad string"; the new one writes, reads back with the expected tags, and decodes all 9,790,836 frames. Tests: tests/test_song_info.py.

# 0.18.6 — Downloaded MIDI charts no longer blocked by overlaps or track names

Bob: songs blocked with "No PART GUITAR or T1 GEMS track found" and "Overlapping MIDI pitch 84 at 166464".
- Same-fret overlaps (a fret restarted before its note-off; pitch 84 = Hard green) end the earlier note where the next starts, like Clone Hero/Moonscraper, instead of blocking the song. Stray note-offs are ignored and notes without a note-off end at the track end; each is listed in the song's warnings.
- Guitar track names are matched regardless of capitalization, spaces or underscores (Part Guitar, PART_GUITAR). Lead guitar (PART GUITAR, T1 GEMS) is preferred; PART GUITAR COOP or PART RHYTHM is used only when there is no lead guitar, with a warning.
- A MIDI with no guitar part at all is still blocked, but the message now lists the tracks it does contain (e.g. PART DRUMS, PART VOCALS).
- Note: TheGHOST "Star Power 0 (Forced)" is TheGHOST's ForceNoStarPower setting (Project screen > Default Settings > 3. Notes), not an export problem.

# 0.18.5 — Keep forced HOPO/strum notes for TheGHOST

- Bob: TheGHOST's chart edit step showed 0 forced notes for every song. Cleanup removed every source marker, including forced notes (N 5 / E *), which TheGHOST supports, so songs played with automatic HOPO guesses instead of what the charter wrote.
- Each note's authored intent is now kept: what it was meant to be in Clone Hero (its natural HOPO guess, flipped by a forced marker; song.ini hopo_frequency / eighthnote_hopo honoured). Tap notes, which GH3 does not have, become forced HOPOs. Open notes are still removed.
- TheGHOST forced flips (N 5) are then written wherever TheGHOST's own guess at HOPO measure 2.95 would differ, on Easy, Medium, Hard and Expert (Medium/Easy follow their source difficulty), so the four-fret conversion keeps the intent even where removing Orange changes the automatic guess.
- Applies to Prepare my songs (single song and collections) and Clean only. Songs without forced or tap notes export exactly as before.
- Set TheGHOST's HOPO measure to 2.95: the flips are calculated for that setting.
- Timing shifts and synchronization move forced flips with their notes. Each song's changes list the authored forced/tap counts and flips written.
- Tests: tests/test_hopo_intent.py (6 cases incl. every difficulty after Orange removal); five existing tests updated from "no markers after export" to "only TheGHOST flips on real notes, playing as authored".

# 0.18.4 — Safer updates and correct shared audio streams

- Script installer stages the complete payload before touching the installed app, retains the complete previous installation (including its environment), and restores it if setup or tests fail. Failed files/logs are retained separately. New dependencies are installed at the final path. Concurrent installers are locked out. Backups intentionally require manual removal after a successful upgrade.
- Compiled installer delegates to that same transaction instead of deleting live files itself. Shortcuts/registration are published after setup passes.
- Update download is modal; completion rechecks chart jobs and cancellation before launching the installer. App close rejection is respected.
- Audio discovery includes each physical recording once across stream roles, including hard links. Distinct recordings remain distinct even when their bytes match. Exclusions are reported.
- Added real PowerShell transaction and parser tests plus GUI update-race and audio-level regression tests. See docs/M18_4_RELEASE.md for evidence and Windows checks.

# 0.18.3 — Next batch after an export shows its songs

Bob: after finishing one folder, dropping the next folder did not produce songs.
- The collection screen's search box and "Save to" box accepted dropped folders as typed text (the search text then hid every row, or the output path was replaced) instead of letting the window scan the folder. They no longer accept drops.
- Each new scan clears the search text, resets the Needs help / Ready filter and shows the selected-song details, so leftovers from the previous batch cannot hide new songs.
- Exporting from Prepare my songs left the app in Clean only mode, so Home's Continue opened the empty Clean only page and progress went to the wrong screen. It now stays in Prepare my songs.
- New test: two batches back to back (drop, export, drop the next folder).

# 0.18.2 — Check for updates at every start

- The update check now runs every time the studio opens (about 1.5 s after the window appears) instead of once a day. When a newer GitHub release exists it shows the Download and install prompt; choosing Later asks again next start. Nothing is shown when up to date, offline or when releases are not visible.

# 0.18.1 — Prefer the release ZIP Bob attaches

- Download and install now uses a GH3_Chart_Studio_*.zip attached to the GitHub release when present (the package Bob drops on each release), and falls back to GitHub's automatic source ZIP otherwise. Either way the version inside must match the release, or nothing is installed.

# 0.18.0 — Download and install updates from inside the app

- When a newer GitHub release exists (daily check, or About -> Check for updates), the prompt offers Download and install.
- The app downloads the release's source ZIP (GitHub creates it automatically for every release), checks it is undamaged, has no unsafe paths and is exactly the announced version, closes, and starts "Install GH3 Chart Studio.cmd" from it. The installer waits up to 30 s for the app to close, then installs as usual (setup and tests once; Start menu entries kept).
- Download problems are reported and the app stays open. A running job blocks the update until it finishes.
- Requirement: the app must be able to see the releases. While the repository is private, the check reports that no public release was found.

# 0.17.0 — Remove track-number prefixes from Artist and Title

- Bob: 0.16.7 installed and running. Renaming tools add "1. ", "3." etc. to Artist or Title to mark track order; almost no artist names contain such numbers.
- Song scans (Prepare my songs and Clean only, single songs and collections) and the single-song export review remove a leading 1-3 digit number followed by a period from Artist and Title: "1. Metallica" -> "Metallica", "03.Enter Sandman" -> "Enter Sandman", "3. 1979" -> "1979".
- Names that only start with numbers are kept: "3 Doors Down", "311", "The 1975", "10.000 Maniacs", "2.0", "5.5 Hours".
- Each removal is listed in the song's warnings and changes. A value typed by hand in the metadata editor is kept as typed. Album and other fields are not changed.
- The cleaned names flow into notes.chart, song.ini, song.ogg tags and the "Artist - Title" folder name.

# 0.16.7 — Root cause of the install-time test freeze

- Bob's 0.16.6 install froze again in tests/test_stems_gui.py, this time with the worker inside soundfile's open (0.16.5: inside realpath). The worker stops wherever it is when the deadlock forms, so the location is not the cause.
- Cause: since v0.3.0, test_gui.py has an autouse fixture that disposes closed windows (and their Qt media players) between tests, because media-player teardown during another test's busy worker can deadlock. It only applies to modules that import it; the new test_stems_gui.py and test_playback_source.py did not.
- tests/conftest.py now disposes closed Qt windows after EVERY test, in every module, so new test files cannot miss it. The 150 s hang safety net stays.
- No application code changed in this release.

# 0.16.6 — Install-time test hang: fix and safety net

- Bob's install of 0.16.5: 293 tests passed, including test_external_stem_analyzed_original_mix_retained (the 0.16.4 fix held). Then tests/test_stems_gui.py hung 60 s with the worker thread inside Path.resolve() (Windows realpath) at the start of stems.cached_mix.
- cached_mix builds its cache key with os.path.abspath + os.stat instead of Path.resolve().
- New tests/conftest.py: any single test running 150 s prints all thread stacks to the log and ends the run (exit 3), so setup reports a failure instead of freezing until cancelled. Verified locally with a deliberately stuck test.

# 0.16.5 — Bug review fixes

Review of everything changed since 0.13.1 (stems, lean export, playback, installer, updates):
- Playback: the 0.16.4 "already loaded" shortcut would also skip a recording that had FAILED to load, so choosing it again could never retry. It now reloads unless the current load succeeded.
- Separate tracks: a file named in the chart (MusicStream/GuitarStream...) now always wins over a same-role file found by name (e.g. MusicStream=backing.mp3 beside song.ogg used song.ogg before).
- Separate tracks: cached preview mixes in the temp folder (tens of MB each) were never deleted; only the 6 most recent are kept now.
- Single-song view: songs made of separate tracks lost title/artist tags from the main track (the temporary mix has none); they are filled from the main track again.

Known minor gaps (not changed): mixing runs before a song's chart checks, so a blocked song still spends time mixing; editor exports of separate-track songs do not record audio_stems; script-installer shortcuts have no taskbar app ID (the Inno installer sets it).

# 0.16.4 — Avoid reloading an already-open recording

- Bob's install run of 0.16.2/0.16.3 hung for 60 s in test_external_stem_analyzed_original_mix_retained (restore_mix -> open_path -> show_analysis) and was cancelled. The same test passed in his two earlier runs that day and hung once before in 0.5.6: an intermittent Qt multimedia (FFmpeg backend) freeze.
- Playback no longer re-sets the media source when the requested recording is already loaded; re-setting rebuilt the FFmpeg backend for no reason, the most likely trigger of the freeze. New test: tests/test_playback_source.py.
- Not proven fixed: the hang is intermittent. If it recurs, the trace in start_windows.log is needed.

# 0.16.3 — Uninstall in the Start menu

- New Start menu entry "GH3 Chart Studio - Uninstall" (script installer and the Inno Setup installer). It removes the shortcuts, the Settings > Apps entry and the program folder, including its private Python environment. Songs and exported song folders are never touched.
- Uninstall is still also available in Settings > Apps > Installed apps.

# 0.16.2 — Test correction

- Windows run of 0.16.1: 334 passed, 1 failed with KeyError 'padded_frames'. The audio fix worked (the clip check passed); the test itself checked padding on the longest track (guitar), which is never padded. It now checks that the two shorter tracks are padded to the mix length. No app code changed.

# 0.16.1 — Mixed tracks never clip after Ogg encoding

- Bob's Windows install of 0.16.0: 334 passed, 1 failed. The stem-mix test decoded song.ogg with a 1.023 peak: the mix was limited to 0.98, and lossy Vorbis encoding overshot it.
- Mixes of separate tracks are now kept at or below -1 dBFS (0.891) before encoding; the whole mix is turned down evenly only when needed. FFmpeg Vorbis check of the worst case (flat signal at 0.891) decodes at 0.921.
- The test now uses realistic tones and still requires the decoded song.ogg to stay below full scale.

# 0.16.0 — Lean, guitar-only GH3 export

- Exported song folders contain only what Guitar Hero III guitar play uses (no drums, microphone/vocals, keys, bass or 6-fret data).
- notes.chart: the four guitar difficulties only (as before), [Events] keeps practice sections and end; lyrics, vocal phrase markers, crowd/venue and other Rock Band/Clone Hero cues are removed. [Song] header keeps identity, Offset, Resolution, preview times and MusicStream.
- song.ini: identity, song length, delay, preview times and guitar settings only; drum/vocal/keys/bass/GHL difficulties, pro-drums, video, icon and similar keys are removed.
- song.ogg is unchanged in principle: it is still the complete song, including the sound of drums and vocals.
- Everything removed is listed per song in validation.json (gh3_lean). Applies to single songs, collections and editor exports.
- Policy change: extra song.ini fields were previously preserved; they are now dropped unless GH3 uses them.

# 0.15.0 — Songs with separate audio tracks

- Songs downloaded as separate tracks (song/backing + guitar, rhythm, bass, keys, drums, vocals) are detected and mixed into one song.ogg for both single songs and collections. Before, song.ogg alone was used, which drops the guitar, or the song was blocked.
- Mix keeps every track at its original level, places mono tracks in both channels, pads shorter tracks with silence, resamples a track with a different sample rate, and turns the whole mix down evenly only if it would clip.
- preview and crowd tracks and unrecognized files are left out and listed. Duplicate formats of the same track prefer Ogg. Chart MusicStream/GuitarStream/... entries are honoured.
- A track libsndfile cannot decode is recovered with FFmpeg (header-checked); an unreadable track blocks the song with its file name.
- Single-song view mixes once (cached in the temp folder) so preview playback and export use the same mix. validation.json records every track, hash, padding, resampling and gain as audio_stems; cleanup.log notes the mix.
- A lone audio file named like an instrument (e.g. guitar.ogg) is still treated as the full song, with a warning.
- Source files are never modified.

# 0.14.1 — Installer that works straight from the ZIP

- New "Install GH3 Chart Studio.cmd" (installer/install.ps1): double-click after extracting the ZIP. No compiled setup .exe needed.
- Installs per user to %LOCALAPPDATA%\Programs\GH3 Chart Studio, runs setup and tests once, creates Start menu entries (GH3 Chart Studio, GH3 Chart Studio - Repair) and a desktop icon, and registers in Settings > Apps with Uninstall (installer/uninstall.ps1).
- Uses the same Apps entry as the Inno Setup .exe, so the two never appear twice. The Inno Setup .exe built by GitHub Actions remains the preferred installer when available.

# 0.14.0 — Windows installer, app icon and update check

- New per-user Windows 10/11 installer (Inno Setup, installer/GH3ChartStudio.iss): no administrator prompt; installs to %LOCALAPPDATA%\Programs\GH3 Chart Studio.
- Setup and the full automated test suite run once during installation (START_WINDOWS.cmd --install). Start menu and desktop shortcuts then open the studio directly with no setup or tests.
- Start menu: GH3 Chart Studio and GH3 Chart Studio - Repair (re-runs setup/tests). Optional desktop icon (on by default). Upgrades install over the old version and reuse unchanged dependencies; uninstall removes the program and its private Python environment.
- New app icon and logo from Bob's artwork: window/taskbar icon, shortcuts, installer and About screen.
- Check for updates: About screen button, plus a quiet once-a-day check that only speaks up when a newer GitHub release exists. Nothing downloads or installs automatically. A private repository or no internet gives a plain message, never an error.
- GitHub Actions workflow runs the full test suite on Windows for each push to main and builds the installer; a published release gets the installer attached and must match the app version.
- START_WINDOWS.cmd without arguments behaves exactly as before (setup + tests + launch) for source checkouts.

# 0.13.1 — Combined release: 0.13.0 plus the window fit fix

- Brings the 0.11.4 window fix (made in parallel from 0.11.3) into the 0.13.0 line; no other behaviour changes.
- Main window sizes itself to the screen's usable area and opens centred with its title bar visible, instead of a fixed 1180x840.
- Dialogs (cleanup review, sync review, export review, editor, first-run notice, About) shrink to fit the screen when needed.
- Startup progress window fits small screens and opens centred.
- Version numbering: 0.11.4 existed only on GitHub and the v0.11.5 GitHub release tag pointed at that same commit; 0.13.1 supersedes both.

# 0.13.0 — Streamlined preparation interface

- One primary Home action, Prepare my songs, with secondary Clean only.
- Shared chart/folder toolbar; duplicate collection picker removed from view.
- Clear Choose songs / Review / Export steps and combined action labels.
- Home folder drops use combined preparation.

# 0.12.0 — Convert and clean in one workflow

- Four-fret conversion automatically cleans all four difficulties for single songs and collections.
- Single-song export applies song.ini delay automatically, with padding recorded once.
- Repair details remain reviewable; original source files stay unchanged.

# 0.11.3 — Direct collection import for challenging Medium

- Visible Choose folder action in Four-fret workspace; recursively scans nested song folders.
- Folder drops and guided folder paths route to the conversion queue, not Clean songs.
- Preserve orange workflow identity during scans; chart-file opens return to single-song view.

# 0.11.2 — Prevent clipped collection help

- Move collection source settings into the scroll area; wrapped explanation cannot shrink below its requested height.
- Keep output controls fixed and retain all layout assertions.

# 0.11.1 — Large-text startup layout fix

- Wrap collection source-difficulty help text so hidden/active pages fit small windows.
- Regression coverage checks long help text, both collection and single-song views, and visible export controls.
- Keep startup tests enabled; no dependency or chart/audio processing changes.

# 0.11.0 — Embedded bulk workflow and reusable exports

- Removed bulk popup; main Four-fret workspace switches between single-song and collection views.
- Stable output directories; validated replacement with normal-error rollback, preserved extras and append-only run log.
- Recognize source identities to update correct folders without overwriting unrelated same-title songs.

# 0.10.0 — Three-fret Easy and complete difficulty slots

- Single/bulk four-fret conversion now produces Easy G/R/Y and Medium G/R/Y/B.
- Retains existing Hard/Expert; fills missing slots with selected source.
- Preserves source rhythm in all-removed fallback and rejects empty converted slots before export.

# 0.9.1 — Song identity folder names

- All song-folder exports use Artist - Song Title; no numbered prefix or timestamp.
- Case-insensitive collision suffixes protect existing files; metadata remains intact.

# 0.9.0 — Bulk four-fret Medium

- Recursive collections, Expert/Hard source policy and optional sustain transfer.
- Shared queue selection, metadata/audio repair, worker progress, cancellation and per-song logs.
- Medium-only conversion/repairs; source files unchanged and other tracks retained with shared sync translation.

# 0.8.1 — Automatic song.ini delay

- Clean Songs normalizes stored delay automatically, without per-song synchronization confirmation.
- Chart Offset is ignored by this user-selected policy; missing delay is zero. Source files unchanged.
- Optional manual timing tool and adjustment logs retained; eight new regression cases.

# 0.8.0 — Interactive chart editing

- Transactional preview editor, note/sustain drags, star power, HOPO/strum and pattern actions.
- Undo/redo, audio navigation, full-song export preserving source files and four-fret Medium.
- User reports 0.7.3 playing in Dolphin; new editor acceptance pending.

# Changelog

## 0.7.3 — November 18, 2026

Built-in strict FFmpeg fallback for source audio decoding failures, verified header
frame/rate/channel preservation, atomic Ogg export and clearer stage/file errors.
Automatic setup of pinned imageio-ffmpeg; recovery shown in results and logs.
263 tests passed, plus the supplied original Opus recovered through the cleaner
with a synthetic chart. Native Windows/game acceptance pending.

## 0.7.2 — November 18, 2026

Per-song synchronization review in Clean songs; normalize an explicitly selected
shift with exact chart translation and audio padding, zero exported delay and
logged changes. Safely remove matching editor anchors; conflicting timestamps
require explicit retention of the existing BPM map. Thirty-two new tests; 257 passed
on Linux/offscreen. Native Windows/game acceptance pending. See
docs/M7_2_IMPLEMENTATION_LOG.md.

## 0.7.1 — November 18, 2026

Fix shared-header minimum width after Windows startup reported five small-window
failures. Stack/wrap branding and split the Medium footer actions into two rows.
Keep the existing size limits and startup test gate. Add wide-font regressions
and detailed layout reports on assertion failure. 225 tests passed on Linux with
Qt offscreen; native Windows acceptance remains pending. See
docs/M7_1_IMPLEMENTATION_LOG.md and docs/M7_1_WINDOWS_GUIDE.md.

## 0.3.0 — November 14, 2026

Local audio decoding, spectral/energy attack analysis, tempo/beat estimates, manual
BPM and draft shift, waveform preview, onset-aligned four-fret drafts, authored
tempo preservation, learned-pattern transfer and offset/drift diagnostics.
Unicode title handling and Qt disposal fixes. See docs/M3_IMPLEMENTATION_LOG.md.

## 0.2.0 — November 14, 2026

Local pattern library: recursive scans, SQLite storage, deduplication/resume,
feature and repeated-motif extraction, similarity search, pattern preferences,
three seeded variation modes and a dedicated GUI workspace. 74 tests passed,
with additional GUI stress and independent export checks. Windows/gameplay
acceptance remains pending. See docs/M2_IMPLEMENTATION_LOG.md.

## 0.1.0 — November 13, 2026

Initial Milestone 1 source release: authored-chart conversion, four-fret Medium,
PySide6 GUI, paired chart/MIDI export, compatibility validation, 53 automated tests,
independent format checks, Windows scripts and pinned dependency lock.
Windows executable and in-game acceptance remain pending.
