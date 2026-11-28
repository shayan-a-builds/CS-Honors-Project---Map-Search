"""Creates the 12 dataset files and the README.

Run from the project root:  python3 tools/generate_datasets.py
Always produces the same files (fixed seeds).
"""
import os
import random

from verify_datasets import (
    DATA, INF, SPEC, all_pairs, dead_ends, graph_path, grid_path,
    parse_graph, parse_grid, reachable_open, shortest_route,
)

# Total roads in each Johnson graph (A = simple, B = more roads)
EDGE_TARGET = {"1A": 14, "1B": 18, "2A": 30, "2B": 40, "3A": 45, "3B": 64}
SEED = {"1A": 11, "1B": 12, "2A": 21, "2B": 22, "3A": 31, "3B": 32}


# ---------------------------------------------------------------- A* grids
def make_grid(name):
    s = SPEC[name]
    rows, cols, walls = s["rows"], s["cols"], s["walls"]
    start, goal = (0, 0), (rows - 1, cols - 1)
    if walls == 0:
        return dict(rows=rows, cols=cols, start=start, goal=goal,
                    cells=[[0] * cols for _ in range(rows)])
    rng = random.Random(SEED[name])
    spots = [(r, c) for r in range(rows) for c in range(cols) if (r, c) not in (start, goal)]
    best, best_score = None, None
    for _ in range(30000):
        chosen = set(rng.sample(spots, walls))
        cells = [[1 if (r, c) in chosen else 0 for c in range(cols)] for r in range(rows)]
        g = dict(rows=rows, cols=cols, start=start, goal=goal, cells=cells)
        cost, _ = shortest_route(g)
        if cost is None or reachable_open(g) != rows * cols - walls:
            continue  # no route, or an open square cut off from the rest
        detour = cost - (rows - 1 + cols - 1)
        score = (min(detour, 4), dead_ends(g))  # a little tricky, still easy to trace by hand
        if best_score is None or score > best_score:
            best, best_score = g, score
    return best


def write_grid(name, g):
    path = grid_path(name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [f"{g['rows']} {g['cols']}",
             f"{g['start'][0]} {g['start'][1]}",
             f"{g['goal'][0]} {g['goal'][1]}"]
    lines += [" ".join(str(x) for x in row) for row in g["cells"]]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


# --------------------------------------------------------- Johnson graphs
def make_graph(name):
    v = SPEC[name]["nodes"]
    total = EDGE_TARGET[name]
    neg_count = SPEC[name]["neg"]
    rng = random.Random(SEED[name])
    edges = {}  # (a, b) -> weight

    if neg_count == 0:
        # A: every road has a normal positive cost
        for i in range(v - 1):
            edges[(i, i + 1)] = float(rng.randint(1, 9))
        while len(edges) < total:
            a, b = rng.sample(range(v), 2)
            if (a, b) not in edges:
                edges[(a, b)] = float(rng.randint(1, 9))
    else:
        # B: pick a hidden "height" for every spot. A road that drops down by d can
        # cost between -d and -1 and still never form a loop that pays forever.
        h = [rng.randint(0, 4) for _ in range(v)]

        def normal_cost(a, b):
            base = max(0, h[a] - h[b] + 1) + rng.randint(0, 3)
            return float(base + h[b] - h[a])

        for i in range(v - 1):
            edges[(i, i + 1)] = normal_cost(i, i + 1)
        pool = [(a, b) for a in range(v) for b in range(v)
                if a != b and (a, b) not in edges and h[a] - h[b] >= 1]
        for a, b in rng.sample(pool, neg_count):
            edges[(a, b)] = float(-rng.randint(1, h[a] - h[b]))
        while len(edges) < total:
            a, b = rng.sample(range(v), 2)
            if (a, b) not in edges:
                edges[(a, b)] = normal_cost(a, b)

    ordered = sorted(edges.items())
    return dict(v=v, e=len(ordered), edges=[(a, b, w) for (a, b), w in ordered])


def write_graph(name, g):
    path = graph_path(name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    lines = [f"{g['v']} {g['e']}"] + [f"{a} {b} {w:.1f}" for a, b, w in g["edges"]]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


# ----------------------------------------------------------------- README
def picture(g):
    out = []
    for r in range(g["rows"]):
        row = []
        for c in range(g["cols"]):
            if (r, c) == g["start"]:
                row.append("S")
            elif (r, c) == g["goal"]:
                row.append("G")
            elif g["cells"][r][c] == 1:
                row.append("#")
            else:
                row.append(".")
        out.append(" ".join(row))
    return "\n".join(out)


def fmt(x):
    return f"{x:.1f}"


def astar_entry(name):
    s = SPEC[name]
    g = parse_grid(grid_path(name))
    cost, route = shortest_route(g)
    straight = g["rows"] - 1 + g["cols"] - 1
    size_word = {"1": "small", "2": "medium", "3": "bigger"}[name[0]]
    if s["walls"] == 0:
        purpose = (f"A {size_word} open map with nothing in the way. Because it is so plain, you can "
                   f"follow the route with your finger. Use it to make sure your code runs and finds the obvious route.")
    else:
        if cost > straight:
            wiggle = (f"Walking in a straight line would take {straight} steps, but the blocked squares force "
                      f"the shortest walk to take {cost} steps, so the route has to wiggle around them.")
        else:
            wiggle = (f"The blocked squares do not make the shortest walk any longer ({cost} steps), "
                      f"but they create dead ends that your code must not get stuck in.")
        purpose = (f"The same size as {name[0]}A, but with {s['walls']} blocked squares in the way. "
                   f"{wiggle} Use it to check that your code walks around things in its path.")
    route_text = " -> ".join(f"({r},{c})" for r, c in route)
    return (
        f"### {name}  (file: `astar/grid_{name}.txt`)\n"
        f"- **Squares in total:** {s['nodes']} (this counts the blocked ones too)\n"
        f"- **Map size:** {s['rows']} rows by {s['cols']} columns\n"
        f"- **Blocked squares:** {s['walls']}  (open squares: {s['nodes'] - s['walls']})\n"
        f"- **Start:** row {g['start'][0]}, column {g['start'][1]} (top-left)\n"
        f"- **Goal:** row {g['goal'][0]}, column {g['goal'][1]} (bottom-right)\n"
        f"- **What it is for:** {purpose}\n"
        f"- **Right answer:** the shortest walk is **{cost} steps**. One route that works: {route_text}. "
        f"(Other routes with the same number of steps may exist.)\n\n"
        f"```\n{picture(g)}\n```\n"
        f"S = start, G = goal, # = blocked, . = open\n"
    )


def johnson_entry(name):
    s = SPEC[name]
    g = parse_graph(graph_path(name))
    v = g["v"]
    d = all_pairs(v, g["edges"])
    cheapest = min((d[i][j], i, j) for i in range(v) for j in range(v) if i != j and d[i][j] < INF)
    no_route = sum(1 for i in range(v) for j in range(v) if i != j and d[i][j] == INF)
    size_word = {"1": "small", "2": "medium", "3": "bigger"}[name[0]]
    if s["neg"] == 0:
        purpose = (f"A {size_word} network of {v} spots joined by one-way roads. Every road costs something "
                   f"normal, and none of them pays you back. It is easy to follow by hand. Use it first, to "
                   f"check that your code finds the cheapest trips between spots.")
        neg_line = "0 (none of the roads pay you back)"
    else:
        purpose = (f"The same number of spots as {name[0]}A, but with more roads, and exactly {s['neg']} of the "
                   f"roads pay you back (they show as a minus number, like -2.0). Use it to check that your "
                   f"code still works when some roads pay you back. No group of roads loops around and keeps "
                   f"paying you forever, so a right answer always exists.")
        neg_line = f"{s['neg']} (these show as minus numbers in the file)"
    if no_route == 0:
        no_route_line = "**None.** Every spot can reach every other spot."
    else:
        no_route_line = (f"**{no_route}** (your table should show INF for these, "
                         f"because the roads only go one way)")
    return (
        f"### {name}  (file: `johnson/graph_{name}.txt`)\n"
        f"- **Spots:** {v} (numbered 0 to {v - 1})\n"
        f"- **Network size:** {v} spots and {g['e']} one-way roads\n"
        f"- **Roads that pay you back:** {neg_line}\n"
        f"- **What it is for:** {purpose}\n"
        f"- **Right answers to check against:**\n"
        f"  - Cheapest trip from spot 0 to spot {v - 1}: **{fmt(d[0][v - 1])}**\n"
        f"  - Cheapest trip anywhere in the network: **{fmt(cheapest[0])}** (from spot {cheapest[1]} to spot {cheapest[2]})\n"
        f"  - Pairs of spots with no route at all: {no_route_line}\n"
    )


README_TOP = """# Test Maps and Road Networks

This folder holds the test files for our two route-finding programs.
There are 6 maps for the **A\\*** program and 6 road networks for the **Johnson's** program.
Each one comes in a few sizes. Sizes 1, 2 and 3 get bigger each time.
The **A** version is plain and easy to follow. The **B** version is a bit trickier.

```
datasets/
  astar/     grid_1A.txt ... grid_3B.txt       (maps)
  johnson/   graph_1A.txt ... graph_3B.txt     (road networks)
  README.md  (this file)
```

## How to read the map files (A*)

Each map file looks like this:

```
5 5          <- how many rows, then how many columns
0 0          <- where you start (row, column)
4 4          <- where you want to end (row, column)
0 0 0 1 0    <- the map itself, one line per row
...
```

- `0` is an open square you can step on.
- `1` is a blocked square. You cannot step on it.
- You can move up, down, left or right. Each step costs 1.
- Counting starts at 0, so row 0, column 0 is the top-left square.

## How to read the road network files (Johnson's)

Each road network file looks like this:

```
4 5          <- how many spots, then how many roads
0 1 4.0      <- a road from spot 0 to spot 1 that costs 4.0
2 1 -2.0     <- a road from spot 2 to spot 1 that pays you back 2.0
...
```

- Roads are **one-way**. A road from spot 0 to spot 1 does not let you drive back.
- A normal number is what the road costs you.
- A minus number means the road pays you back, so your total goes down.
- Spots are numbered starting at 0.

---

## A* Algorithm Datasets

"""

README_MID = """
---

## Johnson's Algorithm Datasets

"""

README_BOTTOM = """
---

## Good to know

- The "right answers" above were worked out by a separate checking program, not by our own route-finding programs, so you can trust them as a second opinion.
- These files were made by a small script, so they can always be recreated exactly the same way.
"""


def write_readme():
    names = list(SPEC)
    parts = [README_TOP]
    parts += [astar_entry(n) + "\n" for n in names]
    parts.append(README_MID)
    parts += [johnson_entry(n) + "\n" for n in names]
    parts.append(README_BOTTOM)
    with open(os.path.join(DATA, "README.md"), "w") as f:
        f.write("".join(parts))


def main():
    for name in SPEC:
        write_grid(name, make_grid(name))
        write_graph(name, make_graph(name))
    write_readme()
    print("Wrote 6 maps, 6 road networks and README.md")


if __name__ == "__main__":
    main()
