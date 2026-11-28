from __future__ import annotations

import os
from typing import Any

import httpx
import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network

API_BASE_URL = os.getenv("PIPELINE_API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Data Analysis Pipeline | A* & Johnson's",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    /* Clean top spacing and hide extra Streamlit chrome */
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header[data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 1.5rem;
        max-width: 100%;
    }

    /* Main title */
    .pipeline-title {
        font-size: 1.85rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #f8fafc;
        margin: 0 0 0.75rem 0;
    }

    /* Panel cards */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px;
        border: 1px solid rgba(148, 163, 184, 0.22);
        background: rgba(15, 23, 42, 0.45);
        padding: 1.1rem 1.15rem;
    }

    /* Section headers inside cards */
    .card-header {
        font-size: 1.2rem;
        font-weight: 650;
        color: #f8fafc;
        margin: 0;
        line-height: 1.3;
    }
    .card-subtitle {
        font-size: 0.82rem;
        color: #94a3b8;
        margin: 0.2rem 0 0.85rem 0;
    }

    /* Polished KPI metric cards without text truncation */
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.16);
        border-radius: 10px;
        padding: 0.6rem 0.75rem;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.76rem !important;
        color: #94a3b8 !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.35rem !important;
        font-weight: 650 !important;
        color: #f8fafc !important;
    }

    /* Smooth border around Pyvis iframes */
    iframe {
        border-radius: 10px;
        border: 1px solid rgba(148, 163, 184, 0.22) !important;
    }

    /* Color-coded legend bar */
    .legend-bar {
        display: flex;
        flex-wrap: wrap;
        gap: 0.9rem;
        align-items: center;
        font-size: 0.78rem;
        color: #cbd5e1;
        margin-top: 0.35rem;
        margin-bottom: 0.65rem;
    }
    .legend-item {
        display: inline-flex;
        align-items: center;
        gap: 0.35rem;
    }
    .legend-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        display: inline-block;
    }
    .legend-box {
        width: 9px;
        height: 9px;
        border-radius: 2px;
        display: inline-block;
    }
    .legend-line {
        width: 14px;
        height: 3px;
        border-radius: 2px;
        display: inline-block;
    }

    /* Compact processed status pills */
    .status-pill {
        background: rgba(34, 197, 94, 0.14);
        border: 1px solid rgba(34, 197, 94, 0.35);
        color: #86efac;
        border-radius: 8px;
        padding: 0.45rem 0.7rem;
        font-size: 0.8rem;
        margin-top: 0.4rem;
    }

    /* Buttons */
    div.stButton > button {
        border-radius: 9px;
        font-weight: 550;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SAMPLE_ASTAR_TEXT = """5 5
0 0
4 4
0 0 0 1 0
1 1 0 1 0
0 0 0 0 0
0 1 1 1 0
0 0 0 0 0
"""

SAMPLE_JOHNSONS_TEXT = """4 5
0 1 4.0
0 2 1.0
2 1 -2.0
1 3 3.0
2 3 6.0
"""


def post_dataset_to_backend(
    filename: str, content: bytes, endpoint: str = "/api/v1/analyze"
) -> dict[str, Any]:
    with httpx.Client(base_url=API_BASE_URL, timeout=15.0) as client:
        resp = client.post(
            endpoint,
            files={"file": (filename, content, "text/plain")},
        )
    if resp.status_code != 200:
        detail = resp.json().get("detail", resp.text)
        raise RuntimeError(f"API {resp.status_code}: {detail}")
    return resp.json()


def render_astar_pyvis(payload: dict[str, Any]) -> str:
    net = Network(height="410px", width="100%", bgcolor="#0f172a", font_color="#f8fafc")
    net.toggle_physics(False)

    color_map = {
        "start": "#22c55e",
        "goal": "#ef4444",
        "path": "#38bdf8",
        "expanded": "#f59e0b",
        "unvisited": "#475569",
        "obstacle": "#1e293b",
    }

    for node in payload["nodes"]:
        group = node["group"]
        net.add_node(
            node["id"],
            label=node["label"],
            title=node["title"],
            x=node["x"],
            y=node["y"],
            shape="box" if group == "obstacle" else "dot",
            size=20 if group in ("start", "goal", "path") else 14,
            color={
                "background": color_map.get(group, "#64748b"),
                "border": "#ffffff" if group in ("start", "goal", "path") else "#334155",
            },
        )

    for edge in payload["edges"]:
        on_path = edge["is_shortest_path"]
        net.add_edge(
            edge["source"],
            edge["target"],
            color="#38bdf8" if on_path else "rgba(148, 163, 184, 0.25)",
            width=4.5 if on_path else 1.0,
            label=edge["label"],
        )

    return net.generate_html()


def render_johnsons_pyvis(
    payload: dict[str, Any], highlight_path: list[int] | None = None
) -> str:
    net = Network(
        height="410px",
        width="100%",
        directed=True,
        bgcolor="#0f172a",
        font_color="#f8fafc",
    )
    net.barnes_hut(gravity=-3200, central_gravity=0.35, spring_length=150)

    path_nodes = {str(v) for v in (highlight_path or [])}
    path_edges = (
        {
            (str(highlight_path[i]), str(highlight_path[i + 1]))
            for i in range(len(highlight_path) - 1)
        }
        if highlight_path and len(highlight_path) > 1
        else set()
    )

    start_id = str(highlight_path[0]) if highlight_path else None
    end_id = str(highlight_path[-1]) if highlight_path else None

    for node in payload["nodes"]:
        nid = node["id"]
        if nid == start_id:
            bg = "#22c55e"
        elif nid == end_id:
            bg = "#ef4444"
        elif nid in path_nodes:
            bg = "#38bdf8"
        else:
            bg = "#6366f1"

        net.add_node(
            nid,
            label=node["label"],
            title=node["title"],
            size=22 if nid in path_nodes else 16,
            color={"background": bg, "border": "#f8fafc"},
        )

    for edge in payload["edges"]:
        pair = (edge["source"], edge["target"])
        on_path = pair in path_edges
        is_neg = edge["is_negative"]

        if on_path:
            color, width = "#38bdf8", 4.5
        elif is_neg:
            color, width = "#f43f5e", 2.5
        else:
            color, width = "#94a3b8", 1.5

        w_prime_txt = (
            f" (w'={edge['reweighted']:g})" if edge.get("reweighted") is not None else ""
        )
        net.add_edge(
            edge["source"],
            edge["target"],
            label=edge["label"],
            title=f"{edge['source']} → {edge['target']}: w={edge['weight']:g}{w_prime_txt}",
            color=color,
            width=width,
            arrows="to",
        )

    return net.generate_html()


def main() -> None:
    st.session_state.setdefault("astar_result", None)
    st.session_state.setdefault("johnsons_result", None)

    st.markdown('<h1 class="pipeline-title">Data Analysis Pipeline</h1>', unsafe_allow_html=True)

    col_astar, col_center, col_johnsons = st.columns([4.2, 2.2, 4.2], gap="medium")

    # ======================== CENTER: UPLOAD DATASET ========================
    with col_center:
        with st.container(border=True):
            st.markdown('<p class="card-header">Upload Dataset</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="card-subtitle">'
                "Upload <code>.txt</code> datasets. Grid maps automatically route to "
                "<strong>A* Search</strong>, and directed weighted graphs route to "
                "<strong>Johnson's Algorithm</strong>."
                "</p>",
                unsafe_allow_html=True,
            )

            uploaded_files = st.file_uploader(
                "Dataset (.txt)",
                type=["txt"],
                accept_multiple_files=True,
                label_visibility="collapsed",
            )

            if st.button("Run Uploaded File(s)", type="primary", use_container_width=True):
                if not uploaded_files:
                    st.warning("Select at least one `.txt` dataset first.")
                else:
                    processed_badges: list[str] = []
                    for uf in uploaded_files:
                        try:
                            res = post_dataset_to_backend(uf.name, uf.getvalue())
                            if res["algorithm"] == "astar":
                                st.session_state["astar_result"] = res
                                algo_label = "A* Search"
                            else:
                                st.session_state["johnsons_result"] = res
                                algo_label = "Johnson's Algorithm"
                            processed_badges.append(f"<strong>{algo_label}</strong> · {uf.name}")
                        except Exception as exc:
                            st.error(f"`{uf.name}` failed: {exc}")

                    for badge in processed_badges:
                        st.markdown(
                            f'<div class="status-pill">✓ {badge}</div>',
                            unsafe_allow_html=True,
                        )

            st.divider()
            st.markdown("**Sample Datasets**")
            if st.button("Load A* Search Sample", use_container_width=True):
                try:
                    st.session_state["astar_result"] = post_dataset_to_backend(
                        "a_star_grid.txt",
                        SAMPLE_ASTAR_TEXT.encode("utf-8"),
                        "/api/v1/analyze/astar",
                    )
                except Exception as exc:
                    st.error(str(exc))

            if st.button("Load Johnson's Sample", use_container_width=True):
                try:
                    st.session_state["johnsons_result"] = post_dataset_to_backend(
                        "johnson_graph.txt",
                        SAMPLE_JOHNSONS_TEXT.encode("utf-8"),
                        "/api/v1/analyze/johnsons",
                    )
                except Exception as exc:
                    st.error(str(exc))

    # ======================== LEFT: A* ALGORITHM ========================
    with col_astar:
        with st.container(border=True):
            st.markdown('<p class="card-header">A* Search</p>', unsafe_allow_html=True)

            astar_data = st.session_state["astar_result"]
            if not astar_data:
                st.markdown(
                    '<p class="card-subtitle">Heuristic Grid Pathfinding • Manhattan Distance</p>',
                    unsafe_allow_html=True,
                )
                st.info("Upload a 2D grid dataset (`R C` header) or load the A* Search sample.")
            else:
                m = astar_data["metrics"]
                st.markdown(
                    f'<p class="card-subtitle">'
                    f"Dataset: <code>{astar_data['filename']}</code>  |  "
                    f"Start <code>{tuple(m['start'])}</code> → Goal <code>{tuple(m['goal'])}</code>"
                    f"</p>",
                    unsafe_allow_html=True,
                )

                c1, c2, c3 = st.columns(3, gap="small")
                c1.metric(
                    "Shortest Steps",
                    f"{int(m['total_path_cost'])}"
                    if m["total_path_cost"] is not None
                    else "No path",
                )
                c2.metric(
                    "Cells Explored",
                    f"{m['nodes_expanded']} / {m['total_nodes']}",
                    help=f"{m['map_evaluated_pct']}% of grid evaluated",
                )
                c3.metric("Exec Time", f"{m['execution_time_ms']:.1f} ms")

                components.html(render_astar_pyvis(astar_data), height=418)
                st.markdown(
                    """
                    <div class="legend-bar">
                        <span class="legend-item"><span class="legend-dot" style="background:#22c55e;"></span>Start</span>
                        <span class="legend-item"><span class="legend-dot" style="background:#ef4444;"></span>Goal</span>
                        <span class="legend-item"><span class="legend-dot" style="background:#38bdf8;"></span>Optimal Path</span>
                        <span class="legend-item"><span class="legend-dot" style="background:#475569;"></span>Open Cell</span>
                        <span class="legend-item"><span class="legend-box" style="background:#1e293b; border:1px solid #475569;"></span>Blocked</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                with st.expander("ASCII Grid Output & Search Trace", expanded=False):
                    st.code(astar_data["ascii_map"], language="text")
                    st.code(astar_data["trace_log"], language="text")

    # ======================== RIGHT: JOHNSON'S ALGORITHM ========================
    with col_johnsons:
        with st.container(border=True):
            st.markdown(
                '<p class="card-header">Johnson\'s Algorithm</p>', unsafe_allow_html=True
            )

            j_data = st.session_state["johnsons_result"]
            if not j_data:
                st.markdown(
                    '<p class="card-subtitle">All-Pairs Shortest Path • Bellman-Ford + Dijkstra</p>',
                    unsafe_allow_html=True,
                )
                st.info(
                    "Upload a directed weighted graph (`V E` header) or load the Johnson's sample."
                )
            else:
                jm = j_data["metrics"]
                fw_badge = "FW Verified ✓" if jm["floyd_warshall_verified"] else "FW Mismatch"
                st.markdown(
                    f'<p class="card-subtitle">'
                    f"Dataset: <code>{j_data['filename']}</code>  |  "
                    f"V={jm['vertices']}, E={jm['directed_edges']} "
                    f"(Negative: {jm['negative_edges']})  |  {fw_badge}"
                    f"</p>",
                    unsafe_allow_html=True,
                )

                c1, c2, c3 = st.columns(3, gap="small")
                c1.metric(
                    "0 → V-1 Cost",
                    f"{jm['first_to_last_cost']:.1f}"
                    if jm["first_to_last_cost"] is not None
                    else "INF",
                )
                c2.metric(
                    "Global Min Trip",
                    f"{jm['min_trip_cost']:.1f}"
                    if jm["min_trip_cost"] is not None
                    else "N/A",
                )
                c3.metric("Total Time", f"{jm['total_execution_time_ms']:.2f} ms")

                if jm["negative_cycle_detected"]:
                    st.error("Negative Cycle Detected. Shortest paths are undefined.")
                    highlight_path = None
                else:
                    V = jm["vertices"]
                    s_col, t_col = st.columns(2, gap="small")
                    src_v = s_col.selectbox(
                        "Inspect Source Vertex", options=list(range(V)), index=0
                    )
                    dst_v = t_col.selectbox(
                        "Inspect Target Vertex", options=list(range(V)), index=V - 1
                    )
                    highlight_path = j_data["shortest_paths"].get(f"{src_v}->{dst_v}")
                    pair_cost = j_data["distance_matrix"][src_v][dst_v]
                    if highlight_path:
                        st.caption(
                            f"Shortest Path `{src_v} → {dst_v}`: "
                            f"**{' → '.join(map(str, highlight_path))}** (Cost: **{pair_cost:.1f}**)"
                        )
                    else:
                        st.caption(
                            f"Shortest Path `{src_v} → {dst_v}`: **INF (No directed route)**"
                        )

                components.html(render_johnsons_pyvis(j_data, highlight_path), height=418)
                st.markdown(
                    """
                    <div class="legend-bar">
                        <span class="legend-item"><span class="legend-dot" style="background:#22c55e;"></span>Source</span>
                        <span class="legend-item"><span class="legend-dot" style="background:#ef4444;"></span>Target</span>
                        <span class="legend-item"><span class="legend-dot" style="background:#38bdf8;"></span>Shortest Path</span>
                        <span class="legend-item"><span class="legend-dot" style="background:#6366f1;"></span>Vertex</span>
                        <span class="legend-item"><span class="legend-line" style="background:#f43f5e;"></span>Negative Edge</span>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                with st.expander("Potentials, Distance Matrix & Phase Metrics", expanded=False):
                    st.code(j_data["trace_log"], language="text")


if __name__ == "__main__":
    main()