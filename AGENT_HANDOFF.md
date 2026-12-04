# GH3 Chart Studio — HANDOFF FOR ANY CODING AGENT
Updated December 4, 2026 · v0.18.27 · review branch `fix/reviewed-sysex-odd-meter-cleanup`

## Quick start
- Repo: https://github.com/robertldanaher-boop/gh3-chart-studio
- PR: https://github.com/robertldanaher-boop/gh3-chart-studio/pull/2 (against `main`; verify merge state before assuming anything is released)
- Windows 10/11, Python 3.11 x64, PySide6. Install via unzipped Python source package and `START_WINDOWS.cmd`; do not require an Azure account. The optional Inno Setup EXE is UNSIGNED, and Chrome previously blocked a download. Do not advise bypassing that security warning.
- Review queue: `CleanerPanel.render` rebuilds the table for a new scan only; rechecks and compatibility refreshes call `CleanerPanel.update_rows([(index,row)])`, which edits those rows in place and keeps the selection, check marks and filter (v0.18.25).
- Review session (v0.18.26): `Window.collection_session` = {'hashes': shared fingerprint cache, 'discoveries': {root: (groups, folder metrics)}}, shared by `cleaner` and `adapt.bulk`. `cleaner.discover_charts` / `inspect_groups` (parallel, `scan_workers()` up to 4) / `scan_charts(groups=...)`. Tab switches call `Window.adopt_session_collection` (deferred with QTimer) which reuses the other workspace's discovery. `CleanerPanel.reinspect(..., fresh=True)` handles Prepare source/sustain changes; rows carry `manual_metadata` / `manual_audio` flags set by `recheck`. Footer `Window.footer_cancel` shows for cancellable jobs.
- Performance (v0.18.27): `cleaner.inspect_groups(processes=None)` uses a spawn ProcessPoolExecutor (`process_workers()`, pythonw.exe on Windows) for >= `PROCESS_MIN_SONGS` (12) songs, threads otherwise, falling back to threads on OSError/BrokenProcessPool/PicklingError (`scan_metrics['process_fallback']`). Worker functions `_inspect_group_in_process` must stay top-level and picklable; keep `run_app.py` / `__main__.py` imports inside the `__main__` guard. `export_cleaned(workers=export_workers(), keep_original_audio=True)` runs `_export_one` per song in threads after assigning folder names in order (`export_folder_path(reserved=...)`). `keep_original_audio` turns off tag reconciliation so Ogg Vorbis without padding is copied byte-for-byte.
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

## Remaining work and quality gates
- v0.18.24 Windows CI https://github.com/robertldanaher-boop/gh3-chart-studio/actions/runs/47426662301 passed (437 tests) and produced `GH3ChartStudio-Python-0.18.24`. v0.18.25 passed Windows CI run 47427988450 (439 tests). v0.18.26 passed Windows CI run 47430187536 (446 tests). v0.18.27 passed Windows CI run 47435559973 (453 tests) after one fix (inspect_chart's keep_original_audio default now matches export: True). Link only a `GH3ChartStudio-Python-0.18.27` artifact from a successful run of the branch head. Check the **new** Windows CI status before claiming success.
- Keep CI passing. Prefer correcting actual issues rather than muting assertions. Check each newly generated artifact before linking. User requires a **direct and verified Python ZIP artifact link for every new version**, not only a link to a run or an unverified installer.
- Increment the version in `gh3studio/__init__.py`, `pyproject.toml`, `README.md`, `CHANGELOG.md`, `HANDOFF_LATEST.md` on each new version.
- Retain clean separation between experimental modules/tools and everyday Prepare/Clean workflows. Avoid redundant screens and controls. Respect 1024×700 layouts, large-text accessibility, nested song discovery, and no Orange on Medium. Preserve valid source tempo/timing/chords/sustains as much as possible; verify changes via automated tests and real game.
- Always update this handoff when making material changes. Do NOT report an unsigned installer as signed; do not promise future builds without verifying CI artifacts.

