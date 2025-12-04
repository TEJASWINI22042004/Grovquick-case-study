# ==========================================================
# FINAL APP.PY — Enterprise Clean Version (Option A)
# Case Study T379 — GrovQuick Hyperlocal Analytics Dashboard
# ==========================================================

import streamlit as st
import pandas as pd
import numpy as np
import base64
import os
import threading

# ----------------------------------------------------------
# Import the analytics module
# ----------------------------------------------------------
try:
    from GrovQuick_Analytics_Module import (
        show_profitability_dashboard,
        show_cost_efficiency,
        show_demand_prediction,
        show_satisfaction_drivers,
        show_segment_strategy,
        show_dynamic_pricing,
        show_city_potential
    )
except Exception as e:
    st.error(f"❌ Could not import GrovQuick_Analytics_Module.py\n\nError: {e}")
    st.stop()

# ----------------------------------------------------------
# Optional Voice Assistant (Safe, Non-blocking)
# ----------------------------------------------------------
try:
    import pyttsx3
    engine = pyttsx3.init()
    engine_lock = threading.Lock()

    def speak_text(text):
        def _speak():
            try:
                with engine_lock:
                    engine.say(text)
                    engine.runAndWait()
            except Exception:
                pass
        threading.Thread(target=_speak, daemon=True).start()

except Exception:
    def speak_text(text): return


# ----------------------------------------------------------
# Streamlit Page Config
# ----------------------------------------------------------
st.set_page_config(
    page_title="GrovQuick Analytics Dashboard",
    layout="wide",
    page_icon="🛒"
)

# ----------------------------------------------------------
# Background Image (Project-friendly)
# ----------------------------------------------------------
BACKGROUND_PATH = "assets/grocery.png"

if os.path.exists(BACKGROUND_PATH):
    with open(BACKGROUND_PATH, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        .block-container {{
            background-color: rgba(0,0,0,0.55);
            border-radius: 12px;
            padding: 2rem 2rem;
        }}
        [data-testid="stSidebar"] {{
            background-color: rgba(0,0,0,0.55) !important;
            color: #fff !important;
        }}
        h1, h2, h3, h4, h5, h6, p, label {{
            color: white !important;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )
else:
    st.warning("⚠️ Background image not found. Place grocery.png inside /assets folder.")


# ----------------------------------------------------------
# Title
# ----------------------------------------------------------
st.markdown("<div style='height:25px'></div>", unsafe_allow_html=True)
st.title("🛒 GrovQuick Hyperlocal Analytics Dashboard — Case Study T379")
st.markdown("""
Sustainable business model for hyperlocal grocery delivery in Tier-2 cities.  
Use the sections below to explore strategic insights.
""")

# ----------------------------------------------------------
# Upload Section
# ----------------------------------------------------------
uploaded_file = st.file_uploader("Upload GrovQuick dataset (CSV)", type=["csv"])

if not uploaded_file:
    st.info("Please upload the dataset to proceed.")
    st.stop()

try:
    df = pd.read_csv(uploaded_file)
except Exception as e:
    st.error(f"❌ Could not read CSV file.\n\nError: {e}")
    st.stop()


# ----------------------------------------------------------
# Required Columns
# ----------------------------------------------------------
required_cols = [
    "CustomerID","City","Zone","AvgOrderValue","DeliveryTimeMinutes",
    "OrderFrequency","DeliveryCost","CustomerSegment",
    "SatisfactionScore","ReturnedOrders"
]

missing = [c for c in required_cols if c not in df.columns]
if missing:
    st.error(f"❌ Missing required columns: {missing}")
    st.stop()


# ----------------------------------------------------------
# Data Cleaning & Derived Columns
# ----------------------------------------------------------
num_cols = ["AvgOrderValue","DeliveryTimeMinutes","OrderFrequency","DeliveryCost","SatisfactionScore","ReturnedOrders"]

for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors='ignore')

df["OrderFrequency"].fillna(0, inplace=True)
df["ReturnedOrders"].fillna(0, inplace=True)
df["SatisfactionScore"].fillna(df["SatisfactionScore"].median(), inplace=True)

df["Profit"] = df["AvgOrderValue"] - df["DeliveryCost"]
df["DeliveryCostRatioPct"] = np.where(df["AvgOrderValue"] > 0,
                                      (df["DeliveryCost"] / df["AvgOrderValue"]) * 100,
                                      np.nan)
df["DemandScore"] = df["OrderFrequency"] * df["AvgOrderValue"]

speak_text("Dataset loaded successfully.")


# ----------------------------------------------------------
# Sidebar: Filters & Business Inputs
# ----------------------------------------------------------
st.sidebar.header("📊 Business Inputs & Filters")

marketing_spend = st.sidebar.number_input(
    "Total Marketing Spend (₹)", 
    min_value=0.0, value=100000.0, step=1000.0
)

new_customers = st.sidebar.number_input(
    "New Customers (for CAC)", 
    min_value=1, 
    value=int(df["CustomerID"].nunique()),
    step=1
)

retention_months = st.sidebar.number_input(
    "Assumed Retention (Months)", 
    min_value=1, value=12
)

CAC = marketing_spend / new_customers
df["CLV_assumed"] = df["AvgOrderValue"] * df["OrderFrequency"] * retention_months

st.sidebar.markdown("---")

# Filters
city_choice = st.sidebar.selectbox("City", ["All"] + sorted(df["City"].unique()))
zone_choice = st.sidebar.selectbox("Zone", ["All"] + sorted(df["Zone"].unique()))
segment_choice = st.sidebar.selectbox("Customer Segment", ["All"] + sorted(df["CustomerSegment"].unique()))

df_view = df.copy()
if city_choice != "All":
    df_view = df_view[df_view["City"] == city_choice]
if zone_choice != "All":
    df_view = df_view[df_view["Zone"] == zone_choice]
if segment_choice != "All":
    df_view = df_view[df_view["CustomerSegment"] == segment_choice]


# ----------------------------------------------------------
# Dataset Overview
# ----------------------------------------------------------
st.subheader("📁 Dataset Overview")

if st.checkbox("Show dataset summary"):
    st.dataframe(df_view.head())
    st.write(df_view.describe())


# ----------------------------------------------------------
# Case Study Modules
# ----------------------------------------------------------
st.markdown("---")
st.header("📦 Strategic Modules (Select to Reveal Insights)")

if st.checkbox("🏙️ Profitability Dashboard — City & Zone"):
    show_profitability_dashboard(df_view)

if st.checkbox("💸 Cost Efficiency — Delivery Cost vs Order Value"):
    show_cost_efficiency(df_view)

if st.checkbox("📊 Demand Prediction — High/Medium/Low Zones"):
    show_demand_prediction(df)

if st.checkbox("🎯 Satisfaction Drivers & Return Analysis"):
    show_satisfaction_drivers(df_view)

if st.checkbox("🧭 Segment Strategy — Budget / Mid / Premium"):
    show_segment_strategy(df_view)

if st.checkbox("💰 Dynamic Pricing Recommendations"):
    show_dynamic_pricing(df_view)

if st.checkbox("🌆 City Potential Index — Expansion Suitability"):
    show_city_potential(df_view)


# ----------------------------------------------------------
# Export Section
# ----------------------------------------------------------
st.markdown("---")
st.header("📤 Export Processed Data")

csv_bytes = df_view.to_csv(index=False).encode()
st.download_button(
    "⬇️ Download Processed CSV",
    data=csv_bytes,
    file_name="grovquick_processed.csv",
    mime="text/csv"
)

st.markdown("---")
st.caption("GrovQuick Case Study — Final Enterprise Dashboard (T379)")
