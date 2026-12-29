"""Issue 6. Bounded active set, unbounded identity churn. CPU only."""
import gc
import time
import tracemalloc
from collections import deque
from statistics import median


class Index:
    def __init__(self, leak=False):
        self.leak = leak
        self.live = {}
        self.reverse = {}
        self.recent = deque(maxlen=32)

    def retire(self, tenant, start):
        for i in range(start, start + 16):
            key = (tenant, i)
            self.live.pop(key)
            if not self.leak:
                self.reverse[key[0], i % 8].remove(key)

    def put(self, tenant, i, version, bit):
        key = (tenant, i)
        event = (tenant, i, version)
        if event in self.recent or (key in self.live and self.live[key][0] >= version):
            return
        self.recent.append(event)
        self.live[key] = (version, bit)
        self.reverse.setdefault((tenant, i % 8), set()).add(key)

    def predict(self):
        return {slot: sum(self.live[k][1] for k in keys if k in self.live)
                for slot, keys in self.reverse.items()}


def rebuild(start, size):
    return {("a", bucket): sum((i // 7) % 2 for i in range(start+bucket, start+size, 8))
            for bucket in range(8)}


def run(size, leak, limit):
    gc.collect()
    tracemalloc.start()
    index = Index(leak)
    for i in range(size):
        index.put("a", i, 1, (i // 7) % 2)
    for r in range(1, limit+1):
        start = r * 16
        index.retire("a", start - 16)
        for i in range(start+size-16, start+size):
            index.put("a", i, 1, (i // 7) % 2)
        if index.predict() != rebuild(start, size):
            raise AssertionError(r)
        if r == limit:
            gc.collect()
            current, peak = tracemalloc.get_traced_memory()
            edges = sum(map(len, index.reverse.values()))
            assert edges == size + (start if leak else 0)
            assert len(index.live) == size
            tracemalloc.stop()
            print(size, int(leak), r, edges, current, peak,
                  elapsed(index.predict), elapsed(lambda: rebuild(start, size)))



def elapsed(fn):
    samples = []
    for _ in range(15):
        before = time.perf_counter_ns()
        fn()
        samples.append(time.perf_counter_ns()-before)
    return round(median(samples)/1000, 1)


def test():
    x = Index()
    for t in ("a", "b"):
        x.put(t, 3, 2, 1)
    x.put("a", 3, 2, 0)
    x.put("a", 3, 1, 0)
    assert x.predict() == {("a", 3): 1, ("b", 3): 1}
    x.put("a", 3, 3, 0)
    y = Index()
    for (t, i), (v, b) in x.live.items():
        y.put(t, i, v, b)
    assert x.predict() == y.predict() == {("a", 3): 0, ("b", 3): 1}


if __name__ == "__main__":
    test()
    print("live leak rounds edges retained_B peak_B indexed_us rebuild_us")
    for n in (128, 512):
        for bad in (False, True):
            for limit in (10, 100, 1000):
                run(n, bad, limit)
