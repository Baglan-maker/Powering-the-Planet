"""Page showing which energy sources a country uses over time."""

import pandas as pd
import streamlit as st

from powerplanet.cleaning import split_countries_aggregates
from powerplanet.datasets import get_energy_mix
from powerplanet.loader import DataLoadError
from powerplanet.plots import SHARE_COLUMNS, SOURCE_LABELS, plot_energy_mix

DEFAULT_COUNTRY = "Italy"
FOSSIL_COLUMNS = ["coal_share", "oil_share", "gas_share"]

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
with_mix = countries.dropna(subset=SHARE_COLUMNS)
options = sorted(with_mix["country"].unique())
country = st.selectbox("Select a country", options, index=options.index(DEFAULT_COUNTRY))
st.caption(f"{len(options)} countries have complete energy mix data.")

complete = with_mix[with_mix["country"] == country]

st.plotly_chart(plot_energy_mix(df, country), theme=None)

first = complete.iloc[0]
last = complete.iloc[-1]
first_shares = first[SHARE_COLUMNS].astype(float)
last_shares = last[SHARE_COLUMNS].astype(float)
change = last_shares - first_shares
st.subheader("Findings")
st.markdown(
    f"- In {int(first['year'])} the largest source was **{SOURCE_LABELS[first_shares.idxmax()]}** "
    f"({first_shares.max():.0f}%). In {int(last['year'])} it is "
    f"**{SOURCE_LABELS[last_shares.idxmax()]}** ({last_shares.max():.0f}%).\n"
    f"- Coal, oil and gas together went from **{first_shares[FOSSIL_COLUMNS].sum():.0f}%** "
    f"to **{last_shares[FOSSIL_COLUMNS].sum():.0f}%**.\n"
    f"- Biggest gain: **{SOURCE_LABELS[change.idxmax()]}** ({change.max():+.1f} points). "
    f"Biggest loss: **{SOURCE_LABELS[change.idxmin()]}** ({change.min():+.1f} points)."
)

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
