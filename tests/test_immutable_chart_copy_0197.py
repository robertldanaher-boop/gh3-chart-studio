"""Immutable note sharing must not share mutable song containers."""
import copy
import pickle
from fractions import Fraction
from gh3studio.model import Song, Note, Phrase
from gh3studio.scan_checkpoints import _encode, _decode


def test_immutable_values_shared_mutable_containers_independent():
    note=Note(96,2,48)
    phrase=Phrase(0,2,192)
    source=Song(metadata={'Name':'Original'},tracks={'Expert':[note]},
                phrases={'Expert':[phrase]},modifiers={'Expert':[(96,'N 5 0')]},
                warnings=['original'],ini_metadata={'delay':'0'},anchors=[(0,0)])
    a=copy.deepcopy(source)
    b=copy.deepcopy(source)
    assert a==b==source
    assert a.tracks['Expert'][0] is b.tracks['Expert'][0] is note
    assert a.phrases['Expert'][0] is b.phrases['Expert'][0] is phrase
    a.tracks['Expert'][0]=Note(96,1)
    a.phrases['Expert'].clear()
    a.metadata['Name']='Edited'
    a.tempos[0]=(0,Fraction(300000))
    a.signatures.append((192,3,4))
    a.events.append((0,'section Test'))
    a.modifiers['Expert'].clear()
    a.warnings.clear()
    a.ini_metadata['delay']='100'
    a.anchors.clear()
    assert b==source
    assert b.tracks['Expert']==[note]
    assert b.phrases['Expert']==[phrase]


def test_large_chart_copies_reuse_all_immutable_values():
    source=Song(tracks={'Expert':[Note(i*48,i%5) for i in range(12000)]},
                phrases={'Expert':[Phrase(i*192,2,96) for i in range(3000)]})
    copies=[copy.deepcopy(source) for _ in range(4)]
    for song in copies:
        assert song.tracks is not source.tracks
        assert song.tracks['Expert'] is not source.tracks['Expert']
        assert all(a is b for a,b in zip(song.tracks['Expert'],source.tracks['Expert']))
        assert all(a is b for a,b in zip(song.phrases['Expert'],source.phrases['Expert']))


def test_value_objects_remain_serializable():
    song=Song(tracks={'Expert':[Note(0,1,48)]},phrases={'Expert':[Phrase(0,2,192)]})
    assert pickle.loads(pickle.dumps(song))==song
    assert _decode(_encode(song))==song
