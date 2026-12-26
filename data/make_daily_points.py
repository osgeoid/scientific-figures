"""Daily rainfall at one point from CHIRPS v3 (daily, rnl) and AgERA5, and AgERA5 monthly totals.

Usage:
  python data/make_daily_points.py --chirps DIR --agera5 DIR [--lat -6.125] [--lon 106.825] [--name jakarta]

--chirps  a folder of CHIRPS v3 daily files, one per year, variable `precip` (mm/day), here exported from
          Google Earth Engine (UCSB-CHC/CHIRPS/V3/DAILY_RNL) for Indonesia: chirps3_rnl_daily_idn_<year>.nc
--agera5  a folder of AgERA5 daily files, one per year, variable `Precipitation_Flux` (mm/day), from the
          Copernicus Climate Data Store (doi:10.24381/cds.6c68c9bb): agera5_precip_<year>.nc

Each dataset's grid cell that contains the point is used. Writes, in data/:
  chirps3-<name>-daily.csv    date, rain_mm   (every year in the CHIRPS folder)
  agera5-<name>-daily.csv     date, rain_mm   (the same years as the CHIRPS folder)
  agera5-<name>-monthly.csv   year, month, rain_mm   (1981-2025, to match chirps3-<name>-monthly.csv)
"""
import argparse
from pathlib import Path

import pandas as pd
import xarray as xr

ap = argparse.ArgumentParser()
ap.add_argument("--chirps", required=True)
ap.add_argument("--agera5", required=True)
ap.add_argument("--lat", type=float, default=-6.125)
ap.add_argument("--lon", type=float, default=106.825)
ap.add_argument("--name", default="jakarta")
a = ap.parse_args()
OUT = Path(__file__).parent


def point(path, var):
    with xr.open_dataset(path) as ds:
        c = ds[var].sel(lat=a.lat, lon=a.lon, method="nearest").load()
    return c.to_series(), float(c.lat), float(c.lon)


def write(df, name, header):
    with open(OUT / name, "w", encoding="utf-8", newline="\n") as f:
        f.write(header)
        df.to_csv(f, index=False)
    print(f"{name}: {len(df)} rows")


def where(lat, lon):
    return f"{abs(lat):.3f} {'S' if lat < 0 else 'N'}, {lon:.3f} E"


ch_files = sorted(Path(a.chirps).glob("*.nc"))
years = [int(f.stem[-4:]) for f in ch_files]
parts = [point(f, "precip") for f in ch_files]
ch = pd.concat([p[0] for p in parts])
ch_at = where(parts[0][1], parts[0][2])

ag_parts = {y: point(Path(a.agera5) / f"agera5_precip_{y}.nc", "Precipitation_Flux") for y in range(1981, 2026)}
ag = pd.concat([p[0] for p in ag_parts.values()])
ag_at = where(ag_parts[1981][1], ag_parts[1981][2])

src_ch = "# Source: CHIRPS v3.0 daily (rnl), Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P.\n"
src_ag = ("# Source: AgERA5 (Copernicus Climate Change Service), doi:10.24381/cds.6c68c9bb, "
          "derived from the ERA5 reanalysis. Days run 00-24 local time.\n")
made = "# Made by data/make_daily_points.py.\n"

d = ch.rename("rain_mm").round(2).rename_axis("date").reset_index()
d["date"] = d["date"].dt.strftime("%Y-%m-%d")
write(d, f"chirps3-{a.name}-daily.csv",
      f"# CHIRPS v3.0 daily rainfall (mm), grid cell centred at {ch_at} (0.05 degree). Days run 00-00 UTC.\n"
      + src_ch + made)

agd = ag[ag.index.year.isin(years)].rename("rain_mm").round(2).rename_axis("date").reset_index()
agd["date"] = agd["date"].dt.strftime("%Y-%m-%d")
write(agd, f"agera5-{a.name}-daily.csv",
      f"# AgERA5 daily precipitation (mm), grid cell centred at {ag_at} (0.1 degree).\n" + src_ag + made)

m = ag.groupby([ag.index.year, ag.index.month]).agg(["sum", "count"])
m.index.names = ["year", "month"]
m = m[m["count"] >= 28].reset_index().rename(columns={"sum": "rain_mm"})[["year", "month", "rain_mm"]]
m["rain_mm"] = m["rain_mm"].round(1)
write(m, f"agera5-{a.name}-monthly.csv",
      f"# AgERA5 monthly precipitation (sum of daily values, mm), grid cell centred at {ag_at} (0.1 degree).\n"
      + src_ag + made)
