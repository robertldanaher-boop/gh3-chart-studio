"""Per-song scan stage tracing, active-worker watchdog, and stack snapshots.

Runs only when process diagnostics are enabled. The watchdog is independent of
chart/audio parsing, so a slow native-library call still leaves breadcrumbs.
"""
import contextlib
import contextvars
import os
import sys
import threading
import time
import traceback
from pathlib import Path
from .scan_diagnostics import append_line

_ACTIVE=contextvars.ContextVar('gh3_scan_stage_tracer',default=None)


def memory_megabytes():
    """Best-effort current resident memory; diagnostics must never block work."""
    try:
        if os.name=='nt':
            import ctypes
            from ctypes import wintypes
            class Counters(ctypes.Structure):
                _fields_=[('cb',wintypes.DWORD),('PageFaultCount',wintypes.DWORD),
                          ('PeakWorkingSetSize',ctypes.c_size_t),
                          ('WorkingSetSize',ctypes.c_size_t),
                          ('QuotaPeakPagedPoolUsage',ctypes.c_size_t),
                          ('QuotaPagedPoolUsage',ctypes.c_size_t),
                          ('QuotaPeakNonPagedPoolUsage',ctypes.c_size_t),
                          ('QuotaNonPagedPoolUsage',ctypes.c_size_t),
                          ('PagefileUsage',ctypes.c_size_t),
                          ('PeakPagefileUsage',ctypes.c_size_t)]
            counters=Counters()
            counters.cb=ctypes.sizeof(counters)
            kernel=ctypes.WinDLL('kernel32',use_last_error=True)
            psapi=ctypes.WinDLL('psapi',use_last_error=True)
            kernel.GetCurrentProcess.restype=wintypes.HANDLE
            psapi.GetProcessMemoryInfo.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD]
            if psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(),ctypes.byref(counters),counters.cb):
                return round(counters.WorkingSetSize/1048576,1)
        else:
            import resource
            rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
            return round(rss/(1048576 if sys.platform=='darwin' else 1024),1)
    except (OSError,ValueError,AttributeError,ImportError):
        pass
    return None


class SongTrace:
    def __init__(self,path,folder,*,warn_seconds=(30,60),poll_seconds=1.0):
        self.path=Path(path)
        self.folder=str(folder)
        self.warn_seconds=tuple(warn_seconds)
        self.poll_seconds=poll_seconds
        self._lock=threading.Lock()
        self._stage='starting'
        self._since=time.monotonic()
        self._folder_started=self._since
        self._watch_stop=threading.Event()
        self._watcher=None
        self._owner_thread=None
        self._token=None

    def event(self,kind,detail=''):
        memory=memory_megabytes()
        mem=f' rss_mb={memory}' if memory is not None else ''
        append_line(self.path,f'{kind} folder={self.folder!r} stage={self._stage!r} {detail}{mem}')

    def __enter__(self):
        self._owner_thread=threading.get_ident()
        self._token=_ACTIVE.set(self)
        self.event('SONG_TRACE_START')
        self._watcher=threading.Thread(target=self._watch,name='gh3-song-watchdog',daemon=True)
        self._watcher.start()
        return self

    def _watch(self):
        reported=set()
        while not self._watch_stop.wait(self.poll_seconds):
            with self._lock:
                stage=self._stage
                elapsed=time.monotonic()-self._since
            for threshold in self.warn_seconds:
                key=(stage,threshold)
                if elapsed>=threshold and key not in reported:
                    reported.add(key)
                    self.event('STAGE_SLOW',f'active_stage={stage!r} elapsed_seconds={elapsed:.1f} threshold={threshold}')
                    self.dump_stack(stage)
            # Long native calls might never return; periodic breadcrumbs continue.
            if elapsed>=max(self.warn_seconds,default=60):
                self.event('STAGE_HEARTBEAT',f'active_stage={stage!r} elapsed_seconds={elapsed:.1f}')
                self._watch_stop.wait(10)

    def dump_stack(self,stage):
        frame=sys._current_frames().get(self._owner_thread)
        if frame is None:return
        try:
            frames=''.join(traceback.format_stack(frame,limit=30))
            self.event('WORKER_STACK',f'active_stage={stage!r} stack={frames!r}')
        except (OSError,ValueError,RuntimeError):
            pass

    @contextlib.contextmanager
    def stage(self,name,source=None):
        start=time.monotonic()
        with self._lock:
            self._stage=name
            self._since=start
        extra=''
        if source is not None:
            try:
                p=Path(source)
                extra=f' file={str(p)!r} size_bytes={p.stat().st_size}'
            except (OSError,TypeError,ValueError):
                extra=f' file={str(source)!r} size_bytes=unknown'
        self.event('STAGE_START',extra)
        try:
            yield
        except BaseException as exc:
            self.event('STAGE_ERROR',f'exception={type(exc).__name__} detail={str(exc)[:250]!r}')
            raise
        finally:
            elapsed=time.monotonic()-start
            self.event('STAGE_END',f'elapsed_seconds={elapsed:.4f}')
            with self._lock:
                self._stage='between-stages'
                self._since=time.monotonic()

    def __exit__(self,kind,value,tb):
        self.event('SONG_TRACE_END',f'elapsed_seconds={time.monotonic()-self._folder_started:.3f} '
                   f'error={kind.__name__ if kind else None}')
        self._watch_stop.set()
        if self._watcher is not None:self._watcher.join(timeout=0.3)
        _ACTIVE.reset(self._token)


@contextlib.contextmanager
def scan_stage(name,source=None):
    trace=_ACTIVE.get()
    if trace is None:
        yield
    else:
        with trace.stage(name,source):
            yield
