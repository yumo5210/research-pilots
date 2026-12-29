"""Issue 7. Is a rollback safe under interference? Python 3.12, no dependencies."""
import random
import statistics
import tracemalloc
from time import perf_counter_ns

METHODS = ["frozen", "history", "explicit", "slots", "online"]
N = 32


class Learner:
    def __init__(self, name, width):
        self.name = name
        self.width = width
        self.history = []
        self.table = {}
        self.w = [0.0] * width if name in ("slots", "online") else []

    def update(self, key, label):
        if self.name == "history":
            self.history.append((key, label))
        elif self.name == "explicit":
            self.table[key] = label
        elif self.w:
            j = key % self.width
            rate = 1.0 if self.name == "slots" else 0.3
            self.w[j] += rate * (label - self.w[j])

    def query(self, question):
        # Alternate surface form at evaluation. Entity parsing is an oracle.
        key = int(question.split("/")[-1])
        if self.name == "history":
            return int(next((v for k, v in reversed(self.history) if k == key), 0) > 0)
        if self.w:
            return int(self.w[key % self.width] > 0)
        return int(self.table.get(key, 0) > 0)


def trial(name, width, seed):
    rng = random.Random(seed)
    keys = list(range(N))
    rng.shuffle(keys)
    model = Learner(name, width)
    ask = lambda k: model.query(f"held/out/{k}")
    # A and B alias if width divides N. B is learned after A is corrected.
    for a in keys:
        model.update(a, 1)
    initial = sum(ask(a) for a in keys)
    for a in keys:
        model.update(a, -1)
    corrected = sum(1-ask(a) for a in keys)
    for a in keys:
        model.update(a+N, -1)
    for a in keys:
        model.update(a, 1)
    restored = sum(ask(a) for a in keys)
    retained = sum(1-ask(a+N) for a in keys)
    # Inject a single incorrect example for a previously negative B.
    model.update(keys[0]+N, 1)
    errors = sum(ask(a+N) for a in keys)
    return initial, corrected, restored, retained, errors


def benchmark():
    print("method width initial corrected restored retained errors median_us peak_B")
    for name in METHODS:
        for width in (16, 32, 48, 64):
            times, counts = [], []
            for seed in range(31):
                start = perf_counter_ns()
                counts.append(trial(name, width, seed))
                times.append((perf_counter_ns()-start)/1000)
            tracemalloc.start()
            trial(name, width, 0)
            peak = tracemalloc.get_traced_memory()[1]
            tracemalloc.stop()
            means = [statistics.mean(x) for x in zip(*counts)]
            print(name, width, *means, round(statistics.median(times), 1), peak)


def test():
    for name in ["history", "explicit"]:
        assert trial(name, 16, 42) == (32, 32, 32, 32, 1)
    assert trial("slots", 32, 0) == (32, 32, 32, 0, 32)
    assert trial("slots", 48, 0) == (32, 32, 32, 16, 17)
    assert trial("slots", 64, 0) == (32, 32, 32, 32, 1)
    assert trial("frozen", 64, 0) == (0, 32, 0, 32, 0)
    assert trial("online", 32, 1)[2] == 32


if __name__ == "__main__":
    test()
    benchmark()
