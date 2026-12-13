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
    q.odd_meter_cleanup.setChecked(True)
    assert p.odd_meter_cleanup.isChecked() and not w.busy()
    p.open_note_mode.setCurrentIndex(p.open_note_mode.findData('green'))
    assert q.open_note_mode.currentData()=='green' and not w.busy()
    w.close()

def test_metadata_rows_stay_queued_and_source_context(app,tmp_path):
    root=tmp_path/'pack'
    path=fixture(root/'Missing Artist',metadata={'Name':'Song','Artist':''})
    w=Window();p=w.cleaner
    p.scan(root);wait(w)
    assert len(p.rows)==1
    assert issue_category(p.rows[0])[0]==0
    assert p.table.item(0,0).checkState()==Qt.Checked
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
