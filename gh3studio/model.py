"""Integer-tick intermediate representation. No resampling of authored timing."""
from dataclasses import dataclass, field
from fractions import Fraction
from bisect import bisect_left
from functools import lru_cache

class ChartError(ValueError):
    pass

@dataclass(frozen=True, order=True)
class Note:
    tick: int
    lane: int
    length: int = 0

    def __deepcopy__(self, memo):
        # Frozen value object: sharing is safe across independent Song copies.
        memo[id(self)] = self
        return self

@dataclass(frozen=True)
class Phrase:
    tick: int
    kind: int  # 0/1 face-off, 2 star power
    length: int

    def __deepcopy__(self, memo):
        # Frozen value object: sharing is safe across independent Song copies.
        memo[id(self)] = self
        return self

@lru_cache(maxsize=16)
def _tempo_lookup(resolution, tempos):
    # Preserve exact rational prefix arithmetic and legacy boundary semantics.
    starts = tuple(t for t, _ in tempos)
    prefix = [Fraction(0)]
    for i in range(1, len(tempos)):
        start, tempo = tempos[i-1]
        prefix.append(prefix[-1] + (starts[i]-start)*tempo/resolution/1000000)
    def lookup(tick):
        i = bisect_left(starts, tick)-1
        if i < 0:
            return 0.0
        start, tempo = tempos[i]
        return float(prefix[i] + (tick-start)*tempo/resolution/1000000)
    return lookup

@dataclass
class Song:
    resolution: int = 192
    metadata: dict[str, str] = field(default_factory=dict)
    tempos: list[tuple[int, Fraction]] = field(default_factory=lambda: [(0, Fraction(500000))])
    signatures: list[tuple[int, int, int]] = field(default_factory=lambda: [(0, 4, 4)])
    events: list[tuple[int, str]] = field(default_factory=list)
    tracks: dict[str, list[Note]] = field(default_factory=dict)
    phrases: dict[str, list[Phrase]] = field(default_factory=dict)
    modifiers: dict[str, list[tuple[int, str]]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    ini_metadata: dict[str, str] = field(default_factory=dict)
    anchors: list[tuple[int, int]] = field(default_factory=list)  # editor tick/audio microseconds

    def seconds_clock(self):
        """Return a timing snapshot for repeated queries; rebuild after edits."""
        tempos = tuple(self.tempos)
        if any(a[0] > b[0] for a, b in zip(tempos, tempos[1:])):
            # Preserve historical behavior even for malformed unsorted input.
            resolution = self.resolution
            def legacy(tick):
                result = Fraction(0)
                for i, (start, tempo) in enumerate(tempos):
                    if start >= tick:
                        break
                    end = min(tick, tempos[i+1][0]) if i+1 < len(tempos) else tick
                    result += (end-start)*tempo/resolution/1000000
                return float(result)
            return legacy
        return _tempo_lookup(self.resolution, tempos)

    def tempo_lookup(self):
        """Compatibility alias for the immutable timing snapshot."""
        return self.seconds_clock()

    def seconds(self, tick: int) -> float:
        # Mutable tempo lists can be edited in place; the snapshot key detects edits.
        return self.seconds_clock()(tick)

BASES = {'Easy': 60, 'Medium': 72, 'Hard': 84, 'Expert': 96}
