"""Safe, persistent, per-song scan checkpoints (JSON, never pickle).

Restoring is allowed only when the inspection options, application schema and
all observed source file stat signatures match. Export still rehashes sources.
"""
import gzip
import hashlib
import json
import os
from pathlib import Path
from fractions import Fraction
from dataclasses import fields
from .model import Song, Note, Phrase

SCHEMA=10
TYPES={'Song':Song,'Note':Note,'Phrase':Phrase}


def _encode(item):
    if isinstance(item,Fraction):
        return {'$type':'Fraction','numerator':item.numerator,'denominator':item.denominator}
    for name,cls in TYPES.items():
        if isinstance(item,cls):
            return {'$type':name,'fields':{f.name:_encode(getattr(item,f.name)) for f in fields(cls)}}
    if isinstance(item,tuple):return {'$type':'Tuple','items':[_encode(v) for v in item]}
    if isinstance(item,list):return [_encode(v) for v in item]
    if isinstance(item,dict):
        if any(not isinstance(k,str) for k in item):raise TypeError('Non-string dictionary key')
        return {k:_encode(v) for k,v in item.items()}
    if item is None or isinstance(item,(str,int,float,bool)):return item
    raise TypeError('Unsupported checkpoint value: '+type(item).__name__)


def _decode(item):
    if isinstance(item,list):return [_decode(v) for v in item]
    if not isinstance(item,dict):return item
    kind=item.get('$type')
    if kind=='Fraction':
        return Fraction(int(item['numerator']),int(item['denominator']))
    if kind=='Tuple':return tuple(_decode(v) for v in item['items'])
    if kind in TYPES:
        cls=TYPES[kind]
        values=item['fields']
        return cls(**{f.name:_decode(values[f.name]) for f in fields(cls)})
    if kind is not None:raise ValueError('Unknown checkpoint type')
    return {k:_decode(v) for k,v in item.items()}


def _snapshot(folder,hash_paths=()):
    """Record the folder listing plus all files previously used by inspection."""
    folder=Path(folder)
    inventory=[]
    for entry in folder.iterdir():
        try:
            if entry.is_file():
                st=entry.stat()
                inventory.append([entry.name,st.st_size,st.st_mtime_ns,st.st_ctime_ns])
        except OSError:return None
    files=[]
    for name in sorted(hash_paths):
        try:
            st=Path(name).stat()
            files.append([str(name),st.st_size,st.st_mtime_ns,st.st_ctime_ns])
        except OSError:return None
    return {'inventory':sorted(inventory),'sources':files}


def checkpoint_root():
    return Path(os.environ.get('LOCALAPPDATA') or (Path.home()/'.cache'))/'GH3ChartStudio'/'scan_checkpoints'


class ScanCheckpoints:
    def __init__(self,options=None,root=None):
        self.root=Path(root or checkpoint_root())
        self.options=json.dumps(options or {},sort_keys=True,default=str)
        self.hits=0
        self.writes=0

    def _path(self,folder):
        payload=str(Path(folder).resolve()).casefold()+'|'+self.options
        return self.root/(hashlib.sha256(payload.encode('utf-8')).hexdigest()+'.json.gz')

    def load(self,folder):
        try:
            path=self._path(folder)
            if not path.is_file():return None
            with gzip.open(path,'rt',encoding='utf-8') as stream:data=json.load(stream)
            if data.get('schema')!=SCHEMA or data.get('options')!=self.options:return None
            row=_decode(data['row'])
            if row.get('scan_status')=='failed':return None
            if _snapshot(folder,row.get('hashes',{}))!=data.get('snapshot'):return None
            # A human-approved identity may have been recorded since this cached
            # inspection. Recheck only affected rows; an unchanged file snapshot
            # alone cannot prove that its metadata review is still current.
            if row.get('audio') and row.get('path') and any(
                    err.startswith(('Missing Name:', 'Missing Artist:')) for err in row.get('errors',[])):
                from .metadata_intelligence import Ledger
                if Ledger().approved(row) is not None:return None
            self.hits+=1
            return row
        except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError):
            return None

    def save(self,folder,row):
        if row is None or row.get('scan_status')=='failed':return
        try:
            snapshot=_snapshot(folder,row.get('hashes',{}))
            if snapshot is None:return
            value={'schema':SCHEMA,'options':self.options,'snapshot':snapshot,'row':_encode(row)}
            self.root.mkdir(parents=True,exist_ok=True)
            path=self._path(folder)
            pending=path.with_name(path.name+f'.{os.getpid()}.tmp')
            try:
                with gzip.open(pending,'wt',encoding='utf-8',compresslevel=3) as stream:
                    json.dump(value,stream,ensure_ascii=False,allow_nan=False)
                os.replace(pending,path)
                self.writes+=1
            finally:
                try:pending.unlink(missing_ok=True)
                except OSError:pass
        except (OSError,ValueError,TypeError,KeyError,OverflowError):
            pass
