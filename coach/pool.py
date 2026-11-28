"""The shared test-slot pool: one cap on HappyRobot test runs for the whole coach process. No model.

HappyRobot's test system is the bottleneck. The cap is 20 (run.PARALLEL): 20 ran clean at 14:09-14:27; earlier errors at 20 came with teammates testing at the same time.
Every batch (baseline, candidates, regression re-runs, architecture archetypes) takes its slots from
this one pool, like instructions from one issue queue: when a batch drains (its last slow runs), the next
batch's runs fill the free slots straight away instead of waiting for the whole batch to finish.

Lower priority number = served first. Waiting runs with the same priority are served first come, first served.
"""

import asyncio
import heapq
import itertools
import time
from contextlib import asynccontextmanager

CONFIRM = 0     # regression re-runs: a decision is waiting on them
BASELINE = 1    # every comparison waits on the baseline
CANDIDATE = 10  # + issue number: the oldest candidate retires first, so it runs first


class TestPool:
    def __init__(self, slots: int) -> None:
        self.slots = slots
        self.busy = 0
        self.peak = 0
        self._waiting: list[tuple[float, int, asyncio.Future]] = []
        self._seq = itertools.count()
        self._t0 = self._last = time.monotonic()
        self._any_busy_s = 0.0   # wall seconds with at least one run on HappyRobot
        self._slot_s = 0.0       # run-seconds (busy slots x time)

    def _tick(self) -> None:
        now = time.monotonic()
        if self.busy:
            self._any_busy_s += now - self._last
            self._slot_s += self.busy * (now - self._last)
        self._last = now

    def _take(self) -> None:
        self._tick()
        self.busy += 1
        self.peak = max(self.peak, self.busy)

    def _release(self) -> None:
        self._tick()
        self.busy -= 1
        while self._waiting and self.busy < self.slots:
            _, _, fut = heapq.heappop(self._waiting)
            if not fut.done():  # skip waiters that were cancelled meanwhile
                self._take()
                fut.set_result(None)

    async def _acquire(self, priority: float) -> None:
        if self.busy < self.slots and not any(not f.done() for _, _, f in self._waiting):
            self._take()
            return
        fut = asyncio.get_running_loop().create_future()
        heapq.heappush(self._waiting, (priority, next(self._seq), fut))
        try:
            await fut
        except asyncio.CancelledError:
            if fut.done() and not fut.cancelled():  # granted just before the cancel: give it back
                self._release()
            raise

    @asynccontextmanager
    async def slot(self, priority: float = CANDIDATE):
        await self._acquire(priority)
        try:
            yield
        finally:
            self._release()

    def stats(self) -> dict:
        self._tick()
        wall = max(self._last - self._t0, 1e-9)
        return {"slots": self.slots, "peak": self.peak, "wall_s": round(wall),
                "busy_share": round(self._any_busy_s / wall, 3),
                "avg_slots_used": round(self._slot_s / wall, 2)}

    def line(self) -> str:
        st = self.stats()
        return (f"test pool: peak {st['peak']}/{st['slots']} slots · HappyRobot busy {st['busy_share']:.0%} of "
                f"{st['wall_s'] // 60} min · {st['avg_slots_used']} slots in use on average")


POOL = TestPool(20)  # run.PARALLEL; the whole process shares it
