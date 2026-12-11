"""Source snapshots must never leak converted notes or bypass source invalidation."""
from gh3studio import cleaner
from gh3studio.chartio import read_chart,write_chart
from gh3studio.model import Note
from test_cleaner import fixture


def test_reuse_source_for_both_workspaces_without_file_reads(tmp_path,monkeypatch):
    path=fixture(tmp_path/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'},
                 tracks={'Expert':[Note(0,0),Note(96,4),Note(192,2)],
                         'Hard':[Note(0,1)],'Medium':[Note(0,3)]})
    clean=cleaner.inspect_chart(path,capture_source=True)
    expected=cleaner.inspect_chart(path,medium_source='Expert')
    snapshot=clean['source_snapshot']
    original=list(snapshot['song'].tracks['Medium'])
    def unexpected(*a,**k):raise AssertionError('source was reopened')
    monkeypatch.setattr(cleaner,'load',unexpected)
    monkeypatch.setattr(cleaner.sf,'SoundFile',unexpected)
    monkeypatch.setattr(cleaner,'fingerprint',unexpected)
    prepared=cleaner.inspect_chart(path,medium_source='Expert',source_snapshot=snapshot,capture_source=True)
    assert prepared['source_reused'] and prepared['song'] is not None
    for key in ('errors','warnings','changes','metadata','hashes','song'):
        assert prepared[key]==expected[key]
    assert snapshot['song'].tracks['Medium']==original
    again=cleaner.inspect_chart(path,source_snapshot=snapshot,capture_source=True)
    assert again['song']==clean['song'] and again['source_reused']


def test_snapshot_invalidates_changed_chart_and_added_ini(tmp_path):
    path=fixture(tmp_path/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    first=cleaner.inspect_chart(path,capture_source=True)
    song=read_chart(path);song.tracks['Expert'].append(Note(1000,2));write_chart(song,path)
    updated=cleaner.inspect_chart(path,source_snapshot=first['source_snapshot'],capture_source=True)
    assert not updated.get('source_reused') and updated['hashes']!=first['hashes']
    (path.parent/'song.ini').write_text('[song]\nname=Changed title\nartist=Artist\n',encoding='utf-8')
    latest=cleaner.inspect_chart(path,source_snapshot=updated['source_snapshot'],capture_source=True)
    assert not latest.get('source_reused') and latest['metadata']['Name']=='Changed title'


def test_snapshot_invalidates_audio_inventory_and_manual_choices(tmp_path):
    import numpy as np
    import soundfile as sf
    path=fixture(tmp_path/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    first=cleaner.inspect_chart(path,capture_source=True)
    sf.write(path.parent/'guitar.wav',np.zeros((4410,2)),44100)
    updated=cleaner.inspect_chart(path,source_snapshot=first['source_snapshot'],capture_source=True)
    assert not updated.get('source_reused') and len(updated['audio_stems'])==2
    manual=cleaner.inspect_chart(path,audio=path.parent/'song.wav',metadata={'Name':'Manual','Artist':'Artist'},
                                 source_snapshot=updated['source_snapshot'],capture_source=True)
    assert not manual.get('source_reused') and not manual.get('audio_stems')
    assert manual['metadata']['Name']=='Manual'
