"""Plotly figure for the subgraph behind a graph answer."""

import networkx as nx
import plotly.graph_objects as go

# Okabe-Ito colorblind-safe palette, one color per node type.
TYPE_COLORS = {
    "Person": "#0072B2",
    "Team": "#E69F00",
    "Service": "#009E73",
    "Tool": "#CC79A7",
    "Project": "#D55E00",
    "Decision": "#56B4E9",
    "Incident": "#444444",
    "Document": "#999999",
}
LINKED_SIZE = 26
NODE_SIZE = 16
EDGE_COLOR = "#B0B0B0"


def subgraph_figure(sub: nx.MultiDiGraph, linked_ids: list[str] | None = None) -> go.Figure:
    """Nodes colored by type, linked entities drawn larger, relation shown on hover."""
    linked = set(linked_ids or [])
    fig = go.Figure()
    fig.update_layout(
        showlegend=True,
        height=650,
        margin=dict(l=10, r=10, t=10, b=10),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(title="Node type"),
        hovermode="closest",
    )
    if sub.number_of_nodes() == 0:
        fig.add_annotation(text="No subgraph to draw", showarrow=False, font=dict(size=16))
        return fig

    pos = nx.spring_layout(nx.Graph(sub), seed=42, k=1.2 / max(sub.number_of_nodes(), 1) ** 0.5)

    ex, ey, mx, my, mtext = [], [], [], [], []
    for u, v, key in sub.edges(keys=True):
        (x0, y0), (x1, y1) = pos[u], pos[v]
        ex += [x0, x1, None]
        ey += [y0, y1, None]
        mx.append((x0 + x1) / 2)
        my.append((y0 + y1) / 2)
        mtext.append(f"{sub.nodes[u]['name']} -{key}-> {sub.nodes[v]['name']}")
    fig.add_trace(
        go.Scatter(x=ex, y=ey, mode="lines", line=dict(width=1, color=EDGE_COLOR),
                   hoverinfo="skip", showlegend=False, name="edges")
    )
    fig.add_trace(
        go.Scatter(x=mx, y=my, mode="markers", marker=dict(size=8, opacity=0),
                   hovertext=mtext, hoverinfo="text", showlegend=False, name="relationships")
    )

    by_type: dict[str, list[str]] = {}
    for node_id, attrs in sub.nodes(data=True):
        by_type.setdefault(attrs["type"], []).append(node_id)
    for node_type in sorted(by_type):
        ids = by_type[node_type]
        fig.add_trace(
            go.Scatter(
                x=[pos[i][0] for i in ids],
                y=[pos[i][1] for i in ids],
                mode="markers+text",
                name=node_type,
                text=[sub.nodes[i]["name"] for i in ids],
                textposition="top center",
                textfont=dict(size=10),
                hovertext=[f"{node_type}: {sub.nodes[i]['name']}" for i in ids],
                hoverinfo="text",
                marker=dict(
                    size=[LINKED_SIZE if i in linked else NODE_SIZE for i in ids],
                    color=TYPE_COLORS.get(node_type, "#777777"),
                    line=dict(width=[3 if i in linked else 1 for i in ids], color="#222222"),
                ),
            )
        )
    return fig
