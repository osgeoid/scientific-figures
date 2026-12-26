"""Daily rainfall averaged over the upper Bengawan Solo, 2000-2019, from CHIRPS v3 daily.

Usage:
  python data/make_chirps3_solo_rain.py DAILY_DIR

DAILY_DIR holds one CHIRPS v3 daily (rnl) file per year, named chirps3_rnl_daily_idn_YYYY.nc, with a variable
"precip" in mm/day at 0.05 degree (the same files as make_chirps3_rx1day.py; not in the repository). No basin
boundary is used: the area is a rectangle, 110.4-112.0 E and 8.2-7.0 S, that covers the upper Solo above
Bojonegoro (the slopes of Merapi, Merbabu and Lawu, the Wonogiri reservoir area and the Madiun valley). It also
takes in some land that drains elsewhere, so the series is a rainfall index for the region, not a basin total.
Each day is the mean over the cells of the rectangle that have data: all 768 of them, of which 10 lie at sea off
the south coast by the Natural Earth 1:50m coastline. Writes data/chirps3-solo-rain-daily-2000-2019.csv.
"""
import sys
from pathlib import Path

import pandas as pd
import xarray as xr

src = Path(sys.argv[1])
BOX = dict(lon=slice(110.4, 112.0), lat=slice(-7.0, -8.2))   # files store latitude north to south
parts = []
for year in range(2000, 2020):
    with xr.open_dataset(src / f"chirps3_rnl_daily_idn_{year}.nc") as ds:
        p = ds.precip.sel(**BOX).load()
    if year == 2000:
        n = int(p.isel(time=0).notnull().sum())
        print(f"box {p.sizes['lat']} x {p.sizes['lon']} cells, {n} with data on the first day")
    parts.append(p.mean(["lat", "lon"]).to_series())
rain = pd.concat(parts).rename("rain_mm")
rain.index = pd.to_datetime(rain.index).normalize()
rain.index.name = "date"
path = Path(__file__).with_name("chirps3-solo-rain-daily-2000-2019.csv")
with open(path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("# CHIRPS v3 daily rainfall (mm/day), mean over the cells of the box 110.4-112.0 E, 8.2-7.0 S "
             "(upper Bengawan Solo, a rectangle, not the basin outline). Made by data/make_chirps3_solo_rain.py\n")
    fh.write("# Source: Climate Hazards Center, UC Santa Barbara, CHIRPS v3\n")
    rain.round(2).to_csv(fh)
print(f"{path.name}: {len(rain)} days, {int(rain.isna().sum())} missing, mean {rain.mean():.2f} mm/day, "
      f"annual mean {rain.groupby(rain.index.year).sum().mean():.0f} mm")
