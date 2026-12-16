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
