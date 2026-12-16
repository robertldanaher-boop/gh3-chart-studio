"""dev19: a scan checks only songs needing no special handling; "Select by issue"
checks and shows one issue type; the review list pops out into its own window."""
from PySide6.QtCore import Qt
from PySide6.QtTest import QSignalSpy, QTest
from PySide6.QtWidgets import QApplication
from gh3studio.cleaner_gui import selection_group, READY_GROUP
from gh3studio.gui import Window
from test_gui import app, wait
from test_cleaner import fixture


def checked_names(panel):
    return {r['metadata'].get('Name') for i, r in enumerate(panel.rows) if panel.table.item(i, 0).checkState() == Qt.Checked}


def visible_names(panel):
    return {r['metadata'].get('Name') for i, r in enumerate(panel.rows) if not panel.table.isRowHidden(i)}


def scan(tmp_path, app):
    source = tmp_path / 'songs'
    for name in ('Plain A', 'Plain B', 'No Audio'):
        fixture(source / name, {'Name': name, 'Artist': 'Artist'})
    (source / 'No Audio' / 'song.wav').unlink()
    w = Window(); w.show(); panel = w.cleaner
    w.tabs.setCurrentWidget(panel)
    panel.scan(source); wait(w); app.processEvents()
    return w, panel


def test_scan_checks_only_songs_without_special_handling(tmp_path, app):
    w, panel = scan(tmp_path, app)
    assert checked_names(panel) == {'Plain A', 'Plain B'}
    assert selection_group(next(r for r in panel.rows if r['metadata']['Name'] == 'Plain A')) == READY_GROUP
    converted = {'errors': [], 'song': object(), 'changes': [{'action': 'neutralize unsupported meter to 4/4'}]}
    assert selection_group(converted) == 'Ready · time signature converted'
    w.close()


def test_select_by_issue_checks_and_shows_one_type(tmp_path, app):
    w, panel = scan(tmp_path, app)
    labels = [panel.select_issue.itemText(i) for i in range(panel.select_issue.count())]
    assert f'{READY_GROUP} (2)' in labels and 'Audio required (1)' in labels
    index = panel.select_issue.findData('Audio required')
    panel.select_issue.setCurrentIndex(index); panel.issue_group_chosen(index)
    assert checked_names(panel) == {'No Audio'} and visible_names(panel) == {'No Audio'}
    assert 'Checked and showing 1 song: Audio required' in panel.status.text()
    back = panel.select_issue.findData('__all__')
    assert back > 0
    panel.issue_group_chosen(back)
    assert visible_names(panel) == {'Plain A', 'Plain B', 'No Audio'} and checked_names(panel) == {'No Audio'}
    # Picking a group, then a selection button, also brings every song back into view.
    panel.issue_group_chosen(panel.select_issue.findData(READY_GROUP))
    assert visible_names(panel) == {'Plain A', 'Plain B'}
    panel.select_all.click()
    assert visible_names(panel) == {'Plain A', 'Plain B', 'No Audio'} and panel.group_view is None
    w.close()


def test_review_list_pops_out_resizes_and_comes_back(tmp_path, app):
    w, panel = scan(tmp_path, app)
    panel.pop_out_button.click(); app.processEvents()
    window = panel.review_window
    assert window is not None and window.isVisible()
    assert panel.table.window() is window and not panel.queue_placeholder.isHidden()
    assert window.windowFlags() & Qt.WindowMaximizeButtonHint
    window.resize(1300, 900); app.processEvents()
    assert panel.table.height() > 400                       # the list grows with the window
    panel.table.selectRow(1); app.processEvents()
    assert panel.details.toPlainText()                      # details still follow the selection
    window.close(); app.processEvents()
    assert panel.review_window is None and panel.table.window() is w
    assert panel.queue_placeholder.isHidden() and not panel.queue_area.isHidden()
    assert panel.session.get('review_window_geometry')      # size remembered for this session
    panel.pop_out_button.click(); app.processEvents()       # can pop out again (restored size is clamped to the screen)
    assert panel.review_window is not None and panel.review_window.isVisible()
    panel.dock_button.click(); app.processEvents()
    assert panel.review_window is None and panel.table.window() is w
    w.close()


def test_pop_out_header_and_docking_preserve_review(tmp_path, app, monkeypatch):
    w,panel=scan(tmp_path,app)
    assert panel.pop_out_button.text()=='Pop Out'
    assert w.adapt.bulk.pop_out_button.text()=='Pop Out'
    assert panel.pop_out_button.parentWidget() is panel.queue_area
    before=checked_names(panel)
    original=panel.rows
    def no_scan(*args,**kwargs):
        raise AssertionError('Moving the song list must not rescan')
    monkeypatch.setattr(panel,'scan',no_scan)
    panel.pop_out_button.click();app.processEvents()
    assert panel.pop_out_button.text()=='Dock List'
    assert panel.rows is original and checked_names(panel)==before
    panel.pop_out_button.click();app.processEvents()
    assert panel.review_window is None
    assert panel.pop_out_button.text()=='Pop Out'
    assert panel.rows is original and checked_names(panel)==before
    w.close()

def test_song_list_context_menu_offers_pop_out(tmp_path,app,monkeypatch):
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QMenu
    import gh3studio.cleaner_gui as cleaner_gui
    w,panel=scan(tmp_path,app)
    seen=[]
    # Use a Python adapter rather than monkeypatching the overloaded Qt C++
    # exec method, which can invoke the real blocking popup on Windows.
    class InspectMenu:
        def __init__(self, parent):
            self.menu=QMenu(parent)
        def __getattr__(self, name):
            return getattr(self.menu,name)
        def exec(self,*args):
            actions=self.menu.actions()
            seen.extend(action.text() for action in actions)
            actions[0].trigger()
    monkeypatch.setattr(cleaner_gui,'QMenu',InspectMenu)
    try:
        panel.song_context_menu(QPoint(-1,-1))
        assert 'Pop Out Song List' in seen
        assert panel.review_window is not None
        panel.dock_queue()
    finally:
        w.close()


def test_clean_prompts_and_generates_only_missing_medium(tmp_path,app):
    from gh3studio.model import Note
    source=tmp_path/'songs'
    fixture(source/'Missing',{'Name':'Missing','Artist':'Artist'})
    fixture(source/'Authored',{'Name':'Authored','Artist':'Artist'},tracks={'Expert':[Note(0,0),Note(192,4)],'Medium':[Note(0,3),Note(192,1)]})
    w=Window();w.show();panel=w.cleaner;w.tabs.setCurrentWidget(panel)
    try:
        panel.scan(source);wait(w);app.processEvents()
        assert not panel.generate_medium.isHidden() and '1 missing' in panel.generate_medium.text()
        by_name={r['metadata']['Name']:r for r in panel.rows}
        assert by_name['Missing']['missing_medium'] and not by_name['Authored']['missing_medium']
        index=panel.filter.findText('Missing Medium');panel.filter.setCurrentIndex(index)
        assert visible_names(panel)=={'Missing'}
        group=panel.select_issue.findData('Missing Medium')
        assert group>=0 and panel.select_issue.itemText(group)=='Missing Medium (1)'
        panel.issue_group_chosen(group)
        assert checked_names(panel)=={'Missing'} and visible_names(panel)=={'Missing'}
        assert 'Generate challenging Medium' in panel.status.text()
        authored=by_name['Authored']
        panel.generate_medium.setChecked(True)
        assert panel.settings_pending() and not w.busy()
        panel.apply_settings();wait(w);app.processEvents()
        by_name={r['metadata']['Name']:r for r in panel.rows}
        assert by_name['Authored'] is authored
        assert by_name['Missing']['difficulty_generation']['Medium']['source']=='Expert'
        assert not by_name['Missing']['missing_medium']
        assert not panel.settings_pending()
        assert panel.select_issue.findData('Missing Medium')==-1
        assert panel.group_view is None and visible_names(panel)=={'Missing','Authored'}
        assert checked_names(panel)=={'Missing'}
    finally:
        w.close()


def test_missing_medium_is_an_additional_issue_not_a_blocker_replacement(tmp_path,app):
    w,panel=scan(tmp_path,app)
    try:
        group=panel.select_issue.findData('Missing Medium')
        assert group>=0
        # All source charts have no authored Medium, including the audio blocker.
        # An unparseable/blocked row may lack a Medium determination; select
        # exactly those positively flagged by inspection.
        expected={r['metadata']['Name'] for r in panel.rows if r.get('missing_medium') and not r.get('duplicate_of')}
        panel.issue_group_chosen(group)
        assert checked_names(panel)==expected and visible_names(panel)==expected
        assert panel.select_issue.findData('Audio required')>=0
    finally:
        w.close()


def test_song_queue_schedules_refresh_without_hover_after_filter_sort_and_docking(tmp_path,app):
    w,panel=scan(tmp_path,app)
    try:
        QTest.qWait(30)
        before=checked_names(panel)
        rows=panel.rows
        for action in (lambda:panel.sort_queue_by_column(1),
                       lambda:panel.search.setText('Plain'),
                       lambda:panel.search.clear(),
                       panel.pop_out_queue,
                       panel.dock_queue):
            spy=QSignalSpy(panel.table._refresh_timer.timeout)
            action()
            if spy.count()==0:assert spy.wait(1000)
            assert spy.count()>0
            assert panel.rows is rows and checked_names(panel)==before
        assert visible_names(panel)=={'Plain A','Plain B','No Audio'}
    finally:
        w.close()


def test_streamlined_actions_share_menu_and_follow_popped_out_list(tmp_path,app):
    w,panel=scan(tmp_path,app)
    try:
        panel.table.selectRow(0)
        regular=panel.build_song_menu(panel.selected())
        context=panel.build_song_menu(panel.selected(),include_dock=True)
        for action in (panel.metadata_action,panel.audio_action,panel.chart_action,panel.sync_action,panel.save_report):
            assert action in regular.actions() and action in context.actions()
        regular.deleteLater();context.deleteLater()
        assert panel.apply_settings_button.parentWidget() is panel.queue_area
        assert panel.metadata_apply.parentWidget() is panel.metadata_page
        panel.pop_out_queue();app.processEvents()
        assert panel.apply_settings_button.window() is panel.review_window
        panel.dock_queue();app.processEvents()
        assert panel.apply_settings_button.window() is w
    finally:
        w.close()
