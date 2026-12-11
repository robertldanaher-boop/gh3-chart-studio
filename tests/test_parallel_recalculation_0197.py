"""Recalculation uses the exact reviewed paths, policy and manual inputs."""
from gh3studio import cleaner
from test_cleaner import fixture


def test_parallel_recalculation_matches_individual_inspection(tmp_path):
    rows=[]
    for i in range(3):
        path=fixture(tmp_path/f'Artist - Song {i}',metadata={'Name':f'Song {i}','Artist':'Artist'})
        if i==1:
            row=cleaner.inspect_chart(path,metadata={'Name':'Edited','Artist':'Artist'},audio=path.parent/'song.wav',capture_source=True)
            row.update(manual_metadata=True,manual_audio=True)
        else:
            row=cleaner.inspect_chart(path,capture_source=True)
        rows.append(row)
    options={'medium_source':'Expert then Hard'}
    metrics={}
    result=cleaner.reinspect_collection(rows,options,workers=2,processes=False,scan_metrics=metrics)
    assert result is not None and len(result)==3 and metrics['source_reused']==3
    assert result[1]['metadata']['Name']=='Edited' and result[1]['manual_audio'] and result[1]['manual_metadata']
    assert metrics['workers']==2
    for old,new in zip(rows,result):
        expected=cleaner.inspect_chart(old['path'],metadata=old['metadata'] if old.get('manual_metadata') else None,
                     audio=old['audio'] if old.get('manual_audio') else None,**options)
        for key in ('song','errors','warnings','changes','metadata','hashes'):
            assert new[key]==expected[key]


def test_cancelled_recalculation_does_not_return_partial_review(tmp_path):
    path=fixture(tmp_path/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    row=cleaner.inspect_chart(path,capture_source=True)
    assert cleaner.reinspect_collection([row],{},cancel=lambda:True,processes=False) is None


def test_failed_worker_batch_does_not_replace_review(tmp_path,monkeypatch):
    path=fixture(tmp_path/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    row=cleaner.inspect_chart(path,capture_source=True)
    def failed(*args,**kwargs):
        kwargs['scan_metrics']['scan_problems']=1
        return [dict(row,scan_status='failed')]
    monkeypatch.setattr(cleaner,'inspect_groups',failed)
    assert cleaner.reinspect_collection([row],{}) is None
