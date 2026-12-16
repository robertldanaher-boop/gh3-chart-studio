"""Exercise real final-approval clicks, not only programmatic setChecked."""
from PySide6.QtCore import Qt,QPoint
from PySide6.QtTest import QTest
from gh3studio.gui import Window
from test_gui import app,wait
from test_cleaner import fixture


def click_approval(panel):
    assert panel.approve.isEnabled()
    QTest.mouseClick(panel.approve,Qt.LeftButton,pos=panel.approve.rect().topLeft()+QPoint(8,panel.approve.height()//2))
    assert panel.approve.isChecked()
    assert not panel.owner.busy()


def click_refused(panel):
    """dev18: the box stays clickable while settings are pending, but a click does not stick and says why."""
    assert panel.approve.isEnabled()
    QTest.mouseClick(panel.approve,Qt.LeftButton,pos=panel.approve.rect().topLeft()+QPoint(8,panel.approve.height()//2))
    assert not panel.approve.isChecked()
    assert 'Apply pending settings' in panel.status.text()


def test_clean_approval_after_scan_and_apply(app,tmp_path):
    root=tmp_path/'pack'
    fixture(root/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    w=Window();w.show();p=w.cleaner
    w.tabs.setCurrentWidget(p);p.scan(root);wait(w);app.processEvents()
    click_approval(p)
    p.sysex_cleanup.setChecked(True)
    assert not p.approve.isChecked()
    click_refused(p)
    assert p.apply_settings_button.isEnabled()
    p.apply_settings_button.click();wait(w);app.processEvents()
    assert not p.settings_pending()
    click_approval(p)
    w.close();app.processEvents()


def test_approval_restores_after_workspace_roundtrip(app,tmp_path):
    root=tmp_path/'pack'
    fixture(root/'Artist - Song',metadata={'Name':'Song','Artist':'Artist'})
    w=Window();w.show();p=w.cleaner
    w.tabs.setCurrentWidget(p);p.scan(root);wait(w);app.processEvents()
    w.tabs.setCurrentWidget(w.adapt);QTest.qWait(20)
    bulk=w.adapt.bulk
    assert bulk.settings_pending()
    click_refused(bulk)
    bulk.apply_settings_button.click();wait(w);app.processEvents()
    click_approval(bulk)
    w.tabs.setCurrentWidget(p);QTest.qWait(20)
    assert not p.settings_pending()
    click_approval(p)
    w.close();app.processEvents()
