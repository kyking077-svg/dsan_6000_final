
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
st.caption("""This tool can be used to investigate several trends, such as immeidate needs of clients by month,
monthly intakes by household type, the ages of clients, and the number of children checked in each month. 
Data from February 2026 and November 2026 are incomplete, so lower totals do not necessarily mean less need in those months.""")



# Load data

@st.cache_data
def load_household_totals():
    return pd.read_csv("data/aggregated/household_totals.csv")

household_total_df = load_household_totals()


# Making a household type filter
household_colors = {
    "Young adult": "#0077ff",
    "Single adult": "#EF553B",
    "Family with children": "#00CC96"
}

fig_household = px.bar(
    household_total_df,
    x="household_type",
    y="intake_count",
    color="household_type",
    title="Intakes by Household Type (All Time)",
    labels={
        "household_type": "Household Type",
        "intake_count": "Number of Intakes"
    },
    color_discrete_map=household_colors
)

fig_household.update_layout(
    showlegend=False,
    clickmode="event+select",
    height=300,
    margin=dict(l=20, r=20, t=50, b=30)
)


# layout definition
month_dropdown_placeholder = st.empty()
needs_chart_placeholder = st.empty()

col1, col2 = st.columns(2)

with col1:
    selection = st.plotly_chart(
        fig_household,
        use_container_width=True,
        on_select="rerun",
        selection_mode="points",
        key="household_chart"
    )

st.caption("Double click to clear selection")

#filtering by household selection
selected = [
    point["x"]
    for point in selection.selection.points
]


def filter_by_households(df, selected):
    if not selected:
        return df

    return df[
        df["household_type"].isin(selected)
    ]

@st.cache_data
def load_intake_totals():
    return pd.read_csv("data/aggregated/monthly_intakes.csv")

intakes_df = load_intake_totals()

intakes_df = filter_by_households(intakes_df, selected)

# montly intakes 

# If no household is selected, show total intakes
if not selected:
    chart_data = (
        intakes_df
        .groupby("month")["intake_count"]
        .sum()
        .reset_index()
    )

    fig_intakes = px.line(
        chart_data,
        x="month",
        y="intake_count",
        markers=True,
        title="Total Monthly Intakes",
        labels={
            "month": "Month",
            "intake_count": "Number of Intakes"
        },
        color_discrete_sequence=["#636EFA"]
    )

# If household types are selected, show separate lines
else:
    chart_data = filter_by_households(intakes_df, selected)

    fig_intakes = px.line(
        chart_data,
        x="month",
        y="intake_count",
        color="household_type",
        markers=True,
        title="Monthly Intakes by Household Type",
        labels={
            "month": "Month",
            "intake_count": "Number of Intakes",
            "household_type": "Household Type"
        },
        color_discrete_map=household_colors
    )

fig_intakes.update_layout(
    height=300,
    margin=dict(l=30, r=20, t=50, b=30),
    hovermode="x unified"
)

fig_intakes.update_yaxes(range=[0, 15000])
# immediate needs
@st.cache_data
def load_need_totals():
    return pd.read_csv("data/aggregated/monthly_needs.csv")

needs_df = load_need_totals()

needs_df = filter_by_households(needs_df, selected)

# months
available_months = sorted(needs_df["month"].unique())

# pretty dropdown
with month_dropdown_placeholder:
    selected_month = st.selectbox(
        "Select Month for Needs Chart",
        available_months,
        format_func=lambda x: pd.to_datetime(x).strftime("%B %Y")
    )
# month filter
monthly_needs = needs_df[
    needs_df["month"] == selected_month
]

# counts
monthly_needs = (
    monthly_needs
    .groupby("immediate_need")["need_count"]
    .sum()
    .reset_index()
    .sort_values("immediate_need", ascending=True)
)

fig_needs = px.bar(
    monthly_needs,
    x="need_count",
    y="immediate_need",
    color="immediate_need",
    orientation="h",
    title=f"Immediate Needs - {pd.to_datetime(selected_month).strftime('%B %Y')}",
    labels={
        "need_count": "Number of Instances",
        "immediate_need": "Immediate Need"
    },
    text="need_count"
)

fig_needs.update_layout(
    height=450,
    margin=dict(l=20, r=20, t=50, b=30),
    showlegend=False
)
fig_needs.update_xaxes(
    range=[0, 7000]
)

# finish that piece of layout
with needs_chart_placeholder:
    st.plotly_chart(
        fig_needs,
        use_container_width=True
    )
with col2:
    st.plotly_chart(
        fig_intakes,
        use_container_width=True
    )


# adding age demographic data too
#layout
col3, col4 = st.columns(2)
#age of check-in
@st.cache_data
def load_ages():
    return pd.read_csv("data/aggregated/age_counts.csv")

age_df = load_ages()


fig_age = px.bar(
    age_df,
    x="age",
    y="count",
    title="Distribution of Check-In Client Ages (All Time)",
    labels={
        "age": "Age",
        "count": "Number of Intakes"
    },
    color_discrete_sequence=["#d769fc"]
)

fig_age.update_layout(
    height=300,
    margin=dict(l=30, r=20, t=50, b=30),
    xaxis_title="Age",
    yaxis_title="Number of Intakes",
    bargap=0.05
)

with col3:
    st.plotly_chart(
        fig_age,
        use_container_width=True
    )

#monthly children
@st.cache_data
def load_children():
    return pd.read_csv("data/aggregated/monthly_children.csv")

children_df = load_children()

fig_children = px.line(
    children_df,
    x="month",
    y="total_children",
    markers=True,
    title="Monthly Intakes of Children",
    labels={
        "month": "Month",
        "total_children": "Child Intakes"
    },
    color_discrete_sequence=["#636EFA"]
)

fig_children.update_layout(
    height=300,
    margin=dict(l=30, r=20, t=50, b=30),
    hovermode="x unified"
)

with col4:
    st.plotly_chart(
        fig_children,
        use_container_width=True
    )