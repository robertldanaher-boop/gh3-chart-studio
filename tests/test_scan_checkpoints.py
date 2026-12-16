"""Persistent scan checkpoints are versioned, source-sensitive, and data-only."""
from fractions import Fraction
from pathlib import Path
from gh3studio.model import Song,Note,Phrase
from gh3studio.scan_checkpoints import ScanCheckpoints


def test_checkpoint_roundtrip_preserves_song_and_sustains(tmp_path):
    folder=tmp_path/'Artist - Song'
    folder.mkdir()
    chart=folder/'notes.chart'
    chart.write_text('source chart',encoding='utf-8')
    audio=folder/'song.ogg'
    audio.write_bytes(b'fake audio')
    song=Song(tempos=[(0,Fraction(500000,1)),(192,Fraction(1000000,3))],
              tracks={'Expert':[Note(0,0,96),Note(192,4,0)]},
              phrases={'Expert':[Phrase(0,2,192)]},
              metadata={'Name':'Song','Artist':'Artist'})
    row={'path':str(chart),'song':song,'errors':[],'warnings':[],
         'changes':[],'hashes':{str(chart):'a'*64,str(audio):'b'*64},
         'metadata':{'Name':'Song','Artist':'Artist'},'audio':str(audio)}
    cache=ScanCheckpoints({'medium_source':'Expert'},tmp_path/'cache')
    cache.save(folder,row)
    assert cache.writes==1
    restored=ScanCheckpoints({'medium_source':'Expert'},tmp_path/'cache').load(folder)
    assert restored==row
    assert restored['song'].tempos[1][1]==Fraction(1000000,3)
    assert restored['song'].tracks['Expert'][0].length==96


def test_checkpoint_invalidated_by_changed_file_or_options(tmp_path):
    folder=tmp_path/'song';folder.mkdir()
    chart=folder/'notes.chart';chart.write_text('a')
    row={'path':str(chart),'song':Song(),'errors':[],
         'hashes':{str(chart):'0'*64}}
    source=ScanCheckpoints({'mode':'clean'},tmp_path/'cache')
    source.save(folder,row)
    assert source.load(folder)==row
    assert ScanCheckpoints({'mode':'prepare'},tmp_path/'cache').load(folder) is None
    chart.write_text('content changed')
    assert source.load(folder) is None


def test_corrupt_checkpoint_is_not_loaded(tmp_path):
    folder=tmp_path/'song';folder.mkdir()
    cache=ScanCheckpoints(root=tmp_path/'cache')
    path=cache._path(folder)
    path.parent.mkdir(parents=True)
    path.write_bytes(b'bad compressed checkpoint')
    assert cache.load(folder) is None


def test_checkpoint_missing_metadata_rechecks_after_approval(tmp_path,monkeypatch):
    from gh3studio.metadata_intelligence import Ledger
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    folder=tmp_path/'song';folder.mkdir()
    chart=folder/'notes.chart';chart.write_text('chart')
    audio=folder/'song.ogg';audio.write_bytes(b'audio')
    row={'path':str(chart),'audio':str(audio),'metadata':{'Name':'Title','Artist':''},
         'errors':['Missing Artist: enter and verify metadata'],'song':None,
         'hashes':{str(chart.resolve()):'a'*64,str(audio.resolve()):'b'*64}}
    cache=ScanCheckpoints(root=tmp_path/'cache')
    cache.save(folder,row)
    assert cache.load(folder)==row
    assert Ledger().record(row,{'Name':'Title','Artist':'Artist','method':'manual'},'human approved')
    assert cache.load(folder) is None
