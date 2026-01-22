# sync_logs.py
import os
import requests
from datetime import datetime, timedelta

BASE = "https://tylerconlon.com/wx/logs"
STATIONS = ["wx_east_st", "wx_waverly"]
DATA_DIR = "data"

# earliest date I could find logs for
FIRST_DATE = datetime(2025, 5, 24).date()  # 20250524.txt


def ensure_station_dir(station: str) -> str:
    station_dir = os.path.join(DATA_DIR, station)
    os.makedirs(station_dir, exist_ok=True)
    return station_dir

# ARE WE UPDATED?
def existing_latest_date(station_dir: str):
    dates = []
    for name in os.listdir(station_dir):
        if not name.endswith(".txt"):
            continue

        try:
            d = datetime.strptime(name[:8], "%Y%m%d").date()
            dates.append(d)
        except ValueError:
            continue

    return max(dates) if dates else None


def daterange(start_date, end_date):
    cur = start_date
    while cur <= end_date:
        yield cur
        cur += timedelta(days=1)


def sync_station(station: str):
    print(f"\n=== Syncing station: {station} ===")

    station_dir = ensure_station_dir(station)
    latest = existing_latest_date(station_dir)
    today = datetime.now().date()

    if latest is None:
        # data folder is empty????
        start_date = FIRST_DATE
    else:
        # get the new file!!!!!
        start_date = latest + timedelta(days=1)

    if start_date > today:
        print("Up to date; no new files to fetch.")
        return

    for day in daterange(start_date, today):
        fname = day.strftime("%Y%m%d.txt")
        url = f"{BASE}/{station}/{fname}"
        local_path = os.path.join(station_dir, fname)

        # DO NOT RE_DOWNLOAD FILES
        if os.path.exists(local_path):
            print(f"[{station}] Already have {fname}, skipping.")
            continue

        # please for the love of god print that whats suppose to happen is happening    
        print(f"[{station}] Fetching {url}")
        try:
            r = requests.get(url, timeout=10)
        except Exception as e:
            print(f"[{station}] Error fetching {url}: {e}")
            continue

        if r.status_code == 200:
            with open(local_path, "wb") as f:
                f.write(r.content)
            print(f"[{station}] Saved {local_path}")
        else:
            print(f"[{station}] No file on server for {fname} "
                  f"(status {r.status_code})")


if __name__ == "__main__":
    for st in STATIONS:
        sync_station(st)

