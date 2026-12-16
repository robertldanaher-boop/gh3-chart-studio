"""Evidence-based song identity suggestions; no network during chart inspection.

Candidate artist/title text is sent to MusicBrainz. Filename estimates and
online matches require review. Scan-time local repairs require corroboration.
"""
import csv
from email.utils import parsedate_to_datetime
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import time
import unicodedata
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from .song_identity import strip_track_number
from . import __version__

FIELDS=('Artist','Name')
GENERIC={'','unknown','unknownartist','untitled','untitledsong','notes','guitar','song','chart','track','audio','music','mix','expert','hard','medium','easy','bass','rhythm','lead','drums','vocals','keys','crowd','preview','backing','bonussongs','songs','charts','collection','tempotrack','midiexport','asdf','unknownsong'}

def norm(text):
    return ''.join(c for c in unicodedata.normalize('NFKC',str(text or '')).casefold() if c.isalnum())

def usable(value):
    return norm(value) not in GENERIC and '\ufffd' not in str(value or '') and not norm(value).isdigit() and not re.fullmatch(r'(?:notes|song|track|chart|audio|guitar|bass|drums|vocals|preview)\d+',norm(value))

def missing_required_metadata(metadata):
    """Same identity gate for inspection and approving human corrections."""
    placeholders={'','unknown','unknown artist','untitled','untitled song'}
    return [field for field in ('Name','Artist') if str(metadata.get(field,'') or '').strip().casefold() in placeholders]


def identity_key(artist,title):
    return norm(artist),norm(title)

PAIR_SEPARATOR=re.compile(r'\s+[-–—]\s+')
FILE_TRACK_PREFIX=re.compile(r'^\s*(?:track\s*\d{1,3}\s*[-–—_.:]?\s+|\d{1,3}\s*[-–—_]\s*)',re.I)
PACK_PREFIX=re.compile(r'^(?:tier\b|bonus songs\b|disc\s*\d+\b|cd\s*\d+\b|\[full album\]|full album\b|setlist\b|song pack\b)',re.I)
CHARTER_SUFFIX=re.compile(r'\s*[\[(](?:charted by\s+|charter\s*:\s*)[^\])]+[\])]\s*$',re.I)
STEM_SUFFIX=re.compile(r'(?:\s+|\s*[\[(])(?:guitar|bass|drums|vocals|rhythm|lead|keys)(?:[\])])?$',re.I)

# A final parenthesized name is often a charter credit. Retain the original
# title and try a second online query; never strip genuine version qualifiers.
KNOWN_CHARTER=re.compile(r'^(?:harmonix|neversoft|vicarious visions|digitalsquirrel|miscellany|raspberriel|unknown charter|overchart|charted by\b|charter\s*:|6 fret|5 fret)(?:\b|$)',re.I)
VERSION_QUALIFIER=re.compile(r'\b(?:live|acoustic|remix|remaster(?:ed)?|version|demo|edit|instrumental|cover|feat(?:uring)?|part|radio|session)\b',re.I)

def terminal_group(title):
    title=str(title).rstrip()
    if not title.endswith(')'):return title,''
    depth=0
    for i in range(len(title)-1,-1,-1):
        if title[i]==')':depth+=1
        elif title[i]=='(':
            depth-=1
            if depth==0:
                base=title[:i].rstrip()
                return (base,title[i+1:-1]) if usable(base) else (title,'')
    return title,''

def title_variants(title):
    result=[]
    alt=STEM_SUFFIX.sub('',title).strip()
    if usable(alt) and norm(alt)!=norm(title):
        result.append((alt,'possible instrument suffix removed'))
    base,group=terminal_group(title)
    if group and (KNOWN_CHARTER.search(group) or not VERSION_QUALIFIER.search(group)):
        result.append((base,'possible charter credit removed'))
        # Nested/stacked explicit chart labels can be peeled one additional time.
        base2,group2=terminal_group(base)
        if group2 and KNOWN_CHARTER.search(group2):result.append((base2,'possible charter credits removed'))
    return result

def filename_text(text):
    text=FILE_TRACK_PREFIX.sub('',str(text or '').strip())
    text=strip_track_number(text.replace('_',' ')).strip()
    text=CHARTER_SUFFIX.sub('',text).strip()
    text=re.sub(r'\s*\[(?:overchart|[456] fret|chart(?:ed)? by [^\]]+)\]\s*',' ',text,flags=re.I).strip()
    text=re.sub(r'\s{2,}',' ',text)
    return '' if PACK_PREFIX.match(text) else text

def split_pairs(text):
    parts=PAIR_SEPARATOR.split(filename_text(text))
    if not 2<=len(parts)<=4:return []
    result=[]
    for split in range(1,len(parts)):
        a,b=(' - '.join(parts[:split]).strip(),' - '.join(parts[split:]).strip())
        if usable(a) and usable(b) and norm(a)!=norm(b) and not PACK_PREFIX.match(a) and not PACK_PREFIX.match(b):
            result.append((a,b))
    return result

def pair_from_text(text):
    pairs=split_pairs(text)
    return pairs[0] if len(pairs)==1 else None

def source_names(row):
    chart=Path(row['path'])
    names=[('chart filename',chart.stem),('song folder',chart.parent.name)]
    if row.get('audio'):names.insert(1,('audio filename',Path(row['audio']).stem))
    return [(label,filename_text(value)) for label,value in names if filename_text(value)]

def source_pairs(row):
    return [(label,pair) for label,value in source_names(row) for pair in split_pairs(value)]

def candidate_evidence(row):
    meta=row.get('metadata',{});tags=row.get('source_audio_tags',{})
    pairs=[]
    if usable(meta.get('Artist')) and usable(meta.get('Name')):pairs.append(('chart metadata',(meta['Artist'],meta['Name'])))
    if usable(tags.get('artist')) and usable(tags.get('title')):pairs.append(('audio tags',(tags['artist'],tags['title'])))
    for label,(a,t) in source_pairs(row):
        pairs.append((label,(a,t)))
        for left,right in ((a,t),(t,a)):
            for alt,reason in title_variants(right):pairs.append((label+' ('+reason+')',(left,alt)))
    result={}
    for label,(x,y) in pairs:
        for a,t in ((x,y),(y,x)):
            entry=result.setdefault(identity_key(a,t),{'pair':(a,t),'sources':[]})
            if label not in entry['sources']:entry['sources'].append(label)
    return list(result.values())[:8]

def candidates(row):
    return [entry['pair'] for entry in candidate_evidence(row)]

def title_candidates(row):
    """A meaningful title may be looked up; an instrument suffix is only an alternative."""
    meta=row.get('metadata',{})
    if usable(meta.get('Artist')):return []
    titles=[]
    if usable(meta.get('Name')):titles.append(('chart metadata',str(meta['Name']).strip()))
    else:
        tags=row.get('source_audio_tags',{})
        if usable(tags.get('title')):titles.append(('audio tags',str(tags['title']).strip()))
        else:titles.extend((label,value) for label,value in source_names(row) if usable(value) and not split_pairs(value))
    result={}
    for label,title in titles:
        if not usable(title) or PACK_PREFIX.match(title):continue
        result.setdefault(norm(title),(title,label))
        for alt,reason in title_variants(title):result.setdefault(norm(alt),(alt,label+' ('+reason+')'))
    return list(result.values())[:4]

def filename_review_suggestion(row):
    """Conventional Artist - Title estimate, never an automatic acceptance."""
    meta=row.get('metadata',{})
    if row.get('manual_metadata'):return None
    pairs={}
    for label,value in source_names(row):
        pair=pair_from_text(value)
        if pair:
            entry=pairs.setdefault(identity_key(*pair),{'pair':pair,'sources':[]})
            entry['sources'].append(label)
        elif split_pairs(value):return None
    if len(pairs)!=1:return None
    entry=next(iter(pairs.values()));a,t=entry['pair']
    base,group=terminal_group(t)
    note=''
    while group and KNOWN_CHARTER.search(group) and not VERSION_QUALIFIER.search(group):
        t=base;note='; possible charter credit removed'
        base,group=terminal_group(t)
    existing_a,existing_t=meta.get('Artist',''),meta.get('Name','')
    if usable(existing_a) and norm(existing_a)!=norm(a):return None
    # A missing artist plus a compressed/truncated MIDI name is weak evidence,
    # but a conflicting normal title must still be reviewed manually.
    if usable(existing_t) and norm(existing_t)!=norm(t):
        n=norm(existing_t)
        if not (not usable(existing_a) and len(n)>=5 and ' ' not in str(existing_t).strip() and norm(t).startswith(n)):return None
    if usable(existing_a) and usable(existing_t):return None
    if usable(existing_t) and norm(existing_t)==norm(t) and str(existing_t).strip()==t and usable(existing_a):return None
    return {'Artist':a,'Name':t,'method':'Unverified Artist - Title estimate from '+', '.join(entry['sources'])+note+'; verify orientation and title','automatic':False}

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
        if not usable(t) and norm(STEM_SUFFIX.sub('',tt).strip())!=norm(tt):return None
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
        db.execute('CREATE TABLE IF NOT EXISTS service_state (provider TEXT PRIMARY KEY, retry_at REAL)')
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
            if row:
                result=json.loads(row[1]);ttl=30*86400 if result else 24*3600
                if time.time()-row[0]<ttl:return result
        except (OSError,sqlite3.Error,ValueError):pass
        return None
    def cache(self,query,result):
        try:
            with self.connect() as db:db.execute('INSERT OR REPLACE INTO lookup VALUES(?,?,?)',(query,int(time.time()),json.dumps(result,ensure_ascii=False)))
        except (OSError,sqlite3.Error):pass
    def service_retry_at(self,provider):
        try:
            with self.connect() as db:
                row=db.execute('SELECT retry_at FROM service_state WHERE provider=?',(provider,)).fetchone()
            return float(row[0]) if row else 0
        except (OSError,sqlite3.Error,ValueError,TypeError):return 0

    def set_service_retry_at(self,provider,retry_at):
        try:
            with self.connect() as db:
                db.execute('INSERT OR REPLACE INTO service_state VALUES(?,?)',(provider,retry_at))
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
    MIN_INTERVAL=1.5
    SOCKET_TIMEOUT=15
    BACKOFF=(3,8)
    MAX_RETRY_WAIT=30

    def __init__(self,ledger,opener=urlopen):
        self.ledger=ledger;self.opener=opener;self.last_request=0
        self.not_before=time.monotonic()+max(0,ledger.service_retry_at('musicbrainz')-time.time())
        self.reset_stats()

    def reset_stats(self):
        self.stats={'requests':0,'retries':0,'cache_hits':0}

    @staticmethod
    def quote(value):
        return '"'+str(value).replace('\\','\\\\').replace('"','\\"')+'"'

    @staticmethod
    def retry_after(error):
        value=error.headers.get('Retry-After') if getattr(error,'headers',None) else None
        if value is None:return 0
        try:
            delay=float(value)
            return max(0,delay) if math.isfinite(delay) else 0
        except (TypeError,ValueError):
            try:return max(0,parsedate_to_datetime(value).timestamp()-time.time())
            except (TypeError,ValueError,OverflowError):return 0

    def wait_until(self,deadline,cancel):
        while time.monotonic()<deadline:
            if cancel():return False
            time.sleep(min(.1,max(0,deadline-time.monotonic())))
        return not cancel()

    def _query(self,query,cancel):
        if cancel():return None
        if self.not_before-time.monotonic()>self.MAX_RETRY_WAIT:
            raise OSError(f'MusicBrainz cooldown: wait {int(self.not_before-time.monotonic())+1}s before retrying')
        url='https://musicbrainz.org/ws/2/recording/?'+urlencode({'query':query,'fmt':'json','limit':25})
        request=Request(url,headers={'User-Agent':f'GH3ChartStudio/{__version__} (https://github.com/robertldanaher-boop/gh3-chart-studio)','Accept':'application/json'})
        for attempt in range(len(self.BACKOFF)+1):
            if not self.wait_until(max(self.last_request+self.MIN_INTERVAL,self.not_before),cancel):return None
            self.last_request=time.monotonic();self.stats['requests']+=1
            if attempt:self.stats['retries']+=1
            try:
                with self.opener(request,timeout=self.SOCKET_TIMEOUT) as response:
                    payload=json.loads(response.read(1024*1024))
                self.not_before=0
                self.ledger.set_service_retry_at('musicbrainz',0)
                return payload
            except (HTTPError,URLError,TimeoutError,ConnectionError) as exc:
                if isinstance(exc,HTTPError) and exc.code not in (408,429,500,502,503,504):raise
                delay=self.retry_after(exc)
                if attempt>=len(self.BACKOFF) or delay>self.MAX_RETRY_WAIT:
                    self.not_before=time.monotonic()+max(self.MAX_RETRY_WAIT,delay)
                    self.ledger.set_service_retry_at('musicbrainz',time.time()+max(self.MAX_RETRY_WAIT,delay))
                    raise OSError(f'{exc}; MusicBrainz cooldown {max(self.MAX_RETRY_WAIT,delay):.0f}s') from exc
                self.not_before=time.monotonic()+max(self.BACKOFF[attempt],delay)
                self.ledger.set_service_retry_at('musicbrainz',time.time()+max(self.BACKOFF[attempt],delay))

    @staticmethod
    def recordings(payload):
        for recording in payload.get('recordings',[]):
            credit=''.join(str(x.get('name') or x.get('artist',{}).get('name',''))+str(x.get('joinphrase','')) for x in recording.get('artist-credit',[]))
            title=recording.get('title','')
            if usable(credit) and usable(title):yield credit,title

    def search(self,artist,title,cancel=lambda:False):
        query='artist:'+self.quote(artist)+' AND recording:'+self.quote(title)
        cached=self.ledger.cached(query)
        if cached is not None:self.stats['cache_hits']+=1;return cached
        payload=self._query(query,cancel)
        if payload is None:return []
        exact={}
        for credit,name in self.recordings(payload):
            if identity_key(credit,name)==identity_key(artist,title):
                exact[identity_key(credit,name)]={'Artist':credit,'Name':name,'method':'MusicBrainz exact artist/title match','automatic':False}
        result=list(exact.values());self.ledger.cache(query,result);return result

    def search_title(self,title,cancel=lambda:False):
        query='recording:'+self.quote(title)
        cache_key='title-only-v1:'+query
        cached=self.ledger.cached(cache_key)
        if cached is not None:self.stats['cache_hits']+=1;return cached
        payload=self._query(query,cancel)
        if payload is None:return []
        records=payload.get('recordings',[])
        count=payload.get('count')
        if not isinstance(count,int) or count>len(records):
            self.ledger.cache(cache_key,[]);return []
        exact={}
        for credit,name in self.recordings(payload):
            if norm(name)==norm(title):
                exact[identity_key(credit,name)]={'Artist':credit,'Name':name,'method':'MusicBrainz unique exact title match (review artist)','automatic':False}
        result=list(exact.values()) if len(exact)==1 else []
        self.ledger.cache(cache_key,result);return result

def identify(row,ledger,online=None,cancel=lambda:False):
    if row.get('manual_metadata'):return None
    prior=ledger.approved(row)
    if prior:return prior
    local=local_suggestion(row)
    if local:return local
    if online is None:return filename_review_suggestion(row)
    matches={}
    for evidence in candidate_evidence(row):
        if cancel():return None
        a,t=evidence['pair']
        for match in online.search(a,t,cancel):
            match=dict(match,automatic=False,method=match['method']+'; evidence: '+', '.join(evidence['sources']))
            matches[identity_key(match['Artist'],match['Name'])]=match
    if len(matches)==1:return next(iter(matches.values()))
    if len(matches)>1:return None
    if not source_pairs(row) and hasattr(online,'search_title'):
        title_matches={}
        for title,label in title_candidates(row):
            if cancel():return None
            for data in online.search_title(title,cancel):
                title_matches[identity_key(data['Artist'],data['Name'])]=dict(data,automatic=False,method=data['method']+'; evidence: '+label)
        if len(title_matches)==1:return next(iter(title_matches.values()))
        if len(title_matches)>1:return None
    return filename_review_suggestion(row)
