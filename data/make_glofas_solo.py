"""Daily river discharge of the Bengawan Solo near Bojonegoro, 2000-2019, from the GloFAS historical reanalysis.

Usage:
  python data/make_glofas_solo.py [VERSION] [CACHE_DIR]
      VERSION    version_5_0 (default, operational) or version_4_0 (legacy)
      CACHE_DIR  where the downloaded netCDF files are kept, so a rerun does not ask again (default: a temp folder)

Needs a Copernicus account that has accepted the Early Warning Data Store terms of use and the CEMS-FLOODS
licence, with its API key in ~/.cdsapirc: the script reads the key from there and sends it to the Early Warning
Data Store (EWDS), where the CEMS datasets live; the same key works on both sites. Asks for a small box around
the river (111.3-112.3 E, 7.5-6.9 S), one year per request (the server's cost limit refuses five years at once),
then keeps the grid cell with the largest mean discharge, which is the main channel. Each value is
the average discharge over the 24 hours that end at its time stamp, so a value stamped 00 UTC is given to the
day before. Writes data/glofas-v5-solo-daily-2000-2019.csv and prints the cell used.
Data: CEMS GloFAS historical, doi:10.24381/cds.a4fdd6b9 (ledger L115).
"""
import sys
import tempfile
from pathlib import Path

import cdsapi
import pandas as pd
import xarray as xr

VERSION = sys.argv[1] if len(sys.argv) > 1 else "version_5_0"
CACHE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(tempfile.mkdtemp())
CACHE.mkdir(parents=True, exist_ok=True)
AREA = [-6.9, 111.3, -7.5, 112.3]                        # N, W, S, E
YEARS = list(range(2000, 2020))
rc = dict(line.split(":", 1) for line in (Path.home() / ".cdsapirc").read_text().splitlines() if ":" in line)
client = cdsapi.Client(url="https://ewds.climate.copernicus.eu/api", key=rc["key"].strip(), quiet=True)


def fetch(years):
    target = CACHE / f"glofas_{VERSION}_{years[0]}_{years[-1]}.nc"
    if not target.exists():
        client.retrieve("cems-glofas-historical", {
            "system_version": [VERSION], "hydrological_model": ["lisflood"], "product_type": ["consolidated"],
            "timespan": ["time_mean"], "variable": ["average_river_discharge_in_the_last_24_hours"],
            "year": [str(y) for y in years], "month": [f"{m:02d}" for m in range(1, 13)],
            "day": [f"{d:02d}" for d in range(1, 32)],
            "data_format": "netcdf", "download_format": "unarchived", "area": AREA}, str(target))
    print(f"{years[0]}-{years[-1]}: {target.name}", flush=True)
    return target


files = [fetch([year]) for year in YEARS]               # the EWDS cost limit refuses more than a year at once

parts = []
for f in files:
    ds = xr.open_dataset(f)
    name = list(ds.data_vars)[0]
    parts.append(ds[name].load())
tdim = [d for d in parts[0].dims if "time" in d][0]
q = xr.concat(parts, dim=tdim).sortby(tdim)
mean = q.mean(tdim)
cell = mean.where(mean == mean.max(), drop=True)
latn = [d for d in cell.dims if d.startswith("lat")][0]
lonn = [d for d in cell.dims if d.startswith("lon")][0]
lat, lon = float(cell[latn].values[0]), float(cell[lonn].values[0])
series = q.sel({latn: lat, lonn: lon}).to_series().rename("discharge_m3s")
stamps = pd.to_datetime(series.index)
shift = pd.Timedelta(days=1) if (stamps.hour == 0).all() else pd.Timedelta(0)
series.index = (stamps - shift).normalize()
series.index.name = "date"
series = series.loc[f"{YEARS[0]}-01-01":f"{YEARS[-1]}-12-31"]
path = Path(__file__).with_name("glofas-v5-solo-daily-2000-2019.csv")
with open(path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(f"# GloFAS historical {VERSION}, average river discharge in the last 24 hours (m3/s), cell {lat:.3f} N "
             f"{lon:.3f} E, the largest mean discharge in the box {AREA} (N, W, S, E); "
             f"date is the day the 24 hours fall in\n")
    fh.write("# Source: CEMS GloFAS historical, doi:10.24381/cds.a4fdd6b9, CEMS-FLOODS licence. "
             "Made by data/make_glofas_solo.py\n")
    series.round(2).to_csv(fh)
print(f"{path.name}: {len(series)} days, cell {lat:.3f} {lon:.3f}, mean {series.mean():.0f} m3/s, "
      f"time stamps at {sorted(set(stamps.hour))} UTC", flush=True)
