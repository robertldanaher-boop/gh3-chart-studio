"""Optional persistent SHA-256 cache for inspection; never used by export validation.

The cache stores only ordinary strings, file stat signatures, and SHA-256 digests
in SQLite. No pickles, charts, or audio bytes are ever restored. A stale row is
ignored automatically when device/inode/size/mtime/ctime change. Export always
rehashes actual source bytes independently.
"""
from pathlib import Path
import os
import sqlite3

_SCHEMA="""CREATE TABLE IF NOT EXISTS fingerprints (
    path TEXT PRIMARY KEY,
    device INTEGER, inode INTEGER, size INTEGER,
    mtime_ns INTEGER, ctime_ns INTEGER, sha256 TEXT NOT NULL,
    accessed INTEGER NOT NULL DEFAULT (unixepoch())
)"""


class PersistentFingerprints(dict):
    def __init__(self, path, limit=50000):
        super().__init__()
        self.db_path=Path(path)
        self.limit=limit
        self._last_saved={}
        self.available=False
        try:
            self.db_path.parent.mkdir(parents=True,exist_ok=True)
            with sqlite3.connect(self.db_path,timeout=3) as conn:
                conn.execute(_SCHEMA)
                records=conn.execute(
                    "SELECT path,device,inode,size,mtime_ns,ctime_ns,sha256 "
                    "FROM fingerprints ORDER BY accessed DESC LIMIT ?",(limit,)
                ).fetchall()
            for key,*values in records:
                signature=tuple(values[:5]);digest=values[5]
                if len(digest)==64 and all(c in '0123456789abcdef' for c in digest.lower()):
                    self[key]=(signature,digest)
            self._last_saved=dict(self)
            self.available=True
        except (sqlite3.Error,OSError,ValueError):
            # Cache is an optimization. Never block chart inspection for a
            # locked, corrupted, or unwritable local database.
            self.clear()
            self._last_saved={}
            self.available=False

    def flush(self):
        if not self.available:return False
        changed=[(key,value) for key,value in self.items()
                 if self._last_saved.get(key)!=value]
        removed=[key for key in self._last_saved if key not in self]
        if not changed and not removed:return True
        try:
            with sqlite3.connect(self.db_path,timeout=3) as conn:
                for key,(sig,digest) in changed:
                    if len(sig)!=5 or len(digest)!=64:continue
                    conn.execute(
                        "INSERT OR REPLACE INTO fingerprints "
                        "(path,device,inode,size,mtime_ns,ctime_ns,sha256,accessed) "
                        "VALUES (?,?,?,?,?,?,?,unixepoch())",(key,*sig,digest)
                    )
                conn.executemany("DELETE FROM fingerprints WHERE path=?",
                                 ((key,) for key in removed))
                conn.execute(
                    "DELETE FROM fingerprints WHERE path IN "
                    "(SELECT path FROM fingerprints ORDER BY accessed DESC "
                    "LIMIT -1 OFFSET ?)",(self.limit,)
                )
            self._last_saved=dict(self)
            return True
        except (sqlite3.Error,OSError,ValueError,TypeError):
            return False


def default_cache():
    """Per-user cache, separate from original songs and exported files."""
    if os.environ.get('GH3_DISABLE_DISK_CACHE')=='1':
        return {}
    if os.environ.get('PYTEST_CURRENT_TEST'):
        # Unit tests must not import their temporary fixtures into the user's
        # persistent profile. Test the cache explicitly with a tmp_path instead.
        return {}
    home=os.environ.get('LOCALAPPDATA')
    base=Path(home) if home else Path.home()/'.cache'
    return PersistentFingerprints(base/'GH3ChartStudio'/'fingerprints.sqlite3')
