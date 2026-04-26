import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import google.generativeai as genai
import plotly.express as px

# --- API CONFIGURATION ---
GEMINI_API_KEY = "AIzaSyCnOhxGF7i6C15JPwrjfjQ1cET6x10Z8Hc"
genai.configure(api_key=GEMINI_API_KEY)

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Tech Truth | Industrial Monitoring",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- INITIALIZE SESSION STATE ---
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if 'sustainability_data' not in st.session_state:
    st.session_state['sustainability_data'] = {
        'water_usage_lh': 5240.5,
        'water_ph': 7.2,
        'energy_kwh': 3850.0,
        'waste_kg': 1240.0,
        'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

if 'generated_report' not in st.session_state:
    st.session_state['generated_report'] = ""

INDUSTRY_SAMPLE_DATA = {
    'water_usage_lh': 5240.5,
    'water_ph': 8.8,
    'energy_kwh': 3850.0,
    'waste_kg': 1240.0,
    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

# ==========================================
# GLOBAL CSS
# ==========================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Barlow:wght@300;400;600&family=Barlow+Condensed:wght@700&display=swap');

/* ── Base ── */
html, body { background-color: #070d1a; }
* { font-family: 'Barlow', sans-serif; }

/* ── Hide ALL Streamlit chrome ── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header[data-testid="stHeader"] { display: none !important; }

/* ── Hide the sidebar collapse button (the keyboard_double_ text bug) ── */
button[data-testid="collapsedControl"],
[data-testid="collapsedControl"],
button[kind="header"],
.st-emotion-cache-1dp5vir,
[data-testid="stSidebarCollapseButton"],
section[data-testid="stSidebar"] > div:first-child > div:first-child button,
div[data-testid="stSidebarCollapsedControl"] {
    display: none !important;
    visibility: hidden !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    pointer-events: none !important;
}

/* ── Main content area ── */
.block-container {
    padding-top: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    padding-bottom: 2rem !important;
    max-width: 100% !important;
    background-color: transparent !important;
}

/* ── App bg ── */
.stApp {
    background-color: #070d1a !important;
}

/* ── Dashboard background image ── */
.stApp.dashboard-active {
    background-image: url('https://images.unsplash.com/photo-1518770660439-4636190af475?q=80&w=1920&auto=format&fit=crop');
    background-size: cover;
    background-position: center;
    background-attachment: fixed;
}

/* Dark overlay for dashboard bg */
.dashboard-overlay {
    position: fixed;
    inset: 0;
    background: linear-gradient(135deg, rgba(7,13,26,0.96) 0%, rgba(11,17,32,0.92) 50%, rgba(7,13,26,0.96) 100%);
    z-index: 0;
    pointer-events: none;
}

/* ── SIDEBAR ── */
section[data-testid="stSidebar"] {
    background: #0b1120 !important;
    border-right: 1px solid rgba(56,189,248,0.15) !important;
    z-index: 100 !important;
}
section[data-testid="stSidebar"] > div {
    background: #0b1120 !important;
}
/* Sidebar text */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #94a3b8 !important;
    font-family: 'Barlow', sans-serif !important;
}
/* Radio selected */
section[data-testid="stSidebar"] [data-baseweb="radio"] > div:first-child {
    background: rgba(56,189,248,0.15) !important;
    border-radius: 50% !important;
}

/* ── INPUTS ── */
.stTextInput > label,
.stNumberInput > label {
    color: #64748b !important;
    font-size: 0.72rem !important;
    letter-spacing: 3px !important;
    text-transform: uppercase !important;
    font-weight: 600 !important;
}
.stTextInput > div > div > input,
.stNumberInput > div > div > input {
    background: rgba(255,255,255,0.05) !important;
    border: 1px solid rgba(255,255,255,0.12) !important;
    border-radius: 4px !important;
    color: #f1f5f9 !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus {
    border-color: #38bdf8 !important;
    box-shadow: 0 0 0 1px rgba(56,189,248,0.5) !important;
}

/* ── BUTTONS ── */
.stButton > button[kind="primary"],
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #38bdf8, #0ea5e9) !important;
    color: #0f172a !important;
    border: none !important;
    border-radius: 3px !important;
    font-family: 'Barlow Condensed', sans-serif !important;
    font-size: 0.82rem !important;
    font-weight: 700 !important;
    letter-spacing: 3px !important;
    text-transform: uppercase !important;
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button:hover {
    background: linear-gradient(135deg, #0ea5e9, #0284c7) !important;
    transform: translateY(-1px) !important;
}
.stButton > button:not([kind="primary"]) {
    background: rgba(255,255,255,0.04) !important;
    color: #64748b !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 3px !important;
    font-family: 'Barlow', sans-serif !important;
    letter-spacing: 1px !important;
}
.stButton > button:not([kind="primary"]):hover {
    border-color: #38bdf8 !important;
    color: #38bdf8 !important;
    background: rgba(56,189,248,0.05) !important;
}

/* ── KPI CARDS ── */
.kpi-card {
    background: rgba(11,17,32,0.85);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(255,255,255,0.07);
    padding: 24px 22px 20px 22px;
    transition: all 0.25s ease;
    margin-bottom: 0;
    position: relative;
    overflow: hidden;
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(56,189,248,0.2), transparent);
}
.kpi-card:hover {
    background: rgba(56,189,248,0.06);
    border-color: rgba(56,189,248,0.3);
    transform: translateY(-4px);
    box-shadow: 0 8px 32px rgba(56,189,248,0.08);
}
.kpi-title {
    color: #475569;
    font-size: 0.6rem;
    text-transform: uppercase;
    letter-spacing: 3px;
    font-weight: 600;
    margin-bottom: 10px;
}
.kpi-value {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2.8rem;
    color: #f1f5f9;
    line-height: 1;
    letter-spacing: 1px;
}
.kpi-unit {
    font-size: 0.9rem;
    color: #475569;
    font-family: 'Barlow', sans-serif;
    font-weight: 400;
    letter-spacing: 1px;
    margin-left: 4px;
}
.kpi-status-ok {
    color: #22d3ee;
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 12px;
    display: flex;
    align-items: center;
    gap: 6px;
}
.kpi-status-alert {
    color: #f87171;
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    margin-top: 12px;
    display: flex;
    align-items: center;
    gap: 6px;
}

/* ── PAGE TITLES ── */
.page-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.2rem;
    letter-spacing: 4px;
    color: #f8fafc;
    line-height: 1;
    margin: 0;
}
.page-subtitle {
    font-size: 0.65rem;
    letter-spacing: 5px;
    text-transform: uppercase;
    color: #38bdf8;
    margin-bottom: 6px;
    font-weight: 600;
}
.accent-bar {
    height: 3px;
    width: 48px;
    background: linear-gradient(90deg, #38bdf8, #0ea5e9);
    margin: 14px 0 28px 0;
    border-radius: 2px;
}
.section-label {
    font-size: 0.6rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: #38bdf8;
    font-weight: 700;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(56,189,248,0.15);
}

/* ── RADIO ── */
.stRadio > label {
    color: #64748b !important;
    font-size: 0.7rem !important;
    letter-spacing: 2px !important;
    text-transform: uppercase !important;
}
.stRadio [data-baseweb="radio"] > div { color: #94a3b8 !important; }

/* ── METRICS (live page) ── */
[data-testid="stMetric"] {
    background: rgba(11,17,32,0.85) !important;
    backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 4px !important;
    padding: 20px !important;
}
[data-testid="stMetricLabel"] { color: #64748b !important; font-size: 0.7rem !important; letter-spacing: 2px !important; }
[data-testid="stMetricValue"] {
    font-family: 'Bebas Neue', sans-serif !important;
    font-size: 2.2rem !important;
    color: #f1f5f9 !important;
}

/* ── TEXT AREA ── */
.stTextArea textarea {
    background: rgba(255,255,255,0.03) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    color: #e2e8f0 !important;
    font-family: 'Barlow', sans-serif !important;
    font-size: 0.85rem !important;
    line-height: 1.7 !important;
}

/* ── INFO/SUCCESS banners ── */
.stInfo > div {
    background: rgba(56,189,248,0.08) !important;
    border: 1px solid rgba(56,189,248,0.2) !important;
    color: #94a3b8 !important;
    border-radius: 4px !important;
}
.stSuccess > div {
    background: rgba(34,211,238,0.08) !important;
    border: 1px solid rgba(34,211,238,0.2) !important;
    color: #94a3b8 !important;
}

/* ── LOGIN BG ── */
.login-bg-overlay {
    position: fixed;
    inset: 0;
    background-image: url('https://images.unsplash.com/photo-1635070041078-e363dbe005cb?q=80&w=1920&auto=format&fit=crop');
    background-size: cover;
    background-position: center top;
    filter: brightness(0.55) saturate(0.75);
    z-index: -2;
}
/* Gradient color wash over the bg */
.login-color-wash {
    position: fixed;
    inset: 0;
    z-index: -1;
    background: linear-gradient(
        120deg,
        rgba(7, 13, 26, 0.88) 0%,
        rgba(7, 13, 26, 0.70) 40%,
        rgba(2, 30, 50, 0.65) 70%,
        rgba(7, 13, 26, 0.85) 100%
    );
}
/* Right-side frosted image panel behind the form */
.login-right-panel {
    position: fixed;
    top: 0; right: 0; bottom: 0;
    width: 38%;
    background-image: url('https://images.unsplash.com/photo-1519389950473-47ba0277781c?q=80&w=800&auto=format&fit=crop');
    background-size: cover;
    background-position: center;
    filter: brightness(0.3) saturate(0.4);
    z-index: -1;
    border-left: 1px solid rgba(56,189,248,0.12);
}

/* ── Divider color ── */
hr { border-color: rgba(255,255,255,0.07) !important; }
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOGIN PAGE
# ==========================================
if not st.session_state['logged_in']:

    # Layered background: main image + color wash + right panel
    st.markdown("""
    <div class="login-bg-overlay"></div>
    <div class="login-color-wash"></div>
    <div class="login-right-panel"></div>
    """, unsafe_allow_html=True)

    # Nav bar
    st.markdown("""
    <div style="display:flex;align-items:center;justify-content:space-between;
        padding:4px 0 20px 0;border-bottom:1px solid rgba(255,255,255,0.06);margin-bottom:0;">
        <span style="font-family:'Bebas Neue',sans-serif;font-size:1.5rem;color:#38bdf8;letter-spacing:4px;">TECH TRUTH</span>
        <span style="display:flex;gap:32px;">
            <a href="#" style="color:#cbd5e1;text-decoration:none;font-size:0.72rem;font-weight:600;letter-spacing:2px;text-transform:uppercase;">Home</a>
            <a href="#" style="color:#38bdf8;text-decoration:none;font-size:0.72rem;font-weight:600;letter-spacing:2px;text-transform:uppercase;">Login</a>
            <a href="#" style="color:#cbd5e1;text-decoration:none;font-size:0.72rem;font-weight:600;letter-spacing:2px;text-transform:uppercase;">About</a>
            <a href="#" style="color:#cbd5e1;text-decoration:none;font-size:0.72rem;font-weight:600;letter-spacing:2px;text-transform:uppercase;">Contact</a>
        </span>
        <span style="font-size:0.72rem;color:#64748b;letter-spacing:1px;">📞 +91-022-555-0192</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, spacer, col_right = st.columns([5, 1, 3])

    with col_left:
        st.markdown("""
        <div style="padding-top:16px;">
            <div style="font-size:0.68rem;letter-spacing:5px;text-transform:uppercase;color:#38bdf8;font-weight:700;margin-bottom:12px;">
                Industrial IoT Platform
            </div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:5.5rem;line-height:0.92;color:#f8fafc;letter-spacing:2px;margin-bottom:28px;">
                SMART<br><span style="color:#38bdf8;">SUSTAIN</span><br>ABILITY
            </div>
            <div style="height:3px;width:48px;background:linear-gradient(90deg,#38bdf8,#0ea5e9);margin-bottom:28px;border-radius:2px;"></div>
            <div style="font-size:0.88rem;line-height:1.9;color:#94a3b8;max-width:380px;margin-bottom:44px;font-weight:300;">
                Real-time monitoring for water usage, energy consumption,
                and waste management. Empowering industries to stay compliant,
                reduce costs, and build a cleaner future.
            </div>
            <div style="display:flex;gap:36px;margin-bottom:40px;align-items:flex-start;">
                <div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:2.2rem;color:#38bdf8;line-height:1;">99.8%</div>
                    <div style="font-size:0.6rem;color:#475569;letter-spacing:2px;text-transform:uppercase;font-weight:600;margin-top:4px;">Uptime SLA</div>
                </div>
                <div style="width:1px;background:rgba(255,255,255,0.08);align-self:stretch;"></div>
                <div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:2.2rem;color:#38bdf8;line-height:1;">4</div>
                    <div style="font-size:0.6rem;color:#475569;letter-spacing:2px;text-transform:uppercase;font-weight:600;margin-top:4px;">Active Nodes</div>
                </div>
                <div style="width:1px;background:rgba(255,255,255,0.08);align-self:stretch;"></div>
                <div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:2.2rem;color:#38bdf8;line-height:1;">ISO</div>
                    <div style="font-size:0.6rem;color:#475569;letter-spacing:2px;text-transform:uppercase;font-weight:600;margin-top:4px;">14001 Ready</div>
                </div>
            </div>
            <div style="font-size:0.65rem;color:#334155;letter-spacing:2px;text-transform:uppercase;border-top:1px solid rgba(255,255,255,0.06);padding-top:20px;">
                Badlapur, Maharashtra &nbsp;·&nbsp; Industrial Zone, Sector 4
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown("""
        <div style="padding-top:16px;">
            <div style="font-size:0.62rem;letter-spacing:4px;text-transform:uppercase;color:#38bdf8;font-weight:700;margin-bottom:6px;">Secure Portal</div>
            <div style="font-family:'Bebas Neue',sans-serif;font-size:2.2rem;color:#f8fafc;letter-spacing:2px;margin-bottom:6px;">OPERATOR ACCESS</div>
            <div style="height:2px;width:36px;background:#38bdf8;margin-bottom:28px;border-radius:2px;"></div>
        </div>
        """, unsafe_allow_html=True)

        with st.form("login_form"):
            username = st.text_input("Employee Username", placeholder="Enter your ID")
            password = st.text_input("Access PIN / Password", type="password", placeholder="••••••••")
            st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
            submit = st.form_submit_button("LOGIN TO DASHBOARD", use_container_width=True)
            if submit:
                st.session_state['logged_in'] = True
                st.rerun()

        st.markdown("""
        <div style="margin-top:12px;font-size:0.65rem;color:#334155;text-align:center;letter-spacing:1px;">
            Protected by TechTruth SecureShield™
        </div>
        """, unsafe_allow_html=True)


# ==========================================
# MAIN APPLICATION (Post-Login)
# ==========================================
else:
    # Dashboard background image overlay
    st.markdown("""
    <div style="
        position:fixed; inset:0; z-index:0; pointer-events:none;
        background-image: url('https://images.unsplash.com/photo-1518770660439-4636190af475?q=80&w=1920&auto=format&fit=crop');
        background-size: cover; background-position: center; background-attachment: fixed;
        opacity: 0.07;
    "></div>
    <div style="
        position:fixed; inset:0; z-index:0; pointer-events:none;
        background: linear-gradient(135deg, rgba(7,13,26,0.97) 0%, rgba(11,17,32,0.94) 100%);
    "></div>
    """, unsafe_allow_html=True)

    # ── SIDEBAR ──
    st.sidebar.markdown("""
    <div style="padding:4px 0 16px 0;">
        <div style="font-family:'Bebas Neue',sans-serif;font-size:1.55rem;color:#38bdf8;letter-spacing:3px;">TECH TRUTH</div>
        <div style="font-size:0.6rem;letter-spacing:3px;color:#334155;text-transform:uppercase;font-weight:600;">Operations Center</div>
    </div>
    """, unsafe_allow_html=True)
    st.sidebar.divider()

    page = st.sidebar.radio("Navigation", [
        "Dashboard Overview",
        "Manual Data Entry",
        "Simulated Live Data",
        "Generate Compliance Report"
    ])

    st.sidebar.divider()
    if st.sidebar.button("🚪  Log Out", use_container_width=True):
        st.session_state['logged_in'] = False
        st.rerun()

    # Sidebar image at bottom
    st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
    st.sidebar.markdown("""
    <div style="border-radius:6px;overflow:hidden;opacity:0.6;margin-top:auto;">
        <img src="https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?q=80&w=400&auto=format&fit=crop"
             style="width:100%;height:120px;object-fit:cover;display:block;"/>
        <div style="font-size:0.55rem;color:#334155;letter-spacing:2px;text-transform:uppercase;
                    padding:6px 8px;background:rgba(11,17,32,0.8);text-align:center;">
            Industrial Monitoring · Live
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ─────────────────────────────────────────
    # PAGE 1: DASHBOARD
    # ─────────────────────────────────────────
    if page == "Dashboard Overview":
        data = st.session_state['sustainability_data']
        is_critical = data['water_ph'] < 6.5 or data['water_ph'] > 8.5

        # Header
        h_col, ts_col = st.columns([4, 1])
        with h_col:
            st.markdown("""
            <div class="page-subtitle">Real-Time Overview</div>
            <div class="page-title">OPERATIONS DASHBOARD</div>
            <div class="accent-bar"></div>
            """, unsafe_allow_html=True)
        with ts_col:
            st.markdown(f"""
            <div style="text-align:right;padding-top:14px;">
                <div style="font-size:0.56rem;color:#334155;letter-spacing:2px;text-transform:uppercase;">Last Sync</div>
                <div style="font-size:0.68rem;color:#38bdf8;letter-spacing:1px;margin-top:4px;font-weight:600;">{data['last_updated']}</div>
            </div>
            """, unsafe_allow_html=True)

        # KPI Cards — use gap to avoid cutoff
        c1, c2, c3, c4 = st.columns(4, gap="small")
        with c1:
            st.markdown(f"""
            <div class="kpi-card" style="border-top:3px solid #38bdf8;">
                <div class="kpi-title">💧 Water Flow</div>
                <div class="kpi-value">{data['water_usage_lh']:.0f}<span class="kpi-unit">L/h</span></div>
                <div class="kpi-status-ok">■ &nbsp;Active Flow</div>
            </div>""", unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="kpi-card" style="border-top:3px solid {'#f87171' if is_critical else '#22d3ee'};">
                <div class="kpi-title">♻️ Wastewater pH</div>
                <div class="kpi-value">{data['water_ph']}</div>
                <div class="{'kpi-status-alert' if is_critical else 'kpi-status-ok'}">
                    {'▲ &nbsp;CRITICAL' if is_critical else '■ &nbsp;Optimal Range'}
                </div>
            </div>""", unsafe_allow_html=True)
        with c3:
            st.markdown(f"""
            <div class="kpi-card" style="border-top:3px solid #fbbf24;">
                <div class="kpi-title">⚡ Grid Energy</div>
                <div class="kpi-value">{data['energy_kwh']:.0f}<span class="kpi-unit">kWh</span></div>
                <div class="kpi-status-ok">■ &nbsp;Nominal Draw</div>
            </div>""", unsafe_allow_html=True)
        with c4:
            st.markdown(f"""
            <div class="kpi-card" style="border-top:3px solid #a78bfa;">
                <div class="kpi-title">🗑️ Solid Waste</div>
                <div class="kpi-value">{data['waste_kg']:.0f}<span class="kpi-unit">kg</span></div>
                <div class="kpi-status-ok">■ &nbsp;Tracking Normal</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Chart + side image
        chart_col, img_col = st.columns([3, 1], gap="small")

        with chart_col:
            st.markdown("""
            <div style="font-size:0.62rem;letter-spacing:4px;text-transform:uppercase;color:#475569;
                        font-weight:700;margin-bottom:10px;padding-top:4px;">
                24-Hour Energy Consumption Trend
            </div>
            """, unsafe_allow_html=True)

            base_energy = data['energy_kwh'] if data['energy_kwh'] > 0 else 500
            time_series = pd.date_range(end=datetime.now(), periods=24, freq='h')
            energy_values = [base_energy * np.random.uniform(0.85, 1.15) for _ in range(24)]
            df_chart = pd.DataFrame({'Time': time_series, 'Energy (kWh)': energy_values})

            fig = px.area(df_chart, x='Time', y='Energy (kWh)', markers=True)
            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#64748b", family="Barlow"),
                xaxis=dict(showgrid=False, color="#334155", linecolor="rgba(255,255,255,0.05)"),
                yaxis=dict(gridcolor="rgba(255,255,255,0.04)", color="#334155"),
                margin=dict(l=0, r=0, t=10, b=0),
                height=280
            )
            fig.update_traces(
                line_color="#38bdf8",
                fillcolor="rgba(56,189,248,0.07)",
                marker=dict(color="#38bdf8", size=4)
            )
            st.plotly_chart(fig, use_container_width=True)

        with img_col:
            st.markdown("""
            <div style="padding-top:28px;">
                <div style="border-radius:6px;overflow:hidden;border:1px solid rgba(56,189,248,0.12);margin-bottom:8px;">
                    <img src="https://images.unsplash.com/photo-1504328345606-18bbc8c9d7d1?q=80&w=400&auto=format&fit=crop"
                         style="width:100%;height:130px;object-fit:cover;display:block;opacity:0.75;"/>
                    <div style="background:rgba(11,17,32,0.9);padding:8px 10px;">
                        <div style="font-size:0.55rem;color:#38bdf8;letter-spacing:2px;text-transform:uppercase;font-weight:700;">Water Treatment</div>
                        <div style="font-size:0.68rem;color:#64748b;margin-top:2px;">Active · Node 01</div>
                    </div>
                </div>
                <div style="border-radius:6px;overflow:hidden;border:1px solid rgba(56,189,248,0.12);">
                    <img src="https://images.unsplash.com/photo-1473341304170-971dccb5ac1e?q=80&w=400&auto=format&fit=crop"
                         style="width:100%;height:130px;object-fit:cover;display:block;opacity:0.75;"/>
                    <div style="background:rgba(11,17,32,0.9);padding:8px 10px;">
                        <div style="font-size:0.55rem;color:#fbbf24;letter-spacing:2px;text-transform:uppercase;font-weight:700;">Power Grid</div>
                        <div style="font-size:0.68rem;color:#64748b;margin-top:2px;">Active · Node 03</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ─────────────────────────────────────────
    # PAGE 2: MANUAL DATA ENTRY
    # ─────────────────────────────────────────
    elif page == "Manual Data Entry":
        st.markdown("""
        <div class="page-subtitle">Input Terminal</div>
        <div class="page-title">DATA ENTRY</div>
        <div class="accent-bar"></div>
        """, unsafe_allow_html=True)

        form_col, img_col = st.columns([3, 1], gap="small")

        with form_col:
            with st.form("data_entry_form"):
                col1, col2 = st.columns(2, gap="large")
                with col1:
                    st.markdown('<div class="section-label">💧 Liquid Metrics</div>', unsafe_allow_html=True)
                    water_usage = st.number_input("Water Usage (Liters/hour)", min_value=0.0,
                                                   value=st.session_state['sustainability_data']['water_usage_lh'])
                    water_ph = st.number_input("Wastewater pH Level", min_value=0.0, max_value=14.0,
                                                value=st.session_state['sustainability_data']['water_ph'])
                with col2:
                    st.markdown('<div class="section-label">⚡ Solid & Power Metrics</div>', unsafe_allow_html=True)
                    energy_kwh = st.number_input("Energy Consumption (kWh)", min_value=0.0,
                                                  value=st.session_state['sustainability_data']['energy_kwh'])
                    waste_kg = st.number_input("Waste Generated (kg)", min_value=0.0,
                                                value=st.session_state['sustainability_data']['waste_kg'])
                st.markdown("<br>", unsafe_allow_html=True)
                if st.form_submit_button("UPDATE SYSTEM RECORDS", use_container_width=True):
                    st.session_state['sustainability_data'] = {
                        'water_usage_lh': water_usage, 'water_ph': water_ph,
                        'energy_kwh': energy_kwh, 'waste_kg': waste_kg,
                        'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }
                    st.success("✅ Database Updated Successfully!")

        with img_col:
            st.markdown("""
            <div style="padding-top:4px;display:flex;flex-direction:column;gap:10px;">
                <div style="border-radius:6px;overflow:hidden;border:1px solid rgba(56,189,248,0.12);">
                    <img src="https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?q=80&w=400&auto=format&fit=crop"
                         style="width:100%;height:140px;object-fit:cover;opacity:0.7;display:block;"/>
                    <div style="background:rgba(11,17,32,0.9);padding:8px 10px;">
                        <div style="font-size:0.55rem;color:#38bdf8;letter-spacing:2px;text-transform:uppercase;font-weight:700;">Manual Input Mode</div>
                        <div style="font-size:0.65rem;color:#64748b;margin-top:2px;">Enter readings from sensors</div>
                    </div>
                </div>
                <div style="background:rgba(11,17,32,0.7);border:1px solid rgba(255,255,255,0.06);
                            border-radius:6px;padding:14px;">
                    <div style="font-size:0.55rem;color:#475569;letter-spacing:3px;text-transform:uppercase;font-weight:600;margin-bottom:10px;">Safe Thresholds</div>
                    <div style="font-size:0.75rem;color:#94a3b8;line-height:2;">
                        pH Range: <span style="color:#22d3ee;">6.5 – 8.5</span><br>
                        Max Waste: <span style="color:#22d3ee;">2000 kg</span><br>
                        Max Energy: <span style="color:#22d3ee;">5000 kWh</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ─────────────────────────────────────────
    # PAGE 3: SIMULATED LIVE DATA
    # ─────────────────────────────────────────
    elif page == "Simulated Live Data":
        st.markdown("""
        <div class="page-subtitle">Sensor Network</div>
        <div class="page-title">LIVE TELEMETRY</div>
        <div class="accent-bar"></div>
        """, unsafe_allow_html=True)

        # Hero image banner
        st.markdown("""
        <div style="border-radius:8px;overflow:hidden;border:1px solid rgba(56,189,248,0.12);
                    margin-bottom:24px;position:relative;height:160px;">
            <img src="https://images.unsplash.com/photo-1558618666-fcd25c85cd64?q=80&w=1200&auto=format&fit=crop"
                 style="width:100%;height:100%;object-fit:cover;display:block;opacity:0.45;"/>
            <div style="position:absolute;inset:0;display:flex;align-items:center;padding:0 28px;
                        background:linear-gradient(90deg,rgba(7,13,26,0.8),transparent);">
                <div>
                    <div style="font-size:0.6rem;color:#38bdf8;letter-spacing:4px;text-transform:uppercase;font-weight:700;margin-bottom:6px;">System Status</div>
                    <div style="font-family:'Bebas Neue',sans-serif;font-size:2rem;color:#f8fafc;letter-spacing:2px;">ONLINE · 4 / 4 NODES ACTIVE</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        c1, c2, c3, c4 = st.columns(4, gap="small")
        c1.metric("Node 01 · Flow", f"{INDUSTRY_SAMPLE_DATA['water_usage_lh']} L/h")
        c2.metric("Node 02 · pH", f"{INDUSTRY_SAMPLE_DATA['water_ph']}", "🔴 ALERT", delta_color="off")
        c3.metric("Node 03 · Grid", f"{INDUSTRY_SAMPLE_DATA['energy_kwh']} kWh")
        c4.metric("Node 04 · Load", f"{INDUSTRY_SAMPLE_DATA['waste_kg']} kg")

    # ─────────────────────────────────────────
    # PAGE 4: COMPLIANCE REPORT
    # ─────────────────────────────────────────
    elif page == "Generate Compliance Report":
        st.markdown("""
        <div class="page-subtitle">AI-Powered Engine</div>
        <div class="page-title">COMPLIANCE REPORT</div>
        <div class="accent-bar"></div>
        """, unsafe_allow_html=True)

        rep_col, img_col = st.columns([3, 1], gap="small")

        with rep_col:
            data_source = st.radio(
                "Target Dataset:",
                ["Manual Entry Data", "Simulated Live IoT Data"],
                horizontal=True
            )
            st.markdown("<br>", unsafe_allow_html=True)

            if st.button("GENERATE FORMAL DOCUMENT", type="primary"):
                with st.spinner("Compiling analysis via Gemini AI..."):
                    try:
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        data = (st.session_state['sustainability_data']
                                if data_source == "Manual Entry Data"
                                else INDUSTRY_SAMPLE_DATA)
                        prompt = (
                            f"You are an environmental compliance officer auditor. "
                            f"Generate a formal government industrial sustainability report based strictly on: "
                            f"Water Usage: {data['water_usage_lh']} L/h, pH Level: {data['water_ph']}, "
                            f"Energy: {data['energy_kwh']} kWh, Waste: {data['waste_kg']} kg. "
                            f"Structure it with an Executive Summary, Metrics Audit, and Recommendations. "
                            f"Explicitly flag if pH is outside the safe 6.5-8.5 range."
                        )
                        response = model.generate_content(prompt)
                        st.session_state['generated_report'] = response.text
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

            if st.session_state['generated_report']:
                st.markdown("<br>", unsafe_allow_html=True)
                edited_report = st.text_area(
                    "Review and Edit Document",
                    value=st.session_state['generated_report'],
                    height=400
                )
                st.download_button(
                    "⬇️  DOWNLOAD FINAL REPORT",
                    data=edited_report,
                    file_name="TechTruth_Compliance.txt",
                    mime="text/plain"
                )

        with img_col:
            st.markdown("""
            <div style="padding-top:4px;display:flex;flex-direction:column;gap:10px;">
                <div style="border-radius:6px;overflow:hidden;border:1px solid rgba(56,189,248,0.12);">
                    <img src="https://images.unsplash.com/photo-1450101499163-c8848c66ca85?q=80&w=400&auto=format&fit=crop"
                         style="width:100%;height:150px;object-fit:cover;opacity:0.65;display:block;"/>
                    <div style="background:rgba(11,17,32,0.9);padding:8px 10px;">
                        <div style="font-size:0.55rem;color:#38bdf8;letter-spacing:2px;text-transform:uppercase;font-weight:700;">AI Report Engine</div>
                        <div style="font-size:0.65rem;color:#64748b;margin-top:2px;">Gemini 2.5 Flash · Powered</div>
                    </div>
                </div>
                <div style="background:rgba(11,17,32,0.7);border:1px solid rgba(255,255,255,0.06);
                            border-radius:6px;padding:14px;">
                    <div style="font-size:0.55rem;color:#475569;letter-spacing:3px;text-transform:uppercase;font-weight:600;margin-bottom:8px;">Report Covers</div>
                    <div style="font-size:0.72rem;color:#94a3b8;line-height:2.1;">
                        ■ Executive Summary<br>
                        ■ Metrics Audit<br>
                        ■ pH Compliance Check<br>
                        ■ Recommendations
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)