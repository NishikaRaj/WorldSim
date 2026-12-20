
import sys
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# ============================================================
# WORLDSIM NEXUS — DIGITAL TWIN CONTROL CENTRE
# ============================================================

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

OUTPUTS = ROOT / "outputs"
FORECAST_DIR = OUTPUTS / "forecasting"

st.set_page_config(
    page_title="WorldSim Nexus",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# 1. PREMIUM THEME
# ============================================================

st.html("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&display=swap');

:root {
    --bg: #07111f;
    --panel: #0d1c2c;
    --panel2: #102438;
    --border: #1c4057;
    --cyan: #28d9ee;
    --blue: #348cff;
    --green: #20d6a0;
    --orange: #ffb454;
    --red: #ff5368;
    --muted: #91aabe;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, #12334b 0%, transparent 38%),
        radial-gradient(ellipse at 0% 40%, #102238 0%, transparent 35%),
        var(--bg);
    color: #e7f5ff;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0c1d2e, #081421);
    border-right: 1px solid #1b3d53;
}

[data-testid="stSidebar"] h2 {
    color: var(--cyan) !important;
    font-weight: 900;
    letter-spacing: 2px;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    font-weight: 600;
}

h1, h2, h3 {
    color: #eaf8ff !important;
    letter-spacing: -0.5px;
}

h1 {
    font-weight: 850 !important;
}

p, label {
    color: #b4cad9;
}

.hero {
    position: relative;
    overflow: hidden;
    background:
        radial-gradient(circle at 85% 30%, rgba(40,217,238,.17), transparent 30%),
        linear-gradient(120deg, #112d43, #0a1929 75%);
    border: 1px solid #24516b;
    border-radius: 22px;
    padding: 34px;
    margin: 4px 0 25px 0;
    box-shadow: 0 15px 45px rgba(0,0,0,.22);
}

.hero:after {
    content: "";
    position: absolute;
    width: 260px;
    height: 260px;
    right: -100px;
    top: -110px;
    border: 1px solid rgba(40,217,238,.2);
    border-radius: 50%;
    box-shadow: 0 0 0 25px rgba(40,217,238,.025),
                0 0 0 55px rgba(40,217,238,.02);
}

.hero-label {
    color: var(--cyan);
    letter-spacing: 3px;
    font-size: 11px;
    font-weight: 800;
}

.hero-title {
    font-size: clamp(32px, 5vw, 48px);
    font-weight: 900;
    letter-spacing: -2px;
    margin-top: 10px;
    color: #f0fbff;
}

.hero-subtitle {
    color: #9bb9cb;
    font-size: 14px;
    max-width: 680px;
    line-height: 1.8;
    margin-top: 8px;
}

.hero-status {
    display: inline-block;
    margin-top: 20px;
    padding: 8px 13px;
    border: 1px solid rgba(32,214,160,.3);
    background: rgba(32,214,160,.08);
    color: #54e7b6;
    border-radius: 30px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.3px;
}

.metric-card {
    background: linear-gradient(145deg, #142d42, #0b1b2b);
    border: 1px solid #24465e;
    border-radius: 16px;
    padding: 19px;
    min-height: 125px;
    box-shadow: 0 8px 25px rgba(0,0,0,.13);
    transition: .2s ease;
}

.metric-card:hover {
    border-color: #2c9db6;
    transform: translateY(-2px);
}

.metric-label {
    color: #8eafc3;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.2px;
}

.metric-value {
    color: var(--cyan);
    font-size: 29px;
    font-weight: 900;
    margin-top: 10px;
    letter-spacing: -1px;
}

.metric-note {
    color: #7899ad;
    font-size: 11px;
    margin-top: 4px;
}

.section-label {
    color: #a9dff1;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    margin: 28px 0 12px 0;
}

.panel {
    background: linear-gradient(145deg, #10263a, #0b1b2b);
    border: 1px solid #1c4057;
    border-radius: 16px;
    padding: 18px;
}

.status-pill {
    display: inline-block;
    border-radius: 20px;
    padding: 6px 11px;
    background: rgba(32,214,160,.1);
    color: #4be4b0;
    border: 1px solid rgba(32,214,160,.25);
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

.stButton button {
    background: linear-gradient(100deg, #087f9b, #16b8c7);
    color: white;
    border: 1px solid rgba(70,230,245,.25);
    border-radius: 10px;
    min-height: 42px;
    font-weight: 800;
    transition: .2s ease;
}

.stButton button:hover {
    border-color: #72f2ff;
    box-shadow: 0 0 20px rgba(40,217,238,.2);
    transform: translateY(-1px);
    color: white;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #142b40, #0b1b2b);
    border: 1px solid #24465e;
    border-radius: 14px;
    padding: 15px;
}

div[data-testid="stMetric"] label {
    color: #91afc1;
}

div[data-testid="stMetricValue"] {
    color: #48ddeb;
    font-weight: 800;
}

div[data-testid="stExpander"] {
    background: rgba(13, 31, 48, .7);
    border: 1px solid #1c4057;
    border-radius: 12px;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #1c4057;
    border-radius: 12px;
    overflow: hidden;
}

.stProgress > div > div {
    background: linear-gradient(90deg, #087f9b, #28d9ee);
}

footer, #MainMenu {
    visibility: hidden;
}

hr {
    border-color: #1b3a50;
}


/* WorldSim Nexus — hybrid command-centre refinements */
.panel, .metric-card {
    backdrop-filter: blur(10px);
}
.metric-card {
    position: relative;
    overflow: hidden;
}
.metric-card:after {
    content: "";
    position: absolute;
    right: -28px;
    bottom: -48px;
    width: 110px;
    height: 110px;
    border: 1px solid rgba(40,217,238,.12);
    border-radius: 50%;
}
.command-panel {
    background: linear-gradient(145deg, rgba(17,43,63,.96), rgba(8,23,37,.96));
    border: 1px solid #21465e;
    border-radius: 18px;
    padding: 18px;
    min-height: 100%;
}
.command-kicker {
    color: #28d9ee;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.7px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.command-heading {
    color: #eaf8ff;
    font-size: 17px;
    font-weight: 800;
    margin-bottom: 5px;
}
.command-muted {
    color: #8eacbf;
    font-size: 12px;
    line-height: 1.65;
}
.signal-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    padding: 11px 0;
    border-bottom: 1px solid rgba(91,135,160,.15);
    color: #b8d0df;
    font-size: 12px;
}
.signal-row:last-child { border-bottom: 0; }
.signal-value {
    color: #e8faff;
    font-weight: 800;
    white-space: nowrap;
}
.small-live-dot {
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #20d6a0;
    box-shadow: 0 0 12px rgba(32,214,160,.8);
    margin-right: 7px;
}
div[data-testid="stPlotlyChart"] {
    border: 1px solid rgba(45,91,116,.35);
    border-radius: 15px;
    overflow: hidden;
}
@media (max-width: 900px) {
    .hero { padding: 24px; }
    .hero-title { letter-spacing: -1px; }
}

</style>
""")

# ============================================================
# 2. DATA LOADING
# ============================================================

@st.cache_data
def load_csv(path):
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


forecast_data = load_csv(FORECAST_DIR / "synthetic_demand.csv")
forecast_24 = load_csv(FORECAST_DIR / "next_24_hours.csv")
hydraulic_data = load_csv(FORECAST_DIR / "forecast_hydraulic_results.csv")
scenario_data = load_csv(OUTPUTS / "randomized_scenario_dataset.csv")
ml_data = load_csv(OUTPUTS / "ml_dataset.csv")

# ============================================================
# 3. NETWORK INFORMATION
# ============================================================

nodes = {
    "R1": (0, 0, 3.0),
    "J1": (2, 0, 2.0),
    "J2": (4, -1, 1.0),
    "J3": (4, 1, 2.0),
    "J4": (6, 0, 0.8)
}

pipes = [
    ("R1", "J1", "P1"),
    ("J1", "J2", "P2"),
    ("J1", "J3", "P3"),
    ("J2", "J4", "P4"),
    ("J3", "J4", "P5")
]

base_pressures = {
    "J1": 89.781868,
    "J2": 87.645363,
    "J3": 84.582336,
    "J4": 88.572495
}

base_flows = {
    "P1": 18.000,
    "P2": 6.339,
    "P3": 6.661,
    "P4": 2.339,
    "P5": 0.661
}

base_demands = {
    "J1": 0.005,
    "J2": 0.004,
    "J3": 0.006,
    "J4": 0.003
}

BUILDINGS = [
    (-1.8, 3.2, 1.2, 1.2, 2.2, "Residential A", "Residential neighbourhood"),
    (0.3, 3.2, 1.2, 1.2, 3.5, "Commercial A", "Commercial district"),
    (2.4, 3.2, 1.2, 1.2, 2.7, "Residential B", "Residential neighbourhood"),
    (4.5, 3.2, 1.2, 1.2, 4.2, "Tower A", "High-rise building"),
    (6.6, 3.2, 1.2, 1.2, 2.4, "Residential C", "Residential neighbourhood"),
    (-1.8, -3.2, 1.2, 1.2, 3.1, "Hospital", "Critical public facility"),
    (0.3, -3.2, 1.2, 1.2, 2.0, "Residential D", "Residential neighbourhood"),
    (2.4, -3.2, 1.2, 1.2, 3.8, "Office Tower", "Office district"),
    (4.5, -3.2, 1.2, 1.2, 2.5, "Residential E", "Residential neighbourhood"),
    (6.6, -3.2, 1.2, 1.2, 3.4, "Commercial B", "Commercial district"),
    (7.8, 0.0, 1.0, 1.0, 2.3, "Industrial Zone", "Industrial district")
]

BUILDING_INFO = {b[5]: b[6] for b in BUILDINGS}
BUILDING_INFO["Water Treatment Facility"] = (
    "Water source and treatment facility (illustrative)."
)

# ============================================================
# 4. SESSION STATE
# ============================================================

defaults = {
    "mission_score": 0,
    "completed_missions": [],
    "last_emergency": None,
    "last_scenario": None,
    "investigation_result": None,
    "investigation_meta": None,
    "emergency_meta": None
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# ============================================================
# 5. REUSABLE UI HELPERS
# ============================================================

def metric_card(label, value, note, accent="#28d9ee"):
    st.html(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value" style="color:{accent}">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """)


def section(label):
    st.html(f'<div class="section-label">{label}</div>')


def hero(title, subtitle, label="WORLD SIMULATION ENVIRONMENT"):
    st.html(f"""
    <div class="hero">
        <div class="hero-label">{label}</div>
        <div class="hero-title">{title}</div>
        <div class="hero-subtitle">{subtitle}</div>
        <div class="hero-status">● DIGITAL TWIN ONLINE &nbsp; / &nbsp; SYNTHETIC DATA</div>
    </div>
    """)


def chart_theme(fig, height=350):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter",
            color="#c8deeb",
            size=11
        ),
        title_font=dict(
            color="#e5f7ff",
            size=16
        ),
        height=height,
        margin=dict(l=15, r=15, t=55, b=20),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            orientation="h",
            y=-0.2
        ),
        xaxis=dict(
            gridcolor="rgba(120,160,185,.12)",
            zerolinecolor="rgba(120,160,185,.15)"
        ),
        yaxis=dict(
            gridcolor="rgba(120,160,185,.12)",
            zerolinecolor="rgba(120,160,185,.15)"
        )
    )
    return fig


# ============================================================
# 6. 3D CITY BUILDING FUNCTION
# ============================================================

def add_building(
    fig, x, y, width, depth, height,
    name, color, night=False, selected=False
):
    """Add an illustrative 3D building with selectable hover identity."""
    x0, x1 = x - width / 2, x + width / 2
    y0, y1 = y - depth / 2, y + depth / 2
    z0, z1 = 0.10, 0.10 + height

    vx = [x0, x1, x1, x0, x0, x1, x1, x0]
    vy = [y0, y0, y1, y1, y0, y0, y1, y1]
    vz = [z0, z0, z0, z0, z1, z1, z1, z1]

    building_color = "#ffbd59" if selected else color
    edge_color = "#ffe1a6" if selected else "#6f9bb2"

    fig.add_trace(go.Mesh3d(
        x=vx, y=vy, z=vz,
        i=[0, 0, 4, 4, 0, 0, 1, 1, 2, 2, 3, 3],
        j=[1, 2, 5, 6, 1, 5, 2, 6, 3, 7, 0, 4],
        k=[2, 3, 6, 7, 5, 4, 6, 5, 7, 6, 4, 7],
        color=building_color,
        opacity=0.98,
        flatshading=True,
        name=name,
        hovertemplate=(
            f"<b>{name}</b><br>"
            f"{BUILDING_INFO.get(name, 'City building')}<br>"
            f"Illustrative height: {height:.1f} units"
            "<extra></extra>"
        ),
        showlegend=False
    ))

    # Fine architectural edges make the blocks easier to read in 3D.
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),
        (4, 5), (5, 6), (6, 7), (7, 4),
        (0, 4), (1, 5), (2, 6), (3, 7)
    ]
    for a, b in edges:
        fig.add_trace(go.Scatter3d(
            x=[vx[a], vx[b]], y=[vy[a], vy[b]], z=[vz[a], vz[b]],
            mode="lines",
            line=dict(color=edge_color, width=2 if selected else 1),
            hoverinfo="skip",
            showlegend=False
        ))

    # Warm window lights in night mode.
    if night:
        wx, wy, wz = [], [], []
        levels = max(1, int(height * 1.35))
        for level in range(levels):
            z = 0.42 + level * 0.62
            if z < z1:
                wx.extend([x0 - 0.012, x1 + 0.012, x0 - 0.012, x1 + 0.012])
                wy.extend([y - depth * 0.22, y - depth * 0.22,
                           y + depth * 0.22, y + depth * 0.22])
                wz.extend([z, z, z, z])

        fig.add_trace(go.Scatter3d(
            x=wx, y=wy, z=wz,
            mode="markers",
            marker=dict(size=3, color="#ffd66b", opacity=.95),
            hoverinfo="skip",
            showlegend=False
        ))

    # Name label floats just above the roof.
    fig.add_trace(go.Scatter3d(
        x=[x], y=[y], z=[z1 + 0.18],
        mode="text",
        text=[name],
        textfont=dict(color="#e1f6ff", size=8),
        hoverinfo="skip",
        showlegend=False
    ))


# ============================================================
# 7. INTERACTIVE 3D NETWORK
# ============================================================


def create_network_3d(
    pressures=None,
    highlighted_node=None,
    view_mode="Both",
    show_roads=True,
    show_buildings=True,
    show_green=True,
    night=False,
    flow_values=None,
    flow_step=0,
    selected_building=None
):
    """Build the interactive illustrative city and hydraulic network.

    Plotly supports camera rotation, zoom and pan. Building selection is
    controlled through the dashboard selector and highlighted in this view.
    """
    pressures = pressures or base_pressures
    flow_values = flow_values or base_flows

    fig = go.Figure()
    bg = "#030914" if night else "#071522"
    ground = "#101e2a" if night else "#183344"
    underground_z = -1.35

    # --------------------------- SURFACE ---------------------------
    if view_mode in ("Both", "Surface"):
        fig.add_trace(go.Mesh3d(
            x=[-3.2, 9.0, 9.0, -3.2],
            y=[-5.2, -5.2, 5.2, 5.2],
            z=[0, 0, 0, 0],
            i=[0, 0], j=[1, 2], k=[2, 3],
            color=ground, opacity=0.98,
            hoverinfo="skip", showlegend=False
        ))

        # Subtle city-block grid.
        if show_roads:
            for y in [-4, -2, 0, 2, 4]:
                fig.add_trace(go.Scatter3d(
                    x=[-3.1, 9.0], y=[y, y], z=[0.035, 0.035],
                    mode="lines",
                    line=dict(color="#506b7e" if not night else "#344b60", width=8),
                    hoverinfo="skip", showlegend=False
                ))
                # Dashed centre markings.
                for x0 in [-2.8, -0.8, 1.2, 3.2, 5.2, 7.2]:
                    fig.add_trace(go.Scatter3d(
                        x=[x0, x0 + 0.9], y=[y, y], z=[0.052, 0.052],
                        mode="lines",
                        line=dict(color="#a6bdc8", width=2, dash="dash"),
                        hoverinfo="skip", showlegend=False
                    ))

            for x in [-2, 0, 2, 4, 6, 8]:
                fig.add_trace(go.Scatter3d(
                    x=[x, x], y=[-5.1, 5.1], z=[0.04, 0.04],
                    mode="lines",
                    line=dict(color="#506b7e" if not night else "#344b60", width=7),
                    hoverinfo="skip", showlegend=False
                ))

        # Green spaces as small landscaped plots with tree markers.
        if show_green:
            for gx, gy in [(-0.8, 1.9), (5.5, 1.9), (1.5, -1.9), (7, -1.9)]:
                fig.add_trace(go.Mesh3d(
                    x=[gx - .48, gx + .48, gx + .48, gx - .48],
                    y=[gy - .42, gy - .42, gy + .42, gy + .42],
                    z=[.065, .065, .065, .065],
                    i=[0, 0], j=[1, 2], k=[2, 3],
                    color="#17684f", opacity=.95,
                    hovertemplate="Urban green space<extra></extra>",
                    showlegend=False
                ))
                # Tree trunks.
                fig.add_trace(go.Scatter3d(
                    x=[gx, gx], y=[gy, gy], z=[.12, .42],
                    mode="lines",
                    line=dict(color="#8c6a45", width=4),
                    hoverinfo="skip", showlegend=False
                ))
                fig.add_trace(go.Scatter3d(
                    x=[gx], y=[gy], z=[.55],
                    mode="markers",
                    marker=dict(size=10, color="#20b981", symbol="circle"),
                    hovertemplate="Tree / green space<extra></extra>",
                    showlegend=False
                ))

        if show_buildings:
            for x, y, w, d, h, name, kind in BUILDINGS:
                add_building(
                    fig, x, y, w, d, h, name,
                    "#28536b" if h <= 3 else "#346b83",
                    night,
                    selected=(name == selected_building)
                )

            add_building(
                fig, -2, 0, 1, 1, 1.3,
                "Water Treatment Facility", "#a27a34",
                night,
                selected=(selected_building == "Water Treatment Facility")
            )

    # ---------------------- UNDERGROUND NETWORK --------------------
    if view_mode in ("Both", "Underground"):
        for start_node, end_node, pipe_name in pipes:
            x1, y1, _ = nodes[start_node]
            x2, y2, _ = nodes[end_node]
            flow = float(flow_values.get(pipe_name, 0.0))
            magnitude = abs(flow)

            if flow < 0:
                x1, x2 = x2, x1
                y1, y2 = y2, y1

            # Outer glow and inner pipe.
            fig.add_trace(go.Scatter3d(
                x=[x1, x2], y=[y1, y2],
                z=[underground_z, underground_z],
                mode="lines",
                line=dict(color="#087f9b", width=16 if pipe_name == "P1" else 12),
                hoverinfo="skip", showlegend=False
            ))
            fig.add_trace(go.Scatter3d(
                x=[x1, x2], y=[y1, y2],
                z=[underground_z + .035, underground_z + .035],
                mode="lines",
                line=dict(color="#28d9ee", width=8 if pipe_name == "P1" else 6),
                name=pipe_name,
                hovertemplate=(
                    f"<b>{pipe_name}</b><br>{start_node} → {end_node}<br>"
                    f"Flow: {flow:.3f} L/s<extra></extra>"
                ),
                showlegend=False
            ))

            # Moving particles: the frame slider changes their position.
            speed = 0.035 + min(magnitude / 20, 1) * 0.13
            particle_x, particle_y, particle_z, particle_sizes = [], [], [], []
            for i in range(4):
                t = (flow_step * speed + i * .25) % 1.0
                particle_x.append(x1 + (x2 - x1) * t)
                particle_y.append(y1 + (y2 - y1) * t)
                particle_z.append(underground_z + .13)
                particle_sizes.append(5 + min(magnitude, 20) * .25)

            fig.add_trace(go.Scatter3d(
                x=particle_x, y=particle_y, z=particle_z,
                mode="markers",
                marker=dict(
                    size=particle_sizes, color="#ffffff",
                    line=dict(color="#28d9ee", width=3), opacity=1
                ),
                hovertemplate=f"<b>{pipe_name} flow</b><br>{flow:.3f} L/s<extra></extra>",
                showlegend=False
            ))

        # Junctions and pressure-coded markers.
        nx, ny, nz, colors, labels, hover, marker_sizes = [], [], [], [], [], [], []
        for node_name, (x, y, _) in nodes.items():
            nx.append(x); ny.append(y); nz.append(underground_z + .02)
            labels.append(node_name)

            if node_name == "R1":
                colors.append("#ffc857")
                hover.append("<b>Reservoir R1</b><br>Source head: 100 m")
                marker_sizes.append(14)
            else:
                pressure = float(pressures.get(node_name, 0))
                if node_name == highlighted_node:
                    colors.append("#ff304f"); marker_sizes.append(19)
                elif pressure >= 88:
                    colors.append("#19d3ae"); marker_sizes.append(13)
                elif pressure >= 85:
                    colors.append("#ffc857"); marker_sizes.append(13)
                else:
                    colors.append("#ff8c42"); marker_sizes.append(13)
                hover.append(
                    f"<b>{node_name}</b><br>Pressure: {pressure:.2f} m"
                    + ("<br>⚠ INCIDENT LOCATION" if node_name == highlighted_node else "")
                )

        if highlighted_node in nodes:
            hx, hy, _ = nodes[highlighted_node]
            fig.add_trace(go.Scatter3d(
                x=[hx], y=[hy], z=[underground_z + .04],
                mode="markers",
                marker=dict(size=31, color="#ff304f", opacity=.20),
                hoverinfo="skip", showlegend=False
            ))

        fig.add_trace(go.Scatter3d(
            x=nx, y=ny, z=nz,
            mode="markers+text",
            text=labels, textposition="top center",
            marker=dict(size=marker_sizes, color=colors,
                        line=dict(color="#eaf8ff", width=2)),
            hovertext=hover, hoverinfo="text",
            showlegend=False
        ))

    # ----------------------------- SCENE ----------------------------
    zrange = (
        [0, 5.8] if view_mode == "Surface"
        else [-2.0, .25] if view_mode == "Underground"
        else [-2.0, 5.8]
    )
    fig.update_layout(
        height=680,
        paper_bgcolor=bg,
        plot_bgcolor=bg,
        font=dict(color="#d9f4ff", family="Inter", size=10),
        margin=dict(l=0, r=0, t=12, b=0),
        scene=dict(
            bgcolor=bg,
            xaxis=dict(visible=False, range=[-3.3, 9.2]),
            yaxis=dict(visible=False, range=[-5.3, 5.3]),
            zaxis=dict(visible=False, range=zrange),
            aspectmode="manual",
            aspectratio=dict(x=1.55, y=1.25, z=.72),
            camera=dict(eye=dict(x=1.65, y=1.65, z=1.15))
        ),
        showlegend=False
    )
    return fig


# ============================================================
# 8. HYDRAULIC SIMULATION
# ============================================================


def run_hydraulic_simulation(
    demand_multiplier=1.0,
    leak_junction=None,
    leak_coefficient=0.0
):
    import wntr
    from src.simulation.build_network import build_network
    from src.ml.predict import predict_leak

    def simulate(with_leak):
        wn = build_network()

        for junction, demand in base_demands.items():
            wn.get_node(
                junction
            ).demand_timeseries_list[0].base_value = (
                demand * demand_multiplier
            )

        if with_leak and leak_junction:
            wn.get_node(
                leak_junction
            ).emitter_coefficient = leak_coefficient

        result = wntr.sim.EpanetSimulator(wn).run_sim()

        pressure = result.node["pressure"].iloc[0]
        flow = result.link["flowrate"].iloc[0]

        return (
            {j: float(pressure[j]) for j in base_demands},
            {name: float(flow[name]) * 1000 for _, _, name in pipes}
        )

    # ========================================================
    # 1. RUN HYDRAULIC SIMULATIONS
    # ========================================================

    healthy_p, healthy_f = simulate(False)
    current_p, current_f = simulate(bool(leak_junction))

    # ========================================================
    # 2. CALCULATE LEAK IMPACT
    # ========================================================

    leak_lps = max(current_f["P1"] - healthy_f["P1"], 0)

    supply_pct = (
        (current_f["P1"] - healthy_f["P1"]) / healthy_f["P1"] * 100
        if healthy_f["P1"] else 0
    )

    # ========================================================
    # 3. PREPARE ML INPUT
    # ========================================================

    sensor_data = {
        "pressure_J1_m": current_p["J1"],
        "pressure_J2_m": current_p["J2"],
        "pressure_J3_m": current_p["J3"],
        "pressure_J4_m": current_p["J4"],

        "flow_P1_Lps": current_f["P1"],
        "flow_P2_Lps": current_f["P2"],
        "flow_P3_Lps": current_f["P3"],
        "flow_P4_Lps": current_f["P4"],
        "flow_P5_Lps": current_f["P5"],

        "demand_multiplier_J1": demand_multiplier,
        "demand_multiplier_J2": demand_multiplier,
        "demand_multiplier_J3": demand_multiplier,
        "demand_multiplier_J4": demand_multiplier
    }

    # ========================================================
    # 4. RUN ML PREDICTION
    # ========================================================

    ml_prediction = predict_leak(sensor_data)

    # ========================================================
    # 5. RETURN RESULTS
    # ========================================================

    return {
        "healthy_pressure": healthy_p,
        "healthy_flow": healthy_f,

        "pressure": current_p,
        "flow": current_f,

        "leakage": leak_lps,
        "supply_pct": supply_pct,

        "pressure_delta": {
            j: current_p[j] - healthy_p[j]
            for j in base_demands
        },

        "flow_delta": {
            p: current_f[p] - healthy_f[p]
            for p in healthy_f
        },

        "ml_prediction": ml_prediction
    }



# ============================================================
# 9. SIMULATION REPORT
# ============================================================

def show_simulation_report(result, leak_junction, severity, demand_multiplier):
    """Display the hydraulic result, 3D incident view and comparison charts."""
    pressure = result["pressure"]
    flow = result["flow"]

    section("Simulation performance")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Estimated leakage", f"{result['leakage']:.3f} L/s")
    c2.metric(
        "Reservoir supply",
        f"{flow['P1']:.3f} L/s",
        f"{result['supply_pct']:+.2f}% vs healthy",
        delta_color="inverse"
    )
    c3.metric("Minimum pressure", f"{min(pressure.values()):.2f} m")
    c4.metric("Demand multiplier", f"{demand_multiplier:.2f}x")

    st.caption(
        "Leakage is estimated as the additional reservoir supply compared "
        "with a healthy run at the same demand. This assumes one source and "
        "no other unmodelled outflows."
    )

    section("Hydraulic digital twin")
    flow_frame = st.slider(
        "Water-flow particle position",
        min_value=0, max_value=20, value=6,
        key="simulation_report_flow_frame"
    )
    st.plotly_chart(
        create_network_3d(
            pressures=pressure,
            highlighted_node=leak_junction,
            flow_values=flow,
            flow_step=flow_frame
        ),
        use_container_width=True,
        config={"displayModeBar": True, "scrollZoom": True, "displaylogo": False},
        key="simulation_report_network"
    )

    pressure_df = pd.DataFrame({
        "Junction": list(pressure),
        "Healthy (m)": [result["healthy_pressure"][j] for j in pressure],
        "Current (m)": [pressure[j] for j in pressure],
        "Change (m)": [result["pressure_delta"][j] for j in pressure]
    })
    flow_df = pd.DataFrame({
        "Pipe": list(flow),
        "Healthy (L/s)": [result["healthy_flow"][pname] for pname in flow],
        "Current (L/s)": [flow[pname] for pname in flow],
        "Change (L/s)": [result["flow_delta"][pname] for pname in flow]
    })

    left, right = st.columns(2)
    with left:
        long_pressure = pressure_df.melt(
            "Junction", var_name="Scenario", value_name="Pressure (m)"
        )
        fig = px.bar(
            long_pressure, x="Junction", y="Pressure (m)",
            color="Scenario", barmode="group",
            color_discrete_sequence=["#64748b", "#28d9ee"],
            title="Junction pressure comparison"
        )
        st.plotly_chart(chart_theme(fig), use_container_width=True)
    with right:
        long_flow = flow_df.melt(
            "Pipe", var_name="Scenario", value_name="Flow (L/s)"
        )
        fig = px.bar(
            long_flow, x="Pipe", y="Flow (L/s)",
            color="Scenario", barmode="group",
            color_discrete_sequence=["#64748b", "#20d6a0"],
            title="Pipeline flow comparison"
        )
        st.plotly_chart(chart_theme(fig), use_container_width=True)

    with st.expander("Detailed hydraulic reports"):
        st.markdown("**Junction pressures**")
        st.dataframe(pressure_df.round(4), use_container_width=True, hide_index=True)
        st.markdown("**Pipeline flows**")
        st.dataframe(flow_df.round(4), use_container_width=True, hide_index=True)

    if leak_junction:
        worst = min(result["pressure_delta"], key=result["pressure_delta"].get)
        st.warning(
            f"{severity} leak introduced at {leak_junction}. "
            f"Estimated additional supply: {result['leakage']:.3f} L/s. "
            f"Largest pressure reduction: {worst}."
        )
    else:
        st.success("Healthy network scenario. No artificial leak was introduced.")


# ============================================================
# 10. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("## 💧 WORLDSIM")
    st.caption("NEXUS // INFRASTRUCTURE INTELLIGENCE")
    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Command Centre",
            "3D Network Explorer",
            "Demand Intelligence",
            "Leak Detection",
            "Leak Localisation",
            "Scenario Simulator",
            "Leak Investigation",
            "Mission Control"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")
    st.markdown(":green[● SIMULATION ENVIRONMENT READY]")

    st.caption("WorldSim Digital Twin | Version 4.0")
    st.caption("Synthetic simulation data")

    st.divider()

    st.caption("NETWORK CONFIGURATION")
    st.caption("5 nodes · 5 pipelines")
    st.caption("1 reservoir · 4 junctions")


# ============================================================
# 11. COMMAND CENTRE
# ============================================================

if page == "Command Centre":

    hero(
        "WORLDSIM NEXUS",
        "An intelligent digital twin for water infrastructure monitoring, "
        "hydraulic simulation, demand forecasting and leak investigation.",
        "INTELLIGENT WATER INFRASTRUCTURE"
    )

    # High-level network KPIs.
    section("Network overview")
    cols = st.columns(4)
    cards = [
        ("NETWORK NODES", "05", "1 reservoir + 4 junctions"),
        ("PIPELINES", "05", "Connected hydraulic links"),
        ("TOTAL DEMAND", "18.0 L/s", "Baseline demand"),
        ("SOURCE HEAD", "100 m", "Reservoir R1")
    ]
    for col, (label, value, note) in zip(cols, cards):
        with col:
            metric_card(label, value, note)

    section("Live digital twin")

    control_a, control_b, control_c, control_d = st.columns([1.1, 1, 1, 1.5])
    with control_a:
        mode = st.selectbox(
            "Network layer", ["Both", "Surface", "Underground"], key="cc_view"
        )
    with control_b:
        night = st.toggle("Night ambience", key="cc_night")
    with control_c:
        cc_show_roads = st.toggle("Roads", value=True, key="cc_roads")
    with control_d:
        flow_step = st.slider(
            "Flow particle frame", 0, 20, 6, key="cc_flow"
        )

    city_left, intel_right = st.columns([2.25, 1], gap="large")

    with city_left:
        st.plotly_chart(
            create_network_3d(
                view_mode=mode,
                night=night,
                show_roads=cc_show_roads,
                show_buildings=True,
                show_green=True,
                flow_step=flow_step
            ),
            use_container_width=True,
            config={
                "displayModeBar": True,
                "scrollZoom": True,
                "displaylogo": False,
                "responsive": True
            },
            key="cc_network"
        )
        st.caption(
            "Drag to rotate · scroll to zoom · right-click/trackpad drag to pan. "
            "Building and road geometry is illustrative; hydraulic calculations "
            "apply to the five-node, five-pipe WNTR model."
        )

    with intel_right:
        st.markdown(
            """
            <div class="command-panel">
                <div class="command-kicker">System monitor</div>
                <div class="command-heading"><span class="small-live-dot"></span>Digital twin online</div>
                <div class="command-muted">Baseline hydraulic state · synthetic model</div>
                <div class="signal-row"><span>Reservoir R1</span><span class="signal-value">100.0 m head</span></div>
                <div class="signal-row"><span>Network demand</span><span class="signal-value">18.00 L/s</span></div>
                <div class="signal-row"><span>Minimum junction pressure</span><span class="signal-value">84.58 m</span></div>
                <div class="signal-row"><span>Hydraulic links</span><span class="signal-value">5 active</span></div>
                <div class="signal-row"><span>Incident state</span><span class="signal-value" style="color:#20d6a0">No active incident</span></div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("")
        st.markdown("### Pressure profile")
        st.caption("Baseline junction pressure readings")
        for junction_name, pressure_value in base_pressures.items():
            st.write(f"**{junction_name}** · {pressure_value:.2f} m")
            st.progress(min(max(pressure_value / 100, 0), 1))

    section("Hydraulic performance")
    left, right = st.columns(2)
    with left:
        pressure_fig = px.bar(
            pd.DataFrame({
                "Junction": list(base_pressures),
                "Pressure (m)": list(base_pressures.values())
            }),
            x="Junction", y="Pressure (m)", text_auto=".2f",
            title="Baseline junction pressures"
        )
        pressure_fig.update_traces(marker_color="#28d9ee")
        st.plotly_chart(chart_theme(pressure_fig), use_container_width=True)
    with right:
        flow_fig = px.bar(
            pd.DataFrame({
                "Pipeline": list(base_flows),
                "Flow (L/s)": list(base_flows.values())
            }),
            x="Pipeline", y="Flow (L/s)", text_auto=".2f",
            title="Baseline pipeline flows"
        )
        flow_fig.update_traces(marker_color="#20d6a0")
        st.plotly_chart(chart_theme(flow_fig), use_container_width=True)

    # Emergency response controls remain connected to the existing WNTR + ML path.
    section("Emergency response centre")
    st.markdown(
        '<div class="panel"><b>Incident simulation</b><br>'
        '<span style="color:#91aabe;font-size:12px">'
        'Configure a simulated leak and evaluate the hydraulic and ML response.'
        '</span></div>',
        unsafe_allow_html=True
    )

    ec1, ec2, ec3 = st.columns(3)
    with ec1:
        emergency_node = st.selectbox(
            "Suspected leak junction", ["J1", "J2", "J3", "J4"], key="cc_em_node"
        )
    with ec2:
        emergency_severity = st.selectbox(
            "Incident severity",
            ["Low", "Medium", "High", "Very High"],
            index=3, key="cc_em_sev"
        )
    with ec3:
        emergency_demand = st.selectbox(
            "Demand condition", ["Normal", "Elevated", "Peak"], key="cc_em_dem"
        )

    if st.button("🚨 SIMULATE CITY EMERGENCY", use_container_width=True):
        try:
            multiplier = {"Normal": 1.0, "Elevated": 1.2, "Peak": 1.5}[emergency_demand]
            coefficient = {
                "Low": 0.000025, "Medium": 0.00005,
                "High": 0.000075, "Very High": 0.0001
            }[emergency_severity]

            with st.spinner("Running healthy and incident WNTR simulations..."):
                st.session_state.last_emergency = run_hydraulic_simulation(
                    multiplier, emergency_node, coefficient
                )

            st.session_state.emergency_meta = (
                emergency_node, emergency_severity, emergency_demand, multiplier
            )
            st.success("Emergency simulation completed.")
        except Exception as exc:
            st.error(f"Emergency simulation failed: {exc}")

    if st.session_state.last_emergency and st.session_state.emergency_meta:
        node, severity, demand_label, multiplier = st.session_state.emergency_meta
        with st.expander("View emergency incident report", expanded=True):
            st.success(
                f"Simulated {severity} leak at {node} under {demand_label.lower()} demand."
            )
            show_simulation_report(
                st.session_state.last_emergency, node, severity, multiplier
            )


# ============================================================
# 12. 3D NETWORK EXPLORER
# ============================================================

elif page == "3D Network Explorer":

    hero(
        "CITY EXPLORER",
        "Inspect buildings, explore underground infrastructure "
        "and investigate individual network components.",
        "INTERACTIVE DIGITAL TWIN"
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        view = st.selectbox(
            "Network layer",
            ["Both", "Surface", "Underground"]
        )

    with c2:
        night = st.toggle("Night mode")

    with c3:
        selected_node = st.selectbox(
            "Highlight junction",
            ["None", "J1", "J2", "J3", "J4"]
        )

    section("City display settings")

    l1, l2, l3, l4 = st.columns(4)

    with l1:
        roads = st.checkbox("Show roads", True, disabled=view == "Underground")

    with l2:
        buildings = st.checkbox("Show buildings", True, disabled=view == "Underground")

    with l3:
        green = st.checkbox("Show green spaces", True, disabled=view == "Underground")

    with l4:
        flow_step = st.slider("Flow frame", 0, 10, 0)

    selected_building = st.selectbox(
        "Highlight a building",
        ["None"] + list(BUILDING_INFO.keys())
    )

    st.plotly_chart(
        create_network_3d(
            highlighted_node=None if selected_node == "None" else selected_node,
            view_mode=view,
            show_roads=roads,
            show_buildings=buildings,
            show_green=green,
            night=night,
            flow_step=flow_step,
            selected_building=None if selected_building == "None" else selected_building
        ),
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True,
            "displaylogo": False,
            "responsive": True
        },
        key="explorer_3d"
    )

    st.caption(
        "Drag to rotate · scroll to zoom · right-click/trackpad drag to pan. "
        "Use the building selector to highlight a city object. Flow particles "
        "are a visual animation, not a transient hydraulic simulation."
    )

    section("Object inspector")

    object_names = (
        ["R1", "J1", "J2", "J3", "J4",
         "P1", "P2", "P3", "P4", "P5"]
        + list(BUILDING_INFO)
    )

    obj = st.selectbox("Select a network or city object", object_names)

    if obj in nodes:
        if obj == "R1":
            st.info("**Reservoir R1** — source node with configured head of 100 m.")
        else:
            a, b = st.columns(2)
            a.metric(f"{obj} pressure", f"{base_pressures[obj]:.2f} m")
            b.metric(f"{obj} base demand", f"{base_demands[obj] * 1000:.2f} L/s")

    elif obj in [p[2] for p in pipes]:
        item = next(p for p in pipes if p[2] == obj)
        a, b = st.columns(2)
        a.metric("Baseline flow", f"{base_flows[obj]:.3f} L/s")
        b.metric("Pipe connection", f"{item[0]} → {item[1]}")

    else:
        st.info(
            f"**{obj}** — {BUILDING_INFO[obj]} "
            "This is an illustrative city element, not a separate "
            "hydraulic consumer in the current model."
        )

    section("Junction pressure snapshot")

    cols = st.columns(4)
    for col, junction in zip(cols, base_pressures):
        with col:
            col.metric(junction, f"{base_pressures[junction]:.2f} m")


# ============================================================
# 13. DEMAND INTELLIGENCE
# ============================================================

elif page == "Demand Intelligence":

    hero(
        "DEMAND INTELLIGENCE",
        "Explore historical demand patterns, the next 24-hour forecast "
        "and the hydraulic response to changing demand.",
        "PREDICTIVE ANALYTICS"
    )

    if (
        not forecast_data.empty
        and {"timestamp", "total_demand_m3s"}.issubset(forecast_data.columns)
    ):
        demand_history = forecast_data.copy()
        demand_history["timestamp"] = pd.to_datetime(demand_history["timestamp"])

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=demand_history["timestamp"],
            y=demand_history["total_demand_m3s"] * 1000,
            mode="lines",
            name="Historical demand",
            line=dict(color="#28d9ee", width=3),
            fill="tozeroy",
            fillcolor="rgba(40,217,238,.08)"
        ))

        fig.update_layout(
            title="Historical water demand",
            xaxis_title="Time",
            yaxis_title="Demand (L/s)"
        )
        st.plotly_chart(chart_theme(fig, 400), use_container_width=True)
    else:
        st.warning("Synthetic demand dataset not found or required columns are missing.")

    section("Next 24 hours forecast")

    if not forecast_24.empty:
        forecast_display = forecast_24.copy()

        if "timestamp" in forecast_display:
            forecast_display["timestamp"] = pd.to_datetime(forecast_display["timestamp"])

        demand_column = (
            "predicted_total_demand_m3s"
            if "predicted_total_demand_m3s" in forecast_display
            else None
        )

        if demand_column:
            fig = px.line(
                forecast_display,
                x="timestamp",
                y=demand_column,
                markers=True,
                title="Recursive demand forecast"
            )
            fig.update_traces(
                line_color="#20d6a0",
                line_width=3,
                marker_size=7
            )
            st.plotly_chart(chart_theme(fig, 400), use_container_width=True)
            with st.expander("View forecast data"):
                st.dataframe(forecast_display, use_container_width=True)
        else:
            st.warning("Forecast file does not contain predicted_total_demand_m3s.")
    else:
        st.warning("24-hour forecast file not found.")

    section("Forecast-driven hydraulic simulation")

    if not hydraulic_data.empty:
        hydraulic_display = hydraulic_data.copy()

        if "timestamp" in hydraulic_display:
            hydraulic_display["timestamp"] = pd.to_datetime(hydraulic_display["timestamp"])

        junction = st.selectbox(
            "Select junction pressure",
            ["J1", "J2", "J3", "J4"]
        )

        pressure_column = f"pressure_{junction}_m"

        if pressure_column in hydraulic_display:
            fig = px.line(
                hydraulic_display,
                x="timestamp",
                y=pressure_column,
                markers=True,
                title=f"Hydraulic pressure — {junction}"
            )
            fig.update_traces(
                line_color="#ffbd59",
                line_width=3,
                marker_size=6
            )
            st.plotly_chart(chart_theme(fig, 380), use_container_width=True)
        else:
            st.warning(f"Column {pressure_column} not found.")
    else:
        st.warning("Hydraulic forecast results not found.")


# ============================================================
# 14. LEAK DETECTION
# ============================================================

elif page == "Leak Detection":

    hero(
        "LEAK DETECTION",
        "Inspect the simulated sensor dataset and understand "
        "the distribution of healthy and leak scenarios.",
        "NETWORK ANOMALY ANALYSIS"
    )

    if not ml_data.empty and "label" in ml_data:
        counts = ml_data["label"].value_counts()

        c1, c2, c3 = st.columns(3)

        c1.metric("Total scenarios", len(ml_data))
        c2.metric("Leak scenarios", int(counts.get("leak", 0)))
        c3.metric("Healthy scenarios", int(counts.get("healthy", 0)))

        section("Scenario distribution")

        fig = px.pie(
            names=counts.index,
            values=counts.values,
            hole=.62,
            color_discrete_sequence=["#28d9ee", "#ff8c42"]
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )
        st.plotly_chart(chart_theme(fig, 420), use_container_width=True)

        section("Sensor dataset")

        search_columns = st.multiselect(
            "Choose columns to display",
            list(ml_data.columns),
            default=list(ml_data.columns[:min(8, len(ml_data.columns))])
        )

        if search_columns:
            st.dataframe(
                ml_data[search_columns].head(30),
                use_container_width=True,
                hide_index=True
            )
    else:
        st.warning("ML dataset not found or missing label column.")


# ============================================================
# 15. LEAK LOCALISATION
# ============================================================

elif page == "Leak Localisation":

    hero(
        "LEAK LOCALISATION",
        "Explore the junctions used in simulated leak scenarios "
        "and inspect their scenario records.",
        "SPATIAL INCIDENT ANALYSIS"
    )

    if (
        not scenario_data.empty
        and {"leak_location", "label"}.issubset(scenario_data.columns)
    ):
        leaks = scenario_data[
            scenario_data["label"] == "leak"
        ].copy()

        counts = leaks["leak_location"].value_counts()

        section("Leak distribution by junction")

        fig = px.bar(
            x=counts.index,
            y=counts.values,
            labels={"x": "Leak junction", "y": "Number of scenarios"},
            text=counts.values
        )
        fig.update_traces(
            marker_color="#ff8c42",
            textposition="outside"
        )
        st.plotly_chart(chart_theme(fig, 380), use_container_width=True)

        selected = st.selectbox(
            "Inspect leak location",
            ["J1", "J2", "J3", "J4"]
        )

        st.plotly_chart(
            create_network_3d(highlighted_node=selected),
            use_container_width=True
        )

        st.caption(
            "The highlighted junction represents the selected scenario location, "
            "not a live ML prediction."
        )

        section(f"Scenario records — {selected}")

        st.dataframe(
            leaks[leaks["leak_location"] == selected].head(20),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning("Localisation scenario dataset not found or missing required columns.")


# ============================================================
# 16. SCENARIO SIMULATOR
# ============================================================

elif page == "Scenario Simulator":

    hero(
        "HYDRAULIC SIMULATOR",
        "Change network demand, introduce artificial leaks and "
        "compare the hydraulic response with a healthy baseline.",
        "WORLDSIM INTELLIGENCE LAB"
    )

    section("Configure simulation")

    a, b = st.columns(2)

    with a:
        demand = st.slider(
            "Network demand multiplier",
            .5, 1.5, 1.0, .05,
            key="sim_demand"
        )

    with b:
        leak_on = st.toggle(
            "Introduce a leak",
            False,
            key="sim_leak_on"
        )

    c, d = st.columns(2)

    with c:
        junction = st.selectbox(
            "Leak junction",
            ["J1", "J2", "J3", "J4"],
            disabled=not leak_on,
            key="sim_junction"
        )

    with d:
        severity = st.select_slider(
            "Leak severity",
            ["Low", "Medium", "High", "Very High"],
            value="Medium",
            disabled=not leak_on,
            key="sim_severity"
        )

    coefficients = {
        "Low": .000025,
        "Medium": .000050,
        "High": .000075,
        "Very High": .000100
    }

    if st.button("▶ RUN HYDRAULIC SIMULATION", use_container_width=True):
        try:
            with st.spinner("Running WNTR hydraulic simulations..."):
                result = run_hydraulic_simulation(
                    demand,
                    junction if leak_on else None,
                    coefficients[severity] if leak_on else 0
                )

            st.session_state.last_scenario = (
                result,
                junction if leak_on else None,
                severity,
                demand
            )

            st.success("Hydraulic simulation completed.")

        except Exception as e:
            st.error(f"Simulation could not be completed: {e}")

    

    if st.session_state.last_scenario:

        result, location, old_severity, old_demand = (
            st.session_state.last_scenario
        )

        # Existing hydraulic report
        show_simulation_report(
            result,
            location,
            old_severity,
            old_demand
        )

        # ========================================================
        # ML INTELLIGENCE REPORT
        # ========================================================

        prediction = result.get("ml_prediction", {})

        st.markdown("---")

        section("AI Leak Intelligence")

        st.caption(
            "Machine learning predictions generated from "
            "the simulated hydraulic sensor measurements."
        )

        status = prediction.get("status", "Unknown")
        probability = prediction.get("leak_probability", 0)

        col1, col2 = st.columns(2)

        with col1:
            if status == "leak":
                st.error("LEAK DETECTED")
            else:
                st.success("NETWORK HEALTHY")

            st.metric(
                "Leak Probability",
                f"{probability * 100:.2f}%"
            )

        with col2:
            predicted_location = prediction.get("location")

            st.metric(
                "Predicted Junction",
                predicted_location if predicted_location else "None"
            )

            st.metric(
                "Simulation Demand",
                f"{old_demand:.2f}x"
            )

        # ========================================================
        # LOCALISATION CONFIDENCE
        # ========================================================

        location_probabilities = prediction.get(
            "location_probabilities"
        )

        if status == "leak" and location_probabilities:

            st.markdown("### Junction Localisation Confidence")

            for junction_name, confidence in (
                location_probabilities.items()
            ):

                st.write(
                    f"**{junction_name}** — {confidence * 100:.2f}%"
                )

                st.progress(float(confidence))

            st.info(
                f"The model identifies **{predicted_location}** "
                "as the most likely leak location."
            )

        elif status == "healthy":

            st.success(
                "The model did not detect a leak in the "
                "simulated network."
            )

        st.caption(
            "Predictions are model estimates based on simulated data, "
            "not measurements from a real water distribution network."
        )



# ============================================================
# 17. LEAK INVESTIGATION
# ============================================================

elif page == "Leak Investigation":

    hero(
        "LEAK INVESTIGATION",
        "Run a controlled incident, inspect its hydraulic impact "
        "and generate a downloadable incident report.",
        "INCIDENT RESPONSE SYSTEM"
    )

    section("Incident configuration")

    a, b, c = st.columns(3)

    with a:
        incident_node = st.selectbox(
            "Suspected junction",
            ["J1", "J2", "J3", "J4"],
            key="invest_node"
        )

    with b:
        incident_severity = st.selectbox(
            "Leak severity",
            ["Low", "Medium", "High", "Very High"],
            index=3,
            key="invest_sev"
        )

    with c:
        incident_demand = st.selectbox(
            "Demand level",
            ["Normal", "Elevated", "Peak"],
            key="invest_dem"
        )

    multiplier = {
        "Normal": 1.0,
        "Elevated": 1.2,
        "Peak": 1.5
    }[incident_demand]

    coefficient = {
        "Low": .000025,
        "Medium": .000050,
        "High": .000075,
        "Very High": .000100
    }[incident_severity]

    if st.button("🔴 START LEAK INVESTIGATION", use_container_width=True):
        try:
            with st.spinner("Comparing healthy and incident simulations..."):
                st.session_state.investigation_result = run_hydraulic_simulation(
                    multiplier,
                    incident_node,
                    coefficient
                )

            st.session_state.investigation_meta = (
                incident_node,
                incident_severity,
                incident_demand,
                multiplier
            )

            st.success("Investigation completed.")

        except Exception as e:
            st.error(f"Investigation failed: {e}")

    if st.session_state.investigation_result:

        result = st.session_state.investigation_result
        node, severity, demand_level, multiplier = st.session_state.investigation_meta

        section("Incident summary")

        x, y, z = st.columns(3)

        x.metric("Estimated leakage", f"{result['leakage']:.3f} L/s")
        y.metric("Supply increase", f"{result['supply_pct']:+.2f}%")

        worst = min(
            result["pressure_delta"],
            key=result["pressure_delta"].get
        )

        z.metric(
            "Most pressure-affected",
            worst,
            f"{result['pressure_delta'][worst]:+.3f} m"
        )

        st.plotly_chart(
            create_network_3d(
                pressures=result["pressure"],
                highlighted_node=node,
                flow_values=result["flow"],
                flow_step=5
            ),
            use_container_width=True
        )

        section("Response notes")

        st.write(f"- Investigated junction: **{node}**")
        st.write(f"- Leak severity: **{severity}**")
        st.write(f"- Demand condition: **{demand_level}** ({multiplier:.2f}x baseline)")
        st.write(f"- Additional reservoir supply: **{result['leakage']:.3f} L/s**")
        st.write(f"- Largest pressure reduction: **{worst}**")
        st.caption(
            "This is a simulated incident in a representative network, "
            "not a real utility alarm."
        )

        report = pd.DataFrame([{
            "junction": node,
            "severity": severity,
            "demand_condition": demand_level,
            "estimated_leakage_Lps": result["leakage"],
            "supply_increase_percent": result["supply_pct"],
            "most_affected_junction": worst,
            "pressure_change_m": result["pressure_delta"][worst]
        }])

        st.download_button(
            "⬇ Download incident report (CSV)",
            report.to_csv(index=False),
            file_name="worldsim_incident_report.csv",
            mime="text/csv"
        )


# ============================================================
# 18. MISSION CONTROL
# ============================================================

elif page == "Mission Control":

    hero(
        "MISSION CONTROL",
        "Test your understanding of hydraulic networks, "
        "pressure behaviour and leak detection.",
        "WORLD SIMULATION TRAINING"
    )

    score_col, done_col = st.columns(2)

    score_col.metric("Mission points", st.session_state.mission_score)
    done_col.metric(
        "Missions completed",
        len(st.session_state.completed_missions)
    )

    missions = {
        "Mission 01 — Find the lowest-pressure junction": {
            "question": "Which junction has the lowest baseline pressure?",
            "options": ["J1", "J2", "J3", "J4"],
            "answer": "J3",
            "explanation": (
                f"J3 has the lowest baseline pressure at "
                f"{base_pressures['J3']:.2f} m."
            )
        },
        "Mission 02 — Identify the main supply pipe": {
            "question": "Which pipe carries the reservoir's total baseline supply?",
            "options": ["P1", "P2", "P4", "P5"],
            "answer": "P1",
            "explanation": (
                "P1 connects reservoir R1 to J1 and carries "
                "approximately 18 L/s in the baseline scenario."
            )
        },
        "Mission 03 — Read the network demand": {
            "question": "What is the total baseline demand across J1–J4?",
            "options": ["9 L/s", "12 L/s", "18 L/s", "24 L/s"],
            "answer": "18 L/s",
            "explanation": (
                "0.005 + 0.004 + 0.006 + 0.003 = "
                "0.018 m³/s, or 18 L/s."
            )
        },
        "Mission 04 — Understand leak estimation": {
            "question": "How is additional leakage estimated?",
            "options": [
                "Pressure at J3 only",
                "Current P1 flow minus healthy P1 flow",
                "Total number of junctions",
                "Demand forecast error"
            ],
            "answer": "Current P1 flow minus healthy P1 flow",
            "explanation": (
                "The simulator compares reservoir supply between "
                "the current and healthy runs at the same demand multiplier."
            )
        }
    }

    mission = st.selectbox("Choose a mission", list(missions))
    selected_mission = missions[mission]

    st.markdown(f"### {mission}")
    st.write(selected_mission["question"])

    answer = st.radio(
        "Select your answer",
        selected_mission["options"],
        key="mission_answer"
    )

    if st.button("SUBMIT ANSWER"):

        if mission in st.session_state.completed_missions:
            st.info("You have already completed this mission.")

        elif answer == selected_mission["answer"]:
            st.session_state.mission_score += 100
            st.session_state.completed_missions.append(mission)
            st.success("Correct! +100 mission points.")
            st.info(selected_mission["explanation"])

        else:
            st.error("Not quite. Review the network values and try again.")

    if mission in st.session_state.completed_missions:
        st.caption("Mission completed.")
        st.info(selected_mission["explanation"])

    st.progress(
        len(st.session_state.completed_missions) / len(missions)
    )

    st.caption(
        f"{len(st.session_state.completed_missions)} "
        f"of {len(missions)} missions completed."
    )

    if st.button("Reset mission score"):
        st.session_state.mission_score = 0
        st.session_state.completed_missions = []
        st.rerun()


# ============================================================
# 19. FOOTER
# ============================================================

st.divider()

st.html("""
<div style="
    text-align:center;
    color:#66899f;
    font-size:11px;
    padding:20px;
    line-height:2;
">
    <b style="color:#28d9ee;letter-spacing:2px">WORLDSIM NEXUS</b>
    <br>
    AI-POWERED WATER INFRASTRUCTURE DIGITAL TWIN
    <br>
    Built with Python · Streamlit · Plotly · WNTR · Machine Learning
    <br>
    Synthetic simulation environment — not live municipal data.
</div>
""")
