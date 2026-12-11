"""Reproduce QA 08 chart with one tone per note; no background clicks or speech."""
import argparse
import csv
from pathlib import Path
import shutil
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / 'tests' / 'fixtures' / 'qa08'
RATE = 44100

def generate(destination):
    destination = Path(destination)
    song = destination / 'SONGS' / 'QA 08 Note Density Threshold'
    song.mkdir(parents=True, exist_ok=True)
    for name in ('notes.chart', 'song.ini', 'EXPECTED_NOTES.csv'):
        shutil.copyfile(FIXTURE / name, song / name)
    shutil.copyfile(FIXTURE / 'RESULTS.csv', destination / 'RESULTS.csv')
    shutil.copyfile(ROOT / 'docs' / 'qa' / 'QA08.md', destination / 'START_HERE.md')
    shutil.copyfile(ROOT / 'docs' / 'qa' / 'QA08.md', song / 'TEST_NOTES.md')
    audio = np.zeros(RATE * 110, dtype=np.float32)
    with (FIXTURE / 'EXPECTED_NOTES.csv').open(newline='', encoding='utf-8') as stream:
        for row in csv.DictReader(stream):
            start = round(int(row['Tick']) * RATE / 384)
            count = round(min(0.10, 0.75 / int(row['Notes per second'])) * RATE)
            t = np.arange(count) / RATE
            envelope = np.sin(np.pi * np.arange(count) / max(1, count - 1)) ** 2
            frequency = 440 if row['Fret'] == 'G' else 554.365
            audio[start:start + count] += (0.65 * np.sin(2 * np.pi * frequency * t) * envelope).astype(np.float32)
    sf.write(song / 'song.ogg', audio, RATE, format='OGG', subtype='VORBIS')
    return song

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path)
    print(generate(parser.parse_args().destination))
