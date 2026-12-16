import mido
import pytest
from gh3studio.model import ChartError, Note
from gh3studio.midiio import read_midi
from gh3studio.service import load
from gh3studio.editing import replace_open_notes, prepare_cleanup


def midi_fixture(path, enhanced):
    midi=mido.MidiFile(ticks_per_beat=192)
    track=mido.MidiTrack()
    midi.tracks.append(track)
    track.append(mido.MetaMessage('track_name',name='PART GUITAR'))
    if enhanced:track.append(mido.MetaMessage('text',text='[ENHANCED_OPENS]'))
    for pitch in (59,71,83,95):
        track.append(mido.Message('note_on',note=pitch,velocity=100,time=48))
        track.append(mido.Message('note_off',note=pitch,velocity=0,time=24))
    midi.save(path)


def test_enhanced_open_import_is_explicit_and_preserves_duration(tmp_path):
    path=tmp_path/'notes.mid';midi_fixture(path,True)
    before=path.read_bytes()
    with pytest.raises(ChartError,match='Open notes'):
        read_midi(path)
    song=load(path,learning_only=True,cleanup=True)
    for i,d in enumerate(('Easy','Medium','Hard','Expert')):
        assert song.modifiers[d]==[(48+72*i,'N 7 24')]
        assert song.tracks[d]==[]
    replacement,changes=replace_open_notes(song,'hopo')
    cleaned,review=prepare_cleanup(replacement,trim_sustains=True)
    assert len(changes)==4 and not review['remaining_errors']
    for i,d in enumerate(('Easy','Medium','Hard','Expert')):
        assert cleaned.tracks[d]==[Note(48+72*i,0,24)]
    assert path.read_bytes()==before


def test_untagged_midi_open_pitches_not_guessed(tmp_path):
    path=tmp_path/'notes.mid';midi_fixture(path,False)
    with pytest.raises(ChartError,match='ENHANCED_OPENS'):
        load(path,learning_only=True,cleanup=True)
