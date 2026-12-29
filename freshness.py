"""Issue 3. Synthetic contract test for scoring a changing answer key."""
import math
import unittest
from statistics import mean

# Each tuple gives a synthetic release, value and evidence identifier.
HISTORY = [(1, "amber", "r1"), (3, "blue", "r3"), (7, "amber", "r7")]


def score(rows, k=2):
    if not rows or k < 1:
        raise ValueError("need queries and a positive k")
    hits, stale, sources, joint, retrieval, costs, times = [], [], [], [], [], [], []
    for release, answer, citation, ranking, ms, cost in rows:
        latest = [r for r in HISTORY if r[0] <= release]
        if not latest or not all(math.isfinite(x) and x >= 0 for x in [ms, cost]):
            raise ValueError("invalid release, latency or cost")
        _, gold, evidence = latest[-1]
        hits.append(answer == gold)
        sources.append(citation == evidence)
        joint.append(hits[-1] and sources[-1])
        stale.append(not hits[-1] and any(answer == r[1] for r in latest[:-1]))
        retrieval.append(evidence in ranking[:k])
        costs.append(cost)
        times.append(ms)
    times.sort()
    return dict(accuracy=mean(hits), source_accuracy=mean(sources),
                supported_accuracy=mean(joint), stale_rate=mean(stale),
                recall_at_k=mean(retrieval), n=len(rows),
                p50_ms=times[math.ceil(.50*len(rows))-1],
                p95_ms=times[math.ceil(.95*len(rows))-1],
                cost_per_supported=sum(costs)/sum(joint) if any(joint) else None)


class Contract(unittest.TestCase):
    def test_rollback_reuses_value_but_not_source(self):
        r = score([(7, "amber", "r1", ["r1", "r7"], 8, 1)])
        self.assertEqual((r["accuracy"], r["supported_accuracy"]), (1, 0))
        self.assertIsNone(r["cost_per_supported"])
        self.assertEqual(r["recall_at_k"], 1)

    def test_mixed(self):
        r = score([(1, "amber", "r1", ["r1"], 2, 3),
                   (3, "amber", "r1", ["r1", "r3"], 5, 1),
                   (6, "other", "r3", [], 12, 2),
                   (7, "amber", "r7", ["r7"], 7, 2)], k=1)
        self.assertEqual(r, dict(accuracy=.5, source_accuracy=.75,
                                  supported_accuracy=.5, stale_rate=.25,
                                  recall_at_k=.5, n=4, p50_ms=5, p95_ms=12,
                                  cost_per_supported=4))

    def test_invalid(self):
        for data in ([], [(0, "x", "x", [], 1, 1)], [(7, "x", "x", [], -1, 1)]):
            with self.assertRaises(ValueError):
                score(data)


if __name__ == "__main__":
    unittest.main()
