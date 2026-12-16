"""Cross-launch source fingerprint caching without trusting cached export data."""
import sqlite3
from gh3studio.cleaner import fingerprint
from gh3studio.persistent_fingerprints import PersistentFingerprints,default_cache


def test_reuses_unchanged_audio_between_cache_instances(tmp_path,monkeypatch):
    source=tmp_path/'song.ogg'
    source.write_bytes(b'fake audio bytes for hash-only test')
    database=tmp_path/'cache'/'fingerprints.sqlite3'
    first=PersistentFingerprints(database)
    original=fingerprint(source,first)
    assert first.flush()
    second=PersistentFingerprints(database)
    assert second.available and second[str(source.resolve())][1]==original
    # A complete hash is available without reopening the audio stream.
    def no_stream(*args,**kwargs):raise AssertionError('hashed unchanged file twice')
    monkeypatch.setattr(type(source),'open',no_stream)
    assert fingerprint(source,second)==original


def test_changed_sources_rehash_and_export_never_trusts_cache(tmp_path):
    source=tmp_path/'notes.chart'
    source.write_bytes(b'first')
    db=tmp_path/'cache.sqlite3'
    cache=PersistentFingerprints(db)
    initial=fingerprint(source,cache)
    assert cache.flush()
    source.write_bytes(b'another version')
    again=fingerprint(source,PersistentFingerprints(db))
    assert again!=initial
    assert fingerprint(source)==again  # no cache at export-time


def test_corrupt_cache_never_blocks_scan(tmp_path):
    db=tmp_path/'bad.sqlite3'
    db.write_bytes(b'not a sqlite database')
    cache=PersistentFingerprints(db)
    assert not cache.available
    source=tmp_path/'song.chart';source.write_bytes(b'chart')
    assert fingerprint(source,cache)==fingerprint(source)
    assert not cache.flush()


def test_cache_disabled_by_environment(monkeypatch):
    monkeypatch.setenv('GH3_DISABLE_DISK_CACHE','1')
    assert default_cache()=={}


def test_deleted_entries_not_reused(tmp_path):
    path=tmp_path/'cache.sqlite3'
    cache=PersistentFingerprints(path)
    cache['abc']=((1,2,3,4,5),'a'*64)
    assert cache.flush()
    del cache['abc']
    assert cache.flush()
    with sqlite3.connect(path) as conn:
        assert conn.execute('SELECT COUNT(*) FROM fingerprints').fetchone()[0]==0
