"""One full-mix Ogg Vorbis asset per song, without redundant transcoding."""
from pathlib import Path
import shutil
import tempfile
import numpy as np
import soundfile as sf
from .model import ChartError
from .song_identity import plan_audio_tags


# Vorbis streams state their length in the last page's granule position. Some encoders
# write a value past the samples that actually decode. A difference of up to one
# second only changes where the audio ends; the start, and so chart synchronization,
# is unchanged. Larger differences go to the FFmpeg recovery path, which must match
# the header or the song is refused (possible truncation).
TAIL_TOLERANCE_SECONDS=1


def _tail_ok(header_frames,decoded_frames,sample_rate):
    return abs(header_frames-decoded_frames)<=TAIL_TOLERANCE_SECONDS*sample_rate


class SourceLengthError(ChartError):
    """The recording decodes to a length far from its header; let FFmpeg try."""


class AudioExportError(ChartError):
    def __init__(self,stage,path,cause,state):
        super().__init__(f'Audio {stage} failed for "{path}": {cause}')
        self.stage=stage;self.state=state;self.cause=cause


def export_ogg(source_path,destination,metadata=None, *, reconcile_metadata=False, padding_frames=0):
    try:
        return _export_checked(source_path,destination,metadata,reconcile_metadata=reconcile_metadata,padding_frames=padding_frames)
    except AudioExportError as first:
        if first.stage not in ('open source','read source metadata','decode source') or not isinstance(first.cause,(sf.LibsndfileError,SourceLengthError)):
            raise
        from .audio_fallback import decode_to_pcm
        try:
            with tempfile.TemporaryDirectory(prefix='gh3-audio-recovery-') as folder:
                decoded=Path(folder)/'decoded.wav'
                recovery=decode_to_pcm(source_path,decoded,first.state.get('source_info'))
                result=_export_checked(decoded,destination,metadata,reconcile_metadata=reconcile_metadata,
                                       padding_frames=padding_frames,source_tags=first.state.get('tags'))
                recovery['original_error']=str(first)
                result['fallback']=recovery
                result['metadata_warnings'].append('Source audio recovered automatically with FFmpeg; original recording unchanged. See audio_export.fallback.')
                return result
        except Exception as second:
            raise ChartError(f'{first}\nAutomatic recovery could not complete: {second}') from second


def _export_checked(source_path,destination,metadata=None, *, reconcile_metadata=False,padding_frames=0,source_tags=None):
    state={'stage':'open source','path':str(source_path)}
    try:
        return _export_soundfile(source_path,destination,metadata,reconcile_metadata=reconcile_metadata,
                                 padding_frames=padding_frames,source_tags=source_tags,state=state)
    except Exception as exc:
        raise AudioExportError(state['stage'],state['path'],exc,state) from exc


def _export_soundfile(source_path,destination,metadata=None, *, reconcile_metadata=False,padding_frames=0,source_tags=None,state):
    if not isinstance(padding_frames,int) or padding_frames<0:raise ChartError("Invalid audio padding")
    length_note=None
    source_path=Path(source_path);destination=Path(destination)
    with sf.SoundFile(source_path) as source:
        if source.channels not in (1,2) or source.frames<=0:
            raise ChartError('Audio must be nonempty mono or stereo')
        if padding_frames>120*source.samplerate:raise ChartError("Audio padding exceeds two minutes")
        expected=(source.frames+padding_frames,source.samplerate,source.channels)
        state['source_info']=(source.frames,source.samplerate,source.channels)
        state['stage']='read source metadata'
        original_tags=source.copy_metadata() if source_tags is None else source_tags
        state['tags']=original_tags
        # Song identity from chart/song.ini; blank tags dropped (libsndfile rejects
        # writing an empty string, and they carry nothing). See plan_audio_tags.
        desired_tags,tag_changes=plan_audio_tags(original_tags,metadata)
        reuse=source.format=='OGG' and source.subtype=='VORBIS' and padding_frames==0
        if reconcile_metadata and any(original_tags.get(k)!=v for k,v in desired_tags.items() if k!='software'):reuse=False
        if not reuse:
            state.update(stage='create Ogg',path=str(destination))
            with sf.SoundFile(destination,'w',format='OGG',subtype='VORBIS',samplerate=source.samplerate,channels=source.channels) as target:
                state['stage']='write Ogg metadata'
                for tag,value in desired_tags.items():setattr(target,tag,value)
                state['stage']='write audio padding';written=0
                remaining=padding_frames
                while remaining:
                    count=min(remaining,65536)
                    target.write(np.zeros((count,source.channels),dtype='float32'));remaining-=count
                while True:
                    state.update(stage='decode source',path=str(source_path))
                    block=source.read(65536,dtype='float32',always_2d=True)
                    if not len(block):break
                    if not np.isfinite(block).all():raise ChartError('Audio contains nonfinite samples')
                    state.update(stage='write Ogg',path=str(destination))
                    target.write(block);written+=len(block)
                state.update(stage='decode source',path=str(source_path))
                if written!=source.frames:
                    if not _tail_ok(source.frames,written,source.samplerate):
                        raise SourceLengthError(f'Recording header says {source.frames} frames but {written} decoded')
                    length_note=(f'Recording header said {source.frames} frames; {written} decode '
                                 f'({abs(written-source.frames)/source.samplerate*1000:.0f} ms at the end). '
                                 'Exported the decoded audio; the start and chart timing are unchanged.')
                    expected=(written+padding_frames,source.samplerate,source.channels)
                state.update(stage='finalize Ogg',path=str(destination))
    state.update(stage='copy Ogg',path=str(destination))
    if reuse:shutil.copyfile(source_path,destination)
    # Decode the entire exported asset, not just its header. A corrupt copied Ogg
    # must not be accepted merely because its container metadata is readable.
    state.update(stage='validate exported Ogg',path=str(destination))
    with sf.SoundFile(destination) as output:
        actual=(output.frames,output.samplerate,output.channels)
        if actual!=expected or output.format!='OGG' or output.subtype!='VORBIS':
            raise ChartError('Ogg Vorbis audio read-back mismatch: expected '
                             f'{expected[0]} frames, {expected[1]} Hz, {expected[2]} ch; got {actual[0]} frames, '
                             f'{actual[1]} Hz, {actual[2]} ch, {output.format}/{output.subtype}')
        exported_tags=output.copy_metadata()
        expected_tags=original_tags if reuse else desired_tags
        if any(exported_tags.get(k)!=v for k,v in expected_tags.items() if k!='software'):
            raise ChartError('Ogg metadata read-back mismatch')
        # Count what really decodes. SoundFile.blocks() sizes its blocks from the stated
        # length and pads past the end, so it cannot see a file shorter than its header.
        decoded=0
        while True:
            block=output.read(65536,dtype='float32',always_2d=True)
            if not len(block):break
            if not np.isfinite(block).all():raise ChartError('Exported Ogg contains nonfinite samples')
            decoded+=len(block)
        if decoded!=expected[0]:
            # A copied original can carry the same small header/decode difference.
            if not (reuse and _tail_ok(expected[0],decoded,expected[1])):
                raise ChartError('Exported Ogg decoded frame count mismatch')
            length_note=(f'Copied recording header says {expected[0]} frames; {decoded} decode '
                         f'({abs(decoded-expected[0])/expected[1]*1000:.0f} ms at the end). Start and chart timing are unchanged.')
    metadata_warnings=[length_note] if length_note else []
    # A copied original keeps its tags as they were; only a written file gets the edits.
    applied_tag_changes=[] if reuse else tag_changes
    removed=[c['field'] for c in applied_tag_changes if c['action']=='remove empty audio tag']
    if removed:metadata_warnings.append('Removed empty audio tags from song.ogg: '+', '.join(removed)+'. Audio and gameplay are unchanged.')
    if reuse and any(exported_tags.get(k)!=v for k,v in desired_tags.items() if k!='software'):
        metadata_warnings.append('Existing Ogg copied without re-encoding: its embedded tags differ from chart/song.ini metadata. Chart and song.ini contain the reviewed song identity; original Ogg tags are preserved.')
    return {'embedded_tags':exported_tags,'metadata_warnings':metadata_warnings,'tag_changes':applied_tag_changes,'file':'song.ogg','format':'OGG','codec':'VORBIS',
            'operation':'copied_without_reencoding' if reuse else 'encoded_to_vorbis',
            'frames':expected[0],'sample_rate':expected[1],'channels':expected[2],
            'fully_decoded':True,'resampled':False,'timing_shift_applied':bool(padding_frames),'padding_frames':padding_frames,'trimmed_frames':0}
