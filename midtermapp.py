import altair as alt
import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Stockholm Airbnb Dashboard", layout="wide")
st.markdown(
    """
    <style>
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * {
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("Stockholm Airbnb Market: Stay Length, Occupancy, and Ratings")
st.caption("Data sourced from Inside Airbnb (Stockholm, scrape date 2026-09-25) at https://insideairbnb.com/get-the-data/.")


@st.cache_data
def load(name):
    return pd.read_csv(f"data/{name}.csv")


metrics = load("metrics")                                   # pattern 1: a CSV exported from Colab
ranking = metrics[metrics["metric"] == "ranking"]
trend = metrics[metrics["metric"] == "trend"]

# pattern 2: run the SQL right here with DuckDB, straight over the CSV file
kpis = duckdb.sql("""
    SELECT label, value
    FROM 'data/metrics.csv'
    WHERE metric = 'kpi'
""").df()

c1, c2, c3 = st.columns(3)
c1.metric(kpis["label"].iloc[0], f"{kpis['value'].iloc[0]:.2f}%")
c2.metric(kpis["label"].iloc[1], f"{kpis['value'].iloc[1]:+.2f} points")
c3.metric(kpis["label"].iloc[2], f"{kpis['value'].iloc[2]:.2f}%")

#Bar
st.subheader("Average Minimum Nights by Neighborhood (ordered from highest to lowest average price)")
st.altair_chart(
alt.Chart(ranking).mark_bar().encode(
    x=alt.X("label:N", sort=None, title="Neighborhood", axis=alt.Axis(labelAngle=-90)),
    y=alt.Y("value:Q", title="Average Minimum Nights"),
    ).properties(height=500),
use_container_width=True,
)

#Line
st.subheader("Monthly Occupancy (%)")
# Altair keeps the months in calendar order (st.line_chart would sort the names alphabetically)
st.altair_chart(
    alt.Chart(trend).mark_line(point=True).encode(
         x=alt.X("label:N", sort=None, title="Month"),
         y=alt.Y("value:Q", title="Occupancy (%)"),
     ).properties(height=500),
    use_container_width=True,
)

st.header("Recommendations")
st.markdown(
    """
1. **Keep short stays as the default.** About 58% of listings allow short-term stays from 2-6 days, with an additional 29.01%
   of one-night only listings. Flexible minimum-night rules are what the market expects, and can be made into a criteria for 
   superhost status to incentivize flexibility in bookings from hosts. 
2. **Promote long stays in Skarpnäcks and Rinkeby-Tensta.** Other queries
    have identified Södermalms as a high-yield nieghborhood and Farsta as
    untapped but profitable for its middle ground price. This graph highlights
    Skarpnäcks and Rinkeby-Tensta for their highest average minimum nights (9.7 and 8.3),
    making them the natural places to market monthly stays especially during lower occupancy months.
3. **Don't count on occupancy alone for ratings.** High-occupancy listings rate only 0.12
   points above low-occupancy listings (0.06 above market average) and have a lower superhost share by 2%, so good amenities and
   service still have to be earned. Occupancy surprisingly peaks at around 57% in October rather than the summer.
"""
)
