# main.py
from flask import Flask, jsonify, render_template, send_from_directory
import os
import json
from datetime import datetime, timedelta

app = Flask(__name__)

# ------------ CONFIG ------------

# https://tylerconlon.com/wx/logs/
STATIONS = ["wx_east_st", "wx_waverly"]

# where data is stored locally
DATA_DIR = "data"

# variables
CHART_FIELDS = {
    "temperature": "temps_avg_f",
    "wind_speed": "vel_avg_mph",
    "wind_dir": "dir_avg_deg",
    "lux": "lux_avg_lx",
    "rain": "rain_inc_in",
}

# had to look this up because my data folder would not populate
# when I added this it finally worked
# datetime was having issues with the timezone info
def parse_iso_dt(dt_str: str) -> datetime:
    if dt_str.endswith("Z"):
        dt_str = dt_str[:-1] + "+00:00"

    dt = datetime.fromisoformat(dt_str)

    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)

    return dt

# getting the range of dates
def daterange(start_date, end_date):
    cur = start_date
    while cur <= end_date:
        yield cur
        cur += timedelta(days=1)

# getting time windows so you can switch between day, week, month, year
def get_time_window(window: str):
    """
    window = 'day' | 'week' | 'month' | 'year'
    Returns (start_dt, end_dt) as naive datetimes.
    """
    now = datetime.now()

    if window == "day":
        start = now - timedelta(days=1)
    elif window == "week":
        start = now - timedelta(days=7)
    elif window == "month":
        start = now - timedelta(days=30)
    elif window == "year":
        start = now - timedelta(days=365)
    else:
        # default to last day
        start = now - timedelta(days=1)

    return start, now

# load data from stations for the given time window
def load_readings_for_station(station: str, start_dt: datetime, end_dt: datetime):
    readings = []
    start_date = start_dt.date()
    end_date = end_dt.date()

    for day in daterange(start_date, end_date):
        fname = day.strftime("%Y%m%d.txt")
        path = os.path.join(DATA_DIR, station, fname)
        if not os.path.exists(path):
            continue  

        print("Reading from", path)

        with open(path, "r") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue

                dt_str = rec.get("dt") or rec.get("svr_dt")
                if not dt_str:
                    continue

                try:
                    dt = parse_iso_dt(dt_str)
                except ValueError:
                    continue

                if start_dt <= dt <= end_dt:
                    rec["_dt"] = dt
                    readings.append(rec)

    print(f"Loaded {len(readings)} records for {station}")
    readings.sort(key=lambda r: r["_dt"])
    return readings

# compile the time series for a given field
def make_time_series(readings, field_name: str):
    series = []
    for rec in readings:
        if field_name not in rec or rec[field_name] is None:
            continue
        try:
            val = float(rec[field_name])
        except (TypeError, ValueError):
            continue
        series.append({"dt": rec["_dt"].isoformat(), "value": val})
    return series

# finding min and max values for each of the variables 
def compute_extremes(readings):
    """
    For Part 2: min/max for temperature, wind, rain.
    Returns dict[field] = {label, min: {value, dt}, max: {value, dt}}
    """
    metrics = {
        "temps_avg_f": {"label": "Air Temp (°F)", "min": None, "max": None},
        "vel_avg_mph": {"label": "Wind Speed (mph)", "min": None, "max": None},
        "rain_inc_in": {"label": "Rain Increment (in)", "min": None, "max": None},
    }

    for rec in readings:
        dt = rec.get("_dt")
        if not dt:
            continue
        for field, meta in metrics.items():
            if field not in rec or rec[field] is None:
                continue
            try:
                v = float(rec[field])
            except (TypeError, ValueError):
                continue

            if meta["min"] is None or v < meta["min"]["value"]:
                meta["min"] = {"value": v, "dt": dt.isoformat()}
            if meta["max"] is None or v > meta["max"]["value"]:
                meta["max"] = {"value": v, "dt": dt.isoformat()}

    return metrics


## routes!!

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/static/<path:filename>")
def static_files(filename):
    return send_from_directory("static", filename)

# graphs!!
@app.route("/api/series/<window>")
def api_series(window):
    start_dt, end_dt = get_time_window(window)

    payload = {
        "window": window,
        "start": start_dt.isoformat(),
        "end": end_dt.isoformat(),
        "stations": {},
    }

    for station in STATIONS:
        readings = load_readings_for_station(station, start_dt, end_dt)
        station_data = {}
        for chart_name, field in CHART_FIELDS.items():
            station_data[chart_name] = make_time_series(readings, field)
        payload["stations"][station] = station_data

    return jsonify(payload)

# the extremes table!!
@app.route("/api/extremes/<window>")
def api_extremes(window):
    """
    Extremes endpoint for Part 2.
    Returns min/max temp, wind, rain per station for the given window.
    """
    start_dt, end_dt = get_time_window(window)

    payload = {
        "window": window,
        "start": start_dt.isoformat(),
        "end": end_dt.isoformat(),
        "stations": {},
    }

    for station in STATIONS:
        readings = load_readings_for_station(station, start_dt, end_dt)
        payload["stations"][station] = compute_extremes(readings)

    return jsonify(payload)

# slayyyyyyyyyyyyyyyyyyy it works 

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
