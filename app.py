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
st.set_page_config(page_title="Tech Truth | Industrial Monitoring", layout="wide", initial_sidebar_state="collapsed")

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
    'water_ph': 8.8, # Intentional warning threshold
    'energy_kwh': 3850.0,
    'waste_kg': 1240.0,
    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
}

# ==========================================
# LOGIN PAGE
# ==========================================
if not st.session_state['logged_in']:
    # Add some top padding
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1]) # Center the content
    
    with col2:
        st.markdown("<h1 style='text-align: center; color: #2563eb;'>Tech Truth</h1>", unsafe_allow_html=True)
        st.markdown("<h4 style='text-align: center; color: #555;'>Smart Industrial Sustainability Monitoring</h4>", unsafe_allow_html=True)
        st.markdown("<p style='text-align: center; color: #666;'>Empowering modern industries with real-time IoT data insights to manage water, energy, and waste efficiently. Ensure compliance, reduce costs, and build a sustainable future.</p>", unsafe_allow_html=True)
        
        # Display an industrial image from Unsplash
        st.image("https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?q=80&w=1200&auto=format&fit=crop", use_container_width=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # The Login Form
        with st.form("login_form"):
            st.markdown("### Secure Portal Access")
            username = st.text_input("Employee Username")
            password = st.text_input("Access PIN / Password", type="password")
            submit = st.form_submit_button("Login to Dashboard", use_container_width=True)
            
            if submit:
                # "Free for all" logic: As long as they click submit, let them in
                st.session_state['logged_in'] = True
                st.rerun()

# ==========================================
# MAIN APPLICATION (Post-Login)
# ==========================================
else:
    # Force sidebar open once logged in
    st.sidebar.title("Tech Truth 🌐")
    st.sidebar.caption("Industrial Operations Center")
    st.sidebar.divider()
    
    page = st.sidebar.radio("Navigation", [
        "Dashboard Overview", 
        "Manual Data Entry", 
        "Simulated Live Data", 
        "Generate Compliance Report"
    ])
    
    st.sidebar.divider()
    if st.sidebar.button("Log Out"):
        st.session_state['logged_in'] = False
        st.rerun()

    # --- CUSTOM CSS FOR BEAUTIFUL CARDS ---
    st.markdown("""
        <style>
        .kpi-card {
            background-color: white;
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
            border: 1px solid #e5e7eb;
            transition: all 0.3s ease;
        }
        .kpi-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        }
        .kpi-title {
            color: #6b7280;
            font-size: 0.875rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-weight: 600;
            margin-bottom: 0.5rem;
        }
        .kpi-value {
            font-size: 2.25rem;
            font-weight: 700;
            color: #111827;
            line-height: 1.2;
        }
        .kpi-alert { color: #ef4444; font-size: 0.875rem; font-weight: 600; margin-top: 0.5rem; display: flex; align-items: center; gap: 4px; }
        .kpi-safe { color: #10b981; font-size: 0.875rem; font-weight: 600; margin-top: 0.5rem; display: flex; align-items: center; gap: 4px; }
        
        /* Dark mode overrides */
        @media (prefers-color-scheme: dark) {
            .kpi-card { background-color: #1f2937; border-color: #374151; }
            .kpi-title { color: #9ca3af; }
            .kpi-value { color: #f9fafb; }
        }
        </style>
    """, unsafe_allow_html=True)

    # --- PAGE 1: DASHBOARD ---
    if page == "Dashboard Overview":
        col1, col2 = st.columns([3, 1])
        with col1:
            st.title("Operations Dashboard")
        with col2:
            st.caption(f"Last Sync: {st.session_state['sustainability_data']['last_updated']}")
        
        data = st.session_state['sustainability_data']
        is_critical = data['water_ph'] < 6.5 or data['water_ph'] > 8.5
        
        # HTML KPI CARDS
        c1, c2, c3, c4 = st.columns(4)
        
        with c1:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 4px solid #3b82f6;">
                    <div class="kpi-title">Water Flow 💧</div>
                    <div class="kpi-value">{data['water_usage_lh']} <span style="font-size:1rem; color:#9ca3af; font-weight:500;">L/h</span></div>
                    <div class="kpi-safe">● Active Flow</div>
                </div>
            """, unsafe_allow_html=True)
            
        with c2:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 4px solid {'#ef4444' if is_critical else '#10b981'};">
                    <div class="kpi-title">Wastewater pH ♻️</div>
                    <div class="kpi-value">{data['water_ph']}</div>
                    <div class="{'kpi-alert' if is_critical else 'kpi-safe'}">
                        {'⚠️ CRITICAL THRESHOLD' if is_critical else '✓ OPTIMAL RANGE'}
                    </div>
                </div>
            """, unsafe_allow_html=True)
            
        with c3:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 4px solid #eab308;">
                    <div class="kpi-title">Grid Energy ⚡</div>
                    <div class="kpi-value">{data['energy_kwh']} <span style="font-size:1rem; color:#9ca3af; font-weight:500;">kWh</span></div>
                    <div class="kpi-safe">● Nominal Draw</div>
                </div>
            """, unsafe_allow_html=True)
            
        with c4:
            st.markdown(f"""
                <div class="kpi-card" style="border-top: 4px solid #8b5cf6;">
                    <div class="kpi-title">Solid Waste 🗑️</div>
                    <div class="kpi-value">{data['waste_kg']} <span style="font-size:1rem; color:#9ca3af; font-weight:500;">kg</span></div>
                    <div class="kpi-safe">● Tracking Normal</div>
                </div>
            """, unsafe_allow_html=True)

        st.markdown("<br><br>", unsafe_allow_html=True)

        # INTERACTIVE CHART
        st.subheader("📊 24-Hour Resource Consumption Trend")
        base_energy = data['energy_kwh'] if data['energy_kwh'] > 0 else 500
        time_series = pd.date_range(end=datetime.now(), periods=24, freq='h')
        energy_values = [base_energy * np.random.uniform(0.85, 1.15) for _ in range(24)]
        df_chart = pd.DataFrame({'Time': time_series, 'Energy (kWh)': energy_values})
        
        fig = px.area(df_chart, x='Time', y='Energy (kWh)', markers=True)
        fig.update_layout(
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(showgrid=False),
            yaxis=dict(gridcolor="#e5e5e5"),
            margin=dict(l=0, r=0, t=20, b=0)
        )
        fig.update_traces(line_color="#3b82f6", fillcolor="rgba(59, 130, 246, 0.1)")
        st.plotly_chart(fig, use_container_width=True)

    # --- PAGE 2: MANUAL DATA ENTRY ---
    elif page == "Manual Data Entry":
        st.title("📝 Data Entry Terminal")
        with st.form("data_entry_form"):
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("💧 Liquid Metrics")
                water_usage = st.number_input("Water Usage (Liters/hour)", min_value=0.0, value=st.session_state['sustainability_data']['water_usage_lh'])
                water_ph = st.number_input("Wastewater pH Level", min_value=0.0, max_value=14.0, value=st.session_state['sustainability_data']['water_ph'])
            with col2:
                st.subheader("⚡ Solid & Power Metrics")
                energy_kwh = st.number_input("Energy Consumption (kWh)", min_value=0.0, value=st.session_state['sustainability_data']['energy_kwh'])
                waste_kg = st.number_input("Waste Generated (kg)", min_value=0.0, value=st.session_state['sustainability_data']['waste_kg'])
            
            if st.form_submit_button("Update System Records", use_container_width=True):
                st.session_state['sustainability_data'] = {
                    'water_usage_lh': water_usage, 'water_ph': water_ph,
                    'energy_kwh': energy_kwh, 'waste_kg': waste_kg,
                    'last_updated': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                st.success("✅ Database Updated Successfully!")

    # --- PAGE 3: SIMULATED LIVE DATA ---
    elif page == "Simulated Live Data":
        st.title("📡 Live Sensor Telemetry")
        st.info("System Status: **ONLINE** | Active Nodes: **4/4**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Node 01: Flow", f"{INDUSTRY_SAMPLE_DATA['water_usage_lh']} L/h")
        c2.metric("Node 02: pH", f"{INDUSTRY_SAMPLE_DATA['water_ph']}", "🔴 ALERT", delta_color="off")
        c3.metric("Node 03: Grid", f"{INDUSTRY_SAMPLE_DATA['energy_kwh']} kWh")
        c4.metric("Node 04: Load", f"{INDUSTRY_SAMPLE_DATA['waste_kg']} kg")

    # --- PAGE 4: REPORT GENERATION ---
    elif page == "Generate Compliance Report":
        st.title("📄 Automated Reporting Engine")
        data_source = st.radio("Target Dataset:", ["Manual Entry Data", "Simulated Live IoT Data"], horizontal=True)
        
        if st.button("Generate Formal Document", type="primary"):
            with st.spinner("Compiling analysis via Gemini AI..."):
                try:
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    data = st.session_state['sustainability_data'] if data_source == "Manual Entry Data" else INDUSTRY_SAMPLE_DATA
                    prompt = f"You are an environmental compliance officer auditor. Generate a formal government industrial sustainability report based strictly on the following data: Water Usage: {data['water_usage_lh']} L/h, pH Level: {data['water_ph']}, Energy: {data['energy_kwh']} kWh, Waste: {data['waste_kg']} kg. Structure it with an Executive Summary, Metrics Audit, and Recommendations. Explicitly flag if pH is outside the safe 6.5 - 8.5 range."
                    response = model.generate_content(prompt)
                    st.session_state['generated_report'] = response.text
                except Exception as e:
                    st.error(f"❌ Error: {e}")

        if st.session_state['generated_report']:
            edited_report = st.text_area("Review and Edit Document", value=st.session_state['generated_report'], height=400)
            st.download_button("⬇️ Download Final Report", data=edited_report, file_name="TechTruth_Compliance.txt", mime="text/plain")