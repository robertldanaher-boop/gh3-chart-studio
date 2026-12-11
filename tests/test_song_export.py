import copy
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
from gh3studio.model import Song,Note,ChartError
from gh3studio.editing import remove_orange_to_medium,prepare_cleanup
from gh3studio.song_export import prepare_medium,export_song_folder
from gh3studio.chartio import read_chart,write_chart

@pytest.mark.parametrize('difficulty',['Expert','Hard','Medium','Easy'])
def test_displayed_difficulty_exact_copy(difficulty):
    song=Song(tracks={d:[Note(i*192,0,300),Note(i*192,4,300),Note(i*192+96,0)] for i,d in enumerate(('Expert','Hard','Medium','Easy'))},modifiers={difficulty:[(0,'N 6 0')]})
    original=copy.deepcopy(song)
    output,report=remove_orange_to_medium(song,difficulty,strict=False)
    assert output.tracks['Medium']==[n for n in song.tracks[difficulty] if n.lane!=4]
    assert song==original and report['retained_notes_exact']
    for d in ('Expert','Hard','Easy'):assert output.tracks[d]==song.tracks[d]
    assert output.modifiers['Medium']==song.modifiers[difficulty]
    assert report['compatibility_errors']


def test_song_folder_and_medium_only_review(tmp_path):
    song=Song(metadata={'Name':'A song','Artist':'An artist'},tracks={'Expert':[Note(0,0,300),Note(0,4,300),Note(96,0)],'Hard':[Note(0,3,500)],'Medium':[Note(0,2)]},modifiers={'Expert':[(0,'N 6 0'),(100,'N 7 40')],'Hard':[(0,'N 5 0')]})
    output,report=remove_orange_to_medium(song,'Expert',strict=False)
    _,review=prepare_medium(output)
    assert review['remaining_errors'] and not review['changes']
    prepared,review=prepare_medium(output,True,True)
    assert not review['remaining_errors'] and review['changes']
    assert prepared.tracks['Expert']==song.tracks['Expert']
    assert prepared.modifiers['Expert']==song.modifiers['Expert']
    assert prepared.tracks['Hard']==song.tracks['Hard']
    audio=tmp_path/'mix.wav';sf.write(audio,np.zeros((4410,2)),44100)
    dest=tmp_path/'song'
    # An otherwise valid Medium does not make the rest of the song safe for
    # GH3: this source still has an open-note marker, a tap marker and a
    # same-lane Expert sustain overlap. Require full cleanup instead of
    # publishing a deceptively 'ready' folder.
    with pytest.raises(ChartError,match='GH3 Wii compatibility review'):
        export_song_folder(prepared,dict(report,medium_export_cleanup=review),dest,audio)
    assert not dest.exists()
    cleaned,full_review=prepare_cleanup(prepared,strip_markers=True,trim_sustains=True)
    assert not full_review['remaining_errors'],full_review
    details=export_song_folder(cleaned,dict(report,all_difficulty_cleanup=full_review),dest,audio,clean_all=True)
    assert {'notes.chart','song.ogg','song.ini','validation.json','IMPORT_README.txt'}=={p.name for p in dest.iterdir()}
    reopened=read_chart(dest/'notes.chart')
    assert reopened.tracks==cleaned.tracks
    for diff in cleaned.tracks:assert reopened.modifiers.get(diff,[])==cleaned.modifiers.get(diff,[])
    assert sf.info(dest/'song.ogg').frames==4410
    assert details['folder_checks']['medium_orange_gems']==0
    assert not details['gh3_audit']['errors']
    assert 'name = A song' in (dest/'song.ini').read_text()
    with pytest.raises(ChartError,match='already exists'):
        export_song_folder(cleaned,report,dest,audio,clean_all=True)


def test_failed_audio_export_rolls_back(tmp_path):
    song=Song(tracks={'Medium':[Note(0,0)]});audio=tmp_path/'bad.wav';audio.write_bytes(b'invalid')
    with pytest.raises(Exception):export_song_folder(song,{},tmp_path/'out',audio)
    assert not (tmp_path/'out').exists() and not list(tmp_path.glob('.gh3-song-*'))


def test_offset_blocks_folder_export():
    song=Song(metadata={'SongIniDelay':'25'},tracks={'Medium':[Note(0,0)]})
    assert 'delay' in prepare_medium(song)[1]['remaining_errors'][0]
