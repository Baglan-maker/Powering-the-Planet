"""Page comparing CO2 per capita with GDP per capita across countries."""

import streamlit as st

from powerplanet.analysis import add_expected_co2, fit_log_log, spearman_correlation
from powerplanet.datasets import get_countries
from powerplanet.loader import DataLoadError
from powerplanet.plots import plot_emissions_vs_gdp

FIRST_YEAR = 1990
LAST_YEAR = 2022
OUTLIER_COUNT = 5
FINDINGS_COUNT = 3
OUTLIER_COLUMNS = {
    "country": "Country",
    "gdp_per_capita": "GDP per capita (USD)",
    "co2_per_capita": "CO2 per capita (t)",
    "expected_co2": "Expected CO2 (t)",
    "times_vs_expected": "Actual / expected",
}

st.title("Emissions vs GDP")

try:
    countries = get_countries()
except DataLoadError as error:
    st.error(f"Could not load data: {error}")
    st.stop()

year = st.slider("Year", FIRST_YEAR, LAST_YEAR, LAST_YEAR)
data = countries[countries["year"] == year]

regression = fit_log_log(data)
correlation = spearman_correlation(data)

st.caption(
    "Each dot is a country. Both axes are logarithmic: every gridline is 10 times the previous one."
)

left, middle, right = st.columns(3)
left.metric("Slope (log-log)", f"{regression.slope:.2f}")
left.caption(
    f"A country 10 times richer than another emits about "
    f"{10 ** regression.slope:.0f} times more CO2 per person."
)
middle.metric("R²", f"{regression.rvalue ** 2:.2f}")
middle.caption(
    f"Income explains {regression.rvalue ** 2:.0%} of the differences in CO2 per person."
)
right.metric("Spearman ρ", f"{correlation.statistic:.2f}")
right.caption(
    "How well the ranking by income matches the ranking by CO2 (1 = identical)."
)

st.plotly_chart(plot_emissions_vs_gdp(data, regression), theme=None)
st.caption(
    "Dots above the red line emit more than expected for their income, dots below emit less."
)

outliers = add_expected_co2(data, regression).sort_values("times_vs_expected")
cleaner, dirtier = st.columns(2)
cleaner.subheader("Cleaner than expected")
cleaner.dataframe(
    outliers.head(OUTLIER_COUNT)[list(OUTLIER_COLUMNS)].rename(columns=OUTLIER_COLUMNS).round(2),
    hide_index=True,
)
dirtier.subheader("Dirtier than expected")
dirtier.dataframe(
    outliers.tail(OUTLIER_COUNT)[list(OUTLIER_COLUMNS)].iloc[::-1].rename(columns=OUTLIER_COLUMNS).round(2),
    hide_index=True,
)

cleanest = ", ".join(outliers["country"].head(FINDINGS_COUNT))
dirtiest = ", ".join(outliers["country"].tail(FINDINGS_COUNT).iloc[::-1])
findings = [
    (
        f"In {year}, income explains **{regression.rvalue ** 2:.0%}** of the differences "
        f"in CO2 per person between countries."
    )
]
if year != FIRST_YEAR:
    baseline = fit_log_log(countries[countries["year"] == FIRST_YEAR])
    trend = "weaker" if regression.slope < baseline.slope else "stronger"
    findings.append(
        f"The slope changed from **{baseline.slope:.2f}** in {FIRST_YEAR} to "
        f"**{regression.slope:.2f}** in {year}: the link between income and CO2 is {trend} "
        f"than in {FIRST_YEAR}."
    )
findings.append(
    f"Cleanest for their income: **{cleanest}**. Dirtiest for their income: **{dirtiest}**."
)
st.subheader("Findings")
st.markdown("\n".join(f"- {line}" for line in findings))
