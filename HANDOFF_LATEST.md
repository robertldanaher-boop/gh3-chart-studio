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


---

# GH3 Chart Studio v0.18.28 — Several sources, duplicates, audio plan (December 4, 2026)

User: "only re-encode when necessary"; "skip duplicate songs"; "select multiple directories and search their subdirectories"; "I may have many sources for songs and want to ensure they're all processed."

- Re-encoding: already only-when-necessary by default since 0.18.27 (keep original audio). Added `cleaner.audio_plan(row, keep)` and an AUDIO PLAN line in each song's details so the user can see copy vs re-encode and the reason before exporting.
- Several sources: `scan()` accepts a list; `add_source()` (button "Add another source folder…", visible in both workspaces) rescans with `reuse_discovery={existing roots}` so only the new source is searched; Window.dropEvent scans several dropped folders. Per-source discovery is stored in the session; tab-switch adoption passes all roots. Default output with several sources is `<first source's parent>/GH3 Cleaned Output` (or Four Fret Output) with a subfolder per source; output safety is checked against every source. Reviewed test export uses the same per-source layout.
- Duplicates: `mark_duplicates` after every scan and after rechecks (artist/title can change). Unchecked duplicates are logged as `SKIPPED | path | Duplicate (reason) of keeper`.
- Limits: 2,000 song folders across all sources. Title matching is exact after normalization; "(Live)" or "(Remastered)" variants are treated as different songs. A failing kept copy does not automatically promote another duplicate unless it is blocked at scan time.

Tests: `tests/test_sources_duplicates.py`.

---

# GH3 Chart Studio v0.18.27 — Multi-core scans, parallel export, keep original audio (December 4, 2026)

User: "only using 6% of our CPU" during a scan; asked about GPU and 64 GB RAM; asked why audio is re-encoded. Recommendations given and approved: (1) timing per stage, (2) parallel export, (3) copy audio instead of re-encoding when only tags differ, (4) true multi-core scanning. GPU and RAM: not useful for this workload (small files, branchy parsing, CPU-only Vorbis), so not pursued.

Re-encode rule found: `audio_export` copied an Ogg Vorbis source only when no padding AND (no tag reconciliation OR tags already matched). Batch cleaning always reconciled (`clean_all`), so almost every song was re-encoded for cosmetic tags. Now `keep_original_audio` (GUI checkbox `CleanerPanel.keep_audio`, default on) disables reconciliation for export and the scan-time song-info plan (`planned_song_info_changes(..., keep_original_audio)`). Re-encoding still happens for non-Vorbis sources, stems mixes, timing padding and FFmpeg recovery.

Scanning: `inspect_groups` uses processes for 12+ songs (see AGENT_HANDOFF). Each worker gets the hash-cache entries under its song folder and returns new ones, merged in the parent. `inspect_chart` adds `row['timing']` (parse/audio/hash/other/total); `scan_metrics['song_seconds_by_stage']`, `workers`, `parallel`. `run_app.py` and `gh3studio/__main__.py` now import the GUI inside the `__main__` guard (spawn re-imports the main module).

Export: `export_cleaned` assigns folders sequentially (`export_folder_path(..., reserved)`), runs `_export_one` per song in a thread pool, writes log lines/summary in song order as each completes, TIMING per song, FINISHED with seconds; `cleanup_summary.json` adds workers/seconds and per-result timing. Known edge: a song that fails during export still consumed its reserved name.

Tests: `tests/test_parallel_work.py` (process vs thread parity and hash merge, fallback when processes can't start, stage timing, parallel export == one-at-a-time incl. "(2)" naming and ordered log, export cancel, checkbox defaults); `tests/test_cleaner.py` reconciliation test now passes keep_original_audio=False and a new test checks byte-for-byte copy by default. Not measured on Bob's hardware yet; ask for the new scan report / cleanup.log timings.

---

# GH3 Chart Studio v0.18.26 — Cancel, shared review session, faster checks (December 4, 2026)

User asked: a cancel option; switching between workspaces without rescanning in the same session; other optimizations.

Findings before the change: both collection panels already had a Cancel button, but only in the toolbar row; a cancelled scan reported partial results as complete; Prepare songs and Clean only each kept separate scans and caches (`scan()` reset the hash cache), so switching meant a new folder search plus re-hashing; changing Prepare's source difficulty or sustain option triggered a full rescan.

Changes:
- `Window.footer_cancel` beside the progress bar for cancellable jobs; `cancel()` shows "Cancelling…". Scan cancellation is recorded in `scan_metrics['cancelled']` with `inspected`/`folders`; `CleanerPanel.scanned` reports it.
- `cleaner.discover_charts` + `cleaner.inspect_groups` (ThreadPoolExecutor, up to 4 workers, ordered results, cancel stops unstarted songs) + `scan_charts(groups=..., workers=...)` (old signature still works).
- `Window.collection_session` shared by both panels: one fingerprint cache for the window (no longer reset per scan; keys still require identical dev/inode/size/mtime/ctime, and `export_cleaned` always rehashes) and completed folder searches per root.
- Switching tabs: `Window.workspace_changed` defers `adopt_session_collection`; an empty workspace checks the other workspace's collection with the reused folder search. Not applied while busy, so a scan started by a folder drop or Home flow takes precedence. Prepare switches to collection view only when no single song is open.
- `rescan_bulk` -> `reinspect(fresh=True)`: re-checks the queue without discovery; only user-chosen details/audio (row flags `manual_metadata`/`manual_audio`, set by `recheck`) are passed through, everything else is re-detected as a new scan would.
- Choosing/dropping a folder still performs a fresh folder search (new songs found).

Tests: `tests/test_session_scan.py` (parallel == serial results, reused discovery does not walk, cancel keeps finished songs in serial and parallel, shared hash cache avoids re-reading audio, tab switch reuses the scan and switching back reruns nothing, Prepare source change keeps a user edit and does not search folders, footer Cancel). No measured speed numbers yet; the scan report now includes `workers` and `discovery_reused`.

---

# GH3 Chart Studio v0.18.25 — Faster review queue (December 4, 2026)

User chose the handoff's performance item "targeted GUI row updates instead of rebuilding the queue". Before: every single-song recheck (Edit song details, choose audio/chart, timing review) and every compatibility-option refresh called `CleanerPanel.render(preserve_selection=True)`, which deleted and recreated every QTableWidgetItem in the queue and then selected row 0, so the user lost their place in large packs.

Now `CleanerPanel.update_rows([(index,row)])` replaces only the given rows: cells are edited in place (`set_row_cells`, shared with `render`), check marks follow the old rules (blocked -> unchecked; same source path keeps its mark; a different source path starts checked), and the current song, filter and search are kept. `render()` is used only for a new scan. `refresh_compatibility` still checks newly repaired songs so the user can review and approve them. No scan, cleanup, export, or file-safety logic changed. Tests: `tests/test_queue_updates.py` (300-row queue: no items recreated, place kept, check rules, filter; real compatibility refresh keeps selection and untouched rows).

Not measured: actual speed on Bob's packs; there is no timing claim. Linux workspace could not run the suite (no PySide6/SoundFile/Mido, installs blocked); Windows CI is the test record for this version.

---

# GH3 Chart Studio v0.18.23 — Distinct Home workflow choices (December 4, 2026)

User found Prepare Songs and Clean Only looked alike; wanted a clear distinction and confirmation challenging Medium generation is automatic. Both reuse CleanerPanel but with different four_fret configuration. Updated Home to show two equally prominent side-by-side cards: Prepare automatically generates Medium from Expert/Hard (default Expert then Hard) and Easy, cleans all four; Clean Only repairs compatibility, does NOT regenerate difficulty patterns. Changed mode heading and source selector label. Tests in `tests/test_focused_workspace.py` enforce correct routing and headings. Source songs never overwritten; outputs use separate collection folders, with v0.18.22 Desktop-root fix preserved.

Version 0.18.23. Python source ZIP via `START_WINDOWS.cmd` is preferred due to unsigned Windows EXE Chrome warning; existing EXE remains optional/unsigned. Must verify new Windows Actions workflow success and GH3ChartStudio-Python-0.18.23 artifact before posting download URL. Continue with user-requested direct verified download links.

---

# GH3 Chart Studio v0.18.22 — Desktop output folder correction (December 4, 2026)

The user selected `C:\\Users\\BobD\\Desktop` as the scan root, and found exports mistakenly in `C:\\Users\\BobD\\GH3 Cleaned Output\\Desktop`. They expected a visible output folder **on the Desktop**. Root cause: v0.18.20 default `root.parent / 'GH3 Cleaned Output' / root.name` assumes root is a named collection subfolder; for Desktop as root, root.parent is the home directory.

Implemented `CleanerPanel.default_export_destination`: Desktop source root -> `Desktop/GH3 Cleaned Output/Desktop`, while `Desktop/Puppetz 1` source -> `Desktop/GH3 Cleaned Output/Puppetz 1`. Four-fret and compatibility test exports follow same behavior. Normal output remains outside source; exceptional Desktop output is allowed only beneath specifically named GH3 output category and a child name through shared `cleaner.safe_export_destination`. Desktop scans omit generated output folders (prevent self-reimport); source files unchanged. Tests in `tests/test_focused_workspace.py` and `tests/test_cleaner.py` cover default location, actual export, safe-path gate and rescan exclusion.

**Important:** CI must pass and the ZIP artifact be verified before delivery. v0.18.21 introduced a versioned Python source ZIP usable via `START_WINDOWS.cmd`; EXE remains unsigned and Chrome previously blocked v0.18.20. Do not require Azure/cloud signing or suggest bypassing the browser. User requires a direct verified ZIP download link with every update. The user can also manually select an outside-source export path.

---

# GH3 Chart Studio v0.18.21 — Portable Python package restored (December 4, 2026)

User's Chrome newly blocked an unsigned Inno Setup EXE for v0.18.20. There is NO Azure account, and user prefers returning to the original non-installer workflow rather than requiring cloud signing. Do **not** force Azure, pretend code is signed, or suggest bypassing Safe Browsing.

## Changes
- Added `tools/package_source_zip.py` producing `dist/GH3ChartStudio-Python-<version>.zip` of tracked app files inside `GH3 Chart Studio/`. User unpacks and double-clicks `START_WINDOWS.cmd`; existing Python 3.11 + private .venv bootstrap still works. Unlike the Inno installer, no unsigned EXE is downloaded; the bootstrap may download the officially signed Python runtime if missing.
- `.github/workflows/windows.yml` now uploads the Python ZIP artifact on every CI run and attaches both ZIP and EXE on published releases. The installer remains OPTIONAL and UNSIGNED until a legitimate signing identity is available. No Azure secrets required.
- Both formats must match runtime version; tests and separate gameplay validation still required. The previous v0.18.20 Windows installer compiled but Chrome blocked the download, so direct its user to the new Python archive instead. Before sharing link verify the v0.18.21 ZIP artifact exists and workflow passed.
- Follow all previously documented constraints on GH3 Wii compatibility, note-density reviewing, 4-fret Medium, no source modification, and output `GH3 Cleaned Output/<parent source folder>/<individual song>`.

---

# GH3 Chart Studio v0.18.20 — Export folder naming handoff (December 4, 2026)

The user requests the **export folder be named for the parent source collection**, e.g. `Puppetz 1`, instead of putting every individual song from multiple packs in a single shared output directory. Implemented automatically for default exports:

- Source `C:/Users/BobD/Desktop/Puppetz 1/Tier 1/Artist - Song/notes.mid`, user selects `C:/Users/BobD/Desktop/Puppetz 1`.
- Default `C:/Users/BobD/Desktop/GH3 Cleaned Output/Puppetz 1/Artist - Song/notes.chart + song.ogg + song.ini`.
- Four-fret default `GH3 Four Fret Output/Puppetz 1/...`; separate reviewed test export `GH3 Compatibility Test v0.18.20/Puppetz 1/...`.
- Retain per-song folders for TheGHOST, do not flatten them. User can still override destination manually using output chooser.
- Regression `test_collection_exports_are_nested_under_parent_pack_name` checks first pack's exported song, second pack's separate default, and custom output paths.
- v0.18.19 high-note-count review and exact metadata correction are retained; TheGHOST/Dolphin real-game testing still required. GitHub source branch `fix/reviewed-sysex-odd-meter-cleanup`, PR #2. Before promising EXE verify Windows Actions success and actual artifact existence. Match tag/version for release assets. Every code change must bump runtime, pyproject, README, changelog and handoff.

---

# GH3 Chart Studio — v0.18.19 handoff (December 4, 2026)

Active GitHub branch `fix/reviewed-sysex-odd-meter-cleanup`, draft PR #2. User accepted next recommendations based on `cleanup(1).log`: 49-song Puppetz Hero 2 - Xtreme pack exported 45, four blocked due to >~3500 GH3 Wii fret gems (Metallica Mercyful Fate, The Outlaws Green Grass and High Tides, Iced Earth Travel in Stygian, Rhapsody Gargoyles Angels of Darkness); also some reversed song/artist metadata and irretrievably garbled replacement characters. First Facelift Pack 1 exported 35/35 successfully. These results were user-supplied and **do not prove Dolphin gameplay**.

## v0.18.19 implementation
- New `gh3studio/dense_review.py`: deterministic, **explicit opt-in** reduction of over-3500-gem difficulty tracks to ≤3400 using whole-onset groups; prioritizes endpoint, phrase, sustain, chord groups plus timeline distribution, keeps tick/length/BPM/audio, drops forced-note markers at deleted onsets. Lossy to gameplay: marker/phrase behavior and patterns may change; test all tracks in TheGHOST/Dolphin. Normal unreviewed scans flag over-limit notes rather than failing late at export; `gh3_profile.audit_gh3_chart` remains final immutable safety gate.
- `CleanerPanel.dense_cleanup` checkbox defaults OFF and runs affected-song reinspection, not full collection scan. `Export reviewed fixes for testing` now includes dense-track repairs, to sibling `GH3 Compatibility Test v0.18.19`; check approval required. Sources unchanged.
- `song_identity.reconcile_folder_identity`: exact-match `Artist - Title` parent-directory evidence repairs *clearly reversed* fields and logs song-info change; manual overrides win. If metadata contains U+FFFD replacement characters, report warning and require manual verification: original glyph bytes cannot be reconstructed reliably.
- Tests in `tests/test_dense_review.py` cover deterministic note removal, GH3 audit gate, opt-in, source preservation, exact-match metadata correction and uncertain cases.
- Must check **new Windows CI** and fix failed tests (version bump for every correction). Source version, package version, README, changelog, handoff must all match. The Windows EXE must appear under GitHub Actions after a successful build, then a matching tag/release created against approved commit for direct EXE attachment. Prior main/stable released version was 0.18.11. Do not publish this as a validated game-safe release before manual tests.
- Further issues: density reduction is a *preview/test conversion*, not a guaranteed high-quality charting algorithm; compare high-impact patterns/HOPOs with actual songs and consider a visual density comparison later. Garbled names cannot be fixed from replacement characters without another reliable source such as original folder names.

---

# GH3 Chart Studio — v0.18.18 nested folder discovery handoff (December 3, 2026)

Active branch: `fix/reviewed-sysex-odd-meter-cleanup`, PR #2. User verified v0.18.17 installer and reports song collection scan needs to search deeper into subdirectories. Review of current `scan_charts` confirms it already uses recursive `os.walk(root, followlinks=False)` with **no depth limit**. Therefore do not misrepresent this patch as newly enabling recursion; added regression for songs nested 5–7+ levels, metrics for directories visited, max directory depth and chart candidates, clear UI messaging for empty scans and choosing top-level parent folder. ZIP and .sng archive contents are **not** discovered because app does not unpack them; Windows symlink/junction handling and actual source layout may explain gaps. Ask for representative directory layout or diagnostic report if missing songs persist.

Windows code/tests must pass, manually compare scan counts to actual source folders, and test TheGHOST/Dolphin for the 8 originally blocked songs. Correctly tagged pre-release installer must be attached to GitHub Release; no automatic main release until approved. Every fix bumps version in `gh3studio/__init__.py`, `pyproject.toml`, README, CHANGELOG and HANDOFF. Original songs must remain untouched. See previous handoff history below.

---

# GH3 Chart Studio — v0.18.17 performance handoff (December 3, 2026)

Active branch `fix/reviewed-sysex-odd-meter-cleanup`, PR #2 at https://github.com/robertldanaher-boop/gh3-chart-studio. Code remains under review; latest stable published release remains 0.18.11 until manual acceptance. Version bump mandatory for every code change across runtime, pyproject, README, CHANGELOG, HANDOFF; installer filename derives from app version.

## New v0.18.17 optimizations
- `cleaner.inspect_chart` opens each recording via `sf.SoundFile` once for format, tags, channels, frames, sample rate; reuses primary-recording tags in `song_identity.fill_from_audio(...,tags=)` and `audio_samplerate` for normalization. Keep validation and fingerprinting; regression checks one main audio open. Be cautious about missing or corrupt source audio and stem mixing.
- `cleaner.scan_charts` now traverses with `os.walk(...,followlinks=False)` and filters extension before making/resolving/statting chart paths. Maintains 2000-song limit, symlink safety, chart preference, cancellation, and progress semantics. Metrics are provided via optional mutable `scan_metrics` dict. GUI shows discovery and inspection seconds, includes JSON in saved scan report.
- v0.18.16 already caches SHA-256 across review-session rechecks, but `export_cleaned` recomputes full hashes, rejects changed files. Do not weaken this.
- Tests `test_scan_reports_discovery_and_inspection_times` and `test_scan_reads_audio_header_and_tags_once` added. Inspect Windows CI after commit; do not claim improved measured speed until user runs their 35-song pack. Add log/profiling if needed.
- Remaining: targeted GUI row updates instead of rebuilding the queue; further optimization could avoid parsing the same chart multiple times when selecting variants, but must preserve all metadata/HOPO/time-signature changes. Avoid adding redundant buttons and separate scanning modes.
- No original file modification. Default-off SysEx/odd-meter overrides and separate compatibility-test exports remain. Real TheGHOST and Dolphin play acceptance still required for the eight previously blocked songs.

---

# GH3 Chart Studio — v0.18.16 scan-speed handoff (December 3, 2026)

Active branch: `fix/reviewed-sysex-odd-meter-cleanup`, PR #2, at https://github.com/robertldanaher-boop/gh3-chart-studio. v0.18.16 is a review build pending Windows CI; stable published release remains v0.18.11. Every code change must bump runtime/package/README/CHANGELOG/HANDOFF; installer filename follows the runtime version.

## Current implementation

- `cleaner.fingerprint(path, cache=None)` supports a review-session cache by file identity, size, mtime_ns and ctime_ns. Only reuse cached SHA-256 when all signatures match. `CleanerPanel` shares one cache across the source scan, affected-only compatibility refreshes and individual-song rechecks. New full scan resets cache.
- **Do not weaken safety:** `export_cleaned` uses uncached `fingerprint` to verify the source byte hashes against the original scan, rejecting any changed audio/chart/INI.
- Regression `tests/test_cleaner.py::test_review_cache_reuses_audio_hash_but_export_rehashes` checks reuse, invalidation and export rejection. Check CI on the branch, then test scan speeds with actual Facelift Pack files. Benchmarks are not yet established.
- Future performance proposals: audio is opened separately in `fill_from_audio`, validation and `sf.info` (merge these carefully); `scan_charts` recursively visits all files; compatibility options still reparse affected charts (but no longer rescan all songs). Avoid unsafe shortcuts such as skipping audio validity or source change checks.
- Keep default-off SysEx and odd-meter conversion options, 4-fret Medium only, separate test exports, no modification of originals. All 8 problematic Facelift Pack tracks still require TheGHOST and Dolphin acceptance.

---

# GH3 Chart Studio — v0.18.15 handoff: remove redundant full rescans (Dec 3, 2026)

**Active source**: https://github.com/robertldanaher-boop/gh3-chart-studio on `fix/reviewed-sysex-odd-meter-cleanup` (draft PR #2). Stable release remains v0.18.11; v0.18.15 is a review build. Every subsequent code change must increment the version across `gh3studio/__init__.py`, `pyproject.toml`, README, CHANGELOG, and this handoff. Windows Actions and Inno Setup derive EXE filename from runtime version.

## New behavior
- **Problem**: Clicking one of the compatibility review checkboxes after scanning used `rescan_bulk -> scan`, rescanning every source song, clearing the queue and restoring the default export destination. User considers this redundant.
- **Implementation**: `CleanerPanel.refresh_compatibility` is now connected to the SysEx and odd-meter checkboxes. It identifies previously blocked songs with SysEx or incompatible time signatures and songs with existing reviewed fixes. It runs `inspect_chart` only on those rows in a worker, merges results back into the queue, and preserves other rows, export destination, and selected songs. Newly ready rows are selected for explicit review. Review approval is reset.
- Full scan still happens when choosing a new folder or changing the Medium source/sustain generation options; new files added to the folder require a real scan.
- Dedicated test export remains: `Export reviewed fixes for testing` exports only checked reviewed rows to `GH3 Compatibility Test v0.18.15` as a sibling of the source. It doesn't mix with normal 27-song output. Both conversion options default off due to possible loss of gameplay mechanics/bar interpretation.
- **Test gaps**: run Windows GUI regressions, check status/counts after changing each option, preserved output folder/selection on a 35-song batch, all eight input tracks (4 SysEx, 4 odd meters), TheGHOST import and Dolphin playback. Source files remain immutable, exported metadata/timing warnings remain visible. If failures, bump version again.
- Current release process: CI on PR must pass and produce an artifact EXE. Tag a matching version on the approved commit and publish a prerelease to attach EXE automatically. Do not publish a tag against old `main` or claim tested gameplay on green CI alone.

---

# GH3 Chart Studio — 0.18.14 Windows installer handoff (December 3, 2026)

- Current review branch: `fix/reviewed-sysex-odd-meter-cleanup`, PR #2. This version is **not merged or published** until the Windows installer workflow passes and real TheGHOST/Dolphin testing occurs. The published stable release is still v0.18.11.
- v0.18.13 CI run https://github.com/robertldanaher-boop/gh3-chart-studio/actions/runs/47194670174 FAILED: 418 passed, 9 failed in focused-workspace and GUI 1024×700/wider-font size checks. The added test-export button crowded the same footer as multiple other controls.
- In v0.18.14 `CleanerPanel` moves the compatibility-test export button to its own footer row to eliminate horizontal pressure. The next assistant must check v0.18.14 Windows CI and ensure the named `GH3ChartStudio-Setup-0.18.14` artifact exists and includes EXE, then check manual TheGHOST/Dolphin tests. If tests still fail, fix root cause and bump patch version again. Do not claim an EXE exists based solely on a YAML workflow file.
- User explicitly requires **every code fix to update the version** in `gh3studio/__init__.py`, `pyproject.toml`, README, CHANGELOG and this handoff; GitHub Windows workflow derives Inno installer filename from app version. User explicitly wants the current Windows installation EXE available on GitHub, not only a YAML or source tree; currently the workflow artifact is the supported staging destination. A GitHub Release download is only possible after publication/attach workflow, which is gated by testing.
- Separate test exports should include only selected, reviewed SysEx/odd-meter conversion songs in a sibling `GH3 Compatibility Test ...` directory, not the full pack. Note: code in v0.18.14 still names the destination `GH3 Compatibility Test v0.18.13`; rename in a further version bump if changing this UX. Full previous handoff history below.

---

# GH3 Chart Studio — v0.18.13 handoff (December 3, 2026)

## Current state / next assistant instructions

Repository: https://github.com/robertldanaher-boop/gh3-chart-studio
Branch: `fix/reviewed-sysex-odd-meter-cleanup`; PR #2. **Unmerged review build**, not a published release. Published stable release remains 0.18.11. Every fix/change MUST bump `gh3studio/__init__.py` and `pyproject.toml`, README, CHANGELOG and HANDOFF; installer version automatically follows from GitHub Actions workflow.

## New in 0.18.13

- Clean only and Prepare songs have `Export reviewed fixes for testing`. After checking the two explicit compatibility opt-ins and completing the scan, user checks the affected songs and approves reviewed changes. Button exports **only rows whose planned changes include** `remove unsupported guitar MIDI SysEx` or `neutralize unsupported meter to 4/4`, to `<source parent>/GH3 Compatibility Test v0.18.13`.
- Normal Save to remains unchanged; test exports are isolated from the main 27-song collection. Export uses standard `export_cleaned` and preserves source immutability, fingerprints, logs, output charts and diagnostics. Repeated exports update recognized song folders within the same test directory; do not place test destination inside source tree.
- If no eligible checked/approved songs, explain and do not export. The opt-ins stay OFF by default to avoid silent, musically lossy changes. Only after a user reviews should the four MIDI SysEx and four odd-meter tracks become eligible.
- **Must verify:** fresh Windows CI for the new commit, UI behavior/selection after toggling opt-ins (rescanning may reset approval/selection), TheGHOST imports, Dolphin gameplay with all eight real tracks. This assistant did not possess the source media files for gameplay verification. Prior reported 35-song scan still showed 27 ready / 8 blocked when options were off. Treat this as test build, not fully resolved compatibility.
- DO NOT merge until manual acceptance and CI. If test button has UX issues, fix on new patch version, update the handoff again.

---

# GH3 Chart Studio — v0.18.12 review-branch handoff (December 3, 2026)

**Purpose for the next coding assistant/tool:** Continue development and verify the latest work at https://github.com/robertldanaher-boop/gh3-chart-studio on branch `fix/reviewed-sysex-odd-meter-cleanup`, PR #2: https://github.com/robertldanaher-boop/gh3-chart-studio/pull/2. This is the authoritative working source; previous handoff history follows below. **Current release remains v0.18.11 until this PR is accepted and a new release is published.** This branch is intentionally versioned v0.18.12 so GitHub Actions outputs an unmistakably new installer.

## User requirements (do not lose)

- **Every new code fix must bump the version** using semantic versioning. Update `gh3studio/__init__.py` and `pyproject.toml` together, plus README, CHANGELOG, and this handoff. Installer version/filename is automatically derived from `__version__` by `.github/workflows/windows.yml` and Inno Setup. Never distribute a new build under an old version number.
- Maintain a clear, comprehensive handoff for the next tool. Describe changes, blockers, tests, branch/PR, and next steps each time.
- Focus is cleaning authored charts for **Guitar Hero III Wii using TheGHOST**; outputs are `notes.chart`, `song.ini`, `song.ogg` and diagnostics, never generated `notes.mid`. MIDI input must remain supported. Originals are never modified.
- Preserve tempo, note ticks, sustains and chords; Medium is exactly four buttons (Green/Red/Yellow/Blue; no Orange). Handle recursive bulk folders, clear warnings, readable logs and nontechnical UI. Additional future tooling includes accurate tab-to-chart, audio/strum-only charting, but do not let feature growth obscure clean/export.

## Implementation already present in PR #2

1. Two default-OFF opt-in checkboxes for guitar-track MIDI SysEx removal and non-quarter odd-meter to 4/4 in Clean/Prepare. User must review; do not silently perform lossful transformations. Source note/phrase ticks and BPM remain unchanged, but HOPO/tap intentions and bar grouping may change.
2. Audit exact exported `notes.chart` before audio work: standard guitar difficulties only, Medium with no Orange, allowed flip markers, canonical section/end events, valid meter representation, and conservative >3500 gems-per-difficulty blocker (>3000 warning).
3. Normalize legacy sections, remove unsupported events and Clone Hero-only INI options from exported copies; delete stale notes.mid on output replacement while keeping MIDI import.
4. Automated regression tests and `validation.json` audit fields including `runtime_verified=false` until real gameplay acceptance.

## Evidence and release gates

- Last user-provided cleanup log: **27 exported, 0 failed, 8 skipped**. Four MIDI SysEx: Stick Stickly, Aesthetics of Hate, Fat Kid, Frankenstein; four odd meters: Selkies, Dyers Eve, Trapped Under Ice, Ted Nugent Guitar Battle.
- Prior Windows workflow run #57 (commit d2a51fda...) passed, **before this v0.18.12 metadata bump**: https://github.com/robertldanaher-boop/gh3-chart-studio/actions/runs/47174798725. Check the new branch commit's CI; do not copy the earlier CI status to the new commit.
- Next: check v0.18.12 Windows tests and resulting installer artifact; test the eight source tracks with reviewed options, import into TheGHOST, play-test ISO in Dolphin, document results; address failures, bump version again if code changes. Only then merge PR #2 to main, publish GitHub release tag `0.18.12` with a matching installer. `.github/workflows/windows.yml` attaches installer on release publication; tag must match `__version__`. Never claim gameplay acceptance on CI alone.
- Existing published v0.18.11 installer is unchanged. Review-branch artifact can be found under GitHub Actions once v0.18.12 run succeeds. If it fails, diagnose logs before release. Do not overwrite the stable v0.18.11 release.

---

# GH3 Chart Studio — 0.18.11 handoff

## Additional GH3-only compatibility guard (unreleased; Windows CI pending)

All **song-folder** exports now run `gh3_profile.audit_gh3_chart` before writing audio. The guard rejects non-/4 output meters, Medium Orange, unsupported chart markers (except TheGHOST `N 5` / `E *` flips anchored to a real note), unsupported/noncanonical global events, and >3500 fret gems in any difficulty (Nanook's FAQ reports GH3 Wii freezes above ~3500). It warns above 3000; this is a conservative safety heuristic, not a proven universal limit. It records checks in `validation.json` as `gh3_audit` and `runtime_verified=false`.

`gh3_profile.lean_events` now keeps exactly TheGHOST's `section ...` and `end`, translating bracketed `[section ...]` and `section_...` forms, dropping unsupported `prc_...` events and other lighting/lyric cues. `lean_ini` removes unused Clone Hero gameplay settings like `hopo_frequency` and `diff_guitar` from the outgoing .ini; they are still available while reading source files. End-user exported folder is `notes.chart`, `song.ogg`, `song.ini` plus diagnostics — **never notes.mid**; MIDI remains *input-only*, because several source songs come as MIDI and TheGHOST consumes the generated .chart. `output_replace` removes a stale notes.mid during export folder replacement. No gameplay ISO is built inside GH3 Chart Studio.

GH3 source validation was compared to `Nanook/TheGHOST/TheGHOSTCore/Notes/Chart.cs` and upstream FAQ. The explicit odd-meter 4/4 fallback modifies measure grouping (including measure-dependent HOPO behavior) without shifting note ticks/BPM: treat as an experimental compatibility workaround, not a proven faithful conversion. Also beware guitar MIDI SysEx removal may lose forced tap/HOPO intent. Testing of affected real source songs and Dolphin playback remains mandatory; do not merge PR #2 until CI and real play acceptance.


## Unreleased compatibility cleanup branch — Dec 3, 2026

The supplied `cleanup.log` shows four runs; latest: **27 exported, 0 failed, 8 skipped**. Four MIDI input files were skipped because they contain guitar SysEx: Stick Stickly, Aesthetics of Hate, Fat Kid, Frankenstein. Four chart inputs were skipped for meters with no exact quarter-note equivalent: Selkies, Dyers Eve, Trapped Under Ice, Ted Nugent Guitar Battle. Earlier Ogg, bad MIDI data byte, and chart event failures were resolved before this latest run.

Branch `fix/reviewed-sysex-odd-meter-cleanup` proposes **two default-off** checkboxes in Clean and Prepare, requiring rescan and explicit approval. Reviewed guitar SysEx removal drops unsupported markers in the export copy but may lose special tap/HOPO mechanics; playable notes, ticks, and BPM remain intact. Reviewed odd-meter conversion changes otherwise blocked signatures (7/8, 3/8, 15/16, etc.) to 4/4, retaining note/phrase ticks and tempo **but changing bar grouping and potentially meter-dependent gameplay**. Both operations appear in the scan's planned changes and warnings. Original input files remain unmodified. Regression tests exercise refusal without opt-in, MIDI SysEx timing, and meter conversion timing.

**Not yet established:** Windows CI on this branch, verification against all eight original song files, TheGHOST import, and Dolphin gameplay. Do not describe these conversions as lossless or automatically enable them. Merging or packaging requires test review; keep v0.18.11 release untouched until accepted.

Prepared December 3, 2026 (0.18.11/0.18.10/0.18.9/0.18.8/0.18.7; earlier sections November 20, 2026) for Bob Danaher, for the next assistant (ChatGPT or
Claude). Give the next assistant this file and GH3_Chart_Studio_v0_18_6.zip, or
point it at the GitHub repo below. The ZIP's repository.bundle holds the full
history: `git clone repository.bundle studio`, then `git checkout main`.
Release commit is RELEASE_COMMIT.txt in the ZIP.

## Current 0.18.11 update (Claude) — no MIDI output

Bob: "if the Guitar Hero games don't use MIDI, get rid of it." Output only:
service.export_bundle writes/validates notes.chart (no notes.mid, no
midi_profile, no MIDI warnings). midiio.write_midi stays (tests build MIDI
fixtures with it; test_midi_wire_and_phrases checks it directly). MIDI input
(read_midi, Modern/Legacy reader option) is unchanged and required: several of
Bob's songs only ship notes.mid. output_replace still manages notes.mid so stale
copies are removed. Not changed: editing.py's error text still says "paired MIDI
export cannot preserve" for retained-difficulty markers; that restriction was
kept as-is rather than relaxed without a test.
test_failure_atomic now breaks write_chart instead of write_midi.
Windows CI run 47162947440 (f5987cd): 421 passed.

## Previous 0.18.10 update (Claude) — skip blocked songs

Bob: "if the error is something that can't be fixed ... offer to skip". cleaner_gui
browse_export: checked rows with errors -> show_blocked() lists them in Results
with reasons and shows skip_button "Skip N and export M" (hidden again on any
selection change/rescan, disabled while busy; not shown when none can export).
skip_blocked_and_export -> export_to(path, skip_blocked=True) ->
export_cleaned(..., skipped=rows): logs "SKIPPED | path | reason", result status
'skipped', summary 'skipped' count, FINISHED line skipped=. export_to called
directly (tests) keeps the old behavior (blocked rows fail with a traceback).
Inline button rather than a modal dialog so GUI tests never block.
The output-folder-inside-source check runs before the skip offer.
Windows CI run 47161242240 (eb8a5d3): 421 passed.
Also answered: exports contain notes.chart + song.ogg + song.ini only; MIDI is
an input format, never written by the batch cleaner.

## Previous 0.18.9 update (Claude) — Facelift Pack failures

Bob's 0.18.8 run: 25 exported, 10 failed. Fixed (tests/test_pack_tolerance.py):
- song_identity.audio_tag_value: 'date' strips leading ", ;" (FoF ", 2008");
  plan_audio_tags keeps a longer original date with the same first 4 chars.
- midiio._open_midi: on mido "data byte must be in range" retry MidiFile(clip=True)
  + warning. Other exceptions re-raised unchanged.
- chartio._event_text: global E events: valid JSON string as before; otherwise
  Clone Hero rule (between first and last quote), inner " -> ', warning; unquoted
  text accepted. Writer unchanged (json.dumps) -> no backslash escapes produced.
- cleaner.rewrite_meters_as_quarters: n/d with n*4/d an integer >= 1 -> (n*4/d)/4,
  listed as 'rewrite time signature' changes; any non-exact meter leaves the song
  unchanged and blocks naming "n/d at tick t". Batch cleaner only; single-song
  export (song_export) still blocks non-/4. hopo.py's numerator-based natural HOPO
  rule then sees what TheGHOST will read.
- audio_export: Ogg source whose header frames != decoded frames. Reproduced with
  real libsndfile: last-page granule +1000 -> header 45100, decoded 44160; old code
  compared the new file to the header -> "Ogg Vorbis audio read-back mismatch".
  Now <=1 s difference: export decoded audio, warn; >1 s: SourceLengthError at
  'decode source' -> FFmpeg recovery (must match header or refused). Copied
  (reused) Oggs get the same 1 s tolerance on the full-decode check.
  Slash's real file was NOT available. NOTE: SoundFile.blocks() sizes blocks
  from the stated length and pads, so it cannot detect a short file; the
  export's full-decode check now uses read() in a loop. (An early CI run that
  counted with blocks() wrongly suggested Windows decodes to the header length.)
  The read-back error now names expected vs actual frames/Hz/channels/format;
  ask Bob for the new cleanup.log line (or Slash's song.ogg) if it still fails.
- Windows CI run 47148057967 (b991819): first attempt hung >40 min in
  test_gui.py::test_real_media_playback_pause_and_seek (real Qt/FFmpeg playback;
  untouched code, known intermittent area) and was cancelled; rerun: 419 passed,
  including the real crafted over-long Ogg (copied and re-encoded).
- Still open: Guitar SysEx MIDI (Nothing More); 7/8-type meters; in-game checks;
  the playback test hang can also stall Bob's install-time test run.

## Previous 0.18.8 update (Claude) — test fix for blocked PowerShell scripts

Bob installed 0.18.7 (ZIP, Python 3.11.9, Windows): 399 passed, 1 skipped
(symlinks), 1 failed -- test_powershell_installer_entry_points_parse: "running
scripts is disabled on this system". His execution policy blocks .ps1 files; the
test lacked -ExecutionPolicy Bypass (every real entry point and the other
PowerShell test already pass it). Added it. Remember: GitHub's runner allows
scripts, so CI cannot catch this class of failure; any new PowerShell call in tests
or tools must pass -ExecutionPolicy Bypass. All 0.18.7 tests, including the 7 in
test_song_info.py, passed on Bob's PC.

## Previous 0.18.7 update (Claude) — blank audio tags; song info changes list

Base: GitHub main 175e6b0 (0.18.6), which matches the cleaner.py/song_export.py
line numbers in Bob's Dec 2 cleanup.log. Bob's Facelift Pack 1 (35 songs): first
run 11 exported; with sustain repair on, 23 exported / 12 failed. Zakk Wylde Guitar
Battle failed "Audio write Ogg metadata failed ... Error : bad string." Its song.ogg
(FL Studio export, 44.1 kHz stereo) has TITLE/GENRE/ARTIST/COMMENT/CONTACT = "".
Old code: desired_tags = all original tags + song.ini identity -> blank comment
written -> libsndfile SFE_STR_BAD_STRING (empty strings rejected in write mode).

Changes: song_identity.plan_audio_tags(original, metadata) -> (desired, changes):
identity tags from metadata, other nonblank tags kept, blank tags dropped; each
change is {'song_info': True, field, from, to, reason}. audio_export uses it,
returns tag_changes (empty when the Ogg is copied unchanged) and a metadata warning
listing removed tags. cleaner.planned_song_info_changes mirrors the reuse rule at
scan time (row['audio_tags'] read from the chosen file; stems use details only);
export_cleaned logs "SONG INFO | field: old -> new" and result['song_info_changes'].
track-number prefix changes now carry song_info: True. cleaner_gui: new "Song info
changes" tab (QTableWidget Song/Field/Was/Will be/Why) built in render(); row click
selects that song. Bob chose: delete blank tags rather than invent values.

Evidence here: Linux py3.13, NO soundfile/mido/PySide6 (pip blocked). Pure tests
(3) pass with local import stand-ins (not committed). Real libsndfile 1.2.2 via
ctypes on Bob's actual song.ogg: old tag set -> "bad string"; new tag set writes,
reads back as planned, 9,790,836 frames in = written = decoded. Windows CI (GitHub Actions, run 47115341051 on 02a1b98): all 7 test_song_info
tests passed; 1 failed / 400 passed overall -- test_core.test_unpaired still
expected 0.18.6's removed "Unterminated" error. Updated to assert the warning;
see the Actions run for the follow-up commit.

Still open from Bob's log (not fixed in 0.18.7): MIDI "data byte must be in range
0..127" (Attack Attack!, Machine Head, Frankenstein; mido strict parse, consider
MidiFile(clip=True) + warning); Joan Jett chart event at tick 19920 "Extra data:
line 1 column 10" (event text JSON-parsed; should fall back to raw text + warn);
Slash Guitar Battle "Ogg Vorbis audio read-back mismatch" (need its song.ogg; frame
count or format mismatch on read-back); non-/4 meters (4 songs, by design; possible
reviewed rewrite like 6/8->3/4); Guitar SysEx MIDI (Nothing More); Ronald Jenkees
Medium Orange (Remove Medium Orange option).

## Previous 0.18.6 update (Claude) — tolerant MIDI import

Bob's scans blocked MIDI songs: "No PART GUITAR or T1 GEMS track found" and
"Overlapping MIDI pitch 84 at 166464". midiio.read_midi now: picks the guitar
track by GUITAR_TRACK_PRIORITY (PART GUITAR, T1 GEMS, PART GUITAR COOP,
PART RHYTHM) using _track_key (case/space/underscore-insensitive), warns on
fallback, and lists found tracks when none match; same-pitch note_on while active
ends the earlier span at the new start (early_ends absorbs the original note-off;
a note-off on the restart tick is treated as the late original); stray note-offs
warn; unterminated notes end at track end with a warning. Removed errors:
"Multiple guitar tracks are ambiguous", "Unmatched note-off", "MIDI note must have
a positive duration", "Unterminated MIDI notes". Tests: tests/test_midi_tolerance.py
(real mido files; not runnable here). Checked locally with fake mido objects.
Also found for Bob: TheGHOST "Star Power 0 (Forced)" = its ForceNoStarPower
default (Project screen > Default Settings group > 3. Notes; Reapply All), source
TheGHOST/ProjectDefaultsProperties.cs and VersionHistory v0.42.

## Previous 0.18.5 update (Claude) — forced HOPO/strum intent kept

Base: ChatGPT's 0.18.4 (071a648), fast-forwarded and reviewed; built on it.
Bob: TheGHOST chart edit step shows 0 forced notes for all songs. Cause:
editing.prepare_cleanup(strip_markers=True) removes all modifiers, so N 5 / E *
were lost. New in gh3studio/hopo.py: clone_hero_threshold (ini hopo_frequency,
eighthnote_hopo, else res*65/192), authored_states (CH natural XOR flip; N 6 tap
-> HOPO), restore_hopo_intent(cleaned, original, {out_diff: source_diff}) writes
'N 5 0' where TheGHOST natural_states at measure 2.95 differ from intent; no-op
when the source had no forced/tap markers. Wired: difficulty_set.complete_conversion
(Easy/Medium from source; Hard/Expert own or source if filled) -> report['hopo_intent'];
cleaner Clean-only path (each difficulty its own); cleaner bulk path uses
prepare_medium(strip_markers=False) so Medium flips survive; combined
SongExportDialog keeps markers (checkbox False, hidden); song_export clean_all
guard allows only flips on real notes; editing.shift_timing moves flips and
validates via validation.without_flips; playback shift validation likewise.
Tests: tests/test_hopo_intent.py; updated test_cleaner, test_difficulty_set (x2),
test_bulk_medium, test_gui. Evidence here: Linux py3.13 without PySide6/soundfile/
mido; with local stand-ins and the Ogg step stubbed, hopo_intent 6/6 and the
updated conversion/cleaner assertions pass; GUI tests not run. Windows/TheGHOST/
Dolphin acceptance needed: confirm TheGHOST forced counts > 0 and HOPOs feel right.
Assumes Bob sets TheGHOST HOPO measure 2.95 (ask him which value he uses).

Open review notes on 0.18.4 (raised to Bob, not yet changed): every update keeps a
full .previous-* copy (old venv included) forever; every update rebuilds the venv
(full download); uninstall.ps1 leaves .previous-*/.failed-* and the install lock.

## Previous 0.18.4 checkpoint — ChatGPT review fixes

User asked to continue and provide a Claude handoff in case usage runs out. ChatGPT cannot inspect quota. This document is the handoff; no actual Claude session/handoff has occurred.

Baseline: 535ac1eb56b5126d542c2b30e8b59f7b5bca22de, v0.18.3, verified against GitHub main before editing. Do not use older 0.13.0 checkouts. New release commit is in the ZIP's RELEASE_COMMIT.txt.

Three review defects fixed: updater completion could quit during a chart job; stream-role aliases could mix one physical recording twice; script/compiled installers overwrote working code before new setup passed. Both installers now share `installer/transaction.ps1` via `install.ps1`, preserve the entire old app/venv, and restore on setup/test failure. Failed files/logs and successful-upgrade backups are retained as siblings. Read docs/M18_4_RELEASE.md for files changed, test evidence, limits and exact Windows acceptance steps.

Final local suite: 379 passed in 41.57s, Linux/Python 3.11, real dependencies, PowerShell 7.4.6 transaction tests. Windows CI must be checked on the published commit. No native Windows installer UI or Dolphin test is claimed. GitHub Actions compiles Inno Setup after native Windows tests. Review that result before treating the EXE as built.

Important remaining acceptance: Windows upgrade and injected failure rollback, compiled setup execution, full mix and sync in Dolphin. Power loss/forced process kill is not automatically recovered; preserve `.previous-*`. Repair remains in-place. No conversion algorithms changed; Medium must remain four frets, Easy three, and source Expert/Hard preserved. Users should upgrade from a fresh extracted folder outside the installed directory.

If ChatGPT is interrupted, fetch main first and inspect this release's changes/tests. Do not disable startup tests or overwrite newer Claude work. Continue with Windows acceptance, not additional features. No quota prediction is possible.

## READ FIRST — version and source-of-truth rules

Two assistants worked from the same 0.11.3 at the same time: Claude made 0.11.4
(window fit) while ChatGPT made 0.12.0 and 0.13.0, so 0.13.0 lacked the fix and
version numbers collided. 0.13.1 joins both lines. To prevent a repeat:

1. GitHub `main` is the only starting point:
   https://github.com/robertldanaher-boop/gh3-chart-studio (public).
   If you can reach it, start from the newest `main`. If you cannot, start only
   from the newest ZIP/bundle Bob gives you, and check its commit against `main`
   with Bob before changing anything. Never start from an older ZIP.
2. Before writing code, run `git log --oneline -5` and read the top of
   CHANGELOG.md. If either shows a version you do not recognize, stop and
   reconcile it first.
3. The version is the number in gh3studio/__init__.py (also pyproject.toml and
   the README title). Each release bumps it once, from the highest version on
   `main`. The GitHub release name and tag must equal that number exactly.
4. Every release ends with its commit on GitHub `main` before Bob switches
   assistants. If you cannot push, return a ZIP + bundle and tell Bob to upload
   it; the next assistant must import it into `main` (fast-forward or merge,
   never overwrite) before new work.
5. A GitHub release created in the browser tags whatever `main` holds at that
   moment. Attaching a ZIP to a release does NOT put its code on `main`.

6. GitHub Actions (.github/workflows/windows.yml) runs the FULL test suite on
   real Windows for every push to main and builds the installer. Check the
   Actions tab result before claiming a release passes; it is the only Windows
   test evidence besides Bob's PC. A published release fails the workflow if
   its tag does not equal the app version.

GitHub state when 0.13.1 was pushed (0.14.0 pushed on top the same way):
- `main` = 0.13.1 (merge of the 0.13 line and the 0.11.4 line).
- Tags on GitHub: v0.11.3 (2e287db), v0.11.4 and v0.11.5 (both e093849, the
  0.11.4 window-fix line; v0.11.5 is a mislabel — its release has the 0.13.0
  ZIP attached but the tag is not 0.13.0 code). Bob may delete the v0.11.5
  release and tag now that 0.13.1 is on main. Other tags, including v0.12.0,
  v0.13.0 and v0.13.1, are only in the bundle: Claude's session cannot push tags
  (proxy HTTP 403). If you can push tags: `git push origin --tags`. Otherwise
  Bob creates v0.13.1 in the browser: Releases → Draft a new release → tag
  v0.13.1 on main.
- Old branches milestone-2-pattern-learning / milestone-3-audio-analysis are
  ancestors of main; ignore them.
- Bob uploads through the browser: give browser steps; the uploader skips
  dot-files and takes 100 files per batch; never upload .venv, __pycache__,
  logs or music.

## Current 0.18.3 update — second batch after export

Bob: after completing one folder, dropping a new folder for the next batch
"songs don't generate". No log supplied; diagnosis from code:
1. CleanerPanel QLineEdits (search, output_path) accepted URL drops as text ->
   setAcceptDrops(False) so the drop propagates to Window.dropEvent.
2. scan() kept search text / status filter -> now cleared/reset (signals
   blocked) and details tab selected.
3. export_to set owner.goal='clean' even for four_fret -> Home resume went to
   the Clean only tab, job_progress wrote to cleaner.status. Now 'orange' for
   four_fret; job_progress also updates adapt.bulk.status.
Test: test_bulk_medium.test_second_batch_after_export_scans_and_shows_all_songs.
Not reproduced on Windows; ask Bob to confirm, and if it still fails, where he
drops (Home, list, details pane) and what the status line says.

## Previous 0.18.2 update — update check on every start

Bob: "check for updates at the start and prompt to update." gui.main now calls
UpdateChecker.check_on_startup 1.5 s after the window shows (no daily
throttle; GH3_NO_UPDATE_CHECK still disables). Prompt only when newer.
check_if_due kept but unused. Bob was shown how to make the repo public
(Settings > General > Danger Zone; the Pages "Upgrade" prompt is unrelated).
Test: test_updates.test_startup_check_runs_every_launch_and_prompts_only_for_newer.

## Previous 0.18.1 update — attached release ZIP preferred

Bob attaches the delivered ZIP to each GitHub release. updates.interpret now
prefers an asset named *.zip containing "gh3" (browser_download_url) over
zipball_url; extract_update accepts both layouts (GH3_Chart_Studio/ root with
repository.bundle, or owner-repo-sha/ root). Version inside must equal the tag.
Keep naming release ZIPs GH3_Chart_Studio_vX_Y_Z.zip.

## Previous 0.18.0 update — in-app download and install

Bob asked how to have the app check for updates, pull them from GitHub and
install. updates.py: UpdateResult.source_zip_url from release zipball_url;
download_update (urllib, 200 MB cap, cancel), extract_update (testzip, zip-slip
refusal, exactly one folder with "Install GH3 Chart Studio.cmd" +
gh3studio/__init__.py, version must equal the release), launch_installer (cmd /c,
DETACHED_PROCESS). updates_gui: prompt "Download and install" -> INSTALL ->
start_install (refuses while the owning Window is busy) -> _DownloadThread with
QProgressDialog -> launch -> quit_app. install.ps1 waits up to 30 s for the
running app to exit. Tests: test_updates (zipball, extraction safety, version
mismatch, launcher args, GUI install + failure flows; Qt cases skipped here).
DEPENDENCIES ON BOB: repository must be public (still private as of Nov 20) and
he must publish a GitHub release per version with tag == app version (Claude's
session cannot push tags). 0.18.0 must be installed by hand once.

## Previous 0.17.0 update — track-number prefixes

Bob: 0.16.7 installed and running (Nov 20 ~11:44); the conftest disposal fix
resolved the install-time freezes. He is doing more testing.
Request: artist/song names like "1. Artist" or "3.Song" come from a renaming
tool; remove them during cleanup. song_identity.TRACK_PREFIX
r'^\s*\d{1,3}\s*\.(?!\d)\s*' (digits + dot not followed by a digit; result
must be non-empty); strip_track_number / clean_track_numbers (Artist and Name
only). Applied in cleaner.inspect_chart after fill_from_audio and BEFORE manual
metadata overrides (manual entries win), with change entries + warning; and in
song_export_gui identity defaults. Tests: test_song_identity (16 cases),
test_cleaner (scan + manual override). Run here with the WAV shim: pass.

## Previous 0.16.7 update — install-time freeze root cause

Bob's 0.16.6 install (log 11:27): 293 passed, then tests/test_stems_gui.py hung
again; worker now in soundfile._open via song_identity.fill_from_audio, main in
test_gui.wait() QTest.qWait, one Python-state thread with no frame. (The 150 s
conftest safety net was present but the log ends at the 60 s faulthandler dump.)
Diagnosis: test_gui.py's autouse dispose_closed_windows_on_gui_thread (since
v0.3.0) flushes DeferredDelete of closed Windows/QMediaPlayers between tests; it
only activates in modules that import it (test_focused_workspace, test_sync_gui
do). New modules test_stems_gui.py and test_playback_source.py did not import it,
so the previous tests' players were torn down inside the next test's qWait while
a worker ran -> deadlock; the worker's stack location is incidental. Fix:
conftest.py autouse _dispose_closed_qt_windows for all modules (no-op when
PySide6 not imported). RULE FOR FUTURE GUI TESTS: rely on conftest; never leave
closed windows undeleted while starting a worker.

## Previous 0.16.6 update — install-time hang

Bob's 0.16.5 install (log 10:22): 293 passed incl. the external-stem test that
hung in 0.16.2-0.16.3 (same-source fix confirmed). Hang moved to
tests/test_stems_gui.py: worker thread in stems.cached_mix line 352
Path(p).resolve() -> ntpath.realpath for 60 s; main thread in test_gui.wait()
QTest.qWait loop; one native thread. Root cause not proven (candidates: Windows
file-open latency from security scanning of newly written WAVs, or GIL handoff
latency while the main thread sits in QTest.qWait). Changes: cache key via
os.path.abspath + os.stat; tests/conftest.py autouse timer (150 s, env
GH3_TEST_HANG_LIMIT) suspends pytest capture, dumps all thread stacks and
os._exit(3) so install fails clearly instead of freezing.
Bob is frustrated by repeated install-time failures ("more issues than ever").
Open policy question offered to Bob: keep the strict "every test must pass on
the user's PC" install gate, or run timing-sensitive GUI/media tests in GitHub
Actions only. Do not change the gate without his decision.

## Previous 0.16.5 update — bug review

Bob asked for a bug review. Reviewed the 0.14-0.16.4 diff. Fixed:
1. playback.open_audio same-source skip now requires mediaStatus not
   InvalidMedia/NoMedia (else a failed load could never be retried).
2. stems.find_song_audio: chart *Stream entries win over same-role name matches
   (sort key: not explicit, then suffix preference).
3. stems.prune_cache: keep 6 newest cached mixes in %TEMP%/gh3-chart-studio-mixes.
4. gui.open_path: stem songs fill missing identity from paths[0] tags.
Tests added: test_stems (explicit stream, prune), test_playback_source (retry).
Known minor gaps left: mix before chart validation in export_song_folder wrapper;
editor export lacks audio_stems; script-installer .lnk lacks AppUserModelID; Tk
'installed'/'ready' auto-destroy after() can fire after a manual Close (harmless
TclError). Evidence: test_stems 14 passed (local WAV shim); Qt tests not run here.

## Previous 0.16.4 update — intermittent media hang mitigation

Bob's install-time test run (start_windows.log 10:03, Python 3.11.9): everything
through test_gui.py::test_guided_audio_review... passed, including all new stem
and gh3_lean tests and test_separate_tracks_export_one_mixed_song_ogg (0.16.2
fix confirmed on Windows). Then test_external_stem_analyzed_original_mix_retained
hung: faulthandler 60 s dump shows main thread in audio_gui.show_analysis line
109 (pages.setCurrentWidget) <- open_path <- restore_mix; one native thread with
no Python frame. Bob cancelled. Same test hung once in 0.5.6 history; passed in
Bob's two earlier runs on Nov 20. Mitigation: playback.open_audio skips
player.setSource when the same local file is already loaded (restore_mix re-opens
the current mix). Test: tests/test_playback_source.py. NOT proven: intermittent.
Note pytest 8.3.5 faulthandler_timeout only dumps; a hung test blocks install
until the user cancels (pytest-timeout is not in the lock).

## Previous 0.16.3 update — Start menu Uninstall

Bob asked for an uninstall option. install.ps1 now also creates "GH3 Chart
Studio - Uninstall.lnk" (powershell -WindowStyle Hidden -ExecutionPolicy Bypass
-File installer\uninstall.ps1); uninstall.ps1 removes that shortcut too. The
Inno .iss gets an {uninstallexe} Start menu entry. Settings > Apps uninstall was
already registered. Scripts hand-checked only (no PowerShell here).

## Previous 0.16.2 update — test correction

Bob's Windows run of 0.16.1: 334 passed, 1 skipped, 1 failed — KeyError
'padded_frames' in test_separate_tracks_export_one_mixed_song_ogg (line 173),
AFTER the decoded-peak assertion passed (so the -1 dBFS fix works on Windows).
The test wrongly expected the longest track (guitar.ogg) to be padded; fixed to
check song.wav and rhythm.wav padding == mix frames - 4410. Test-only change.
Lesson: run new end-to-end tests fully before release; locally this was done
with a WAV shim and a stubbed Ogg step (all three new cleaner stem tests pass).

## Previous 0.16.1 update — stem mix headroom

FIRST FULL WINDOWS RESULT FOR THE 0.14-0.16 WORK: Bob installed 0.16.0 with
"Install GH3 Chart Studio.cmd" (installed to %LOCALAPPDATA%\Programs\GH3 Chart
Studio; the script installer and install-mode tests ran). 334 passed, 1 skipped,
1 failed: test_separate_tracks_export_one_mixed_song_ogg decoded peak 1.0229 >
1.0 (constant 0.98 mix overshot by Vorbis). Fix: stems.HEADROOM 0.98 -> 0.891
(-1 dBFS); test signals changed from DC to 440 Hz tones, assertion kept strict
(< 1.0). Local FFmpeg libvorbis check: DC at 0.891 decodes at 0.921.
Not yet re-run on Windows.

## Previous 0.16.0 update — lean guitar-only GH3 export

Bob: "exclude any features that aren't supported by guitar hero 3 ... we don't
use the drums controller or microphone so we want a clean file that's lean."
Interpreted as chart/ini data; song.ogg stays the complete song (drums/vocals
are part of the music). If Bob wants instrument audio removed, that is a
separate change: ask first.

New gh3studio/gh3_profile.py (lean_events, lean_chart_metadata, lean_ini,
omitted_sections), applied in song_export._export_song_folder for every export
mode: [Events] keeps "section ...", prc_*, "end"; [Song] keeps FIELDS +
Offset/Resolution/PreviewStart/PreviewEnd/MusicStream (Length and SongIniDelay
no longer written); song.ini keeps FIELDS values + frets, song_length, delay,
preview_start/end_time, diff_guitar, hopo_frequency, eighthnote_hopo,
sustain_cutoff_threshold. Removed items -> validation.json gh3_lean.
Chart read-back now compares events with the lean output. Star power (S 2)
and face-off phrases (S 0/1) are kept (GH3 supports them); modifiers were
already required empty by the clean export checks. Policy change (authorized):
tests/test_song_identity no longer expects custom ini tags to be preserved.

Evidence: tests/test_gh3_profile.py pure cases pass (run with the local WAV
shim, since gh3_profile imports song_identity -> soundfile). The full export case
passed with export_ogg stubbed (chart/ini output shown lean); real Ogg path
not run here. Full suite NOT run.

## Previous 0.15.0 update — separate audio tracks (stems)

Bob (Nov 20): conversions tested successfully in Dolphin. Formal .exe installer
deferred by Bob ("skip that for now"); the Inno .iss and Actions workflow stay.
He asked that songs downloaded with separate tracks be cleaned/converted too.

Bug fixed by this: a folder with song.ogg + guitar.ogg exported song.ogg alone
(Clone Hero song.ogg is the backing track WITHOUT guitar), and folders with only
instrument tracks were blocked.

New gh3studio/stems.py: find_song_audio() (Clone Hero names + chart *Stream
entries; preview/crowd/unknown left out and listed; duplicate formats prefer
.ogg) and mix_stems() (original levels, mono->both channels, pad shorter, resample
other rates, uniform turn-down only above 0.98 peak, FFmpeg recovery for
undecodable tracks, two streamed passes, PCM_24 WAV), cached_mix() for the GUI,
describe(). Wired into cleaner.inspect_chart (row['audio_stems'], every track
validated and hashed), song_export.export_song_folder (accepts a list; mixes to
temp WAV; validation.json audio_stems), cleaner.export_cleaned (log + result
'audio_mixed') and gui.open_path/export_song_to (mix once, preview the mix).
Policy change, authorized by Bob: tests/test_cleaner's "multiple unidentified
stems require full-mix choice" became "separate instrument tracks are mixed".
Details: docs/M15_STEMS.md.

Evidence (exact): Linux, Python 3.13, no PySide6/soundfile/mido.
tests/test_stems.py 11 passed (+1 real-file case skipped); with a throwaway local
WAV-only soundfile shim (not committed) all 12 passed and a 3-track mix with
resampling and -1.77 dB turn-down produced the expected samples. test_cleaner
under that shim: the new export test reaches Ogg validation, which the shim cannot
satisfy (3 older export tests fail identically under the shim without these
changes) — so real export is NOT verified here. Full suite NOT run; GitHub
Actions / Bob's install is the first real run.

## Previous 0.14.1 update — script installer from the ZIP

Bob: 0.14.0 logo and update check work, but he got no Start menu entry or
desktop icon. He had only the source ZIP (which holds the .iss recipe, not a
compiled .exe) and asked Claude to build the installer. Claude's environment
cannot compile Windows installers (no Windows/Wine/Inno Setup, outbound network
blocked; GitHub Actions results are not visible to it). So 0.14.1 adds an
installer that runs directly from the extracted ZIP:
- "Install GH3 Chart Studio.cmd" (root, CRLF) -> powershell -WindowStyle Hidden
  -ExecutionPolicy Bypass installer/install.ps1 (Windows PowerShell 5.1, ASCII).
- install.ps1: confirm dialog; refuses if the installed copy is running; removes
  old code dirs (keeps .venv); robocopy to %LOCALAPPDATA%\Programs\GH3 Chart
  Studio; runs START_WINDOWS.cmd --install hidden and checks exit 0 plus
  .venv/installed.json; creates .lnk shortcuts via WScript.Shell (Start menu
  app + Repair, desktop; icon app.ico); writes HKCU Uninstall key
  {2E998221-C3C3-4195-9C31-6047FBBDDE0E}_is1 (same as Inno, so one entry) with
  UninstallString -> installer/uninstall.ps1; launches the app on success.
  Shortcuts lack an AppUserModelID (the Inno version sets it).
- uninstall.ps1: removes shortcuts, registry key and the program folder.
Evidence: no PowerShell available to Claude; scripts were only reviewed by hand
(ASCII, quoting, balanced braces). NOT executed anywhere yet.
Still open: whether the 0.14.0 GitHub Actions run passed and produced the
Inno .exe — ask Bob to check the Actions tab.

## Previous 0.14.0 update — installer, icon, update check

Bob asked for a formal Windows 11 installer: setup and tests only at install,
Start menu entry, desktop icon, update checks, and his artwork (a dog in a
superhero costume, his own image) as the icon/logo. He did not choose a build
method or update source; assumptions: GitHub Actions builds, and the update
check reads the GitHub repo's latest release (fails gracefully while private).

New/changed files:
- installer/GH3ChartStudio.iss (Inno Setup 6.3+): per-user, no admin, installs
  to %LOCALAPPDATA%\Programs\GH3 Chart Studio, fixed AppId
  {2E998221-C3C3-4195-9C31-6047FBBDDE0E} (never change), MinVersion 10.0.17763,
  x64. [InstallDelete] removes old code dirs before upgrade, keeps .venv.
  ssPostInstall runs `START_WINDOWS.cmd --install` hidden; non-zero exit shows
  a message naming the log folder and the Repair shortcut. Shortcuts launch
  .venv\Scripts\pythonw.exe run_app.py with app.ico and AppUserModelID
  GH3ChartStudio.Studio. Uninstall deletes .venv, code and logs.
- installer/build_installer.cmd (local build), installer/wizard_*.bmp.
- START_WINDOWS.cmd: optional --install argument passed to the Tk tool; no
  `pause` in install mode. No argument = unchanged behaviour.
- tools/startup_windows.py: Startup(root, install) — install mode runs the
  same venv/deps/tests, writes .venv/installed.json, emits 'installed', exits
  0/1, never launches. getattr guard keeps old tests' __new__ objects working.
- gh3studio/assets/{app.ico, app_icon.png, logo.png} from Bob's image;
  gh3studio/branding.py (window icon, AppUserModelID); About dialog shows the
  logo and a Check for updates button.
- gh3studio/updates.py (pure: parse_version, interpret, check_for_update,
  due) and updates_gui.py (QThread + queued slot; automatic check once a day,
  4 s after launch, silent unless newer; GH3_NO_UPDATE_CHECK disables).
  Window.closeEvent waits for the check thread.
- .github/workflows/windows.yml; pyproject package-data for assets;
  build_windows.cmd (PyInstaller) gets the icon and assets.
- Tests: tests/test_updates.py (offline, fake fetchers; Qt checker case),
  two install-mode cases in tests/test_startup.py, real-app startup test now
  sets GH3_NO_UPDATE_CHECK.

Evidence (exact): Linux, Python 3.13, no PySide6. Executed test_updates,
test_window_fit, test_minimal and the two new install-mode startup tests:
all non-Qt cases passed; Qt cases skipped. Workflow YAML parses. The .iss has
NOT been compiled and the installer has NOT been run anywhere yet; the first
GitHub Actions run is the first real build and Windows test.

Known limits: unsigned (SmartScreen warning); setup needs internet; update
check cannot see a private repo.

## Previous 0.13.1 update — 0.13.0 plus the window fit fix

Code is 0.13.0 (09324b2) plus one commit carrying the 0.11.4 window fix, then a
merge commit joining the 0.11.4 history (no content from it beyond the fix).
No workflow, conversion, cleanup, chart or audio behaviour changed.

Window fix (gh3studio/window_fit.py, new):
- fit_geometry(): pure arithmetic — shrink preferred client size to the
  screen's available area, never below the layout minimum, centre the frame,
  always keep the frame's top-left (title bar) on screen. Frame allowance 16x48.
- place_on_screen(): main() calls it before show and again after show
  (QTimer.singleShot(0)) when real frame margins are known.
- fit_size(): dialogs clamp to the screen; Qt still centres them.
- Applied to: main window (gui.py, PREFERRED_MAIN_SIZE 1180x840), cleanup,
  sync, song export (including 0.12's conversion_report signature), editor,
  first-run and About dialogs. tools/startup_windows.py Tk window clamps to
  screen (−40 w, −120 h) and centres.
- tests/test_window_fit.py: 8 pure cases + 1 Qt case.
Known limit: layouts still need about 1024x700; on a smaller usable area the
title bar stays visible but the bottom can run off-screen (maximize as a
workaround; a scroll-area wrapper would be the real fix if Bob needs it).

Merge conflicts resolved: version files (took 0.13 then bumped to 0.13.1),
CHANGELOG (0.13.1 entry added above 0.13.0), HANDOFF (this file),
song_export_gui.py (kept 0.12's new __init__ signature, swapped its fixed
resize for fit_size).

Evidence (exact): Claude's environment = Python 3.13 Linux, NO PySide6,
SoundFile or Mido, installs blocked. Executed: tests/test_window_fit.py +
tests/test_minimal.py → 11 passed, 1 skipped (Qt case, missing PySide6). All
modules byte-compile. Full suite: 19 collection errors, all missing
dependencies — NOT a result. ChatGPT reported 296 passed for 0.13.0; the full
suite has NOT been run on 0.13.1. Bob's Windows START_WINDOWS.cmd run is the
first full verification.

## Open items (in order)

0. Check the GitHub Actions run for 0.14.0 (Actions tab). Fix any Windows test
   or Inno Setup compile failure first. Then Bob installs from the artifact:
   SmartScreen -> More info -> Run anyway; confirm setup/tests run once, Start
   menu + desktop icon, icon shows on window/taskbar, launch is fast, About ->
   Check for updates gives a sensible message, Repair works, uninstall cleans.
1. (Superseded by 0.14 install, same checks) Bob runs START_WINDOWS.cmd. Confirm the
   startup and studio windows open fully on screen, title bar drag and corner
   resize work, and the 0.13.0 Prepare my songs / Clean only flows still work.
   If a startup test fails, get start_windows.log; fix causes, never skip tests.
2. If sizing still looks wrong, ask for resolution and Windows display scale.
3. Get v0.13.1 onto GitHub as a tag/release; optionally delete v0.11.5.
4. Then the existing roadmap: Dolphin acceptance of combined conversion on
   Expert-only/Hard-only songs selecting all four slots; two consecutive
   collection runs; one song TheGHOST/Wii end to end.

## Previous 0.13.0 update (ChatGPT)

Streamlined Home to primary Prepare my songs and secondary Clean only. Tabs Home/Prepare songs/Clean only. AdaptPanel shared Choose chart / Choose folder toolbar and One song/Collection selector; duplicate embedded folder picker hidden. Single action Prepare song, collection Prepare & export. Combined guidance and approval labels; Home folder drops route to combined scan. Internal original goal keys retained. 296 tests passed in 28.51s. See docs/M13_RELEASE.md and M13_TEST_RESULTS.txt. Native Windows confirmation pending.

## Previous 0.12.0 update (ChatGPT)

User authorized combining cleanup and conversion to eliminate separate passes. complete_conversion now cleans every output difficulty, strips original unsupported markers, repairs sustains, resolves agreeing anchors and blocks conflicting anchors. Original Song remains unchanged. Reports all_difficulty_cleanup, updated operation/status and source compatibility errors separately. Existing Hard/Expert no longer promised unchanged in output; valid notes remain intact and repairs logged. Bulk exports enforce clean_all. Combined single-song dialog hides redundant manual repair toggles, displays automatic repair list and normalizes timing using song.ini delay once when audio available; export passes corresponding audio padding and guards all tracks. Optional newly requested HOPO assistance uses existing editor validator after cleanup. Legacy reserved workflows retain their previous paths. 294 tests passed in 27.12s. See M12_RELEASE.md and M12_TEST_RESULTS.txt. Native Windows/Dolphin confirmation pending.

## Parallel 0.11.4 update (Claude, merged into 0.13.1)

Made from 0.11.3 at the same time as 0.12/0.13, so 0.13.0 did not contain it.
Bob: 0.11.3 works; window opened with title bar above the screen, could not move
or resize. Cause: fixed 1180x840 main window and 860x700 Tk startup window with
no screen check. See the 0.13.1 section for the change. Commits 68896ce (fix) and
e093849 (handoff) remain in history via a merge; docs/M11_4_RELEASE.md kept.

## Previous 0.11.3 update

Added persistent Choose folder button in AdaptPanel mode row. Window.start_medium_collection handles picker, workspace selection and recursive bulk scan. start_guided orange with directory and directory drops on adapt now route here. CleanerPanel.scan retains orange goal in four_fret mode. Chart file opens explicitly switch to single-song page. Three route regressions cover nested Expert/Hard song folders, populated Medium/Easy lane restrictions, no clean queue misrouting. See M11_3_RELEASE.md and M11_3_TEST_RESULTS.txt. Windows confirmation pending.

## Previous 0.11.2 update

Windows v0.11.1: 287 passed, 1 skipped, 1 failed: long wrapped source hint allocated 57px but needed 81px. Source controls now inside collection scroll content; hint vertical QSizePolicy.Minimum prevents compression while scroll contains minimum height. Footer remains fixed. Tests unchanged, no bypass. See docs/M11_2_RELEASE.md and M11_2_TEST_RESULTS.txt. Native Windows confirmation pending.

## Previous 0.11.1 update

User Windows startup log: 3 failed, 283 passed, 1 skipped; all failures were large-text width assertions (1094px instead of 1024). Diagnostic tree identifies the hidden bulk source explanation with a 1008px minimum width, propagating through stacked pages. cleaner_gui.py now gives this QLabel a stable name and word wrapping. Regression test stretches the explanation through text length independent of installed fonts, checks hidden and active collection view, fully visible export controls and return to single-song view. No test bypass or dependency/conversion changes. See docs/M11_1_RELEASE.md and M11_1_TEST_RESULTS.txt. Focused suite: 12 passed in 3.23s; full suite: 289 passed in 26.51s (Linux/Python3.11.18/Qt offscreen). Native Windows/Dolphin execution remains pending.

## Previous 0.11.0 update

BulkDialog removed. AdaptPanel contains single/collection pages and a mode selector; embedded CleanerPanel shares owner worker busy/errors. Stable Save to output parent; no timestamp subfolder per run. export_folder_path recognizes same source path via validation.json or older source_hashes and reuses destination; separate songs still suffix. export_song_folder overwrite flow stages/validates, preserves extras, temporarily renames previous output and restores on normal installation failure. Old notes.mid removed as managed stale output. Original inputs protected; unknown/unmatched folders not overwritten. Log appends, summary latest. See M11_WINDOWS_GUIDE.md, M11_IMPLEMENTATION_LOG.md and M11_TEST_RESULTS.txt. 287 tests passed in 27.81s. Native Windows locks/Dolphin acceptance pending; test two consecutive collection runs.

## Previous 0.10.0 update

Single/bulk four-fret conversion uses difficulty_set.complete_conversion: replaces Easy with 3 lanes, Medium with 4 lanes, fills missing/empty Hard/Expert from selected original source while retaining existing tracks. Excluded sustain transfer is seeded; Easy compatibility repairs logged. All-removed target fallback remaps authored event rhythm instead of empty output or placeholder. Export guards require all 4 slots and target fret limits when difficulty_completion report exists. Standard Clean Songs alone remains cleanup-only, no new difficulties. See M10_WINDOWS_GUIDE.md, M10_IMPLEMENTATION_LOG.md, M10_TEST_RESULTS.txt. 284 tests passed in 27.81s. Native Windows/game acceptance pending; no blanket crash guarantee. Next: Expert-only/Hard-only tests selecting all four slots in Dolphin.

## Previous 0.9.1 update

All song-folder exports use Artist - Song Title via shared export_folder_name/export_folder_path. No per-song numbering/timestamps/Medium/editor tags. Batch parent keeps timestamp. Case-insensitive collision detection appends (2), (3), etc. Windows-invalid characters sanitized; each identity component capped at 48 characters; metadata remains complete. Existing folders untouched. 280 tests passed in 25.67s. See docs/M9_1_RELEASE.md and M9_1_TEST_RESULTS.txt. No native Windows execution. Next: real collection naming acceptance.

## Previous 0.9.0 update

Added bulk four-fret queue under Four-fret Medium, with recursive scan (2,000 song cap), Expert then Hard fallback/Expert only/Hard only, optional seeded Orange sustain transfer. Reuses CleanerPanel in four_fret mode and scan_charts inspect_options. inspect_chart medium_source branch preserves non-Medium tracks (shared sync translation still applies), prepares only Medium repairs; export_cleaned uses Medium export validation and records conversion details. Selection, per-song edits, failed-song continuation, cancellation and logs reused. See docs/M9_WINDOWS_GUIDE.md, M9_IMPLEMENTATION_LOG.md and M9_TEST_RESULTS.txt. 279 tests passed in 26.08s. No separate stems yet, no Windows/Dolphin acceptance of this release. Next: real nested collection acceptance.

## Previous 0.8.1 update

User says reviewed songs have correct timing and explicitly requests automatic Use song.ini delay without prompts until an in-game issue occurs. Clean Songs now normalizes offset/delay using delay alone; missing/zero delay = zero, chart Offset never added. Manual review takes precedence and hash expiry still applies. Automatic plans are recomputed from originals, not stored as manual overrides. Optional timing tool retained; details/log report automatic policy. Anchor conflicts, malformed timing and existing bounds remain distinct blockers. See M8_1_WINDOWS_GUIDE.md, M8_1_IMPLEMENTATION_LOG.md and M8_1_TEST_RESULTS.txt. 276 tests passed in 25.15s. No new dependency or native Windows/game testing. Next: collection acceptance in Dolphin, revisit timing only upon real issue.

## Previous 0.8.0 update

Bob reports 0.7.3 tested and playing in Dolphin on November 18, 2026.
Added working-copy editor launched from playback preview/button. EditSession validates transactional edits; ChartEditorDialog supports drag notes/tails, star power, HOPO profile 2.95, patterns, undo/redo, audio navigation, and worker-based new-folder export. Medium Orange prohibited. Source unchanged; output not merged into converter: reopen exported chart. Clean incompatible sources first. 268 tests passed in 24.04s; five new tests plus full regression results in docs/M8_TEST_RESULTS.txt. See docs/M8_WINDOWS_GUIDE.md and M8_IMPLEMENTATION_LOG.md for exact changed files and acceptance steps. Native Windows/new editor gameplay not tested here. Next: Windows/Dolphin acceptance, then multi-select/copy/paste and autosave. No actual Claude involvement.

## Previous 0.7.3 update

Implemented automatic source-decoder fallback via imageio-ffmpeg 0.6.0. export_ogg
catches eligible stage-specific LibsndfileError, decodes strictly to temporary PCM,
checks frames/rate/channels against readable original header, then exports/validates
Ogg with padding and metadata applied once. No source changes or discarded-error
flags. Write/output-validation failures do not retry the source decoder. Atomic
song staging and temporary PCM cleanup retained. FFmpeg timeout180s, cancellation
still between songs. Source scan header failures remain unsupported.

Setup lock adds only imageio-ffmpeg; Windows wheel hash checked and FFmpeg7.1.exe
inspected, not run. Linux provider FFmpeg7.0.2 tested. Wrapper BSD2, native binary
GPLv3+; separate notices included, compiled redistribution source obligations still
need arranging. Source ZIP has no decoder binaries or private/commercial music.
Build script collects provider data; notice collector records binary -L/-version.

Results show Audio recovered automatically; cleanup.log includes AUDIO RECOVERED;
validation.json audio_export.fallback records original error and recovery checks.
263 tests passed in25.48s (Python3.11.18/Linux/offscreen). Six new synthetic recovery
cases plus the actual user's original Opus through inspect_chart/export_cleaned
with a synthetic chart: 9,710,324 stereo frames at48kHz; input hash unchanged and
complete Ogg read-back. Actual user chart not supplied, Windows/game test pending.
See docs/M7_3_WINDOWS_GUIDE.md, M7_3_IMPLEMENTATION_LOG.md, M7_3_TEST_RESULTS.txt,
M7_3_REAL_OPUS_RESULT.json and FFMPEG_DEPENDENCY.md. Next original-Opus Windows
acceptance and one-song TheGHOST/Wii test. No actual Claude handoff occurred.

## Historical post-release audio diagnosis — November 18, 2026

User supplied song.opus for Lost in the Dark (Left to Suffer / Paleface Swiss).
Reproduced SoundFile/libsndfile 1.2.2 decoding failure after 524288 returned frames.
FFmpeg 7.1.5 strict full decode succeeds. Delivered separate song.ogg recovery;
9,710,324 stereo frames at48kHz (202.2984167s), zero alignment lag at5/100/195s,
and actual application export_ogg with metadata reconciliation/read-back passed.
No runtime source change or automatic fallback shipped; v0.7.2 remains current.
See docs/OPUS_DECODING_DIAGNOSTIC.md for hashes, commands and acceptance steps.
Do not bundle user recording in releases or tests. Next implement stage/file-specific
errors and a licensed/tested Windows decoding fallback; no silent frame skipping.
No actual user's chart or song.ini was supplied. Full song/game acceptance pending.

## Prior 0.7.2 update

Bob confirmed 0.7.1 runs on Windows, then reported nonzero Offset/song.ini delay
and a SyncTrack anchor at tick 13824. No actual affected song assets were provided.
New per-song Review synchronization dialog in Clean songs shows stored values,
explicit presets/custom total (+ notes later), independent difficulty/audio preview,
seeking, device/volume and acknowledgement. Values are never auto-summed.

normalize() translates chart objects by whole initial bars and pads audio, preserving
all tick lengths and the tempo/meter relationships; metadata delay becomes zero.
Negative shifts need no negative ticks or audio trimming. Padding rounds to samples.
Shift limit ±60s, padding cap 120s. Existing cleanup sustain repairs remain separate.
Reviews bind to chart/audio paths and hashes including song.ini; metadata-only edits
retain them, changed assets require another review. Source files remain untouched.
Plans are logged in validation.json and cleanup.log; export must use the paired
new chart/audio and zero importer delay. Session-only, per-song; no auto alignment.

Cleaner parses paired editor A anchors. Matching timestamps within 1ms are listed
for removal without changing BPMs. Conflicts remain blocked until explicit listening
review and Keep existing BPM map acknowledgement. No BPM reconstruction from anchors.
Malformed/duplicate/unpaired anchors stay blocked; strict imports/writes still refuse
unresolved anchors. Added Song.anchors and validation/export guards.

257 tests passed in23.15s (Python3.11.18/Linux/Qt offscreen), 32 new cases. Final GUI
wording/layout checked separately; see docs/M7_2_GUI_TEST_RESULTS.txt. Read
M7_2_WINDOWS_GUIDE.md, M7_2_IMPLEMENTATION_LOG.md and M7_2_TEST_RESULTS.txt. User's
Windows/audio/TheGHOST/Wii acceptance still needed. No new dependency or third-party
code copied; format docs are the existing CC0 reference. Next one affected song
end-to-end, then actual collection logs. No Claude handoff occurred.

## Prior 0.7.1 update

Bob's Windows startup reported 5 layout failures, 217 passed, 1 skipped: window
width 1083px normally and 1208px with 18px text, exceeding the unchanged 1024px
limit. Wider font metrics on Linux reproduced the same failure class (1049/1173px)
and identified the shared single-row header as the limiting layout. Brand and
version now stack and wrap, keeping navigation alongside them. The four Medium
footer actions use a two-row grid so post-export controls also fit.

Original size assertions and startup's full-test gate remain. Two new regression
cases apply 160% font stretch, with/without 18px text, visit all six pages and
check every post-export footer action. Both failed against the old header; see
docs/M7_1_REPRODUCTION.txt. All 225 tests passed in 23.83s on Python 3.11.18/Linux,
Qt offscreen; no native Windows execution. Inspected 1024x700 wide-font screenshot.
Failure assertions now include JSON layout diagnostics (fonts, DPI, style, minimum
sizes, pages and scroll ranges) in the existing startup log. No music/export or
dependency behavior changed. See docs/M7_1_WINDOWS_GUIDE.md,
M7_1_IMPLEMENTATION_LOG.md and M7_1_TEST_RESULTS.txt.

Next: run this release's START_WINDOWS.cmd on Bob's Windows machine, then verify
the essential workflows and one song in TheGHOST/Wii. Diagnose collection blockers
from actual scan/cleanup logs before adding features. No Claude handoff has occurred.
Account usage limits are not observable here; keep this handoff current each release.

## Prior 0.7.0 update

Focused GUI implemented: Home, Clean songs, Four-fret Medium. Tools in reserve
reveals advanced converter, patterns and audio lab on demand. New AdaptPanel uses
existing Orange-removal service, defaults sustain preservation ON in the focused
workflow, has independent Expert/Hard source selection and explicit source/output
comparison. Cleaner adds search/status filters, side-by-side inspector/results,
pinned destination/Start and readable outcomes; logs open even after all failed.
Playback transport is above the chart; extra settings collapsed. Dropped audio
on the main path is preview-only. Export dialog explains blockers in plain text.
Global operation/elapsed/count display and refreshed startup branding. No new deps.
223 tests passed in23.28s on Linux/Python3.11/Qt offscreen. Small-window/large-text
assertions retained; screenshots inspected. Windows build/audio/game tests pending.
Read docs/M7_WINDOWS_GUIDE.md, M7_IMPLEMENTATION_LOG.md and M7_TEST_RESULTS.txt.
Next user acceptance of the essential workflows, actual54-song blockers, one-song
Wii acceptance. Session persistence/retry/additional profiles still unimplemented.

## Accepted scope update after v0.6.4

Prioritize existing-chart cleanup for GH3 Wii and challenging lower difficulties
from Expert/Hard by reducing fret requirements. Preserve rhythm, tempo, valid
sustains/chords and verified mechanics; no automatic density reduction or target
note count. Medium must contain only G/R/Y/B. Retain seeded random sustain transfer
within legal choices. Audio playback/sync/export stays; transcription, separation,
tablature search and learned generation are deferred. Authored game-chart MIDI
still supported: parsing authored notes is distinct from audio transcription.
See docs/PROJECT_DIRECTION.md for complete policy, acceptance and known gaps.
The scope decision was initially documentation-only. The 0.7.0 update above
implements its focused GUI; native Windows/game verification remains pending.

## Prior 0.6.4 update

Includes Save scan report (all discovered blockers) and per-run cleanup.log
(timestamped per-song outcomes, error traceback and completion/cancel counts).

True Select all plus ready-only option, visible blocked-song errors and exact
failure reasons in cleanup_summary.json. Start now runs directly using visible
output parent (defaults beside source); separate Change output folder opens picker.
Preflight destination check and cleaner goal routing expose errors/progress.
Mixed selected rows export valid songs while recording blocked rows as failures.
215 tests passed in 21.92s; 1024x700 offscreen screenshot inspected.
Native Windows and user's 54-song collection not tested. The 10 blocked errors
have not been provided; do not claim they are resolved. See docs/M6_4_WINDOWS_GUIDE.md,
M6_4_IMPLEMENTATION_LOG.md and M6_4_TEST_RESULTS.txt. Next collect actual error
report and verify one exported song in the target importer/game.

## Prior 0.6.3 update

Cleaner bulk selection (ready rows only), checked/error counts, fixed top START
CLEANING and approval controls. Start explains unmet prerequisites. Results opens
only after successful export. Metadata rechecks preserve unchecked selections.
A sole non-preview audio file beside a chart is now automatically matched even
when called guitar.wav/ogg, with a warning to verify it contains the full mix.
Multiple unidentified files still require review; no automatic stem mixing.
214 tests passed in 21.54s; offscreen 1024x700 screenshot inspected. Native Windows
and game acceptance pending. See docs/M6_3_WINDOWS_GUIDE.md,
M6_3_IMPLEMENTATION_LOG.md and M6_3_TEST_RESULTS.txt. Next: one packaged song
end-to-end acceptance, then a small recursive collection. No Claude handoff occurred.

## Prior 0.6.2 update

Fixed manual metadata disappearing after OK when chart recheck failed before
identity was populated. Preserve editable fields before parsing; table/editor retain
values even on error. Status distinguishes retained edits from remaining blockers.
Rechecks cannot carry stale offset/resolution metadata over corrected source files.
Tests cover malformed/offset charts, GUI OK/reopen, and stale timing fields.
See docs/M6_2_WINDOWS_GUIDE.md, M6_2_IMPLEMENTATION_LOG.md and M6_2_TEST_RESULTS.txt.
Edits are session-only until export; original files untouched. Native Windows/user
song confirmation pending. Next edit/reopen/export acceptance and remaining errors.

## Prior 0.6.1 update

User Windows failure: UTF-8 test read used platform default; larger-text window
was1227px. Explicit UTF-8 reads/writes in cleaner tests; shorter cleaner footer
labels, separate header action row, scrollable Pattern Library content and tabs.
New wide-hidden-control regression; previous strict size checks retained.
Read docs/M6_1_WINDOWS_GUIDE.md, M6_1_IMPLEMENTATION_LOG.md and M6_1_TEST_RESULTS.txt.
No gameplay/cleanup algorithm changes. Exact native Windows acceptance pending;
next user startup retest then one-song import/game acceptance.

## Prior 0.6.0 update

New Clean charts goal/tab supports folder drop, recursive song collection review,
metadata/audio correction, conservative all-guitar-difficulty cleanup and Ogg folders.
No missing Medium generated. Existing Medium Orange removed with seeded sustain
transfer before explicit sustain repair. Required title/artist; optional fields flagged;
no factual metadata verification. Review acknowledgement required before exporting.
Outputs are new folders outside source tree; per-song errors/cancel summarized.
Existing Ogg tags reconciled by re-encoding only when needed; other audio to Vorbis.
No native Windows/game acceptance; read docs/M6_WINDOWS_GUIDE.md and
M6_IMPLEMENTATION_LOG.md. 206 tests passed in19.80s; result M6_TEST_RESULTS.txt. Startup/dependency
bootstrap v0.5.6 preserved. This user-authorized collection cleanup supersedes the
prior blanket deferral of batch work; large-collection/game acceptance still pending.
No actual Claude collaboration occurred. Next one-song and small-collection acceptance.

## Prior 0.5.6 update

START_WINDOWS.cmd probes Python3.11 x64/Tk/venv/ensurepip directly and via py.
Missing usable runtime calls tools/install_python_windows.cmd: python.org signed
3.11.9 installer, verified PSF Authenticode, per-user passive setup with pip/Tk,
no PATH/elevation/policy changes. Existing usable newer3.11 reused. Application
bootstrap then ensures pip, installs pinned hashed requirements as needed, tests
and launches. Errors logged. Fallback3.11.9 is not latest security patch; newer
broken installations can require matching-installer repair. Windows bootstrap is
statically reviewed but NOT executed/verified here. Read docs/M5_6_WINDOWS_GUIDE.md
and M5_6_IMPLEMENTATION_LOG.md. 197 tests passed in22.11s on fresh run; one
earlier run hung in existing external-stem GUI test (trace retained). Next:
clean-machine Windows setup acceptance.

## Prior 0.5.5 update

User Windows startup failed compact-window test: width1282 instead of1024; 192
passed,1 skipped. Python now installed for BobD; do not reuse Robert paths.
Split Audio Studio workflow and footer rows, hidden Pattern Library action rows;
header/title wrap. Large-text Linux reproduction exposed hidden-tab width1046;
fixed result1024x700 with footer visible. 195 tests passed incl added 18px variant.
No bypass or chart/audio changes. Read docs/M5_5_WINDOWS_GUIDE.md,
M5_5_IMPLEMENTATION_LOG.md and M5_5_TEST_RESULTS.txt. Native Windows fix pending
user retest. Next: Windows startup then actual one-song/importer/game acceptance.

## Prior 0.5.4 update

Random four-fret sustain preservation replaces Blue-only in the GUI. Prefer clear
simultaneous frets; else choose a clear lane. If none is clear preserve full length
and record conflict; no silent trimming. Seed and placements are exported in report.
Regenerate increments seed and uses the original selected track, not processed Medium.
194 tests passed incl seeded placement, conflicts, chart/MIDI round trips and GUI
regeneration. See docs/M5_4_WINDOWS_GUIDE.md, M5_4_IMPLEMENTATION_LOG.md and
M5_4_TEST_RESULTS.txt. Cross-lane/gameplay acceptance remains pending. Next real-song
Windows/importer/game acceptance before batch. No actual Claude handoff occurred.

## Prior 0.5.3 update

Audio Studio has an optional unchecked Orange sustain → Blue checkbox. Button 4
means Blue (lane 3). Positive-length Orange notes transfer at original tick/length;
zero-length Orange taps disappear. Simultaneous Blue uses the longer sustain with
no duplicate gem. Later overlaps remain for explicit export review. Expert/Hard
unchanged; report records transfers and the preview labels this mode. Chart/MIDI
round trips and GUI wiring covered by tests. See docs/M5_3_WINDOWS_GUIDE.md,
M5_3_IMPLEMENTATION_LOG.md and M5_3_TEST_RESULTS.txt. Native runtime still pending.
Prior supplied-chart audit is docs/M5_2_ACCEPTANCE_AUDIT.md; it used synthetic audio
for packaging checks, not actual song synchronization. Next: one real song test.

## Prior 0.5.2 update

User requested a one-time first-launch agreement, superseding the prior no-prompt decision.
Agree saves per-user QSettings and opens studio; decline/close exits without acceptance.
Normal upgrades retain acceptance. Notice covers Wii and other compatible open-source
chart-based games without promising compatibility. Ready handshake includes the visible
agreement so startup never times out while reading. Missing notice disables Agree;
settings write errors keep the gate open. Source setup installs dependencies/tests before
first launch; this is not an installer EULA. No Windows/native build certification.
See docs/M5_2_WINDOWS_GUIDE.md, M5_2_IMPLEMENTATION_LOG.md and M5_2_TEST_RESULTS.txt.

## Prior 0.5.1 update

About / credits has Credits and License & disclaimer tabs, including full MIT text.
No startup acceptance or additional EULA. Documentation accurately identifies
synthetic fixtures, user content rights, independence and compatibility limits.
PyInstaller data now includes root LICENSE; no actual Windows build performed.
177 tests passed; source/simulated frozen path and offscreen dialog manually verified.
Read docs/M5_1_WINDOWS_GUIDE.md, M5_1_IMPLEMENTATION_LOG.md and M5_1_TEST_RESULTS.txt.
No signing, Defender acceptance or legal enforceability/compliance certification.
Next: one-song Windows/importer/game acceptance before batch.

## Prior 0.5.0 update

Read docs/M5_WINDOWS_GUIDE.md, M5_IMPLEMENTATION_LOG.md and M5_TEST_RESULTS.txt.
New dark studio theme and Start screen: existing chart → Orange-only Medium;
audio-only → review attacks → draft; advanced converter and pattern tools remain.
Context-specific NEXT guidance, resume, small-window scrolling and export-complete
folder action. Startup adds decorative animated equalizer, pause/resume and credits;
its test/setup/progress gates remain. Native Windows/Tk animation still unverified.
Credits name Nanook/TeamGHOST as compatibility references, not copied source or
endorsement; libraries and bundled notices are separate. No new dependencies,
no batch, no gameplay algorithm changes. Prior identity/Ogg/HOPO behavior remains.
Next: Windows guided-workflow acceptance with one song before batch.

## Prior 0.4.9 update

Read docs/M4_9_WINDOWS_GUIDE.md, M4_9_IMPLEMENTATION_LOG.md and M4_9_TEST_RESULTS.txt.
Identity preserved/reviewed in chart/ini and Artist - Title folder. Existing Ogg
copied with original tags; new encodes tagged, mismatches reported. Extra ini fields
retained. Hard/Expert selection remains the displayed source before Orange copy.
Optional experimental TheGHOST chart HOPO profile in export review: half/one-beat
changing-single runs, no note thinning or timing edits. Set importer HOPO measure
2.95; N5 is a flip, not unconditional HOPO/tap. Visible estimate/count and exact
notes retained. Dense repeated/chord charts may not reach a majority. Actual game
acceptance required; metadata and HOPO/source tests do not prove Wii behavior.
User reported startup-log lock, then identified an older app running and asked to
disregard. No startup changes made. No batch or actual Claude execution. Next: one
song acceptance using actual recording and TheGHOST/game before batch development.

## Prior 0.4.8 update

Read docs/M4_8_WINDOWS_GUIDE.md, M4_8_IMPLEMENTATION_LOG.md and M4_8_TEST_RESULTS.txt.
User requires song.ogg output and wants one song verified BEFORE batch development.
Folder has notes.chart, song.ogg (Vorbis), song.ini, validation.json, IMPORT_README.txt.
Existing Ogg Vorbis copied byte-identically; other formats encoded without resampling.
Output fully decoded and checked. No WAV duplicate or redundant settings.json;
settings retained in validation.json. Export uses preview audio selection by default.
Native Windows/TheGHOST/Wii acceptance remains pending. Batch intentionally deferred.
No new dependency or Claude execution. Need actual one-song import/playback result.

## Prior 0.4.7 update

Read docs/M4_7_WINDOWS_GUIDE.md, M4_7_IMPLEMENTATION_LOG.md and M4_7_TEST_RESULTS.txt.
Preview no-source silent failure fixed: Play prompts for the recording. Chart loads
safe MusicStream/unambiguous song.* audio automatically. Added output-device selector,
visible playback errors, detailed app-log events and actual-state Play/Pause text.
No physical audio device available locally; Windows audible playback unverified.
Ask for Chart Converter → Save diagnostic log if still failing, plus whether the
seek clock moves and the selected output device. The no-source issue is confirmed,
not necessarily the sole cause of Bob's report. No Claude execution occurred.

## Prior 0.4.6 update

Read docs/M4_6_WINDOWS_GUIDE.md, M4_6_IMPLEMENTATION_LOG.md and M4_6_TEST_RESULTS.txt.
START_WINDOWS.cmd opens a stdlib Tk progress UI before PySide6 setup. Three stages,
estimated percent/ETA, elapsed and idle timers, randomized greeting, live log,
cancel/failure handling and actual Qt readiness handshake. Dependency installation
is reused only if lock hash and exact distribution snapshot match. Full automated
tests still run every startup. Logs: start_windows.log, start_windows.previous.log,
startup_bootstrap.log. ETA history: startup_timings.json. Native Windows/Tk/taskkill
acceptance remains pending. Need Bob's slow-start log before attributing the cause.

## Prior 0.4.5 update

Read docs/M4_5_WINDOWS_GUIDE.md, M4_5_IMPLEMENTATION_LOG.md and M4_5_TEST_RESULTS.txt.
Orange-only now copies the actual displayed difficulty in review mode, preserving
all surviving note triples exactly even on marked charts. Output provenance is
visible. Old Medium is replaced in the output; other difficulties stay intact.
Song-folder export adds notes.chart, PCM16 song.wav, song.ini and diagnostics.
An explicit dialog reviews Medium-only marker removal/sustain normalization;
these changes are never silently part of Orange removal. Source markers retain
lengths in chart read/write. Nonzero Offset/ini delay blocks folder export.
Actual supplied charts passed copy/export checks using synthetic audio; actual
recordings, native Windows and TheGHOST/Wii remain untested. No Claude execution
has occurred in this workspace. Membership quota cannot be monitored here.

## Prior 0.4.4 update

Read docs/M4_4_WINDOWS_GUIDE.md and docs/M4_4_IMPLEMENTATION_LOG.md.
Scans auto-populate newest pattern rows and reset category filters. Audio Studio
supports display difficulty selection and a separate Orange-only Medium copy,
which preserves Expert/Hard and remaining G/R/Y/B lanes/timing/sustains. It does
not silently strip markers or normalize sustains. Strict paired-export limits still
apply; the user's marked modern charts are not claimed compatible through this
mode. Future Medium-only cleanup/chart-only preservation must be explicit.
Latest full local evidence is M4_4_TEST_RESULTS.txt. Native Windows rerun is pending.

## Prior 0.4.3 Windows test correction

Bob ran START_WINDOWS.cmd on Windows. Dependency installation succeeded and the
launcher correctly stopped at a test failure: 127 passed, 1 failed, 1 skipped.
The failure compared Qt's C:/.../onset-study.wav string to pathlib's C:\...\onset-study.wav
string. Both identify the same file. test_external_stem_analyzed_original_mix_retained
now compares resolved Path objects, preserving the original-vs-stem check. No tests
were disabled or skipped to work around it. The skipped test's reason is not in
Bob's supplied log, so do not invent one. See M4_3_TEST_RESULTS.txt for the corrected
local suite and M4_3_IMPLEMENTATION_LOG.md. Corrected Windows rerun is pending.

## Prior 0.4.2 packaging update

START_WINDOWS.cmd now performs setup, tests and launch. The old setup_windows.cmd,
test_windows.cmd and launch_windows.cmd were removed at Bob’s request. The build
script remains for developers. The user has now verified setup and failure-stop behavior on Windows, as described above. Python
functionality is unchanged from the last 129-test run; see M4_1_TEST_RESULTS.txt.

## Prior 0.4.1 update

Read docs/M4_1_WINDOWS_GUIDE.md and docs/M4_1_IMPLEMENTATION_LOG.md first.
129 tests passed at that milestone; M4_1_TEST_RESULTS.txt is historical. The 124-test result below is
historical 0.4.0 evidence. Audio Studio now contains numbered steps and embedded
horizontal playback; there is no separate Listen & Sync tab. Creating a draft
stays in Audio Studio. The checkbox onset model permits candidate exclusions,
invalidates stale drafts and records excluded times. Optional settings are clearly
labeled. An external pre-separated stem can drive analysis while the original mix
remains the playback source. No automatic instrument separation or tab search/import
was built; research/next steps are in INSTRUMENT_AND_TAB_ROADMAP.md. Do not claim
all detected attacks are guitar notes, or that a tab MIDI is a GH3 game-chart MIDI.

## Actual handoff status and environment

Bob reports that he attempted the initial Claude handoff. Claude reported Git,
NumPy, SciPy and pytest available, but no PySide6, SoundFile or Mido and package
installation blocked. No Claude code changes or test results have been received.
Do not claim Claude reproduced the complete suite. Do not assume a new chat or
network setting will enable installs; inspect the actual next environment.

Run `python tools/check_environment.py` first. Full environment setup is in
START_WINDOWS.cmd / requirements-dev.txt. Python 3.11 x64 is the project baseline,
not Python 3.11.0 specifically. Bob already has 3.11, 3.13 and 3.15 installed.
The launcher setup chooses `py -3.11`; do not uninstall newer interpreters.

If installs are blocked, `python -m pytest tests/test_minimal.py -q` runs three
pure-Python/pytest checks (chart read/write, four-fret conversion and marker gate).
It does NOT verify MIDI, NumPy/SciPy audio analysis, PySide6 GUI, playback, Windows,
TheGHOST or Dolphin. Record exact executed checks, skipped/blocked checks and errors.
Do not silently replace dependencies with stubs and report the whole suite passed.

## Rules

Medium must contain G/R/Y/B only: chart lanes 0–3 and MIDI PART GUITAR pitches
72–75, never playable Orange 76. Preserve authored timing/tempo/sustains except
explicit, reviewed edits. Originals never overwritten. No random density inflation.
No false claims of Windows compilation, listening accuracy or game compatibility.
Use one active checkout/owner. Keep Git history, tests, logs and this handoff current.
No automatic quota monitoring is available; checkpoint at milestones or before limits.

## Current functionality

Read README.md, docs/M4_WINDOWS_GUIDE.md, docs/M4_IMPLEMENTATION_LOG.md,
docs/COMPATIBILITY.md, docs/AUDIO_ANALYSIS.md and docs/PROJECT_REQUIREMENTS.md.

- Expert/Hard to four-fret Medium with paired .chart/MIDI read-back validation.
- Local pattern extraction, style/category browsing, ratings and seeded variations.
- Corpus learning accepts known tap/forced/solo metadata and overlapping sustains
  without altering inputs; unknown/open modifiers still exclude affected tracks.
- Audio-only full-mix onset drafts; no authored chart/corpus required. Drafts include
  a working Expert seed for further variations. No guitar isolation/pitch guarantee.
- Review GH3 cleanup lists exact marker/open-event removals and optional sustain
  normalization across all retained difficulties. Apply acts on a copy; restore works.
- Qt audio playback with scrolling note preview, seek/volume/play/pause/stop.
- Preview signed timing shift, apply to output only, undo/redo; tempo/meter unchanged.
- Natural HOPO candidate highlighting is visualization only. No forced/tap synthesis.

Important code: editing.py, cleanup_gui.py, playback.py, audio_gui.py, gui.py,
patterns.py, variations.py, converter.py, service.py, validation.py.
Main-thread queued worker callbacks and deterministic Qt cleanup are essential.
Avoid direct worker-thread Python callbacks that mutate widgets.

## Evidence

124 automated tests passed on Linux CPython 3.11.18 / PySide6 6.8.3. See M4_TEST_RESULTS.
3 dependency-light checks passed. WAV backend loaded 9000 ms, advanced the media
clock, paused and sought to 2500 ms. Independent probe decoded 8192 PCM frames.
No audio output device existed: audible output and latency remain untested.
An extra QAudioBufferOutput test probe exposed a stop/seek hang; that probe is not
used in production. Repeated production-path testing also exposed an intermittent
shutdown timeout; all media notifications now use explicit queued GUI-thread slots.
A further full-suite run still caught native FFmpeg stop/seek contention. Stop
now pauses and rewinds; close pauses and lets deferred QObject deletion release
the backend, avoiding synchronous stop(). Do not revert these safeguards.
Final playback regression tests use the real production player;
see M4_GUI_STRESS_RESULTS.txt for repeated fresh-process runs.

Bob's notes(1).chart = †elepa†hy [chartgen]; 200 pattern windows, 1662 cleanup changes,
902 converted Medium gems. notes(2).chart = Steve Vai Tender Surrender; 228 windows,
443 cleanup changes, 1455 converted Medium gems. Each passed baseline plus 3 variant
paired exports. SHA-256s unchanged. See M4_USER_CHART_RESULTS.json. Original files
are not redistributed; ask Bob for them if needed to repeat that exact test.

## Remaining work

1. Windows listening/build acceptance and actual TheGHOST/Dolphin/Wii test on one song.
2. Individual note/sustain editing with undo, looped audition, clearer per-note review.
3. Investigate a verified forced-HOPO chart profile and MIDI equivalence. TheGHOST
   FAQ supports E * legacy forcing; do not equate modern tap notes with GH3 HOPOs.
4. Guitar-focused transcription quality remains unproven; current audio drafts are
   full-mix onset heuristics and need listening/editing.
5. Review actual compiled Qt/FFmpeg dependency licenses/source availability before
   distributing a binary; source ZIP contains no Qt/FFmpeg binaries.

Return updated source ZIP, Git bundle/tag/commit, executed test evidence, exact
Windows steps, limitations and a fresh handoff. Do not erase unverified items.
