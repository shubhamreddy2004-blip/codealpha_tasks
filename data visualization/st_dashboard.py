
import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px


# PAGE CONFIGURATION

st.set_page_config(
    page_title="Financial Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Data Visualization Dashboard")
st.markdown("_Prototype v0.1.1_")


# LOAD DATA

all_months = [
    "Jan", "Feb", "Mar", "Apr",
    "May", "Jun", "Jul", "Aug",
    "Sep", "Oct", "Nov", "Dec"
]

df = pd.read_excel("finance data.xlsx")


# SIDEBAR FILTERS

st.sidebar.header("Dashboard Filters")

year = st.sidebar.selectbox(
    "Select Year",
    sorted(df["Year"].unique()),
    index=list(sorted(df["Year"].unique())).index(2023)
)

account = st.sidebar.selectbox(
    "Select Account",
    sorted(df["Account"].unique()),
    index=sorted(df["Account"].unique()).index("Sales")
)

business_unit = st.sidebar.selectbox(
    "Select Business Unit",
    sorted(df["business_unit"].unique()),
    index=sorted(df["business_unit"].unique()).index("Software")
)


# FILTER DATA

filtered_df = df.loc[
    (df["Year"] == year) &
    (df["Account"] == account) &
    (df["business_unit"] == business_unit)
]

# Convert wide data into long format
chart_df = filtered_df.melt(
    id_vars=["Scenario"],
    value_vars=all_months,
    var_name="Month",
    value_name="Sales"
)

chart_df["Month"] = pd.Categorical(
    chart_df["Month"],
    categories=all_months,
    ordered=True
)

chart_df = chart_df.sort_values("Month")


# KPI CARDS

st.subheader("Financial Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric(
        "Total Sales",
        f"{chart_df['Sales'].sum():,.0f}"
    )

with col2:
    st.metric(
        "Average Monthly Sales",
        f"{chart_df.groupby('Month', observed=False)['Sales'].sum().mean():,.0f}"
    )

with col3:
    st.metric(
        "Number of Scenarios",
        chart_df["Scenario"].nunique()
    )

st.divider()


# LINE CHART

st.subheader("1. Monthly Sales Trend")

fig1 = px.line(
    chart_df,
    x="Month",
    y="Sales",
    color="Scenario",
    markers=True,
    title="Monthly Sales by Scenario",
    template="plotly_white"
)

fig1.update_layout(
    xaxis_title="Month",
    yaxis_title="Sales",
    hovermode="x unified"
)

st.plotly_chart(fig1, use_container_width=True)


# BAR CHART

st.subheader("2. Scenario Comparison")

fig2 = px.bar(
    chart_df,
    x="Month",
    y="Sales",
    color="Scenario",
    barmode="group",
    title="Monthly Sales Comparison",
    template="plotly_white"
)

fig2.update_layout(
    xaxis_title="Month",
    yaxis_title="Sales"
)

st.plotly_chart(fig2, use_container_width=True)


# PIE CHART

st.subheader("3. Sales Distribution by Business Unit")

pie_df = df.loc[
    (df["Year"] == year) &
    (df["Account"] == account) &
    (df["Scenario"] == "Forecast")
]

pie_df = pie_df.groupby(
    "business_unit", as_index=False
)[all_months].sum()

pie_df["Total Sales"] = pie_df[all_months].sum(axis=1)

fig3 = px.pie(
    pie_df,
    names="business_unit",
    values="Total Sales",
    hole=0.4,
    title=f"Forecast Sales Distribution - {year}",
    template="plotly_white"
)

st.plotly_chart(fig3, use_container_width=True)


# DATA TABLE

st.subheader("Detailed Financial Data")

st.dataframe(
    chart_df,
    use_container_width=True
)
