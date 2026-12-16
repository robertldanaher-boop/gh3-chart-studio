"""Evidence-based song identity suggestions; no network during chart inspection.

Only explicit artist/title pairs are sent to MusicBrainz. Automatic acceptance
requires a unique exact recording identity and independent local orientation,
or a previously human-approved correction for identical source bytes.
"""
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time
import unicodedata
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from .song_identity import strip_track_number

FIELDS=('Artist','Name')
GENERIC={'','unknown','unknownartist','untitled','untitledsong','notes','guitar','song','chart','track','audio','music','mix','expert','hard','medium','easy'}

def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKC',str(text or '')).casefold() if c.isalnum())

def usable(value):
    return norm(value) not in GENERIC and '\ufffd' not in str(value or '') and not norm(value).isdigit()

def missing_required_metadata(metadata):
    """Same identity gate for inspection and approving human corrections."""
    placeholders={'','unknown','unknown artist','untitled','untitled song'}
    return [field for field in ('Name','Artist') if str(metadata.get(field,'') or '').strip().casefold() in placeholders]


def identity_key(artist,title):
    return norm(artist),norm(title)

def pair_from_text(text):
    parts=re.split(r'\s+[-–—]\s+|_+[-–—]_+',str(text).replace('_',' '))
    if len(parts)!=2:return None
    a,b=(strip_track_number(x).strip() for x in parts)
    return (a,b) if usable(a) and usable(b) and norm(a)!=norm(b) else None

def source_pairs(row):
    path=Path(row['path'])
    result=[]
    for label,text in [('folder',path.parent.name),('chart filename',path.stem)]:
        pair=pair_from_text(text)
        if pair:result.append((label,pair))
    return result

def candidates(row):
    """Return explicit pairs, in both orientations, with bounded query count."""
    meta=row.get('metadata',{})
    a,t=meta.get('Artist',''),meta.get('Name','')
    tags=row.get('source_audio_tags',{})
    pairs=[]
    if usable(a) and usable(t):pairs.append((a,t))
    if usable(tags.get('artist')) and usable(tags.get('title')):pairs.append((tags['artist'],tags['title']))
    pairs.extend(pair for _,pair in source_pairs(row))
    result={}
    for x,y in pairs:
        for aa,tt in ((x,y),(y,x)):result.setdefault(identity_key(aa,tt),(aa,tt))
    return list(result.values())[:6]

def local_suggestion(row):
    """Fill missing fields with an unambiguous orientation; don't overwrite good text."""
    meta=row.get('metadata',{})
    a,t=meta.get('Artist',''),meta.get('Name','')
    tags=row.get('source_audio_tags',{})
    ta,tt=tags.get('artist',''),tags.get('title','')
    if usable(ta) and usable(tt):
        if usable(a) and usable(t) and identity_key(a,t)==identity_key(tt,ta) and norm(a)!=norm(t):
            return {'Artist':ta,'Name':tt,'method':'reversed fields match embedded audio tags','automatic':True}
        if (not usable(a) or norm(a)==norm(ta)) and (not usable(t) or norm(t)==norm(tt)) and (not usable(a) or not usable(t)):
            return {'Artist':ta,'Name':tt,'method':'embedded audio tags','automatic':True}
    if usable(a)==usable(t):return None
    matches={}
    for label,(x,y) in source_pairs(row):
        for aa,tt in ((x,y),(y,x)):
            if (usable(a) and norm(a)==norm(aa)) or (usable(t) and norm(t)==norm(tt)):
                matches[identity_key(aa,tt)]=(aa,tt,label)
    if len(matches)==1:
        aa,tt,label=next(iter(matches.values()))
        return {'Artist':a if usable(a) else aa,'Name':t if usable(t) else tt,'method':label+' agrees with existing field','automatic':True}
    return None

def source_key(row):
    # Require both chart and recording bytes, not merely a matching filename.
    hashes=row.get('hashes',{})
    chart=hashes.get(str(Path(row['path']).resolve()))
    audio=hashes.get(str(Path(row['audio']).resolve())) if row.get('audio') else None
    if not chart or not audio:return None
    return hashlib.sha256((chart+':'+audio).encode('ascii')).hexdigest()

class Ledger:
    def __init__(self,path=None):
        base=Path(os.environ.get('LOCALAPPDATA') or Path.home()/'.cache')
        self.path=Path(path) if path else base/'GH3ChartStudio'/'metadata.sqlite3'
    def connect(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        db=sqlite3.connect(self.path,timeout=2)
        db.execute('CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, created INTEGER, source_key TEXT, path TEXT, original TEXT, proposed TEXT, method TEXT, state TEXT)')
        db.execute('CREATE TABLE IF NOT EXISTS lookup (query TEXT PRIMARY KEY, created INTEGER, result TEXT)')
        return db
    def record(self,row,proposal,state):
        try:
            with self.connect() as db:
                original=json.dumps({k:row.get('metadata',{}).get(k,'') for k in FIELDS},ensure_ascii=False)
                proposed=json.dumps({k:proposal.get(k,'') for k in FIELDS},ensure_ascii=False)
                key=source_key(row);method=proposal.get('method','')
                # Repeated scans of the same unresolved song should not flood the ledger.
                previous=db.execute('SELECT original,proposed,method,state FROM events WHERE path=? ORDER BY id DESC LIMIT 1',(row['path'],)).fetchone()
                if previous!=(original,proposed,method,state):
                    db.execute('INSERT INTO events(created,source_key,path,original,proposed,method,state) VALUES(?,?,?,?,?,?,?)',(int(time.time()),key,row['path'],original,proposed,method,state))
        except (OSError,sqlite3.Error,ValueError):return False
        return True
    def approved(self,row):
        key=source_key(row)
        if not key:return None
        try:
            with self.connect() as db:
                rows=db.execute("SELECT proposed FROM events WHERE source_key=? AND state='human approved' ORDER BY id DESC",(key,)).fetchall()
            pairs={identity_key(p.get('Artist'),p.get('Name')):p for (raw,) in rows for p in [json.loads(raw)] if not missing_required_metadata(p)}
            if len(pairs)==1:return dict(next(iter(pairs.values())),method='previous human approval for identical chart and audio',automatic=True)
        except (OSError,sqlite3.Error,ValueError):pass
        return None
    def cached(self,query):
        try:
            with self.connect() as db:
                row=db.execute('SELECT created,result FROM lookup WHERE query=?',(query,)).fetchone()
            if row and time.time()-row[0]<30*86400:return json.loads(row[1])
        except (OSError,sqlite3.Error,ValueError):pass
        return None
    def cache(self,query,result):
        try:
            with self.connect() as db:db.execute('INSERT OR REPLACE INTO lookup VALUES(?,?,?)',(query,int(time.time()),json.dumps(result,ensure_ascii=False)))
        except (OSError,sqlite3.Error):pass
    def export_csv(self,path):
        with self.connect() as db:
            records=db.execute('SELECT created,path,source_key,original,proposed,method,state FROM events ORDER BY id').fetchall()
        with open(path,'w',encoding='utf-8-sig',newline='') as stream:
            writer=csv.writer(stream)
            writer.writerow(['timestamp','source path','source fingerprint','original','proposed','method','state'])
            # Avoid spreadsheet formula execution in source paths or metadata.
            writer.writerows([["'"+v if isinstance(v,str) and v.startswith(('=','+','-','@','\t','\r')) else v for v in row] for row in records])

class MusicBrainz:
    def __init__(self,ledger,opener=urlopen):
        self.ledger=ledger;self.opener=opener;self.last_request=0
    def search(self,artist,title,cancel=lambda:False):
        # Escape Lucene syntax in quoted fields; send no local paths or audio.
        def quote(v):return '"'+str(v).replace('\\','\\\\').replace('"','\\"')+'"'
        query='artist:'+quote(artist)+' AND recording:'+quote(title)
        cached=self.ledger.cached(query)
        if cached is not None:return cached
        while time.monotonic()-self.last_request<1.1:
            if cancel():return []
            time.sleep(.05)
        if cancel():return []
        self.last_request=time.monotonic()
        url='https://musicbrainz.org/ws/2/recording/?'+urlencode({'query':query,'fmt':'json','limit':10})
        request=Request(url,headers={'User-Agent':'GH3ChartStudio/0.19.7 (https://github.com/robertldanaher-boop/gh3-chart-studio)','Accept':'application/json'})
        with self.opener(request,timeout=8) as response:
            payload=json.loads(response.read(1024*1024))
        exact={}
        for recording in payload.get('recordings',[]):
            credit=''.join(str(x.get('name') or x.get('artist',{}).get('name',''))+str(x.get('joinphrase','')) for x in recording.get('artist-credit',[]))
            name=recording.get('title','')
            if identity_key(credit,name)==identity_key(artist,title):
                exact[identity_key(credit,name)]={'Artist':credit,'Name':name,'method':'MusicBrainz exact artist/title match','automatic':False}
        result=list(exact.values());self.ledger.cache(query,result);return result

def identify(row,ledger,online=None,cancel=lambda:False):
    if row.get('manual_metadata'):return None
    prior=ledger.approved(row)
    if prior:return prior
    local=local_suggestion(row)
    if local:return local
    if online is None:return None
    matches={}
    for a,t in candidates(row):
        if cancel():return None
        for match in online.search(a,t,cancel):
            matches[identity_key(match['Artist'],match['Name'])]=match
    if len(matches)==1:
        # A unique database identity is still only a suggestion: a cover,
        # live version, or unrelated same-name chart could be the source.
        return next(iter(matches.values()))
    return None
