"""0.19.7.dev18: Ready only skips songs needing special handling; every export asks
where to save and says which earlier exports will be replaced; the approval box
explains why it cannot be checked."""
from pathlib import Path
import pytest
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox, QFileDialog
from gh3studio.cleaner_gui import special_handling
from gh3studio.gui import Window
from test_gui import app, wait
from test_cleaner import fixture


def scanned(tmp_path, names):
    source = tmp_path / 'songs'
    for name in names:
        fixture(source / name, {'Name': name, 'Artist': 'Artist'})
    w = Window(); w.cleaner.scan(source); wait(w)
    return w, w.cleaner, source


def row_index(panel, name):
    return next(i for i, r in enumerate(panel.rows) if r['metadata'].get('Name') == name)


def test_special_handling_reasons():
    ready = {'errors': [], 'song': object(), 'changes': [{'action': 'keep forced HOPO/strum notes as TheGHOST flips'}]}
    assert special_handling(ready) == ''
    assert special_handling(dict(ready, changes=[{'action': 'remove unsupported guitar MIDI SysEx'}])) == 'MIDI SysEx removed'
    assert special_handling(dict(ready, changes=[{'action': 'neutralize unsupported meter to 4/4'}])) == ''   # automatic by default
    assert special_handling(dict(ready, high_note_count_test=True)) == 'high note count test'
    assert special_handling(dict(ready, open_note_count=3)) == ''     # replaced automatically by the chosen policy
    assert special_handling(dict(ready, errors=['x'])) == 'needs action'
    assert special_handling(dict(ready, meter_test={'meters': ['7/8']})) == 'time-signature test'
    assert special_handling(dict(ready, duplicate_of={'path': 'p', 'reason': 'r'})) == 'duplicate'


def test_ready_only_leaves_out_songs_needing_special_handling(tmp_path, app):
    w, panel, _ = scanned(tmp_path, ['Plain', 'SysEx', 'Dense'])
    panel.rows[row_index(panel, 'SysEx')]['changes'].append({'action': 'remove unsupported guitar MIDI SysEx'})
    panel.rows[row_index(panel, 'Dense')]['high_note_count_test'] = True
    panel.select_ready.click()
    checked = {r['metadata']['Name'] for i, r in enumerate(panel.rows) if panel.table.item(i, 0).checkState() == Qt.Checked}
    assert checked == {'Plain'}
    assert 'Checked 1 songs that need no special handling' in panel.status.text()
    assert 'MIDI SysEx removed' in panel.status.text() and 'high note count test' in panel.status.text()
    w.close()


def click_when_shown(*texts, then=None):
    """Click texts[0] in the next modal message box, texts[1] in the one after, ..."""
    queue = list(texts); done = []
    def attempt():
        box = QApplication.activeModalWidget()
        if not isinstance(box, QMessageBox) or any(box is seen for seen in done):
            QTimer.singleShot(20, attempt); return
        done.append(box)
        if then: then(box)
        text = queue.pop(0)
        next(b for b in box.buttons() if b.text() == text).click()
        if queue: QTimer.singleShot(20, attempt)
    QTimer.singleShot(0, attempt)


@pytest.mark.real_export_prompt
def test_export_asks_where_and_names_replaced_exports(tmp_path, app, monkeypatch):
    w, panel, source = scanned(tmp_path, ['One', 'Two'])
    out = tmp_path / 'out'; panel.output_path.setText(str(out))
    panel.set_checked(True)
    # Cancel: nothing is written.
    panel.approve.setChecked(True)
    click_when_shown('Cancel')
    panel.export_button.click(); wait(w)
    assert not out.exists() and 'Export cancelled' in panel.status.text()
    # First export: no earlier exports there.
    seen = []
    click_when_shown('Export here', then=lambda box: seen.append(box.informativeText()))
    panel.export_button.click(); wait(w)
    assert 'New song folders will be created here' in seen[-1]
    assert len([p for p in out.iterdir() if p.is_dir()]) == 2
    # Second export to the same folder: both earlier copies are named as replaced.
    panel.approve.setChecked(True)
    click_when_shown('Export here', then=lambda box: seen.append((box.informativeText(), box.detailedText())))
    panel.export_button.click(); wait(w)
    text, details = seen[-1]
    assert '2 of these songs were exported to this folder before' in text and 'never changed' in text
    assert all(str(p) in details for p in out.iterdir() if p.is_dir())
    assert len([p for p in out.iterdir() if p.is_dir()]) == 2          # replaced, not duplicated as (2)
    w.close()


@pytest.mark.real_export_prompt
def test_choose_another_folder_rejects_source_and_uses_new_choice(tmp_path, app, monkeypatch):
    w, panel, source = scanned(tmp_path, ['One'])
    panel.output_path.setText(str(tmp_path / 'first')); panel.set_checked(True); panel.approve.setChecked(True)
    other = tmp_path / 'chosen'; other.mkdir()
    picks = iter([str(source), str(other)])
    monkeypatch.setattr(QFileDialog, 'getExistingDirectory', lambda *a, **k: next(picks))
    monkeypatch.setattr(QMessageBox, 'warning', lambda *a, **k: None)
    click_when_shown('Choose another folder…', 'Choose another folder…', 'Export here')
    panel.export_button.click(); wait(w)
    assert not (tmp_path / 'first').exists()
    assert any(p.is_dir() for p in other.iterdir()) and panel.output_path.text() == str(other.resolve())
    w.close()


def test_approval_box_explains_when_it_cannot_be_checked(tmp_path, app):
    w, panel, _ = scanned(tmp_path, ['One'])
    assert panel.approve.isEnabled()
    panel._adopted_pending = True                     # an option changed since this review
    panel.update_settings_gate()
    assert panel.approve.isEnabled()                  # still clickable, so a click is never silently ignored
    panel.approve.setChecked(True)
    assert not panel.approve.isChecked()
    assert 'Apply pending settings' in panel.status.text()
    panel._adopted_pending = False; panel.update_settings_gate()
    panel.approve.setChecked(True)
    assert panel.approve.isChecked()
    w.close()
