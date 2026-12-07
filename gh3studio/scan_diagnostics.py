"""Live, independent diagnostics for long collection scans (no song modifications)."""
import faulthandler
import os
from pathlib import Path
import threading
import time
import uuid
from . import __version__
from datetime import datetime


def log_path():
    base=Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.cache')
    return base/'GH3ChartStudio'/'scan_diagnostics.log'


def append_line(path, message):
    """Append a complete event with one OS write so subprocesses can log too."""
    try:
        path=Path(path)
        path.parent.mkdir(parents=True,exist_ok=True)
        stamp=datetime.now().astimezone().isoformat(timespec='seconds')
        payload=(f'{stamp} pid={os.getpid()} {message}\n').encode('utf-8',errors='replace')
        fd=os.open(str(path),os.O_WRONLY|os.O_CREAT|os.O_APPEND,0o600)
        try:os.write(fd,payload)
        finally:os.close(fd)
    except OSError:
        pass  # Diagnostics must never cause a failed song scan.


def worker_event(path, kind, folder):
    if path:
        append_line(path,f'WORKER_{kind} folder={str(folder)!r}')


class ScanDiagnostics:
    def __init__(self, path=None, *, interval=15, warning_after=45):
        self.path=Path(path or log_path())
        self.interval=interval
        self.warning_after=warning_after
        self._lock=threading.Lock()
        self._stop=threading.Event()
        self._last=time.monotonic()
        self._count=0
        self._total=0
        self._stage='starting'
        self._last_folder=''
        self._thread=None
        self.session_id=uuid.uuid4().hex

    def log(self, message):
        append_line(self.path,message)

    def stage(self, stage, total=None):
        with self._lock:
            self._stage=stage
            self._last=time.monotonic()
            if total is not None:self._total=total
        self.log(f'STAGE {stage} total={self._total}')

    def progress(self, done, total, folder):
        with self._lock:
            self._count=done
            self._total=total
            self._last_folder=str(folder)
            self._last=time.monotonic()
        self.log(f'PROGRESS {done}/{total} last_completed={str(folder)!r}')

    def snapshot(self, force=False):
        with self._lock:
            idle=time.monotonic()-self._last
            stage,count,total,folder=self._stage,self._count,self._total,self._last_folder
        self.log(f'HEARTBEAT stage={stage} completed={count}/{total} '
                 f'no_progress_seconds={idle:.1f} last_completed={folder!r}')
        if force or idle>=self.warning_after:
            self.log(f'STALL_WARNING stage={stage} completed={count}/{total} '
                     f'no_progress_seconds={idle:.1f}; dumping parent Python thread stacks')
            try:
                with self.path.open('a',encoding='utf-8') as handle:
                    faulthandler.dump_traceback(file=handle,all_threads=True)
            except (OSError,RuntimeError,ValueError):
                pass

    def __enter__(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        self.log(f'SCAN_START version={__version__} session={self.session_id}')
        self._thread=threading.Thread(target=self._monitor,name='gh3-scan-diagnostics',daemon=True)
        self._thread.start()
        return self

    def _monitor(self):
        while not self._stop.wait(self.interval):
            self.snapshot()

    def __exit__(self, kind, value, tb):
        self._stop.set()
        if kind:self.log(f'SCAN_ERROR {kind.__name__}: {value!s}')
        self.log(f'SCAN_EXIT last_progress={self._count}/{self._total} stage={self._stage} session={self.session_id}')


def latest_session_bytes(path):
    """Return the latest marked scan and subsequent events, including GUI results.

    Older logs without session markers are retained in full. A snapshot may
    contain a partial final event if a worker is writing concurrently.
    """
    data=Path(path).read_bytes()
    offset=0
    latest=None
    for line in data.splitlines(keepends=True):
        if b' SCAN_START version=' in line and b' session=' in line:
            latest=offset
        offset+=len(line)
    return data if latest is None else data[latest:]
