import copy
import json
from fractions import Fraction
from pathlib import Path
import numpy as np
import pytest
import soundfile as sf
from gh3studio.model import Song,Note,ChartError
from gh3studio.chartio import write_chart,read_chart
from gh3studio.cleaner import inspect_chart,scan_charts,export_cleaned,fingerprint


def fixture(folder,metadata=None,tracks=None):
    folder.mkdir(parents=True)
    song=Song(metadata=metadata or {'Name':'Song †','Artist':'Artist'},tracks=tracks or {'Expert':[Note(0,0,300),Note(96,1),Note(192,4)],'Hard':[Note(0,2)]},modifiers={'Expert':[(0,'N 6 0'),(192,'N 7 0')]})
    song.tempos=[(0,Fraction(500000)),(192,Fraction(400000))]
    write_chart(song,folder/'notes.chart');sf.write(folder/'song.wav',np.zeros((4410,2)),44100)
    return folder/'notes.chart'


def test_desktop_scan_ignores_existing_export_and_safe_destination(tmp_path):
    from gh3studio.cleaner import safe_export_destination
    root=tmp_path/'Desktop'
    source=fixture(root/'Collection'/'Track')
    created=root/'GH3 Cleaned Output'/'Desktop'
    fixture(created/'Previously Exported')
    rows=scan_charts(root)
    assert len(rows)==1 and rows[0]['path']==str(source)
    assert safe_export_destination(root,created)
    assert not safe_export_destination(root,root/'Collection'/'Track'/'out')
    assert not safe_export_destination(root,root)
    assert not safe_export_destination(root,root/'GH3 Cleaned Output')
    assert not safe_export_destination(root/'Collection',root/'Collection'/'out')


def test_recursive_export_all_difficulties_without_inventing_medium(tmp_path):
    source=tmp_path/'sources';path=fixture(source/'one');fixture(source/'sub'/'two')
    before={str(p):fingerprint(p) for p in source.rglob('*') if p.is_file()}
    rows=scan_charts(source);assert len(rows)==2 and all(not r['errors'] for r in rows)
    assert all(r['changes'] for r in rows)
    results=export_cleaned(rows,tmp_path/'cleaned',source)
    assert all(r['status']=='exported' for r in results)
    assert {Path(r['folder']).name for r in results}=={'Artist - Song †','Artist - Song † (2)'}
    for result in results:
        folder=Path(result['folder']);song=read_chart(folder/'notes.chart')
        assert set(song.tracks)=={'Expert','Hard'}
        assert song.tracks['Expert'][0].length==96
        assert song.tracks['Expert'][-1].lane==4
        # 0.18.5: only TheGHOST forced-note flips remain; the source tap at 0 plays as a HOPO, the open note is gone.
        assert song.modifiers.get('Expert')==[(0,'N 5 0')] and not song.modifiers.get('Hard')
        from gh3studio.hopo import effective_states
        assert effective_states(song,'Expert')[0] is True
        assert song.tempos==read_chart(path).tempos
        assert sf.info(folder/'song.ogg').subtype=='VORBIS'
        assert 'name = Song †' in (folder/'song.ini').read_text(encoding='utf-8')
    assert before=={str(p):fingerprint(p) for p in source.rglob('*') if p.is_file()}


def test_review_cache_reuses_audio_hash_but_export_rehashes(tmp_path, monkeypatch):
    path=fixture(tmp_path/'song')
    import gh3studio.cleaner as cleaner
    original=Path.open
    reads=[]
    def counted(self,*args,**kwargs):
        if self==path.parent/'song.wav' and args and args[0]=='rb':
            reads.append(str(self))
        return original(self,*args,**kwargs)
    monkeypatch.setattr(Path,'open',counted)
    cache={}
    old=cleaner.inspect_chart(path,fingerprint_cache=cache)
    assert not old['errors'] and len(reads)==1
    again=cleaner.inspect_chart(path,fingerprint_cache=cache)
    assert not again['errors'] and len(reads)==1
    audio=path.parent/'song.wav'
    with original(audio,'ab') as stream:stream.write(b'changed')
    current=cleaner.inspect_chart(path,fingerprint_cache=cache)
    assert len(reads)==2
    assert current['hashes'][str(audio)] != old['hashes'][str(audio)]
    result=cleaner.export_cleaned([old],tmp_path/'out',path.parent)
    assert result[0]['status']=='failed' and 'changed' in result[0]['error']


def test_collection_scan_finds_deeply_nested_songs_and_reports_depth(tmp_path):
    root=tmp_path/'songs'
    first=fixture(root/'Pack One'/'Disc A'/'Set 1'/'Artist'/'Song One')
    second=fixture(root/'Pack Two'/'Extras'/'Collections'/'Subpack'/'Band'/'Album'/'Song Two')
    (root/'Pack Two'/'readme.txt').write_text('irrelevant',encoding='utf-8')
    metrics={}
    rows=scan_charts(root,scan_metrics=metrics)
    assert len(rows)==2 and not any(row['errors'] for row in rows)
    assert {row['path'] for row in rows}=={str(first),str(second)}
    assert metrics['max_depth']>=7
    assert metrics['directories_visited']>=9
    assert metrics['chart_candidates']==2


def test_scan_reports_discovery_and_inspection_times(tmp_path):
    fixture(tmp_path/'songs'/'song')
    # Unrelated files are traversed without being treated as chart candidates.
    (tmp_path/'songs'/'song'/'cover.png').write_bytes(b'not a chart')
    metrics={}
    rows=scan_charts(tmp_path/'songs',scan_metrics=metrics)
    assert len(rows)==1 and not rows[0]['errors']
    assert metrics['songs']==1 and metrics['folders']==1
    assert metrics['discovery_seconds']>=0 and metrics['inspection_seconds']>=0


def test_scan_reads_audio_header_and_tags_once(tmp_path,monkeypatch):
    chart=fixture(tmp_path/'songs'/'song')
    original=sf.SoundFile
    calls=[]
    def open_track(path,*args,**kwargs):
        if str(path)==str(chart.parent/'song.wav'):
            calls.append(str(path))
        return original(path,*args,**kwargs)
    monkeypatch.setattr(sf,'SoundFile',open_track)
    row=inspect_chart(chart)
    assert not row['errors']
    assert len(calls)==1


def test_missing_metadata_and_audio_block_until_corrected(tmp_path):
    path=fixture(tmp_path/'source',{'Name':'unknown','Artist':'unknown'})
    (path.parent/'song.wav').rename(path.parent/'preview.wav')
    row=inspect_chart(path);assert len(row['errors'])==3
    fixed=inspect_chart(path,path.parent/'preview.wav',{'Name':'Verified title','Artist':'Verified artist'})
    assert not fixed['errors'] and fixed['song'].metadata['Name']=='Verified title'


def test_medium_orange_sustain_preserved_and_unsupported_phrase_removed(tmp_path):
    path=fixture(tmp_path/'source',tracks={'Medium':[Note(0,4,96),Note(192,0)]})
    text=path.read_text(encoding='utf-8').replace('[MediumSingle]\n{','[MediumSingle]\n{\n  0 = S 99 48')
    path.write_text(text,encoding='utf-8')
    with pytest.raises(ChartError):read_chart(path)
    row=inspect_chart(path);assert not row['errors']
    assert len(row['song'].tracks['Medium'])==2
    assert row['song'].tracks['Medium'][0].length==96
    assert all(n.lane<4 for n in row['song'].tracks['Medium'])
    assert any(c.get('marker')=='S 99 48' for c in row['changes'])


def test_source_change_and_per_song_failure_do_not_overwrite(tmp_path):
    source=tmp_path/'source';one=fixture(source/'one');fixture(source/'two')
    rows=scan_charts(source);one.write_text(one.read_text(encoding='utf-8')+'\n',encoding='utf-8')
    dest=tmp_path/'output';results=export_cleaned(rows,dest,source)
    assert [r['status'] for r in results]==['failed','exported']
    assert 'changed' in results[0]['error']
    repeated=export_cleaned(rows,dest,source)
    assert [r['status'] for r in repeated]==['failed','exported']
    assert repeated[1]['folder']==results[1]['folder']
    with pytest.raises(ChartError):export_cleaned(rows,source/'out',source)


def test_ambiguous_chart_and_cancel(tmp_path):
    path=fixture(tmp_path/'source');path.rename(path.parent/'a.chart')
    (path.parent/'b.chart').write_text((path.parent/'a.chart').read_text(encoding='utf-8'),encoding='utf-8')
    assert 'Multiple' in scan_charts(path.parent)[0]['errors'][0]
    assert scan_charts(path.parent,lambda:True)==[]
    results=export_cleaned([],tmp_path/'out',path.parent,lambda:True)
    assert results==[] and json.loads((tmp_path/'out'/'cleanup_summary.json').read_text(encoding='utf-8'))['cancelled']


def test_offset_auto_resolved_but_nonstandard_meter_blocks(tmp_path):
    path=fixture(tmp_path/'source',{'Name':'Song','Artist':'Artist','Offset':'0.1'})
    row=inspect_chart(path);assert not row['errors']
    assert row['synchronization']['automatic'] and row['synchronization']['reviewed_shift_ms']==0
    # 0.18.9: 6/8 has an exact x/4 form (3/4) and is rewritten; 7/8 has none and still blocks.
    song=read_chart(path);song.metadata['Offset']='0';song.signatures=[(0,6,8)];write_chart(song,path)
    row=inspect_chart(path);assert not row['errors'] and any(c['action']=='rewrite time signature' for c in row['changes'])
    song.signatures=[(0,7,8)];write_chart(song,path)
    assert 'no exact x/4 equivalent' in inspect_chart(path)['errors'][0]


def test_ogg_tags_reconciled_in_clean_export(tmp_path):
    # 0.18.27: tag rewriting (which requires a re-encode) is now opt-in via
    # keep_original_audio=False; the default keeps the original Ogg byte-for-byte.
    path=fixture(tmp_path/'source');(path.parent/'song.wav').unlink()
    with sf.SoundFile(path.parent/'song.ogg','w',samplerate=44100,channels=1,format='OGG',subtype='VORBIS') as stream:
        stream.title='Wrong';stream.artist='Wrong';stream.write(np.zeros(4410))
    row=inspect_chart(path,keep_original_audio=False);assert not row['errors']
    results=export_cleaned([row],tmp_path/'out',path.parent,keep_original_audio=False)
    with sf.SoundFile(Path(results[0]['folder'])/'song.ogg') as stream:
        assert stream.copy_metadata()['title']=='Song †'
        assert stream.copy_metadata()['artist']=='Artist'


def test_original_ogg_kept_byte_for_byte_by_default(tmp_path):
    path=fixture(tmp_path/'source');(path.parent/'song.wav').unlink()
    with sf.SoundFile(path.parent/'song.ogg','w',samplerate=44100,channels=1,format='OGG',subtype='VORBIS') as stream:
        stream.title='Wrong';stream.artist='Wrong';stream.write(np.zeros(4410))
    row=inspect_chart(path);assert not row['errors']
    assert not any(c.get('song_info') and c['action']=='set audio tag from song details' for c in row['changes'])
    results=export_cleaned([row],tmp_path/'out',path.parent)
    out=Path(results[0]['folder'])/'song.ogg'
    assert out.read_bytes()==(path.parent/'song.ogg').read_bytes()
    assert results[0]['timing']['audio_operation']=='copied_without_reencoding'


@pytest.mark.parametrize('broken',[False,True])
def test_metadata_edits_survive_chart_errors(tmp_path,broken):
    path=fixture(tmp_path/'source',{'Name':'Old title','Artist':'Old artist','Offset':'0.1'})
    if broken:path.write_text('invalid chart syntax',encoding='utf-8')
    else:
        song=read_chart(path);song.signatures=[(0,7,8)];write_chart(song,path)  # no x/4 form; still blocks
    edits={'Name':'Corrected † title','Artist':'Correct artist','Album':'Album','Year':'1999','Charter':''}
    row=inspect_chart(path,path.parent/'song.wav',edits)
    assert row['errors'] and row['song'] is None
    assert all(row['metadata'][k]==v for k,v in edits.items())
    assert row['audio']==str(path.parent/'song.wav')
    again=inspect_chart(path,row['audio'],row['metadata'])
    assert all(again['metadata'][k]==v for k,v in edits.items())


def test_metadata_recheck_does_not_restore_stale_timing_fields(tmp_path):
    path=fixture(tmp_path/'source',{'Name':'Song','Artist':'Artist','Offset':'0.1'})
    old=inspect_chart(path)
    song=read_chart(path);song.metadata['Offset']='0';write_chart(song,path)
    fixed=inspect_chart(path,metadata=dict(old['metadata'],Name='Corrected'))
    assert not fixed['errors']
    assert fixed['song'].metadata['Offset']=='0'
    assert fixed['metadata']['Name']=='Corrected'


def test_single_packaged_audio_named_guitar_auto_matches(tmp_path):
    path=fixture(tmp_path/'artist'/'album'/'song')
    (path.parent/'song.wav').rename(path.parent/'guitar.wav')
    sf.write(path.parent/'preview.wav',np.zeros(100),44100)
    rows=scan_charts(tmp_path)
    assert len(rows)==1 and not rows[0]['errors']
    assert Path(rows[0]['audio']).name=='guitar.wav'


def test_separate_instrument_tracks_are_mixed_not_blocked(tmp_path):
    # 0.15.0 policy (Bob): separate downloaded tracks are mixed into one song.ogg.
    path=fixture(tmp_path/'song')
    (path.parent/'song.wav').rename(path.parent/'guitar.wav')
    sf.write(path.parent/'bass.wav',np.zeros(100),44100)
    row=inspect_chart(path)
    assert [Path(p).name for p in row['audio_stems']]==['guitar.wav','bass.wav']
    assert not [e for e in row['errors'] if 'audio' in e.lower()]
    assert set(row['hashes'])>={str(path.parent/'guitar.wav'),str(path.parent/'bass.wav')}
    assert any(c.get('action')=='mix separate audio tracks into song.ogg' for c in row['changes'])


def test_unreadable_stem_blocks_with_its_name(tmp_path):
    path=fixture(tmp_path/'song')
    (path.parent/'guitar.wav').write_bytes(b'not audio')
    row=inspect_chart(path)
    assert any('guitar.wav' in e for e in row['errors'])


def test_separate_tracks_export_one_mixed_song_ogg(tmp_path):
    source=tmp_path/'sources';path=fixture(source/'stems')
    folder=path.parent
    tone=lambda n,amp:amp*np.sin(2*np.pi*440*np.arange(n)/44100)
    sf.write(folder/'song.wav',np.stack([tone(4410,.25)]*2,axis=1),44100)
    sf.write(folder/'guitar.ogg',tone(8820,.25),44100,format='OGG',subtype='VORBIS')  # mono, longer
    sf.write(folder/'rhythm.wav',np.stack([tone(4410,.6)]*2,axis=1),44100)  # in phase: peaks sum to ~1.1
    sf.write(folder/'preview.ogg',np.zeros(441),44100,format='OGG',subtype='VORBIS')
    before={str(p):fingerprint(p) for p in folder.iterdir()}
    rows=scan_charts(source)
    assert not rows[0]['errors'] and [Path(p).name for p in rows[0]['audio_stems']]==['song.wav','guitar.ogg','rhythm.wav']
    result=export_cleaned(rows,tmp_path/'out',source)[0]
    assert result['status']=='exported' and 'Mixed 3 audio tracks' in result['audio_mixed']
    out=Path(result['folder'])
    data,rate=sf.read(out/'song.ogg',always_2d=True)
    assert rate==44100 and data.shape[1]==2 and abs(len(data)-8820)<1100
    assert np.abs(data).max()<1.0  # decoded Ogg must not clip after the anti-clip turn-down
    details=json.loads((out/'validation.json').read_text(encoding='utf-8'))
    mix=details['audio_stems']
    # guitar.ogg is the longest track; the shorter song/rhythm tracks are padded with silence.
    assert mix['turned_down'] and 'padded_frames' not in mix['stems'][1]
    assert mix['stems'][0]['padded_frames']==mix['stems'][2]['padded_frames']==mix['frames']-4410>0
    assert {s['file'] for s in mix['stems']}=={'song.wav','guitar.ogg','rhythm.wav'}
    assert before=={str(p):fingerprint(p) for p in folder.iterdir()}
    assert not (out/'guitar.ogg').exists() and not (out/'preview.ogg').exists()


def test_scan_removes_track_number_prefix_but_manual_edit_wins(tmp_path):
    path=fixture(tmp_path/'song',metadata={'Name':'3. Song Title','Artist':'1. The Band'})
    row=inspect_chart(path)
    assert row['metadata']['Name']=='Song Title' and row['metadata']['Artist']=='The Band'
    assert row['song'].metadata['Name']=='Song Title'
    assert any(c.get('action')=='remove track-number prefix' for c in row['changes'])
    assert any('track-number prefix' in w for w in row['warnings'])
    edited=inspect_chart(path,metadata={'Name':'3. Song Title','Artist':'1. The Band'})
    assert edited['metadata']['Name']=='3. Song Title'  # a deliberate manual entry is kept


def test_clean_reports_missing_medium_and_only_generates_on_opt_in(tmp_path):
    path=fixture(tmp_path/'missing')
    plain=inspect_chart(path)
    assert not plain['errors'] and plain['missing_medium'] and plain['source_missing_medium']
    assert not plain['song'].tracks.get('Medium')
    filled=inspect_chart(path,fill_missing_medium=True)
    assert not filled['errors'] and not filled['missing_medium'] and filled['source_missing_medium']
    assert filled['difficulty_generation']['Medium']['source']=='Expert'
    assert set(filled['song'].tracks)=={'Expert','Hard','Medium'}
    assert filled['song'].tracks['Medium'] and max(n.lane for n in filled['song'].tracks['Medium'])<4
    for d in ('Expert','Hard'):
        assert filled['song'].tracks[d]==plain['song'].tracks[d]
    assert filled['song'].tempos==plain['song'].tempos
    assert {n.tick for n in filled['song'].tracks['Medium']}=={n.tick for n in plain['song'].tracks['Expert']}
    assert not read_chart(path).tracks.get('Medium')


def test_clean_opt_in_keeps_authored_medium_and_other_slots(tmp_path):
    path=fixture(tmp_path/'authored',tracks={'Expert':[Note(0,4),Note(192,1)],'Medium':[Note(0,3),Note(192,1)]})
    plain=inspect_chart(path)
    filled=inspect_chart(path,fill_missing_medium=True)
    assert not plain['errors'] and not filled['errors']
    assert not filled['source_missing_medium'] and not filled['missing_medium']
    assert not filled.get('difficulty_generation')
    assert plain['song'].tracks==filled['song'].tracks
    assert set(filled['song'].tracks)=={'Expert','Medium'}
