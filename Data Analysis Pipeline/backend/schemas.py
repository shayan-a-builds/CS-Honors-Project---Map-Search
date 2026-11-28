from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel


class GraphNode(BaseModel):
    id: str
    label: str
    title: str
    group: Literal["start", "goal", "path", "expanded", "unvisited", "obstacle", "vertex"]
    x: Optional[float] = None
    y: Optional[float] = None
    potential: Optional[float] = None


class GraphEdge(BaseModel):
    source: str
    target: str
    weight: float = 1.0
    reweighted: Optional[float] = None
    label: str = ""
    is_shortest_path: bool = False
    is_negative: bool = False


class AStarMetrics(BaseModel):
    grid_rows: int
    grid_cols: int
    total_nodes: int
    walkable_nodes: int
    obstacle_nodes: int
    start: tuple[int, int]
    goal: tuple[int, int]
    path_status: Literal["SUCCESS", "NO_PATH"]
    optimal_path: list[tuple[int, int]]
    total_path_cost: Optional[float]
    nodes_expanded: int
    map_evaluated_pct: float
    execution_time_ms: float


class AStarResponse(BaseModel):
    algorithm: Literal["astar"] = "astar"
    filename: str
    metrics: AStarMetrics
    ascii_map: str
    trace_log: str
    nodes: list[GraphNode]
    edges: list[GraphEdge]


class JohnsonsMetrics(BaseModel):
    vertices: int
    directed_edges: int
    negative_edges: int
    negative_cycle_detected: bool
    floyd_warshall_verified: bool
    vertex_potentials: dict[int, float]
    bellman_ford_time_ms: float
    dijkstra_time_ms: float
    total_execution_time_ms: float
    unreachable_pairs: int
    min_trip_cost: Optional[float]
    min_trip_pair: Optional[tuple[int, int]]
    first_to_last_cost: Optional[float]


class JohnsonsResponse(BaseModel):
    algorithm: Literal["johnsons"] = "johnsons"
    filename: str
    metrics: JohnsonsMetrics
    distance_matrix: list[list[Optional[float]]]
    shortest_paths: dict[str, list[int]]
    trace_log: str
    nodes: list[GraphNode]
    edges: list[GraphEdge]