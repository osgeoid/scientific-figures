"""Monthly rainfall at one CHIRPS v3 grid cell, from the dekadal (10-day) product.

Usage:
  python data/make_chirps3_point.py PATH_TO_DEKAD_NETCDF [--lat -6.15] [--lon 106.85] [--name jakarta]

The input is a CHIRPS v3 dekadal file with a variable `precip` (mm per dekad) on a lat/lon grid, such as
one built from https://data.chc.ucsb.edu/products/CHIRPS/v3.0/ (about 20 GB for the globe, 1981 to 2025).
The script picks the grid cell nearest the point, sums the three dekads of each month, and writes
data/chirps3-<name>-monthly.csv: year, month, rain_mm. Only complete months (three dekads) are kept.
"""
import argparse
from pathlib import Path

import xarray as xr

ap = argparse.ArgumentParser()
ap.add_argument("path")
ap.add_argument("--lat", type=float, default=-6.15)
ap.add_argument("--lon", type=float, default=106.85)
ap.add_argument("--name", default="jakarta")
a = ap.parse_args()

ds = xr.open_dataset(a.path, chunks={})
cell = ds["precip"].sel(lat=a.lat, lon=a.lon, method="nearest").load()
by_month = cell.groupby(cell["time"].dt.strftime("%Y-%m"))
count, total = by_month.count(), by_month.sum(min_count=3)
df = total.to_dataframe(name="rain_mm")[["rain_mm"]]
df = df[count.to_series().reindex(df.index) == 3]
df.index = df.index.rename("ym")
df = df.reset_index()
df[["year", "month"]] = df["ym"].str.split("-", expand=True).astype(int)
out = Path(__file__).parent / f"chirps3-{a.name}-monthly.csv"
header = (f"# CHIRPS v3.0 monthly rainfall (sum of three dekads), grid cell centred at "
          f"{abs(float(cell.lat)):.3f} {'S' if cell.lat < 0 else 'N'}, {float(cell.lon):.3f} E "
          f"(the 0.05 degree cell nearest {a.lat}, {a.lon}).\n"
          f"# Source: Climate Hazards Center, UC Santa Barbara, CHIRPS3, doi:10.15780/G2JQ0P. "
          f"Made by data/make_chirps3_point.py.\n")
with open(out, "w", encoding="utf-8", newline="\n") as f:
    f.write(header)
    df[["year", "month", "rain_mm"]].round(1).to_csv(f, index=False)
print(f"{out.name}: {len(df)} months, {df.year.min()}-{df.year.max()}, cell {float(cell.lat):.3f}, {float(cell.lon):.3f}")
