"""Adding a separate source retains the already reviewed queue."""
from pathlib import Path
from PySide6.QtCore import Qt
from gh3studio.gui import Window
from gh3studio import cleaner_gui
from test_gui import app,wait
from test_cleaner import fixture


def test_extend_collection_only_discovers_new_source(app,tmp_path,monkeypatch):
    a=tmp_path/'first';b=tmp_path/'second'
    fixture(a/'One',metadata={'Name':'One','Artist':'Artist'})
    fixture(b/'Two',metadata={'Name':'Two','Artist':'Artist'})
    w=Window();p=w.cleaner
    p.scan(a);wait(w)
    p.recheck(0,metadata={'Name':'Edited','Artist':'Artist'});wait(w)
    old=p.rows[0];item=p.table.item(0,0);item.setCheckState(Qt.Unchecked)
    searches=[];real=cleaner_gui.discover_charts
    monkeypatch.setattr(cleaner_gui,'discover_charts',lambda root,*args:searches.append(Path(root)) or real(root,*args))
    p.extend_collection([a,b]);wait(w)
    assert searches==[b.resolve()]
    assert len(p.rows)==2 and p.rows[0] is old and p.table.item(0,0) is item
    assert item.checkState()==Qt.Unchecked and p.rows[0]['metadata']['Name']=='Edited'
    assert p.scan_metrics['last_incremental_add']['retained']==1
    assert p.roots==[a.resolve(),b.resolve()]
    assert not p.settings_pending() and not p.approve.isChecked()
    w.close();app.processEvents()


def test_extend_duplicate_root_does_not_start_job(app,tmp_path):
    a=tmp_path/'first'
    fixture(a/'One',metadata={'Name':'One','Artist':'Artist'})
    w=Window();p=w.cleaner
    p.scan(a);wait(w)
    old=p.rows[0]
    p.extend_collection([a,a])
    assert not w.busy() and p.rows[0] is old
    w.close();app.processEvents()


def test_extend_pending_settings_does_not_start_job(app,tmp_path):
    a=tmp_path/'first';b=tmp_path/'second'
    fixture(a/'One',metadata={'Name':'One','Artist':'Artist'})
    fixture(b/'Two',metadata={'Name':'Two','Artist':'Artist'})
    w=Window();p=w.cleaner
    p.scan(a);wait(w)
    p.sysex_cleanup.setChecked(True)
    p.extend_collection([a,b])
    assert not w.busy() and p.settings_pending() and len(p.rows)==1
    w.close();app.processEvents()
