import plotly.express as px
import pandas as pd


def plot_national_trend(df: pd.DataFrame, value_col: str, title: str):
    """Create a line chart for national-level trends."""
    fig = px.line(df, x="date", y=value_col, title=title)
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="USD ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",.0f",
        hovermode="x unified",
    )
    fig.update_traces(
        hovertemplate="%{y:$,.0f}",
    )
    return fig


def plot_county_trends(df: pd.DataFrame, value_col: str, title: str):
    """Create a multi-line chart with one line per county."""
    df = df.copy()
    df["county_label"] = df["RegionName"] + ", " + df["State"]
    fig = px.line(
        df,
        x="date",
        y=value_col,
        color="county_label",
        title=title,
    )
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="USD ($)",
        yaxis_tickprefix="$",
        yaxis_tickformat=",.0f",
        legend_title="County",
        hovermode="x unified",
    )
    fig.update_traces(
        hovertemplate="%{y:$,.0f}",
    )
    return fig
