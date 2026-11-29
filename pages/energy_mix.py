"""Page showing which energy sources a country uses over time."""

import pandas as pd
import streamlit as st

from powerplanet.cleaning import split_countries_aggregates
from powerplanet.datasets import get_energy_mix
from powerplanet.loader import DataLoadError
from powerplanet.plots import SHARE_COLUMNS, SOURCE_LABELS, plot_energy_mix

DEFAULT_COUNTRY = "Italy"

st.title("Energy Mix")
st.caption(
    "Share of each source in primary energy consumption. "
    "Data by source starts in 1965; a year is shown only when all 9 sources are known."
)

try:
    df = get_energy_mix()
except DataLoadError as error:
    st.error(f"Could not load data: {error}")
    st.stop()

countries, _ = split_countries_aggregates(df)
options = sorted(countries['country'].unique())
country = st.selectbox("Select a country", options, index=options.index(DEFAULT_COUNTRY))

complete = df[df["country"] == country].dropna(subset=SHARE_COLUMNS)
if complete.empty:
    st.info(f"No energy mix data for {country}.")
    st.stop()

st.plotly_chart(plot_energy_mix(df, country), theme=None)

years = complete["year"].tolist()
year = st.select_slider("Year", options=years, value=years[-1])
row = complete[complete["year"] == year].iloc[0]
table = pd.DataFrame(
    {
        "Source": [SOURCE_LABELS[column] for column in SHARE_COLUMNS],
        "Share (%)": [row[column] for column in SHARE_COLUMNS],
    }
)
st.dataframe(
    table.sort_values("Share (%)", ascending=False).round(1),
    hide_index=True,
)
