"""Manual edits are shared as pending source choices, never converted charts."""
from gh3studio.gui import Window
from test_gui import app,wait
from test_cleaner import fixture


def test_shared_metadata_requires_explicit_apply(app,tmp_path):
    root=tmp_path/'pack'
    fixture(root/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    w=Window();w.show();clean=w.cleaner;prepare=w.adapt.bulk
    clean.scan(root);wait(w)
    assert prepare.adopt_session_collection()
    prepare.apply_settings();wait(w)
    assert not prepare.settings_pending()
    original=prepare.rows[0]
    clean.recheck(0,metadata={'Name':'Corrected','Artist':'Artist'});wait(w)
    assert not w.busy()
    assert prepare.rows[0] is original
    assert prepare.settings_pending()
    prepare.approve.setChecked(True)                      # dev18: clickable, but never accepted while pending
    assert not prepare.approve.isChecked() and 'Apply pending settings' in prepare.status.text()
    assert prepare._shared_corrections[0]['metadata']['Name']=='Corrected'
    prepare.apply_settings();wait(w)
    assert not prepare.settings_pending()
    assert prepare.rows[0]['metadata']['Name']=='Corrected'
    assert prepare.rows[0]['manual_metadata']
    assert not prepare._shared_corrections
    w.close();app.processEvents()


def test_unrelated_collection_not_changed(app,tmp_path):
    a=tmp_path/'one';b=tmp_path/'two'
    for root in (a,b):
        fixture(root/'Same Name',metadata={'Name':'Same','Artist':'Artist'})
    w=Window();clean=w.cleaner;prepare=w.adapt.bulk
    clean.scan(a);wait(w)
    prepare.scan(b);wait(w)
    clean.recheck(0,metadata={'Name':'Corrected','Artist':'Artist'});wait(w)
    assert not prepare.settings_pending()
    assert prepare.rows[0]['metadata']['Name']=='Same'
    w.close();app.processEvents()
