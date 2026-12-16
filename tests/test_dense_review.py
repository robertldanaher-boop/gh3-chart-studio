"""Acceptance tests for explicit Wii density conversion and metadata review."""
import copy
from fractions import Fraction
from pathlib import Path
from gh3studio.model import Note, Phrase, Song
from gh3studio.dense_review import reduce_dense_difficulties
from gh3studio.gh3_profile import audit_gh3_chart
from gh3studio.song_identity import reconcile_folder_identity
from gh3studio.cleaner import inspect_chart
from gh3studio.chartio import write_chart
import soundfile as sf
import numpy as np


def dense_song():
    song=Song(metadata={'Name':'Test','Artist':'Band'})
    song.tracks={'Expert':[Note(i*48,i%5,96 if i%31==0 else 0) for i in range(3800)],
                 'Hard':[Note(i*96,i%4) for i in range(100)]}
    song.phrases={'Expert':[Phrase(0,2,960)]}
    song.modifiers={'Expert':[(48,'N 5 0'),(12000,'N 5 0')]}
    return song


def test_reduction_is_opt_in_deterministic_and_keeps_timing():
    source=dense_song()
    orig=copy.deepcopy(source)
    assert any('3500' in e for e in audit_gh3_chart(source)['errors'])
    changes=reduce_dense_difficulties(source)
    assert len(changes)==1 and changes[0]['action']=='reduce high-density GH3 Wii track'
    assert len(source.tracks['Expert'])<=3400
    assert source.tracks['Hard']==orig.tracks['Hard']
    assert set(source.tracks['Expert']).issubset(set(orig.tracks['Expert']))
    assert source.tempos==orig.tempos and source.signatures==orig.signatures
    assert all(tick in {n.tick for n in source.tracks['Expert']} for tick,_ in source.modifiers['Expert'])
    assert not audit_gh3_chart(source)['errors']
    again=copy.deepcopy(orig)
    assert reduce_dense_difficulties(again)==changes
    assert again.tracks==source.tracks
    assert len(orig.tracks['Expert'])==3800


def test_scan_preserves_dense_track_and_flags_separate_test(tmp_path):
    folder=tmp_path/'songs'/'Band - Song'
    folder.mkdir(parents=True)
    song=dense_song()
    write_chart(song,folder/'notes.chart')
    sf.write(folder/'song.wav',np.zeros(4410),44100)
    normal=inspect_chart(folder/'notes.chart')
    assert not normal['errors']
    assert len(normal['song'].tracks['Expert'])==3800
    assert normal['high_note_count_test']['output_over_limit']=={'Expert':3800}
    assert not any(c['action']=='reduce high-density GH3 Wii track' for c in normal['changes'])
    allowed=inspect_chart(folder/'notes.chart',reduce_dense=True)
    assert not allowed['errors']
    assert len(allowed['song'].tracks['Expert'])<=3400
    assert any(change['action']=='reduce high-density GH3 Wii track' for change in allowed['changes'])


def test_reversed_identity_fixed_only_on_exact_folder_match():
    source={'Name':'Metallica','Artist':'Master of Puppets'}
    fixed,changes,warnings=reconcile_folder_identity(source,'1. Metallica - Master of Puppets')
    assert fixed=={'Name':'Master of Puppets','Artist':'Metallica'}
    assert len(changes)==1 and not warnings
    ambiguous,changes,_=reconcile_folder_identity(source,'Various - Compilation')
    assert ambiguous==source and changes==[]
    corrupt,_,warnings=reconcile_folder_identity({'Name':'M�tley Cr�e','Artist':'X'},'unknown')
    assert corrupt['Name']=='M�tley Cr�e' and warnings
