"""Song identity shared by the export dialog, folder name and metadata writers."""
import re
from pathlib import Path
import soundfile as sf

FIELDS={'Name':'name','Artist':'artist','Album':'album','Year':'year','Genre':'genre','Charter':'charter','TrackNumber':'track','AlbumArtist':'album_artist','Copyright':'copyright'}
AUDIO_FIELDS={'Name':'title','Artist':'artist','Album':'album','Year':'date','Genre':'genre','TrackNumber':'tracknumber','Copyright':'copyright'}


AUDIO_TAG_NAMES={'title':'Title','artist':'Artist','album':'Album','date':'Year','genre':'Genre','tracknumber':'Track number',
                 'copyright':'Copyright','comment':'Comment','software':'Software','license':'License'}


def audio_tag_value(tag,value):
    """Text for an audio tag. Chart/song.ini years are often written ', 2008' (a Frets on
    Fire convention so the year displays after the album); the tag gets just '2008'."""
    text=str(value or '').strip()
    if tag=='date':text=re.sub(r'^[\s,;]+','',text)
    return text


def plan_audio_tags(original_tags,metadata):
    """Tags to write into song.ogg and the song-info edits that implies.

    Song identity (title, artist, album, year, genre, track, copyright) comes from
    the chart/song.ini. Any other tag keeps its text. Empty or blank tags are
    removed: they carry no information, the game and TheGHOST do not read them,
    and libsndfile refuses to write an empty string ("Error : bad string").
    Returns (desired_tags, changes); each change is a reviewable song-info edit.
    """
    desired={};changes=[]
    filled={tag:audio_tag_value(tag,metadata[field]) for field,tag in AUDIO_FIELDS.items() if metadata and audio_tag_value(tag,metadata.get(field))}
    # A fuller date already in the recording (2008-07-07) beats a bare year (2008) for the same year.
    old_date=str(original_tags.get('date','')).strip()
    if filled.get('date') and old_date[:4]==filled['date'][:4] and len(old_date)>len(filled['date']):filled['date']=old_date
    for tag,value in original_tags.items():
        if tag in filled:continue
        if str(value).strip():desired[tag]=value
        elif tag!='software':
            changes.append({'action':'remove empty audio tag','song_info':True,'field':AUDIO_TAG_NAMES.get(tag,tag),
                            'from':'(empty)','to':'(removed)','reason':'blank tag; removing it does not change the audio or gameplay'})
    for tag,value in filled.items():
        desired[tag]=value
        old=str(original_tags.get(tag,'')).strip()
        if old!=value:
            changes.append({'action':'set audio tag from song details','song_info':True,'field':AUDIO_TAG_NAMES.get(tag,tag),
                            'from':old or '(empty)','to':value,'reason':'copied from chart/song.ini'})
    return desired,changes


def fill_from_audio(metadata,audio_path,tags=None):
    """Merge recording tags without reopening audio when tags were inspected."""
    result=dict(metadata)
    if tags is None and audio_path and Path(audio_path).is_file():
        try:
            with sf.SoundFile(audio_path) as source:tags=source.copy_metadata()
        except (OSError,RuntimeError):tags={}
    tags=tags or {}
    for field,tag in AUDIO_FIELDS.items():
        if not result.get(field,'').strip() or result.get(field,'').strip().lower() in ('unknown','unknown artist'):
            if tags.get(tag):result[field]=tags[tag]
    return result


# "1. ", "03.", "12. " added by renaming tools to mark a track position. Only digits
# followed by a dot that is NOT followed by another digit, so "2.0", "10.000
# Maniacs" style names and plain numbers ("3 Doors Down", "311", "The 1975") stay.
TRACK_PREFIX=re.compile(r'^\s*\d{1,3}\s*\.(?!\d)\s*')
TRACK_PREFIX_FIELDS=('Artist','Name')


def strip_track_number(value):
    """Return value without a leading track-number prefix like "1. " or "03."."""
    text=str(value or '')
    match=TRACK_PREFIX.match(text)
    if not match:return text
    rest=text[match.end():].strip()
    return rest or text


def clean_track_numbers(metadata):
    """Remove track-number prefixes from Artist and Name. Returns (metadata, changes)."""
    result=dict(metadata);changes=[]
    for field in TRACK_PREFIX_FIELDS:
        before=result.get(field,'')
        after=strip_track_number(before)
        if after!=before:
            result[field]=after
            changes.append({'action':'remove track-number prefix','song_info':True,'field':'Title' if field=='Name' else field,'from':before,'to':after})
    return result,changes


def export_folder_name(metadata,now=None):
    """Windows-safe identity; metadata itself is never sanitized or truncated."""
    def part(value,fallback):
        value=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',value.strip())
        return value[:48].rstrip(' .') or fallback
    return part(metadata.get('Artist',''),'Unknown Artist')+' - '+part(metadata.get('Name',''),'Untitled Song')


def export_folder_path(parent,metadata,source_path=None,reserved=None):
    """Choose a nonexisting name, treating case-only collisions like Windows.

    reserved: casefolded names already given to other songs in the same batch
    (folders not created yet when songs export in parallel); treated as taken.
    """
    parent=Path(parent);stem=export_folder_name(metadata)
    occupied={p.name.casefold():p for p in parent.iterdir()} if parent.exists() else {}
    name=stem;number=2
    while name.casefold() in occupied or name.casefold() in (reserved or ()):
        if source_path and name.casefold() in occupied and name.casefold() not in (reserved or ()):
            import json
            existing=occupied[name.casefold()]
            try:
                details=json.loads((existing/'validation.json').read_text(encoding='utf-8'))
                source=str(Path(source_path).resolve())
                if details.get('source_chart_path')==source or source in details.get('source_hashes',{}):return existing
            except (OSError,ValueError):pass
        name=f'{stem} ({number})';number+=1
    return parent/name


def reconcile_folder_identity(metadata,folder_name):
    """Fix title/artist reversal only when the parent folder proves both values.

    Never guess from a song title that itself contains a dash. Manual edits
    bypass this function. Replacement characters cannot be recovered reliably.
    """
    import unicodedata
    result=dict(metadata);changes=[];warnings=[]
    name=str(result.get('Name','') or '')
    artist=str(result.get('Artist','') or '')
    folder=str(folder_name)
    if ' - ' in folder and name and artist:
        left,right=folder.split(' - ',1)
        left=strip_track_number(left).strip()
        right=strip_track_number(right).strip()
        def norm(text):
            return unicodedata.normalize('NFKC',text).casefold().strip()
        if (norm(name)==norm(left) and norm(artist)==norm(right)
                and norm(left)!=norm(right)):
            result['Name'],result['Artist']=right,left
            changes.append({'action':'correct reversed title and artist from exact song folder',
                            'song_info':True,'field':'Title / Artist',
                            'from':name+' / '+artist,'to':right+' / '+left,
                            'reason':'Both source fields exactly match the opposite sides of Artist - Title folder name'})
    if any('\ufffd' in str(v) for v in result.values()):
        warnings.append('Unreadable replacement characters (�) detected in song metadata; original characters cannot be recovered safely. Verify title and artist manually.')
    return result,changes,warnings
