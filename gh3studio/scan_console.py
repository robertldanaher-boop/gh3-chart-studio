"""One live scan console with explicit Save As export.

Reads the existing durable worker log without redirecting stdout or spawning a
terminal window. The view remains responsive when the scan worker is blocked.
"""
from pathlib import Path
import shutil
from PySide6.QtCore import QTimer, Qt
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QPlainTextEdit,
    QFileDialog, QMessageBox, QCheckBox,
)
from .scan_diagnostics import log_path

_INITIAL_TAIL=160_000
_READ_CHUNK=128_000


class ScanConsole(QDialog):
    def __init__(self,parent=None,path=None):
        super().__init__(parent)
        self.setWindowTitle('GH3 Chart Studio — Live Console')
        self.resize(880,560)
        self.setMinimumSize(570,340)
        self.path=Path(path) if path is not None else Path(log_path())
        self._offset=0
        self._remainder=b''
        self._size=0
        self._last_inode=None
        outer=QVBoxLayout(self)
        self.status=QLabel('Console ready — no scan has started')
        self.status.setWordWrap(True)
        outer.addWidget(self.status)
        self.output=QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.output.document().setMaximumBlockCount(3500)
        self.output.setPlaceholderText('Live scanning events appear here. The log remains available when a scan stalls.')
        outer.addWidget(self.output,1)
        controls=QHBoxLayout()
        self.details=QCheckBox('Show detailed worker events')
        self.details.setChecked(False)
        self.details.toggled.connect(self.reload)
        controls.addWidget(self.details)
        controls.addStretch(1)
        self.export_button=QPushButton('Export Log…')
        self.export_button.clicked.connect(self.export_log)
        controls.addWidget(self.export_button)
        self.close_button=QPushButton('Close')
        self.close_button.clicked.connect(self.hide)
        controls.addWidget(self.close_button)
        outer.addLayout(controls)
        self.timer=QTimer(self)
        self.timer.setInterval(600)
        self.timer.timeout.connect(self.refresh)
        self.timer.start()
        self.reload()

    def reload(self):
        self.output.clear()
        self._offset=0
        self._remainder=b''
        self._size=0
        if not self.path.is_file():
            self.status.setText('No scan log yet. Start scanning to see live activity.')
            return
        try:
            size=self.path.stat().st_size
            # Show the current session's tail, not every historical test run.
            begin=max(0,size-_INITIAL_TAIL)
            with self.path.open('rb') as source:
                source.seek(begin)
                data=source.read()
            if begin:
                nl=data.find(b'\n')
                if nl>=0:begin+=nl+1
            self._offset=begin
        except OSError as exc:
            self.status.setText(f'Cannot read the scan log: {exc}')
            return
        self.refresh()

    @staticmethod
    def _visible(line,details):
        if details:return True
        return any(token in line for token in (
            'SCAN_START','STAGE folder-discovery','STAGE song-inspection',
            'WORKER_START','THREAD_START','PROGRESS ',
            'CHECKPOINT_RESTORED','SCAN_RETURN','SCAN_FINISHED',
            'SONG_TIMEOUT','SCAN_WORKER_TIMEOUT','STAGE_SLOW',
            'STAGE_ERROR','POOL_RESTART','POOL_FALLBACK',
            'SONG_SKIPPED','SCAN_RECOVERY_LIMIT_REACHED',
            'SCAN_CANCEL_REQUESTED','SCAN_ERROR','SCAN_EXIT',
        ))

    def refresh(self):
        try:
            stat=self.path.stat()
            if stat.st_size<self._offset:
                self.reload()
                return
            if stat.st_size==self._offset:
                return
            with self.path.open('rb') as source:
                source.seek(self._offset)
                chunk=source.read(min(_READ_CHUNK,stat.st_size-self._offset))
            self._offset+=len(chunk)
            data=self._remainder+chunk
            parts=data.split(b'\n')
            self._remainder=parts.pop()
            show_details=self.details.isChecked()
            output=[]
            for raw in parts:
                line=raw.decode('utf-8',errors='replace')
                if self._visible(line,show_details):output.append(line)
            if output:
                bar=self.output.verticalScrollBar()
                follow=bar.value()>=bar.maximum()-8
                self.output.appendPlainText('\n'.join(output))
                if follow:bar.setValue(bar.maximum())
            self._size=stat.st_size
            self.status.setText(f'Live diagnostic log · {stat.st_size:,} bytes · '
                                + ('Detailed events' if show_details else 'Activity, warnings and errors')
                                + ' · Auto-refreshing')
        except FileNotFoundError:
            self.status.setText('No scan log yet. Start scanning to see live activity.')
        except OSError as exc:
            self.status.setText(f'Cannot read the scan log: {exc}')

    def export_log(self):
        """Save the full original diagnostic log at the user's chosen location."""
        if not self.path.is_file():
            QMessageBox.information(self,'Export Log','No scan log exists yet.')
            return
        default_name='GH3ChartStudio_scan_diagnostics.log'
        destination,_=QFileDialog.getSaveFileName(
            self,'Export Scan Log',str(Path.home()/default_name),
            'Log files (*.log);;Text files (*.txt);;All files (*)')
        if not destination:return
        try:
            dest=Path(destination)
            if dest.resolve()==self.path.resolve():
                QMessageBox.information(self,'Export Log','The original log is already stored at that location.')
                return
            shutil.copyfile(self.path,dest)
        except OSError as exc:
            QMessageBox.warning(self,'Export failed',str(exc))
            return
        self.status.setText(f'Log exported to {dest}')

    def closeEvent(self,event):
        # Hide rather than destroy; a stalled scan must not lose its console.
        event.ignore()
        self.hide()
