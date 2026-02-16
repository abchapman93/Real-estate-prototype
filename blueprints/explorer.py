import json

import pandas as pd
import plotly
from flask import Blueprint, render_template, jsonify, request

from utils.data_loader import get_zhvi_data, get_zori_data
from utils.charts import plot_county_trends

explorer_bp = Blueprint("explorer", __name__)


@explorer_bp.route("/")
def explorer():
    zhvi = get_zhvi_data()
    states = sorted(zhvi["StateName"].dropna().unique().tolist())
    min_date = zhvi["date"].min().strftime("%Y-%m-%d")
    max_date = zhvi["date"].max().strftime("%Y-%m-%d")
    # Default start: 24 months before max
    default_start = (pd.Timestamp(max_date) - pd.DateOffset(months=24)).strftime("%Y-%m-%d")
    if default_start < min_date:
        default_start = min_date
    return render_template(
        "explorer.html",
        states=states,
        min_date=min_date,
        max_date=max_date,
        default_start=default_start,
    )


@explorer_bp.route("/api/counties")
def api_counties():
    """Return county list filtered by state(s)."""
    states = request.args.getlist("states")
    zhvi = get_zhvi_data()
    if states:
        filtered = zhvi[zhvi["StateName"].isin(states)]
    else:
        filtered = zhvi
    counties = sorted(filtered["RegionName"].dropna().unique().tolist())
    return jsonify(counties)


@explorer_bp.route("/api/chart-data")
def api_chart_data():
    """Return Plotly chart JSON for selected filters."""
    states = request.args.getlist("states")
    counties = request.args.getlist("counties")
    start = request.args.get("start")
    end = request.args.get("end")

    zhvi = get_zhvi_data()
    zori = get_zori_data()

    # Filter by date
    if start:
        start_ts = pd.Timestamp(start)
        zhvi = zhvi[zhvi["date"] >= start_ts]
        zori = zori[zori["date"] >= start_ts]
    if end:
        end_ts = pd.Timestamp(end)
        zhvi = zhvi[zhvi["date"] <= end_ts]
        zori = zori[zori["date"] <= end_ts]

    # Filter by state
    if states:
        zhvi = zhvi[zhvi["StateName"].isin(states)]
        zori = zori[zori["StateName"].isin(states)]

    # Filter by county
    if counties:
        zhvi = zhvi[zhvi["RegionName"].isin(counties)]
        zori = zori[zori["RegionName"].isin(counties)]

    county_count = zhvi["RegionID"].nunique()

    if county_count > 20:
        return jsonify({
            "home_chart": None,
            "rent_chart": None,
            "county_count": county_count,
            "error": f"Selection includes {county_count} counties. Please narrow to 20 or fewer.",
        })

    if county_count == 0:
        return jsonify({
            "home_chart": None,
            "rent_chart": None,
            "county_count": 0,
            "error": "No data found for the selected filters.",
        })

    # Build charts
    fig_home = plot_county_trends(zhvi, "home_value", "Home Values by County")
    home_json = json.loads(json.dumps(fig_home, cls=plotly.utils.PlotlyJSONEncoder))

    rent_json = None
    if not zori.empty:
        fig_rent = plot_county_trends(zori, "rental_value", "Rental Prices by County")
        rent_json = json.loads(json.dumps(fig_rent, cls=plotly.utils.PlotlyJSONEncoder))

    return jsonify({
        "home_chart": home_json,
        "rent_chart": rent_json,
        "county_count": county_count,
        "error": None,
    })
