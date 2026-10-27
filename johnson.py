"""Johnson's Algorithm (Module 1A) with a Floyd-Warshall baseline for 1D.

Input file format (from the project documents):
    line 1:  V E
    next E lines:  source target weight
Output follows "Output Format Examples.docx".
"""
import heapq
import math
import os
import sys
import time

INF = math.inf


class NegativeCycleError(Exception):
    pass


def load_graph(path):
    """Read 'V E' on the first line, then E lines of 'u v w'."""
    with open(path) as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    n, m = (int(x) for x in lines[0].split())
    edges = []
    for ln in lines[1:1 + m]:
        u, v, w = ln.replace(",", " ").split()
        edges.append((int(u), int(v), float(w)))
    return n, edges


def bellman_ford(n, edges):
    """Add temp node S (index n) with 0 weight edges to all nodes.
    Return h[0..n-1]. Raise NegativeCycleError if a negative cycle exists."""
    s = n
    all_edges = edges + [(s, v, 0.0) for v in range(n)]
    h = [INF] * (n + 1)
    h[s] = 0.0
    for _ in range(n):
        changed = False
        for u, v, w in all_edges:
            if h[u] != INF and h[u] + w < h[v]:
                h[v] = h[u] + w
                changed = True
        if not changed:
            break
    for u, v, w in all_edges:
        if h[u] != INF and h[u] + w < h[v]:
            raise NegativeCycleError("Negative Cycle Detected")
    return h[:n]


def dijkstra(n, adj, src):
    dist = [INF] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return dist


def johnson_timed(n, edges):
    """Return (matrix, h, bellman_ford_seconds, dijkstra_seconds)."""
    t0 = time.perf_counter()
    h = bellman_ford(n, edges)
    t1 = time.perf_counter()
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        w2 = w + h[u] - h[v]
        assert w2 >= -1e-9, "reweighting failed"
        adj[u].append((v, max(w2, 0)))
    matrix = []
    for u in range(n):
        d = dijkstra(n, adj, u)
        matrix.append([INF if d[v] == INF else d[v] - h[u] + h[v]
                       for v in range(n)])
    t2 = time.perf_counter()
    return matrix, h, t1 - t0, t2 - t1


def johnson(n, edges):
    """Simple API for other code: returns just the N x N matrix."""
    return johnson_timed(n, edges)[0]


def floyd_warshall(n, edges):
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
    for k in range(n):
        dk = d[k]
        for i in range(n):
            dik = d[i][k]
            if dik == INF:
                continue
            di = d[i]
            for j in range(n):
                if dik + dk[j] < di[j]:
                    di[j] = dik + dk[j]
    return d


def print_report(path):
    """Print the full report in the required output format."""
    n, edges = load_graph(path)
    print("=== Johnson's Algorithm (All-Pairs Shortest Path) ===\n")
    print("Input Dataset   : " + os.path.basename(path) + "\n")
    print("Graph Scale     : Vertices V = " + str(n) +
          ", Directed Edges E = " + str(len(edges)) + "\n")
    print("--- Phase 1: Bellman-Ford & Potential Computation ---\n")
    print("Adding temporary source node (s = " + str(n) +
          ") connected to all " + str(n) + " vertices...\n")
    print("Running Bellman-Ford from node " + str(n) + "...\n")
    try:
        matrix, h, t_bf, t_dj = johnson_timed(n, edges)
    except NegativeCycleError:
        print("Negative Cycle Status : DETECTED")
        print("Error: Negative Cycle Detected. Shortest paths are undefined.")
        sys.exit(1)
    print("Negative Cycle Status : NONE DETECTED\n")
    print("Computed Vertex Potentials h(v):\n")
    for start in range(0, n, 4):
        cells = []
        for i in range(start, min(start + 4, n)):
            cells.append(f"{'h[' + str(i) + ']':<5}={h[i]:5.1f}")
        print("  " + "    ".join(cells))
    print("\nReweighting Edges: w'(u,v) = w(u,v) + h(u) - h(v) >= 0 "
          "[COMPLETE]\n")
    print("--- Phase 2: Dijkstra Runs (" + str(n) + " Iterations) ---\n")
    print("Running Dijkstra for Source Vertices 0 through " + str(n - 1) +
          "... Done.\n")
    print("=== Final Distance Matrix (" + str(n) + " x " + str(n) +
          " All-Pairs Shortest Paths) ===\n")
    print("   Src |" + "".join(f"{j:5d}" for j in range(n)))
    print("  -----+" + "-" * (5 * n))
    for i in range(n):
        row = "".join(f"{'INF':>5}" if x == INF else f"{x:5.1f}"
                      for x in matrix[i])
        print(f"{i:6d} |" + row)
    print("\n=== Execution Metrics ===\n")
    print(f"Bellman-Ford Phase Time : {t_bf * 1000:.3f} ms")
    print(f"Dijkstra Phase Time     : {t_dj * 1000:.3f} ms "
          f"({n} total runs)")
    print(f"Total Execution Time    : {(t_bf + t_dj) * 1000:.3f} ms")


def run_tests():
    base = [(0, 1, -2), (1, 2, -1), (2, 0, 4), (0, 3, 3), (2, 3, 1)]
    expected = [[0, -2, -3, -2], [3, 0, -1, 0], [4, 2, 0, 1],
                [INF, INF, INF, 0]]
    got = johnson(4, base)
    assert got == expected, "Test 1 failed"
    assert got == floyd_warshall(4, base), "Johnson != Floyd-Warshall"
    print("Test 1 PASSED (matches expected matrix and Floyd-Warshall)")
    try:
        johnson(4, base + [(2, 1, -2)])
    except NegativeCycleError as e:
        print("Test 2 PASSED (" + str(e) + ")")
        return
    raise AssertionError("Test 2 failed: no error raised")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print_report(sys.argv[1])
    else:
        run_tests()