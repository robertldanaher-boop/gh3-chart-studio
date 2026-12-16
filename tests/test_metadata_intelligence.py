import json
from gh3studio.metadata_intelligence import Ledger,MusicBrainz,local_suggestion,identify,candidates

def row(tmp_path,artist='',title='',folder='Eric Johnson - Cliffs of Dover'):
    p=tmp_path/folder/'notes.chart';a=p.parent/'song.ogg'
    return {'path':str(p),'audio':str(a),'metadata':{'Artist':artist,'Name':title},'hashes':{str(p.resolve()):'a'*64,str(a.resolve()):'b'*64}}

def test_local_orientation(tmp_path):
    r=row(tmp_path,title='Cliffs of Dover')
    assert local_suggestion(r)['Artist']=='Eric Johnson'
    r=row(tmp_path,artist='Cliffs of Dover')
    assert local_suggestion(r)['Name']=='Eric Johnson'
    assert local_suggestion(row(tmp_path)) is None
    assert local_suggestion(row(tmp_path,title='One')) is None
    r=row(tmp_path,artist='Cliffs of Dover',title='Eric Johnson')
    r['source_audio_tags']={'artist':'Eric Johnson','title':'Cliffs of Dover'}
    assert local_suggestion(r)['Artist']=='Eric Johnson'

def test_ledger_approval_requires_matching_bytes(tmp_path):
    ledger=Ledger(tmp_path/'ledger.sqlite3');r=row(tmp_path)
    proposal={'Artist':'Eric Johnson','Name':'Cliffs of Dover','method':'manual'}
    assert ledger.record(r,proposal,'human approved')
    assert ledger.approved(r)['Artist']=='Eric Johnson'
    r['hashes'][r['path']]='c'*64
    assert ledger.approved(r) is None
    ledger.export_csv(tmp_path/'ledger.csv')
    assert 'human approved' in (tmp_path/'ledger.csv').read_text(encoding='utf-8-sig')

def test_online_exact_match_cached_and_review_only(tmp_path):
    ledger=Ledger(tmp_path/'ledger.sqlite3');calls=[]
    class Response:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self,*args):
            return json.dumps({'recordings':[{'title':'Cliffs of Dover','artist-credit':[{'name':'Eric Johnson'}]},{'title':'Cliffs of Dover','artist-credit':[{'name':'Other'}]}]}).encode()
    def opener(request,timeout):
        calls.append(request.full_url);return Response()
    client=MusicBrainz(ledger,opener)
    matches=client.search('Eric Johnson','Cliffs of Dover')
    assert len(matches)==1 and not matches[0]['automatic']
    assert client.search('Eric Johnson','Cliffs of Dover')==matches and len(calls)==1
    assert 'notes.chart' not in calls[0]

def test_ambiguous_online_never_guesses(tmp_path):
    ledger=Ledger(tmp_path/'ledger.sqlite3')
    r=row(tmp_path)
    class Online:
        def search(self,a,t,cancel):return [{'Artist':a,'Name':t,'method':'exact','automatic':False}]
    assert identify(r,ledger,Online()) is None
    r['manual_metadata']=True
    assert identify(r,ledger,Online()) is None


def test_filename_evidence_and_review_only_estimate(tmp_path):
    from gh3studio.metadata_intelligence import source_pairs,filename_review_suggestion
    r=row(tmp_path,folder='Collection folder')
    r['audio']=str(tmp_path/'Collection folder'/'03_Example Band_-_Example Song (charted by Tester).ogg')
    assert ('audio filename',('Example Band','Example Song')) in source_pairs(r)
    assert ('Example Band','Example Song') in candidates(r)
    assert local_suggestion(r) is None
    estimate=filename_review_suggestion(r)
    assert estimate['Artist']=='Example Band' and estimate['Name']=='Example Song'
    assert estimate['automatic'] is False and 'audio filename' in estimate['method']
    r['metadata']['Name']='Example Song'
    assert local_suggestion(r)['Artist']=='Example Band'


def test_ignore_pack_stems_and_conflicting_pairs(tmp_path):
    from gh3studio.metadata_intelligence import source_pairs,title_candidates,filename_review_suggestion
    r=row(tmp_path,folder='Tier 42 - Death by Death Metal')
    r['audio']=str(tmp_path/'guitar.ogg')
    assert source_pairs(r)==[] and title_candidates(r)==[]
    r=row(tmp_path,folder='Artist One - Song One')
    r['audio']=str(tmp_path/'Artist Two - Song Two.ogg')
    assert filename_review_suggestion(r) is None
    r=row(tmp_path,folder='Artist - Song - Live')
    assert filename_review_suggestion(r) is None
    assert ('Artist','Song - Live') in candidates(r)


def test_title_only_instrument_suffix_alternative(tmp_path):
    from gh3studio.metadata_intelligence import title_candidates
    r=row(tmp_path,title='Example Song guitar',folder='Example Song')
    assert [x[0] for x in title_candidates(r)]==['Example Song guitar','Example Song']
    class Online:
        def search(self,*args):return []
        def search_title(self,title,cancel):
            return [{'Artist':'Example Band','Name':'Example Song','method':'exact title','automatic':False}] if title=='Example Song' else []
    match=identify(r,Ledger(tmp_path/'ledger.sqlite3'),Online())
    assert match['Artist']=='Example Band' and match['Name']=='Example Song'
    assert not match['automatic'] and 'instrument suffix' in match['method']


def test_title_only_requires_complete_unique_exact_artist_match(tmp_path):
    ledger=Ledger(tmp_path/'ledger.sqlite3')
    payload={'count':2,'recordings':[{'title':'Example Song','artist-credit':[{'name':'Example Band'}]},{'title':'Example Song (live)','artist-credit':[{'name':'Other'}]}]}
    class Response:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self,*args):return json.dumps(payload).encode()
    client=MusicBrainz(ledger,lambda request,timeout:Response())
    assert client.search_title('Example Song')[0]['Artist']=='Example Band'
    client.last_request=0
    payload['recordings']=[{'title':'Another Song','artist-credit':[{'name':'One'}]},{'title':'Another Song','artist-credit':[{'name':'Two'}]}]
    assert client.search_title('Another Song')==[]
    client.last_request=0
    payload.update(count=100,recordings=[{'title':'Truncated Song','artist-credit':[{'name':'One'}]}])
    assert client.search_title('Truncated Song')==[]


def test_charter_suffix_queries_and_live_version_preserved(tmp_path):
    from gh3studio.metadata_intelligence import filename_review_suggestion
    r=row(tmp_path,folder='Example Band - Example Song (Live) (Neversoft)')
    assert ('Example Band','Example Song (Live)') in candidates(r)
    assert ('Example Band','Example Song') not in candidates(r)
    assert filename_review_suggestion(r)['Name']=='Example Song (Live)'
    r=row(tmp_path,folder='Example Band - Example Song (UnknownCharter)')
    assert ('Example Band','Example Song') in candidates(r)
    assert filename_review_suggestion(r)['Name']=='Example Song (UnknownCharter)'
    r=row(tmp_path,folder='Example Band - Example Song (Neversoft, Yhughu (6 Fret))')
    assert ('Example Band','Example Song') in candidates(r)
    assert filename_review_suggestion(r)['Name']=='Example Song'


def test_transient_failure_retries_then_caches(tmp_path):
    from urllib.error import HTTPError
    ledger=Ledger(tmp_path/'ledger.sqlite3');calls=[];waits=[]
    class Response:
        def __enter__(self):return self
        def __exit__(self,*args):pass
        def read(self,*args):
            return json.dumps({'recordings':[{'title':'Cliffs of Dover','artist-credit':[{'name':'Eric Johnson'}]}]}).encode()
    def opener(request,timeout):
        calls.append(timeout)
        if len(calls)==1:raise HTTPError(request.full_url,503,'Busy',{'Retry-After':'4'},None)
        return Response()
    client=MusicBrainz(ledger,opener)
    client.wait_until=lambda deadline,cancel: waits.append(deadline) is None and not cancel()
    matches=client.search('Eric Johnson','Cliffs of Dover')
    assert len(matches)==1 and calls==[15,15]
    assert waits[1]>waits[0]+3
    assert client.stats=={'requests':2,'retries':1,'cache_hits':0}
    assert ledger.service_retry_at('musicbrainz')==0
    assert client.search('Eric Johnson','Cliffs of Dover')==matches
    assert client.stats['cache_hits']==1 and len(calls)==2


def test_long_retry_after_persists_cooldown(tmp_path):
    from urllib.error import HTTPError
    import time
    ledger=Ledger(tmp_path/'ledger.sqlite3');calls=[]
    def opener(request,timeout):
        calls.append(timeout)
        raise HTTPError(request.full_url,429,'Rate limited',{'Retry-After':'90'},None)
    client=MusicBrainz(ledger,opener)
    for instance in (client,None):
        if instance is None:instance=MusicBrainz(ledger,opener)
        try:instance.search('Eric Johnson','Cliffs of Dover')
        except OSError as exc:assert 'cooldown' in str(exc)
        else:assert False,'Expected provider cooldown'
    assert len(calls)==1 and ledger.service_retry_at('musicbrainz')>time.time()+80


def test_cancel_during_retry_does_not_cache_negative(tmp_path):
    from urllib.error import URLError
    ledger=Ledger(tmp_path/'ledger.sqlite3');calls=[]
    def opener(request,timeout):
        calls.append(timeout)
        raise URLError('temporary network failure')
    client=MusicBrainz(ledger,opener)
    assert client.search('Eric Johnson','Cliffs of Dover',lambda:bool(calls))==[]
    assert len(calls)==1
    assert ledger.cached('artist:"Eric Johnson" AND recording:"Cliffs of Dover"') is None


def test_negative_cache_expires_sooner(tmp_path):
    import time
    ledger=Ledger(tmp_path/'ledger.sqlite3')
    ledger.cache('negative',[]);ledger.cache('positive',[{'Name':'Song'}])
    with ledger.connect() as db:
        db.execute('UPDATE lookup SET created=?',(int(time.time()-2*86400),))
    assert ledger.cached('negative') is None
    assert ledger.cached('positive')==[{'Name':'Song'}]

def test_local_filename_midi_truncation_and_chart_credit(tmp_path):
    from gh3studio.metadata_intelligence import filename_review_suggestion
    r=row(tmp_path,title='younevergive',folder='Track 01 - The Beatles - You Never Give Me Your Money (Harmonix)')
    assert filename_review_suggestion(r)['Name']=='You Never Give Me Your Money'
    assert filename_review_suggestion(r)['Artist']=='The Beatles'
    assert not filename_review_suggestion(r)['automatic']
    r['metadata']['Name']='A Different Song'
    assert filename_review_suggestion(r) is None

def test_local_filename_placeholder_and_recording_qualifier(tmp_path):
    from gh3studio.metadata_intelligence import filename_review_suggestion
    r=row(tmp_path,title='TEMPO TRACK',folder='01. Aerosmith - Dream On (Live) (Harmonix)')
    assert filename_review_suggestion(r)['Name']=='Dream On (Live)'
    r=row(tmp_path,title='midi_export',folder='[FULL ALBUM] Aerosmith - Album')
    assert filename_review_suggestion(r) is None
