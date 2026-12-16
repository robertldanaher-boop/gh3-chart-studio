"""Monotonic sustain transfer index: preserve the legacy collision rules."""
from bisect import bisect_right
from collections import defaultdict


class SustainIndex:
    def __init__(self, notes):
        self.buckets = defaultdict(list)
        for note in notes:
            self.buckets[note.tick].append(note)
        self.ticks = sorted(self.buckets)
        self.future = defaultdict(list)
        for tick in self.ticks:
            for lane in {n.lane for n in self.buckets[tick]}:
                self.future[lane].append(tick)
        self.cursor = 0
        self.ends = {}
        self.tick = None

    def advance(self, tick):
        if self.tick is not None and tick < self.tick:
            raise ValueError('Sustain transfers must be in tick order')
        # Commit transfers from the previous tick, including ticks not present
        # in the original notes. Original tick buckets are also swept below.
        if self.tick is not None and tick > self.tick:
            self._commit(self.tick)
        while self.cursor < len(self.ticks) and self.ticks[self.cursor] < tick:
            self._commit(self.ticks[self.cursor])
            self.cursor += 1
        self.tick = tick
        return {n.lane: n for n in self.buckets[tick]}

    def _commit(self, tick):
        for n in self.buckets[tick]:
            self.ends[n.lane] = max(self.ends.get(n.lane, n.tick+n.length), n.tick+n.length)

    def conflicts(self, lane, end):
        if self.ends.get(lane, self.tick) > self.tick:
            return True
        ticks = self.future[lane]
        i = bisect_right(ticks, self.tick)
        return i < len(ticks) and ticks[i] < end

    def replace(self, previous, note):
        bucket = self.buckets[self.tick]
        if previous is not None:
            bucket.remove(previous)
        bucket.append(note)

    def notes(self):
        return sorted(n for bucket in self.buckets.values() for n in bucket)
