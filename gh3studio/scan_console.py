"""Modeless live scan console and full-log Save As."""
from pathlib import Path
import shutil
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QPlainTextEdit,QFileDialog,QMessageBox,QCheckBox)
from . import scan_diagnostics

class ScanConsole(QDialog):
    def __init__(self,parent=None,path=None):
        super().__init__(parent)
        self.setWindowTitle('GH3 Chart Studio — Live Console')
        self.resize(880,560); self.setMinimumSize(570,340)
        self.path=Path(path) if path is not None else Path(scan_diagnostics.log_path())
        self._offset=0; self._remainder=b''
        outer=QVBoxLayout(self)
        self.status=QLabel('Console ready — no scan has started'); self.status.setWordWrap(True); outer.addWidget(self.status)
        self.output=QPlainTextEdit(); self.output.setReadOnly(True); self.output.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.output.document().setMaximumBlockCount(3500)
        self.output.setPlaceholderText('Live scanning events appear here. The log remains available when a scan stalls.')
        outer.addWidget(self.output,1)
        controls=QHBoxLayout(); self.details=QCheckBox('Show detailed worker events'); self.details.toggled.connect(self.reload); controls.addWidget(self.details); controls.addStretch(1)
        self.export_button=QPushButton('Export Log…'); self.export_button.clicked.connect(self.export_log); controls.addWidget(self.export_button)
        self.session_export_button=QPushButton('Export Latest Scan…'); self.session_export_button.clicked.connect(self.export_session); controls.addWidget(self.session_export_button)
        self.close_button=QPushButton('Close'); self.close_button.clicked.connect(self.hide); controls.addWidget(self.close_button); outer.addLayout(controls)
        self.timer=QTimer(self); self.timer.setInterval(600); self.timer.timeout.connect(self.refresh); self.timer.start(); self.reload()

    def reload(self):
        self.output.clear(); self._offset=0; self._remainder=b''
        try:
            size=self.path.stat().st_size
            begin=max(0,size-160000)
            if begin:
                with self.path.open('rb') as source:
                    source.seek(begin); source.readline(); begin=source.tell()
            self._offset=begin
        except FileNotFoundError:
            self.status.setText('No scan log yet. Start scanning to see live activity.'); return
        except OSError as exc:
            self.status.setText(f'Cannot read the scan log: {exc}'); return
        self.refresh()

    @staticmethod
    def _visible(line,details):
        return details or any(token in line for token in ('SCAN_START','STAGE folder-discovery','STAGE song-inspection','WORKER_START','THREAD_START','PROGRESS ','CHECKPOINT_RESTORED','SCAN_RETURN','SCAN_FINISHED','SONG_TIMEOUT','SCAN_WORKER_TIMEOUT','STAGE_SLOW','STALL_WARNING','STAGE_ERROR','POOL_RESTART','POOL_FALLBACK','SONG_SKIPPED','SCAN_RECOVERY_LIMIT_REACHED','SCAN_CANCEL_REQUESTED','SCAN_ERROR','SCAN_EXIT'))

    def refresh(self):
        try:
            size=self.path.stat().st_size
            if size<self._offset: self.reload(); return
            if size==self._offset: return
            with self.path.open('rb') as source:
                source.seek(self._offset); chunk=source.read(min(128000,size-self._offset))
            self._offset+=len(chunk); parts=(self._remainder+chunk).split(b'\n'); self._remainder=parts.pop()
            lines=[raw.decode('utf-8',errors='replace') for raw in parts]
            lines=[line for line in lines if self._visible(line,self.details.isChecked())]
            if lines:
                bar=self.output.verticalScrollBar(); follow=bar.value()>=bar.maximum()-8
                self.output.appendPlainText('\n'.join(lines))
                if follow: bar.setValue(bar.maximum())
            self.status.setText(f'Live diagnostic log · {size:,} bytes · ' + ('Detailed events' if self.details.isChecked() else 'Activity, warnings and errors') + ' · Auto-refreshing')
        except FileNotFoundError: self.status.setText('No scan log yet. Start scanning to see live activity.')
        except OSError as exc: self.status.setText(f'Cannot read the scan log: {exc}')

    def export_session(self):
        self.export_log(latest=True)

    def export_log(self, latest=False):
        if not self.path.is_file(): QMessageBox.information(self,'Export Log','No scan log exists yet.'); return
        destination,_=QFileDialog.getSaveFileName(self,'Export Scan Log',str(Path.home()/'GH3ChartStudio_scan_diagnostics.log'),'Log files (*.log);;Text files (*.txt);;All files (*)')
        if not destination: return
        try:
            dest=Path(destination)
            if dest.resolve()==self.path.resolve(): QMessageBox.information(self,'Export Log','The original log is already stored at that location.'); return
            if latest: dest.write_bytes(scan_diagnostics.latest_session_bytes(self.path))
            else: shutil.copyfile(self.path,dest)
        except OSError as exc: QMessageBox.warning(self,'Export failed',str(exc)); return
        self.status.setText(f'Log exported to {dest}')

    def closeEvent(self,event):
        event.ignore(); self.hide()
