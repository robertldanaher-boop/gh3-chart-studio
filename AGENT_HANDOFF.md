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

## Collection planning — agreed December 15, 2026

- Start with a configurable target of 100 unique songs per ISO; this is a conservative planning target, not a proven engine maximum.
- Future planner: deduplicate by normalized artist/title and file identity, estimate compiled size with explicit uncertainty, split into flat TheGHOST-ready collection folders, support artist/genre/difficulty grouping, record manifests and gameplay validation.
- Test 100, then 120, 150, and only then 200 songs if prior stages succeed; verify entire setlist navigation, tracks at the end, score saves and reload after Dolphin restart. Record compiled sizes and failure symptoms. Preserve original ISO and source songs. No assumed maximum from compression alone.
- Keep experimental note-count/meter exports isolated and leave TheGHOST compilation to upstream. Destination-level deduplication across export sessions remains outstanding.

### ISO capacity test — December 16, 2026 (Bob's report)

- Original GH3 USA Rev 1 ISO exhibited locked setlists, $500 bonus-song prices despite FreeStore, and original cheat codes still active after ISO preparation. Exact cause was not established.
- Switching to a Guitar Hero: Aerosmith Wii ISO resolved the reported locking/free-store issue. A 100-song compilation was built and played successfully in Dolphin. This is a user-reported runtime pass on that ISO base, not proof that all 100 tracks were individually played, that saves survive restart, that original GH3 behaves identically, or that real Wii hardware works.
- Keep 100 as the default planning target. Preserve the working Aerosmith ISO and save backup; confirm final tier counts, compiled size, last-track playback, score persistence and clean-boot reload before escalating to the 120-song test.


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

**Distribution authorization:** Bob approved public development prereleases only. Windows workflow now publishes dev builds from the exact development branch after all tests, checks ZIP, publishes checksum manifest and anonymously downloads both assets to verify SHA256. Stable releases and main remain untouched. Do not provide asset URLs until verification step succeeds. Existing versions must not be overwritten.

# v0.19.7.dev15 — Metadata intelligence first increment

- Offline evidence-based missing-field repair from explicit folder/filename pairs when one existing field proves orientation; reversed pair repair from matching embedded audio tags. No guesses from ambiguous text.
- Local SQLite audit ledger records unresolved identities, local fixes, online suggestions and human approvals; CSV export; content-keyed reuse available during the identification pass.
- Optional cancellable MusicBrainz lookup, exact pair matching only, throttled requests, 30-day successful-result cache, no audio or paths sent. Network errors stop lookup without invalidating chart review. Online results remain suggestions requiring explicit Apply. No statistical confidence claims.
- Metadata review includes proposed values and evidence tooltip. Source files unchanged. Existing manual overrides protected.
- Not yet implemented: automatic online acceptance, audio fingerprinting, richer candidate discovery for titles without artist evidence, undo/rejection management, complete workflow consolidation and independent difficulty options.
- Dev14 Windows CI 49161919373 passed. Dev15 requires full Windows validation; no merge/tag/release.

Active agent: none (dev14 stage 1 submitted); last verified Windows CI: dev13 (49141400454); user-validated gameplay baseline: dev12.
Updated December 13, 2026 · v0.19.7.dev14 · review branch `fix/reviewed-sysex-odd-meter-cleanup` · draft PR #2

**Single source of truth:** Before any new development, check the current PR head, Windows CI status and generated artifact. One coding agent at a time. Do not merge into main, tag or publish a release without Bob's explicit approval. Keep all original tests and add regressions; do not weaken assertions to make CI pass. Use the repository packaging script and provide a direct verified full ZIP from a successful Windows run.

## Master manual QA environment (user-confirmed December 11, 2026)

Windows 11 host → VMware Workstation Windows 7 guest installed from verified ISO → TheGHOST bulk import and game ISO build. VMware Tools driver media mounted as a virtual CD/DVD ISO provides USB storage support. The established virtual network drive transfers finished game ISOs to Windows 11, where Dolphin runs them. Use Mayflash DolphinBar Mode 4 and the original Nintendo Wii Remote attached to the guitar; pair with SYNC on the DolphinBar and the Wii Remote in the guitar. Dolphin uses Real Wii Remote. See [the full reference setup](docs/QA_TEST_ENVIRONMENT.md). This is the manual acceptance environment, not a CI dependency. Exact software versions, share path and checksums have not been supplied.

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

## Historical repository handoff (v0.19.2 and earlier; retain for reference)

# GH3 Chart Studio — HANDOFF FOR ANY CODING AGENT
Updated December 4, 2026 · v0.19.2 · review branch `fix/reviewed-sysex-odd-meter-cleanup`

## Quick start
- Repo: https://github.com/robertldanaher-boop/gh3-chart-studio
- PR: https://github.com/robertldanaher-boop/gh3-chart-studio/pull/2 (against `main`; verify merge state before assuming anything is released)
- Windows 10/11, Python 3.11 x64, PySide6. Install via unzipped Python source package and `START_WINDOWS.cmd`; do not require an Azure account. The optional Inno Setup EXE is UNSIGNED, and Chrome previously blocked a download. Do not advise bypassing that security warning.
- Review queue: `CleanerPanel.render` rebuilds the table for a new scan only; rechecks and compatibility refreshes call `CleanerPanel.update_rows([(index,row)])`, which edits those rows in place and keeps the selection, check marks and filter (v0.18.25).
- Review session (v0.18.26): `Window.collection_session` = {'hashes': shared fingerprint cache, 'discoveries': {root: (groups, folder metrics)}}, shared by `cleaner` and `adapt.bulk`. `cleaner.discover_charts` / `inspect_groups` (parallel, `scan_workers()` up to 4) / `scan_charts(groups=...)`. Tab switches call `Window.adopt_session_collection` (deferred with QTimer) which reuses the other workspace's discovery. `CleanerPanel.reinspect(..., fresh=True)` handles Prepare source/sustain changes; rows carry `manual_metadata` / `manual_audio` flags set by `recheck`. Footer `Window.footer_cancel` shows for cancellable jobs.
- Performance (v0.18.27): `cleaner.inspect_groups(processes=None)` uses a spawn ProcessPoolExecutor (`process_workers()`, pythonw.exe on Windows) for >= `PROCESS_MIN_SONGS` (12) songs, threads otherwise, falling back to threads on OSError/BrokenProcessPool/PicklingError (`scan_metrics['process_fallback']`). Worker functions `_inspect_group_in_process` must stay top-level and picklable; keep `run_app.py` / `__main__.py` imports inside the `__main__` guard. `export_cleaned(workers=export_workers(), keep_original_audio=True)` runs `_export_one` per song in threads after assigning folder names in order (`export_folder_path(reserved=...)`). `keep_original_audio` turns off tag reconciliation so Ogg Vorbis without padding is copied byte-for-byte.
- Sources/duplicates (v0.18.28): `CleanerPanel.roots` (list; `root` = first, kept for older code), `source_roots()`, `output_plan()`/`output_is_safe()` via `cleaner.export_destinations` (one source: base; several: base/<source name>). Rows carry `source_root`; `update_rows` preserves it. `cleaner.normalize_source_roots` drops nested/duplicate sources. `cleaner.mark_duplicates` (union of identical hash sets and normalized artist+title; keeper = first ready) sets `row['duplicate_of']`; duplicates render unchecked, filter index 3. `export_to` runs `export_cleaned` once per source and passes unchecked duplicates as skipped rows with `skip_reason`. `cleaner.audio_plan` explains copy vs re-encode in details.
- Main entry: `gh3studio/gui.py`, home `gh3studio/welcome.py`, Prepare workspace `gh3studio/workspace.py`, collection GUI `gh3studio/cleaner_gui.py`, chart scanning/cleanup `gh3studio/cleaner.py`, four-fret generation `gh3studio/difficulty_set.py`, export `gh3studio/song_export.py` and `gh3studio/song_identity.py`.
- Tests: `python -m pytest -q`; Windows CI `.github/workflows/windows.yml`. The Python ZIP is packaged by `tools/package_source_zip.py` and published as a GitHub Actions artifact named `GH3ChartStudio-Python-<version>` for each successful run.

## Current user-validated behavior
User confirms testing is working: **Prepare Songs → Collection → Expert then Hard → Prepare & export** combines cleanup with automatic challenging four-fret Medium and three-fret Easy creation. Clean Only preserves authored difficulty patterns and performs compatibility cleanup. Home screen now differentiates both workflows visibly. In all cases source songs are unchanged; repeat exports can update their *exported* copies.

## Export directory rules
- Selecting `C:\Users\BobD\Desktop\Puppetz 1`: default output `C:\Users\BobD\Desktop\GH3 Cleaned Output\Puppetz 1\<Artist - Song>\`.
- Selecting the entire `C:\Users\BobD\Desktop`: default `Desktop\GH3 Cleaned Output\Desktop\<Artist - Song>\` (v0.18.22 special case); scanners skip generated GH3 output folders when scanning Desktop.
- Prepare collections export under `GH3 Four Fret Output\<source folder name>\`, Clean Only under `GH3 Cleaned Output\<source folder name>\`.
- Per-song output includes `notes.chart`, `song.ogg`, `song.ini`, plus validation/report. Never silently overwrite source files, and prevent arbitrary inside-source output directories.
- GH3 Wii import is via TheGHOST, then verify in Dolphin/Wii. Automated structural checks do NOT guarantee every chart imports or plays. Conservative note-gem limit >3500 blocks unless user opts in to separate reviewed test conversion. Other MIDI SysEx and meter normalization fixes are opt-in.

## v0.18.30 — Multi-core scanning works from the .venv (December 4, 2026)
Root cause of the 0.18.29 startup failure: START_WINDOWS.cmd runs the app from `.venv`, where `Scripts\\python.exe`/`pythonw.exe` are redirectors to the real interpreter. `_worker_context` pointed multiprocessing at `.venv\\Scripts\\pythonw.exe`; multiprocessing only bypasses the redirector for its default executable (CPython bpo-35797), so every worker died (`BrokenProcessPool`) and scans silently fell back to threads on every user install. CI never saw it because it runs without a venv. Fix: `cleaner._worker_executable()` picks the real interpreter's `pythonw.exe` (`sys._base_executable` folder) when in a venv; spawn passes the app's `sys.path`, so venv packages import. CI now has a "Multi-core scan tests from a virtual environment" step with `GH3_REQUIRE_PROCESSES=1`, which reproduced the failure before the fix (run 47440842544). The 0.18.29 tolerant test stays as a safety net for machines that genuinely block child processes; the scan status line now names the fallback reason. Test `test_worker_uses_real_pythonw_not_venv_redirector`.

## v0.18.29 — Windows startup parallel test fix (December 4, 2026)
User startup log from Python 3.11.9 x64, Windows: 451 passed, 1 failed, 1 skipped. Failure `tests/test_parallel_work.py::test_process_inspection_matches_threads_and_shares_hashes`: process inspection legitimately fell back to threads on that machine, but test asserted processes regardless of process-creation restrictions. The scanner explicitly supports this fallback and reports `process_fallback` diagnostic, and another test covers forced process creation failure. Adjusted test to allow a thread fallback **only if a reason is recorded**, retaining parity, hashes, and process-mode worker-count verification. No production behavior changed. Users should continue to see normal startup once local test passes. CI verification and artifact publication pending.


## v0.18.31 — Multiprocessing watchdog and startup performance (December 5, 2026)
Windows CI v0.18.30 passed including real venv process scanning, but a single stuck worker could still block startup. v0.18.31 adds per-result 45-second timeout, forced process termination on failure (CPython 3.11 private _processes only in emergency), and thread fallback with diagnostic; regression simulates a stuck worker. Spawn count capped by selected songs. The launcher used to run 450+ tests every start; now after one successful full suite it records a hash of source/tests/lock/packages/interpreter and skips unchanged reruns; GH3_RUN_TESTS=1 forces all tests and installs still run them. Any code/test/dependency change triggers full verification. Check CI and downloaded ZIP before calling ready.


## v0.18.32 — Phase 1: completion-order scanning and recovery (December 5, 2026)
The scan now collects completed process futures in completion order with a 45s **no-progress** watchdog, not sequential `future.result(timeout=45)` calls. Finished source hashes and parsed results survive a failed pool; only missing items are retried with threads. Output order remains deterministic. Scan metrics include `process_completed_before_fallback`. Added mock regression for partial failure. Explicitly not yet implemented: persistent SQLite index, export manifest no-op, adaptive worker benchmarking, Qt virtual model, journal. Verify CI and user behavior before claiming release validation.

## v0.18.33 — Persistent SHA-256 index (December 5, 2026)
Adds `gh3studio/persistent_fingerprints.py`: per-user SQLite source hash cache persisted after complete scan, valid across launches. Uses file stat signature including ctime and inode, stores SHA-256 only, never serialized song objects; the export path still rehashes source content. Corrupt/unavailable disk cache falls back gracefully; disable with GH3_DISABLE_DISK_CACHE=1. Does not cache completed parse/analysis or skip exports yet. New unit tests verify cross-launch reuse, changed-source invalidation, corruption fallback, and opt-out. Verify CI and the user's Windows startup. Note Python tests use an isolated in-memory dictionary when PYTEST_CURRENT_TEST is set.

## v0.18.34 — Cache scale fix (December 5, 2026)
After persistent fingerprints were introduced, per-song `_cache_entries_for` scanned the entire cached dictionary for each process job. v0.18.34 groups hash entries by ancestor folder in one pass via `_cache_entries_for_groups`, then passes a small prebuilt dictionary to each worker. Nested-folder semantics and safety unchanged. Added regression. Windows CI required.

## v0.18.35 — Large-pack scan diagnostics (December 7, 2026)
User's 1,561-song collection appeared stalled at 693 songs, CPU ~6%, Python memory ~859MB. Existing start_windows.log showed test suite and startup, not song-level inspection. New `gh3studio/scan_diagnostics.py` creates `%LOCALAPPDATA%\\GH3ChartStudio\\scan_diagnostics.log`, logs scan stage, every completed song, subprocess WORKER_START/END and PID, GUI render completion, fallback, 15s heartbeat and 45s STALL_WARNING with parent thread traceback. The monitor is independent of blocked GUI worker. Logs are observational only; no automatic skip/recovery of a stuck native-code thread. Instruct user to upload scan_diagnostics.log after a stall. CI needed.

## v0.18.36 — Large-pack cancellation and close safety (December 7, 2026)
After v0.18.35 diagnostics, user requested cancellation behavior fix. The process scan now has a bounded submission window of 2× worker count, 0.2s cancel polling, forced terminate/kill and bounded joins of active subprocesses on cancel, with events in scan_diagnostics.log. Large failed process pools retain partial results and return instead of retrying all remaining songs in unkillable threads. Small packs still support thread fallback, which cannot kill native blocked threads (document limitation). Qt Window.closeEvent sets close_after_cancel and closes itself after Worker.finished rather than asking user to close again. Regression tests for 1,561-song cancellation, large process pool failure, and GUI-close request. Check CI run and ZIP before installation.

## v0.18.37 — CI fix and Node 24 action upgrades (December 7, 2026)
Windows CI of v0.18.36 failed 1 test (474 passed): `tests/test_parallel_work.py::test_process_fallback_preserves_completed_rows` monkeypatched `concurrent.futures.wait` indiscriminately, so the real thread-recovery future completions were never reported. The test now delegates non-FakeFuture waits to the genuine `concurrent.futures.wait`. Workflow checkout@v5 and setup-python@v6 eliminate Node 20 deprecation warning. No production scan changes. Recheck CI, then artifact.

## v0.18.38 — View Scan Log and UI hang awareness (December 7, 2026)
Following repeated 693/1561 stalls with no visible diagnostic option, the main footer now includes a permanently visible **View Scan Log** button, active even during long scans/cancellation. It opens `%LOCALAPPDATA%\\GH3ChartStudio\\scan_diagnostics.log` using QDesktopServices, or explains the location when absent. The existing 1s clock checks collection scans for 45s without progress and shows a persistent visible warning. Partial scan statuses surface their `incomplete_reason` and direct users to the log. New Qt regression test covers log button availability, simulated idle timeout warning and cancellation. Check Windows CI and real-world pack scan; no root-cause fix assumed.

## v0.19.0 — Recovery and checkpoints (December 7, 2026)
Following repeated 693/1561 stall, this milestone adds `gh3studio/scan_checkpoints.py` (JSON+gzip, dataclass/Fraction typed, no pickle), `Resume / Retry Failed Songs` button in CleanerPanel, source-folder-keyed checkpoint reuse, and process pool restart on a 45s overall no-progress or 90s per-song timeout. A suspected worker-offending song becomes a blocked review row, and processing continues in a fresh pool up to four restarts. On repeated failure, all remaining items are blocked and logged, retaining the partial review. Fixed positional source-root matching for missing results. Also fixes Qt Windows Path separator assertion that broke v0.18.38 CI. See tests/test_scan_checkpoints.py and tests/test_parallel_work.py. Tests and CI MUST be checked before installing. Large scans can be retried in place with cached success; manual overrides are not saved in checkpoints.

## v0.19.1 — Worker-side stage diagnosis (December 7, 2026)
Worker process now wraps each song with `SongTrace` (new `gh3studio/scan_stage_trace.py`). It writes source file sizes, Windows working-set RAM, stage durations, watchdog warnings, and Python thread stack snapshots directly into the current scan log at 30s/60s if parsing/native audio processing blocks. `inspect_chart` instruments parse, discover audio, read soundfile header, hash, meter, sync, difficulty conversion, cleanup and HOPO. `WORKER_RESULT_PREPARED` and `WORKER_RESULT_RECEIVED` distinguish CPU work from inter-process result delivery. User should scan suspect All Shall Perish full-album folder individually and provide the end of the log. No gameplay behavior changed. Verify CI. 

## v0.19.2 — Live Console and full-log Save As (December 7, 2026)
Added `gh3studio/scan_console.py`: single modeless console with 600ms incremental log tailing, activity-first filtering, optional detailed worker events and **Export Log…** save dialog. Main footer now says Live Console, and opens the same window during busy/hung/after scans. Removed redundant chart-converter Save diagnostic log button (the separate Application Log remains in advanced utilities). Updated labels/tests. Log of reduced 254-folder scan confirms multiple `restore-hopo` stages at 60s across full albums, so next engine milestone should optimize `gh3studio/hopo.py:natural_states` instead of raising timeouts. Tests and CI must pass before installation.

## Remaining work and quality gates
- v0.18.24 Windows CI https://github.com/robertldanaher-boop/gh3-chart-studio/actions/runs/47426662301 passed (437 tests) and produced `GH3ChartStudio-Python-0.18.24`. v0.18.25 passed Windows CI run 47427988450 (439 tests). v0.18.26 passed Windows CI run 47430187536 (446 tests). v0.18.27 passed Windows CI run 47436075688 (453 tests). v0.18.28 passed Windows CI run 47438486072 (460 tests) after test fixes (test_cleaner_bulk_selection_and_visible_start now uses distinct songs, since identical fixtures are duplicates). v0.18.29 passed run 47439293090. Link only a `GH3ChartStudio-Python-0.18.30` artifact from a successful run of the branch head. Check the **new** Windows CI status before claiming success.
- Keep CI passing. Prefer correcting actual issues rather than muting assertions. Check each newly generated artifact before linking. User requires a **direct and verified Python ZIP artifact link for every new version**, not only a link to a run or an unverified installer.
- Increment the version in `gh3studio/__init__.py`, `pyproject.toml`, `README.md`, `CHANGELOG.md`, `HANDOFF_LATEST.md` on each new version.
- Retain clean separation between experimental modules/tools and everyday Prepare/Clean workflows. Avoid redundant screens and controls. Respect 1024×700 layouts, large-text accessibility, nested song discovery, and no Orange on Medium. Preserve valid source tempo/timing/chords/sustains as much as possible; verify changes via automated tests and real game.
- Always update this handoff when making material changes. Do NOT report an unsigned installer as signed; do not promise future builds without verifying CI artifacts.

