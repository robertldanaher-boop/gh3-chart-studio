"""0.18.26: cancel, reuse a collection across workspaces, faster re-checks.

- One review session per window: Prepare songs and Clean only share file hashes
  and the folder search, so switching tabs never repeats either.
- Changing Prepare's source difficulty re-checks the queue without a folder search.
- Songs are inspected in parallel; results match one-at-a-time inspection.
- Cancelling keeps finished songs and says the scan was cancelled.
"""
import os
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from gh3studio import cleaner, cleaner_gui
from gh3studio.cleaner import scan_charts, discover_charts, inspect_groups
from gh3studio.gui import Window
from test_gui import app, wait
from test_cleaner import fixture


def pack(root, count=6):
    for i in range(count):
        fixture(root / f'Artist - Song {i}', metadata={'Name': f'Song {i}', 'Artist': 'Artist'})
    return root


def comparable(rows):
    return [(r['path'], r['errors'], r['changes'], r['metadata'], r['audio'], r['hashes']) for r in rows]


# ---- engine -------------------------------------------------------------------
def test_parallel_inspection_matches_one_at_a_time(tmp_path):
    root = pack(tmp_path / 'pack')
    serial, parallel = {}, {}
    one = scan_charts(root, workers=1, scan_metrics=serial)
    many = scan_charts(root, workers=4, scan_metrics=parallel)
    assert comparable(one) == comparable(many) and len(many) == 6
    assert parallel['workers'] == 4 and not parallel['cancelled'] and parallel['inspected'] == 6


def test_reused_folder_search_skips_walking(tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack', 3)
    groups = discover_charts(root)
    def no_walk(*args, **kwargs):
        raise AssertionError('folder tree searched again')
    monkeypatch.setattr(cleaner.os, 'walk', no_walk)
    metrics = {}
    rows = scan_charts(root, groups=groups, scan_metrics=metrics)
    assert len(rows) == 3 and metrics['discovery_reused'] and metrics['discovery_seconds'] == 0


def test_cancel_keeps_finished_songs_and_reports_it(tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack')
    real = cleaner.inspect_chart
    def slow(*args, **kwargs):
        import time; time.sleep(0.2)
        return real(*args, **kwargs)
    monkeypatch.setattr(cleaner, 'inspect_chart', slow)
    for workers in (1, 2):
        stop = []
        metrics = {}
        rows = inspect_groups(discover_charts(root), lambda: bool(stop), lambda done, total, name: stop.append(1) if done >= 1 else None,
                              scan_metrics=metrics, workers=workers)
        assert 1 <= len(rows) < 6, (workers, len(rows))
        assert metrics['cancelled'] and metrics['inspected'] == len(rows) and metrics['folders'] == 6
    assert scan_charts(root, lambda: True) == []


def test_shared_hash_cache_is_reused_across_scans(tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack', 2)
    cache = {}
    scan_charts(root, fingerprint_cache=cache)
    opened = []
    real_open = cleaner.Path.open
    def counting_open(self, mode='r', *args, **kwargs):
        if 'b' in mode and self.suffix == '.wav':
            opened.append(self.name)
        return real_open(self, mode, *args, **kwargs)
    monkeypatch.setattr(cleaner.Path, 'open', counting_open)
    scan_charts(root, fingerprint_cache=cache)
    assert opened == []      # audio not re-read for hashing when unchanged


# ---- window -------------------------------------------------------------------
def test_switching_workspaces_reuses_the_scan(app, tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack', 4)
    searches = []
    real = cleaner_gui.discover_charts
    monkeypatch.setattr(cleaner_gui, 'discover_charts', lambda *a, **k: searches.append(1) or real(*a, **k))
    w = Window(); w.show()
    w.tabs.setCurrentWidget(w.cleaner); app.processEvents()
    w.cleaner.scan(root); wait(w)
    assert len(w.cleaner.rows) == 4 and searches == [1]
    assert w.adapt.bulk.fingerprint_cache is w.cleaner.fingerprint_cache and w.cleaner.fingerprint_cache

    w.tabs.setCurrentWidget(w.adapt); QTest.qWait(20); wait(w)       # deferred check runs, then the job
    bulk = w.adapt.bulk
    assert w.adapt.mode.currentIndex() == 1 and bulk.root == w.cleaner.root
    assert len(bulk.rows) == 4 and searches == [1]                    # no second folder search
    assert 'Folder search reused' in bulk.status.text()
    assert not w.busy() and bulk.settings_pending()
    assert all(row['song'] is None for row in bulk.rows)
    assert not bulk.export_button.isEnabled()
    bulk.apply_settings_button.click();wait(w)
    assert not bulk.settings_pending() and searches==[1]
    assert all(row['song'] is not None for row in bulk.rows)

    w.tabs.setCurrentWidget(w.cleaner); QTest.qWait(20); wait(w)       # back again: nothing re-run
    assert len(w.cleaner.rows) == 4 and searches == [1] and not w.busy()
    w.close(); app.processEvents()


def test_prepare_source_change_rechecks_without_folder_search(app, tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack', 3)
    w = Window(); w.show(); bulk = w.adapt.bulk
    w.start_medium_collection(str(root)); wait(w)
    assert len(bulk.rows) == 3
    bulk.recheck(1, metadata={'Name': 'Edited Title', 'Artist': 'Artist'}); wait(w)
    assert bulk.rows[1]['manual_metadata']
    searches = []
    monkeypatch.setattr(cleaner_gui, 'discover_charts', lambda *a, **k: searches.append(1) or [])
    bulk.bulk_source.setCurrentText('Expert')
    assert not w.busy() and bulk.settings_pending()
    bulk.apply_settings_button.click();wait(w)
    assert searches == [] and len(bulk.rows) == 3
    assert bulk.rows[1]['metadata']['Name'] == 'Edited Title'          # user edit kept
    assert bulk.rows[0]['metadata']['Name'] == 'Song 0'                # others re-detected
    assert 'without rescanning the folder' in bulk.status.text()
    w.close(); app.processEvents()


def test_footer_cancel_stops_a_running_job(app):
    w = Window(); w.show()
    results = []
    def long_job(cancel):
        for _ in range(500):
            if cancel():
                return 'stopped'
            import time; time.sleep(0.01)
        return 'finished'
    w.run_job('Long test job…', long_job, results.append, True)
    app.processEvents()
    assert w.footer_cancel.isVisible() and w.footer_cancel.isEnabled()
    w.footer_cancel.click()
    assert w.footer_cancel.text() == 'Cancelling…' and not w.footer_cancel.isEnabled()
    wait(w)
    assert results == ['stopped'] and not w.footer_cancel.isVisible()
    w.run_job('Not cancellable…', lambda cancel: 'done', results.append, False)
    app.processEvents()
    assert not w.footer_cancel.isVisible()
    wait(w)
    w.close(); app.processEvents()


def test_close_during_cancellable_scan_requests_stop_and_closes(app):
    import time
    from PySide6.QtTest import QTest
    window=Window(); window.show()
    window.run_job('Scanning song pack',lambda cancel:time.sleep(.04) or 'stopped',
                   lambda result:None,True)
    window.close()
    assert window.close_after_cancel and window.worker.isInterruptionRequested()
    wait(window)
    QTest.qWait(40)
    app.processEvents()
    # The window is deleted after the worker finishes, rather than destroying
    # a still-running QThread.


def test_scan_log_button_visible_and_usable_during_work(app,tmp_path,monkeypatch):
    from gh3studio.gui import Window
    from gh3studio import scan_diagnostics
    import time
    logfile=tmp_path/'scan_diagnostics.log'
    logfile.write_text('STALL_WARNING\n',encoding='utf-8')
    monkeypatch.setattr(scan_diagnostics,'log_path',lambda:logfile)
    window=Window();window.show();app.processEvents()
    assert window.view_scan_log.isVisible()
    window.view_scan_log.click()
    assert window.scan_console is not None
    assert window.scan_console.isVisible()
    assert window.scan_console.path==logfile
    window.scan_console.details.setChecked(True)
    window.scan_console.refresh()
    assert 'STALL_WARNING' in window.scan_console.output.toPlainText()
    window.run_job('Scanning 1 source folders and preparing review…',
        lambda cancel: time.sleep(.06),lambda _:None,True)
    app.processEvents()
    assert window.view_scan_log.isEnabled()
    window.last_progress_at=time.monotonic()-46
    window.operation_count=(693,1561)
    window.refresh_operation_clock()
    assert 'Live Console' in window.operation_label.text()
    window.cancel();wait(window)
    assert window.view_scan_log.isEnabled()
    window.close();app.processEvents()
