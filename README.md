[![make.fun](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/inikangai14-sys/shortest-path-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/inikangai14-sys/shortest-path-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

# Shortest Path Blitz — Fastest Solver Wins

Entry for the [Shortest Path Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6) bounty on [make.fun](https://make.fun).

`main.py` is an exact single-source shortest path solver in Python 3.13
(stdlib only) for large sparse directed graphs with non-negative integer
edge weights. It reads one case from `/input/<id>.in` (or
`MAKEFUN_INPUT_DIR` when set) and writes one answer per query to
`/output/<id>.out` (or `MAKEFUN_OUTPUT_DIR`). Standard input and output
are not used.

## How it works

- **One Dijkstra per distinct source.** Queries are grouped by source;
  each run stops as soon as every target of that source is settled, and
  repeated `(s, t)` pairs are answered from the same run.
- **Exact integers, never floats.** Distances are Python ints, so answers
  past 2^53 stay exact.
- **Dial's buckets for tiny weights.** When every edge weight is 0, 1 or
  2, a circular-bucket Dial implementation replaces the binary heap
  (O(1) amortised per relaxation). Measured ~1.4x faster than plain
  heapq on 0/1/2-weight graphs at hidden-test scale.
- **Adaptive distance reset.** With few sources a fresh distance list per
  source is cheapest; with many sources one list is reused and only the
  nodes whose distance was set are reset afterwards (O(reach), not O(N),
  per source). Measured ~1.7–1.9x faster than a fresh list per source on
  many-source cases.
- **Fast byte parsing.** The whole input is parsed from bytes with
  C-speed `split`/`map(int, ...)`.

## Verified

- `makefun grade-local`: **4/4** public examples pass
  (ex1-brief, ex2-edges, ex3-single, p1-practice).
- Practice test (`p1-practice.in`, 13,003 nodes / 27,207 edges / 10,000
  queries): median **0.117 s** locally, output byte-identical to the
  kit reference across repeated runs.
- Stress-tested against an independent oracle (per-query Dijkstra) on
  random, chain, fan-out, 0/1/2-tie, many-source, repeated-query,
  parallel-edge, zero-cycle, all-zero and single-node cases — all match.

## Usage

```sh
python3.13 main.py   # reads $MAKEFUN_INPUT_DIR, writes $MAKEFUN_OUTPUT_DIR
```

## License

MIT — see [LICENSE](LICENSE).
