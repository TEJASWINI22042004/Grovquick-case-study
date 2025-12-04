# ==========================================================
# GrovQuick_Analytics_Module.py
# Enterprise Analytics Module for Case Study T379
# ==========================================================

import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np


# ==========================================================
# 1️⃣ PROFITABILITY DASHBOARD — CITY & ZONE
# ==========================================================
def show_profitability_dashboard(df):
    st.subheader("🏙️ Profitability Dashboard — City & Zone")

    # City Profit
    profit_city = df.groupby("City")["Profit"].mean().reset_index()
    fig1 = px.bar(
        profit_city, x="City", y="Profit",
        title="Average Profit per City",
        color="City", text_auto=".2f"
    )
    st.plotly_chart(fig1, use_container_width=True)

    # Zone Profit
    profit_zone = df.groupby(["City", "Zone"])["Profit"].mean().reset_index()
    fig2 = px.bar(
        profit_zone.sort_values("Profit", ascending=False),
        x="Zone", y="Profit", color="City",
        title="Top Zones by Profit"
    )
    st.plotly_chart(fig2, use_container_width=True)

    # Insights
    try:
        top_city = profit_city.loc[profit_city["Profit"].idxmax(), "City"]
        low_city = profit_city.loc[profit_city["Profit"].idxmin(), "City"]
        st.markdown(f"""
        **Insights**  
        - ⭐ Best performing city: **{top_city}**  
        - ⚠️ Lowest performing city: **{low_city}**  
        """)
    except:
        st.info("Not enough data for insights.")


# ==========================================================
# 2️⃣ COST EFFICIENCY — Delivery Cost vs Order Value
# ==========================================================
def show_cost_efficiency(df):
    st.subheader("💸 Cost Efficiency — Delivery Cost vs Order Value")

    fig = px.scatter(
        df, x="AvgOrderValue", y="DeliveryCost",
        color="CustomerSegment",
        title="Delivery Cost vs Order Value",
        trendline="ols"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **What to observe:**  
    - Look for segments where **delivery cost consumes too much of the order value**.  
    - High‐cost, low‐value points indicate **loss-making deliveries**.  
    """)


# ==========================================================
# 3️⃣ DEMAND PREDICTION — High/Medium/Low Demand Zones
# ==========================================================
def show_demand_prediction(df):
    st.subheader("📊 Demand Prediction — High / Medium / Low Demand Zones")

    zone_demand = df.groupby(["City", "Zone"])["DemandScore"].sum().reset_index()

    # Categorize demand
    q1 = zone_demand["DemandScore"].quantile(0.33)
    q2 = zone_demand["DemandScore"].quantile(0.66)

    def label(row):
        if row >= q2: return "High"
        if row >= q1: return "Medium"
        return "Low"

    zone_demand["DemandLevel"] = zone_demand["DemandScore"].apply(label)

    fig = px.treemap(
        zone_demand,
        path=["City", "Zone"],
        values="DemandScore",
        color="DemandLevel",
        title="Demand Levels Across Zones"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Demand Interpretation:**  
    - **High Demand Zones** → Prioritize inventory & promotions  
    - **Medium Demand** → Opportunity for growth  
    - **Low Demand** → Reduce operational cost / optimize delivery  
    """)


# ==========================================================
# 4️⃣ SATISFACTION DRIVERS & RETURNS
# ==========================================================
def show_satisfaction_drivers(df):
    st.subheader("🎯 Satisfaction Drivers & Return Analysis")

    fig = px.scatter(
        df,
        x="DeliveryTimeMinutes",
        y="SatisfactionScore",
        color="CustomerSegment",
        trendline="ols",
        title="Delivery Time vs Satisfaction Score"
    )
    st.plotly_chart(fig, use_container_width=True)

    returns = df.groupby("CustomerSegment")["ReturnedOrders"].mean().reset_index()

    fig2 = px.bar(
        returns,
        x="CustomerSegment",
        y="ReturnedOrders",
        title="Return Rate by Customer Segment",
        text_auto=".2f"
    )
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown("""
    **Insights:**  
    - If **delivery time increases**, satisfaction drops sharply.  
    - Segments with **high return rates** often indicate product or logistics issues.  
    """)


# ==========================================================
# 5️⃣ SEGMENT STRATEGY (Budget / Mid / Premium)
# ==========================================================
def show_segment_strategy(df):
    st.subheader("🧭 Segment Strategy — Budget / Mid / Premium Customers")

    seg = df.groupby("CustomerSegment").agg({
        "AvgOrderValue": "mean",
        "Profit": "mean",
        "DeliveryCost": "mean",
        "OrderFrequency": "mean"
    }).reset_index()

    fig = px.bar(
        seg, x="CustomerSegment", y="Profit",
        title="Profit by Customer Segment",
        color="CustomerSegment", text_auto=".2f"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Strategy Recommendations:**  
    - **Budget customers:** Promote combos & minimum-cart offers.  
    - **Mid-segment:** Good margin; target with loyalty discounts.  
    - **Premium:** Prioritize speed and quality-based delivery experience.  
    """)


# ==========================================================
# 6️⃣ DYNAMIC PRICING RECOMMENDATIONS
# ==========================================================
def show_dynamic_pricing(df):
    st.subheader("💰 Dynamic Pricing Recommendations")

    df["PricingIndex"] = (
        df["DemandScore"] / (df["DeliveryCost"] + 1)
    ).round(2)

    fig = px.scatter(
        df,
        x="DemandScore",
        y="PricingIndex",
        color="City",
        title="Demand vs Pricing Index"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Dynamic Pricing Rules (Suggested):**  
    - High **DemandScore** + Low **DeliveryCost** → Increase price by 5–8%  
    - Low **DemandScore** + High **DeliveryCost** → Reduce discounts  
    - Medium demand → Keep competitive pricing  
    """)


# ==========================================================
# 7️⃣ CITY EXPANSION POTENTIAL INDEX
# ==========================================================
def show_city_potential(df):
    st.subheader("🌆 City Potential Index — Expansion Suitability")

    city_score = df.groupby("City").agg(
        Profitability=("Profit", "mean"),
        Demand=("DemandScore", "sum"),
        Satisfaction=("SatisfactionScore", "mean"),
        ReturnRate=("ReturnedOrders", "mean")
    ).reset_index()

    # Normalize numerical columns to 0–1 scale
    def normalize(col):
        return (col - col.min()) / (col.max() - col.min() + 1e-9)

    city_score["PotentialIndex"] = (
        0.35 * normalize(city_score["Profitability"]) +
        0.35 * normalize(city_score["Demand"]) +
        0.20 * normalize(city_score["Satisfaction"]) -
        0.10 * normalize(city_score["ReturnRate"])
    )

    fig = px.bar(
        city_score.sort_values("PotentialIndex", ascending=False),
        x="City", y="PotentialIndex",
        title="City-Level Expansion Potential Index",
        text_auto=".2f"
    )
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("""
    **Interpretation:**  
    - Top cities on the chart are most suitable for **expansion**.  
    - Consider profitability + demand + satisfaction + low returns.  
    """)

