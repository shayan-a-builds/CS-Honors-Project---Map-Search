from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class ParsedAStarGrid:
    kind: Literal["astar"]
    rows: int
    cols: int
    start: tuple[int, int]
    goal: tuple[int, int]
    grid: list[list[int]]
    raw_text: str


@dataclass(frozen=True)
class ParsedJohnsonsGraph:
    kind: Literal["johnsons"]
    vertices: int
    edges: list[tuple[int, int, float]]


ParsedDataset = ParsedAStarGrid | ParsedJohnsonsGraph


class DatasetParseError(ValueError):
    """Raised when an uploaded .txt file violates either dataset specification."""


def parse_dataset_text(
    raw_text: str,
    expected_kind: Literal["auto", "astar", "johnsons"] = "auto",
) -> ParsedDataset:
    lines = [
        line.strip()
        for line in raw_text.splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]
    if len(lines) < 2:
        raise DatasetParseError("Dataset file is empty or missing header lines.")

    header_tokens = lines[0].split()
    if len(header_tokens) != 2:
        raise DatasetParseError(
            f"Line 1 must contain exactly 2 integers (R C or V E); got: '{lines[0]}'"
        )

    try:
        first_dim, second_dim = int(header_tokens[0]), int(header_tokens[1])
    except ValueError as exc:
        raise DatasetParseError(f"Header dimensions must be integers: '{lines[0]}'") from exc

    detected = (
        _sniff_dataset_kind(lines, first_dim, second_dim)
        if expected_kind == "auto"
        else expected_kind
    )

    if detected == "astar":
        return _parse_astar(lines, first_dim, second_dim, raw_text)
    return _parse_johnsons(lines, first_dim, second_dim)


def _sniff_dataset_kind(
    lines: list[str], first_dim: int, second_dim: int
) -> Literal["astar", "johnsons"]:
    if len(lines) == 3 + first_dim and len(lines[1].split()) == 2 and len(lines[2].split()) == 2:
        return "astar"
    if len(lines) >= 1 + second_dim:
        return "johnsons"
    raise DatasetParseError(
        "Unable to infer dataset schema. Expected either A* format "
        "(R C / sr sc / gr gc / R grid rows) or Johnson's format (V E / E edge triples)."
    )


def _parse_astar(
    lines: list[str], rows: int, cols: int, raw_text: str
) -> ParsedAStarGrid:
    if rows <= 0 or cols <= 0:
        raise DatasetParseError("Grid dimensions R and C must be positive integers.")
    if len(lines) != 3 + rows:
        raise DatasetParseError(f"A* grid expects {3 + rows} non-empty lines, found {len(lines)}.")

    try:
        sr, sc = map(int, lines[1].split())
        gr, gc = map(int, lines[2].split())
    except ValueError as exc:
        raise DatasetParseError("Start and Goal coordinates must be integer pairs.") from exc

    if not (0 <= sr < rows and 0 <= sc < cols):
        raise DatasetParseError(f"Start {(sr, sc)} is out of bounds for {rows}x{cols} grid.")
    if not (0 <= gr < rows and 0 <= gc < cols):
        raise DatasetParseError(f"Goal {(gr, gc)} is out of bounds for {rows}x{cols} grid.")

    grid: list[list[int]] = []
    for r_idx in range(rows):
        row_tokens = lines[3 + r_idx].split()
        if len(row_tokens) == cols:
            cells_str = row_tokens
        elif len(row_tokens) == 1 and len(row_tokens[0]) == cols:
            cells_str = list(row_tokens[0])
        else:
            raise DatasetParseError(
                f"Grid row {r_idx} has {len(row_tokens)} tokens; expected {cols} columns."
            )

        try:
            row_vals = [int(tok) for tok in cells_str]
        except ValueError as exc:
            raise DatasetParseError(f"Non-integer cell value on grid row {r_idx}.") from exc

        if any(cell not in (0, 1) for cell in row_vals):
            raise DatasetParseError(f"Grid cells must be 0 or 1 on row {r_idx}.")
        grid.append(row_vals)

    return ParsedAStarGrid(
        kind="astar",
        rows=rows,
        cols=cols,
        start=(sr, sc),
        goal=(gr, gc),
        grid=grid,
        raw_text=raw_text,
    )


def _parse_johnsons(lines: list[str], vertices: int, edge_count: int) -> ParsedJohnsonsGraph:
    if vertices <= 0 or edge_count < 0:
        raise DatasetParseError("Vertices V must be > 0 and Edges E must be >= 0.")
    if len(lines) < 1 + edge_count:
        raise DatasetParseError(
            f"Johnson's graph expects {1 + edge_count} non-empty lines, found {len(lines)}."
        )

    edges: list[tuple[int, int, float]] = []
    for idx in range(edge_count):
        parts = lines[1 + idx].replace(",", " ").split()
        if len(parts) != 3:
            raise DatasetParseError(
                f"Edge line {idx + 1} must have 3 tokens (u v w); got '{lines[1 + idx]}'."
            )
        try:
            u, v, w = int(parts[0]), int(parts[1]), float(parts[2])
        except ValueError as exc:
            raise DatasetParseError(f"Invalid edge types on line {idx + 1}: '{lines[1 + idx]}'.") from exc

        if not (0 <= u < vertices and 0 <= v < vertices):
            raise DatasetParseError(
                f"Edge ({u} -> {v}) references vertex outside [0, {vertices - 1}]."
            )
        edges.append((u, v, w))

    return ParsedJohnsonsGraph(kind="johnsons", vertices=vertices, edges=edges)