import random
import time
from gh3studio.model import Note, Song
from gh3studio.sustain_index import SustainIndex
from gh3studio.difficulty_set import limited_track, complete_conversion


def test_index_matches_legacy_collision_and_replacement():
    for seed in range(100):
        rng=random.Random(seed)
        notes=[Note(t,l,rng.randrange(0,300)) for t in range(0,1000,40) for l in range(4) if rng.random()<.5]
        rng.shuffle(notes)
        index=SustainIndex(notes)
        for tick in sorted(rng.randrange(0,1000,20) for _ in range(70)):
            actual=index.advance(tick)
            expected={n.lane:n for n in notes if n.tick==tick}
            assert actual==expected
            for lane in range(4):
                end=tick+max(rng.randrange(300),expected.get(lane,Note(0,0)).length)
                conflict=any(n.lane==lane and n.tick!=tick and (n.tick<tick<n.tick+n.length or tick<n.tick<end) for n in notes)
                assert index.conflicts(lane,end)==conflict
            lane=rng.randrange(4); prev=expected.get(lane)
            n=Note(tick,lane,max(rng.randrange(300),prev.length if prev else 0))
            if prev is not None: notes.remove(prev)
            notes.append(n); index.replace(prev,n)
        assert index.notes()==sorted(notes)


def test_large_difficulty_conversion():
    song=Song(tracks={'Expert':[Note(i*192,i%5,96) for i in range(12000)]})
    start=time.perf_counter(); result,report=complete_conversion(song,'Expert'); elapsed=time.perf_counter()-start
    print(f'12000-gem conversion: {elapsed:.3f}s')
    assert elapsed<8
    assert len(result.tracks['Easy'])==len(result.tracks['Medium'])==12000
    assert max(n.lane for n in result.tracks['Easy'])==2
    assert max(n.lane for n in result.tracks['Medium'])==3
    assert result.tracks['Expert']==song.tracks['Expert']


def test_latest_session_export(tmp_path):
    from gh3studio.scan_diagnostics import ScanDiagnostics, latest_session_bytes
    path=tmp_path/'scan.log'; path.write_bytes(b'historical log\n')
    with ScanDiagnostics(path) as first:
        first.log('old scan')
    with ScanDiagnostics(path) as second:
        second.log('new scan')
    data=latest_session_bytes(path)
    assert b'new scan' in data and b'old scan' not in data
    assert second.session_id.encode() in data and first.session_id.encode() not in data


def test_phrase_diagnostic():
    from gh3studio.model import Phrase
    from gh3studio.validation import validate
    song=Song(tracks={'Expert':[Note(0,0)]},phrases={'Expert':[Phrase(42,2,0)]})
    assert any('kind=2, tick=42, length=0' in e for e in validate(song)['errors'])
