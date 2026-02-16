import json

import plotly
from flask import Blueprint, render_template

from utils.data_loader import get_zhvi_data, get_zori_data, get_national_trends, get_top_movers
from utils.charts import plot_national_trend

dashboard_bp = Blueprint("dashboard", __name__)


def _format_movers(df, value_col):
    """Convert a top-movers DataFrame to a list of dicts for Jinja rendering."""
    rows = []
    for _, row in df.iterrows():
        rows.append({
            "county": row["RegionName"],
            "state": row["StateName"],
            "price_then": f"${row[f'{value_col}_then']:,.0f}",
            "price_now": f"${row[f'{value_col}_now']:,.0f}",
            "pct_change": row["pct_change"],
            "pct_display": f"{row['pct_change']:+.1f}%",
        })
    return rows


@dashboard_bp.route("/")
def dashboard():
    zhvi = get_zhvi_data()
    zori = get_zori_data()

    zhvi_trend = get_national_trends(zhvi, "home_value")
    zori_trend = get_national_trends(zori, "rental_value")

    fig_home = plot_national_trend(zhvi_trend, "home_value", "Average Home Value (National)")
    fig_rent = plot_national_trend(zori_trend, "rental_value", "Average Rental Price (National)")

    chart_home = json.dumps(fig_home, cls=plotly.utils.PlotlyJSONEncoder)
    chart_rent = json.dumps(fig_rent, cls=plotly.utils.PlotlyJSONEncoder)

    top_gainers, top_losers = get_top_movers(zhvi, "home_value")
    gainers = _format_movers(top_gainers, "home_value")
    losers = _format_movers(top_losers, "home_value")

    return render_template(
        "dashboard.html",
        chart_home=chart_home,
        chart_rent=chart_rent,
        gainers=gainers,
        losers=losers,
    )
