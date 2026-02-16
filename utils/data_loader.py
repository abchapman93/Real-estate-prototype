import logging
import os
import urllib.request
from functools import lru_cache

import pandas as pd

logger = logging.getLogger(__name__)

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")

ZHVI_URL = "https://files.zillowstatic.com/research/public_csvs/zhvi/County_zhvi_uc_sfrcondo_tier_0.33_0.67_sm_sa_month.csv"
ZORI_URL = "https://files.zillowstatic.com/research/public_csvs/zori/County_zori_uc_sfrcondomfr_sm_sa_month.csv"

ZHVI_PATH = os.path.join(DATA_DIR, "zhvi.csv")
ZORI_PATH = os.path.join(DATA_DIR, "zori.csv")


def download_if_missing(url: str, filepath: str) -> None:
    """Download a file from url if it doesn't already exist locally."""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(filepath):
        logger.info("Downloading %s...", os.path.basename(filepath))
        urllib.request.urlretrieve(url, filepath)


def _is_date_col(col: str) -> bool:
    """Check if a column name looks like a date (YYYY-MM-DD)."""
    try:
        pd.Timestamp(col)
        return True
    except (ValueError, TypeError):
        return False


def load_and_reshape(filepath: str, value_name: str) -> pd.DataFrame:
    """Read a wide-format Zillow CSV and reshape to long format."""
    df = pd.read_csv(filepath)
    date_cols = [c for c in df.columns if _is_date_col(c)]
    meta_cols = [c for c in df.columns if c not in date_cols]
    df_long = pd.melt(
        df,
        id_vars=meta_cols,
        value_vars=date_cols,
        var_name="date",
        value_name=value_name,
    )
    df_long["date"] = pd.to_datetime(df_long["date"])
    df_long = df_long.dropna(subset=[value_name])
    return df_long


@lru_cache(maxsize=1)
def get_zhvi_data() -> pd.DataFrame:
    """Load and cache ZHVI (home value) data."""
    download_if_missing(ZHVI_URL, ZHVI_PATH)
    return load_and_reshape(ZHVI_PATH, "home_value")


@lru_cache(maxsize=1)
def get_zori_data() -> pd.DataFrame:
    """Load and cache ZORI (rental value) data."""
    download_if_missing(ZORI_URL, ZORI_PATH)
    return load_and_reshape(ZORI_PATH, "rental_value")


def get_national_trends(df: pd.DataFrame, value_col: str, months: int = 12) -> pd.DataFrame:
    """Compute average national trend over the last N months."""
    max_date = df["date"].max()
    min_date = max_date - pd.DateOffset(months=months)
    recent = df[df["date"] > min_date]
    trend = recent.groupby("date")[value_col].mean().reset_index()
    trend = trend.sort_values("date")
    return trend


def get_top_movers(df: pd.DataFrame, value_col: str, n: int = 5):
    """Return top N counties with largest annual increase and decrease."""
    max_date = df["date"].max()
    target_date = max_date - pd.DateOffset(months=12)
    available_dates = df["date"].unique()
    prior_date = min(available_dates, key=lambda d: abs(d - target_date))

    recent = df[df["date"] == max_date][["RegionID", "RegionName", "StateName", "State", value_col]].copy()
    prior = df[df["date"] == prior_date][["RegionID", value_col]].copy()

    merged = recent.merge(prior, on="RegionID", suffixes=("_now", "_then"))
    merged["pct_change"] = (
        (merged[f"{value_col}_now"] - merged[f"{value_col}_then"])
        / merged[f"{value_col}_then"]
        * 100
    )

    top_gainers = merged.nlargest(n, "pct_change")
    top_losers = merged.nsmallest(n, "pct_change")
    return top_gainers, top_losers
