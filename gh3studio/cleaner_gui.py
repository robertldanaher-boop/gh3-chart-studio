"""Guided review queue for one song folder or a recursive collection."""
import json
from pathlib import Path
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices,QColor,QBrush,QAction,QStandardItem
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QTableWidget,QTableWidgetItem,QTextEdit,QCheckBox,QFileDialog,QDialog,QFormLayout,QLineEdit,QDialogButtonBox,QScrollArea,QSplitter,QHeaderView,QComboBox,QTabWidget,QSizePolicy,QMenu)
from .cleaner import PROCESS_MIN_SONGS,reinspect_collection,scan_charts,discover_charts,inspect_groups,inspect_chart,export_cleaned,normalize_source_roots,mark_duplicates,export_destinations,audio_plan,planned_song_info_changes
from .model import ChartError
from .song_identity import FIELDS
from .appearance import primary
from .song_queue_view import SongQueueTable
from .scan_diagnostics import ScanDiagnostics
from .gh3_profile import high_note_count_root, over_limit_gems


# Errors and planned repairs are both needed: unchecking a previously
# approved option must restore the original blocked result as well.
def compatibility_affected(row, option):
    error_tests={
        'strip_guitar_sysex':lambda e:'Guitar SysEx mechanics' in e,
        'neutralize_odd_meters':lambda e:'Time signature' in e and 'x/4 equivalent' in e,
        'reduce_dense':lambda e:'GH3 Wii fret gems over 3500' in e,
    }
    actions={
        'strip_guitar_sysex':'remove unsupported guitar MIDI SysEx',
        'neutralize_odd_meters':'neutralize unsupported meter to 4/4',
        'reduce_dense':'reduce high-density GH3 Wii track',
    }
    return (any(error_tests[option](str(e)) for e in row.get('errors',[]))
            or any(change.get('action')==actions[option] for change in row.get('changes',[]))
            or (option=='neutralize_odd_meters' and bool(row.get('meter_test'))))


def issue_category(row):
    """Stable grouping without changing logical row indexes or source identity."""
    errors=' '.join(row.get('errors',[])).casefold()
    if row.get('duplicate_of'):return (8,'Duplicate')
    if 'missing name:' in errors or 'missing artist:' in errors:return (0,'Metadata required')
    if 'guitar sysex mechanics' in errors:return (1,'Queued for SysEx review')
    if row.get('meter_test') or ('time signature' in errors and 'x/4 equivalent' in errors):return (2,'Time signature review')
    if 'audio' in errors:return (3,'Audio required')
    if 'source track available' in errors:return (4,'Source difficulty required')
    if errors:return (5,'Action needed')
    if row.get('high_note_count_test'):return (6,'High note count test')
    return (7,'Ready')


SPECIAL_ACTIONS={
    'remove unsupported guitar MIDI SysEx':'MIDI SysEx removed',
    'reduce high-density GH3 Wii track':'notes reduced for the Wii limit',
}
# Automatic by default ("Automatically correct incompatible time signatures"), so
# not special handling; still its own group in "Select by issue".
NOTABLE_ACTIONS={
    'neutralize unsupported meter to 4/4':'time signature converted',
    'experimental meter conversion':'time signature converted',
    'recompute meter-dependent HOPO intent':'time signature converted',
}


def special_handling(row):
    """Why a song needs special handling or a test before a normal export, or ''.

    "Ready only" checks just the songs where this is empty: they export with
    routine cleanup alone. Everything else needs a fix, a decision or an
    in-game test first.
    """
    if row.get('duplicate_of'):return 'duplicate'
    if row.get('meter_test'):return 'time-signature test'
    if row.get('errors') or ('song' in row and row['song'] is None):return 'needs action'
    if row.get('high_note_count_test'):return 'high note count test'
    for change in row.get('changes',[]):
        reason=SPECIAL_ACTIONS.get(change.get('action'))
        if reason:return reason
    return ''


READY_GROUP='Ready, no special handling'
MISSING_MEDIUM_GROUP='Missing Medium'


def selection_group(row):
    """The issue type a song is listed under in "Select by issue"."""
    category=issue_category(row)[1]
    if category!='Ready':return category
    reason=special_handling(row) or next((NOTABLE_ACTIONS[c['action']] for c in row.get('changes',[]) if c.get('action') in NOTABLE_ACTIONS),'')
    return f'Ready · {reason}' if reason else READY_GROUP


def selection_groups(row):
    """Missing Medium is an additional issue, not a replacement for blockers."""
    groups=[selection_group(row)]
    if row.get('missing_medium') and not row.get('duplicate_of'):
        groups.append(MISSING_MEDIUM_GROUP)
    return groups


class ReviewWindow(QDialog):
    """A separate, resizable window holding a panel's review list."""
    def __init__(self,panel):
        super().__init__(panel.window(),Qt.Window|Qt.WindowMinMaxButtonsHint|Qt.WindowCloseButtonHint)
        self.panel=panel
        self.setWindowTitle(('Prepare songs' if panel.four_fret else 'Clean only')+' — review list')
        QVBoxLayout(self).setContentsMargins(10,10,10,10)
    def closeEvent(self,event):
        self.panel.dock_queue(from_window=True);super().closeEvent(event)


class CleanerPanel(QWidget):
    def __init__(self,owner,four_fret=False):
        super().__init__();self.four_fret=four_fret;self.owner=owner;self.rows=[];self.root=None;self.last_output=None;self.song_info_rows=[];self.scan_metrics={}
        # One review session per window: both workspaces share file hashes and folder
        # searches, so switching between Prepare songs and Clean only, or changing an
        # option, never repeats work on unchanged files. Export always rehashes.
        if not hasattr(owner,'collection_session'):
            from .persistent_fingerprints import default_cache
            owner.collection_session={'hashes':default_cache(),'discoveries':{}}
        self.session=owner.collection_session;self.fingerprint_cache=self.session['hashes']
        self._compatibility_pending=None
        self._applied_options=None;self._adopted_pending=False;self._shared_corrections={}
        self.metadata_suggestions={};self.metadata_lookup_outcomes={}
        from .workspace import StepStrip,heading
        outer=QVBoxLayout(self);outer.setContentsMargins(18,14,18,14);outer.setSpacing(8)
        self.workflow_heading=heading(
            'PREPARE SONGS — Preserve and fill missing difficulties' if four_fret
            else 'CLEAN ONLY — Keep existing difficulties',
            'Preserves existing difficulties and fills missing tracks from the hardest authored source. Changes only exported copies.' if four_fret
            else 'Cleans GH3 Wii compatibility; optionally generate missing Medium only. Original files remain untouched.')
        outer.addWidget(self.workflow_heading)
        self.bulk_source=QComboBox();self.bulk_source.addItems(['Expert then Hard','Expert','Hard'])
        self.bulk_sustains=QCheckBox('Preserve Orange sustains (legacy modes)');self.bulk_sustains.setChecked(True)
        if four_fret:
            # Hidden stacked pages also contribute their minimum width to the window.
            # Keep this explanation wrappable with Windows fonts and larger text.
            self.bulk_source_hint=QLabel('Automatic Medium + Easy generation — missing tracks only; hardest available authored source')
            self.bulk_source_hint.setObjectName('bulkSourceHint');self.bulk_source_hint.setWordWrap(True)
            # A wrapped label must not shrink below its height-for-width hint.
            self.bulk_source_hint.setSizePolicy(QSizePolicy.Preferred,QSizePolicy.Minimum)
            self.bulk_source.currentIndexChanged.connect(self.settings_changed);self.bulk_sustains.toggled.connect(self.settings_changed)
        else:self.bulk_source.hide();self.bulk_sustains.hide()
        self.steps=StepStrip(['Choose songs','Review','Export']);outer.addWidget(self.steps)
        scroll=QScrollArea();scroll.setWidgetResizable(True);outer.addWidget(scroll,1)
        body=QWidget();scroll.setWidget(body);content=QVBoxLayout(body);content.setContentsMargins(0,0,8,0);content.setSpacing(8)
        if four_fret:
            content.addWidget(self.bulk_source_hint);self.bulk_source.hide();self.bulk_sustains.hide()
        self.sysex_cleanup=QCheckBox('Allow reviewed MIDI SysEx removal')
        self.sysex_cleanup.setToolTip('Opt in to remove unsupported guitar SysEx messages in MIDI input. Note timing is retained, but special gameplay mechanics may be lost.')
        self.sysex_cleanup.toggled.connect(self.settings_changed)
        content.addWidget(self.sysex_cleanup)
        self.odd_meter_cleanup=QCheckBox('Automatically correct incompatible time signatures')
        self.odd_meter_cleanup.setChecked(True)
        self.odd_meter_cleanup.setToolTip('Exact quarter-note equivalents are always used when possible. By default, other valid incompatible meters become 4/4; note ticks and BPM are retained. Gameplay effects remain unverified. Uncheck to set these charts aside for A/B testing.')
        self.odd_meter_cleanup.toggled.connect(self.settings_changed)
        content.addWidget(self.odd_meter_cleanup)
        density_notice=QLabel('Over 3,500 fret gems: preserve notes and export to a separate High Note Count Tests folder.')
        density_notice.setWordWrap(True)
        content.addWidget(density_notice)
        self.open_note_mode=QComboBox()
        from .editing import OPEN_NOTE_CHOICES
        for label,value in OPEN_NOTE_CHOICES:
            self.open_note_mode.addItem(label,value)
        self.open_note_mode.setToolTip('Replace unsupported chart open gems at their original ticks. Existing fretted onsets take priority; sustain repairs are reviewed. HOPO preference is modeled, not guaranteed in-game. MIDI requires the explicit [ENHANCED_OPENS] tag; unrecognized encodings are not guessed.')
        self.open_note_mode.currentIndexChanged.connect(self.settings_changed)
        content.addWidget(QLabel('Note replacement policy'));content.addWidget(self.open_note_mode)
        self.keep_audio=QCheckBox('Keep original song audio when possible (faster, no quality loss)')
        self.keep_audio.setChecked(True)
        self.keep_audio.setToolTip('An Ogg Vorbis recording that needs no timing change is copied byte-for-byte. '
                                   'Its title/artist tags are then left as they are; GH3 and TheGHOST do not read them. '
                                   'Turn off to re-encode every song so its tags match the song details.')
        self.keep_audio.toggled.connect(self.audio_setting_changed)
        content.addWidget(self.keep_audio)
        self.apply_settings_button=QPushButton('Apply settings & update review')
        self.apply_settings_button.setToolTip('Apply all changed chart settings in one operation. No new folder search.')
        self.apply_settings_button.clicked.connect(self.apply_settings)
        self.apply_settings_button.setEnabled(False)
        row=QHBoxLayout();content.addLayout(row)
        self.scan_button=QPushButton('Choose song collection / parent folder…');self.scan_button.clicked.connect(self.browse);row.addWidget(self.scan_button)
        self.source_label=QLabel('Select the top-level collection folder; all nested song subfolders are searched.' if four_fret else 'Drop a parent collection folder here; nested subfolders are scanned recursively.');self.source_label.setObjectName('muted');self.source_label.setWordWrap(True);row.addWidget(self.source_label,1)
        self.add_source_button=QPushButton('Add another source folder…');self.add_source_button.clicked.connect(self.add_source)
        self.add_source_button.setToolTip('Add more song folders to this review. Each one is searched with all its subfolders; songs found in more than one source are listed once.')
        row.addWidget(self.add_source_button)
        self.cancel_button=QPushButton('Cancel');self.cancel_button.clicked.connect(owner.cancel);row.addWidget(self.cancel_button)
        # The review list and its tools live in one widget so it can pop out
        # into its own resizable window for large batches (dev19).
        self.queue_area=QWidget();queue=QVBoxLayout(self.queue_area);queue.setContentsMargins(0,0,0,0);queue.setSpacing(8)
        content.addWidget(self.queue_area,1)
        self.queue_placeholder=QWidget();placeholder=QHBoxLayout(self.queue_placeholder);placeholder.setContentsMargins(0,0,0,0)
        placeholder.addWidget(QLabel('The review list is open in its own window.'),1)
        self.dock_button=QPushButton('Dock List');self.dock_button.clicked.connect(self.dock_queue);placeholder.addWidget(self.dock_button)
        content.addWidget(self.queue_placeholder);self.queue_placeholder.hide();self.review_window=None
        header=QHBoxLayout();queue.addLayout(header)
        title=QLabel('Song List');title.setStyleSheet('font-weight: bold;')
        header.addWidget(title);header.addStretch(1)
        header.addWidget(self.apply_settings_button)
        self.song_actions_button=QPushButton('Song actions…')
        self.song_actions_button.setToolTip('Edit, locate, synchronize, recheck, or save a report. Also available by right-clicking a song.')
        self.song_actions_button.clicked.connect(self.open_song_actions)
        header.addWidget(self.song_actions_button)
        self.pop_out_button=QPushButton('Pop Out')
        self.pop_out_button.setToolTip('Open the song list in a separate resizable window. Close or Dock List to return.')
        self.pop_out_button.setAccessibleName('Pop out song list')
        self.pop_out_button.clicked.connect(self.toggle_queue_window)
        header.addWidget(self.pop_out_button)
        self.generate_medium=QCheckBox('Generate challenging Medium for missing songs')
        self.generate_medium.setToolTip('Only missing Medium tracks are generated from the hardest authored difficulty (Expert, Hard, then Easy). Existing Medium and other difficulties retain their normal cleanup. Apply settings to review before exporting.')
        self.generate_medium.toggled.connect(self.settings_changed)
        queue.addWidget(self.generate_medium);self.generate_medium.hide()
        row=QHBoxLayout();queue.addLayout(row)
        self.search=QLineEdit();self.search.setPlaceholderText('Find a song or artist…')
        # Text boxes would swallow a dropped folder as typed text (hiding every row or
        # replacing the output path); let the drop reach the window, which scans it.
        self.search.setAcceptDrops(False);self.search.textChanged.connect(self.filter_rows);row.addWidget(self.search,1)
        self.filter=QComboBox();self.filter.addItems(['All songs','Needs help','Ready','Duplicates','Time signature tests','High note count tests','Metadata required','SysEx review','Audio required','Missing Medium']);self.filter.currentIndexChanged.connect(self.filter_changed);self.filter.setToolTip('View only: filter the list without changing checked songs.');row.addWidget(self.filter)
        self.select_all=QPushButton('Select all');self.select_all.clicked.connect(lambda:self.set_checked(True));row.addWidget(self.select_all)
        self.select_ready=QPushButton('Ready only');self.select_ready.clicked.connect(lambda:self.set_checked(True,ready_only=True));row.addWidget(self.select_ready)
        self.select_ready.setToolTip('Check only songs that export with routine cleanup. Leaves out songs that need a fix, duplicates, and songs '
                                     'with special handling (time-signature or high-note-count tests, SysEx removal, time-signature conversion).')
        self.select_none=QPushButton('Clear');self.select_none.clicked.connect(lambda:self.set_checked(False));row.addWidget(self.select_none)
        row=QHBoxLayout();queue.addLayout(row)
        row.addWidget(QLabel('Select by issue'))
        self.select_issue=QComboBox();self.select_issue.setToolTip('Check only the songs with one kind of issue and show just those, to work through one fix at a time.')
        self.select_issue.activated.connect(self.issue_group_chosen);row.addWidget(self.select_issue,1);self.select_issue.setEnabled(False)
        self.group_view=None
        self.selection_summary=QLabel();self.selection_summary.setObjectName('muted');self.selection_summary.setWordWrap(True);queue.addWidget(self.selection_summary)
        split=QSplitter(Qt.Horizontal);split.setMinimumHeight(220);split.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Ignored);queue.addWidget(split,1);self.queue_split=split
        self.table=SongQueueTable(0,5);self.table.setHorizontalHeaderLabels(['Use','Song','Artist','Status / action needed','Source'])
        self.table.setColumnHidden(4,True);self.table.verticalHeader().hide();self.table.verticalHeader().setDefaultSectionSize(36);self.table.setAlternatingRowColors(True);self.table.setShowGrid(False)
        self.table.setColumnWidth(0,44);self.table.setColumnWidth(1,175);self.table.setColumnWidth(2,120)
        self.table.horizontalHeader().setSectionResizeMode(3,QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows);self.table.setSelectionMode(QTableWidget.SingleSelection);self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.currentCellChanged.connect(self.show_details);self.table.setMinimumHeight(125);split.addWidget(self.table)
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.song_context_menu)
        self.table.cellDoubleClicked.connect(self.open_issue)
        self.table.horizontalHeader().sectionClicked.connect(self.sort_queue_by_column)
        self.detail_tabs=QTabWidget();self.detail_tabs.setMinimumHeight(90);split.addWidget(self.detail_tabs)
        self.details=QTextEdit();self.details.setReadOnly(True);self.detail_tabs.addTab(self.details,'Selected song')
        # Every song-info edit across the whole queue in one place (title/artist
        # prefixes, audio tags filled from song details, blank tags removed).
        self.song_info=QTableWidget(0,5);self.song_info.setHorizontalHeaderLabels(['Song','Field','Was','Will be','Why'])
        self.song_info.verticalHeader().hide();self.song_info.setEditTriggers(QTableWidget.NoEditTriggers);self.song_info.setSelectionBehavior(QTableWidget.SelectRows)
        self.song_info.setWordWrap(True);self.song_info.horizontalHeader().setSectionResizeMode(4,QHeaderView.Stretch)
        self.song_info.setToolTip('All song-info edits for every scanned song. Click a row to open that song; use Edit song details… to change a value.')
        self.song_info.cellClicked.connect(self.open_song_info_row);self.detail_tabs.addTab(self.song_info,'Song info changes')
        self.metadata_review=QTableWidget(0,5)
        self.metadata_review.setHorizontalHeaderLabels(['Original folder','Filename','Song title *','Artist *','Evidence / confidence'])
        self.metadata_review.verticalHeader().hide()
        self.metadata_review.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.metadata_review.setToolTip('Edit missing title/artist here. Original source folder and filename are shown; hover for full path.')
        self.metadata_page=QWidget();metadata_layout=QVBoxLayout(self.metadata_page);metadata_layout.setContentsMargins(0,0,0,0)
        metadata_layout.addWidget(self.metadata_review,1)
        self.detail_tabs.addTab(self.metadata_page,'Metadata review')
        self.metadata_review_rows=[]
        self.metadata_apply=QPushButton('Apply metadata corrections')
        self.metadata_apply.clicked.connect(self.apply_metadata_review)
        metadata_actions=QVBoxLayout();metadata_layout.addLayout(metadata_actions)
        self.metadata_hint=QLabel();self.metadata_hint.setWordWrap(True);self.metadata_hint.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Preferred);self.metadata_hint.setObjectName('muted');metadata_actions.addWidget(self.metadata_hint)
        metadata_actions.addWidget(self.metadata_apply)
        self.metadata_local=QPushButton('Identify from filenames');self.metadata_local.clicked.connect(lambda: self.identify_metadata(False));metadata_actions.addWidget(self.metadata_local)
        self.metadata_lookup=QPushButton('Verify metadata online…');self.metadata_lookup.clicked.connect(lambda: self.identify_metadata());metadata_actions.addWidget(self.metadata_lookup)
        self.metadata_ledger=QPushButton('Export metadata ledger…');self.metadata_ledger.clicked.connect(self.export_metadata_ledger);metadata_actions.addWidget(self.metadata_ledger)
        self.results=QTextEdit();self.results.setReadOnly(True);self.results.setPlainText('Your cleanup results and log location will appear here.');self.detail_tabs.addTab(self.results,'Results')
        split.setSizes([640,330]);split.setStretchFactor(0,2);split.setStretchFactor(1,1)
        # One set of actions is shared by the toolbar menu and the right-click menu.
        self.metadata_action=QAction('Edit song metadata…',self);self.metadata_action.triggered.connect(self.edit_metadata)
        self.audio_action=QAction('Locate audio…',self);self.audio_action.triggered.connect(self.choose_audio)
        self.chart_action=QAction('Choose chart…',self);self.chart_action.triggered.connect(self.choose_chart)
        self.sync_action=QAction('Timing tools…',self);self.sync_action.triggered.connect(self.review_sync)
        self.sync_action.setToolTip('song.ini delay is applied automatically; use this only to override it.')
        self.save_report=QAction('Save scan report…',self);self.save_report.triggered.connect(self.save_scan_report)
        row=QHBoxLayout();outer.addLayout(row);row.addWidget(QLabel('Save to'))
        self.output_path=QLineEdit();self.output_path.setPlaceholderText('Existing exports here will be updated');self.output_path.setAcceptDrops(False);row.addWidget(self.output_path,1)
        self.output_button=QPushButton('Change…');self.output_button.clicked.connect(self.choose_output);row.addWidget(self.output_button)
        self.approve=QCheckBox('Apply the reviewed conversion and repairs' if four_fret else 'Apply the cleanup changes I reviewed');self.approve.setToolTip('All guitar difficulties are cleaned. Check the selected-song details for sustain repairs and removed markers.');outer.addWidget(self.approve)
        self.approval_hint=QLabel();self.approval_hint.setWordWrap(True);self.approval_hint.setObjectName('muted');outer.addWidget(self.approval_hint)
        self.approve.toggled.connect(self.approval_changed)
        self.status=QLabel('Step 1 · Choose a folder. Charts, audio and metadata are matched inside each song folder.');self.status.setWordWrap(True);self.status.setObjectName('nextStep');outer.addWidget(self.status)
        row=QHBoxLayout();outer.addLayout(row)
        self.open_output=QPushButton('Open exported results');self.open_output.clicked.connect(self.open_folder);row.addWidget(self.open_output)
        self.retry_scan=QPushButton('Resume / Retry Failed Songs')
        self.retry_scan.setToolTip('Reuse saved successful inspections and recheck unfinished or failed song folders. Originals are unchanged.')
        self.retry_scan.clicked.connect(self.resume_scan)
        self.retry_scan.hide();row.addWidget(self.retry_scan)
        # Offered when checked songs are blocked: export the rest and record why the others were skipped.
        self.skip_button=QPushButton('Skip blocked songs and export the rest');self.skip_button.clicked.connect(self.skip_blocked_and_export)
        self.skip_button.setToolTip('Blocked songs are not exported; each one and its reason is listed in Results and cleanup.log.')
        self.skip_button.hide();row.addWidget(self.skip_button)
        test_row=QHBoxLayout();outer.addLayout(test_row)
        self.test_export_button=QPushButton('Export reviewed fixes for testing')
        self.test_export_button.setToolTip('Export only checked songs with reviewed MIDI SysEx, odd-meter or high-density fixes into a separate compatibility-test folder. Normal exports are untouched.')
        self.test_export_button.clicked.connect(self.export_reviewed_tests)
        test_row.addWidget(self.test_export_button)
        self.meter_test_button=QPushButton('Export time-signature tests')
        self.meter_test_button.clicked.connect(self.export_time_signature_tests)
        self.meter_test_button.hide();test_row.addWidget(self.meter_test_button)
        test_row.addStretch(1)
        self.export_button=QPushButton('Start cleaning');primary(self.export_button);self.export_button.clicked.connect(self.browse_export);row.addWidget(self.export_button,1)
        self.table.itemChanged.connect(self.selection_changed);self.selection_changed();self.update_settings_gate()
        self.session.setdefault('compatibility_preferences',{})
        for name in ('sysex_cleanup','odd_meter_cleanup','open_note_mode','keep_audio'):
            widget=getattr(self,name)
            if name in self.session['compatibility_preferences']:
                self.set_shared_widget(name,self.session['compatibility_preferences'][name])
            signal=widget.currentIndexChanged if name=='open_note_mode' else widget.toggled
            signal.connect(lambda value,n=name:self.share_compatibility_preference(n))
    def set_shared_widget(self,name,value):
        widget=getattr(self,name)
        old=widget.blockSignals(True)
        try:
            if name=='open_note_mode':widget.setCurrentIndex(widget.findData(value))
            else:widget.setChecked(bool(value))
        finally:widget.blockSignals(old)
    def share_compatibility_preference(self,name):
        widget=getattr(self,name)
        value=widget.currentData() if name=='open_note_mode' else widget.isChecked()
        self.session['compatibility_preferences'][name]=value
        other=getattr(self.owner,'cleaner' if self.four_fret else 'adapt',None)
        other=getattr(other,'bulk',other)
        if other is None or other is self:return
        other.set_shared_widget(name,value)
        if name=='keep_audio':other.audio_setting_changed()
        else:other.settings_changed()
    def sort_queue_by_column(self,column):
        # Sort the proxy, never the source rows or the vertical header.
        if column not in (1,2,3):return
        def key(i):
            row=self.rows[i]
            if column==3:return (issue_category(row)[0],row['metadata'].get('Name','').casefold(),i)
            return (row['metadata'].get('Name' if column==1 else 'Artist','').casefold(),i)
        self.table.sort_source_rows(sorted(range(len(self.rows)),key=key))
    def open_song_actions(self):
        if self.owner.busy():return
        menu=self.build_song_menu(self.selected())
        menu.exec(self.song_actions_button.mapToGlobal(self.song_actions_button.rect().bottomLeft()))
        menu.deleteLater()

    def song_context_menu(self,pos):
        index=self.table.indexAt(pos)
        if self.owner.busy():return
        source=self.table.source_index(index)
        if source.isValid():self.table.selectRow(source.row())
        menu=self.build_song_menu(source.row() if source.isValid() else None,include_dock=True)
        menu.exec(self.table.viewport().mapToGlobal(pos))
        menu.deleteLater()

    def build_song_menu(self,index,include_dock=False):
        """Both entry points expose the same actions, with a single enabled state."""
        menu=QMenu(self)
        if include_dock:
            menu.addAction('Dock List' if self.review_window else 'Pop Out Song List',self.toggle_queue_window)
            menu.addSeparator()
        if index is not None:
            row=self.rows[index]
            for action in (self.metadata_action,self.audio_action,self.chart_action,self.sync_action):
                menu.addAction(action)
            recheck=menu.addAction('Recheck this song',lambda:self.recheck(index))
            recheck.setEnabled(not self.settings_pending())
            menu.addSeparator()
            menu.addAction('Open source folder',lambda:QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(row['path']).parent))))
            from PySide6.QtWidgets import QApplication
            menu.addAction('Copy source path',lambda:QApplication.clipboard().setText(row['path']))
            menu.addAction('Copy issue details',lambda:QApplication.clipboard().setText('\n'.join(row['errors']+row['warnings'])))
            if any(c.get('field')=='Time signature' for c in row['changes']) or row.get('meter_test'):
                menu.addAction('Review time signature changes…',lambda:self.review_meter_details(index))
            if issue_category(row)[0]==1:
                menu.addAction('Enable reviewed SysEx removal',lambda:self.sysex_cleanup.setChecked(True))
            if row.get('meter_test'):
                menu.addAction('Enable reviewed odd-meter correction',lambda:self.odd_meter_cleanup.setChecked(True))
            menu.addSeparator()
        menu.addAction(self.save_report)
        return menu
    def review_meter_details(self,index):
        row=self.rows[index]
        dialog=QDialog(self);dialog.setWindowTitle('Time signature compatibility review')
        layout=QVBoxLayout(dialog)
        intro=QLabel('Meter changes alter bar grouping, not the BPM map or note timing. The 4/4 fallback has not been verified in Wii gameplay.')
        intro.setWordWrap(True);layout.addWidget(intro)
        source=QLabel(row['path']);source.setWordWrap(True);layout.addWidget(source)
        review=QTextEdit();review.setReadOnly(True);layout.addWidget(review)
        lines=[f"Tick {c.get('tick','?')}: {c.get('from','?')} → {c.get('to','?')} | {c.get('reason','')}" for c in row['changes'] if c.get('field')=='Time signature']
        lines+=['Unresolved: '+str(m) for m in row.get('meter_test',[])]
        review.setPlainText('\n'.join(lines) or 'No meter changes recorded.')
        buttons=QDialogButtonBox(QDialogButtonBox.Close);buttons.rejected.connect(dialog.reject);layout.addWidget(buttons)
        dialog.resize(560,350);dialog.exec()
    def open_issue(self,index,column):
        if self.owner.busy() or self.settings_pending():return
        self.table.selectRow(index)
        category=issue_category(self.rows[index])[0]
        if category==0:self.edit_metadata()
        elif category==3:self.choose_audio()
        elif category==1:self.sysex_cleanup.setChecked(True)
        elif category==2:self.review_meter_details(index)
    def export_metadata_ledger(self):
        from .metadata_intelligence import Ledger
        path,_=QFileDialog.getSaveFileName(self,'Save metadata correction ledger','GH3_metadata_ledger.csv','CSV (*.csv)')
        if not path:return
        try:
            Ledger().export_csv(path);self.status.setText('Metadata ledger saved: '+path)
        except Exception as exc:self.status.setText('Could not export metadata ledger: '+str(exc))
    def identify_metadata(self,online=True):
        if not self.require_metadata_review():return
        from .metadata_intelligence import Ledger,MusicBrainz,identify,candidates
        from PySide6.QtWidgets import QMessageBox
        targets=[(i,r) for i,r in enumerate(self.rows) if not r.get('duplicate_of') and not r.get('manual_metadata') and (issue_category(r)[0]==0 or candidates(r))]
        # Restrict online searches to unresolved metadata and plausible reversed pairs.
        from .metadata_intelligence import identity_key,source_pairs
        targets=[(i,r) for i,r in targets if issue_category(r)[0]==0 or any(identity_key(*pair)==identity_key(r['metadata'].get('Name'),r['metadata'].get('Artist')) for _,pair in source_pairs(r))]
        if not targets:self.status.setText('No unresolved or suspicious metadata to identify.');return
        if online and QMessageBox.question(self,'Online metadata identification',f'Assess {len(targets)} unresolved or suspicious song identities using filenames, folders, chart metadata and MusicBrainz? Only candidate artist/title text is sent. No audio or source paths are uploaded. Filename estimates and online matches require review.')!=QMessageBox.Yes:return
        self.start_metadata_lookup(targets,online) if not online else self.start_metadata_lookup(targets)

    def start_metadata_lookup(self,targets,online=True):
        from .metadata_intelligence import Ledger,MusicBrainz,identify,candidates,title_candidates,local_suggestion,filename_review_suggestion
        ledger=Ledger()
        client=self.session.get('metadata_client')
        if client is None or client.ledger.path!=ledger.path:
            client=MusicBrainz(ledger);self.session['metadata_client']=client
        client.reset_stats()
        def work(cancel):
            import time
            started=time.monotonic()
            results=[];outcomes={};failure='';processed=0
            for i,row in targets:
                if cancel():break
                if not failure:
                    try:
                        suggestion=identify(row,ledger,client if online else None,cancel)
                    except (OSError,ValueError) as exc:
                        failure=(type(exc).__name__+': '+str(exc)).replace('\n',' ')[:240]
                        ledger.record(row,{'method':failure},'online lookup interrupted')
                if failure:
                    suggestion=ledger.approved(row) or local_suggestion(row) or filename_review_suggestion(row)
                    if not suggestion:
                        ledger.record(row,{'method':failure},'not checked — service unavailable')
                        processed+=1
                        if self.owner.worker:self.owner.worker.progress.emit(processed,len(targets),Path(row['path']).parent.name)
                        continue
                if cancel():break
                if suggestion:
                    ledger.record(row,suggestion,'suggested')
                    results.append((i,suggestion));outcomes[i]='Unverified filename estimate — verify artist and title' if suggestion['method'].startswith('Unverified') else 'Match found — review and apply'
                else:
                    ledger.record(row,{},'unresolved')
                    outcomes[i]='No unique exact match — verify online or enter title and artist manually' if candidates(row) or title_candidates(row) else 'Not enough identifying information — enter title and artist manually'
                processed+=1
                if self.owner.worker:self.owner.worker.progress.emit(processed,len(targets),Path(row['path']).parent.name)
            return results,outcomes,failure,dict(client.stats,elapsed=round(time.monotonic()-started,1))
        def ready(result):
            results,outcomes,failure,stats=result
            self.owner.log_line('METADATA_LOOKUP_STATS '+str(stats))
            self.metadata_suggestions.update(results)
            for i in outcomes:
                if outcomes[i].startswith(('No unique','Not enough')):self.metadata_suggestions.pop(i,None)
            self.metadata_lookup_outcomes.update(outcomes)
            if failure:
                self.owner.log_line('METADATA_LOOKUP_STOPPED '+failure)
                for i,_ in targets:
                    if i not in outcomes:self.metadata_lookup_outcomes[i]='Not checked — online service error: '+failure
            self.render_metadata_review()
            self.detail_tabs.setCurrentWidget(self.metadata_page)
            unresolved=len(outcomes)-len(results)
            estimates=sum(s['method'].startswith('Unverified') for _,s in results)
            self.status.setText(f'{len(results)-estimates} matched; {unresolved} unresolved; {len(targets)-len(outcomes)} not checked. '
                                +(f'{estimates} unverified filename estimate(s) — verify before applying. ' if estimates else '')
                                +'Review matched values and click Apply metadata corrections. Unresolved songs still need a title and artist.'
                                +(f" {stats['requests']} network request(s), {stats['retries']} retries, {stats['cache_hits']} cache hits, {stats['elapsed']:g}s.")
                                +(' Online lookup stopped: '+failure+'. Completed results retained; retry lookup when the service is available.' if failure else ''))
        self.owner.run_job('Identifying song metadata…',work,ready,True)
    def render_metadata_review(self):
        self.metadata_review_rows=[i for i,r in enumerate(self.rows) if issue_category(r)[0]==0 or i in getattr(self,'metadata_suggestions',{})]
        table=self.metadata_review
        table.setRowCount(len(self.metadata_review_rows))
        for line,i in enumerate(self.metadata_review_rows):
            row=self.rows[i];path=Path(row['path'])
            suggestion=getattr(self,'metadata_suggestions',{}).get(i,{})
            outcome=getattr(self,'metadata_lookup_outcomes',{}).get(i,'')
            for col,value in enumerate((path.parent.name,path.name,suggestion.get('Name',row['metadata'].get('Name','')),suggestion.get('Artist',row['metadata'].get('Artist','')),suggestion.get('method',outcome))):
                item=QTableWidgetItem(value);item.setToolTip(str(path)+('\nSuggested: '+suggestion['method'] if suggestion and col>=2 else '')+('\n'+outcome if outcome else ''))
                if col not in (2,3):item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                table.setItem(line,col,item)
        self.detail_tabs.setTabText(self.detail_tabs.indexOf(self.metadata_page),f'Metadata review ({len(self.metadata_review_rows)})')
    def apply_metadata_review(self):
        if not self.require_metadata_review():return
        # Revalidate metadata against the last applied options. A queued Medium
        # generation or SysEx change belongs to Apply settings, not this action.
        reviewed_options=dict(self._applied_options) if self._applied_options is not None else self.inspection_options()
        from .metadata_intelligence import Ledger,missing_required_metadata
        targets=[];incomplete=0;incomplete_drafts={}
        for line,i in enumerate(self.metadata_review_rows):
            row=self.rows[i]
            metadata=dict(row['metadata'])
            metadata.update(Name=self.metadata_review.item(line,2).text().strip(),Artist=self.metadata_review.item(line,3).text().strip())
            if missing_required_metadata(metadata):
                incomplete+=1;incomplete_drafts[i]=metadata
                continue
            if metadata!=row['metadata'] or issue_category(row)[0]==0 or i in self.metadata_suggestions:
                targets.append((i,dict(row,metadata=metadata,manual_metadata=True)))
        if not targets:
            self.status.setText(f'No valid corrections to apply. {incomplete} song(s) still require both title and artist.' if incomplete
                                else 'No pending metadata corrections to apply.')
            return
        originals={i:self.rows[i] for i,_ in targets}
        def complete():
            ledger=Ledger();applied=0;ready=0;not_applied=0;not_saved=0
            for i,old in targets:
                row=self.rows[i]
                expected=old['metadata']
                # Verify the reinspection actually retained the approved identity.
                if (row.get('manual_metadata') and not missing_required_metadata(row['metadata'])
                        and all(row['metadata'].get(k)==expected.get(k) for k in ('Name','Artist'))
                        and issue_category(row)[0]!=0):
                    applied+=1;ready+=not bool(row['errors']) and not row.get('duplicate_of') and not row.get('meter_test')
                    proposal=dict(row['metadata'],method='user approved metadata review')
                    if not ledger.record(originals[i],proposal,'human approved'):not_saved+=1
                    self.metadata_suggestions.pop(i,None)
                    self.metadata_lookup_outcomes.pop(i,None)
                    self.share_manual_correction(old['path'],row,{'metadata'})
                else:
                    not_applied+=1
                    self.metadata_lookup_outcomes[i]='Correction not applied — inspect the remaining error and retry'
            still_missing=sum(issue_category(r)[0]==0 for r in self.rows)
            self.render_metadata_review()
            for line,i in enumerate(self.metadata_review_rows):
                if i in incomplete_drafts:
                    self.metadata_review.item(line,2).setText(incomplete_drafts[i].get('Name',''))
                    self.metadata_review.item(line,3).setText(incomplete_drafts[i].get('Artist',''))
            if not still_missing:
                if self.group_view=='Metadata required':self.group_view=None
                if self.filter.currentIndex()==6:
                    self.filter.blockSignals(True);self.filter.setCurrentIndex(0);self.filter.blockSignals(False)
                self.filter_rows();self.refresh_issue_groups()
            self.status.setText(f'Metadata applied: {applied}; {ready} ready to export; {applied-ready} have other issues; '
                                f'{still_missing} still missing metadata'
                                +(f'; {not_applied} corrections not retained — retry' if not_applied else '')
                                +(f'; {not_saved} approvals could not be saved to the ledger' if not_saved else '')+'. Review before export.'
                                +(' Chart settings remain pending; apply them before export.' if self.settings_pending() else ''))
        self.reinspect(targets,'Applying metadata corrections to selected songs…',
            'Updated {updated} metadata reviews; {remaining} still need attention.',
            fresh=True,atomic_compatibility=True,on_complete=complete,options_override=reviewed_options)

    def inspection_options(self):
        options=dict(strip_guitar_sysex=self.sysex_cleanup.isChecked(),
                     neutralize_odd_meters=self.odd_meter_cleanup.isChecked(),
                     reduce_dense=False,keep_original_audio=self.keep_audio.isChecked(),
                     open_note_mode=self.open_note_mode.currentData())
        if self.four_fret:
            options.update(fill_missing_difficulties=True,medium_source=self.bulk_source.currentText(),preserve_sustains=self.bulk_sustains.isChecked())
        else:
            options['fill_missing_medium']=self.generate_medium.isChecked()
        return options
    def settings_pending(self):
        return bool(self.rows) and (bool(self._shared_corrections) or self._adopted_pending or
            (self._applied_options is not None and self.inspection_options()!=self._applied_options))

    def update_settings_gate(self):
        pending=self.settings_pending()
        busy=self.owner.busy()
        self.apply_settings_button.setEnabled(not busy and pending)
        self.generate_medium.setEnabled(not busy)
        self.select_issue.setEnabled(not busy and bool(self.rows))
        # The review approval is separate from the settings action. Never accept
        # stale review results, but always restore the actual control after a job.
        # Clickable whenever there is a review: a check that cannot be accepted is
        # undone with the reason in the status line (a disabled box just ignored clicks).
        enabled=not busy and bool(self.rows)
        self.approve.setEnabled(enabled)
        self.approve.setToolTip('Apply pending settings first.' if pending else
                                'Approve the reviewed cleanup or conversion for export.')
        self.approval_hint.setText('Apply settings & update review first, then check the approval above.' if pending else
                                   'Processing — approval will be available when the review finishes.' if busy else
                                   'Check the approval above when you are ready to export.' if self.rows else
                                   'Choose a collection to review before approving.')
        self.export_button.setEnabled(not busy and bool(self.rows) and not pending)
        for widget in (self.metadata_action,self.audio_action,self.chart_action,
                       self.test_export_button,self.meter_test_button,self.skip_button):
            widget.setEnabled(not busy and not pending)
        self.update_metadata_gate()
        self.update_song_actions()

    def metadata_block_reason(self):
        if self.owner.busy():return 'Wait for the current operation to finish.'
        if not self.rows:return 'Choose and scan a song collection first.'
        if self._adopted_pending or self._shared_corrections:
            return 'Apply settings & update review first: source or shared song corrections are pending.'
        return ''

    def update_metadata_gate(self):
        reason=self.metadata_block_reason()
        for widget in (self.metadata_apply,self.metadata_local,self.metadata_lookup,self.metadata_review):
            widget.setEnabled(not reason)
        self.metadata_apply.setToolTip(reason or 'Apply reviewed artist/title corrections to the affected songs only.')
        self.metadata_local.setToolTip(reason or 'Use filenames and folders without internet access; review all proposed values.')
        self.metadata_lookup.setToolTip(reason or 'Assess filename evidence and look up unresolved artist/title identities online.')
        self.metadata_ledger.setEnabled(not self.owner.busy())
        hint=reason or ('Metadata review is available now. Chart settings remain pending until you apply them separately.' if self.settings_pending() else '')
        self.metadata_hint.setText(hint)
        self.metadata_hint.setVisible(bool(hint))

    def require_metadata_review(self):
        reason=self.metadata_block_reason()
        if reason:self.status.setText(reason);return False
        return True

    def approval_changed(self,checked):
        if not checked:return
        if self.owner.busy() or self.settings_pending() or not self.rows:
            self.approve.blockSignals(True);self.approve.setChecked(False);self.approve.blockSignals(False)
            self.update_settings_gate()
            self.status.setText('Cannot approve yet: '+(
                'wait for the current job to finish.' if self.owner.busy() else
                'scan a folder first.' if not self.rows else
                'an option changed since this review. Apply pending settings using "Apply settings & update review", then approve.'))
            return
        self.status.setText('Review approved. Use the export button to continue; no scan started.')

    def settings_changed(self,*args):
        if not self.rows:return
        self.approve.setChecked(False);self.skip_button.hide()
        self.update_settings_gate()
        self.status.setText('Settings pending — click Apply settings & update review. No scan started.'
                            if self.settings_pending() else 'Settings match the current review. Approve again before export.')

    def audio_setting_changed(self,*args):
        if not self.rows or self.owner.busy():return
        if self._shared_corrections or self._adopted_pending or (self._applied_options is not None and
            any(self.inspection_options().get(k)!=v for k,v in self._applied_options.items() if k!='keep_original_audio')):
            self.settings_changed();return
        self.refresh_audio_plan()
        if self._applied_options is not None:
            self._applied_options['keep_original_audio']=self.keep_audio.isChecked()
        self.update_settings_gate()

    def apply_settings(self,*args):
        if self.owner.busy() or not self.settings_pending():return
        options=self.inspection_options()
        previous=self._applied_options or {}
        changed={k for k,v in options.items() if previous.get(k)!=v}
        all_songs=self._adopted_pending or bool(changed & {'medium_source','preserve_sustains'})
        compat=changed & {'strip_guitar_sysex','neutralize_odd_meters','reduce_dense'}
        targets=[(i,self._shared_corrections.get(i,r)) for i,r in enumerate(self.rows)
                 if Path(self._shared_corrections.get(i,r)['path']).suffix.lower() in ('.chart','.mid','.midi')
                 and (i in self._shared_corrections or all_songs or ('fill_missing_medium' in changed and r.get('source_missing_medium')) or ('open_note_mode' in changed and (r.get('open_note_count',0) or r.get('excluded_fret_count',0))) or any(compatibility_affected(r,k) for k in compat))]
        self.approve.setChecked(False)
        self.owner.goal='orange' if self.four_fret else 'clean'
        self.owner.log_line(f'APPLY_SETTINGS changed={sorted(changed)} affected={len(targets)} total={len(self.rows)}')
        def complete():
            self._adopted_pending=False
            self._shared_corrections.clear()
            self._applied_options=dict(options)
            if 'keep_original_audio' in changed:
                self.refresh_audio_plan(force=True)
            self.update_settings_gate()
        if not targets:
            complete()
            self.status.setText('Settings applied. No affected charts need rechecking.')
            return
        self.reinspect(targets,
            f'Applying settings to {len(targets)} songs (no folder search)…',
            'Updated {updated} songs without rescanning the folder: {ready} ready, {remaining} blocked. Review and approve before export.',
            check_repaired=True,fresh=True,atomic_compatibility=True,on_complete=complete)

    def require_applied_settings(self):
        if not self.settings_pending():return True
        self.approve.setChecked(False)
        self.status.setText('Apply pending settings before editing or exporting this review.')
        return False

    def rescan_bulk(self,*args):
        """Prepare's source difficulty or sustain option changed: re-check every song
        in the current queue (same files, kept song details/audio/timing choices)
        without searching the folder tree again."""
        if not self.root or self.owner.busy():return
        if not self.rows:return
        self.reinspect([(i,row) for i,row in enumerate(self.rows)],'Re-checking all songs for the new Prepare settings (no folder search; unchanged files are not re-read for hashing)…',
                       'Updated {updated} songs for the new Prepare settings without rescanning the folder: {ready} ready, {remaining} blocked.',fresh=True)
    def refresh_audio_plan(self,*args,force=False):
        """Update audio-tag review from existing headers; never inspect files."""
        if not self.root or not self.rows or (self.owner.busy() and not force):return
        self.approve.setChecked(False)
        self.skip_button.hide()
        actions={'remove empty audio tag','set audio tag from song details'}
        keep_audio=self.keep_audio.isChecked()
        for row in self.rows:
            # Preserve non-audio song-info edits and all chart/compatibility data.
            changes=row['changes']
            positions=[i for i,change in enumerate(changes) if change.get('action') in actions]
            insertion=positions[0] if positions else len(changes)
            remaining=[change for change in changes if change.get('action') not in actions]
            remaining[insertion:insertion]=planned_song_info_changes(row,row['metadata'],keep_audio)
            row['changes']=remaining
        self.render_song_info()
        self.show_details()
        self.status.setText(f'Updated audio plans for {len(self.rows)} songs from existing inspection results; no files reread.')

    def _rollback_compatibility(self):
        """Do not leave approved repairs enabled in rows after a cancelled/failed toggle."""
        if self._compatibility_pending is None:return
        widget,previous=self._compatibility_pending
        self._compatibility_pending=None
        blocked=widget.blockSignals(True)
        try:widget.setChecked(previous)
        finally:widget.blockSignals(blocked)
        self.approve.setChecked(False)

    def refresh_compatibility(self,option,widget,checked):
        """Recheck only the charts affected by this particular checkbox."""
        if not self.root or not self.rows:return
        if self.owner.busy():
            blocked=widget.blockSignals(True)
            try:widget.setChecked(not checked)
            finally:widget.blockSignals(blocked)
            return
        self.approve.setChecked(False)
        self.skip_button.hide()
        targets=[(i,row) for i,row in enumerate(self.rows) if compatibility_affected(row,option)]
        if not targets:
            self.status.setText('Compatibility options updated. No affected charts need rechecking.');return
        self._compatibility_pending=(widget,not checked)
        self.reinspect(targets,f'Rechecking {len(targets)} affected songs only; other scan results remain unchanged.',
                       'Updated {updated} affected songs without rescanning the collection: {cleared} newly ready, {remaining} still blocked. Review changes and approve before export.',
                       check_repaired=True,fresh=True,atomic_compatibility=True)
    def reinspect(self,targets,start_message,done_message,check_repaired=False,fresh=False,atomic_compatibility=False,on_complete=None,options_override=None):
        """Re-run inspection for [(index,row)] with current options; update rows in place.

        fresh=True re-detects song details and audio like a new scan, keeping only what
        the user chose (Edit song details / Choose audio / Choose chart). Otherwise the
        row's current details and audio are passed through (compatibility refresh).
        """
        options=dict(options_override) if options_override is not None else self.inspection_options()
        self.approve.setChecked(False)
        self.status.setText(start_message)
        if not atomic_compatibility:
            targets=[(i,row) for i,row in targets if Path(row['path']).is_file()]  # multi-chart folders keep their row
        def work(cancel):
            updated=[]
            # Keep small changes lightweight; large reviews reuse the bounded
            # multi-core scanner with exact per-row paths and manual inputs.
            if on_complete and len(targets)>=PROCESS_MIN_SONGS:
                diagnostics=ScanDiagnostics()
                self.scan_diagnostics_path=str(diagnostics.path)
                metrics={}
                with diagnostics:
                    diagnostics.stage('settings-recalculation',len(targets))
                    diagnostics.log(f'REVIEW_UPDATE_START options={options!r} targets={len(targets)}')
                    results=reinspect_collection([row for _,row in targets],options,cancel,
                        lambda done,total,name:self.owner.worker.progress.emit(done,total,name),
                        fresh=fresh,fingerprint_cache=self.fingerprint_cache,
                        scan_metrics=metrics,diagnostics=diagnostics)
                    diagnostics.log(f'REVIEW_UPDATE_FINISHED metrics={metrics!r} committed={results is not None}')
                if results is None:return []
                if hasattr(self.fingerprint_cache,'flush'):self.fingerprint_cache.flush()
                return [(index,row) for (index,_),row in zip(targets,results)]
            for index,row in targets:
                if cancel():break
                # A formerly blocked MIDI may have no parsed metadata or audio yet.
                # Keep user-reviewed choices when present, otherwise let inspection
                # discover the source metadata and recording normally.
                metadata={k:v for k,v in row['metadata'].items() if k in FIELDS} or None
                audio=row.get('audio') or None
                if fresh:
                    metadata=metadata if row.get('manual_metadata') else None
                    audio=audio if row.get('manual_audio') else None
                refreshed=inspect_chart(row['path'],audio=audio,
                                        metadata=metadata,sync_review=row.get('sync_review'),
                                        fingerprint_cache=self.fingerprint_cache,source_snapshot=row.get('source_snapshot'),capture_source=True,**options)
                for flag in ('manual_metadata','manual_audio'):
                    if row.get(flag):refreshed[flag]=True
                updated.append((index,refreshed))
                if self.owner.worker is not None:self.owner.worker.progress.emit(len(updated),len(targets),Path(row['path']).parent.name)
            return updated
        def ready(updated):
            if atomic_compatibility and len(updated)!=len(targets):
                self._rollback_compatibility()
                self.status.setText('Settings update cancelled or incomplete; previous review retained. Apply settings again.' if on_complete else 'Compatibility change cancelled; previous option and review results retained.')
                return
            was_blocked={i:bool(self.rows[i].get('errors')) for i,row in targets}
            self.update_rows(updated)
            # Preserve the user's selection: repaired rows were already queued.
            self.selection_changed()
            cleared=sum(was_blocked[i] and not row['errors'] for i,row in updated)
            remaining=sum(bool(row['errors']) for _,row in updated)
            message=done_message.format(updated=len(updated),cleared=cleared,remaining=remaining,ready=sum(not r['errors'] for _,r in updated))
            if len(updated)<len(targets):message=f'Cancelled after {len(updated)} of {len(targets)} songs; the rest keep their previous results. '+message
            self.status.setText(message)
            if atomic_compatibility:self._compatibility_pending=None
            if on_complete:on_complete()
            self.owner.log_line(f'REVIEW_UPDATE processed={len(updated)} source_reused={sum(bool(r.get("source_reused")) for _,r in updated)}')
        self.owner.run_job('Applying settings…' if on_complete else 'Re-checking songs…',work,ready,True)

    def toggle_queue_window(self):
        if self.review_window is None:self.pop_out_queue()
        else:self.dock_queue()

    def pop_out_queue(self):
        """Show the review list in its own window (resizable, maximizable)."""
        if self.review_window is not None:
            self.review_window.raise_();self.review_window.activateWindow();return
        window=ReviewWindow(self);self.review_window=window
        self.queue_area.setParent(None);window.layout().addWidget(self.queue_area)
        self.queue_split.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Expanding)
        self.pop_out_button.setText('Dock List');self.pop_out_button.setAccessibleName('Dock song list')
        self.queue_placeholder.show()
        geometry=self.session.get('review_window_geometry')
        if geometry:window.restoreGeometry(geometry)
        else:
            screen=self.screen().availableGeometry() if self.screen() else None
            window.resize(min(1400,screen.width()-80) if screen else 1200,min(900,screen.height()-80) if screen else 800)
        window.show();window.raise_();self.table.viewport().update()
    def dock_queue(self,from_window=False):
        """Put the review list back into this page."""
        window=self.review_window
        if window is None:return
        self.review_window=None
        self.session['review_window_geometry']=window.saveGeometry()
        self.queue_area.setParent(None)
        content=self.queue_placeholder.parentWidget().layout()
        content.insertWidget(content.indexOf(self.queue_placeholder),self.queue_area,1)
        self.queue_split.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Ignored)
        self.pop_out_button.setText('Pop Out');self.pop_out_button.setAccessibleName('Pop out song list')
        self.queue_placeholder.hide();self.queue_area.show()
        if not from_window:window.close()
        window.deleteLater();self.table.viewport().update()
    def refresh_issue_groups(self):
        """Fill "Select by issue" with the issue types in this review and their counts."""
        counts={}
        for row in self.rows:
            for group in selection_groups(row):counts[group]=counts.get(group,0)+1
        order=lambda g:(0 if g==READY_GROUP else 1 if g.startswith('Ready · ') else 2,g)
        self.select_issue.blockSignals(True);self.select_issue.clear()
        self.select_issue.addItem('Choose an issue type…',None)
        for group in sorted(counts,key=order):self.select_issue.addItem(f'{group} ({counts[group]})',group)
        if self.group_view is not None:self.select_issue.addItem('Show all songs again','__all__')
        index=self.select_issue.findData(self.group_view) if self.group_view is not None else 0
        self.select_issue.setCurrentIndex(max(index,0));self.select_issue.blockSignals(False)
        self.select_issue.setEnabled(not self.owner.busy() and bool(self.rows))
    def issue_group_chosen(self,index):
        group=self.select_issue.itemData(index)
        if group is None:return
        if group=='__all__':self.filter_changed();return
        self.check_group(group)
    def apply_queue_checks(self,predicate):
        """Update checks in one pass without firing per-row selection handlers."""
        previous=self.table.blockSignals(True);picked=0
        try:
            for i,row in enumerate(self.rows):
                use=bool(predicate(row));picked+=use
                item=self.table.item(i,0);state=Qt.Checked if use else Qt.Unchecked
                if item.checkState()!=state:item.setCheckState(state)
        finally:self.table.blockSignals(previous)
        self.approve.setChecked(False);self.selection_changed()
        return picked
    def check_group(self,group):
        """Check only the songs of one issue type and show just those."""
        if self.owner.busy():return
        picked=self.apply_queue_checks(lambda row:group in selection_groups(row))
        self.group_view=group
        self.filter.blockSignals(True);self.filter.setCurrentIndex(0);self.filter.blockSignals(False)
        self.filter_rows();self.refresh_issue_groups()
        if group=='Metadata required':self.detail_tabs.setCurrentWidget(self.metadata_page)
        note=(' Enable Generate challenging Medium, then apply settings to review the generated tracks.' if group==MISSING_MEDIUM_GROUP else
              ' Duplicates and time-signature tests are not part of a normal export.' if group in ('Duplicate','Time signature review') else
              ' These songs are blocked until fixed; fix them, then export.' if not group.startswith('Ready') else
              ' Approve the reviewed changes, then export.')
        self.status.setText(f'Checked and showing {picked} '+('song' if picked==1 else 'songs')+f': {group}.'+note)
    def filter_changed(self,*args):
        self.group_view=None;self.filter_rows();self.refresh_issue_groups()
    def filter_rows(self,*args):
        query=self.search.text().casefold().strip();mode=self.filter.currentIndex()
        for i,row in enumerate(self.rows):
            text=' '.join([row['path'],*row['metadata'].values()]).casefold()
            duplicate=bool(row.get('duplicate_of'))
            visible=(self.group_view is None or self.group_view in selection_groups(row)) and (not query or query in text) and (mode==0 or (mode==1 and bool(row['errors']) and not duplicate and not row.get('meter_test')) or (mode==2 and not row['errors'] and not duplicate) or (mode==3 and duplicate) or (mode==4 and bool(row.get('meter_test')) and not duplicate) or (mode==5 and bool(row.get('high_note_count_test')) and not duplicate) or (mode==6 and issue_category(row)[0]==0) or (mode==7 and issue_category(row)[0]==1) or (mode==8 and issue_category(row)[0]==3) or (mode==9 and bool(row.get('missing_medium')) and not duplicate))
            if self.table.isRowHidden(i)==visible:self.table.setRowHidden(i,not visible)
        current=self.table.currentRow()
        self.table.apply_visibility()
        if current>=0 and self.table.isRowHidden(current):
            self.table.clearSelection();self.table.setCurrentCell(-1,-1)
            first=self.table.first_source_row()
            if first>=0:self.table.selectRow(first)
    def selection_changed(self,*args):
        if hasattr(self,'skip_button'):self.skip_button.hide()  # the offer was for the previous selection
        checked=sum(self.table.item(i,0) is not None and self.table.item(i,0).checkState()==Qt.Checked for i in range(len(self.rows)))
        blocked=sum(bool(r['errors']) and not r.get('duplicate_of') and not r.get('meter_test') for r in self.rows)
        meter_count=sum(bool(r.get('meter_test')) and not r.get('duplicate_of') for r in self.rows)
        duplicates=sum(bool(r.get('duplicate_of')) for r in self.rows)
        high_count=sum(bool(r.get('high_note_count_test')) and not r.get('duplicate_of') for r in self.rows)
        self.selection_summary.setText(f'{checked} checked of {len(self.rows)} • {blocked} need action / queued'+(f' • {duplicates} duplicates' if duplicates else '')+(f' • {meter_count} set aside for meter tests' if meter_count else '')+(f' • {high_count} separate high-note-count tests' if high_count else '')+' • Selection applies to the whole queue')
        missing=sum(bool(r.get('missing_medium')) and not r.get('duplicate_of') for r in self.rows)
        if missing:self.selection_summary.setText(self.selection_summary.text()+f' • {missing} missing Medium')
        self.generate_medium.setText(f'Generate challenging Medium for {missing} missing song(s)' if missing else 'Generate challenging Medium for missing songs')
        self.generate_medium.setVisible(not self.four_fret and bool(missing or self.generate_medium.isChecked()))
        self.meter_test_button.setVisible(any(r.get('meter_test') and not r.get('duplicate_of') for r in self.rows))
        self.export_button.setText(f'Start cleaning · {checked} '+('song' if checked==1 else 'songs') if checked else 'Start cleaning')
        if self.four_fret:self.export_button.setText(f'Prepare && export · {checked} songs')
    def set_checked(self,checked,ready_only=False):
        if self.owner.busy():return
        if self.group_view is not None:self.group_view=None;self.filter_rows();self.refresh_issue_groups()
        left_out={}
        def should_check(row):
            reason=special_handling(row) if ready_only else ''
            if ready_only and reason:left_out[reason]=left_out.get(reason,0)+1
            return checked and not row.get('meter_test') and not row.get('duplicate_of') and not reason
        picked=self.apply_queue_checks(should_check)
        if ready_only:
            self.status.setText(f'Checked {picked} songs that need no special handling.'
                                +(' Left out: '+', '.join(f'{n} {why}' for why,n in sorted(left_out.items(),key=lambda x:-x[1]))+'.' if left_out else '')
                                +' Approve the reviewed changes, then export.')
            return
        self.status.setText('Selection updated. Blocked songs cannot export; their reasons will be recorded in the results. Review changes, approve the reviewed changes, then export.' if checked else 'Selection cleared.')
    def default_export_destination(self):
        """One collection folder per export, with songs directly underneath."""
        if self.root is None:return None
        category='GH3 Four Fret Output' if self.four_fret else 'GH3 Cleaned Output'
        if len(getattr(self,'roots',[]) or [])>1:
            return (self.root if self.root.name.casefold()=='desktop' else self.root.parent)/category/'Combined Songs'
        return (self.root/category/self.root.name if self.root.name.casefold()=='desktop' else self.root.parent/category/self.root.name)
    def source_roots(self):
        return list(getattr(self,'roots',None) or ([self.root] if self.root else []))
    def output_plan(self,base):
        """All source roots map to the same collection folder."""
        return export_destinations(self.source_roots(),base)
    def output_is_safe(self,base):
        from .cleaner import safe_export_destination
        plan=self.output_plan(base)
        return all(safe_export_destination(root,dest) for dest in plan.values() for root in self.source_roots())

    def adopt_session_collection(self):
        """Opening this workspace with an empty queue: if the other workspace already
        scanned a collection this session, check the same songs here without
        searching the folder again. Returns True when a check was started."""
        if self.rows or self.owner.busy():return False
        other=getattr(self.owner,'cleaner' if self.four_fret else 'adapt',None)
        other=getattr(other,'bulk',other)
        roots=list(getattr(other,'roots',None) or ([other.root] if getattr(other,'root',None) else []))
        if not roots or not getattr(other,'rows',None) or any(str(r) not in self.session['discoveries'] for r in roots):return False
        # Show source identities only, never the other workspace's generated chart.
        # No worker, source parsing, or folder search occurs on a tab switch.
        self.roots=roots;self.root=roots[0];self._adopted_pending=True
        self._applied_options=None;self.last_output=None
        self.rows=[];self.metadata_suggestions={};self.metadata_lookup_outcomes={}
        for old in other.rows:
            row={k:old[k] for k in ('path','audio','source_root','source_snapshot','manual_audio','manual_metadata','sync_review') if k in old}
            row.update(metadata=dict(old['metadata']),hashes=dict(old.get('hashes',{})),
                       warnings=[],changes=[],song=None,
                       errors=['Review pending — apply settings for this workspace'] if Path(old['path']).suffix.lower() in ('.chart','.mid','.midi') else list(old['errors']))
            self.rows.append(row)
        self.source_label.setText(f'{len(roots)} source folder(s) · {len(self.rows)} songs loaded')
        self.output_path.setText(str(self.default_export_destination()))
        self.approve.setChecked(False);self.render();self.steps.set_step(1)
        self.update_settings_gate()
        self.status.setText('Folder search reused. Collection loaded without processing; click Apply settings & update review.')
        return True
    def browse(self):
        path=QFileDialog.getExistingDirectory(self,'Choose a song folder or parent directory')
        if path:self.scan(path)
    def scan(self,path,reuse_discovery=False,source_snapshots=None):
        """Scan one source folder or a list of them (each searched recursively).

        reuse_discovery: True reuses this session's folder search for every source;
        a set of source paths reuses it only for those (used when adding a source).
        """
        if self.owner.busy():return
        try:roots=normalize_source_roots(path)
        except Exception as exc:self.status.setText(str(exc));return
        if not roots:return
        self.owner.goal='orange' if self.four_fret else 'clean'
        # A new batch starts with no leftover search text or status filter hiding its songs.
        self.search.blockSignals(True);self.search.clear();self.search.blockSignals(False)
        self.filter.blockSignals(True);self.filter.setCurrentIndex(0);self.filter.blockSignals(False)
        self.detail_tabs.setCurrentWidget(self.details)
        self.roots=roots;self.root=roots[0];self.scan_metrics={}
        self.source_label.setText(self.root.name or str(self.root) if len(roots)==1 else f'{len(roots)} sources: '+', '.join(r.name or str(r) for r in roots))
        self.source_label.setToolTip('\n'.join(str(r) for r in roots))
        self.steps.set_step(0);self.output_path.setText(str(self.default_export_destination()));self.approve.setChecked(False);self.last_output=None;self.rows=[];self.metadata_suggestions={};self.metadata_lookup_outcomes={};self.render()
        self._adopted_pending=False;self._shared_corrections.clear();self._applied_options=self.inspection_options()
        options=dict(self._applied_options,capture_source=True);metrics=self.scan_metrics
        from .scan_checkpoints import ScanCheckpoints
        checkpoints=ScanCheckpoints(options)
        diagnostics=ScanDiagnostics()
        self.scan_diagnostics_path=str(diagnostics.path)
        reuse=lambda root:(reuse_discovery is True or (isinstance(reuse_discovery,(set,frozenset)) and str(root) in reuse_discovery))
        reused={root:self.session['discoveries'][str(root)] for root in roots if reuse(root) and str(root) in self.session['discoveries']}
        def work(cancel):
            # The watchdog writes independently even if the scan worker hangs.
            with diagnostics:
                return scan_work(cancel)
        def scan_work(cancel):
            diagnostics.stage('folder-discovery')
            emit=lambda done,total,name:self.owner.worker.progress.emit(done,total,name)
            per_root={};owners=[];groups=[];complete=True
            totals={'directories_visited':0,'max_depth':0,'chart_candidates':0,'discovery_seconds':0.0}
            for root in roots:
                if cancel():complete=False;break
                found_metrics={}
                if root in reused:
                    root_groups,found=reused[root];found_metrics.update(found,discovery_seconds=0,discovery_complete=True)
                else:
                    root_groups=discover_charts(root,cancel,found_metrics)
                complete=complete and found_metrics.get('discovery_complete',False)
                per_root[root]=(root_groups,{k:found_metrics[k] for k in ('directories_visited','max_depth','chart_candidates') if k in found_metrics},found_metrics.get('discovery_complete',False))
                for key in ('directories_visited','chart_candidates'):totals[key]+=found_metrics.get(key,0)
                totals['max_depth']=max(totals['max_depth'],found_metrics.get('max_depth',0))
                totals['discovery_seconds']+=found_metrics.get('discovery_seconds',0)
                groups+=root_groups;owners+=[root]*len(root_groups)
            metrics.update(totals,discovery_complete=complete,discovery_reused=bool(reused) and len(reused)==len(roots),sources=len(roots))
            if len(groups)>2000:raise ChartError('Over 2,000 song folders across the selected sources; select fewer folders')
            diagnostics.stage('song-inspection',len(groups))
            rows=[] if cancel() else inspect_groups(groups,cancel,emit,inspect_options=options,fingerprint_cache=self.fingerprint_cache,scan_metrics=metrics,diagnostics=diagnostics,checkpoints=checkpoints,source_snapshots=source_snapshots)
            diagnostics.stage('assign-source-roots',len(groups))
            by_folder={str(Path(folder).resolve()).casefold():str(root)
                       for (folder,_),root in zip(groups,owners)}
            # Finished rows may omit timed-out entries and arrive out of order.
            # Do not zip the subset of rows with the full source list.
            for row in rows:
                source=Path(row['path']).resolve()
                row['source_root']=by_folder.get(str(source.parent).casefold(),
                                                 by_folder.get(str(source).casefold(),str(roots[0])))
            if cancel():metrics['cancelled']=True
            diagnostics.log(f'SCAN_FINISHED rows={len(rows)} total={len(groups)} metrics={metrics!r}')
            return rows,per_root
        label=('Checking songs from this session\'s folder search…' if reused and len(reused)==len(roots) else
               f'Scanning {len(roots)} source folders and preparing review…' if len(roots)>1 else 'Scanning charts and preparing cleanup review…')
        self.owner.run_job(label,work,self.scanned,True)
    def resume_scan(self):
        if self.owner.busy() or not getattr(self,'roots',None):return
        self.scan(self.roots,reuse_discovery=True)

    def add_source(self):
        """Add another source folder to the current queue; already-searched sources
        are not searched again."""
        if self.owner.busy():return
        path=QFileDialog.getExistingDirectory(self,'Add another song source folder')
        if not path:return
        roots=list(getattr(self,'roots',[]) or ([self.root] if self.root else []))
        self.extend_collection(roots+[path])

    def extend_collection(self,paths):
        """Add disjoint sources without touching the reviewed collection."""
        if self.owner.busy():return
        try:roots=normalize_source_roots(paths)
        except Exception as exc:self.status.setText(str(exc));return
        previous=list(getattr(self,'roots',[]) or [])
        if not self.rows or not previous:
            self.scan(roots);return
        if not self.require_applied_settings():return
        if self.scan_metrics.get('cancelled') or self.scan_metrics.get('scan_problems'):
            self.status.setText('Complete Resume / Retry Failed Songs before adding a source.');return
        if any(root not in roots for root in previous):
            self.status.setText('New source overlaps an existing source. Choose a separate folder or start a new collection scan.');return
        additions=[root for root in roots if root not in previous]
        if not additions:
            self.status.setText('That source is already included. No scan started.');return
        self.owner.goal='orange' if self.four_fret else 'clean'
        options=dict(self.inspection_options(),capture_source=True)
        metrics={};diagnostics=ScanDiagnostics()
        self.scan_diagnostics_path=str(diagnostics.path)
        self.status.setText('Checking new source folders only; existing review retained.')
        old_count=len(self.rows)
        def work(cancel):
            with diagnostics:
                diagnostics.stage('incremental-discovery')
                groups=[];owners=[];discoveries={}
                for root in additions:
                    if cancel():return None
                    found={}
                    items=discover_charts(root,cancel,found)
                    if cancel() or not found.get('discovery_complete'):return None
                    groups.extend(items);owners.extend([root]*len(items))
                    discoveries[str(root)]=(items,found)
                if old_count+len(groups)>2000:
                    raise ChartError('Over 2,000 song folders across the selected sources; select fewer folders')
                by_folder={str(Path(folder).resolve()).casefold():str(root)
                           for (folder,_),root in zip(groups,owners)}
                from .scan_checkpoints import ScanCheckpoints
                rows=inspect_groups(groups,cancel,lambda done,total,name:self.owner.worker.progress.emit(done,total,name),
                                    inspect_options=options,fingerprint_cache=self.fingerprint_cache,
                                    scan_metrics=metrics,diagnostics=diagnostics,checkpoints=ScanCheckpoints(options))
                if cancel() or metrics.get('cancelled') or metrics.get('scan_problems') or len(rows)!=len(groups):
                    diagnostics.log(f'INCREMENTAL_ABORT existing={old_count} metrics={metrics!r}')
                    return None
                for row in rows:
                    source=Path(row['path']).resolve()
                    row['source_root']=by_folder.get(str(source.parent).casefold(),
                                                    by_folder.get(str(source).casefold()))
                diagnostics.log(f'INCREMENTAL_READY existing={old_count} added={len(rows)} metrics={metrics!r}')
                return rows,discoveries
        def ready(result):
            if result is None:
                self.status.setText('Adding sources cancelled or incomplete. Existing review and selections retained; retry Add source.')
                return
            new,discoveries=result
            if hasattr(self.fingerprint_cache,'flush'):self.fingerprint_cache.flush()
            self.session['discoveries'].update(discoveries)
            self.roots=roots;self.root=roots[0]
            self.source_label.setText(f'{len(roots)} sources: '+', '.join(r.name or str(r) for r in roots))
            self.source_label.setToolTip('\n'.join(str(r) for r in roots))
            current=self.table.currentRow()
            self.table.blockSignals(True)
            self.rows.extend(new);self.table.setRowCount(len(self.rows))
            changed=mark_duplicates(self.rows)
            for i in range(old_count,len(self.rows)):
                row=self.rows[i]
                self.set_row_cells(i,row,Qt.Unchecked if row.get('duplicate_of') else Qt.Checked)
            for i in changed:
                if i>=old_count:continue
                row=self.rows[i]
                self.set_row_cells(i,row,Qt.Unchecked if row.get('duplicate_of') else Qt.Checked)
            self.table.blockSignals(False)
            self.approve.setChecked(False);self.skip_button.hide()
            self.render_song_info();self.sort_queue_by_column(3);self.selection_changed();self.filter_rows();self.refresh_issue_groups()
            if 0<=current<len(self.rows) and not self.table.isRowHidden(current):self.table.selectRow(current)
            self.show_details();self.update_settings_gate()
            self.scan_metrics['last_incremental_add']=dict(metrics,retained=old_count,added=len(new))
            self.status.setText(f'Added {len(new)} song folders; retained {old_count} existing reviews without reinspection. Review and approve before export.')
        self.owner.run_job('Checking songs from new sources only…',work,ready,True)
    def scanned(self,result):
        from .scan_diagnostics import append_line
        diagnostic_path=getattr(self,'scan_diagnostics_path',None)
        if diagnostic_path:append_line(diagnostic_path,'GUI_RESULT_BEGIN')
        rows,per_root=result if isinstance(result,tuple) else (result,None)
        if isinstance(per_root,dict):
            for root,(groups,found,complete) in per_root.items():
                if complete:self.session['discoveries'][str(root)]=(groups,found)
        # Persist newly computed source hashes only after the scan worker
        # finishes. Never persist converted chart objects or manual overrides.
        if hasattr(self.fingerprint_cache,'flush'):
            self.fingerprint_cache.flush()
        from .metadata_intelligence import Ledger
        ledger=Ledger()
        for row in rows:
            if issue_category(row)[0]==0:ledger.record(row,{},'unresolved')
            for change in row['changes']:
                if change.get('action')=='repair metadata from local evidence':
                    before=dict(row['metadata']);before[change['field']]=change['from']
                    ledger.record(dict(row,metadata=before),dict(row['metadata'],method=change['reason']),'automatic local correction')
        mark_duplicates(rows);duplicates=sum(1 for r in rows if r.get('duplicate_of'))
        problems=self.scan_metrics.get('scan_problems',0)
        self.metadata_suggestions={};self.metadata_lookup_outcomes={}
        self.rows=rows;self.render();self.steps.set_step(1);self.update_settings_gate()
        self.retry_scan.setVisible(bool(problems or self.scan_metrics.get('cancelled')))
        if problems:self.owner.log_line(f'COLLECTION REVIEW: {problems} song folders failed inspection; Resume / Retry Failed Songs is available.')
        if diagnostic_path:append_line(diagnostic_path,f'GUI_RENDER_FINISHED rows={len(rows)}')
        sources=len(getattr(self,'roots',[]) or [1])
        if self.scan_metrics.get('cancelled'):
            total=self.scan_metrics.get('folders',0)
            reason=self.scan_metrics.get('incomplete_reason') or self.scan_metrics.get('process_fallback')
            if reason:
                self.owner.log_line('SCAN INTERRUPTED: '+str(reason)+' — use Live Console for details.')
            self.status.setText(
                (f'Scan cancelled or incomplete: {len(rows)} of {total} song folders checked; those are listed. '
                 + ('Reason: '+str(reason)+'. ' if reason else '')
                 + 'Live Console for details. Choose the folder again to scan everything.')
                if total else 'Scan cancelled before any songs were checked. Live Console for details.')
            return
        if problems:
            self.status.setText(f'{len(rows)} of {self.scan_metrics.get("folders",len(rows))} song folders accounted for; '
                                f'{problems} worker failures need review. '
                                f'{self.scan_metrics.get("checkpoint_reused",0)} unchanged songs restored from checkpoints. '
                                'Use Resume / Retry Failed Songs to recheck failures. Live Console for details.')
            return
        if not rows:
            self.status.setText('No .chart or .mid files found under '+('these folders' if sources>1 else 'this folder')+', including subfolders. '
                                f'Searched {self.scan_metrics.get("directories_visited",0)} directories to depth '
                                f'{self.scan_metrics.get("max_depth",0)}. Check that the collection contains unpacked notes.chart/notes.mid files; .sng/ZIP archives are not scanned as song folders.')
        else:
            self.status.setText(f'{len(rows)} song folders found recursively'+(f' in {sources} sources' if sources>1 else '')+f' across {self.scan_metrics.get("directories_visited",0)} directories '
                                f'(deepest: {self.scan_metrics.get("max_depth",0)} levels); '
                                f'{sum(not r["errors"] and not r.get("duplicate_of") for r in rows)} ready'
                                +(f', {duplicates} duplicates unchecked (one copy of each song is kept)' if duplicates else '')+'. '
                                +('Folder search reused from this session; ' if self.scan_metrics.get('discovery_reused') else
                                  f'Scan: {self.scan_metrics.get("discovery_seconds",0):g}s discovery + ')+
                                f'{self.scan_metrics.get("inspection_seconds",0):g}s inspection; {self.scan_metrics.get("source_reused",0)} source snapshots reused '
                                f'({self.scan_metrics.get("workers",1)} songs at once using {self.scan_metrics.get("parallel","threads")}'
                                +(f'; multi-core scanning unavailable: {self.scan_metrics["process_fallback"]}' if self.scan_metrics.get('process_fallback') else '')
                                +'). Select a song to review.')
    @staticmethod
    def row_values(row):
        """Song, artist, status and source text shown for one queue row."""
        fallback=Path(row['path']).parent.name if Path(row['path']).suffix.lower() in ('.chart','.mid','.midi') else Path(row['path']).name
        duplicate=row.get('duplicate_of')
        status=('Duplicate · skipped ('+duplicate['reason']+' as '+duplicate['path']+')' if duplicate else
                'Set aside for time-signature testing' if row.get('meter_test') else
                issue_category(row)[1]+': '+'; '.join(row['errors']) if row['errors'] else 'Ready · separate high-note-count test' if row.get('high_note_count_test') else ('Ready · '+str(len(row['changes']))+' repairs' if row['changes'] else 'Ready · no note repairs'))
        if row.get('missing_medium') and not duplicate:status+=' · Medium missing'
        elif row.get('difficulty_generation',{}).get('Medium') and not duplicate:status+=' · Medium generated'
        return [row['metadata'].get('Name','') or fallback,row['metadata'].get('Artist','') or '(missing)',status,row['path']]
    def set_row_cells(self,index,row,check_state):
        """Fill one table row in place, creating its items only the first time."""
        check=self.table.item(index,0)
        if check is None:
            check=QStandardItem();check.setFlags(Qt.ItemIsEnabled|Qt.ItemIsSelectable|Qt.ItemIsUserCheckable);self.table.setItem(index,0,check)
        check.setFlags(Qt.ItemIsEnabled|Qt.ItemIsSelectable|(Qt.ItemIsUserCheckable if not row.get('meter_test') and not row.get('duplicate_of') else Qt.ItemFlag.NoItemFlags))
        check.setCheckState(Qt.Unchecked if row.get('meter_test') or row.get('duplicate_of') else check_state)
        for col,value in enumerate(self.row_values(row),1):
            item=self.table.item(index,col)
            if item is None:item=QStandardItem();item.setEditable(False);self.table.setItem(index,col,item)
            item.setText(value);item.setToolTip(value)
            if col==3:item.setForeground(QBrush(QColor('#c9b98a' if row.get('duplicate_of') else '#ffb4a8' if row['errors'] or row.get('missing_medium') else '#86dfba')))
    def render(self,preserve_selection=False):
        """Rebuild the whole queue (new scan). Edits use update_rows instead."""
        previous={self.rows[i]['path']:self.table.item(i,0).checkState() for i in range(min(len(self.rows),self.table.rowCount())) if self.table.item(i,0)} if preserve_selection else {}
        self.table.blockSignals(True)
        self.table.setRowCount(0);self.table.setRowCount(len(self.rows))
        for index,row in enumerate(self.rows):
            # A new scan checks only songs that export with routine cleanup (dev19);
            # "Select by issue" or "Select all" picks the others.
            default=Qt.Unchecked if special_handling(row) else Qt.Checked
            self.set_row_cells(index,row,Qt.Unchecked if row.get('duplicate_of') else previous.get(row['path'],default))
        self.table.blockSignals(False);self.skip_button.hide()
        if not preserve_selection:self.group_view=None
        self.render_song_info();self.sort_queue_by_column(3)
        if self.rows:self.table.selectRow(self.table.first_source_row())
        self.show_details();self.selection_changed();self.filter_rows();self.refresh_issue_groups()
    def update_rows(self,updates):
        """Replace specific queue rows after a recheck without rebuilding the queue.

        `updates` is [(index, new_row)]. Only those table rows change. Check marks
        keep the user's choice for an unchanged source, including repairable errors.
        Rows formerly excluded by the tool (duplicate or meter test) rejoin the
        queue when eligible; a different source starts checked. The current song, scroll position and filters are kept.
        """
        current=self.table.currentRow()
        self.table.blockSignals(True)
        updated=set()
        for index,row in updates:
            old=self.rows[index];check=self.table.item(index,0)
            keep=check.checkState() if check is not None and old['path']==row['path'] and not old.get('duplicate_of') and not old.get('meter_test') else Qt.Checked
            if special_handling(old) and not special_handling(row):keep=Qt.Checked   # fixed: now ready for a normal export
            if old.get('source_root') and not row.get('source_root'):row['source_root']=old['source_root']
            self.rows[index]=row;updated.add(index)
            self.set_row_cells(index,row,keep)
        # A recheck can change a song's artist/title; refresh duplicate flags everywhere.
        for index in mark_duplicates(self.rows):
            row=self.rows[index];check=self.table.item(index,0)
            state=Qt.Unchecked if row.get('duplicate_of') else (Qt.Checked if index not in updated else check.checkState())
            self.set_row_cells(index,row,state)
        self.table.blockSignals(False);self.skip_button.hide()
        self.render_song_info();self.sort_queue_by_column(3)
        if 0<=current<len(self.rows):self.table.setCurrentCell(current,self.table.currentColumn() if self.table.currentColumn()>=0 else 0)
        # Once all missing Medium tracks have been repaired, return to the full list.
        if self.group_view==MISSING_MEDIUM_GROUP or self.filter.currentIndex()==9:
            if not any(MISSING_MEDIUM_GROUP in selection_groups(r) for r in self.rows):
                self.group_view=None
                previous=self.filter.blockSignals(True);self.filter.setCurrentIndex(0);self.filter.blockSignals(previous)
        self.show_details();self.selection_changed();self.filter_rows();self.refresh_issue_groups()
    def song_info_entries(self):
        """(row index, change) for every song-info edit in the queue, in queue order."""
        return [(index,change) for index,row in enumerate(self.rows) for change in row['changes'] if change.get('song_info')]
    def render_song_info(self):
        self.render_metadata_review()
        entries=self.song_info_entries();self.song_info_rows=[index for index,_ in entries]
        self.song_info.setRowCount(0)
        for line,(index,change) in enumerate(entries):
            self.song_info.insertRow(line)
            row=self.rows[index];name=row['metadata'].get('Name','') or Path(row['path']).parent.name
            for col,value in enumerate([name,change.get('field',''),str(change.get('from','')),str(change.get('to','')),change.get('reason',change['action'])]):
                item=QTableWidgetItem(value);item.setToolTip(value);self.song_info.setItem(line,col,item)
        songs=len(set(self.song_info_rows))
        self.detail_tabs.setTabText(self.detail_tabs.indexOf(self.song_info),f'Song info changes ({len(entries)} in {songs} songs)' if entries else 'Song info changes')
    def open_song_info_row(self,line,column):
        if 0<=line<len(self.song_info_rows):self.table.selectRow(self.song_info_rows[line])
    def selected(self):
        index=self.table.currentRow()
        return index if 0<=index<len(self.rows) else None
    def update_song_actions(self):
        index=self.selected()
        enabled=index is not None and not self.owner.busy() and not self.settings_pending()
        for action in (self.metadata_action,self.audio_action,self.chart_action):action.setEnabled(enabled)
        self.sync_action.setEnabled(enabled and bool(self.rows[index].get('sync_source')) and bool(self.rows[index].get('audio_format')))
    def show_details(self,*args):
        index=self.selected()
        self.update_song_actions()
        if index is None:self.details.clear();return
        row=self.rows[index]
        lines=['SETTINGS PENDING — previous review not approved' if self.settings_pending() else 'NEEDS CORRECTION' if row['errors'] else 'READY FOR YOUR REVIEW',
               'Song: '+(row['metadata'].get('Name','') or Path(row['path']).parent.name),
               'Artist: '+(row['metadata'].get('Artist','') or '(missing)'),
               'Audio: '+(Path(row['audio']).name if row['audio'] else '(needs matching recording)'),'',
               ('Scope: preserve authored tracks, fill missing difficulties, clean ALL difficulties. Listed sustain repairs change holds.' if self.four_fret else 'Scope: all guitar difficulties. Forced HOPO/strum intent is retained where supported; other instruments are omitted. Reported sustain repairs change holds.'),'']
        if row.get('sync_values'):
            values=row['sync_values'];lines += [f"Stored Offset: {values['offset_seconds']:g} s; song.ini delay: {values['delay_ms']:g} ms",'Synchronization: '+('manually reviewed for this source' if row.get('sync_review') else ('automatic — song.ini delay only' if row.get('synchronization',{}).get('automatic') else 'no adjustment needed')),'']
        if row.get('difficulty_review'):
            lines+=['DIFFICULTY REVIEW']+[f"{d}: {r['status']} | source {r['source']} | {r['original_gems']} → {r['output_gems']} gems" for d,r in row['difficulty_review'].items()]+['']
        lines += ['• '+message for message in row['errors']]
        lines += ['', 'PLANNED CHANGES — '+str(len(row['changes']))]
        for change in row['changes']:
            context=' / '.join(str(change[k]) for k in ('difficulty','tick','lane') if k in change)
            detail=', '.join(f'{key}: {value}' for key,value in change.items() if key not in ('action','difficulty','tick','lane','transfers','song_info'))
            lines.append('• '+change['action']+(' ['+context+']' if context else '')+(' — '+detail if detail else ''))
            for transfer in change.get('transfers',[]):lines.append('  Tick '+str(transfer['tick'])+' → '+('Green','Red','Yellow','Blue')[transfer['lane']]+', sustain '+str(transfer['result_length'])+' ticks')
        if not row['changes']:lines.append('No chart-note repairs proposed.')
        lines+=['','METADATA']+[f'{key}: {row["metadata"].get(key,"") or "(missing)"}' for key in FIELDS]
        action,why=audio_plan(row,self.keep_audio.isChecked())
        lines+=['','AUDIO: '+(row['audio'] or '(select matching recording)'),
                {'copy':'AUDIO PLAN: copy as-is — ','encode':'AUDIO PLAN: re-encode — ','none':'AUDIO PLAN: '}[action]+why,'OUTPUT: notes.chart + song.ogg + song.ini + validation/import reports','','REVIEW NOTES']
        lines+=['• '+message for message in row['warnings']]
        lines+=['','SOURCE: '+row['path']]
        self.details.setPlainText('\n'.join(lines))
    def share_manual_correction(self,old_path,value,changed):
        """Queue explicit source choices in the other existing workspace only.

        Do not copy converted notes, errors, or planned changes. Match exact
        original source paths, never titles or similar folder names.
        """
        other=getattr(self.owner,'cleaner' if self.four_fret else 'adapt',None)
        other=getattr(other,'bulk',other)
        if other is None or other is self:return
        matches=[i for i,row in enumerate(other.rows)
                 if Path(other._shared_corrections.get(i,row)['path']).resolve()==Path(old_path).resolve()]
        if len(matches)!=1:return
        i=matches[0]
        prior=other._shared_corrections.get(i,other.rows[i])
        pending=dict(prior)
        if 'path' in changed:
            pending['path']=value['path']
            pending['source_snapshot']=value.get('source_snapshot')
            pending['sync_review']=None
        if 'metadata' in changed:
            pending['metadata']=dict(value['metadata'])
            pending['manual_metadata']=True
        if 'audio' in changed:
            pending['audio']=value.get('audio')
            pending['manual_audio']=bool(value.get('manual_audio'))
            pending['sync_review']=None
        if 'sync_review' in changed:
            pending['sync_review']=value.get('sync_review')
        other._shared_corrections[i]=pending
        other.approve.setChecked(False);other.skip_button.hide()
        other.update_settings_gate()
        other.status.setText(f'{len(other._shared_corrections)} shared song correction(s) pending — apply settings to update this review. No scan started.')
        self.owner.log_line(f'SHARED_CORRECTION fields={sorted(changed)} path={old_path!r}')

    def recheck(self,index,**overrides):
        if self.owner.busy() or not self.require_applied_settings():return
        row=self.rows[index]
        changed=set(overrides);old_path=row['path']
        manual={'manual_metadata':'metadata' in overrides or bool(row.get('manual_metadata')),'manual_audio':bool(overrides['audio']) if 'audio' in overrides else bool(row.get('manual_audio'))}
        path=overrides.pop('path',row['path']);audio=overrides.pop('audio',row['audio'] or None);metadata=overrides.pop('metadata',{k:v for k,v in row['metadata'].items() if k in FIELDS})
        sync_review=overrides.pop('sync_review',row.get('sync_review'))
        self.approve.setChecked(False)
        # Do not mutate the approved row before the worker succeeds.
        if 'path' in changed or 'audio' in changed:
            if 'sync_review' not in changed:sync_review=None
        def ready(value):
            value.update({k:True for k,v in manual.items() if v})
            self.update_rows([(index,value)]);self.table.selectRow(index);self.show_details()
            if 'metadata' in changed:
                from .metadata_intelligence import Ledger,usable
                proposal=dict(value['metadata'],method='user edited song details')
                if all(usable(proposal.get(k)) for k in ('Name','Artist')):Ledger().record(row,proposal,'human approved')
                getattr(self,'metadata_suggestions',{}).pop(index,None);self.render_metadata_review()
            if changed:self.share_manual_correction(old_path,value,changed)
            self.status.setText('Edits retained in this review. '+('Chart still needs correction: '+ '; '.join(value['errors']) if value['errors'] else 'Ready for review and export.')+' Export writes these edits to a new folder; originals stay unchanged.')
        options=self.inspection_options()
        self.owner.run_job('Rechecking selected song…',lambda cancel:inspect_chart(path,audio,metadata,sync_review=sync_review,fingerprint_cache=self.fingerprint_cache,source_snapshot=row.get('source_snapshot'),capture_source=True,**options),ready)
    def review_sync(self):
        index=self.selected()
        if index is None or self.owner.busy():return
        row=self.rows[index]
        if not row.get('sync_source') or not row.get('audio_format'):
            self.status.setText('Choose a valid chart and matching recording before synchronization review.');return
        from .sync_gui import SynchronizationDialog
        try:dialog=SynchronizationDialog(row,self)
        except Exception as exc:self.status.setText('Cannot preview synchronization: '+str(exc));return
        try:
            if dialog.exec()==QDialog.Accepted:self.recheck(index,sync_review=dialog.review)
        finally:dialog.stop_media();dialog.deleteLater()
    def edit_metadata(self):
        index=self.selected()
        if index is None:return
        dialog=QDialog(self);dialog.setWindowTitle('Verify song metadata');form=QFormLayout(dialog);fields={}
        source=Path(self.rows[index]['path'])
        for label,value in [('Original folder',source.parent.name),('Filename',source.name),('Full source path',str(source))]:
            field=QLabel(value);field.setWordWrap(True);field.setTextInteractionFlags(Qt.TextSelectableByMouse);form.addRow(label,field)
        for key in FIELDS:
            edit=QLineEdit(self.rows[index]['metadata'].get(key,''));form.addRow(key+(' *' if key in ('Name','Artist') else ''),edit);fields[key]=edit
        buttons=QDialogButtonBox(QDialogButtonBox.Ok|QDialogButtonBox.Cancel);buttons.accepted.connect(dialog.accept);buttons.rejected.connect(dialog.reject);form.addRow(buttons)
        if dialog.exec()==QDialog.Accepted:self.recheck(index,metadata={k:e.text().strip() for k,e in fields.items()})
    def choose_audio(self):
        index=self.selected()
        if index is None:return
        path,_=QFileDialog.getOpenFileName(self,'Choose matching full recording','','Audio (*.ogg *.wav *.flac *.mp3 *.opus)')
        if path:self.recheck(index,audio=path)
    def choose_chart(self):
        index=self.selected()
        if index is None:return
        path,_=QFileDialog.getOpenFileName(self,'Choose chart for this song',self.rows[index]['path'],'Charts (*.chart *.mid *.midi)')
        if path:self.recheck(index,path=path,audio=None)
    def save_scan_report(self):
        path,_=QFileDialog.getSaveFileName(self,'Save scan diagnostics','GH3_scan_report.txt','Text (*.txt)')
        if not path:return
        from datetime import datetime
        lines=['GH3 Chart Studio scan report',datetime.now().astimezone().isoformat(),
               'Sources: '+'; '.join(str(r) for r in self.source_roots()),self.selection_summary.text(), 'SCAN PERFORMANCE: '+json.dumps(self.scan_metrics,sort_keys=True)]
        for row in self.rows:
            lines+=['',row['path'],'Title: '+row['metadata'].get('Name',''),
                    'Artist: '+row['metadata'].get('Artist',''),'Audio: '+row['audio']]
            if row.get('sync_values'):lines+=['TIMING: '+json.dumps(row['sync_values'])]
            if row.get('synchronization'):lines+=['REVIEWED SYNC: '+json.dumps(row['synchronization'])]
            for anchor in row.get('anchor_checks',[]):lines+=['ANCHOR: '+json.dumps(anchor)]
            lines+=['ERROR: '+e for e in row['errors']]+['WARNING: '+w for w in row['warnings']]
            if not row['errors']:lines.append('READY')
        try:
            Path(path).write_text('\n'.join(lines)+'\n',encoding='utf-8')
            self.status.setText('Scan report saved: '+path)
        except OSError as exc:self.status.setText('Could not save scan report: '+str(exc))
    def choose_output(self):
        path=QFileDialog.getExistingDirectory(self,'Choose where cleaned song folders will be saved',self.output_path.text())
        if path:self.output_path.setText(path)
    def browse_export(self):
        if self.owner.busy() or not self.require_applied_settings():return
        if not self.rows:self.status.setText('Choose a folder to scan first.');return
        if not any(self.table.item(i,0).checkState()==Qt.Checked for i in range(len(self.rows))):self.status.setText('No songs checked. Click Select all or check individual rows.');return
        if not self.approve.isChecked():self.status.setText('Check the review approval above, then use the export button.');return
        if not self.output_path.text().strip():self.status.setText('Set an output folder using Change output folder.');return
        output=Path(self.output_path.text().strip()).resolve()
        if self.root and not self.output_is_safe(output):
            self.status.setText('Cannot start: output must be outside the scanned source folders. Change output folder above.');return
        checked=[row for i,row in enumerate(self.rows) if self.table.item(i,0).checkState()==Qt.Checked and not row.get('meter_test') and not row.get('duplicate_of')]
        blocked=[row for row in checked if row['errors'] or row['song'] is None]
        if blocked:
            self.show_blocked(blocked,len(checked)-len(blocked));return
        output=self.confirm_export_destination(output,checked)
        if output is not None:self.export_to(output)
    def updated_exports(self,base,rows):
        """Songs in rows that were exported to this output before (their folders are replaced)."""
        from .song_identity import export_folder_path
        found=[];reserved={}
        for row in rows:
            if row.get('song') is None:continue
            dest=high_note_count_root(base) if row.get('high_note_count_test') or over_limit_gems(row['song']) else Path(base)
            names=reserved.setdefault(dest,set())
            try:folder=export_folder_path(dest,row['song'].metadata,row['path'],names)
            except OSError:continue
            names.add(folder.name.casefold())
            if folder.exists():found.append(folder)
        return found
    def confirm_export_destination(self,output,rows):
        """Ask where to export before every export; returns the chosen folder or None.

        The suggested folder is shown with what will happen there: songs exported
        there before get their folders replaced with the new version; everything
        else in it is left alone. Original song folders are never written.
        """
        from PySide6.QtWidgets import QMessageBox,QFileDialog
        while True:
            again=self.updated_exports(output,rows)
            box=QMessageBox(self);box.setIcon(QMessageBox.Question);box.setWindowTitle('Export to this folder?')
            box.setText(f'Export {len(rows)} '+('song' if len(rows)==1 else 'songs')+' to:\n'+str(output))
            box.setInformativeText(
                (f'{len(again)} of these songs were exported to this folder before. Their exported copies will be replaced with the new version. '
                 if again else 'New song folders will be created here. ')
                +'Other folders here are left alone. Your original song folders are never changed.')
            if again:box.setDetailedText('Replaced exported copies:\n'+'\n'.join(str(f) for f in again))
            export=box.addButton('Export here',QMessageBox.AcceptRole)
            other=box.addButton('Choose another folder…',QMessageBox.ActionRole)
            box.addButton(QMessageBox.Cancel);box.setDefaultButton(export)
            box.exec();clicked=box.clickedButton();box.deleteLater()
            if clicked is export:return output
            if clicked is not other:
                self.status.setText('Export cancelled. Nothing was written.');return None
            path=QFileDialog.getExistingDirectory(self,'Choose where cleaned song folders will be saved',str(output))
            if not path:continue
            chosen=Path(path).resolve()
            if self.root and not self.output_is_safe(chosen):
                QMessageBox.warning(self,'Choose another folder','That folder is inside your source song folders. Choose a folder outside them.')
                continue
            output=chosen;self.output_path.setText(str(chosen))
    def show_blocked(self,blocked,ready):
        """List checked songs that cannot export, with reasons, and offer to skip them."""
        lines=[f'{len(blocked)} checked '+('song cannot' if len(blocked)==1 else 'songs cannot')+' be exported as they are:','']
        for row in blocked:
            lines+=['CANNOT EXPORT: '+(row['metadata'].get('Name') or Path(row['path']).parent.name),
                    '  '+'; '.join(row['errors'] or ['No parsed chart is available']),'  '+row['path'],'']
        lines.append('Fix a song (for example Edit song details…, choose its audio, or review timing) and it becomes ready, '
                     'or skip these and export the rest. Skipped songs and their reasons are recorded in cleanup.log.')
        self.results.setPlainText('\n'.join(lines));self.detail_tabs.setCurrentWidget(self.results)
        if ready:
            self.skip_button.setText(f'Skip {len(blocked)} and export {ready}');self.skip_button.show()
            self.status.setText(f'{len(blocked)} of the checked songs cannot be exported (reasons in Results). '
                                f'Fix them, or click "Skip {len(blocked)} and export {ready}".')
        else:
            self.skip_button.hide()
            self.status.setText('None of the checked songs can be exported yet (reasons in Results). Fix them or check other songs.')
    def skip_blocked_and_export(self):
        self.skip_button.hide()
        if self.owner.busy() or not self.output_path.text().strip():return
        ready=[row for i,row in enumerate(self.rows) if self.table.item(i,0).checkState()==Qt.Checked
               and not row.get('meter_test') and not row.get('duplicate_of') and not row['errors'] and row['song'] is not None]
        output=self.confirm_export_destination(Path(self.output_path.text().strip()).resolve(),ready)
        if output is not None:self.export_to(output,skip_blocked=True)
    def export_time_signature_tests(self):
        from .cleaner import export_meter_tests
        if not self.require_applied_settings():return
        if self.owner.busy() or not self.approve.isChecked():
            self.status.setText('Review and approve changes before experimental export.');return
        if not self.output_path.text().strip():return
        path=Path(self.output_path.text().strip()).resolve()
        if not self.output_is_safe(path):self.status.setText('Choose an output outside the source folders.');return
        roots=self.source_roots();options=self.inspection_options()
        from .cleaner import safe_export_destination
        if not all(safe_export_destination(root,path/'Time signature tests') for root in roots):
            self.status.setText('Unsafe time-signature test destination.');return
        candidates=[r for r in self.rows if r.get('meter_test') and not r.get('duplicate_of')]
        if not candidates:return
        def work(cancel):
            return export_meter_tests(candidates,path,roots,options,cancel,self.owner.worker.progress.emit)
        def ready(results):
            self.last_output=path
            self.status.setText(f'Time-signature test export: {sum(r["status"]=="exported" for r in results)} exported; {sum(r["status"]=="failed" for r in results)} failed. See Time signature tests / cleanup.log.')
            self.results.setPlainText('\n'.join(str(r.get('folder') or r.get('error') or r['source']) for r in results))
            self.detail_tabs.setCurrentWidget(self.results);self.approve.setChecked(False)
        self.owner.run_job('Exporting experimental time-signature pairs…',work,ready,True)

    def export_reviewed_tests(self):
        """Stage only explicitly reviewed compatibility repairs outside normal output."""
        if self.owner.busy() or not self.rows or not self.require_applied_settings():return
        if not self.approve.isChecked():
            self.status.setText('Review the changes and check the approval box before test export.');return
        if not self.root:return
        actions={'remove unsupported guitar MIDI SysEx','neutralize unsupported meter to 4/4','reduce high-density GH3 Wii track'}
        candidates=[row for i,row in enumerate(self.rows)
                    if self.table.item(i,0) is not None
                    and self.table.item(i,0).checkState()==Qt.Checked
                    and any(change.get('action') in actions for change in row.get('changes',[]))]
        if not candidates:
            self.status.setText('No checked songs have reviewed SysEx, odd-meter or high-density fixes. Enable the options above and select the affected songs.');return
        blocked=[row for row in candidates if row['errors'] or row['song'] is None]
        if blocked:
            self.show_blocked(blocked,len(candidates)-len(blocked));return
        destination=(self.root if self.root.name.casefold()=='desktop' else self.root.parent)/'GH3 Compatibility Test v0.18.22'
        destination=destination/(self.root.name if len(self.source_roots())==1 else 'Combined Songs')
        self.export_to(destination,selected_rows=candidates)

    def export_to(self,path,skip_blocked=False,selected_rows=None):
        if self.owner.busy() or not self.require_applied_settings() or not self.approve.isChecked():return
        selected=list(selected_rows) if selected_rows is not None else [row for i,row in enumerate(self.rows) if self.table.item(i,0).checkState()==Qt.Checked]
        skipped=[row for row in selected if row['errors'] or row['song'] is None] if skip_blocked else []
        selected=[row for row in selected if row not in skipped and not row.get('meter_test') and not row.get('duplicate_of')]
        if not selected:self.status.setText('Check at least one song.');return
        path=Path(path).resolve()
        if not self.output_is_safe(path):self.status.setText('Cannot start: output must be outside source, or inside the dedicated GH3 output folder on Desktop.');return
        keep_audio=self.keep_audio.isChecked()
        if selected_rows is None:
            # Unchecked duplicates are recorded in the log so every scanned song is accounted for.
            skipped+=[dict(row,skip_reason='Duplicate ('+row['duplicate_of']['reason']+') of '+row['duplicate_of']['path'])
                      for i,row in enumerate(self.rows) if row.get('duplicate_of')]
        if selected_rows is None:
            skipped += [dict(r,skip_reason='Set aside for time-signature testing') for r in self.rows if r.get('meter_test') and not r.get('duplicate_of')]
        roots=self.source_roots()
        test_base=None
        if any(r.get('high_note_count_test') or (r.get('song') and over_limit_gems(r['song'])) for r in selected if not r['errors']):
            try:
                test_base=high_note_count_root(path)
                if not self.output_is_safe(test_base):raise ChartError('Choose a safe separate high-note-count output folder')
            except (ChartError,ValueError) as exc:
                self.status.setText(str(exc));return
        def work(cancel):
            return export_cleaned(selected,path,roots,cancel,self.owner.worker.progress.emit,skipped=skipped,keep_original_audio=keep_audio,high_note_count_destination=test_base)
        self.owner.goal='orange' if self.four_fret else 'clean';self.steps.set_step(2)
        self.status.setText(f'Starting cleanup of {len(selected)} checked songs. Output: {path}')
        def ready(results):
            self.last_output=Path(path) if Path(path).is_dir() else None
            done=[r for r in results if r['status']!='skipped']
            self.status.setText(f'Export finished: {sum(r["status"]=="exported" for r in results)} exported, {sum(r["status"]=="failed" for r in results)} failed'
                                +(f', {len(skipped)} skipped' if skipped else '')+f'; {len(selected)-len(done)} unprocessed. Open results & logs for details.')
            lines=['OUTPUT: '+str(path)]+(['HIGH NOTE COUNT TEST OUTPUT: '+str(test_base)] if test_base else [])+['LOG: '+str(path/'cleanup.log')]+['']
            for result in results:
                lines.append({'exported':'EXPORTED: ','skipped':'SKIPPED: '}.get(result['status'],'NEEDS HELP: ')+result['source'])
                if result.get('high_note_count_test'):lines.append('EXPERIMENTAL HIGH NOTE COUNT — TEST INDIVIDUALLY')
                lines.append(result.get('folder',result.get('error','')))
                if result.get('audio_recovered'):lines.append('Audio recovered automatically with FFmpeg; see validation.json for checks.')
                lines.append('')
            self.results.setPlainText('\n'.join(lines));self.detail_tabs.setCurrentWidget(self.results);self.approve.setChecked(False)
        self.owner.run_job('Cleaning and exporting song folders…',work,ready,True)
    def open_folder(self):
        if self.last_output:QDesktopServices.openUrl(QUrl.fromLocalFile(str(self.last_output)))
    def update_busy(self,busy,cancellable):
        for widget in (self.bulk_source,self.bulk_sustains,self.open_note_mode,self.sysex_cleanup,self.odd_meter_cleanup,self.scan_button,self.metadata_action,self.audio_action,self.chart_action,self.table,self.approve,self.export_button,self.select_all,self.select_ready,self.select_none,self.output_path,self.output_button,self.save_report,self.search,self.filter,self.select_issue,self.song_actions_button,self.metadata_apply,self.metadata_local,self.metadata_lookup,self.metadata_ledger,self.metadata_review,self.sync_action,self.skip_button,self.test_export_button,self.keep_audio,self.add_source_button,self.retry_scan,self.meter_test_button):widget.setEnabled(not busy)
        self.update_settings_gate()
        self.cancel_button.setEnabled(busy and cancellable)
        self.open_output.setEnabled(not busy and self.last_output is not None)
        if not busy:
            self._rollback_compatibility()  # failed worker never delivered a complete result
            self.show_details()
