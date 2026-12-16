from pathlib import Path
from PySide6.QtCore import Qt
from gh3studio.gui import Window
from gh3studio.cleaner_gui import issue_category
from test_gui import app,wait
from test_cleaner import fixture

def test_shared_preferences_without_scan(app,tmp_path):
    root=tmp_path/'pack'
    fixture(root/'one',metadata={'Name':'One','Artist':'Band'})
    w=Window();p=w.cleaner;q=w.adapt.bulk
    p.scan(root);wait(w)
    p.sysex_cleanup.setChecked(True)
    assert q.sysex_cleanup.isChecked()
    assert p.settings_pending() and not w.busy()
    assert p.odd_meter_cleanup.isChecked() and q.odd_meter_cleanup.isChecked()
    q.odd_meter_cleanup.setChecked(False)
    assert not p.odd_meter_cleanup.isChecked() and not w.busy()
    p.open_note_mode.setCurrentIndex(p.open_note_mode.findData('green'))
    assert q.open_note_mode.currentData()=='green' and not w.busy()
    w.close()

def test_metadata_rows_stay_queued_and_source_context(app,tmp_path,monkeypatch):
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    root=tmp_path/'pack'
    path=fixture(root/'Missing Artist',metadata={'Name':'Song','Artist':''})
    w=Window();p=w.cleaner
    p.scan(root);wait(w)
    assert len(p.rows)==1
    assert issue_category(p.rows[0])[0]==0
    assert p.table.item(0,0).checkState()==Qt.Unchecked     # dev19: blocked songs start unchecked; fixing checks them
    assert p.metadata_review.item(0,0).text()==path.parent.name
    assert p.metadata_review.item(0,1).text()==path.name
    p.metadata_review.item(0,3).setText('Band')
    p.metadata_apply.click();wait(w)
    assert not p.rows[0]['errors']
    assert p.rows[0]['metadata']['Artist']=='Band'
    assert p.table.item(0,0).checkState()==Qt.Checked
    assert p.metadata_review.rowCount()==0
    w.close()

def test_issue_category_precedes_ready():
    assert issue_category({'errors':['Missing Artist: enter and verify metadata']})[0] < issue_category({'errors':[]})[0]

def test_odd_meter_automatically_cleaned_by_default(app,tmp_path):
    from gh3studio.chartio import read_chart,write_chart
    root=tmp_path/'pack'
    path=fixture(root/'Odd',metadata={'Name':'Odd','Artist':'Band'})
    source=read_chart(path);source.signatures=[(0,7,8)];write_chart(source,path)
    original=path.read_bytes()
    w=Window();p=w.cleaner
    p.scan(root);wait(w)
    row=p.rows[0]
    assert not row['errors'] and not row.get('meter_test')
    assert row['song'].signatures==[(0,4,4)]
    assert any(c.get('from')=='7/8' and c.get('to')=='4/4' for c in row['changes'])
    assert path.read_bytes()==original
    assert p.table.item(0,0).checkState()==Qt.Checked
    w.close()


def test_online_metadata_lookup_and_apply_distinguishes_unmatched(app,tmp_path,monkeypatch):
    import gh3studio.metadata_intelligence as mi
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    root=tmp_path/'pack'
    path=fixture(root/'Matched',metadata={'Name':'Correct Title','Artist':''})
    fixture(root/'Unmatched',metadata={'Name':'Another Title','Artist':''})
    def identify(row,ledger,online,cancel):
        if Path(row['path']).parent.name=='Matched':
            return {'Artist':'Correct Artist','Name':'Correct Title','method':'MusicBrainz exact artist/title match','automatic':False}
    monkeypatch.setattr(mi,'identify',identify)
    w=Window();p=w.cleaner
    try:
        p.scan(root);wait(w)
        p.start_metadata_lookup(list(enumerate(p.rows)));wait(w)
        assert '1 matched; 1 unresolved' in p.status.text()
        p.metadata_apply.click();wait(w)
        by_name={r['metadata']['Name']:r for r in p.rows}
        assert by_name['Correct Title']['metadata']['Artist']=='Correct Artist'
        assert not by_name['Correct Title']['errors']
        assert issue_category(by_name['Another Title'])[0]==0
        assert 'Metadata applied: 1' in p.status.text()
        assert '1 still missing metadata' in p.status.text()
        assert p.metadata_review.rowCount()==1
        p.metadata_apply.click()
        assert 'No valid corrections' in p.status.text()
        # Previous human approval is reapplied on a fresh scan of identical sources.
        p.scan(root);wait(w)
        by_name={r['metadata']['Name']:r for r in p.rows}
        assert by_name['Correct Title']['metadata']['Artist']=='Correct Artist'
        assert not by_name['Correct Title']['errors']
        from gh3studio.chartio import read_chart
        assert not read_chart(path).metadata.get('Artist')
    finally:w.close()


def test_metadata_bulk_apply_revalidates_all_rows(app,tmp_path,monkeypatch):
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    root=tmp_path/'pack'
    for n in range(12):fixture(root/f'Song {n}',metadata={'Name':f'Title {n}','Artist':''})
    w=Window();p=w.cleaner
    try:
        p.scan(root);wait(w)
        assert p.metadata_review.rowCount()==12
        p.check_group('Metadata required')
        for line in range(12):p.metadata_review.item(line,3).setText('Verified Artist')
        p.metadata_apply.click();wait(w)
        assert all(not r['errors'] and r['metadata']['Artist']=='Verified Artist' for r in p.rows)
        assert p.metadata_review.rowCount()==0 and p.group_view is None
        assert 'Metadata applied: 12' in p.status.text()
        assert all(p.table.item(i,0).checkState()==Qt.Checked for i in range(12))
    finally:w.close()


def test_metadata_service_error_preserves_matches_and_marks_unchecked(app,tmp_path,monkeypatch):
    import gh3studio.metadata_intelligence as mi
    from urllib.error import HTTPError
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    root=tmp_path/'pack'
    for n in range(3):fixture(root/f'Song {n}',metadata={'Name':f'Title {n}','Artist':''})
    calls=[]
    def identify(row,ledger,online,cancel):
        calls.append(row)
        if len(calls)==1:return {'Artist':'Verified Artist','Name':row['metadata']['Name'],'method':'exact','automatic':False}
        raise HTTPError('https://musicbrainz.org/',503,'Service unavailable',None,None)
    monkeypatch.setattr(mi,'identify',identify)
    w=Window();p=w.cleaner
    try:
        p.scan(root);wait(w)
        p.start_metadata_lookup(list(enumerate(p.rows)));wait(w)
        assert len(calls)==2 and len(p.metadata_suggestions)==1
        assert '1 matched; 0 unresolved; 2 not checked' in p.status.text()
        assert 'HTTP Error 503' in p.status.text()
        assert sum('Not checked' in v for v in p.metadata_lookup_outcomes.values())==2
    finally:w.close()


def test_filename_estimate_visible_and_review_only_during_service_failure(app,tmp_path,monkeypatch):
    import gh3studio.metadata_intelligence as mi
    from urllib.error import HTTPError
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    root=tmp_path/'pack'
    fixture(root/'Example Band - Example Song',metadata={'Name':'','Artist':''})
    def unavailable(*args):
        raise HTTPError('https://musicbrainz.org/',503,'Service unavailable',None,None)
    monkeypatch.setattr(mi,'identify',unavailable)
    w=Window();p=w.cleaner
    try:
        p.scan(root);wait(w)
        assert issue_category(p.rows[0])[0]==0
        p.start_metadata_lookup(list(enumerate(p.rows)));wait(w)
        assert '1 unverified filename estimate' in p.status.text()
        assert p.metadata_review.item(0,2).text()=='Example Song'
        assert p.metadata_review.item(0,3).text()=='Example Band'
        assert 'Unverified' in p.metadata_review.item(0,4).text()
        assert issue_category(p.rows[0])[0]==0
        p.metadata_apply.click();wait(w)
        assert p.rows[0]['metadata']['Artist']=='Example Band' and not p.rows[0]['errors']
    finally:w.close()


def test_metadata_lookup_and_apply_available_with_pending_medium(app,tmp_path,monkeypatch):
    from PySide6.QtWidgets import QMessageBox
    import gh3studio.metadata_intelligence as mi
    monkeypatch.setenv('LOCALAPPDATA',str(tmp_path/'appdata'))
    root=tmp_path/'pack'
    fixture(root/'Missing',metadata={'Name':'Example Title','Artist':''})
    fixture(root/'Other',metadata={'Name':'Other Title','Artist':'Other Artist'})
    monkeypatch.setattr(mi,'identify',lambda row,ledger,online,cancel: {'Artist':'Verified Artist','Name':row['metadata']['Name'],'method':'exact','automatic':False})
    monkeypatch.setattr(QMessageBox,'question',lambda *args:QMessageBox.Yes)
    w=Window();p=w.cleaner
    try:
        p.scan(root);wait(w)
        original={r['metadata']['Name']:r for r in p.rows}
        p.generate_medium.setChecked(True)
        assert p.settings_pending() and p.apply_settings_button.isEnabled()
        assert p.metadata_lookup.isEnabled() and p.metadata_apply.isEnabled()
        assert 'Chart settings remain pending' in p.metadata_hint.text()
        p.metadata_lookup.click();wait(w)
        assert p.metadata_apply.isEnabled()
        p.metadata_apply.click();wait(w)
        rows={r['metadata']['Name']:r for r in p.rows}
        assert rows['Example Title']['metadata']['Artist']=='Verified Artist'
        assert rows['Example Title']['missing_medium']
        assert rows['Other Title'] is original['Other Title']
        assert p.settings_pending() and not p.export_button.isEnabled()
        assert 'Chart settings remain pending' in p.status.text()
        p.apply_settings_button.click();wait(w)
        assert not p.settings_pending()
        assert all(not r['missing_medium'] for r in p.rows)
        assert next(r for r in p.rows if r['metadata']['Name']=='Example Title')['metadata']['Artist']=='Verified Artist'
    finally:w.close()
