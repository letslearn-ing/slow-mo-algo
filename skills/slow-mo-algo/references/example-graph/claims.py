"""Every general statement of the script, checked on many small inputs by brute force."""
import itertools
import json
import random

INF = float("inf")


def true_dist(n, roads):
    d = [INF] * (n + 1)
    d[1] = 0
    for _ in range(n):
        for u, v, w in roads:
            d[v] = min(d[v], d[u] + w)
            d[u] = min(d[u], d[v] + w)
    return d


def decided_values(n, roads):
    """Run the method of the lesson; return the value each village had at the moment it was decided."""
    g = {}
    for u, v, w in roads:
        g[(u, v)] = w
        g[(v, u)] = w
    d = [INF] * (n + 1)
    d[1] = 0
    done, at_decision = set(), {}
    while True:
        cand = [x for x in range(1, n + 1) if x not in done and d[x] < INF]
        if not cand:
            return at_decision
        u = min(cand, key=lambda x: d[x])
        done.add(u)
        at_decision[u] = d[u]
        for v in range(1, n + 1):
            if (u, v) in g and v not in done and d[u] + g[(u, v)] < d[v]:
                d[v] = d[u] + g[(u, v)]


def random_graphs(count, lo, hi, seed):
    r = random.Random(seed)
    for _ in range(count):
        n = r.randint(1, 6)
        pairs = [p for p in itertools.combinations(range(1, n + 1), 2) if r.random() < 0.6]
        yield n, [(a, b, r.randint(lo, hi)) for a, b in pairs]


out = {}

# once a village is picked as the smallest undecided, its value never gets smaller
cases, bad = 0, 0
for n, roads in random_graphs(3000, 1, 9, 1):
    true = true_dist(n, roads)
    for x, val in decided_values(n, roads).items():
        cases += 1
        bad += val != true[x]
out["decided_is_final"] = {"ok": bad == 0, "cases": cases,
                           "says": "挑出来的最小值就是真正最短的米数，之后不会再变小（路长至少 1）"}

# the number of routes grows fast: complete graphs, routes from village 1 to village n (each route enumerated)
counts = []
for n in range(4, 11):
    nodes = list(range(1, n + 1))
    total = 0

    def walk(u, seen):
        global total
        if u == n:
            total += 1
            return
        for v in nodes:
            if v not in seen:
                walk(v, seen | {v})

    walk(1, {1})
    counts.append(total)
out["routes_grow"] = {"ok": counts == sorted(counts) and len(set(counts)) == len(counts), "cases": sum(counts),
                      "says": "每两个村子之间都有路时，4 到 10 个村子从第一个到最后一个的路线条数",
                      "values": counts}
print(json.dumps(out, ensure_ascii=False))
