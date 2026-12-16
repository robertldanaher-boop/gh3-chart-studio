"""Reviewable multi-folder guitar-chart cleanup; never edits source folders."""
import copy
from fractions import Fraction
import hashlib
import json
import os
import time
import traceback
from datetime import datetime
from pathlib import Path
import soundfile as sf
from .service import load
from .editing import prepare_cleanup, remove_orange_to_medium
from .preview_audio import matching_audio
from .song_identity import fill_from_audio, FIELDS
from .song_export import export_song_folder
from .validation import validate
from .model import ChartError
from .dense_review import reduce_dense_difficulties
from .gh3_profile import over_limit_gems, high_note_count_root, is_high_note_count_destination


def fingerprint(path, cache=None):
    """Cache unchanged review-session source hashes; export always rehashes."""
    path=Path(path)
    key=str(path.resolve())
    signature=None
    if cache is not None:
        st=path.stat()
        signature=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
        entry=cache.get(key)
        if entry and entry[0]==signature:return entry[1]
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    result=h.hexdigest()
    if cache is not None:
        st=path.stat()
        current=(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
        if current==signature:cache[key]=(signature,result)
        else:cache.pop(key,None)
    return result


def rewrite_meters_as_quarters(song, *, neutralize_odd_meters=False):
    """Rewrite time signatures TheGHOST would misread into exact x/4 equivalents.

    TheGHOST reads every chart signature as x/4, so 6/8 would become 6/4 bars, twice
    the real length. A meter whose bar is a whole number of quarter notes has an
    exact equivalent with the same bar length (6/8 -> 3/4, 12/8 -> 6/4, 2/2 -> 4/4).
    Ticks, tempo and notes are untouched; only bar/beat lines can look different
    (6/8 shows three beat lines per bar instead of two). Meters such as 7/8 or 5/8
    have no x/4 form and stay for the user to resolve. Edits the song in place and
    returns (changes, unresolved descriptions).
    """
    changes=[];unresolved=[];rewritten=[]
    for tick,numerator,denominator in song.signatures:
        if denominator==4:rewritten.append((tick,numerator,denominator));continue
        quarters=Fraction(numerator*4,denominator)
        bar=f'{numerator}/{denominator} at tick {tick}'
        if quarters.denominator==1 and quarters>=1:
            rewritten.append((tick,int(quarters),4))
            changes.append({'action':'rewrite time signature','field':'Time signature','tick':tick,'from':f'{numerator}/{denominator}',
                            'to':f'{int(quarters)}/4','reason':'same bar length; TheGHOST reads every signature as x/4. Notes and tempo unchanged.'})
        elif neutralize_odd_meters and numerator>=1:
            # There is no exact n/4 equivalent for odd compound meters. Retain
            # tick positions and BPM; change only the visual bar grouping.
            rewritten.append((tick,4,4))
            changes.append({'action':'neutralize unsupported meter to 4/4','field':'Time signature','tick':tick,
                            'from':f'{numerator}/{denominator}','to':'4/4',
                            'reason':'Explicitly approved compatibility compromise: TheGHOST reads chart signatures as /4. Note/phrase ticks and tempo are unchanged; bar lines and meter-based gameplay may change. Verify in-game.'})
        else:
            unresolved.append(bar);rewritten.append((tick,numerator,denominator))
    if changes and not unresolved:song.signatures=rewritten
    return (changes if not unresolved else []),unresolved


def audio_plan(row,keep_original_audio=True):
    """What export will do with this song's audio, and why: ('copy'|'encode', reason)."""
    fmt=row.get('audio_format','')
    if not fmt:return 'none','no recording selected yet'
    if row.get('audio_stems'):return 'encode','several instrument tracks are mixed into one song.ogg'
    if row.get('synchronization',{}).get('audio_padding_frames',0):return 'encode','silence is added at the start to keep the chart in sync'
    if fmt!='OGG/VORBIS':return 'encode',f'the recording is {fmt.replace("/"," ")}, and GH3 needs Ogg Vorbis'
    if keep_original_audio:return 'copy','already Ogg Vorbis; copied byte-for-byte (tags left as they are)'
    if planned_song_info_changes(row,row.get('metadata',{}),False):return 'encode','"Keep original song audio" is off, so tags are rewritten'
    return 'copy','already Ogg Vorbis with matching tags; copied byte-for-byte'


def planned_song_info_changes(row,metadata,keep_original_audio=False):
    """Audio-tag edits export_ogg will make, shown at scan time for review.

    Mirrors audio_export: an Ogg Vorbis copied unchanged keeps its tags; tags are
    only rewritten when song.ogg is encoded (non-Vorbis source, mixed tracks,
    timing padding, or song details that differ from the recording's tags).
    Mixed tracks get their tags from the song details only.
    """
    from .song_identity import plan_audio_tags
    if not row.get('audio_format'):return []
    tags=row.get('audio_tags',{}) if not row.get('audio_stems') else {}
    desired,changes=plan_audio_tags(tags,metadata)
    padding=row.get('synchronization',{}).get('audio_padding_frames',0)
    reuse=(row['audio_format']=='OGG/VORBIS' and not row.get('audio_stems') and not padding and
           (keep_original_audio or not any(tags.get(k)!=v for k,v in desired.items() if k!='software')))
    return [] if reuse else changes


def _source_inventory(path, extra=()):
    from .scan_checkpoints import _snapshot
    try:return _snapshot(path.parent,extra)
    except OSError:return None


def _source_key(path,audio,metadata,strip_guitar_sysex):
    return (str(path),str(Path(audio).resolve()) if audio else None,
            dict(metadata) if metadata is not None else None,
            bool(strip_guitar_sysex) if path.suffix.lower() in ('.mid','.midi') else False)


def _source_snapshot_current(snapshot,path,key):
    if not snapshot or snapshot.get('key')!=key:return False
    current=_source_inventory(path,snapshot['extra'])
    return current is not None and current==snapshot['inventory']


def inspect_chart(path,audio=None,metadata=None,sync_review=None,medium_source=None,preserve_sustains=True,strip_guitar_sysex=False,neutralize_odd_meters=False,fingerprint_cache=None,reduce_dense=False,keep_original_audio=True,meter_variant=None,source_snapshot=None,capture_source=False,open_note_mode='remove',fill_missing_difficulties=False,fill_missing_medium=False):
    path=Path(path).resolve()
    row={'path':str(path),'errors':[],'warnings':[],'changes':[],'metadata':{k:v for k,v in (metadata or {}).items() if k in FIELDS},'audio':str(audio) if audio else '','song':None,'hashes':{}}
    # Per-song timing (seconds) for the scan report: chart reading, audio checks,
    # source hashing, and everything else (cleanup/conversion planning).
    from .scan_stage_trace import scan_stage
    timing={'parse':0.0,'audio':0.0,'hash':0.0};started=time.perf_counter()
    def hashed(source):
        mark=time.perf_counter()
        try:
            with scan_stage('hash-file',source):
                return fingerprint(source,fingerprint_cache)
        finally:timing['hash']+=time.perf_counter()-mark
    try:
        key=_source_key(path,audio,metadata,strip_guitar_sysex)
        if _source_snapshot_current(source_snapshot,path,key):
            row=copy.deepcopy(source_snapshot['row'])
            song=copy.deepcopy(source_snapshot['song'])
            row['source_snapshot']=source_snapshot
            row['source_reused']=True
        else:
            extra=(str(Path(audio).resolve()),) if audio else ()
            before=_source_inventory(path,extra) if capture_source else None
            with scan_stage('parse-chart',path):
                song=load(path,learning_only=True,cleanup=True,strip_guitar_sysex=strip_guitar_sysex)
            timing['parse']=time.perf_counter()-started
            for warning in song.warnings:
                if warning.startswith('Reviewed SysEx cleanup:'):
                    row['changes'].append({'action':'remove unsupported guitar MIDI SysEx','reason':warning})
            chosen=Path(audio).resolve() if audio else None
            stems=[]
            if chosen is None:
                # Separate instrument tracks (song + guitar + rhythm ...) are mixed;
                # song.ogg alone would be the backing track without the guitar.
                from .stems import find_song_audio
                with scan_stage('discover-audio',path.parent):
                    plan=find_song_audio(path,song.metadata)
                row['warnings']+=plan['notes']
                if plan['kind']!='none':chosen=plan['paths'][0]
                if plan['kind']=='stems':
                    stems=plan['paths'];row['audio_stems']=[str(p) for p in stems];row['audio_roles']=plan['roles']
                    row['changes'].append({'action':'mix separate audio tracks into song.ogg','tracks':[p.name for p in stems],'left_out':plan['left_out']})
                    row['warnings'].append('Separate audio tracks will be mixed into one song.ogg at their original levels: '+', '.join(p.name for p in stems)+'.')
                if plan['left_out']:
                    row['warnings'].append('Not mixed: '+'; '.join(f"{i['file']} ({i['reason']})" for i in plan['left_out']))
            # Inspect each recording once. Metadata, sample rate and format are all
            # read from the same open decoder handle, avoiding repeated sf.info/open.
            if chosen is None:
                row['errors'].append('No unambiguous full-mix audio: select the matching recording')
            else:
                row['audio']=str(chosen);audio_started=time.perf_counter();hash_before=timing['hash']
                for track in (stems or [chosen]):
                    try:
                        with scan_stage('read-audio-header',track):
                          with sf.SoundFile(track) as stream:
                            if stream.channels not in (1,2) or stream.frames<=0:
                                raise ChartError('Audio must be nonempty mono/stereo')
                            if Path(track)==Path(chosen):
                                row['audio_format']=stream.format+'/'+stream.subtype
                                row['audio_samplerate']=stream.samplerate
                                row['source_audio_tags']=stream.copy_metadata()
                                if not stems:row['audio_tags']=row['source_audio_tags']
                        row['hashes'][str(track)]=hashed(track)
                    except Exception as exc:
                        row['errors'].append(f'Audio ({Path(track).name}): '+str(exc))
                timing['audio']=time.perf_counter()-audio_started-(timing['hash']-hash_before)
            row['metadata']=fill_from_audio(song.metadata,chosen,tags=row.get('source_audio_tags'))
            # Renaming tools prefix "1. ", "3." to Artist/Title; remove them (manual edits below still win).
            from .song_identity import clean_track_numbers
            row['metadata'],prefix_changes=clean_track_numbers(row['metadata'])
            from .song_identity import reconcile_folder_identity
            if metadata is None:
                row['metadata'],identity_changes,identity_warnings=reconcile_folder_identity(row['metadata'],path.parent.name)
                row['changes']+=identity_changes;row['warnings']+=identity_warnings
                from .metadata_intelligence import local_suggestion
                suggestion=local_suggestion(row)
                if suggestion:
                    for field in ('Artist','Name'):
                        old=row['metadata'].get(field,'');new=suggestion[field]
                        if old!=new:
                            row['metadata'][field]=new
                            row['changes'].append({'action':'repair metadata from local evidence','song_info':True,'field':field,'from':old,'to':new,'reason':suggestion['method']})
            if prefix_changes:
                row['changes']+=prefix_changes
                row['warnings'].append('Removed track-number prefix: '+'; '.join(str(c['field'])+': '+repr(c['from'])+' -> '+repr(c['to']) for c in prefix_changes))
            if metadata is not None:row['metadata'].update({k:v for k,v in metadata.items() if k in FIELDS})
            from .metadata_intelligence import Ledger,missing_required_metadata
            for p in (path,path.parent/'song.ini'):
                if p.exists():row['hashes'][str(p)]=hashed(p)
            if metadata is None and missing_required_metadata(row['metadata']):
                approved=Ledger().approved(row)
                if approved:
                    for field in ('Name','Artist'):
                        old=row['metadata'].get(field,'');new=approved[field]
                        if old!=new:
                            row['metadata'][field]=new
                            row['changes'].append({'action':'restore approved metadata','song_info':True,'field':field,'from':old,'to':new,'reason':approved['method']})
            song.metadata.update(row['metadata'])
            for field in missing_required_metadata(song.metadata):
                row['errors'].append(f'Missing {field}: enter and verify metadata')
            missing=[f for f in ('Album','Year','Genre','Charter') if not song.metadata.get(f,'').strip()]
            if missing:row['warnings'].append('Optional metadata missing: '+', '.join(missing))
            from .editing import open_note_marker
            row['open_note_count']=sum(open_note_marker(m) for ms in song.modifiers.values() for _,m in ms)
            row['excluded_fret_count']=sum(n.lane>=3 for d,ns in song.tracks.items() for n in ns)
            if not any(song.tracks.values()) and not row['open_note_count']:raise ChartError('No supported playable guitar notes')
            if capture_source and before is not None and not row['errors']:
                from .stems import STREAM_KEYS
                nested=any((path.parent/str(song.metadata.get(k,'')).replace(chr(92),'/')).resolve().parent!=path.parent
                           for k in STREAM_KEYS if str(song.metadata.get(k,'')).strip())
                after=_source_inventory(path,extra)
                # All actual inputs must be covered by the before/after inventory.
                covered=all(Path(name).parent==path.parent or name in extra for name in row['hashes'])
                if not nested and covered and before==after:
                    row['source_snapshot']={'key':key,'extra':extra,'inventory':after,
                                            'row':copy.deepcopy(row),'song':copy.deepcopy(song)}
        source_excessive=over_limit_gems(song)
        with scan_stage('normalize-meter',path):
            original_signatures=list(song.signatures)
            if meter_variant=='as charted':
                meter_changes,unresolved=[],[]
            elif meter_variant=='4-4':
                song.signatures=[(t,4,4) for t,_,_ in original_signatures]
                meter_changes=[{'action':'experimental meter conversion','tick':t,'from':f'{n}/{d}','to':'4/4'} for t,n,d in original_signatures if (n,d)!=(4,4)]
                unresolved=[]
            else:
                meter_changes,unresolved=rewrite_meters_as_quarters(song,neutralize_odd_meters=neutralize_odd_meters)
            if unresolved:row['meter_test']=unresolved
            if meter_variant:row['meter_variant']=meter_variant
        row['changes']+=meter_changes
        if any(c['action']=='neutralize unsupported meter to 4/4' for c in meter_changes):
            row['warnings'].append('Reviewed odd-meter compatibility: note/phrase ticks and tempo are preserved, but bar grouping and meter-dependent gameplay may differ. Verify timing, HOPOs and phrases in TheGHOST and Dolphin.')
        if unresolved:row['errors'].append('Time signature '+', '.join(unresolved)+' has no exact x/4 equivalent; set aside for time-signature testing')
        # Use a common 4/4 lead-in for both A/B variants. Otherwise a positive
        # delay could shift the variants by different numbers of ticks.
        experimental_sync=bool(meter_variant or unresolved)
        target_signatures=list(song.signatures)
        if experimental_sync:song.signatures=[(t,4,4) for t,_,_ in target_signatures]
        from .synchronization import timing_values,normalize,inspect_anchors
        offset,delay=timing_values(song)
        with scan_stage('prepare-sync-source',path):
            row['sync_source']=copy.deepcopy(song)
        row['sync_values']={'offset_seconds':offset,'delay_ms':delay}
        review_current=bool(sync_review is not None and sync_review.get('source_hashes')==row['hashes'] and
                            sync_review.get('chart_path')==str(path) and sync_review.get('audio_path')==row['audio'])
        with scan_stage('inspect-anchors',path):
            row['anchor_checks']=inspect_anchors(song)
        conflicts=[a for a in row['anchor_checks'] if a['needs_review']]
        if conflicts and not (review_current and sync_review.get('accept_anchor_map')):
            row['errors'].append('Tempo anchor timestamps differ from the BPM map. Review synchronization to keep the existing BPM map, or correct the tempo map externally.')
        row['changes']+=row['anchor_checks']
        song.anchors=[]
        if sync_review is not None:
            if not review_current:
                row['errors'].append('Synchronization review expired: chart/audio/song.ini changed. Review synchronization again.')
            elif row.get('audio_format'):
                rate=row['audio_samplerate']
                with scan_stage('sync-normalize',path):
                    song,plan=normalize(song,float(sync_review['shift_ms']),rate)
                row['sync_review']=copy.deepcopy(sync_review);row['synchronization']=plan
                row['changes'].append(plan)
        # User-selected default: song.ini delay is authoritative. Chart Offset is
        # never added. Missing delay means zero. An explicit manual review wins.
        if sync_review is None and (offset or delay) and row.get('audio_format'):
            rate=row['audio_samplerate']
            with scan_stage('sync-normalize',path):
                song,plan=normalize(song,delay,rate)
            plan.update(action='automatically normalize using song.ini delay',
                        policy='song.ini delay only; chart Offset ignored; missing delay = 0',
                        automatic=True)
            song.warnings=[w for w in song.warnings if not w.startswith('Synchronization was explicitly normalized;')]
            song.warnings.append('Synchronization automatically normalized using song.ini delay; use zero importer delay for this export.')
            row['synchronization']=plan;row['changes'].append(plan)
        if (offset or delay) and 'synchronization' not in row and sync_review is None:
            row['errors'].append('Automatic synchronization needs readable matching audio')
        if experimental_sync:
            lead=row.get('synchronization',{}).get('chart_lead_ticks',0)
            song.signatures=[(t+lead if t else 0,n,d) for t,n,d in target_signatures]
            if row.get('synchronization'):
                row['synchronization']['meter_test_lead_in']='Common 4/4 lead-in for both experimental variants'
        from .editing import replace_open_notes
        with scan_stage('replace-open-notes',path):
            if open_note_mode != 'remove':
                song,open_changes=replace_open_notes(song,open_note_mode)
                row['changes']+=open_changes
            if not any(song.tracks.values()):raise ChartError('No supported playable guitar notes')
        row['changes']+=planned_song_info_changes(row,song.metadata,keep_original_audio)
        generated={}
        row['source_missing_medium']=not bool(song.tracks.get('Medium'))
        if fill_missing_difficulties or (fill_missing_medium and row['source_missing_medium']):
            from .difficulty_set import fill_missing_tracks
            with scan_stage('fill-missing-difficulties',path):
                song,generated=fill_missing_tracks(song, targets=('Easy','Medium','Hard','Expert') if fill_missing_difficulties else ('Medium',))
            row['difficulty_generation']=generated
            for difficulty,details in generated.items():
                row['changes'].append(dict(action='generate missing '+difficulty,difficulty=difficulty,**details))
            if generated:row['warnings'].append('Generated missing tracks are playable approximations, not authored difficulty arrangements. Existing tracks are preserved apart from compatibility repairs.')
        if medium_source is not None and not fill_missing_difficulties:
            from .song_export import prepare_medium
            source=next((d for d in ('Expert','Hard') if song.tracks.get(d)),None) if medium_source=='Expert then Hard' else medium_source
            if source not in ('Expert','Hard') or not song.tracks.get(source):
                raise ChartError('No '+medium_source+' source track available')
            from .difficulty_set import complete_conversion
            with scan_stage('convert-difficulties',path):
                converted,conversion=complete_conversion(song,source,strict=False,randomize_orange_sustains=preserve_sustains,sustain_seed=0,pattern_preserving=open_note_mode=='pattern')
            # Already fully cleaned; keep the forced-note flips complete_conversion wrote.
            with scan_stage('clean-medium',path):
                clean,review=prepare_medium(converted,strip_markers=False,trim_sustains=True)
            row['conversion']=conversion
            row['changes']+=conversion['all_difficulty_cleanup']['changes']
            if conversion.get('hopo_intent'):row['changes'].append({'action':'keep forced HOPO/strum notes as TheGHOST flips','difficulties':conversion['hopo_intent']})
            row['changes'].append({'action':'create three-fret Easy and fill missing difficulty slots',**conversion['difficulty_completion']})
            row['changes'].append({'action':'copy '+source+' to four-fret Medium','source_gems':conversion['source_gems'],'medium_gems':conversion['medium_gems'],'sustain_transfers':conversion.get('sustain_transfers',[])})
            row['changes']+=review['changes'];row['errors']+=review['remaining_errors']
            row['warnings']+=song.warnings+['Existing Easy and Medium are replaced in the output. All four difficulties are cleaned; unsupported markers removed and incompatible sustains repaired as listed. Automatic timing translation affects all tracks together.']
        else:
            # Medium must never export Orange; preserve its sustains using seeded four-fret placement.
            if fill_missing_difficulties and any(n.lane>=4 for n in song.tracks.get('Medium',[])):
                from .editing import nearest_fret_track
                song.tracks['Medium'],transfers=nearest_fret_track(song.tracks['Medium'],4)
                row['changes'].append({'action':'repair existing Medium excluded frets without rebuilding','transfers':transfers})
            elif any(n.lane==4 for n in song.tracks.get('Medium',[])):
                with scan_stage('remove-orange',path):
                    song,transfer=remove_orange_to_medium(song,'Medium',strict=False,randomize_orange_sustains=open_note_mode!='pattern',sustain_seed=0,pattern_preserving=open_note_mode=='pattern')
                row['changes'].append({'action':'remove Medium Orange; transfer sustained Orange to four frets','removed':transfer['removed_orange_gems'],'transfers':transfer['sustain_transfers']})
            if fill_missing_difficulties and any(n.lane>=3 for n in song.tracks.get('Easy',[])):
                from .editing import nearest_fret_track
                song.tracks['Easy'],transfers=nearest_fret_track(song.tracks['Easy'],3)
                row['changes'].append({'action':'repair existing Easy excluded frets without rebuilding','transfers':transfers})
            with scan_stage('clean-all-difficulties',path):
                clean,review=prepare_cleanup(song,strip_markers=True,trim_sustains=True)
            from .hopo import restore_hopo_intent
            with scan_stage('restore-hopo',path):
                intent=restore_hopo_intent(clean,song,{d:d for d in clean.tracks})
            row['changes']+=review['changes']
            if intent:row['changes'].append({'action':'keep forced HOPO/strum notes as TheGHOST flips','difficulties':intent})
            row['errors']+=review['remaining_errors']
            if not any(clean.tracks.values()):row['errors'].append('Cleanup would leave no playable guitar notes')
            row['warnings']+=song.warnings
            row['warnings']+=['All guitar difficulties are cleaned. Forced notes are kept as TheGHOST flips (set its HOPO measure to 2.95); tap notes become forced HOPOs; open-note policy: '+open_note_mode+'.','Other instrument chart sections and artwork are not included.','Metadata values require your verification; structural checks cannot prove factual correctness.']
        if meter_variant or meter_changes:
            from .hopo import restore_hopo_intent
            if medium_source is None or fill_missing_difficulties:
                intent_sources={d:d for d in clean.tracks}
            else:
                filled=conversion['difficulty_completion']['filled_from_source']
                intent_sources={d:source if d in ('Easy','Medium') or d in filled else d for d in clean.tracks}
            intent=restore_hopo_intent(clean,song,intent_sources,include_natural=True)
            row['changes'].append({'action':'recompute meter-dependent HOPO intent','difficulties':intent})
        # Preserve note counts by default; ordinary compatibility cleanup still applies.
        # The old reducer remains available only to explicit legacy API callers.
        excessive=over_limit_gems(clean)
        if excessive and reduce_dense:
            with scan_stage('reduce-dense',path):
                repairs=reduce_dense_difficulties(clean,max_gems=3400)
            row['changes']+=repairs
            row['warnings'].append('Explicit legacy Wii note-density reduction changes playable note patterns and HOPO behavior; compare with the original in TheGHOST and Dolphin.')
        elif source_excessive or excessive:
            row['high_note_count_test']={'source_over_limit':source_excessive,'output_over_limit':excessive}
            row['warnings'].append('High-note-count test: preserve playable notes except ordinary compatibility repairs; separate export and individual Wii testing required. Source over 3500: '+str(source_excessive)+'; output over 3500: '+str(excessive))
        if fill_missing_difficulties:
            from .difficulty_set import check_complete_conversion
            check_complete_conversion(clean)
            row['difficulty_review']={d:dict(status='generated' if d in generated else 'preserved / compatibility checked',source=generated.get(d,{}).get('source',d),output_gems=len(clean.tracks[d]),original_gems=0 if d in generated else len(song.tracks[d])) for d in ('Easy','Medium','Hard','Expert')}
        elif generated:
            row['difficulty_review']={'Medium':dict(status='generated',source=generated['Medium']['source'],output_gems=len(clean.tracks['Medium']),original_gems=0)}
        row['missing_medium']=not bool(clean.tracks.get('Medium'))
        if row['missing_medium']:
            row['warnings'].append('Missing Medium guitar notes: enable Generate challenging Medium for missing songs to create a four-fret track from the hardest available authored difficulty.')
        row['song']=clean if not row['errors'] else None
    except Exception as exc:row['errors'].append(str(exc))
    total=time.perf_counter()-started
    row['timing']={key:round(value,4) for key,value in timing.items()}
    row['timing']['other']=round(max(0.0,total-sum(timing.values())),4);row['timing']['total']=round(total,4)
    return row




def safe_export_destination(root,destination):
    """Keep normal exports outside source, with a narrow Desktop exception.

    Selecting Desktop as a whole collection should put generated output on
    Desktop, but only within a dedicated GH3 output directory. Never permit
    arbitrary output inside source song trees.
    """
    root=Path(root).resolve()
    destination=Path(destination).resolve()
    if destination==root:return False
    if not destination.is_relative_to(root):return True
    if root.name.casefold()!='desktop':return False
    relative=destination.relative_to(root)
    return bool(relative.parts and relative.parts[0].casefold() in
                ('gh3 cleaned output','gh3 four fret output','gh3 compatibility test v0.18.22')
                and len(relative.parts)>=2)


def discover_charts(root,cancel=lambda:False,scan_metrics=None):
    """Find chart files under root, grouped by song folder: [(folder, [paths])].

    Separate from inspection so a session can reuse one folder search for both
    workspaces (Prepare songs and Clean only) and for option changes.
    """
    root=Path(root).resolve()
    if not root.is_dir():raise ChartError('Choose a song folder or parent directory')
    discovery_start=time.perf_counter()
    groups={}
    visited_directories=0
    deepest_directory=0
    chart_candidates=0
    # os.walk already enumerates directories, while matching only filenames
    # avoids constructing Path/stat objects for unrelated audio and artwork.
    for directory, _subdirs, filenames in os.walk(root,followlinks=False):
        if cancel():break
        # The special Desktop export destination sits below a broad scan root;
        # skip generated output directories to avoid scanning our own exports.
        if Path(directory)==root and root.name.casefold()=='desktop':
            omitted={'gh3 cleaned output','gh3 four fret output'}
            _subdirs[:]=[name for name in _subdirs if name.casefold() not in omitted and not name.casefold().startswith('gh3 compatibility test v')]
        folder=Path(directory)
        visited_directories+=1
        deepest_directory=max(deepest_directory,len(folder.relative_to(root).parts))
        for name in filenames:
            if cancel():break
            if Path(name).suffix.lower() not in ('.chart','.mid','.midi'):continue
            p=folder/name
            if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root):continue
            groups.setdefault(folder,[]).append(p)
            chart_candidates+=1
            if len(groups)>2000:raise ChartError('Over 2,000 song folders; select a smaller directory')
    if scan_metrics is not None:
        scan_metrics.update(discovery_seconds=round(time.perf_counter()-discovery_start,3),directories_visited=visited_directories,
                            max_depth=deepest_directory,chart_candidates=chart_candidates,discovery_complete=not cancel())
    return sorted(groups.items())


def normalize_source_roots(paths):
    """Resolve a list of source folders: existing directories only, no repeats,
    and a folder inside another selected folder is dropped (its songs are found
    when the outer folder is searched). Order follows the user's selection."""
    roots=[]
    for path in (paths if isinstance(paths,(list,tuple)) else [paths]):
        root=Path(path).resolve()
        if not root.is_dir():raise ChartError(f'Not a folder: {root}')
        if root not in roots:roots.append(root)
    return [root for root in roots if not any(other!=root and root.is_relative_to(other) for other in roots)]


def _normalized_text(value):
    import re
    return ' '.join(re.sub(r'[^0-9a-z]+',' ',str(value or '').casefold()).split())


def mark_duplicates(rows):
    """Flag later copies of a song so only one is exported by default.

    Two rows are the same song when their source files are byte-identical (same
    chart and audio hashes) or when artist and title match after ignoring case,
    spacing and punctuation. In each group the kept row is the first one that is
    ready to export, otherwise the first one, in queue (source) order. Others get
    row['duplicate_of'] = {'path', 'reason'}. Returns indexes whose flag changed.
    """
    parent=list(range(len(rows)))
    def find(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def join(a,b):parent[find(b)]=find(a)
    by_content={};by_title={}
    for i,row in enumerate(rows):
        content=tuple(sorted(row.get('hashes',{}).values()))
        if content:
            if content in by_content:join(by_content[content],i)
            else:by_content[content]=i
        meta=row.get('metadata') or {}
        title,artist=_normalized_text(meta.get('Name')),_normalized_text(meta.get('Artist'))
        if title and artist:
            key=(artist,title)
            if key in by_title:join(by_title[key],i)
            else:by_title[key]=i
    groups={}
    for i in range(len(rows)):groups.setdefault(find(i),[]).append(i)
    changed=[]
    for members in groups.values():
        keeper=next((i for i in members if not rows[i].get('errors')),members[0])
        for i in members:
            before=rows[i].get('duplicate_of')
            if i==keeper:
                rows[i].pop('duplicate_of',None)
            else:
                content=tuple(sorted(rows[i].get('hashes',{}).values()))
                same_files=bool(content) and any(content==tuple(sorted(rows[j].get('hashes',{}).values())) for j in members if j!=i)
                rows[i]['duplicate_of']={'path':rows[keeper]['path'],'reason':'identical files' if same_files else 'same artist and title'}
            if before!=rows[i].get('duplicate_of'):changed.append(i)
    return sorted(changed)


def export_destinations(roots,base,single_root_uses_base=True):
    """All source roots share one collection destination."""
    return {Path(root):Path(base) for root in roots}


def scan_workers():
    """Songs inspected at once with threads. Hashing and file reads release the GIL."""
    return max(1,min(4,os.cpu_count() or 1))


# Large collections are inspected in separate processes so chart parsing (pure
# Python) uses several CPU cores. Process start-up costs about a second, so small
# scans keep using threads.
PROCESS_MIN_SONGS=12


def process_workers():
    return max(2,min(8,(os.cpu_count() or 2)-1))


def _inspect_group(item,options,cache):
    folder,paths=item
    charts=[p for p in paths if p.suffix.lower()=='.chart']
    preferred=[p for p in charts if p.name.lower()=='notes.chart']
    choices=preferred or charts or [p for p in paths if p.name.lower() in ('notes.mid','notes.midi')] or paths
    if len(choices)!=1:
        return {'path':str(folder),'errors':['Multiple chart candidates; select a chart file for this row'],'warnings':[],'changes':[],'metadata':{},'audio':'','song':None,'hashes':{}}
    row=inspect_chart(choices[0],fingerprint_cache=cache,**(options or {}))
    if len(paths)>1:row['warnings'].append('Selected '+choices[0].name+'; other chart/MIDI alternatives in this folder were not exported.')
    return row


def _inspect_group_in_process(item,options,cache_entries,diagnostic_path=None):
    """Process worker: leave a durable breadcrumb before and after inspection."""
    if diagnostic_path:
        from .scan_diagnostics import worker_event
        worker_event(diagnostic_path,'START',item[0])
    try:
        cache=dict(cache_entries)
        if diagnostic_path:
            from .scan_stage_trace import SongTrace
            with SongTrace(diagnostic_path,item[0]):
                row=_inspect_group(item,options,cache)
                from .scan_diagnostics import append_line
                append_line(diagnostic_path,
                    f'WORKER_RESULT_PREPARED folder={str(item[0])!r} '
                    f'errors={len(row.get("errors",[]))} '
                    f'notes={sum(len(v) for v in row["song"].tracks.values()) if row.get("song") is not None else 0}')
        else:
            row=_inspect_group(item,options,cache)
        return row,{key:value for key,value in cache.items() if cache_entries.get(key)!=value}
    finally:
        if diagnostic_path:
            worker_event(diagnostic_path,'END',item[0])


def _cache_entries_for(folder,cache):
    prefix=str(Path(folder).resolve()).casefold()
    return {key:value for key,value in (cache or {}).items() if key.casefold().startswith(prefix)}


def _cache_entries_for_groups(groups,cache):
    """Distribute cached hashes in one pass, not once per song.

    The older implementation looped over every cached file for every song
    (O(song_count * cache_entries)), which scales poorly after SQLite caches
    thousands of sources. Retain ancestor-prefix semantics for nested folders,
    but group hash entries by their actual ancestor directories.
    """
    targets={str(Path(folder).resolve()).casefold():index
             for index,(folder,_) in enumerate(groups)}
    grouped=[{} for _ in groups]
    if not cache:return grouped
    for key,value in cache.items():
        parent=Path(key).parent
        while True:
            index=targets.get(str(parent).casefold())
            if index is not None:grouped[index][key]=value
            if parent==parent.parent:break
            parent=parent.parent
    return grouped


def _worker_executable():
    """Windowless interpreter for scan worker processes on Windows, or None.

    Workers must not open console windows, so pythonw.exe is used. In a virtual
    environment (START_WINDOWS.cmd runs the app from .venv), .venv\\Scripts\\
    python.exe and pythonw.exe only redirect to the real interpreter, and
    multiprocessing cannot start workers through a redirector (CPython
    bpo-35797). It works around that only for its default executable, so the
    real interpreter's pythonw.exe is used instead. Spawned workers receive the
    app's sys.path, so packages installed in the venv still import.
    """
    if os.name!='nt':return None
    import sys
    current=Path(sys.executable)
    base=Path(getattr(sys,'_base_executable',None) or sys.executable)
    in_venv=os.path.normcase(str(current))!=os.path.normcase(str(base))
    windowless=(base if in_venv else current).with_name('pythonw.exe')
    return windowless if windowless.is_file() else None


def _worker_context():
    import multiprocessing
    context=multiprocessing.get_context('spawn')
    executable=_worker_executable()
    if executable:context.set_executable(str(executable))
    return context


# The subprocess pool is the only safe place to forcibly stop a blocked
# decoder/parser on Python 3.11. Keep active jobs small and poll cancellation.
PROCESS_STALL_SECONDS=45
SONG_TIMEOUT_SECONDS=90
SCAN_POLL_SECONDS=0.2


def _stop_process_pool(pool,diagnostics=None,reason='cancel'):
    """Best-effort bounded process shutdown, including unresponsive workers."""
    if diagnostics:diagnostics.log(f'POOL_SHUTDOWN reason={reason}')
    processes=list((getattr(pool,'_processes',None) or {}).values())
    for worker in processes:
        try:
            if diagnostics:diagnostics.log(f'WORKER_TERMINATE pid={getattr(worker,"pid",None)}')
            worker.terminate()
        except (OSError,ValueError,AttributeError):pass
    # Do not wait for the executor's result handler after worker death.
    try:pool.shutdown(wait=False,cancel_futures=True)
    except (OSError,RuntimeError):pass
    for worker in processes:
        try:
            worker.join(timeout=0.2)
            if worker.is_alive():
                if diagnostics:diagnostics.log(f'WORKER_KILL pid={getattr(worker,"pid",None)}')
                worker.kill()
                worker.join(timeout=0.2)
        except (OSError,ValueError,AttributeError,AssertionError):pass


def inspect_groups(groups,cancel=lambda:False,progress=lambda done,total,name:None,*,inspect_options=None,fingerprint_cache=None,scan_metrics=None,workers=None,processes=None,diagnostics=None,checkpoints=None,source_snapshots=None,per_group_options=None):
    """Inspect song folders in parallel without queuing an entire large pack.

    The result preserves discovery order. Cancel immediately stops submissions,
    polls the pool at SCAN_POLL_SECONDS and force-stops active subprocesses.
    Broken large process pools return completed rows rather than automatically
    retrying thousands of songs in unkillable threads. Small runs can fall back
    to threads, where cancellation stays responsive to the UI (but native
    threads cannot safely be killed).
    """
    from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, wait, FIRST_COMPLETED
    from concurrent.futures.process import BrokenProcessPool
    import pickle
    started=time.perf_counter()
    groups=list(groups)
    total=len(groups)
    if per_group_options is not None and (len(per_group_options)!=total or checkpoints is not None or source_snapshots is not None):
        raise ValueError('Per-song inspection options require one entry per group and no collection checkpoints or snapshot map')
    metrics=scan_metrics if scan_metrics is not None else {}
    if processes is None:processes=total>=PROCESS_MIN_SONGS and process_workers()>1
    mode='processes' if processes else 'threads'
    results={}
    completed_in_process=0
    fallback=None
    interrupted=False
    last_suspect=None
    scan_failures=[]
    restored=0
    workers=min(workers or (process_workers() if processes else scan_workers()),max(1,total))
    cache_by_group=_cache_entries_for_groups(groups,fingerprint_cache) if processes else None

    def finished(index,row):
        if row is not None:
            results[index]=row
            if checkpoints:checkpoints.save(groups[index][0],row)
        if diagnostics:diagnostics.progress(len(results),total,str(groups[index][0]))
        progress(len(results),total,str(groups[index][0]))

    def problem(index,reason):
        folder,paths=groups[index]
        row={'path':str(paths[0] if paths else folder),'errors':[str(reason)],
             'warnings':[],'changes':[],'metadata':{'Name':folder.name},
             'audio':'','song':None,'hashes':{},'timing':{},'scan_status':'failed'}
        scan_failures.append(str(folder))
        if diagnostics:diagnostics.log(f'SONG_SKIPPED reason={reason!r} folder={str(folder)!r}')
        finished(index,row)

    if checkpoints:
        for index,(folder,_) in enumerate(groups):
            if cancel():break
            row=checkpoints.load(folder)
            if row is not None:
                finished(index,row)
                restored+=1
        metrics['checkpoint_reused']=restored
        if diagnostics:diagnostics.log(f'CHECKPOINT_RESTORED songs={restored}/{total}')

    def options_for(index):
        if per_group_options is not None:
            return dict(inspect_options or {},**per_group_options[index])
        if not source_snapshots:return inspect_options
        folder,paths=groups[index]
        # Only reuse a snapshot when the source chart still belongs to this group.
        snapshot=source_snapshots.get(str(folder))
        if not snapshot or snapshot['key'][0] not in {str(p.resolve()) for p in paths}:return inspect_options
        return dict(inspect_options or {},source_snapshot=snapshot)

    def execute(indices,make_pool,mode_name,max_active):
        nonlocal interrupted,completed_in_process,last_suspect
        last_suspect=None
        pool=None
        try:pool=make_pool()
        except (BrokenProcessPool,pickle.PicklingError,OSError,AttributeError,RuntimeError) as exc:
            if diagnostics:diagnostics.log(f'POOL_CREATE_FAILED mode={mode_name} error={exc!r}')
            return exc
        pending={}
        submitted_at={}
        iterator=iter(indices)
        exhausted=False
        failure=None
        last_completion=time.monotonic()
        # Keep a bounded number of in-flight jobs; avoid 1,561 simultaneous
        # futures and their queued inputs/results in RAM.
        try:
            while True:
                if cancel():
                    interrupted=True
                    if diagnostics:diagnostics.log(f'SCAN_CANCEL_REQUESTED mode={mode_name} active={len(pending)} '
                                                   f'completed={len(results)}/{total}')
                    break
                while len(pending)<max_active and not exhausted and not cancel():
                    try:index=next(iterator)
                    except StopIteration:
                        exhausted=True;break
                    item=groups[index]
                    if mode_name=='processes':
                        if diagnostics:
                            future=pool.submit(_inspect_group_in_process,item,options_for(index),cache_by_group[index],
                                               str(diagnostics.path))
                        else:future=pool.submit(_inspect_group_in_process,item,options_for(index),cache_by_group[index])
                    else:
                        def one(idx=index):
                            if cancel():return None
                            if diagnostics:diagnostics.log(f'THREAD_START folder={str(groups[idx][0])!r}')
                            try:
                                if diagnostics:
                                    from .scan_stage_trace import SongTrace
                                    with SongTrace(diagnostics.path,groups[idx][0]):
                                        return _inspect_group(groups[idx],options_for(idx),fingerprint_cache)
                                return _inspect_group(groups[idx],options_for(idx),fingerprint_cache)
                            finally:
                                if diagnostics:diagnostics.log(f'THREAD_END folder={str(groups[idx][0])!r}')
                        future=pool.submit(one)
                    pending[future]=index
                    submitted_at[future]=time.monotonic()
                    if diagnostics and mode_name=='processes':
                        diagnostics.log(f'SONG_QUEUED folder={str(groups[index][0])!r} index={index}')
                if not pending:break
                # A single wedged song must be caught even when the other
                # workers keep reporting progress.
                now=time.monotonic()
                overdue=[f for f,when in submitted_at.items()
                         if f in pending and now-when>=SONG_TIMEOUT_SECONDS]
                if overdue:
                    last_suspect=pending[overdue[0]]
                    failure=TimeoutError(f'Song inspection exceeded {SONG_TIMEOUT_SECONDS}s')
                    if diagnostics:diagnostics.log(f'SONG_TIMEOUT folder={str(groups[last_suspect][0])!r}')
                    break
                done,_=wait(tuple(pending),timeout=SCAN_POLL_SECONDS,return_when=FIRST_COMPLETED)
                if not done:
                    idle=time.monotonic()-last_completion
                    if idle>=PROCESS_STALL_SECONDS:
                        last_suspect=next(iter(pending.values()),None)
                        failure=TimeoutError(f'No {mode_name} inspection finished for {idle:.1f} seconds')
                        if diagnostics:
                            diagnostics.log(f'SCAN_WORKER_TIMEOUT mode={mode_name} '
                                            f'active_songs={[str(groups[i][0]) for i in pending.values()]!r}')
                        break
                    continue
                for future in done:
                    index=pending.pop(future)
                    queued_at=submitted_at.pop(future,None)
                    try:value=future.result()
                    except (BrokenProcessPool,pickle.PicklingError,OSError,AttributeError,RuntimeError) as exc:
                        last_suspect=index
                        failure=exc;break
                    except Exception as exc:
                        # A single chart parser error is not a broken process
                        # pool. Keep every other song moving and flag this one.
                        problem(index,f'Inspection worker raised {type(exc).__name__}: {exc}')
                        last_completion=time.monotonic()
                        continue
                    if mode_name=='processes':
                        if diagnostics:
                            diagnostics.log(f'WORKER_RESULT_RECEIVED folder={str(groups[index][0])!r} '
                                            f'queue_elapsed_seconds={time.monotonic()-(queued_at or time.monotonic()):.3f}')
                        row,entries=value
                        if fingerprint_cache is not None:fingerprint_cache.update(entries)
                        completed_in_process+=1
                    else:row=value
                    finished(index,row)
                    last_completion=time.monotonic()
                if failure:break
        except (BrokenProcessPool,pickle.PicklingError,OSError,AttributeError,RuntimeError) as exc:
            failure=exc
        finally:
            if interrupted or failure:
                for future in pending:future.cancel()
                if mode_name=='processes':_stop_process_pool(pool,diagnostics,'cancel' if interrupted else 'failure')
                else:
                    # Threads are not killable. Do not block the UI shutdown
                    # waiting inside ThreadPoolExecutor.__exit__.
                    pool.shutdown(wait=False,cancel_futures=True)
            else:pool.shutdown(wait=True)
        return failure

    if processes and not cancel():
        if diagnostics:diagnostics.stage('process-inspection',total)
        # Restart a failed large-pack worker pool without restarting successful
        # songs. One suspected offender per failure is flagged for review.
        restarts=0
        while not cancel():
            missing=[i for i in range(total) if i not in results]
            if not missing:break
            failure=execute(missing,lambda:ProcessPoolExecutor(max_workers=workers,mp_context=_worker_context()),
                            'processes',max(1,2*workers))
            if failure is None:break
            fallback=f'{type(failure).__name__}: {failure}'
            metrics['process_fallback']=fallback
            if diagnostics:diagnostics.log('POOL_FALLBACK '+fallback)
            if total<=PROCESS_MIN_SONGS:
                mode='threads'
                break
            restarts+=1
            if last_suspect is not None and last_suspect not in results:
                problem(last_suspect,f'Worker stalled or failed: {failure}. Use Retry Failed Songs.')
            if diagnostics:diagnostics.log(f'POOL_RESTART attempt={restarts} still_missing={total-len(results)}')
            if restarts>=4 or last_suspect is None:
                interrupted=True
                metrics['incomplete_reason']='Worker pool repeatedly stopped; remaining songs marked for retry.'
                if diagnostics:diagnostics.log('SCAN_RECOVERY_LIMIT_REACHED')
                break
        if interrupted and not cancel():
            for index in range(total):
                if index not in results:
                    problem(index,'Not inspected after worker recovery limit; retry this song.')
    if not processes or (mode=='threads' and not interrupted):
        # This path is used for small packs and short process-pool recovery.
        if diagnostics:diagnostics.stage('thread-recovery' if fallback else 'thread-inspection',total)
        missing=[i for i in range(total) if i not in results]
        thread_workers=min(scan_workers() if fallback else workers,max(1,len(missing)))
        if missing and not cancel():
            failure=execute(missing,lambda:ThreadPoolExecutor(max_workers=thread_workers,thread_name_prefix='gh3-scan'),
                            'threads',max(1,2*thread_workers))
            if failure:
                interrupted=True
                metrics['incomplete_reason']=f'Thread scan stopped: {failure}'
                if diagnostics:diagnostics.log('THREAD_SCAN_PARTIAL '+str(failure))
        workers=thread_workers
    rows=[results[i] for i in sorted(results)]
    metrics['scan_problems']=len(scan_failures)
    metrics['problem_folders']=scan_failures
    stages={}
    for row in rows:
        for key,value in (row.get('timing') or {}).items():stages[key]=round(stages.get(key,0)+value,3)
    metrics.update(inspection_seconds=round(time.perf_counter()-started,3),
                   songs=len(rows),folders=total,inspected=len(rows),
                   cancelled=bool(cancel()) or interrupted or len(rows)<total,
                   workers=workers,parallel=mode,
                   process_completed_before_fallback=completed_in_process if fallback else 0,
                   song_seconds_by_stage=stages,source_reused=sum(bool(r.get('source_reused')) for r in rows))
    if diagnostics:
        diagnostics.log(f'SCAN_RETURN completed={len(rows)}/{total} cancelled={metrics["cancelled"]} '
                        f'parallel={mode} fallback={fallback!r}')
    return rows


def reinspect_collection(rows,options,cancel=lambda:False,progress=lambda done,total,name:None,
                         *,fresh=True,fingerprint_cache=None,scan_metrics=None,diagnostics=None,
                         workers=None,processes=None):
    """Recalculate exact selected chart paths, preserving per-song manual inputs.

    Use the same bounded worker pool as initial inspection. No discovery or
    collection checkpoints: each row can have distinct audio/metadata/timing
    overrides. Return None on incomplete/failed worker batches; caller must
    retain the previous review rather than mixing results from different policies.
    """
    rows=list(rows)
    groups=[];individual=[]
    for row in rows:
        path=Path(row['path']).resolve()
        metadata={k:v for k,v in row['metadata'].items() if k in FIELDS} or None
        audio=row.get('audio') or None
        if fresh:
            metadata=metadata if row.get('manual_metadata') else None
            audio=audio if row.get('manual_audio') else None
        groups.append((path.parent,[path]))
        individual.append(dict(audio=audio,metadata=metadata,sync_review=row.get('sync_review'),
                               source_snapshot=row.get('source_snapshot'),capture_source=True))
    metrics=scan_metrics if scan_metrics is not None else {}
    results=inspect_groups(groups,cancel,progress,inspect_options=options,per_group_options=individual,
                           fingerprint_cache=fingerprint_cache,scan_metrics=metrics,
                           diagnostics=diagnostics,workers=workers,processes=processes)
    if metrics.get('cancelled') or metrics.get('scan_problems') or len(results)!=len(rows):
        return None
    for old,new in zip(rows,results):
        if str(Path(new['path']).resolve())!=str(Path(old['path']).resolve()):
            return None
        for flag in ('manual_metadata','manual_audio'):
            if old.get(flag):new[flag]=True
    return results


def scan_charts(root,cancel=lambda:False,progress=lambda done,total,name:None,*,inspect_options=None,fingerprint_cache=None,scan_metrics=None,groups=None,workers=None):
    """Discover (or reuse `groups` from discover_charts) and inspect a collection."""
    metrics=scan_metrics if scan_metrics is not None else {}
    if groups is None:
        groups=discover_charts(root,cancel,metrics)
    else:
        metrics.update(discovery_seconds=0,discovery_reused=True)
    if cancel():
        metrics.update(songs=0,folders=len(groups),inspected=0,cancelled=True,inspection_seconds=0)
        return []
    return inspect_groups(groups,cancel,progress,inspect_options=inspect_options,fingerprint_cache=fingerprint_cache,scan_metrics=metrics,workers=workers)


def export_workers():
    """Songs exported at once. Ogg encoding/decoding and hashing run in C and release
    the GIL; disk writes overlap. Each song writes only its own staging folder."""
    return max(1,min(6,(os.cpu_count() or 2)//2))


def _export_one(row,folder,keep_original_audio):
    """Export one song; returns (result, log lines, timing). Never raises."""
    started=time.perf_counter();lines=[];result={'source':row['path']};timing={}
    try:
        if row['errors'] or row['song'] is None:raise ChartError('; '.join(row['errors']) or 'No parsed chart is available')
        mark=time.perf_counter()
        if any(fingerprint(p)!=digest for p,digest in row['hashes'].items()):raise ChartError('Source changed after scan; rescan before export')
        timing['verify_sources']=round(time.perf_counter()-mark,3)
        song=copy.deepcopy(row['song'])
        report={'operation':'clean-all-guitar-difficulties','cleanup_changes':row['changes'],'warnings':row['warnings'],'source_hashes':row['hashes']}
        high_test=bool(row.get('high_note_count_test') or over_limit_gems(song))
        if high_test:
            if not is_high_note_count_destination(folder):raise ChartError('High-note-count test must use the separate testing folder')
            report['high_note_count_test']=dict(row.get('high_note_count_test') or {},output_over_limit=over_limit_gems(song))
            result['high_note_count_test']=report['high_note_count_test']
            lines.append('HIGH NOTE COUNT TEST | '+json.dumps(report['high_note_count_test']))
        if row.get('meter_variant'):
            report['experimental_meter_variant']=row['meter_variant']
            report['warnings']=list(report['warnings'])+['Experimental meter test; Wii gameplay not verified.']
        if row.get('conversion'):
            report['operation']='bulk-four-fret-medium';report['conversion']=row['conversion']
        if 'difficulty_review' in row:
            report['difficulty_review']=row['difficulty_review'];report['difficulty_generation']=row['difficulty_generation']
            result['difficulty_review']=row['difficulty_review']
            lines.append('DIFFICULTY REVIEW | '+json.dumps(row['difficulty_review']))
        if row.get('sync_source'):report['source_ini_metadata']=dict(row['sync_source'].ini_metadata)
        sync=row.get('synchronization',{})
        if sync:
            report['synchronization']=sync
            lines.append('SYNCHRONIZATION | '+json.dumps(sync,ensure_ascii=True))
        if row.get('audio_stems'):lines.append('AUDIO TRACKS | mixing '+', '.join(Path(p).name for p in row['audio_stems']))
        mark=time.perf_counter()
        details=export_song_folder(song,report,folder,row.get('audio_stems') or row['audio'],row['path'],clean_all=True,
                                   audio_padding_frames=sync.get('audio_padding_frames',0),overwrite=True,keep_original_audio=keep_original_audio,experimental_meter=row.get('meter_variant')=='as charted',experimental_note_count=high_test)
        audio=details['audio_export']
        timing['audio']=audio.get('seconds',0);timing['audio_operation']=audio.get('operation','')
        timing['chart_and_files']=round(time.perf_counter()-mark-timing['audio'],3)
        tag_changes=audio.get('tag_changes',[])
        if tag_changes:
            result['song_info_changes']=tag_changes
            lines.append('SONG INFO | '+'; '.join(f"{c['field']}: {c['from']} -> {c['to']}" for c in tag_changes))
        if audio.get('fallback'):
            result['audio_recovered']=True
            lines.append('AUDIO RECOVERED | '+row['audio']+' | '+json.dumps(audio['fallback']))
        if details.get('audio_stems'):
            from .stems import describe
            result['audio_mixed']=describe(details['audio_stems']);lines.append('AUDIO MIXED | '+result['audio_mixed'])
        result.update(status='exported',folder=str(folder))
        lines.append('EXPORTED | '+str(folder))
    except Exception as exc:
        result.update(status='failed',error=str(exc));lines.append('FAILED | '+str(exc)+'\n'+traceback.format_exc())
    timing['total']=round(time.perf_counter()-started,3)
    result['timing']=timing
    return result,lines,timing


def export_cleaned(rows,destination,source_root,cancel=lambda:False,progress=lambda done,total,name:None,skipped=(),*,keep_original_audio=True,workers=None,high_note_count_destination=None):
    """Export rows; `skipped` rows (blocked songs the user chose to skip) are logged
    and reported with their reason, without an export attempt or traceback.

    Songs export in parallel (workers, default export_workers()). Output folder
    names are assigned first, in song order, so same-named songs still get (2),
    (3) as before. cleanup.log and cleanup_summary.json are written in song order
    as each song finishes. Cancelling stops songs that have not started; songs in
    progress finish. Each song's log ends with a TIMING line.
    keep_original_audio: see song_export._export_song_folder.
    """
    roots=[Path(r).resolve() for r in source_root] if isinstance(source_root,(list,tuple)) else [Path(source_root).resolve()]
    dest=Path(destination).resolve()
    if not roots or not all(safe_export_destination(root,dest) for root in roots):raise ChartError('Choose an output directory outside the scanned source tree, or the dedicated GH3 output folder on Desktop')
    dest.mkdir(parents=True,exist_ok=True)
    log_path=dest/'cleanup.log'
    def log(message):
        with log_path.open('a',encoding='utf-8') as stream:
            stream.write(datetime.now().astimezone().isoformat(timespec='seconds')+' '+message+'\n')
    workers=workers or export_workers()
    started=time.perf_counter()
    log(f'START | source={"; ".join(str(root) for root in roots)} | output={dest} | requested={len(rows)}'+(f' | skipped={len(skipped)}' if skipped else '')
        +f' | songs at once={workers} | audio={"keep original Ogg when possible" if keep_original_audio else "re-encode to update tags"}')
    results=[]
    for row in skipped:
        reason=row.get('skip_reason') or '; '.join(row.get('errors') or ['No parsed chart is available'])
        log(f'SKIPPED | {row["path"]} | {reason}')
        results.append({'source':row['path'],'status':'skipped','error':reason})
    # Folder names first, in order, exactly as a one-at-a-time export would choose them.
    from .song_identity import export_folder_path
    reserved={};folders=[]
    test_dest=None
    for row in rows:
        folder=None
        if not row['errors'] and row['song'] is not None:
            identity=row['song'].metadata
            if row.get('meter_variant'):
                suffix=' [TS '+row['meter_variant']+']'
                title=identity.get('Name','Song')
                identity=dict(identity,Name=title[:-len(suffix)][:48-len(suffix)].rstrip()+suffix)
            parent=dest
            if row.get('high_note_count_test') or over_limit_gems(row['song']):
                if test_dest is None:
                    test_dest=Path(high_note_count_destination or high_note_count_root(dest)).resolve()
                    if not all(safe_export_destination(root,test_dest) for root in roots) or test_dest==dest or test_dest.is_relative_to(dest) or dest.is_relative_to(test_dest) or not is_high_note_count_destination(test_dest):
                        raise ChartError('High-note-count tests need a separate safe output tree outside the normal export')
                parent=test_dest
            names=reserved.setdefault(parent,set())
            folder=export_folder_path(parent,identity,row['path'],names);names.add(folder.name.casefold())
        folders.append(folder)
    def summary(final=False):
        data={'results':results,'requested':len(rows),'skipped':len(skipped),'processed':len(results)-len(skipped),'high_note_count_test_root':str(test_dest) if test_dest else None,'high_note_count_exported':sum(r['status']=='exported' and bool(r.get('high_note_count_test')) for r in results)}
        if final:data['cancelled']=bool(cancel());data['workers']=workers;data['seconds']=round(time.perf_counter()-started,3)
        (dest/'cleanup_summary.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=workers,thread_name_prefix='gh3-export') as pool:
        def run(row,folder):
            return None if cancel() else _export_one(row,folder,keep_original_audio)
        futures=[pool.submit(run,row,folder) for row,folder in zip(rows,folders)]
        try:
            for index,(row,future) in enumerate(zip(rows,futures),1):
                value=future.result() if not future.cancelled() else None
                if value is None:break
                result,lines,timing=value
                log(f'SONG {index}/{len(rows)} | '+row['path'])
                for line in lines:log(line)
                log('TIMING | '+' | '.join(f'{key} {value}s' if isinstance(value,(int,float)) else f'{key} {value}' for key,value in timing.items()))
                results.append(result);summary()
                progress(index,len(rows),row['path'])
                if cancel():
                    for pending in futures:pending.cancel()
        finally:
            for pending in futures:pending.cancel()
    processed=len(results)-len(skipped)
    summary(final=True)
    log(f'FINISHED | exported={sum(r["status"]=="exported" for r in results)} | failed={sum(r["status"]=="failed" for r in results)} | '
        f'skipped={len(skipped)} | unprocessed={len(rows)-processed} | cancelled={bool(cancel())} | seconds={round(time.perf_counter()-started,1)}')
    return results


def meter_test_rows(rows, options=None, cancel=lambda:False, progress=lambda *args:None):
    """Freshly inspect both experimental copies; never reuse checkpoint Song objects."""
    options=dict(options or {})
    options.pop('meter_variant',None)
    options['neutralize_odd_meters']=False
    candidates=[r for r in rows if r.get('meter_test') and not r.get('duplicate_of')]
    result=[]
    for index,row in enumerate(candidates):
        pair=[]
        for variant in ('as charted','4-4'):
            if cancel():return result
            refreshed=inspect_chart(row['path'],audio=row.get('audio') if row.get('manual_audio') else None,
                metadata=row.get('metadata') or None,sync_review=row.get('sync_review'),meter_variant=variant,**options)
            suffix=' [TS '+variant+']'
            refreshed['metadata']['Name']=refreshed['metadata'].get('Name','Song')+suffix
            if refreshed['song'] is not None:refreshed['song'].metadata['Name']=refreshed['metadata']['Name']
            refreshed['source_root']=row.get('source_root')
            pair.append(refreshed)
            progress(index*2+len(pair),len(candidates)*2,refreshed['metadata']['Name'])
        # Refuse mismatched input snapshots or differing note/tempo/padding data.
        if all(r['song'] is not None for r in pair):
            a,b=pair; sa,sb=a['song'],b['song']
            from .hopo import effective_states
            if (a['hashes']!=b['hashes'] or a.get('audio')!=b.get('audio') or
                sa.tracks!=sb.tracks or sa.tempos!=sb.tempos or sa.phrases!=sb.phrases or
                a.get('synchronization')!=b.get('synchronization') or
                any(effective_states(sa,d)!=effective_states(sb,d) for d in sa.tracks)):
                a['errors'].append('A/B note, timing, audio or modeled HOPO parity check failed')
        # Do not export a one-sided pair if either fresh inspection fails.
        if any(r['errors'] or r['song'] is None for r in pair):
            reasons='; '.join(e for r in pair for e in r['errors']) or 'No parsed chart'
            for r in pair:r['errors'].append('A/B pair not ready: '+reasons);r['song']=None
        result.extend(pair)
    return result


def export_meter_tests(rows,destination,source_root,options=None,cancel=lambda:False,progress=lambda *args:None):
    """Write experimental pairs under the dedicated output directory."""
    destination=Path(destination)/'Time signature tests'
    roots=source_root if isinstance(source_root,(list,tuple)) else [source_root]
    if not roots or not all(safe_export_destination(root,destination) for root in roots):raise ChartError('Unsafe meter test output directory')
    prepared=meter_test_rows(rows,options,cancel,progress)
    if cancel():return []
    return export_cleaned(prepared,destination,source_root,cancel,progress,keep_original_audio=(options or {}).get('keep_original_audio',True))
