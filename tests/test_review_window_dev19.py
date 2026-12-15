"""dev19: a scan checks only songs needing no special handling; "Select by issue"
checks and shows one issue type; the review list pops out into its own window."""
from PySide6.QtCore import Qt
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
