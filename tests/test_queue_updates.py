"""0.18.25: rechecks update only the changed rows of the review queue.

Before, every recheck or compatibility-option change rebuilt every table row and
moved the selection back to the first song. On a large pack that was slow and
lost the user's place.
"""
from pathlib import Path
from PySide6.QtCore import Qt
from gh3studio.gui import Window
from gh3studio.chartio import read_chart, write_chart
from test_gui import app, wait
from test_cleaner import fixture


def fake_row(folder, name, errors=()):
    return {'path': str(Path(folder) / name / 'notes.chart'), 'metadata': {'Name': name, 'Artist': 'Band'},
            'errors': list(errors), 'changes': [], 'warnings': [], 'audio': None}


def all_items(table):
    return [[table.item(r, c) for c in range(table.columnCount())] for r in range(table.rowCount())]


def test_update_rows_changes_only_those_rows_and_keeps_place(app, tmp_path):
    w = Window(); panel = w.cleaner
    panel.rows = [fake_row(tmp_path, f'Song {i:03}') for i in range(300)]
    panel.render()
    panel.table.item(3, 0).setCheckState(Qt.Unchecked)
    panel.table.setCurrentCell(150, 1)
    before = all_items(panel.table)

    blocked = fake_row(tmp_path, 'Song 150', errors=['Time signature 7/8 at tick 0 has no exact x/4 equivalent'])
    moved = fake_row(tmp_path / 'elsewhere', 'Song 200')
    moved['metadata']['Name'] = 'Song 200 (fixed)'
    panel.update_rows([(150, blocked), (200, moved)])

    after = all_items(panel.table)
    assert all(a is b for row_a, row_b in zip(before, after) for a, b in zip(row_a, row_b))   # no items recreated
    assert panel.table.rowCount() == 300 and panel.rows[150] is blocked and panel.rows[200] is moved
    assert panel.table.currentRow() == 150                                                     # place kept
    assert panel.table.item(150, 3).text().startswith('Time signature review: Time signature 7/8')
    assert panel.table.item(150, 0).checkState() == Qt.Checked                                 # repair remains queued
    assert panel.table.item(3, 0).checkState() == Qt.Unchecked                                 # user's choice kept
    assert panel.table.item(4, 0).checkState() == Qt.Checked
    assert panel.table.item(200, 1).text() == 'Song 200 (fixed)'
    assert panel.table.item(200, 0).checkState() == Qt.Checked                                 # new source starts checked
    assert '1 need action / queued' in panel.selection_summary.text() and 'Song 150' in panel.details.toPlainText()

    panel.filter.setCurrentIndex(2)                                                            # ready only
    assert panel.table.isRowHidden(150) and not panel.table.isRowHidden(200)
    w.close(); app.processEvents()


def test_compatibility_refresh_keeps_selection_and_untouched_rows(app, tmp_path):
    root = tmp_path / 'pack'
    for name in ('a song', 'b song', 'c song'):
        fixture(root / name, metadata={'Name': name.title(), 'Artist': 'Band'})
    odd = root / 'b song' / 'notes.chart'
    song = read_chart(odd); song.signatures = [(0, 7, 8)]; write_chart(song, odd)

    w = Window(); w.show(); panel = w.cleaner
    panel.odd_meter_cleanup.setChecked(False)  # explicitly exercise manual review mode
    panel.scan(root); wait(w); app.processEvents()
    paths = [Path(r['path']).parent.name for r in panel.rows]
    blocked, last = paths.index('b song'), paths.index('c song')
    assert panel.rows[blocked]['errors'] and panel.table.item(blocked, 0).checkState() == Qt.Unchecked
    panel.table.item(last,0).setCheckState(Qt.Unchecked)  # intentional exclusion
    panel.table.setCurrentCell(last, 1)
    untouched = [panel.table.item(i, c) for i in range(len(paths)) if i != blocked for c in range(5)]

    panel.odd_meter_cleanup.setChecked(True)
    assert not w.busy() and panel.settings_pending()
    assert panel.rows[blocked]['errors']                         # no implicit processing
    assert not panel.export_button.isEnabled()
    assert panel.table.currentRow() == last
    panel.apply_settings_button.click(); wait(w); app.processEvents()
    assert not panel.settings_pending()

    assert not panel.rows[blocked]['errors'], panel.rows[blocked]['errors']
    assert panel.table.item(blocked, 0).checkState() == Qt.Checked           # newly ready -> offered
    assert panel.table.item(last,0).checkState()==Qt.Unchecked  # manual exclusion survives
    assert panel.table.currentRow() == last                                  # was reset to row 0 before
    assert untouched == [panel.table.item(i, c) for i in range(len(paths)) if i != blocked for c in range(5)]
    assert 'without rescanning' in panel.status.text()
    w.close(); app.processEvents()
