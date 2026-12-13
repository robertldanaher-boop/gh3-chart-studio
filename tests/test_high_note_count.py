"""Separate over-limit exports without silently thinning or bypassing other gates."""
import json
import numpy as np
import pytest
import soundfile as sf
from gh3studio.model import Song, Note, ChartError
from gh3studio.chartio import write_chart,read_chart
from gh3studio.cleaner import inspect_chart,export_cleaned
from gh3studio.gh3_profile import audit_gh3_chart,high_note_count_root
from gh3studio.song_export import export_song_folder


def make_song(folder,count,*,orange=False):
    folder.mkdir(parents=True)
    notes=[Note(i*96,i%4) for i in range(count)]
    medium=notes if not orange else [Note(n.tick,4 if i==0 else n.lane) for i,n in enumerate(notes)]
    song=Song(metadata={'Name':folder.name,'Artist':'QA'},tracks={'Medium':medium,'Hard':notes})
    path=folder/'notes.chart'
    write_chart(song,path)
    sf.write(folder/'song.wav',np.zeros(4410),44100)
    return path


def test_boundary_separate_export_and_other_repairs(tmp_path):
    source=tmp_path/'source'
    normal=make_song(source/'Normal',3500)
    high=make_song(source/'High',3501,orange=True)
    before=high.read_bytes()
    rows=[inspect_chart(p,open_note_mode='pattern') for p in (normal,high)]
    assert all(not r['errors'] for r in rows)
    assert not rows[0].get('high_note_count_test')
    assert rows[1]['high_note_count_test']['output_over_limit']=={'Medium':3501,'Hard':3501}
    assert all(n.lane<4 for n in rows[1]['song'].tracks['Medium'])
    assert [n.tick for n in rows[1]['song'].tracks['Medium']]==[i*96 for i in range(3501)]
    destination=tmp_path/'output'
    results=export_cleaned(rows,destination,source,workers=1)
    assert [r['status'] for r in results]==['exported','exported']
    from pathlib import Path
    regular,experimental=[Path(r['folder']) for r in results]
    assert regular.parent==destination
    assert experimental.parent==high_note_count_root(destination)
    assert not experimental.is_relative_to(destination)
    assert high.read_bytes()==before
    reopened=read_chart(experimental/'notes.chart')
    assert reopened.tracks==rows[1]['song'].tracks
    report=json.loads((experimental/'validation.json').read_text(encoding='utf-8'))
    assert report['gh3_audit']['experimental_note_count']
    assert report['gh3_audit']['over_limit_note_gems']=={'Hard':3501,'Medium':3501}
    assert 'TEST INDIVIDUALLY' in (experimental/'IMPORT_README.txt').read_text(encoding='utf-8')


def test_explicit_exception_only_relaxes_note_count(tmp_path):
    notes=[Note(i*96,i%4) for i in range(3501)]
    song=Song(tracks={'Medium':notes,'Hard':notes})
    assert audit_gh3_chart(song)['errors']
    assert not audit_gh3_chart(song,experimental_note_count=True)['errors']
    song.tracks['Medium'][0]=Note(0,4)
    assert any('ORANGE' in e for e in audit_gh3_chart(song,experimental_note_count=True)['errors'])
    song.tracks['Medium'][0]=Note(0,0)
    audio=tmp_path/'song.wav'
    sf.write(audio,np.zeros(4410),44100)
    with pytest.raises(ChartError,match='separate'):
        export_song_folder(song,{},tmp_path/'normal',audio,clean_all=True,experimental_note_count=True)
