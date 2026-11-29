"""Clean and combine the OWID data: split countries from aggregates, merge files, compute shares.""" 
import pandas as pd

from powerplanet.loader import ENERGY_SOURCES

KEYS = [
    "country",
    "year",]
MIX_COLUMNS = [f"{source}_consumption" for source in ENERGY_SOURCES]

def split_countries_aggregates(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Separate real countries from aggregates such as World or Europe.

    Parameters
    ----------
    df : pd.DataFrame
        Any OWID table with an iso_code column.

    Returns
    -------
    tuple of pd.DataFrame
        Two tables: countries (iso_code is filled) and aggregates (iso_code is empty).
    """
    is_country = df['iso_code'].notnull()
    countries = df[is_country]
    aggregates = df[~is_country]
    return countries, aggregates

def merge_co2_and_energy(co2_df: pd.DataFrame, energy_df: pd.DataFrame) -> pd.DataFrame:
    """Put CO2 data and the energy mix into one table, matching rows by country and year.

    Every row of the CO2 table is kept. Years without energy data get empty values.
    Only the 9 energy source columns are taken from the energy table, so columns
    such as gdp are not duplicated.

    Parameters
    ----------
    co2_df : pd.DataFrame
        Table from load_co2_data.
    energy_df : pd.DataFrame
        Table from load_energy_data.

    Returns
    -------
    pd.DataFrame
        CO2 table with the 9 *_consumption columns added.

    Raises
    ------
    pandas.errors.MergeError
        If a country and year pair appears twice in one of the tables.
    """
    energy_mix = energy_df[KEYS + MIX_COLUMNS]
    return co2_df.merge(energy_mix, on=KEYS, how='left', validate='one_to_one')

def add_energy_shares(df: pd.DataFrame) -> pd.DataFrame:
    """Add the share of each energy source in percent.

    The share is the source divided by the sum of all 9 sources, times 100.
    If any of the 9 sources is missing in a row, all shares of that row stay empty,
    so a row with only coal known never shows 100 % coal.

    Parameters
    ----------
    df : pd.DataFrame
        Table with the 9 *_consumption columns.

    Returns
    -------
    pd.DataFrame
        Copy of the table with 9 new *_share columns.
    """
    df = df.copy()
    total = df[MIX_COLUMNS].sum(axis=1, skipna=False)
    for source in ENERGY_SOURCES:
        df[f"{source}_share"] = df[f"{source}_consumption"] / total * 100
    return df

def add_gdp_per_capita(df: pd.DataFrame) -> pd.DataFrame:
    """Add GDP per person: GDP divided by population.

    Parameters
    ----------
    df : pd.DataFrame
        Table with gdp and population columns.

    Returns
    -------
    pd.DataFrame
        Copy of the table with a new gdp_per_capita column.
    """
    df = df.copy()
    df['gdp_per_capita'] = df['gdp'] / df['population']
    return df