"""0.18.7: blank audio tags are removed, song info edits are listed for review.

Bob's Zakk Wylde Guitar Battle song.ogg (FL Studio export) carries TITLE, GENRE,
ARTIST, COMMENT and CONTACT tags with empty values. Export copied the empty
COMMENT into the new song.ogg and libsndfile refused it: "Error : bad string."
"""
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
from gh3studio.song_identity import plan_audio_tags
from gh3studio.audio_export import export_ogg
from gh3studio.cleaner import planned_song_info_changes, scan_charts, export_cleaned

ZAKK_TAGS = {'title': '', 'genre': '', 'artist': '', 'comment': '', 'software': 'FL Studio'}
ZAKK_INI = {'Name': 'Zakk Wylde Guitar Battle', 'Artist': 'Zakk Wylde', 'Album': 'Guitar Hero World Tour',
            'Genre': 'Heavy Metal', 'Year': '2008'}


def fake_source_tags(monkeypatch, source, tags):
    """Report `tags` for `source` only; every other file (the export) reads normally."""
    original = sf.SoundFile.copy_metadata
    def copy_metadata(self):
        return dict(tags) if Path(self.name).resolve() == Path(source).resolve() else original(self)
    monkeypatch.setattr(sf.SoundFile, 'copy_metadata', copy_metadata)


def test_libsndfile_refuses_empty_tag_which_is_the_reported_failure(tmp_path):
    with sf.SoundFile(tmp_path / 'probe.ogg', 'w', format='OGG', subtype='VORBIS', samplerate=44100, channels=2) as target:
        target.title = 'ok'
        with pytest.raises(sf.LibsndfileError, match='bad string'):
            target.comment = ''


def test_plan_fills_identity_and_removes_only_blank_tags():
    desired, changes = plan_audio_tags(dict(ZAKK_TAGS, copyright='  ', license='CC-BY'), ZAKK_INI)
    assert desired == {'title': 'Zakk Wylde Guitar Battle', 'artist': 'Zakk Wylde', 'album': 'Guitar Hero World Tour',
                       'genre': 'Heavy Metal', 'date': '2008', 'software': 'FL Studio', 'license': 'CC-BY'}
    removed = sorted(c['field'] for c in changes if c['action'] == 'remove empty audio tag')
    assert removed == ['Comment', 'Copyright']
    filled = {c['field']: (c['from'], c['to']) for c in changes if c['action'] == 'set audio tag from song details'}
    assert filled['Title'] == ('(empty)', 'Zakk Wylde Guitar Battle') and filled['Year'] == ('(empty)', '2008')
    assert all(c['song_info'] for c in changes)
    assert not any(v == '' or not str(v).strip() for v in desired.values())


def test_plan_keeps_matching_and_nonblank_tags_without_edits():
    tags = {'title': 'Song', 'artist': 'Band', 'comment': 'mastered 2009'}
    desired, changes = plan_audio_tags(tags, {'Name': 'Song', 'Artist': 'Band'})
    assert desired == tags and changes == []


def test_scan_time_plan_matches_export_reuse_rule():
    row = {'audio_format': 'OGG/VORBIS', 'audio_tags': {'title': 'Song', 'artist': 'Band', 'comment': ''}}
    # Copied unchanged: a blank tag in a copied original is harmless and stays.
    assert planned_song_info_changes(row, {'Name': 'Song', 'Artist': 'Band'}) == []
    # Rewritten (details differ): the blank tag is removed and listed.
    changes = planned_song_info_changes(row, {'Name': 'Song (Live)', 'Artist': 'Band'})
    assert {c['field'] for c in changes} == {'Title', 'Comment'}
    assert planned_song_info_changes(dict(row, audio_format='WAV/PCM_16'), {'Name': 'Song', 'Artist': 'Band'})[0]['field'] == 'Comment'
    assert planned_song_info_changes({}, {'Name': 'x'}) == []


def test_export_with_blank_tags_succeeds_and_reports_removals(tmp_path, monkeypatch):
    source = tmp_path / 'song.wav'
    sf.write(source, np.zeros((44100, 2), dtype='float32'), 44100)
    fake_source_tags(monkeypatch, source, ZAKK_TAGS)
    report = export_ogg(source, tmp_path / 'song.ogg', ZAKK_INI, reconcile_metadata=True)
    with sf.SoundFile(tmp_path / 'song.ogg') as output:
        tags = output.copy_metadata()
    assert tags['title'] == 'Zakk Wylde Guitar Battle' and tags['artist'] == 'Zakk Wylde' and tags['genre'] == 'Heavy Metal'
    assert 'comment' not in tags or tags['comment']
    assert [c['field'] for c in report['tag_changes'] if c['action'] == 'remove empty audio tag'] == ['Comment']
    assert any('Removed empty audio tags' in w for w in report['metadata_warnings'])
    assert report['frames'] == 44100 and report['fully_decoded']


def test_collection_export_with_blank_tags_logs_song_info(tmp_path, monkeypatch):
    from test_cleaner import fixture
    root = tmp_path / 'pack'
    chart = fixture(root / 'zakk', metadata=dict(ZAKK_INI))
    fake_source_tags(monkeypatch, chart.parent / 'song.wav', ZAKK_TAGS)
    rows = scan_charts(root)
    assert not rows[0]['errors']
    planned = [c for c in rows[0]['changes'] if c.get('song_info')]
    assert any(c['field'] == 'Comment' and c['to'] == '(removed)' for c in planned)
    results = export_cleaned(rows, tmp_path / 'out', root)
    assert results[0]['status'] == 'exported', results[0].get('error')
    assert any(c['field'] == 'Comment' for c in results[0]['song_info_changes'])
    log = (tmp_path / 'out' / 'cleanup.log').read_text(encoding='utf-8')
    assert 'SONG INFO | ' in log and 'Comment: (empty) -> (removed)' in log


def test_gui_lists_every_song_info_edit_in_one_table(tmp_path, monkeypatch):
    from test_gui import wait
    from test_cleaner import fixture
    from PySide6.QtWidgets import QApplication
    from gh3studio.gui import Window
    app = QApplication.instance() or QApplication([])
    root = tmp_path / 'pack'
    one = fixture(root / 'one', metadata=dict(ZAKK_INI))
    fixture(root / 'two', metadata={'Name': '03. Other Song', 'Artist': 'Band'})
    fake_source_tags(monkeypatch, one.parent / 'song.wav', ZAKK_TAGS)
    w = Window(); w.show(); panel = w.cleaner
    panel.scan(root); wait(w); app.processEvents()
    expected = [(i, c) for i, r in enumerate(panel.rows) for c in r['changes'] if c.get('song_info')]
    assert panel.song_info.rowCount() == len(expected) > 0
    songs = {panel.song_info.item(r, 0).text() for r in range(panel.song_info.rowCount())}
    assert songs == {'Zakk Wylde Guitar Battle', 'Other Song'}
    fields = [panel.song_info.item(r, 1).text() for r in range(panel.song_info.rowCount())]
    assert 'Comment' in fields and 'Title' in fields
    assert panel.detail_tabs.tabText(panel.detail_tabs.indexOf(panel.song_info)).startswith('Song info changes (')
    last = panel.song_info.rowCount() - 1
    panel.open_song_info_row(last, 0)
    assert panel.table.currentRow() == panel.song_info_rows[last]
    w.close(); app.processEvents()
