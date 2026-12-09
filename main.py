"""Shortest Path Blitz — exact single-source shortest path solver.

Reads one case from /input/<id>.in (or MAKEFUN_INPUT_DIR when set) and
writes one answer per query to /output/<id>.out (or MAKEFUN_OUTPUT_DIR).

Design:
  * Parse the whole input as bytes -> ints (C-speed split/map).
  * Group queries by source; one Dijkstra per distinct source, stopping
    as soon as every target of that source is settled; repeated (s, t)
    pairs are answered from the same run.
  * Exact integer distances (never float); INF is a plain int.
  * Reset strategy is adaptive: with few sources a fresh dist list per
    source is cheapest (lean inner loop, no bookkeeping); with many
    sources a single dist list is reused and only the nodes whose
    distance was set are recorded in a `touched` list and reset to INF
    afterwards, so cost is O(reach) not O(N) per source.
  * When every edge weight is tiny (max weight <= 2) use Dial's bucket
    algorithm (circular buckets, O(1) amortised per relaxation) instead
    of a binary heap; otherwise classic lazy-deletion heap Dijkstra.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def _heap_fresh(adj, src, targets, dist, answers):
    """Lazy-deletion heap Dijkstra; dist is a fresh [INF]*n list."""
    heap = [(0, src)]
    dist[src] = 0
    remaining = len(targets)
    push = heappush
    pop = heappop
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if u in targets:
            for i in targets.pop(u):
                answers[i] = d
            remaining -= 1
            if remaining == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd, v))


def _heap_touched(adj, src, targets, dist, touched, answers):
    """Lazy-deletion heap Dijkstra; dist reused, touched nodes recorded
    (duplicates allowed; reset sets them back to INF)."""
    heap = [(0, src)]
    dist[src] = 0
    touched.append(src)
    remaining = len(targets)
    push = heappush
    pop = heappop
    while heap:
        d, u = pop(heap)
        if d != dist[u]:
            continue
        if u in targets:
            for i in targets.pop(u):
                answers[i] = d
            remaining -= 1
            if remaining == 0:
                return
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                touched.append(v)
                dist[v] = nd
                push(heap, (nd, v))


def _dial_fresh(adj, src, targets, dist, answers, cmax):
    """Dial's bucket Dijkstra for integer weights in [0, cmax].

    All keys in the queue lie within [d, d + cmax] of the current
    distance d, so cmax + 1 circular buckets suffice.  Lists are used
    as stacks; order inside one distance is irrelevant.
    """
    nbuckets = cmax + 1
    buckets = [[] for _ in range(nbuckets)]
    buckets[0].append(src)
    dist[src] = 0
    remaining = len(targets)
    queued = 1
    d = 0
    while queued:
        b = buckets[d % nbuckets]
        while b:
            u = b.pop()
            queued -= 1
            if dist[u] != d:
                continue
            if u in targets:
                for i in targets.pop(u):
                    answers[i] = d
                remaining -= 1
                if remaining == 0:
                    return
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd % nbuckets].append(v)
                    queued += 1
        d += 1


def _dial_touched(adj, src, targets, dist, touched, answers, cmax):
    nbuckets = cmax + 1
    buckets = [[] for _ in range(nbuckets)]
    buckets[0].append(src)
    dist[src] = 0
    touched.append(src)
    remaining = len(targets)
    queued = 1
    d = 0
    while queued:
        b = buckets[d % nbuckets]
        while b:
            u = b.pop()
            queued -= 1
            if dist[u] != d:
                continue
            if u in targets:
                for i in targets.pop(u):
                    answers[i] = d
                remaining -= 1
                if remaining == 0:
                    return
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    touched.append(v)
                    dist[v] = nd
                    buckets[nd % nbuckets].append(v)
                    queued += 1
        d += 1


def solve():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if in_dir:
        in_name = sorted(os.listdir(in_dir))[0]
        in_path = os.path.join(in_dir, in_name)
    else:
        in_name = sorted(os.listdir("/input"))[0]
        in_path = os.path.join("/input", in_name)
    if in_name.endswith(".in"):
        out_name = in_name[:-3] + ".out"
    else:
        out_name = in_name + ".out"
    if out_dir:
        out_path = os.path.join(out_dir, out_name)
    else:
        out_path = os.path.join("/output", out_name)

    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    n = nums[0]
    m = nums[1]
    q = nums[2]

    adj = [[] for _ in range(n)]
    idx = 3
    maxw = 0
    for _ in range(m):
        u = nums[idx]
        v = nums[idx + 1]
        w = nums[idx + 2]
        idx += 3
        adj[u].append((v, w))
        if w > maxw:
            maxw = w

    answers = [-1] * q
    by_src = {}
    for i in range(q):
        s = nums[idx]
        t = nums[idx + 1]
        idx += 2
        if s == t:
            answers[i] = 0
        else:
            d = by_src.get(s)
            if d is None:
                by_src[s] = {t: [i]}
            else:
                lst = d.get(t)
                if lst is None:
                    d[t] = [i]
                else:
                    lst.append(i)

    use_dial = maxw <= 2
    # Fresh dist lists cost O(N) per source; touched-reset costs
    # O(reach) per source.  Fresh wins while sources * N is small.
    fresh = len(by_src) * n <= 2000000
    if fresh:
        for src, targets in by_src.items():
            dist = [INF] * n
            if use_dial:
                _dial_fresh(adj, src, targets, dist, answers, maxw)
            else:
                _heap_fresh(adj, src, targets, dist, answers)
    else:
        dist = [INF] * n
        touched = []
        for src, targets in by_src.items():
            touched.clear()
            if use_dial:
                _dial_touched(adj, src, targets, dist, touched, answers, maxw)
            else:
                _heap_touched(adj, src, targets, dist, touched, answers)
            for v in touched:
                dist[v] = INF

    with open(out_path, "wb") as f:
        f.write("\n".join(map(str, answers)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    solve()
