"""Independent checks for the A* and Johnson's datasets.

Run from the project root:  python3 tools/verify_datasets.py
Does not use any of the teammates' algorithm code.
"""
import os
import sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "datasets")
INF = float("inf")

# name -> expected facts
SPEC = {
    "1A": dict(rows=2, cols=5, walls=0, nodes=10, neg=0),
    "1B": dict(rows=2, cols=5, walls=3, nodes=10, neg=3),
    "2A": dict(rows=4, cols=5, walls=0, nodes=20, neg=0),
    "2B": dict(rows=4, cols=5, walls=8, nodes=20, neg=8),
    "3A": dict(rows=5, cols=6, walls=0, nodes=30, neg=0),
    "3B": dict(rows=5, cols=6, walls=14, nodes=30, neg=14),
}


def grid_path(name):
    return os.path.join(DATA, "astar", f"grid_{name}.txt")


def graph_path(name):
    return os.path.join(DATA, "johnson", f"graph_{name}.txt")


def parse_grid(path):
    with open(path) as f:
        lines = [ln.split() for ln in f.read().strip().splitlines()]
    rows, cols = int(lines[0][0]), int(lines[0][1])
    start = (int(lines[1][0]), int(lines[1][1]))
    goal = (int(lines[2][0]), int(lines[2][1]))
    cells = [[int(x) for x in ln] for ln in lines[3:]]
    return dict(rows=rows, cols=cols, start=start, goal=goal, cells=cells)


def parse_graph(path):
    with open(path) as f:
        lines = [ln.split() for ln in f.read().strip().splitlines()]
    v, e = int(lines[0][0]), int(lines[0][1])
    edges = [(int(a), int(b), float(w)) for a, b, w in lines[1:]]
    return dict(v=v, e=e, edges=edges)


def shortest_route(g):
    """Fewest steps from start to goal moving up/down/left/right. (cost, route) or (None, None)."""
    rows, cols, cells = g["rows"], g["cols"], g["cells"]
    start, goal = g["start"], g["goal"]
    prev = {start: None}
    q = deque([start])
    while q:
        r, c = q.popleft()
        if (r, c) == goal:
            route = []
            cur = goal
            while cur is not None:
                route.append(cur)
                cur = prev[cur]
            route.reverse()
            return len(route) - 1, route
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and cells[nr][nc] == 0 and (nr, nc) not in prev:
                prev[(nr, nc)] = (r, c)
                q.append((nr, nc))
    return None, None


def reachable_open(g):
    """Number of open squares you can walk to from the start."""
    rows, cols, cells = g["rows"], g["cols"], g["cells"]
    seen = {g["start"]}
    q = deque([g["start"]])
    while q:
        r, c = q.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and cells[nr][nc] == 0 and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append((nr, nc))
    return len(seen)


def dead_ends(g):
    """Open squares (not start/goal) with exactly one open neighbour."""
    rows, cols, cells = g["rows"], g["cols"], g["cells"]
    count = 0
    for r in range(rows):
        for c in range(cols):
            if cells[r][c] != 0 or (r, c) in (g["start"], g["goal"]):
                continue
            n = 0
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and cells[nr][nc] == 0:
                    n += 1
            if n == 1:
                count += 1
    return count


def has_negative_cycle(v, edges):
    """Bellman-Ford from a virtual source joined to every node."""
    dist = [0.0] * v
    for _ in range(v):
        changed = False
        for a, b, w in edges:
            if dist[a] + w < dist[b] - 1e-12:
                dist[b] = dist[a] + w
                changed = True
        if not changed:
            return False
    return True


def all_pairs(v, edges):
    """Floyd-Warshall reference matrix (INF where no route)."""
    d = [[INF] * v for _ in range(v)]
    for i in range(v):
        d[i][i] = 0.0
    for a, b, w in edges:
        if w < d[a][b]:
            d[a][b] = w
    for k in range(v):
        for i in range(v):
            if d[i][k] == INF:
                continue
            for j in range(v):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


def main():
    failures = []

    def check(label, ok):
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
        if not ok:
            failures.append(label)

    for name, s in SPEC.items():
        print(f"A* grid {name}")
        g = parse_grid(grid_path(name))
        cells = g["cells"]
        check("header size matches spec", (g["rows"], g["cols"]) == (s["rows"], s["cols"]))
        check("matrix has right number of rows/cols",
              len(cells) == g["rows"] and all(len(r) == g["cols"] for r in cells))
        check("only 0s and 1s", all(x in (0, 1) for r in cells for x in r))
        walls = sum(x for r in cells for x in r)
        check(f"wall count = {s['walls']} (found {walls})", walls == s["walls"])
        check("total cells = nodes", g["rows"] * g["cols"] == s["nodes"])
        check("start is (0,0), goal is opposite corner",
              g["start"] == (0, 0) and g["goal"] == (g["rows"] - 1, g["cols"] - 1))
        check("start and goal are open",
              cells[g["start"][0]][g["start"][1]] == 0 and cells[g["goal"][0]][g["goal"][1]] == 0)
        cost, _ = shortest_route(g)
        check(f"a route exists (cost {cost})", cost is not None)
        check("every open square can be reached from the start",
              reachable_open(g) == s["nodes"] - s["walls"])

        print(f"Johnson graph {name}")
        gr = parse_graph(graph_path(name))
        edges = gr["edges"]
        check(f"V = {s['nodes']}", gr["v"] == s["nodes"])
        check("E matches number of edge lines", gr["e"] == len(edges))
        check("node numbers in range", all(0 <= a < gr["v"] and 0 <= b < gr["v"] for a, b, _ in edges))
        check("no self-loops or repeated edges",
              all(a != b for a, b, _ in edges) and len({(a, b) for a, b, _ in edges}) == len(edges))
        neg = sum(1 for _, _, w in edges if w < 0)
        check(f"negative edges = {s['neg']} (found {neg})", neg == s["neg"])
        check("no negative cycle", not has_negative_cycle(gr["v"], edges))
        d = all_pairs(gr["v"], edges)
        check("node 0 can reach every node", all(d[0][j] < INF for j in range(gr["v"])))
        print()

    if failures:
        print(f"{len(failures)} check(s) FAILED")
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
