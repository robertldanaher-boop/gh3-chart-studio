"""Keep exported song folders lean: only what Guitar Hero III (via TheGHOST) uses.

Bob plays guitar only on GH3 Wii: no drums, microphone, keys or 6-fret. Charts
already contain only the four guitar difficulties (other instrument sections are
never written). This module also trims:

* [Events]: keeps TheGHOST-readable "section ..." and "end" markers,
  normalizes section_*/bracketed markers, drops prc_* and other unsupported
  lyrics, vocal phrase, crowd/lighting/venue cues;
* chart [Song] header: song identity, Offset, Resolution, preview times and
  MusicStream only (drops other instrument streams, Player2, Difficulty, ...);
* song.ini: identity, length, delay and preview times only;
  Clone Hero-specific HOPO/difficulty controls are input-only and dropped.

Audio is untouched: song.ogg stays the complete song (drums and vocals are part of
the music even when nobody plays them). Everything removed is listed in
validation.json under gh3_lean.
"""
from collections import Counter

from .model import ChartError
from .validation import validate
from .hopo import is_flip

from .song_identity import FIELDS

CHART_SONG_KEYS = set(FIELDS) | {'Offset', 'Resolution', 'PreviewStart', 'PreviewEnd', 'MusicStream'}
INI_KEYS = set(FIELDS.values()) | {
    # TheGHOST uses FOF song identity/delay. Clone Hero gameplay knobs do
    # not control Wii gameplay and should not be propagated to this profile.
    'song_length', 'delay', 'preview_start_time', 'preview_end_time'}


def _canonical_event(text):
    """TheGHOST Chart.ParseEventsHeader only reads 'section ...' and 'end'.

    Clone Hero also uses 'section_foo', while some older charts include square
    brackets in event values. Normalize these to the legacy spelling. Do not
    pass through modern lighting/lyric/practice event types that TheGHOST ignores.
    """
    value = str(text).strip()
    if value.startswith('[') and value.endswith(']'):
        value = value[1:-1].strip()
    if value.casefold() == 'end':
        return 'end'
    if value.casefold().startswith('section_'):
        value = 'section ' + value[len('section_'):]
    if not value.casefold().startswith('section '):
        return None
    section = value[len('section '):].strip().replace('"', "'")
    return 'section ' + section if section else None


def _event_kind(text):
    value = str(text).strip().strip('[]').strip().lower()
    return value.split(' ', 1)[0].split('_', 1)[0] or 'empty'


def lean_events(events):
    kept, removed = [], Counter()
    for tick, text in events:
        event = _canonical_event(text)
        if event is not None:
            kept.append((tick, event))
        else:
            removed[_event_kind(text)] += 1
    return kept, dict(sorted(removed.items()))


def lean_chart_metadata(metadata):
    kept = {k: v for k, v in metadata.items() if k in CHART_SONG_KEYS}
    return kept, sorted(k for k in metadata if k not in CHART_SONG_KEYS)


def lean_ini(values):
    kept = {k: v for k, v in values.items() if k.lower() in INI_KEYS}
    return kept, sorted(k for k in values if k.lower() not in INI_KEYS)


def omitted_sections(warnings):
    prefix = 'Other instrument/section omitted from export: '
    return sorted({w[len(prefix):] for w in warnings if w.startswith(prefix)})


WII_NOTE_GEM_LIMIT = 3500
HIGH_NOTE_COUNT_SUFFIX = ' - High Note Count Tests'


def over_limit_gems(song):
    return {d:len(notes) for d,notes in song.tracks.items() if len(notes)>WII_NOTE_GEM_LIMIT}


def high_note_count_root(destination):
    from pathlib import Path
    path=Path(destination).resolve()
    if not path.name:
        raise ChartError('Choose a named export folder for separate high-note-count testing')
    return path.with_name(path.name+HIGH_NOTE_COUNT_SUFFIX)


def is_high_note_count_destination(destination):
    from pathlib import Path
    return any(part.casefold().endswith(HIGH_NOTE_COUNT_SUFFIX.casefold()) for part in Path(destination).resolve().parts)


def single_high_note_count_destination(destination):
    from pathlib import Path
    path=Path(destination).resolve()
    if is_high_note_count_destination(path):
        return path
    if not path.parent.name:
        return high_note_count_root(path)
    return high_note_count_root(path.parent)/path.name


def audit_gh3_chart(song, *, experimental_meter=False, experimental_note_count=False):
    """Conservative pre-export gate derived from TheGHOST v0.47 Chart.cs.

    This is a *structural* validation, not a guarantee that an ISO or song will
    load in GH3 Wii. Use only after reviewed cleanup and event normalization.
    Do not auto-thin overly dense tracks: report them for separate review.
    """
    errors=list(validate(song)['errors']); warnings=[]
    if song.anchors:
        errors.append('Unresolved tempo anchors cannot be exported for TheGHOST')
    if any(d != 4 for _,_,d in song.signatures):
        (warnings if experimental_meter else errors).append('Non-/4 signature: TheGHOST interpretation and Wii gameplay are unverified; experimental A/B export only')
    allowed=('Easy','Medium','Hard','Expert')
    for diff,notes in song.tracks.items():
        if diff not in allowed:
            errors.append(f'Unsupported guitar difficulty: {diff}')
            continue
        if diff=='Medium' and any(n.lane>=4 for n in notes):
            errors.append('ORANGE IS PROHIBITED IN MEDIUM')
        if diff=='Easy' and any(n.lane>=3 for n in notes):
            warnings.append('Easy uses more than three frets; review against the intended GH3 difficulty profile')
        # Nanook's FAQ reports in-song freezes beyond ~3500 notes. Count gems
        # conservatively; a multiple-fret chord contains multiple gems.
        count=len(notes)
        if count>WII_NOTE_GEM_LIMIT:
            message=f'{diff} contains {count} fret gems: TheGHOST FAQ reports GH3 Wii freezes above approximately 3500; individual gameplay testing required'
            (warnings if experimental_note_count else errors).append(message)
        elif count>3000:
            warnings.append(f'{diff} contains {count} fret gems and approaches the reported GH3 Wii freeze threshold')
        ticks={n.tick for n in notes}
        for tick,marker in song.modifiers.get(diff,[]):
            if not is_flip(marker):
                errors.append(f'{diff} contains unsupported gameplay marker {marker!r} at tick {tick}')
            elif tick not in ticks:
                errors.append(f'{diff} HOPO flip at tick {tick} has no playable note')
    for diff,markers in song.modifiers.items():
        if diff not in allowed and markers:
            errors.append(f'Unsupported gameplay marker difficulty: {diff}')
    for tick,event in song.events:
        if _canonical_event(event)!=event:
            errors.append(f'Unsupported or noncanonical GH3 global event at tick {tick}: {event!r}')
    if not any(song.tracks.values()):
        errors.append('No playable guitar notes to export')
    return {'errors':sorted(set(errors)), 'warnings':sorted(set(warnings)),
            'note_gems_by_difficulty':{d:len(ns) for d,ns in song.tracks.items()},
            'over_limit_note_gems':over_limit_gems(song),
            'experimental_note_count':bool(experimental_note_count),
            'midi_output_required':False,
            'profile':'TheGHOST Wii GH3 v0.47: .chart import, Ogg full mix, minimal song.ini',
            'runtime_verified':False}
