"""Explicitly reviewed, deterministic Wii note-density test conversion.

This is intentionally *not* a default cleanup. Entire co-timed chords are
kept or removed together, without moving any authored ticks or lengths.
"""
from collections import defaultdict


def reduce_dense_difficulties(song, max_gems=3400):
    """Reduce only over-3500-gem difficulties to at most max_gems.

    Retain original timing/tempo and preferentially retain chord, sustain,
    phrase and first/last onsets. Notes removed are disclosed for review.
    """
    changes=[]
    for difficulty,notes in song.tracks.items():
        before=len(notes)
        if before<=3500:continue
        groups=defaultdict(list)
        for note in notes:groups[note.tick].append(note)
        ticks=sorted(groups)
        if not ticks:continue
        phrase_spans=[(p.tick,p.tick+p.length) for p in song.phrases.get(difficulty,[]) if p.kind==2]
        # Spacing bonus distributes selected events across the song rather than
        # simply truncating the end or repeatedly stripping a particular lane.
        span=max(1,ticks[-1]-ticks[0])
        candidates=[]
        for i,tick in enumerate(ticks):
            chord=groups[tick]
            is_phrase=any(a<=tick<=b for a,b in phrase_spans)
            sustain=max((n.length for n in chord),default=0)
            # Score prioritizes preserving musical accents while rewarding
            # onsets spread throughout the original timeline.
            score=(10000 if i in (0,len(ticks)-1) else 0)
            score+=(200 if is_phrase else 0)+(80 if sustain else 0)
            score+=min(90,20*(len(chord)-1))
            score+=((i*2654435761)%997)/1000
            candidates.append((score,tick,len(chord)))
        # Keep temporal coverage: anchor near-equally spaced onsets, then fill
        # with musically useful events without splitting multi-fret chords.
        keep=set()
        used=0
        baseline=min(len(ticks),max(1,max_gems//5))
        for j in range(baseline):
            ix=round(j*(len(ticks)-1)/max(1,baseline-1))
            tick=ticks[ix]
            size=len(groups[tick])
            if tick not in keep and used+size<=max_gems:
                keep.add(tick);used+=size
        for score,tick,size in sorted(candidates,key=lambda c:(-c[0],c[1])):
            if tick not in keep and used+size<=max_gems:
                keep.add(tick);used+=size
        selected=[n for n in notes if n.tick in keep]
        song.tracks[difficulty]=selected
        prior_modifiers=song.modifiers.get(difficulty,[])
        song.modifiers[difficulty]=[(tick,marker) for tick,marker in prior_modifiers if tick in keep]
        changes.append({'action':'reduce high-density GH3 Wii track','difficulty':difficulty,
                        'from_gems':before,'to_gems':len(selected),
                        'removed_gems':before-len(selected),
                        'removed_forced_markers':len(prior_modifiers)-len(song.modifiers[difficulty]),
                        'strategy':'keep whole chords, selected sustains and Star Power onsets; spread retained events across timeline; no tick or tempo shifts',
                        'review':'Gameplay density and phrasing change; test in TheGHOST and Dolphin'})
    return changes
