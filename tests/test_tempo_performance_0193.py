from fractions import Fraction
from time import perf_counter
from gh3studio.model import Song, Note
from gh3studio.hopo import natural_states, events


def legacy_seconds(song,tick):
    result=Fraction(0)
    for i,(start,tempo) in enumerate(song.tempos):
        if start>=tick: break
        end=min(tick,song.tempos[i+1][0]) if i+1<len(song.tempos) else tick
        result+=(end-start)*tempo/song.resolution/1000000
    return float(result)


def legacy_hopo(song, measure=2.95):
    previous=None;result={}
    for tick,notes in events(song,'Expert'):
        beat=tick//song.resolution
        now=int(legacy_seconds(song,tick)*1000)
        period=int(legacy_seconds(song,(beat+1)*song.resolution)*1000)-int(legacy_seconds(song,beat*song.resolution)*1000)
        numerator=4
        for t,n,_ in song.signatures:
            if int(legacy_seconds(song,t)*1000)<now: numerator=n
        lanes={n.lane for n in notes}
        result[tick]=bool(previous and len(notes)==1 and lanes.isdisjoint(previous[1]) and int(now-period*(4/numerator)/measure)<=previous[0])
        previous=(now,lanes)
    return result


def test_tempo_parity_and_mutation():
    s=Song(tempos=[(0,Fraction(500000)),(96,Fraction(1000001,3)),(96,Fraction(600000)),(201,Fraction(400000))],signatures=[(0,4,4),(96,6,8),(201,3,4)])
    s.tracks['Expert']=[Note(i*13,i%5) for i in range(80)]+[Note(39,4)]
    for tick in range(-2,1000): assert s.seconds(tick)==legacy_seconds(s,tick)
    assert natural_states(s,'Expert')==legacy_hopo(s)
    s.tempos[0]=(0,Fraction(900000)); assert s.seconds(100)==legacy_seconds(s,100)
    s.resolution=480; assert s.seconds(300)==legacy_seconds(s,300)
    s.tempos.reverse(); assert s.seconds(300)==legacy_seconds(s,300)


def test_large_hopo_regression():
    s=Song(tempos=[(i*192,Fraction(400000+i*131)) for i in range(1000)])
    s.tracks['Expert']=[Note(i*48,i%5) for i in range(5000)]
    s.signatures=[(i*192,3+i%7,4) for i in range(150)]
    t=perf_counter(); result=natural_states(s,'Expert'); elapsed=perf_counter()-t
    assert len(result)==5000
    assert elapsed<3, f'HOPO calculation took {elapsed:.3f}s'


def test_randomized_hopo_parity():
    import random
    rng=random.Random(194)
    for index in range(60):
        s=Song(resolution=(96,192,480)[index%3])
        s.tempos=[(0,Fraction(500000))]+[(i*79,Fraction(rng.randrange(100000,900000),3)) for i in range(1,20)]
        s.signatures=[(i*99,rng.randrange(2,13),rng.choice((4,8,16))) for i in range(8)]
        if index%3==0:rng.shuffle(s.signatures)
        if index%7==0:rng.shuffle(s.tempos)
        s.tracks['Expert']=[Note(i*23,rng.randrange(5)) for i in range(75)]+[Note(99,1),Note(99,2)]
        for measure in (2.5,2.95,3.2):
            assert natural_states(s,'Expert',measure)==legacy_hopo(s,measure)
