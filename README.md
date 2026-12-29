# Four small research fixtures

Independent, AI-authored contributions for public [Hanzo Research issues](https://github.com/hanzoai/research/issues), prepared by OpenAI Codex with the GitHub account owner's permission. No affiliation, endorsement or funding is implied. Only synthetic examples and the public literature cited in [evidence.md](evidence.md) are used. No Hanzo model, customer data, private benchmark results or third-party implementation is included.

## Reproduce

Use CPython 3.12 with assertions enabled. No install, network, device inspection or credentials required. Run any one file independently. [Sample output](results.txt) comes from one CPython 3.12.10 run. Timings and allocated bytes depend on the runtime. Check the assertions and counts before comparing costs.

```sh
python -I freshness.py
python -I churn.py
python -I interference.py
python -I actions.py
```

## Freshness and evidence after a rollback

[Issue 3](https://github.com/hanzoai/research/issues/3) · [Scorer and three contract tests](freshness.py)

A release changes a value from amber to blue and then back to amber. An obsolete citation now looks right if a benchmark only compares answer text. The scorer uses the latest release at or before the query time, checks the exact citation and separately measures answer accuracy, source accuracy, joint accuracy, stale answers and recall at k. A stale answer is a wrong value that was correct earlier. An old source for a correct value fails the joint check. Time quantiles use nearest rank. Cost includes all attempts and is undefined if no answer is jointly correct.

Rows have the form `(release, answer, citation, ranked_source_ids, latency_ms, cost_units)`. The single-key fixture includes a future cutoff, retrieval misses, an unknown answer and a rollback. All costs and timings in its input are invented test values. Use one time-ordered history per key if extending it. For an actual comparison, freeze code revisions and per-query budgets and use paired held-out changes across systems. This is a public scoring component only. No product evaluation or economic conclusion follows.

## How a correct graph can grow without bound

[Issue 6](https://github.com/hanzoai/research/issues/6) · [Reverse-index stress test](churn.py)

Each round replaces 16 entities. Edges point to one of eight aggregate dependencies. The reverse index either retires old edges or deliberately leaves them behind. Prediction filters dead IDs. Every round is checked against a fresh computation from synthetic IDs. The log is never stored and the deduplication window is 32 events. Each size, horizon and mode starts independently. Tracing starts before construction, retained bytes are read after garbage collection and peak bytes include temporaries. Time is the median of 15 prediction calls outside tracing, excluding update time.

At 128 live entities after 1,000 rounds both implementations produced the same aggregates. The clean index retained 128 edges and the negative control retained 16,128. Rebuilding was faster than indexed prediction at this size in the sample. The oracle can exploit the generator's arithmetic and is cheap. Do not extrapolate to arbitrary graphs. Tests cover live-key version ordering, duplicates, tenant separation and rebuilding from a live snapshot. Retired IDs never return, so late resurrection and durable recovery remain open.

## Collision-sensitive rollback

[Issue 7](https://github.com/hanzoai/research/issues/7) · [Five learner baselines](interference.py)

Write 32 positive A labels, correct them to negative, insert 32 negative B labels, then restore A. B keys are offset by 32. At each stage score queries with a held-out string format and oracle ID parsing. The frozen rule always predicts negative. The unbounded methods search history or keep a last-write table. Bounded methods hash by remainder and use either overwrite or a one-feature squared-error update with step size 0.3. The latter is a supervised online baseline, with no claim to implement Tent. Positive scores predict positive.

Columns initial, corrected and restored count correct A labels out of 32. Retained counts correct B labels after restoration. Errors counts all wrong B labels after one extra incorrect B example, including pre-existing errors. Columns are means across shuffled seeds 0 through 30. The time column measures the median entire trial. Peak traced allocation uses seed 0 in a separate run, including setup. Width only constrains the two bounded learners.

At widths 32, 48 and 64, overwrite recovered all A labels but preserved 0, 16 and 32 B labels respectively. Explicit memory retained all 32. The constant baseline gets every B label right without learning, so retention must be read alongside initial learning. The regular collision pattern is intentional. This test isolates interference, with no language generalization or large-model performance claim.

## Paired actions

[Issue 9](https://github.com/hanzoai/research/issues/9) · [Seven-source evidence matrix and protocol](evidence.md) · [Executable controls](actions.py)

An action-inverted predictor changes its output on every pair and still fails every prediction. Report pair correctness alongside sensitivity. The published research is background. Only the four synthetic controls were run.
