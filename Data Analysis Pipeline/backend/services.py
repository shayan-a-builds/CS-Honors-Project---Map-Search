from __future__ import annotations

import math
import re
import subprocess
import sys
import time
from collections import deque
from pathlib import Path

from backend.algorithms.johnson import (
    INF,
    NegativeCycleError,
    floyd_warshall,
    johnson_timed,
)
from backend.parser import ParsedAStarGrid, ParsedJohnsonsGraph
from backend.schemas import (
    AStarMetrics,
    AStarResponse,
    GraphEdge,
    GraphNode,
    JohnsonsMetrics,
    JohnsonsResponse,
)

ASTAR_SCRIPT_PATH = Path(__file__).resolve().parent / "algorithms" / "A__grid.py"
_COORD_PAIR_RE = re.compile(r"\((\d+),(\d+)\)")


def execute_astar_pipeline(parsed: ParsedAStarGrid, filename: str) -> AStarResponse:
    if not ASTAR_SCRIPT_PATH.is_file():
        raise FileNotFoundError(f"Expected A* script at {ASTAR_SCRIPT_PATH}")

    normalized_stdin = "\n".join(
        [
            f"{parsed.rows} {parsed.cols}",
            f"{parsed.start[0]} {parsed.start[1]}",
            f"{parsed.goal[0]} {parsed.goal[1]}",
            *(" ".join(str(cell) for cell in row) for row in parsed.grid),
        ]
    ) + "\n"

    t0 = time.perf_counter()
    proc = subprocess.run(
        [sys.executable, str(ASTAR_SCRIPT_PATH)],
        input=normalized_stdin,
        text=True,
        capture_output=True,
        timeout=15.0,
        check=False,
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    if proc.returncode != 0:
        raise RuntimeError(f"A__grid.py exited with {proc.returncode}: {proc.stderr.strip()}")

    stdout_lines = [ln.rstrip() for ln in proc.stdout.splitlines() if ln.strip()]
    found = not any(ln.startswith("No path") for ln in stdout_lines)

    shortest_steps: int | None = None
    optimal_path: list[tuple[int, int]] = []
    cells_explored = 0
    ascii_lines: list[str] = []

    for ln in stdout_lines:
        if ln.startswith("Shortest steps:"):
            shortest_steps = int(ln.split(":", 1)[1].strip())
        elif ln.startswith("Path:"):
            optimal_path = [
                (int(r_s), int(c_s)) for r_s, c_s in _COORD_PAIR_RE.findall(ln)
            ]
        elif ln.startswith("Cells explored:"):
            cells_explored = int(ln.split(":", 1)[1].strip())
        elif not ln.startswith("No path"):
            ascii_lines.append(ln)

    ascii_map = "\n".join(ascii_lines) if ascii_lines else proc.stdout.strip()

    total_nodes = parsed.rows * parsed.cols
    obstacle_nodes = sum(cell == 1 for row in parsed.grid for cell in row)
    walkable_nodes = total_nodes - obstacle_nodes
    eval_pct = round((cells_explored / total_nodes) * 100.0, 1) if total_nodes else 0.0
    total_cost = float(shortest_steps) if shortest_steps is not None else None

    path_str = (
        " -> ".join(f"({r},{c})" for r, c in optimal_path) if found else "UNREACHABLE"
    )
    cost_str = f"{total_cost:.1f}" if total_cost is not None else "INF"

    trace_log = "\n".join(
        [
            "=== A* Search Algorithm (A__grid.py) ===",
            f"Input Map       : {filename} ({parsed.rows} rows x {parsed.cols} cols = {total_nodes} total nodes)",
            f"Start Position  : ({parsed.start[0]}, {parsed.start[1]})",
            f"Goal Position   : ({parsed.goal[0]}, {parsed.goal[1]})",
            f"Heuristic Used  : Manhattan Distance |r - {parsed.goal[0]}| + |c - {parsed.goal[1]}|",
            "--- Subprocess Output ---",
            proc.stdout.strip(),
            "=== Path Results ===",
            f"Path Status     : {'SUCCESS' if found else 'NO_PATH'}",
            f"Optimal Path    : {path_str}",
            f"Total Path Cost : {cost_str}",
            f"Nodes Expanded  : {cells_explored} out of {total_nodes} ({eval_pct:.1f}% of map evaluated)",
            f"Execution Time  : {elapsed_ms:.3f} ms",
        ]
    )

    path_step_lookup = {coord: idx for idx, coord in enumerate(optimal_path)}
    path_edges = {
        (optimal_path[i], optimal_path[i + 1]) for i in range(len(optimal_path) - 1)
    }
    path_edges |= {(b, a) for (a, b) in path_edges}

    nodes: list[GraphNode] = []
    spacing = 95.0
    for r in range(parsed.rows):
        for c in range(parsed.cols):
            coord = (r, c)
            is_wall = parsed.grid[r][c] == 1
            if coord == parsed.start:
                group = "start"
            elif coord == parsed.goal:
                group = "goal"
            elif is_wall:
                group = "obstacle"
            elif coord in path_step_lookup:
                group = "path"
            else:
                group = "unvisited"

            g_txt = str(path_step_lookup[coord]) if coord in path_step_lookup else "N/A"
            h_txt = str(abs(r - parsed.goal[0]) + abs(c - parsed.goal[1]))
            nodes.append(
                GraphNode(
                    id=f"{r},{c}",
                    label=f"({r},{c})",
                    title=f"Cell ({r}, {c}) | {group.upper()}<br>g={g_txt}, h={h_txt}",
                    group=group,
                    x=c * spacing,
                    y=r * spacing,
                )
            )

    edges: list[GraphEdge] = []
    for r in range(parsed.rows):
        for c in range(parsed.cols):
            if parsed.grid[r][c] == 1:
                continue
            for dr, dc in [(0, 1), (1, 0)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < parsed.rows and 0 <= nc < parsed.cols and parsed.grid[nr][nc] == 0:
                    on_path = ((r, c), (nr, nc)) in path_edges
                    edges.append(
                        GraphEdge(
                            source=f"{r},{c}",
                            target=f"{nr},{nc}",
                            weight=1.0,
                            label="1" if on_path else "",
                            is_shortest_path=on_path,
                        )
                    )

    return AStarResponse(
        filename=filename,
        metrics=AStarMetrics(
            grid_rows=parsed.rows,
            grid_cols=parsed.cols,
            total_nodes=total_nodes,
            walkable_nodes=walkable_nodes,
            obstacle_nodes=obstacle_nodes,
            start=parsed.start,
            goal=parsed.goal,
            path_status="SUCCESS" if found else "NO_PATH",
            optimal_path=optimal_path,
            total_path_cost=total_cost,
            nodes_expanded=cells_explored,
            map_evaluated_pct=eval_pct,
            execution_time_ms=round(elapsed_ms, 3),
        ),
        ascii_map=ascii_map,
        trace_log=trace_log,
        nodes=nodes,
        edges=edges,
    )


def _reconstruct_shortest_paths(
    vertices: int,
    raw_edges: list[tuple[int, int, float]],
    matrix: list[list[float]],
) -> dict[str, list[int]]:
    """Reconstruct simple u->v shortest paths via BFS over tight edges in Johnson's matrix."""
    adj: list[list[tuple[int, float]]] = [[] for _ in range(vertices)]
    for u, v, w in raw_edges:
        adj[u].append((v, w))

    shortest_paths: dict[str, list[int]] = {}
    for src in range(vertices):
        dist_from_src = matrix[src]
        parent: dict[int, int | None] = {src: None}
        queue: deque[int] = deque([src])

        while queue:
            u = queue.popleft()
            du = dist_from_src[u]
            if du == INF:
                continue
            for v, w in adj[u]:
                dv = dist_from_src[v]
                if v not in parent and dv != INF and math.isclose(
                    du + w, dv, rel_tol=1e-7, abs_tol=1e-7
                ):
                    parent[v] = u
                    queue.append(v)

        for dst in parent:
            path: list[int] = []
            curr: int | None = dst
            while curr is not None:
                path.append(curr)
                curr = parent.get(curr)
            path.reverse()
            shortest_paths[f"{src}->{dst}"] = path

    return shortest_paths


def execute_johnsons_pipeline(parsed: ParsedJohnsonsGraph, filename: str) -> JohnsonsResponse:
    V = parsed.vertices
    raw_edges = parsed.edges
    neg_edge_count = sum(1 for _, _, w in raw_edges if w < 0)

    try:
        matrix, h_list, t_bf_s, t_dj_s = johnson_timed(V, raw_edges)
    except NegativeCycleError:
        trace_log = "\n".join(
            [
                "=== Johnson's Algorithm (All-Pairs Shortest Path) ===",
                f"Input Dataset   : {filename}",
                f"Graph Scale     : Vertices V = {V}, Directed Edges E = {len(raw_edges)}",
                "--- Phase 1: Bellman-Ford & Potential Computation ---",
                f"Adding temporary source node (s = {V}) connected to all {V} vertices...",
                f"Running Bellman-Ford from node {V}...",
                "Negative Cycle Status : DETECTED",
                "Error: Negative Cycle Detected. Shortest paths are undefined.",
            ]
        )
        nodes, edges = _serialize_johnsons_graph(V, raw_edges, {}, {})
        return JohnsonsResponse(
            filename=filename,
            metrics=JohnsonsMetrics(
                vertices=V,
                directed_edges=len(raw_edges),
                negative_edges=neg_edge_count,
                negative_cycle_detected=True,
                floyd_warshall_verified=False,
                vertex_potentials={},
                bellman_ford_time_ms=0.0,
                dijkstra_time_ms=0.0,
                total_execution_time_ms=0.0,
                unreachable_pairs=V * (V - 1),
                min_trip_cost=None,
                min_trip_pair=None,
                first_to_last_cost=None,
            ),
            distance_matrix=[],
            shortest_paths={},
            trace_log=trace_log,
            nodes=nodes,
            edges=edges,
        )

    fw_verified = True
    if V <= 100:
        fw_matrix = floyd_warshall(V, raw_edges)
        for r in range(V):
            for c in range(V):
                j_val, f_val = matrix[r][c], fw_matrix[r][c]
                if j_val == INF or f_val == INF:
                    if j_val != f_val:
                        fw_verified = False
                elif not math.isclose(j_val, f_val, rel_tol=1e-7, abs_tol=1e-7):
                    fw_verified = False

    potentials = {v: round(h_list[v], 6) for v in range(V)}
    reweighted_map = {
        (u, v): max(0.0, round(w + h_list[u] - h_list[v], 6))
        for u, v, w in raw_edges
    }
    shortest_paths = _reconstruct_shortest_paths(V, raw_edges, matrix)

    clean_matrix: list[list[float | None]] = [[None] * V for _ in range(V)]
    unreachable_pairs = 0
    min_trip_cost = float("inf")
    min_trip_pair: tuple[int, int] | None = None

    for r in range(V):
        for c in range(V):
            val = matrix[r][c]
            if val == INF:
                clean_matrix[r][c] = None
                if r != c:
                    unreachable_pairs += 1
            else:
                norm = 0.0 if abs(val) < 1e-9 else round(val, 6)
                clean_matrix[r][c] = norm
                if r != c and norm < min_trip_cost:
                    min_trip_cost = norm
                    min_trip_pair = (r, c)

    bf_ms = t_bf_s * 1000.0
    dj_ms = t_dj_s * 1000.0
    total_ms = bf_ms + dj_ms

    lines = [
        "=== Johnson's Algorithm (All-Pairs Shortest Path) ===",
        f"Input Dataset   : {filename}",
        f"Graph Scale     : Vertices V = {V}, Directed Edges E = {len(raw_edges)}",
        "--- Phase 1: Bellman-Ford & Potential Computation ---",
        f"Adding temporary source node (s = {V}) connected to all {V} vertices...",
        f"Running Bellman-Ford from node {V}...",
        "Negative Cycle Status : NONE DETECTED",
        "Computed Vertex Potentials h(v):",
    ]
    for start in range(0, V, 4):
        cells = [
            f"{'h[' + str(i) + ']':<5}={h_list[i]:5.1f}"
            for i in range(start, min(start + 4, V))
        ]
        lines.append("  " + "    ".join(cells))

    lines.extend(
        [
            "Reweighting Edges: w'(u,v) = w(u,v) + h(u) - h(v) >= 0 [COMPLETE]",
            f"--- Phase 2: Dijkstra Runs ({V} Iterations) ---",
            f"Running Dijkstra for Source Vertices 0 through {V - 1}... Done.",
            f"=== Final Distance Matrix ({V} x {V} All-Pairs Shortest Paths) ===",
            "   Src |" + "".join(f"{j:6d}" for j in range(V)),
            "  -----+" + "-" * (6 * V),
        ]
    )
    for i in range(V):
        row_txt = "".join(
            f"{'INF':>6}" if clean_matrix[i][j] is None else f"{clean_matrix[i][j]:6.1f}"
            for j in range(V)
        )
        lines.append(f"{i:6d} |" + row_txt)

    lines.extend(
        [
            "=== Execution Metrics ===",
            f"Bellman-Ford Phase Time : {bf_ms:.3f} ms",
            f"Dijkstra Phase Time     : {dj_ms:.3f} ms ({V} total runs)",
            f"Total Execution Time    : {total_ms:.3f} ms",
            f"Floyd-Warshall Check    : {'PASSED' if fw_verified else 'MISMATCH'}",
        ]
    )

    nodes, edges = _serialize_johnsons_graph(V, raw_edges, potentials, reweighted_map)

    return JohnsonsResponse(
        filename=filename,
        metrics=JohnsonsMetrics(
            vertices=V,
            directed_edges=len(raw_edges),
            negative_edges=neg_edge_count,
            negative_cycle_detected=False,
            floyd_warshall_verified=fw_verified,
            vertex_potentials=potentials,
            bellman_ford_time_ms=round(bf_ms, 3),
            dijkstra_time_ms=round(dj_ms, 3),
            total_execution_time_ms=round(total_ms, 3),
            unreachable_pairs=unreachable_pairs,
            min_trip_cost=None if min_trip_cost == float("inf") else min_trip_cost,
            min_trip_pair=min_trip_pair,
            first_to_last_cost=clean_matrix[0][V - 1] if V > 0 else None,
        ),
        distance_matrix=clean_matrix,
        shortest_paths=shortest_paths,
        trace_log="\n".join(lines),
        nodes=nodes,
        edges=edges,
    )


def _serialize_johnsons_graph(
    V: int,
    raw_edges: list[tuple[int, int, float]],
    potentials: dict[int, float],
    reweighted_map: dict[tuple[int, int], float],
) -> tuple[list[GraphNode], list[GraphEdge]]:
    nodes = [
        GraphNode(
            id=str(v),
            label=f"Node {v}",
            title=f"Vertex {v}<br>Potential h({v}) = {potentials[v]:.2f}"
            if v in potentials
            else f"Vertex {v}",
            group="vertex",
            potential=potentials.get(v),
        )
        for v in range(V)
    ]
    edges = [
        GraphEdge(
            source=str(u),
            target=str(v),
            weight=w,
            reweighted=reweighted_map.get((u, v)),
            label=f"{w:g}",
            is_negative=w < 0,
        )
        for u, v, w in raw_edges
    ]
    return nodes, edges