"""Every value the walkthrough draws, computed here (not from memory)."""
import json

NAMES = "ABCDE"
ROADS = [("A", "B", 4), ("A", "C", 1), ("A", "D", 6), ("B", "C", 2), ("B", "D", 1), ("C", "D", 7), ("D", "E", 3)]
adj = {x: {} for x in NAMES}
for u, v, w in ROADS:
    adj[u][v] = w
    adj[v][u] = w

# problem: every route from A to E, and its length
routes = []


def dfs(u, seen, path, length):
    if u == "E":
        routes.append(("-".join(path), length))
        return
    for v in sorted(adj[u]):
        if v not in seen:
            dfs(v, seen | {v}, path + [v], length + adj[u][v])


dfs("A", {"A"}, ["A"], 0)
order = ["A-D-E", "A-B-D-E", "A-C-D-E", "A-C-B-D-E", "A-B-C-D-E"]  # the order the lesson computes them
assert sorted(order) == sorted(r for r, _ in routes)
length = dict(routes)
out = {"routes": {"routes": {r: length[r] for r in order}}}

# derive: Dijkstra, one snapshot after each round's updates
INF = "∞"
dist = {x: None for x in NAMES}
dist["A"] = 0
done = set()
snap = {"init": None, "r1": None, "r2": None, "r3": None, "r4": None}
out["init"] = {"dist": [0, INF, INF, INF, INF]}
rounds = []
while True:
    cand = [x for x in NAMES if x not in done and dist[x] is not None]
    if not cand:
        break
    u = min(cand, key=lambda x: dist[x])
    done.add(u)
    for v, w in sorted(adj[u].items()):
        if v not in done and (dist[v] is None or dist[u] + w < dist[v]):
            dist[v] = dist[u] + w
    rounds.append((u, [INF if dist[x] is None else dist[x] for x in NAMES]))
assert [u for u, _ in rounds] == ["A", "C", "B", "D", "E"]
for k in range(4):
    out["r%d" % (k + 1)] = {"dist": rounds[k][1]}
out["final"] = {"dist": rounds[-1][1]}
# mistake: the route with the fewest roads
fewest = min(routes, key=lambda r: r[0].count("-"))
out["fewest"] = {"bad": {"几条路": fewest[0].count("-"), "米数": fewest[1], "最近": rounds[-1][1][4]}}
print(json.dumps(out, ensure_ascii=False))
