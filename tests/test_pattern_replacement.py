from copy import deepcopy
from gh3studio.model import Song,Note
from gh3studio.difficulty_set import complete_conversion
from gh3studio.editing import nearest_fret_track


def test_repeated_orange_and_open_patterns_preserve_onsets():
    source=Song(tracks={'Expert':[Note(0,0),Note(48,4),Note(96,4),Note(144,4,24),Note(192,2)]},
        modifiers={'Expert':[(240,'N 7 0'),(288,'N 7 0'),(336,'N 7 24')]})
    before=deepcopy(source)
    result,report=complete_conversion(source,'Expert',open_note_mode='pattern')
    assert source==before
    assert [n.lane for n in result.tracks['Medium']]==[0,3,3,3,2,3,3,3]
    assert [n.lane for n in result.tracks['Easy']]==[0,2,2,2,2,2,2,2]
    assert [n.tick for n in result.tracks['Medium']]==list(range(0,384,48))
    assert result.tracks['Medium'][3].length==24
    assert result.tracks['Medium'][-1].length==24
    assert report['replaced_orange_gems']==3
    assert result.tracks['Expert'][:5]==source.tracks['Expert']


def test_same_lane_chord_collision_is_reviewed():
    result,changes=nearest_fret_track([Note(0,3,12),Note(0,4,24),Note(48,4)],4)
    assert result==[Note(0,3,24),Note(48,3)]
    assert changes[0]['merged'] and changes[0]['previous_length']==12
