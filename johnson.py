"""Johnson's Algorithm (Module 1A) with a Floyd-Warshall baseline for 1D."""
import heapq
import math
import sys

INF = math.inf


class NegativeCycleError(Exception):
    pass


def load_graph(path):
    """Read the shared format. Sections start with a header line containing
    'node' or 'edge'. Node rows: id, x, y. Edge rows: source, target, weight.
    Johnson's ignores x and y, but we still read them."""
    nodes, edges, section = {}, [], None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            low = line.lower()
            if low.startswith("node"):
                section = "n"
                continue
            if low.startswith("edge"):
                section = "e"
                continue
            parts = [p.strip() for p in line.replace(",", " ").split()]
            if section == "n":
                nodes[int(parts[0])] = (float(parts[1]), float(parts[2]))
            elif section == "e":
                edges.append((int(parts[0]), int(parts[1]), float(parts[2])))
    return len(nodes), edges


def bellman_ford(n, edges):
    """Add temp node S (index n) with 0 weight edges to all nodes.
    Return h[0..n-1]. Raise NegativeCycleError if a negative cycle exists."""
    s = n
    all_edges = edges + [(s, v, 0) for v in range(n)]
    h = [INF] * (n + 1)
    h[s] = 0
    for _ in range(n):  # V - 1 passes where V = n + 1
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


def johnson(n, edges):
    h = bellman_ford(n, edges)  # raises on negative cycle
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
    return matrix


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


def _fmt(x):
    return "inf" if x == INF else str(int(x)) if x == int(x) else str(x)


def print_matrix(m):
    for row in m:
        print("[" + ", ".join(_fmt(x) for x in row) + "]")


def run_tests():
    base = [(0, 1, -2), (1, 2, -1), (2, 0, 4), (0, 3, 3), (2, 3, 1)]
    expected = [[0, -2, -3, -2], [3, 0, -1, 0], [4, 2, 0, 1],
                [INF, INF, INF, 0]]
    got = johnson(4, base)
    print("Test 1 matrix:")
    print_matrix(got)
    assert got == expected, "Test 1 failed"
    assert got == floyd_warshall(4, base), "Johnson != Floyd-Warshall"
    print("Test 1 PASSED\n")

    try:
        johnson(4, base + [(2, 1, -2)])
    except NegativeCycleError as e:
        print("Test 2: " + str(e))
        print("Test 2 PASSED")
        return
    raise AssertionError("Test 2 failed: no error raised")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        try:
            n, edges = load_graph(sys.argv[1])
            print_matrix(johnson(n, edges))
        except NegativeCycleError as e:
            print("Error: " + str(e))
            sys.exit(1)
    else:
        run_tests()
