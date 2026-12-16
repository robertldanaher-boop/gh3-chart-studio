from copy import deepcopy
import pytest
from gh3studio.model import Song,Note,Phrase
from gh3studio.difficulty_set import fill_missing_tracks
from gh3studio.cleaner import inspect_chart,export_cleaned
from gh3studio.chartio import read_chart,write_chart
from test_cleaner import fixture
from test_gui import app

@pytest.mark.parametrize('source',['Expert','Hard','Medium','Easy'])
def test_fill_from_hardest_available_without_replacing(source):
    song=Song(tracks={source:[Note(0,0),Note(192,2,48)]},phrases={source:[Phrase(0,2,192)]})
    original=deepcopy(song)
    output,report=fill_missing_tracks(song)
    assert song==original and output.tracks[source]==original.tracks[source]
    assert set(report)==set(('Easy','Medium','Hard','Expert'))-{source}
    assert all(r['source']==source for r in report.values())
    assert all(output.phrases[d]==song.phrases[source] for d in report)
    assert all(output.tracks[d] for d in ('Easy','Medium','Hard','Expert'))

def test_preserve_existing_medium_and_fill_other_slots(tmp_path):
    path=fixture(tmp_path/'song',tracks={'Expert':[Note(0,0),Note(96,4)],'Medium':[Note(0,2),Note(192,3,48)]})
    before=path.read_bytes();original=read_chart(path)
    row=inspect_chart(path,fill_missing_difficulties=True)
    assert not row['errors'],row['errors']
    assert row['song'].tracks['Medium']==original.tracks['Medium']
    assert row['song'].tracks['Expert']==original.tracks['Expert']
    assert set(row['difficulty_generation'])=={'Easy','Hard'}
    assert row['difficulty_review']['Medium']['status']=='preserved / compatibility checked'
    results=export_cleaned([row],tmp_path/'out',path.parent)
    assert results[0]['status']=='exported',results
    assert path.read_bytes()==before

def test_generate_medium_from_expert_not_hard(tmp_path):
    path=fixture(tmp_path/'song',tracks={'Expert':[Note(0,0),Note(96,4,48)],'Hard':[Note(0,1)]})
    row=inspect_chart(path,fill_missing_difficulties=True)
    assert not row['errors'],row['errors']
    assert row['difficulty_generation']['Medium']['source']=='Expert'
    assert row['song'].tracks['Medium']==[Note(0,0),Note(96,3,48)]
    assert row['difficulty_review']['Medium']['output_gems']==2

def test_existing_all_orange_medium_repaired_not_rebuilt(tmp_path):
    path=fixture(tmp_path/'song',tracks={'Expert':[Note(0,0)],'Medium':[Note(96,4,48)]})
    row=inspect_chart(path,fill_missing_difficulties=True)
    assert not row['errors'],row['errors']
    assert row['song'].tracks['Medium']==[Note(96,3,48)]
    assert 'Medium' not in row['difficulty_generation']

def test_prepare_gui_uses_missing_only_policy(app,tmp_path):
    from gh3studio.gui import Window
    from test_gui import wait
    path=fixture(tmp_path/'pack'/'song',tracks={'Expert':[Note(0,0),Note(96,4)],'Medium':[Note(0,2)]})
    w=Window();w.start_medium_collection(str(path.parent));wait(w)
    panel=w.adapt.bulk
    assert panel.inspection_options()['fill_missing_difficulties']
    assert not panel.rows[0]['errors']
    assert panel.rows[0]['song'].tracks['Medium']==[Note(0,2)]
    w.close()
