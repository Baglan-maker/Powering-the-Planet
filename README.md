# Powering the Planet

Which countries grew their economy while cutting CO2, and how did their energy mix change?

This is a Streamlit app built on open data from Our World in Data. It has three pages, one for each part of the question.

| Page | Question | Method |
|---|---|---|
| **Energy Mix** | Which energy sources does a country use, and how did that change since 1965? | Share of each of 9 sources in primary energy consumption |
| **Emissions vs GDP** | Do richer countries emit more CO2 per person? | Log-log linear regression and Spearman rank correlation |
| **Decoupling** | Which countries grew GDP between 2000 and 2022 without growing CO2? | Percent change of GDP and CO2, four categories |

## Main findings

- **Richer means more CO2, but less than before.** In 2022 a country 10 times richer than another emits about 11 times more CO2 per person (log-log slope 1.05, R² = 0.83, Spearman ρ = 0.90). In 1990 the slope was 1.48, so the link between income and emissions has weakened.
- **Income is not destiny.** Some rich countries emit far less than their income predicts (Switzerland at 0.27 of the expected value, Sweden at 0.35), mostly thanks to hydro and nuclear power. Countries rich in coal, oil and gas emit far more (Turkmenistan at 4.5 times the expected value).
- **42 of 164 countries decoupled absolutely between 2000 and 2022:** GDP went up and total CO2 went down. Examples are France (GDP +31.5 %, CO2 −27.8 %), Germany, the United Kingdom and the United States. 81 countries decoupled relatively (CO2 grew more slowly than GDP, for example China and India), 35 did not decouple, and 6 had a shrinking economy.

## Data

Both files come from [Our World in Data](https://ourworldindata.org) and are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| File | Source | Used for |
|---|---|---|
| `owid-co2-data.csv` | [owid/co2-data](https://github.com/owid/co2-data) | `co2`, `co2_per_capita`, `gdp`, `population` |
| `owid-energy-data.csv` | [owid/energy-data](https://github.com/owid/energy-data) | consumption of coal, oil, gas, nuclear, hydro, solar, wind, biofuel and other renewables (TWh) |

The files are downloaded automatically into `data/` on the first run and are not stored in the repository. The column descriptions are in the OWID codebooks ([CO2](https://github.com/owid/co2-data/blob/master/owid-co2-codebook.csv), [energy](https://github.com/owid/energy-data/blob/master/owid-energy-codebook.csv)).

How the data is prepared:

- **Countries only.** Rows without an `iso_code` are aggregates such as World or Europe and are left out of the country comparisons.
- **One table.** The two files are joined on country and year with a left join, so no CO2 rows are lost when energy data is missing.
- **Energy shares are computed from consumption.** A share is shown only when all 9 sources are known, so a year with only coal reported never shows 100 % coal. Detailed energy data starts in 1965.
- **GDP per person** is `gdp / population`. GDP ends in 2022, so the GDP pages stop there.
- **Empty means unknown, zero means zero.** Empty values are never filled in.

## Libraries

| Library | Used for |
|---|---|
| pandas | reading, cleaning and joining the tables |
| numpy | logarithms and value ranges |
| scipy | linear regression (`linregress`) and Spearman correlation (`spearmanr`) |
| plotly | interactive charts |
| streamlit | the web app |
| requests | downloading the data files |
| jupyterlab | exploring the data |

## Setup

Requires Python 3.11 or newer.

```bash
git clone https://github.com/Baglan-maker/Powering-the-Planet.git
cd Powering-the-Planet
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows, activate the environment with `.venv\Scripts\activate`.

## Run

```bash
streamlit run app.py
```

The app opens at http://localhost:8501. The first start takes a few seconds longer because the data files are downloaded.

## Project structure

```
app.py                  entry point, declares the three pages
pages/
  energy_mix.py         energy mix of one country, with a table for one year
  emissions_vs_gdp.py   CO2 vs GDP per person, regression and outliers
  decoupling.py         decoupling categories for 2000-2022
powerplanet/
  loader.py             downloads and reads the CSV files, raises DataLoadError
  cleaning.py           splits countries from aggregates, joins files, computes shares
  analysis.py           regression, Spearman correlation, decoupling categories
  plots.py              Plotly figures with one shared style
  datasets.py           cached tables used by the pages
.streamlit/config.toml  app theme
```

## Screenshots

![Energy Mix](docs/energy_mix.png)
![Emissions vs GDP](docs/emissions_vs_gdp.png)
![Decoupling](docs/decoupling.png)
