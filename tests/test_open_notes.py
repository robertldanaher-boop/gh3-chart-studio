import copy
import pytest
from gh3studio.model import Song, Note, ChartError
from gh3studio.editing import replace_open_notes, prepare_cleanup
from gh3studio.hopo import natural_states
from gh3studio.difficulty_set import complete_conversion


def test_modes_and_source_immutability():
    source=Song(tracks={'Expert':[Note(0,0),Note(144,4)]},
        modifiers={'Expert':[(48,'N 7 12'),(96,'N 7 0'),(144,'N 7 32')]})
    before=copy.deepcopy(source)
    for mode in ('smart','hopo','green'):
        result,changes=replace_open_notes(source,mode)
        assert [n.tick for n in result.tracks['Expert']]==[0,48,96,144]
        assert result.tracks['Expert'][1].length==12
        assert result.tracks['Expert'][-1]==Note(144,4)
        assert not result.modifiers['Expert']
        assert len(changes)==3
        assert source==before
        if mode=='hopo':
            assert natural_states(result,'Expert')[48]
            assert natural_states(result,'Expert')[96]
        else:
            assert result.tracks['Expert'][1].lane==0
    assert replace_open_notes(source,'remove')==(source,[])
    with pytest.raises(ChartError):
        replace_open_notes(source,'invalid')


def test_open_only_and_lower_difficulty_generation():
    source=Song(tracks={'Expert':[]},modifiers={'Expert':[(0,'N 7 0'),(48,'N 7 24')]})
    converted,_=replace_open_notes(source,'hopo')
    result,_=complete_conversion(converted,'Expert')
    for difficulty,limit in [('Easy',3),('Medium',4),('Hard',5),('Expert',5)]:
        assert [n.tick for n in result.tracks[difficulty]]==[0,48]
        assert all(n.lane<limit for n in result.tracks[difficulty])
        assert result.tracks[difficulty][-1].length==24


def test_overlap_is_reviewed_and_other_markers_retained():
    source=Song(tracks={'Medium':[Note(0,0,100)]},
        modifiers={'Medium':[(48,'N 7 12'),(48,'N 6 0')]})
    result,changes=replace_open_notes(source,'hopo')
    assert result.modifiers['Medium']==[(48,'N 6 0')]
    cleaned,review=prepare_cleanup(result,trim_sustains=True)
    assert cleaned.tracks['Medium'][0].length==48
    assert any(c['action']=='shorten sustain' for c in review['changes'])
    assert not review['remaining_errors']


def test_complete_conversion_directly_accepts_open_only_source():
    source=Song(tracks={'Expert':[]},modifiers={'Expert':[(0,'N 7 0'),(48,'N 7 24')]})
    before=copy.deepcopy(source)
    result,report=complete_conversion(source,'Expert',open_note_mode='hopo')
    assert source==before
    assert report['open_note_mode']=='hopo'
    assert sum(c['action']=='replace open note' for c in report['all_difficulty_cleanup']['changes'])==2
    for d in ('Expert','Hard','Medium','Easy'):
        assert result.tracks[d]==[Note(0,0),Note(48,1,24)]
