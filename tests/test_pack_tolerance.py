"""0.18.9: fixes from Bob's Facelift Pack 1 run (25 exported / 10 failed on 0.18.8).

- Year tags written as ', 2008' (Frets on Fire convention in chart/song.ini).
- 'data byte must be in range 0..127' (Attack Attack!, Machine Head, Frankenstein).
- 'Events, tick 19920: Extra data' (Joan Jett: quotes inside an event's text).
- 'Non-/4 time signature' (4 songs): exact x/4 equivalents are rewritten.
- 'Ogg Vorbis audio read-back mismatch' (Slash): recording header length vs decoded.
"""
from pathlib import Path
import struct
import mido
import numpy as np
import pytest
import soundfile as sf
from gh3studio.audio_export import export_ogg
from gh3studio.chartio import read_chart, write_chart
from gh3studio.cleaner import inspect_chart, export_cleaned, rewrite_meters_as_quarters
from gh3studio.midiio import read_midi
from gh3studio.model import Song, ChartError
from gh3studio.song_identity import plan_audio_tags
from test_cleaner import fixture
from test_midi_tolerance import write as write_mid, on, off


# ---- year ------------------------------------------------------------------
@pytest.mark.parametrize('year,original,expected', [
    (', 2008', '', '2008'),
    (', 1989', '', '1989'),
    (',2007', '2010', '2007'),
    ('2009', '2009-09-20', '2009-09-20'),     # fuller date for the same year is kept
    (', 2008', '2008-07-07', '2008-07-07'),
    ('1978', '1984', '1978'),
])
def test_year_tag_drops_fof_comma_and_keeps_fuller_same_year_date(year, original, expected):
    desired, changes = plan_audio_tags({'date': original} if original else {}, {'Year': year})
    assert desired['date'] == expected
    assert not any(c['to'].startswith(',') for c in changes)
    assert bool([c for c in changes if c['field'] == 'Year']) == (original != expected)


# ---- MIDI data bytes --------------------------------------------------------
def test_out_of_range_midi_data_byte_is_read_like_clone_hero(tmp_path):
    clean = write_mid(tmp_path / 'clean.mid', [
        ('PART GUITAR', [on(96), off(96, 96), on(97, 96), off(97, 96)]),
        ('PART VOCALS', [mido.Message('note_on', note=60, velocity=101, time=0), mido.Message('note_off', note=60, velocity=0, time=96)])])
    data = clean.read_bytes()
    assert data.count(b'\x90\x3c\x65') == 1
    bad = tmp_path / 'bad.mid'
    bad.write_bytes(data.replace(b'\x90\x3c\x65', b'\x90\x3c\xe5'))
    with pytest.raises(Exception, match='data byte must be in range'):
        mido.MidiFile(bad)
    expected, song = read_midi(clean), read_midi(bad)
    assert song.tracks == expected.tracks and song.tempos == expected.tempos
    assert any('out-of-range data values' in w for w in song.warnings)
    assert not any('out-of-range' in w for w in expected.warnings)


def test_other_midi_errors_are_not_hidden(tmp_path):
    path = tmp_path / 'broken.mid'
    path.write_bytes(b'MThd\x00\x00\x00\x06\x00\x01\x00\x01\x00\xc0MTrk\x00\x00\x00\x10\x00')
    with pytest.raises(Exception) as caught:
        read_midi(path)
    assert 'out-of-range' not in str(caught.value)


# ---- chart event text -------------------------------------------------------
def test_quotes_inside_event_text_are_read_and_export_cleanly(tmp_path):
    path = fixture(tmp_path / 'joan')
    song = read_chart(path); song.events = [(19920, 'PLACEHOLDER'), (20000, 'UNQUOTED')]; write_chart(song, path)
    text = path.read_text(encoding='utf-8')
    assert '"PLACEHOLDER"' in text and '"UNQUOTED"' in text
    path.write_text(text.replace('"PLACEHOLDER"', '"section "Guitar Solo""').replace('"UNQUOTED"', 'end'), encoding='utf-8')
    song = read_chart(path)
    assert song.events == [(19920, "section 'Guitar Solo'"), (20000, 'end')]
    assert any('tick 19920' in w for w in song.warnings)
    out = tmp_path / 'round.chart'
    write_chart(song, out)
    assert read_chart(out).events == song.events
    assert '\\"' not in out.read_text(encoding='utf-8')


# ---- time signatures --------------------------------------------------------
def test_exact_meters_rewritten_and_others_reported():
    song = Song(signatures=[(0, 6, 8), (768, 12, 8), (1536, 2, 2), (2304, 3, 4), (3072, 3, 8)])
    changes, unresolved = rewrite_meters_as_quarters(song)
    assert unresolved == ['3/8 at tick 3072'] and changes == []
    assert song.signatures[0] == (0, 6, 8)          # nothing changed while one is unresolved
    song.signatures = song.signatures[:4]
    changes, unresolved = rewrite_meters_as_quarters(song)
    assert unresolved == [] and song.signatures == [(0, 3, 4), (768, 6, 4), (1536, 4, 4), (2304, 3, 4)]
    assert [(c['from'], c['to']) for c in changes] == [('6/8', '3/4'), ('12/8', '6/4'), ('2/2', '4/4')]


def test_six_eight_song_exports_as_three_four_with_same_notes_and_tempo(tmp_path):
    plain = fixture(tmp_path / 'pack' / 'plain', metadata={'Name': 'Plain', 'Artist': 'A'})
    path = fixture(tmp_path / 'pack' / 'compound', metadata={'Name': 'Compound', 'Artist': 'A'})
    song = read_chart(path); song.signatures = [(0, 4, 4), (768, 6, 8)]; write_chart(song, path)
    rows = [inspect_chart(plain), inspect_chart(path)]
    assert not any(r['errors'] for r in rows), [r['errors'] for r in rows]
    assert any(c['action'] == 'rewrite time signature' and c['to'] == '3/4' for c in rows[1]['changes'])
    results = export_cleaned(rows, tmp_path / 'out', tmp_path / 'pack')
    assert all(r['status'] == 'exported' for r in results), [r.get('error') for r in results]
    reference, out = (read_chart(Path(r['folder']) / 'notes.chart') for r in results)
    assert out.signatures == [(0, 4, 4), (768, 3, 4)]
    assert out.tempos == reference.tempos and out.tracks == reference.tracks


def test_seven_eight_still_blocks_with_a_clear_reason(tmp_path):
    path = fixture(tmp_path / 'song')
    song = read_chart(path); song.signatures = [(0, 7, 8)]; write_chart(song, path)
    errors = inspect_chart(path)['errors']
    assert errors and '7/8 at tick 0' in errors[0] and 'no exact x/4 equivalent' in errors[0]


# ---- Ogg stated length vs decoded length -----------------------------------
# test_real_ogg_with_overstated_length_exports builds a real file whose last-page
# granule is past the audio. The other tests state the header length directly
# (SoundFile.frames) so each branch is exercised exactly.
def overstate_frames(monkeypatch, files, extra):
    original = sf.SoundFile.frames
    targets = {Path(f).resolve() for f in files}
    def frames(self):
        value = original.fget(self)
        if self.mode == 'r' and Path(self.name).resolve() in targets:
            return value + extra
        return value
    monkeypatch.setattr(sf.SoundFile, 'frames', property(frames))


def decoded_frames(path):
    """Frames that really decode. Not SoundFile.blocks(): it pads to the stated length."""
    total = 0
    with sf.SoundFile(path) as stream:
        while len(block := stream.read(65536, always_2d=True)):
            total += len(block)
    return total


def _ogg_crc(data):
    table = []
    for i in range(256):
        r = i << 24
        for _ in range(8):
            r = ((r << 1) ^ 0x04C11DB7) if r & 0x80000000 else (r << 1)
        table.append(r & 0xFFFFFFFF)
    crc = 0
    for byte in data:
        crc = ((crc << 8) & 0xFFFFFFFF) ^ table[((crc >> 24) & 0xFF) ^ byte]
    return crc


def overstated_ogg(path, frames, extra):
    """A real Vorbis file whose last page claims `extra` more frames than it holds."""
    write_source(path, frames)
    data = bytearray(path.read_bytes())
    last = data.rindex(b'OggS')
    struct.pack_into('<q', data, last + 6, frames + extra)
    struct.pack_into('<I', data, last + 22, 0)
    size = 27 + data[last + 26] + sum(data[last + 27:last + 27 + data[last + 26]])
    struct.pack_into('<I', data, last + 22, _ogg_crc(bytes(data[last:last + size])))
    path.write_bytes(bytes(data))


@pytest.mark.parametrize('reencode', [True, False])
def test_real_ogg_with_overstated_length_exports(tmp_path, reencode):
    """Reproduces "Ogg Vorbis audio read-back mismatch" with a real file."""
    source = tmp_path / 'song.ogg'
    overstated_ogg(source, 44100, 1000)
    with sf.SoundFile(source) as stream:
        stated = stream.frames
    actual = decoded_frames(source)
    assert stated == 45100 and actual < stated
    report = export_ogg(source, tmp_path / 'out.ogg', {'Name': 'Changed'} if reencode else None, reconcile_metadata=reencode)
    assert any('start and chart timing are unchanged' in w.lower() for w in report['metadata_warnings']), report
    assert decoded_frames(tmp_path / 'out.ogg') == actual


def write_source(path, frames=44100):
    sf.write(path, np.random.default_rng(1).uniform(-.3, .3, (frames, 2)).astype('float32'), 44100, format='OGG', subtype='VORBIS')
    return frames


@pytest.mark.parametrize('reencode', [True, False])
def test_recording_header_slightly_longer_than_audio_exports(tmp_path, monkeypatch, reencode):
    source = tmp_path / 'song.ogg'
    decoded = write_source(source)
    # A copied original carries the same header, so the copy states it too.
    overstate_frames(monkeypatch, [source] if reencode else [source, tmp_path / 'out.ogg'], 1000)
    report = export_ogg(source, tmp_path / 'out.ogg', {'Name': 'Changed'} if reencode else None, reconcile_metadata=reencode)
    assert report['operation'] == ('encoded_to_vorbis' if reencode else 'copied_without_reencoding')
    assert any('start and chart timing are unchanged' in w.lower() for w in report['metadata_warnings']), report
    assert decoded_frames(tmp_path / 'out.ogg') == decoded


def test_recording_far_shorter_than_its_header_is_refused(tmp_path, monkeypatch):
    source = tmp_path / 'song.ogg'
    write_source(source)
    overstate_frames(monkeypatch, [source], 3 * 44100)
    with pytest.raises(ChartError) as caught:
        export_ogg(source, tmp_path / 'out.ogg', {'Name': 'Changed'}, reconcile_metadata=True)
    assert 'header says' in str(caught.value)


def test_read_back_mismatch_names_the_values(tmp_path, monkeypatch):
    from gh3studio import audio_export
    source = tmp_path / 'song.wav'
    sf.write(source, np.zeros((4410, 2), dtype='float32'), 44100)
    real = audio_export.sf.SoundFile
    class MonoReadBack(real):
        @property
        def channels(self):
            value = real.channels.fget(self)
            return 1 if self.mode == 'r' and Path(self.name).name == 'out.ogg' else value
    monkeypatch.setattr(audio_export.sf, 'SoundFile', MonoReadBack)
    with pytest.raises(ChartError) as caught:
        export_ogg(source, tmp_path / 'out.ogg', {'Name': 'x'}, reconcile_metadata=True)
    assert 'expected 4410 frames, 44100 Hz, 2 ch; got 4410 frames, 44100 Hz, 1 ch' in str(caught.value)


# ---- skipping songs that cannot be exported ----------------------------------
def test_skipped_songs_are_logged_with_reason_and_not_attempted(tmp_path):
    good = fixture(tmp_path / 'pack' / 'good')
    bad = fixture(tmp_path / 'pack' / 'bad')
    song = read_chart(bad); song.signatures = [(0, 7, 8)]; write_chart(song, bad)
    rows = [inspect_chart(good), inspect_chart(bad)]
    assert not rows[0]['errors'] and rows[1]['errors']
    results = export_cleaned([rows[0]], tmp_path / 'out', tmp_path / 'pack', skipped=[rows[1]])
    assert [r['status'] for r in results] == ['skipped', 'exported']
    assert results[0]['error'] == '; '.join(rows[1]['errors'])
    log = (tmp_path / 'out' / 'cleanup.log').read_text(encoding='utf-8')
    assert 'SKIPPED | ' + str(bad) in log and 'Traceback' not in log
    assert 'skipped=1 | unprocessed=0' in log
    import json
    summary = json.loads((tmp_path / 'out' / 'cleanup_summary.json').read_text(encoding='utf-8'))
    assert summary['skipped'] == 1 and summary['processed'] == 1


def test_gui_offers_skip_only_when_some_songs_can_export(tmp_path):
    from test_gui import wait
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication
    from gh3studio.gui import Window
    app = QApplication.instance() or QApplication([])
    bad = fixture(tmp_path / 'pack' / 'bad'); bad.write_text('broken', encoding='utf-8')
    w = Window(); w.show(); panel = w.cleaner
    panel.scan(tmp_path / 'pack'); wait(w)
    panel.set_checked(True); panel.approve.setChecked(True); panel.output_path.setText(str(tmp_path / 'out'))
    panel.export_button.click()
    assert panel.skip_button.isHidden() and 'None of the checked songs' in panel.status.text()
    assert not (tmp_path / 'out').exists()
    w.close(); app.processEvents()


# ---- explicit, opt-in GH3-compatibility cleanup ---------------------------
def test_sysex_requires_review_and_preserves_midi_timing(tmp_path):
    path = write_mid(tmp_path/'sysex.mid', [('PART GUITAR', [
        mido.Message('sysex', data=(0x50, 0x53, 0, 0, 1, 0), time=0),
        on(96, 96), off(96, 96),
    ])])
    with pytest.raises(ChartError, match='SysEx'):
        read_midi(path)
    song = read_midi(path, strip_guitar_sysex=True)
    assert [(n.tick, n.lane, n.length) for n in song.tracks['Expert']] == [(96, 0, 96)]
    assert song.tempos[0][0] == 0
    assert any('Reviewed SysEx cleanup: removed 1' in w for w in song.warnings)


def test_odd_meter_review_preserves_note_ticks_and_tempo(tmp_path):
    source = tmp_path/'pack'
    path = fixture(source/'odd', metadata={'Name': 'Odd', 'Artist': 'A'})
    original = read_chart(path)
    original.signatures = [(0,4,4), (768,7,8), (1536,15,16), (2304,3,8)]
    write_chart(original,path)
    assert 'no exact x/4 equivalent' in ' '.join(inspect_chart(path)['errors'])
    row = inspect_chart(path,neutralize_odd_meters=True)
    assert not row['errors'],row['errors']
    assert row['song'].signatures == [(0,4,4), (768,4,4), (1536,4,4), (2304,4,4)]
    assert row['song'].tempos == original.tempos
    # Cleanup can shorten unrelated invalid sustains; the meter option must not move playable note onsets.
    assert {d:[(n.tick,n.lane) for n in notes] for d,notes in row['song'].tracks.items()} == {d:[(n.tick,n.lane) for n in notes] for d,notes in original.tracks.items()}
    assert len([x for x in row['changes'] if x['action']=='neutralize unsupported meter to 4/4']) == 3
    results = export_cleaned([row], tmp_path/'out', source)
    assert results[0]['status']=='exported',results
    reread = read_chart(Path(results[0]['folder'])/'notes.chart')
    assert reread.tracks == row['song'].tracks
    assert reread.tempos == original.tempos
    assert all(d==4 for _,_,d in reread.signatures)
