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


def test_song_stage_trace_captures_stages_memory_and_stack(tmp_path):
    from gh3studio.scan_stage_trace import SongTrace, scan_stage
    file=tmp_path/'notes.chart';file.write_text('fake chart')
    log=tmp_path/'stages.log'
    with SongTrace(log,tmp_path/'Artist - Album',warn_seconds=(0,),poll_seconds=0.01) as trace:
        with scan_stage('parse-chart',file):
            import time
            time.sleep(.06)
        with scan_stage('hash-file',file):
            pass
    text=log.read_text(encoding='utf-8')
    assert 'STAGE_START' in text and 'STAGE_END' in text
    assert 'parse-chart' in text and 'hash-file' in text
    assert 'size_bytes=10' in text
    assert 'STAGE_SLOW' in text and 'WORKER_STACK' in text
    assert 'SONG_TRACE_END' in text


def test_scan_stage_without_active_trace_has_no_side_effects():
    from gh3studio.scan_stage_trace import scan_stage
    with scan_stage('parse-chart'):
        assert 1+1==2


def test_stage_exception_is_logged(tmp_path):
    import pytest
    from gh3studio.scan_stage_trace import SongTrace, scan_stage
    log=tmp_path/'error.log'
    with SongTrace(log,tmp_path/'Song',warn_seconds=(),poll_seconds=0.01):
        with pytest.raises(ValueError):
            with scan_stage('inspect-audio'):
                raise ValueError('bad header')
    assert 'STAGE_ERROR' in log.read_text(encoding='utf-8')


def test_single_song_thread_scan_records_internal_stages(tmp_path):
    from gh3studio.cleaner import discover_charts,inspect_groups
    from test_cleaner import fixture
    folder=tmp_path/'Artist - Chart'
    fixture(folder,metadata={'Name':'Chart','Artist':'Artist'})
    log=tmp_path/'thread_scan.log'
    with ScanDiagnostics(log,interval=3600) as diagnostics:
        rows=inspect_groups(discover_charts(tmp_path),processes=False,workers=1,diagnostics=diagnostics)
    assert len(rows)==1
    text=log.read_text(encoding='utf-8')
    assert 'THREAD_START' in text and 'SONG_TRACE_START' in text
    assert 'STAGE_START' in text and 'parse-chart' in text
    assert 'hash-file' in text and 'SONG_TRACE_END' in text
