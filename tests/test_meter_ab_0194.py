"""Experimental meter pairs: same cleaned notes, audio and modeled gameplay."""
from pathlib import Path
import json
import numpy as np
import soundfile as sf
import pytest
from gh3studio.cleaner import inspect_chart, meter_test_rows, export_meter_tests, export_cleaned, fingerprint
from gh3studio.chartio import read_chart, write_chart
from gh3studio.hopo import effective_states
from gh3studio.model import Note, Song, Phrase
from gh3studio.gh3_profile import audit_gh3_chart

@pytest.mark.parametrize('medium_source',[None,'Expert'])
@pytest.mark.parametrize('delay',[0,750])
def test_meter_pair_export(tmp_path,medium_source,delay):
    root=tmp_path/'pack'; folder=root/'song';folder.mkdir(parents=True)
    path=folder/'notes.chart'
    title='Very long title that must preserve the experimental suffix in both exported folder names'
    song=Song(metadata={'Name':title,'Artist':'Band'},signatures=[(0,7,8),(384,15,16),(768,6,8)],tracks={'Expert':[Note(i*48,i%4,12) for i in range(24)]},phrases={'Expert':[Phrase(0,2,96)]})
    write_chart(song,path)
    sf.write(folder/'song.ogg',np.zeros(44100*2),44100,format='OGG',subtype='VORBIS')
    (folder/'song.ini').write_text(f'[song]\nname = {title}\nartist = Band\ndelay = {delay}\n')
    before={p:fingerprint(p) for p in folder.iterdir()}
    options={'medium_source':medium_source}
    row=inspect_chart(path,**options)
    assert row['meter_test'] and row['errors'] and row['song'] is None
    # Default path cannot export a set-aside song.
    assert export_cleaned([row],tmp_path/'normal',root)[0]['status']=='failed'
    pair=meter_test_rows([row],options)
    assert len(pair)==2 and all(not r['errors'] for r in pair),[r['errors'] for r in pair]
    a,b=(r['song'] for r in pair)
    assert a.tracks==b.tracks and a.tempos==b.tempos and a.phrases==b.phrases
    assert [(n,d) for _,n,d in a.signatures]==[(7,8),(15,16),(6,8)]
    assert all((n,d)==(4,4) for _,n,d in b.signatures)
    assert all(effective_states(a,d)==effective_states(b,d) for d in a.tracks)
    assert audit_gh3_chart(a)['errors']
    assert not audit_gh3_chart(a,experimental_meter=True)['errors']
    results=export_meter_tests([row],tmp_path/'out',root,options)
    assert all(r['status']=='exported' for r in results),results
    folders=[Path(r['folder']) for r in results]
    assert folders[0].name.endswith('[TS as charted]') and folders[1].name.endswith('[TS 4-4]')
    assert folders[0].parent.name=='Time signature tests'
    for dest,expected in zip(folders,(a,b)):
        reopened=read_chart(dest/'notes.chart')
        assert reopened.tracks==expected.tracks and reopened.tempos==expected.tempos
        assert reopened.signatures==expected.signatures
        report=json.loads((dest/'validation.json').read_text())
        assert report['gh3_audit']['runtime_verified'] is False
        assert 'experimental_meter_variant' in report
    if not delay:assert all((dest/'song.ogg').read_bytes()==(folder/'song.ogg').read_bytes() for dest in folders)
    assert {p:fingerprint(p) for p in folder.iterdir()}==before
