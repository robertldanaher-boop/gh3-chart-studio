"""Diagnostic logging must record a stalled collection and worker breadcrumbs."""
from gh3studio.scan_diagnostics import ScanDiagnostics,worker_event


def test_scan_log_records_stage_progress_and_stall(tmp_path):
    log=tmp_path/'diagnostics.log'
    scanner=ScanDiagnostics(log,interval=3600,warning_after=0)
    with scanner:
        scanner.stage('song-inspection',1561)
        scanner.progress(693,1561,'Artist - Slow Song')
        scanner.snapshot()
    text=log.read_text(encoding='utf-8')
    assert 'SCAN_START' in text and '693/1561' in text
    assert 'STAGE song-inspection' in text
    assert 'STALL_WARNING' in text and 'Current thread' in text
    assert 'SCAN_EXIT' in text


def test_worker_log_includes_pid_and_folder(tmp_path):
    path=tmp_path/'scan.log'
    worker_event(path,'START',tmp_path/'Artist - Song')
    worker_event(path,'END',tmp_path/'Artist - Song')
    text=path.read_text(encoding='utf-8')
    assert 'WORKER_START' in text and 'WORKER_END' in text
    assert 'pid=' in text and 'Artist - Song' in text
