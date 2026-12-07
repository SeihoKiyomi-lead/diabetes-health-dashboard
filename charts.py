import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from config import INK, MUTED, RULE, GRID, ACCENT, BASE, FONT_STACK, MIN_N, BINARY_LABELS
from data_utils import fmt_int, fmt_pct

def prevalence_table(data: pd.DataFrame, col: str) -> pd.DataFrame:
    g = data.groupby(col, observed=True)["Diabetes_binary"].agg(cases="sum", n="count").reset_index()
    g = g[g["n"] >= MIN_N].copy()
    g["pct"] = g["cases"] / g["n"] * 100
    g["label"] = g["pct"].map(fmt_pct)
    return g

def factor_table(data: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for col, label in BINARY_LABELS.items():
        g = data.groupby(col)["Diabetes_binary"].agg(["sum", "count"])
        if 0 not in g.index or 1 not in g.index or g["count"].min() < MIN_N:
            continue
        no_pct = g.loc[0, "sum"] / g.loc[0, "count"] * 100
        yes_pct = g.loc[1, "sum"] / g.loc[1, "count"] * 100
        rows.append(
            {"Faktor": label, "yes": yes_pct, "no": no_pct, "gap": yes_pct - no_pct,
             "n_yes": int(g.loc[1, "count"]), "n_no": int(g.loc[0, "count"])}
        )
    return pd.DataFrame(rows).sort_values("gap", ascending=False).reset_index(drop=True)

def style_fig(fig: go.Figure, height: int = 380) -> go.Figure:
    fig.update_layout(
        height=height, margin=dict(l=4, r=4, t=10, b=4),
        paper_bgcolor="rgba(247,250,252,0.34)", plot_bgcolor="rgba(247,250,252,0.88)",
        font=dict(family=FONT_STACK, color=INK, size=13), separators=",.",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
        hoverlabel=dict(bgcolor="#263746", font_color="#FFFFFF", bordercolor=RULE),
    )
    fig.update_xaxes(showgrid=False, linecolor=RULE, tickcolor=RULE, zeroline=False,
                     tickfont=dict(color=INK, size=11), title_font=dict(color=INK))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, gridwidth=1.15, zeroline=False,
                     linecolor=RULE, tickfont=dict(color=INK, size=11), title_font=dict(color=INK))
    return fig

def question(title: str, helper: str | None = None) -> None:
    st.markdown(f"#### {title}")
    if helper:
        st.markdown(f"<p class='note' style='margin:0 0 .5rem 0'>{helper}</p>", unsafe_allow_html=True)

def intro(title: str, text: str) -> None:
    st.markdown(
        f"<section class='hero-panel'><div class='brand-kicker'>DIABETES HEALTH INDICATORS · BRFSS 2015</div>"
        f"<h1>{title}</h1><p class='lead'>{text}</p></section>",
        unsafe_allow_html=True,
    )

def bar_by_group(data: pd.DataFrame, col: str, height: int = 380) -> tuple[go.Figure, pd.DataFrame]:
    t = prevalence_table(data, col)
    fig = go.Figure(
        go.Bar(
            x=t[col].astype(str), y=t["pct"], marker_color=ACCENT, text=t["label"], textposition="outside",
            textfont=dict(size=12, color=INK), cliponaxis=False,
            customdata=np.stack([t["cases"].map(fmt_int), t["n"].map(fmt_int), t["label"]], axis=-1),
            hovertemplate="<b>%{x}</b><br>%{customdata[2]} melaporkan diabetes<br>"
                          "%{customdata[0]} dari %{customdata[1]} responden<extra></extra>",
        )
    )
    style_fig(fig, height)
    fig.update_yaxes(ticksuffix="%", rangemode="tozero", title_text="Responden yang melaporkan diabetes")
    fig.update_layout(margin=dict(l=4, r=4, t=28, b=4))
    return fig, t


# -----------------------------------------------------------------------------
