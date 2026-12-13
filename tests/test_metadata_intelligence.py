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
