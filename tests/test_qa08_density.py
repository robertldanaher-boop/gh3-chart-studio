import csv
from pathlib import Path
from gh3studio.chartio import read_chart
from gh3studio.hopo import natural_states
from gh3studio.validation import validate

FIXTURE = Path(__file__).parent / 'fixtures' / 'qa08'

def test_density_fixture_exact_ticks_lanes_and_modeled_actions():
    song = read_chart(FIXTURE / 'notes.chart')
    assert not validate(song)['errors']
    assert song.resolution == 192
    with (FIXTURE / 'EXPECTED_NOTES.csv').open(newline='', encoding='utf-8') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 288
    for difficulty in ('Easy', 'Medium', 'Hard', 'Expert'):
        notes = song.tracks[difficulty]
        assert len(notes) == 288
        assert [(n.tick, n.lane, n.length) for n in notes] == [
            (int(row['Tick']), 'GR'.index(row['Fret']), 0) for row in rows]
        states = natural_states(song, difficulty, measure=2.95)
        assert [bool(states.get(n.tick)) for n in notes] == [
            row['Modeled action'] == 'HOPO' for row in rows]
    for index, speed in enumerate((4, 6, 8, 12, 16, 24, 32, 48, 64)):
        for pattern in range(2):
            group = song.tracks['Medium'][index*32+pattern*16:index*32+pattern*16+16]
            assert all(b.tick-a.tick == 384//speed for a,b in zip(group, group[1:]))
