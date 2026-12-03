
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

#streamlit run app.py to run, ctrl+c in terminal to stop

# Page config

st.set_page_config(
    page_title="NYC Shelter Intake Needs and Demographics Dashboard",
    layout="wide"
)

st.title("NYC Shelter Intake Needs and Demographics Dashboard")
st.caption("Exploring shelter intake trends and household needs")



# Load data

@st.cache_data
def load_data():
    data = pd.read_csv("data/sample_10_pct.csv")

    data["intake_date"] = pd.to_datetime(
        data["intake_date"], errors="coerce"
    )

    data["month"] = (
        data["intake_date"].dt.to_period("M").dt.to_timestamp()
    )

    return data

df = load_data()

# Making a household type filter

household_counts = (
    df["household_type"]
    .fillna("Unknown")
    .value_counts()
    .reset_index()
)

household_counts.columns = ["household_type", "count"]

fig_household = px.bar(
    household_counts,
    x="household_type",
    y="count",
    color="household_type",
    title="Intakes by Household Type",
    labels={
        "household_type": "Household Type",
        "count": "Number of Intakes"
    }
)

fig_household.update_layout(
    showlegend=False,
    clickmode="event+select",
    height=300,
    margin=dict(l=20, r=20, t=50, b=30)
)


# Layout
line_chart_placeholder = st.empty()

col1, col2 = st.columns(2)

with col1:
    selection = st.plotly_chart(
        fig_household,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points",
        key="household_chart"
    )

#filtering by household selection
selected_households = [
    point["x"]
    for point in selection.selection.points
]

if selected_households:
    filtered_df = df[
        df["household_type"]
        .fillna("Unknown")
        .isin(selected_households)
    ]
else:
    filtered_df = df

if selected_households:
    st.write(
        f"Filtering by: {', '.join(selected_households)}"
    )

# Initialize our own household filter
if "selected_households" not in st.session_state:
    st.session_state.selected_households = None

st.caption("Double click to clear selection")

# Intakes 

monthly_intakes = (
    filtered_df
    .dropna(subset=["month"])
    .groupby(["month", "household_type"])
    .size()
    .reset_index(name="intakes")
)

fig_intakes = px.line(
    monthly_intakes,
    x="month",
    y="intakes",
    color="household_type",
    markers=True,
    title="Monthly Intakes by Household Type",
    labels={
        "month": "Month",
        "intakes": "Number of Intakes",
        "household_type": "Household Type"
    }
)

fig_intakes.update_layout(
    height=300,
    margin=dict(l=30, r=20, t=50, b=30),
    hovermode="x unified"
)
# immediate needs

# Split multiple needs within each record.
# Assumes needs are separated by semicolons or pipes.

needs_df = filtered_df[
    ["month", "immediate_needs"]
].dropna(subset=["month", "immediate_needs"]).copy()

needs_df["immediate_need"] = (
    needs_df["immediate_needs"]
    .str.split(r"\s*[;|]\s*")
)

needs_df = needs_df.explode("immediate_need")

needs_df["immediate_need"] = (
    needs_df["immediate_need"].str.strip()
)

needs_df = needs_df[
    needs_df["immediate_need"] != ""
]

# Keep the 10 most common needs for readability
top_needs = (
    needs_df["immediate_need"]
    .value_counts()
    .head(10)
    .index
)

needs_df["immediate_need"] = needs_df[
    "immediate_need"
].where(
    needs_df["immediate_need"].isin(top_needs),
    "Other"
)

monthly_needs = (
    needs_df
    .groupby(["month", "immediate_need"])
    .size()
    .reset_index(name="count")
)

fig_needs = px.bar(
    monthly_needs,
    x="month",
    y="count",
    color="immediate_need",
    title="Immediate Needs by Month",
    labels={
        "month": "Month",
        "count": "Number of Needs",
        "immediate_need": "Immediate Need"
    },
    barmode="stack"
)

fig_needs.update_layout(
    height=300,
    margin=dict(l=20, r=20, t=50, b=30)
)

#finish layout
with line_chart_placeholder:
    st.plotly_chart(
        fig_intakes,
        use_container_width=True
    )

with col2:
    st.plotly_chart(
        fig_needs,
        use_container_width=True
    )

