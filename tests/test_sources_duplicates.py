"""0.18.28: several song sources per review, duplicate songs kept once, audio plan."""
import shutil
from pathlib import Path
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFileDialog
from gh3studio import cleaner_gui
from gh3studio.cleaner import normalize_source_roots, mark_duplicates, export_destinations, audio_plan, scan_charts
from gh3studio.model import ChartError
from gh3studio.gui import Window
from test_gui import app, wait
from test_cleaner import fixture


def test_sources_are_deduplicated_and_nested_ones_dropped(tmp_path):
    a, b = tmp_path / 'Pack A', tmp_path / 'Pack B'
    (a / 'Tier 1').mkdir(parents=True); b.mkdir()
    assert normalize_source_roots([a, b, a / 'Tier 1', a]) == [a.resolve(), b.resolve()]
    assert normalize_source_roots([a / 'Tier 1', a]) == [a.resolve()]
    with pytest.raises(ChartError):
        normalize_source_roots([tmp_path / 'missing'])


def test_duplicates_identical_files_and_same_title(tmp_path):
    a, b = tmp_path / 'A', tmp_path / 'B'
    fixture(a / 'Metallica - One', metadata={'Name': 'One', 'Artist': 'Metallica'})
    fixture(a / 'Band - Other', metadata={'Name': 'Other', 'Artist': 'Band'})
    shutil.copytree(a / 'Metallica - One', b / 'copy of One')                        # identical files
    fixture(b / 'one again', metadata={'Name': 'ONE!', 'Artist': 'metallica'})          # same song, other chart
    rows = scan_charts(a) + scan_charts(b)
    by = {Path(r['path']).parent.name: r for r in rows}
    one, other, copy, again = by['Metallica - One'], by['Band - Other'], by['copy of One'], by['one again']
    assert rows.index(one) < rows.index(copy) and rows.index(one) < rows.index(again)   # source order: A before B
    changed = mark_duplicates(rows)
    assert one.get('duplicate_of') is None and other.get('duplicate_of') is None and len(changed) == 2
    assert copy['duplicate_of'] == {'path': one['path'], 'reason': 'identical files'}
    assert again['duplicate_of'] == {'path': one['path'], 'reason': 'same artist and title'}
    one['errors'] = ['blocked']                                                         # prefer a ready copy
    mark_duplicates(rows)
    assert copy.get('duplicate_of') is None and one['duplicate_of']['path'] == copy['path']


def test_destinations_one_shared_collection():
    plan = export_destinations([Path('/x/Songs'), Path('/y/Songs'), Path('/z/Pack')], '/out')
    assert list(plan.values()) == [Path('/out')]*3
    assert export_destinations([Path('/x/Songs')], '/out') == {Path('/x/Songs'): Path('/out')}


def test_audio_plan_reasons():
    ogg = {'audio_format': 'OGG/VORBIS', 'audio_tags': {'title': 'Old'}, 'metadata': {'Name': 'New'}}
    assert audio_plan(ogg)[0] == 'copy'
    assert audio_plan(ogg, keep_original_audio=False)[0] == 'encode'
    assert audio_plan(dict(ogg, audio_format='MP3/MPEG_LAYER_III'))[0] == 'encode'
    assert audio_plan(dict(ogg, audio_stems=['a', 'b']))[0] == 'encode'
    assert audio_plan(dict(ogg, synchronization={'audio_padding_frames': 10}))[0] == 'encode'
    assert audio_plan({})[0] == 'none'


def build_sources(tmp_path):
    a, b = tmp_path / 'Pack A', tmp_path / 'Pack B'
    fixture(a / 'Metallica - One', metadata={'Name': 'One', 'Artist': 'Metallica'})
    fixture(a / 'Deep' / 'Er' / 'Band - Other', metadata={'Name': 'Other', 'Artist': 'Band'})
    shutil.copytree(a / 'Metallica - One', b / 'Metallica - One')
    fixture(b / 'Solo Act - Third', metadata={'Name': 'Third', 'Artist': 'Solo Act'})
    return a, b


def test_gui_scans_several_sources_skips_duplicates_and_exports_one_collection(app, tmp_path):
    a, b = build_sources(tmp_path)
    w = Window(); w.show(); panel = w.cleaner
    w.start_guided('clean', [str(a), str(b), str(a / 'Deep')]); wait(w)
    assert panel.source_roots() == [a.resolve(), b.resolve()] and panel.source_label.text().startswith('2 sources')
    assert len(panel.rows) == 4 and {Path(r['source_root']) for r in panel.rows} == {a.resolve(), b.resolve()}
    dup = [i for i, r in enumerate(panel.rows) if r.get('duplicate_of')]
    assert len(dup) == 1 and panel.table.item(dup[0], 0).checkState() == Qt.Unchecked
    assert panel.table.item(dup[0], 3).text().startswith('Duplicate · skipped (identical files')
    assert '1 duplicates' in panel.selection_summary.text() and 'duplicates unchecked' in panel.status.text()
    panel.filter.setCurrentIndex(3)
    assert [i for i in range(4) if not panel.table.isRowHidden(i)] == dup
    panel.filter.setCurrentIndex(0)
    panel.select_all.click()
    assert panel.table.item(dup[0],0).checkState()==Qt.Unchecked
    assert not panel.table.item(dup[0],0).flags() & Qt.ItemIsUserCheckable

    base = Path(panel.output_path.text())
    assert base == (tmp_path / 'GH3 Cleaned Output' / 'Combined Songs').resolve()
    panel.approve.setChecked(True); panel.export_button.click(); wait(w)
    assert sorted(p.name for p in base.iterdir() if p.is_dir()) == ['Band - Other', 'Metallica - One', 'Solo Act - Third']
    import json
    summary=json.loads((base/'cleanup_summary.json').read_text(encoding='utf-8'))
    assert len(summary['results'])==4 and summary['requested']==3 and summary['skipped']==1
    log_b = (base / 'cleanup.log').read_text(encoding='utf-8')
    assert 'SKIPPED | ' in log_b and 'Duplicate (identical files) of' in log_b and 'Traceback' not in log_b
    assert '3 exported, 0 failed, 1 skipped' in panel.status.text()
    w.close(); app.processEvents()


def test_add_source_does_not_search_existing_sources_again(app, tmp_path, monkeypatch):
    a, b = build_sources(tmp_path)
    searched = []
    real = cleaner_gui.discover_charts
    monkeypatch.setattr(cleaner_gui, 'discover_charts', lambda root, *x, **k: searched.append(Path(root).name) or real(root, *x, **k))
    w = Window(); w.show(); panel = w.cleaner
    panel.scan(a); wait(w)
    assert searched == ['Pack A'] and len(panel.rows) == 2
    monkeypatch.setattr(QFileDialog, 'getExistingDirectory', lambda *args, **kwargs: str(b))
    panel.add_source_button.click(); wait(w)
    assert searched == ['Pack A', 'Pack B'] and len(panel.rows) == 4
    assert panel.source_roots() == [a.resolve(), b.resolve()]
    w.close(); app.processEvents()


def test_details_show_whether_audio_is_copied_or_reencoded(app, tmp_path):
    a, _ = build_sources(tmp_path)
    w = Window(); w.show(); panel = w.cleaner
    panel.scan(a); wait(w)
    panel.table.selectRow(0); panel.show_details()
    text = panel.details.toPlainText()
    assert 'AUDIO PLAN: re-encode — the recording is WAV' in text       # fixtures use WAV recordings
    w.close(); app.processEvents()

def test_shared_export_rejects_destination_inside_any_source(tmp_path):
    from gh3studio.cleaner import export_cleaned
    a,b=build_sources(tmp_path)
    rows=scan_charts(a)+scan_charts(b)
    with pytest.raises(ChartError):
        export_cleaned(rows,b/'unsafe',[a,b])
    assert not (b/'unsafe').exists()
