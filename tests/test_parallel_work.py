"""0.18.32: multi-core scanning, parallel export, timing, keep original audio."""
import os
import re
import time
from pathlib import Path
import concurrent.futures
from gh3studio import cleaner
from gh3studio.cleaner import discover_charts, inspect_groups, export_cleaned, scan_charts
from test_cleaner import fixture
from test_gui import app


def pack(root, names):
    for i, (name, artist) in enumerate(names):
        fixture(root / f'{i:02} {artist} - {name}', metadata={'Name': name, 'Artist': artist})
    return root


def comparable(rows):
    return [(r['path'], r['errors'], r['changes'], r['metadata'], r['audio'], r['hashes']) for r in rows]


SONGS = [(f'Song {i}', 'Artist') for i in range(4)]


def test_process_inspection_matches_threads_and_shares_hashes(tmp_path):
    root = pack(tmp_path / 'pack', SONGS)
    groups = discover_charts(root)
    threaded = inspect_groups(groups, processes=False, workers=2)
    cache, metrics = {}, {}
    processed = inspect_groups(groups, processes=True, workers=2, fingerprint_cache=cache, scan_metrics=metrics)
    assert comparable(processed) == comparable(threaded)
    if os.environ.get('GH3_REQUIRE_PROCESSES') == '1':          # CI venv step: processes must really start
        assert 'process_fallback' not in metrics, metrics.get('process_fallback')
    if metrics['parallel'] == 'processes':
        assert metrics['workers'] == 2 and 'process_fallback' not in metrics
    else:
        # Windows can restrict launching child Python processes. The production
        # scanner correctly falls back to threads, but must explain the downgrade.
        assert metrics['parallel'] == 'threads'
        assert metrics.get('process_fallback'), 'Thread fallback must record why processes failed'
    hashed = {p for r in processed for p in r['hashes']}
    assert hashed and hashed <= set(cache)                       # worker hashes merged back into the session cache


def test_processes_that_cannot_start_fall_back_to_threads(tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack', SONGS)
    class Refused:
        def __init__(self, *args, **kwargs):
            raise OSError('process creation blocked')
    monkeypatch.setattr(concurrent.futures, 'ProcessPoolExecutor', Refused)
    metrics = {}
    rows = inspect_groups(discover_charts(root), processes=True, scan_metrics=metrics)
    assert len(rows) == 4 and metrics['parallel'] == 'threads'
    assert 'process creation blocked' in metrics['process_fallback']


def test_scan_records_time_per_stage(tmp_path):
    root = pack(tmp_path / 'pack', SONGS[:2])
    metrics = {}
    rows = scan_charts(root, scan_metrics=metrics)
    assert set(rows[0]['timing']) == {'parse', 'audio', 'hash', 'other', 'total'}
    stages = metrics['song_seconds_by_stage']
    assert set(stages) == {'parse', 'audio', 'hash', 'other', 'total'} and stages['total'] > 0


def test_parallel_export_matches_one_at_a_time(tmp_path):
    names = SONGS + [('Song 1', 'Artist')]                      # a duplicate name -> "(2)" folder
    root = pack(tmp_path / 'pack', names)
    rows = scan_charts(root)
    one = export_cleaned(rows, tmp_path / 'one', root, workers=1)
    many = export_cleaned(rows, tmp_path / 'many', root, workers=4)
    folders = lambda results: [Path(r['folder']).name for r in results]
    assert [r['status'] for r in many] == ['exported'] * 5
    assert folders(one) == folders(many) and 'Artist - Song 1 (2)' in folders(many)
    for a, b in zip(one, many):
        assert (Path(a['folder']) / 'notes.chart').read_bytes() == (Path(b['folder']) / 'notes.chart').read_bytes()
    log = (tmp_path / 'many' / 'cleanup.log').read_text(encoding='utf-8')
    order = [int(n) for n in re.findall(r'SONG (\d+)/5', log)]
    assert order == [1, 2, 3, 4, 5]
    assert log.count('TIMING | ') == 5 and 'songs at once=4' in log and 'seconds=' in log
    assert all({'verify_sources', 'audio', 'audio_operation', 'total'} <= set(r['timing']) for r in many)


def test_cancelling_export_stops_unstarted_songs(tmp_path, monkeypatch):
    root = pack(tmp_path / 'pack', [(f'Song {i}', 'Artist') for i in range(6)])
    rows = scan_charts(root)
    real = cleaner.export_song_folder
    def slow(*args, **kwargs):
        time.sleep(0.3)
        return real(*args, **kwargs)
    monkeypatch.setattr(cleaner, 'export_song_folder', slow)
    stop = []
    results = export_cleaned(rows, tmp_path / 'out', root, lambda: bool(stop),
                             lambda done, total, name: stop.append(1), workers=2)
    assert 1 <= len(results) < 6
    log = (tmp_path / 'out' / 'cleanup.log').read_text(encoding='utf-8')
    assert 'cancelled=True' in log and f'unprocessed={6 - len(results)}' in log


def test_keep_audio_checkbox_defaults_on_in_both_workspaces(app):
    from gh3studio.gui import Window
    w = Window()
    for panel in (w.cleaner, w.adapt.bulk):
        assert panel.keep_audio.isChecked()
        assert panel.inspection_options()['keep_original_audio'] is True
    w.close(); app.processEvents()


def test_worker_uses_real_pythonw_not_venv_redirector(tmp_path, monkeypatch):
    """0.18.30: from a venv, workers start from the real interpreter's pythonw.exe."""
    import sys
    base, venv = tmp_path / 'Python311', tmp_path / '.venv' / 'Scripts'
    for folder in (base, venv):
        folder.mkdir(parents=True)
        for name in ('python.exe', 'pythonw.exe'):
            (folder / name).write_bytes(b'')
    monkeypatch.setattr(cleaner.os, 'name', 'nt')
    monkeypatch.setattr(sys, 'executable', str(venv / 'python.exe'))
    monkeypatch.setattr(sys, '_base_executable', str(base / 'python.exe'), raising=False)
    assert cleaner._worker_executable() == base / 'pythonw.exe'
    monkeypatch.setattr(sys, 'executable', str(base / 'python.exe'))   # not in a venv
    assert cleaner._worker_executable() == base / 'pythonw.exe'
    (base / 'pythonw.exe').unlink()                                    # no windowless build: default
    assert cleaner._worker_executable() is None


def test_stuck_process_worker_is_terminated_then_falls_back(tmp_path,monkeypatch):
    root=pack(tmp_path/'pack',SONGS)
    class NeverReturns:
        def result(self,timeout=None):raise concurrent.futures.TimeoutError()
        def __hash__(self):return id(self)
        def cancelled(self):return False
        def cancel(self):return True
    class Worker:
        terminated=False
        def terminate(self):self.terminated=True
    worker=Worker()
    pools=[]
    class StalledPool:
        def __init__(self,*args,**kwargs):
            self._processes={123:worker};self.calls=[];pools.append(self)
        def submit(self,*args,**kwargs):return NeverReturns()
        def shutdown(self,wait=True,cancel_futures=False):
            self.calls.append((wait,cancel_futures))
    monkeypatch.setattr(concurrent.futures,'ProcessPoolExecutor',StalledPool)
    # No completion at all: watchdog reports timeout, no unbounded blocking.
    real_wait=concurrent.futures.wait
    def wait_for_mock_only(futures,*args,**kwargs):
        if all(isinstance(f,NeverReturns) for f in futures):return set(),set(futures)
        return real_wait(futures,*args,**kwargs)
    monkeypatch.setattr(concurrent.futures,'wait',wait_for_mock_only)
    monkeypatch.setattr(cleaner,'PROCESS_STALL_SECONDS',0.01)
    metrics={}
    expected=inspect_groups(discover_charts(root),processes=False,workers=2)
    actual=inspect_groups(discover_charts(root),processes=True,workers=2,scan_metrics=metrics)
    assert comparable(actual)==comparable(expected)
    assert worker.terminated and pools[0].calls==[(False,True)]
    assert metrics['parallel']=='threads' and 'No processes inspection finished' in metrics['process_fallback']


def test_process_fallback_preserves_completed_rows(tmp_path,monkeypatch):
    """Finish out of order, then lose a worker. Retry only the missing source."""
    root=pack(tmp_path/'pack',SONGS)
    groups=discover_charts(root)
    expected=inspect_groups(groups,processes=False,workers=2)
    seen=[]
    class FakeFuture:
        def __init__(self,index):self.index=index
        def result(self):return cleaner._inspect_group_in_process(groups[self.index],None,{})
        def cancel(self):pass
    class FakeWorker:
        def terminate(self):pass
    class FakePool:
        def __init__(self,*args,**kwargs):self._processes={1:FakeWorker()}
        def submit(self,fn,item,options,cache):
            index=next(i for i,g in enumerate(groups) if g==item)
            return FakeFuture(index)
        def shutdown(self,**kwargs):pass
    # Only simulate a stuck PROCESS pool. Threaded recovery must use
    # concurrent.futures.wait as it does in production.
    actual_wait=concurrent.futures.wait
    step=[0]
    def fake_wait(futures,timeout,return_when):
        if not all(isinstance(f,FakeFuture) for f in futures):
            return actual_wait(futures,timeout=timeout,return_when=return_when)
        step[0]+=1
        if step[0]==1:
            return {next(f for f in futures if f.index==2)},set()
        return set(),set(futures)
    monkeypatch.setattr(concurrent.futures,'ProcessPoolExecutor',FakePool)
    monkeypatch.setattr(concurrent.futures,'wait',fake_wait)
    monkeypatch.setattr(cleaner,'PROCESS_STALL_SECONDS',0.01)
    original=cleaner._inspect_group
    def tracked(item,options,cache):
        seen.append(item[0])
        return original(item,options,cache)
    monkeypatch.setattr(cleaner,'_inspect_group',tracked)
    metrics={}
    actual=inspect_groups(groups,processes=True,workers=2,scan_metrics=metrics)
    assert comparable(actual)==comparable(expected)
    assert metrics['process_completed_before_fallback']==1
    assert len(seen)==4  # 1 process result plus 3 threaded retries
    assert metrics['parallel']=='threads'


def test_hash_cache_grouping_preserves_nested_folder_semantics(tmp_path):
    """One-pass cache distribution keeps hashes for each song and descendants."""
    one=tmp_path/'songs'/'a'
    nested=one/'sub'
    sibling=tmp_path/'songs'/'other'
    for folder in (nested,sibling):folder.mkdir(parents=True,exist_ok=True)
    groups=[(one,[]),(nested,[]),(sibling,[])]
    key_one=str(one/'notes.chart')
    key_nested=str(nested/'song.wav')
    key_sibling=str(sibling/'song.wav')
    value=((1,2,3,4,5),'a'*64)
    cache={key_one:value,key_nested:value,key_sibling:value}
    distributed=cleaner._cache_entries_for_groups(groups,cache)
    assert distributed[0]=={key_one:value,key_nested:value}
    assert distributed[1]=={key_nested:value}
    assert distributed[2]=={key_sibling:value}
    assert cleaner._cache_entries_for(one,cache)==distributed[0]


def test_large_scan_cancel_stops_queuing_and_terminates_workers(tmp_path,monkeypatch):
    """A 1,561-song scan must not enqueue 1,561 songs or wait on close."""
    groups=[(tmp_path/f'Song {i}',[]) for i in range(1561)]
    submitted=[]
    pools=[]
    class Future:
        def result(self):return ({'path':'mock','timing':{}}, {})
        def cancel(self):pass
    class Worker:
        pid=2468
        def __init__(self):self.terminated=False
        def terminate(self):self.terminated=True
        def join(self,timeout):pass
        def is_alive(self):return False
    class Pool:
        def __init__(self,**kwargs):
            self._processes={1:Worker()};self.shutdowns=[];pools.append(self)
        def submit(self,*args):
            submitted.append(args)
            return Future()
        def shutdown(self,**kwargs):self.shutdowns.append(kwargs)
    stopped=[False]
    def fake_wait(pending,timeout,return_when):
        assert timeout<=cleaner.SCAN_POLL_SECONDS
        stopped[0]=True
        return set(),set(pending)
    monkeypatch.setattr(concurrent.futures,'ProcessPoolExecutor',Pool)
    monkeypatch.setattr(concurrent.futures,'wait',fake_wait)
    metrics={}
    rows=inspect_groups(groups,cancel=lambda:stopped[0],processes=True,workers=4,scan_metrics=metrics)
    assert not rows and metrics['cancelled']
    assert len(submitted)==8  # two bounded slots per worker
    assert pools[0].shutdowns==[{'wait':False,'cancel_futures':True}]
    assert pools[0]._processes[1].terminated


def test_broken_large_pool_returns_partial_instead_of_uncancellable_threads(tmp_path,monkeypatch):
    from concurrent.futures.process import BrokenProcessPool
    groups=[(tmp_path/f'Song {i}',[]) for i in range(40)]
    class FailedFuture:
        def result(self):raise BrokenProcessPool('worker died')
        def cancel(self):pass
    class Pool:
        _processes={}
        def __init__(self,**kwargs):pass
        def submit(self,*args):return FailedFuture()
        def shutdown(self,**kwargs):pass
    monkeypatch.setattr(concurrent.futures,'ProcessPoolExecutor',Pool)
    monkeypatch.setattr(concurrent.futures,'wait',
                        lambda pending,**kwargs:({next(iter(pending))},set()))
    monkeypatch.setattr(cleaner,'_inspect_group',
                        lambda *args:(_ for _ in ()).throw(AssertionError('unsafe large thread retry')))
    metrics={}
    rows=inspect_groups(groups,processes=True,workers=2,scan_metrics=metrics)
    assert len(rows)==40 and metrics['cancelled']
    assert metrics['scan_problems']==40
    assert all(row['scan_status']=='failed' and row['errors'] for row in rows)
    assert 'incomplete_reason' in metrics
    assert metrics['parallel']=='processes'


def test_large_pack_recovers_after_one_stalled_worker(tmp_path,monkeypatch):
    groups=[(tmp_path/f'Artist - Track {i}',[tmp_path/f'Artist - Track {i}'/'notes.chart']) for i in range(30)]
    class FakeFuture:
        def __init__(self,index,stuck):self.index=index;self.stuck=stuck
        def result(self):
            return ({'path':str(groups[self.index][1][0]),'errors':[],'warnings':[],
                     'changes':[],'metadata':{},'audio':'','hashes':{},'song':None,
                     'timing':{}}, {})
        def cancel(self):pass
    pools=[]
    class FakePool:
        _processes={}
        def __init__(self,**kwargs):self.first=not pools;pools.append(self)
        def submit(self,fn,item,*args):
            index=next(i for i,g in enumerate(groups) if g==item)
            return FakeFuture(index,self.first)
        def shutdown(self,**kwargs):pass
    def fake_wait(futures,**kwargs):
        return (set(),set(futures)) if all(f.stuck for f in futures) else ({next(iter(futures))},set())
    monkeypatch.setattr(concurrent.futures,'ProcessPoolExecutor',FakePool)
    monkeypatch.setattr(concurrent.futures,'wait',fake_wait)
    monkeypatch.setattr(cleaner,'PROCESS_STALL_SECONDS',0.01)
    metrics={}
    rows=inspect_groups(groups,processes=True,workers=2,scan_metrics=metrics)
    assert len(rows)==len(groups)
    assert metrics['scan_problems']==1
    assert sum(bool(row['errors']) for row in rows)==1
    assert len(pools)==2
    assert [row['path'] for row in rows]==[str(g[1][0]) for g in groups]


def test_one_chart_exception_does_not_stop_large_collection(tmp_path,monkeypatch):
    groups=[(tmp_path/f'song{i}',[tmp_path/f'song{i}'/'notes.chart']) for i in range(20)]
    class Future:
        def __init__(self,index):self.index=index
        def result(self):
            if self.index==5:raise ValueError('invalid song data')
            return ({'path':str(groups[self.index][1][0]),'errors':[],
                     'warnings':[],'changes':[],'metadata':{},'hashes':{},
                     'audio':'','song':None,'timing':{}}, {})
        def cancel(self):pass
    class Pool:
        _processes={}
        def __init__(self,**kwargs):pass
        def submit(self,fn,item,*args):return Future(next(i for i,g in enumerate(groups) if g==item))
        def shutdown(self,**kwargs):pass
    monkeypatch.setattr(concurrent.futures,'ProcessPoolExecutor',Pool)
    monkeypatch.setattr(concurrent.futures,'wait',
                        lambda pending,**kwargs:({next(iter(pending))},set()))
    metrics={}
    rows=inspect_groups(groups,processes=True,workers=2,scan_metrics=metrics)
    assert len(rows)==20
    assert metrics['scan_problems']==1
    assert rows[5]['scan_status']=='failed'
    assert 'invalid song data' in rows[5]['errors'][0]
    assert metrics['parallel']=='processes'
