"""Page classifying countries by decoupling of CO2 from GDP."""

import streamlit as st

from powerplanet.analysis import (
    DECOUPLING_END,
    DECOUPLING_START,
    add_decoupling_category,
    compute_changes,
)
from powerplanet.datasets import get_countries
from powerplanet.loader import DataLoadError
from powerplanet.plots import plot_category_counts, plot_decoupling

LARGEST_ECONOMIES = 10

st.title("Decoupling")
st.write(f"Change of GDP and CO2 between {DECOUPLING_START} and {DECOUPLING_END}.")
st.caption(
    "Categories use total CO2 of a country, not CO2 per person. "
    "A country can cut CO2 per person and still raise its total if the population grows fast "
    "(for example, Qatar)."
)

try:
    countries = get_countries()
except DataLoadError as error:
    st.error(f"Could not load data: {error}")
    st.stop()

result = add_decoupling_category(
    compute_changes(countries, DECOUPLING_START, DECOUPLING_END)
)

st.plotly_chart(plot_category_counts(result), theme=None)
st.plotly_chart(plot_decoupling(result), theme=None)

counts = result["category"].value_counts()
absolute = result[result["category"] == "Absolute decoupling"]
deepest_cut = absolute["co2_change"].idxmin()
gdp_at_end = countries[countries["year"] == DECOUPLING_END].set_index("country")["gdp"]
largest = gdp_at_end.reindex(result.index).nlargest(LARGEST_ECONOMIES).index
largest_absolute = [name for name in largest if name in absolute.index]
st.subheader("Findings")
st.markdown(
    f"- **{counts['Absolute decoupling']}** of {len(result)} countries grew GDP and cut total CO2.\n"
    f"- Among the {LARGEST_ECONOMIES} largest economies in {DECOUPLING_END}, "
    f"{len(largest_absolute)} decoupled absolutely: **{', '.join(largest_absolute)}**.\n"
    f"- Deepest CO2 cut with a growing economy: **{deepest_cut}** "
    f"(CO2 {absolute.loc[deepest_cut, 'co2_change']:+.0f}%, "
    f"GDP {absolute.loc[deepest_cut, 'gdp_change']:+.0f}%).\n"
    f"- Most countries (**{counts['Relative decoupling']}**) decoupled only relatively: "
    f"CO2 still grew, just slower than GDP."
)

category = st.selectbox("Category", sorted(result["category"].unique()))
selected = result[result["category"] == category]
st.dataframe(selected.sort_values("gdp_change", ascending=False).round(1))
