"""Safety net for install-time test runs.

pytest's faulthandler_timeout (60 s) only prints a traceback; a hung test would
otherwise keep the installer waiting until the user cancels. If one test runs for
150 s, dump every thread's stack to the log and end the run with exit code 3, so
setup reports a clear failure instead of freezing.
"""
import faulthandler
import os
import sys
import threading

import pytest
import tempfile
from pathlib import Path

# Set before test collection, so imports and spawned workers are isolated too.
_test_data = tempfile.TemporaryDirectory(prefix='gh3studio-pytest-')
_original_data_env = {key: os.environ.get(key) for key in ('LOCALAPPDATA', 'APPDATA', 'XDG_CACHE_HOME')}
for _key in _original_data_env:
    _folder = Path(_test_data.name) / _key
    _folder.mkdir()
    os.environ[_key] = str(_folder)

# QSettings uses the Windows registry by default; keep default app settings in
# the same temporary test root as logs and checkpoints instead.
try:
    from PySide6.QtCore import QSettings
except ImportError:
    QSettings=None
if QSettings is not None:
    QSettings.setDefaultFormat(QSettings.Format.IniFormat)
    for scope in (QSettings.Scope.UserScope,QSettings.Scope.SystemScope):
        QSettings.setPath(QSettings.Format.IniFormat,scope,str(Path(_test_data.name)/'qt-settings'))

def pytest_unconfigure(config):
    for key, value in _original_data_env.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value
    _test_data.cleanup()

HANG_LIMIT_SECONDS = float(os.environ.get("GH3_TEST_HANG_LIMIT", "150"))


@pytest.fixture(autouse=True)
def _fail_fast_if_hung(request):
    capture = request.config.pluginmanager.getplugin('capturemanager')

    def give_up():
        try:
            capture.suspend_global_capture(in_=False)  # write to the real log, not pytest's buffer
        except Exception:
            pass
        sys.stderr.write(f'\n\nTEST HUNG for {HANG_LIMIT_SECONDS} s: {request.node.nodeid}\n'
                         'Stopping the test run so setup does not freeze. Thread stacks:\n')
        faulthandler.dump_traceback(file=sys.stderr, all_threads=True)
        sys.stderr.flush()
        sys.stdout.flush()
        os._exit(3)

    timer = threading.Timer(HANG_LIMIT_SECONDS, give_up)
    timer.daemon = True
    timer.start()
    yield
    timer.cancel()


@pytest.fixture(autouse=True)
def _dispose_closed_qt_windows():
    """Applies to EVERY test module (previously only modules that imported
    test_gui.dispose_closed_windows_on_gui_thread). Closed windows own media
    players; if their deferred deletion runs inside the NEXT test's wait loop
    while a worker thread is busy, Qt's FFmpeg backend teardown can deadlock with
    Python (seen in 0.16.5/0.16.6 install runs in tests/test_stems_gui.py, a new
    module that did not import the fixture). Flush deletion here, between tests.
    """
    yield
    if 'PySide6.QtWidgets' not in sys.modules:
        return
    import gc
    import time
    from PySide6.QtCore import QCoreApplication, QEvent
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance()
    if app is None:
        return
    for widget in QApplication.topLevelWidgets():
        busy = getattr(widget, 'busy', None)
        if callable(busy):
            deadline = time.monotonic() + 30
            while busy() and time.monotonic() < deadline:
                app.processEvents()
                time.sleep(0.01)
        widget.close()
        widget.deleteLater()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    app.processEvents()
    gc.collect()
    QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)


def pytest_configure(config):
    config.addinivalue_line('markers','real_export_prompt: show the real "Export to this folder?" prompt instead of accepting it')


@pytest.fixture(autouse=True)
def _accept_suggested_export_folder(request, monkeypatch):
    """Since 0.19.7.dev18 every export asks where to save first (a modal prompt).
    Tests accept the suggested folder unless marked real_export_prompt."""
    module = sys.modules.get('gh3studio.cleaner_gui')
    if module is not None and request.node.get_closest_marker('real_export_prompt') is None:
        monkeypatch.setattr(module.CleanerPanel, 'confirm_export_destination', lambda self, output, rows: output)
    yield
