"""Live console is modeless, streams new lines, and exports the durable log."""
from gh3studio.scan_console import ScanConsole
from PySide6.QtWidgets import QFileDialog
from test_gui import app


def test_live_console_reads_updates_and_filters_noise(app,tmp_path):
    path=tmp_path/'scan_diagnostics.log'
    path.write_text('2026 SCAN_START\n2026 STAGE_START worker note\n',encoding='utf-8')
    panel=ScanConsole(path=path)
    panel.show()
    app.processEvents()
    assert 'SCAN_START' in panel.output.toPlainText()
    assert 'STAGE_START' not in panel.output.toPlainText()
    with path.open('a',encoding='utf-8') as file:
        file.write('2026 STAGE_SLOW restore-hopo\n2026 PROGRESS 3/9\n')
    panel.refresh()
    assert 'STAGE_SLOW restore-hopo' in panel.output.toPlainText()
    assert 'PROGRESS 3/9' in panel.output.toPlainText()
    panel.details.setChecked(True)
    assert 'STAGE_START worker note' in panel.output.toPlainText()
    panel.hide()
    panel.deleteLater()


def test_console_export_uses_user_selected_save_as(app,tmp_path,monkeypatch):
    source=tmp_path/'scan.log'
    source.write_text('START\nSTAGE_SLOW restore-hopo\n',encoding='utf-8')
    destination=tmp_path/'Saved Here'/'my-scan.log'
    destination.parent.mkdir()
    panel=ScanConsole(path=source)
    monkeypatch.setattr(QFileDialog,'getSaveFileName',
                        lambda *args,**kwargs:(str(destination),'Log files (*.log)'))
    panel.export_log()
    assert destination.read_bytes()==source.read_bytes()
    assert 'exported to' in panel.status.text()
    panel.hide()
    panel.deleteLater()


def test_console_handles_missing_file(app,tmp_path):
    panel=ScanConsole(path=tmp_path/'not-yet-created.log')
    assert 'No scan log yet' in panel.status.text()
    panel.hide()
    panel.deleteLater()


def test_console_exports_latest_marked_scan(app,tmp_path,monkeypatch):
    from gh3studio.scan_diagnostics import ScanDiagnostics
    source=tmp_path/'scan.log'
    with ScanDiagnostics(source) as first:
        first.log('old scan')
    with ScanDiagnostics(source) as second:
        second.log('new scan')
    original=source.read_bytes()
    destination=tmp_path/'latest.log'
    panel=ScanConsole(path=source)
    monkeypatch.setattr(QFileDialog,'getSaveFileName',
                        lambda *args,**kwargs:(str(destination),'Log files (*.log)'))
    panel.session_export_button.click()
    assert b'new scan' in destination.read_bytes()
    assert b'old scan' not in destination.read_bytes()
    assert second.session_id.encode() in destination.read_bytes()
    assert source.read_bytes()==original
    panel.hide()
    panel.deleteLater()
