# GH3 Wii / TheGHOST import acceptance checklist

This is the **only target profile** for Clean songs and Prepare my songs. GH3 Chart Studio makes TheGHOST-compatible interchange files, not an ISO and not Wii-native PAK/WAD files. Only an actual TheGHOST import plus Dolphin/Wii playtest can prove game compatibility.

## Source vs. output

- **Source accepted:** `notes.chart` or `notes.mid`; for MIDI-only sources the importer must remain enabled.
- **Song-folder output:** `notes.chart`, `song.ogg` (full stereo/mono mix), `song.ini`, `validation.json`, `IMPORT_README.txt`. Do not produce `notes.mid`; replace stale output MIDI on re-export. Do not delete original input MIDI.
- A standalone advanced `export_bundle` contains `notes.chart` plus metadata/reports but **no audio**; it is not itself a complete ready-to-import song folder.
- Check `validation.json` for `gh3_audit` and `runtime_verified: false`. Never call it Dolphin-verified merely because CI passed.

## Chart compatibility (automated)

- Sections: only `[Song]`, `[SyncTrack]`, `[Events]`, `[EasySingle]`, `[MediumSingle]`, `[HardSingle]`, `[ExpertSingle]`; remove other instruments/modern variants.
- Medium playable lanes **0–3 only** (Green, Red, Yellow, Blue). **No Orange / lane 4**; do not infer from the name, parse the actual output.
- Exported phrases: only Star Power `S 2` and legacy Face-Off `S 0`/`S 1` where valid. No battle-power or modern tap-note claims.
- In track events, only genuine playable notes and TheGHOST-compatible HOPO flip markers `N 5 0` / `E *` on existing note ticks. Remove or explicitly translate source open notes (`N 7`), modern tap markers (`N 6`) and incompatible gameplay markers. Review the resulting HOPOs; tap-style passages are not true no-strum taps in GH3.
- [Events] only `section ...` and `end`. Bracketed or underscore forms are normalized; `prc_`, lyrics, venue, lighting and other unsupported events are omitted.
- Check sustain/chord overlaps on **every included difficulty**, not just Medium. All repaired durations must be listed in the cleanup report.
- TheGHOST's .chart reader treats meters as **n/4**. Exact rewrites (e.g. 6/8 to 3/4) are reviewable. Unrepresentable odd meters (7/8, 3/8, 15/16) can be explicitly converted to 4/4 as a compatibility compromise, retaining note ticks/BPM but changing measure grouping and possible HOPO/Star Power behavior.
- MIDI guitar SysEx is input-only. Discarding it is **opt-in** because it may contain information for tap/forced-note effects. Do not quietly strip it and claim the authored gameplay is preserved.
- TheGHOST FAQ warns that GH3/GHA can freeze for songs exceeding approximately **3,500 notes**. Current export blocks >3,500 fret gems per difficulty, warns >3,000; this is a conservative safeguard, not a proven universal technical limit. No automatic removal of dense notes without review.
- Reopen the written `notes.chart` and verify actual note and tempo positions. `TheGHOST` itself may transform sustains, HOPOs, and phrases during import.

## Audio (automated checks, then listening)

- Make sure `song.ogg` is the complete song, not only backing or one isolated instrument. Audio stem mixing must not double-count a shared recording.
- Verify Ogg Vorbis file decodes, channels/rate/frames and length match expectations. If repaired audio changes format, compare timing with matching output chart.
- Use zero delay for the normalized export; do not re-apply original `song.ini` delay to that same export in TheGHOST. Manually verify onset alignment, especially following tempo changes.

## TheGHOST and Dolphin manual acceptance (cannot be done by GitHub CI)

1. Prepare **one** clean song on a copy of a fresh prepared GH3 Wii ISO. Load the folder in TheGHOST; use `notes.chart` for guitar notes and `song.ogg` as the full-mix audio. Do not use a separate generated MIDI file.
2. Set TheGHOST HOPO measure **2.95** when validating charts with `N 5` flips; confirm project defaults don't force Star Power off if you expect Star Power. Keep other note-export settings consistent between songs.
3. Confirm TheGHOST's imported note counts, Star Power and HOPO behavior; remember missing face-off/battle events are different from a chart that will not play.
4. Play in Dolphin: confirm setlist preview, load screen, song start, beat sync at beginning/middle/end, only four Medium fret colors, HOPO/chord/sustain/whammy behavior, Star Power, and no freeze through the final note.
5. Test the two-player Pro Face-Off use case separately; also test restart, next song, and reloading a saved career or setlist if used.
6. Record the exact TheGHOST slot, project settings, output folder, game result, and any audio/PAK/WAD replacement failure. ISO allocation and setlist corruption are different from chart-format failures.
7. Keep a known-good ISO and a snapshot of the offline Win7 VM. Do not assume a CI-green release validates all 35 user-supplied songs.

## December 3 Facelift Pack 1 regression targets

Last `cleanup.log`: **27 exported / 0 failed / 8 skipped**.

- Four skipped MIDI: Attack Attack! — Stick Stickly; Machine Head — Aesthetics of Hate; Nothing More — Fat Kid; The Edgar Winter Group — Frankenstein. Review guitar SysEx opt-in and check musical/playback effects.
- Four skipped odd-meter charts: Between the Buried and Me — Selkies; Metallica — Dyers Eve; Metallica — Trapped Under Ice; Ted Nugent Guitar Battle. Review 4/4 fallback and test actual note timing/HOPOs.
- Retest one previous Ogg problem such as Slash Guitar Battle and one earlier MIDI data-byte problem. Those fixes are not validated on the user's original source bytes in this repository.

**Definition of success:** The chart exports with zero unsupported events, imports in TheGHOST, plays accurately in Dolphin through completion, and contains no Orange Medium fret. GitHub CI is a prerequisite, not a substitute.
