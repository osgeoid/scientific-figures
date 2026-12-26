"""Monthly CHIRPS v3 rainfall over Indonesia, coarsened, from the global dekadal file.

Usage:
  python data/make_chirps3_idn.py PATH_TO_DEKAD_NETCDF

Reads the box 94-142 E, 12 S-7 N, sums the three dekads of each month, and averages blocks of 0.05 degree
cells into coarser cells (a coarse cell is kept where at least half its fine cells have data, i.e. are land).
Writes, in data/:
  chirps3-idn-clim-1991-2020-010.nc   mean monthly total 1991-2020, 12 months, 0.1 degree
  chirps3-idn-monthly-1981-2025-025.nc   monthly totals 1981-2025, 540 months, 0.25 degree
Values are stored as 16-bit integers of 0.1 mm with compression; xarray decodes them to mm.
"""
import sys
from pathlib import Path

import numpy as np
import xarray as xr

OUT = Path(__file__).parent
BOX = dict(lon=slice(94, 142), lat=slice(-12, 7))
ENC = {"rain": {"dtype": "int16", "scale_factor": 0.1, "_FillValue": -32768, "zlib": True, "complevel": 9}}

ds = xr.open_dataset(sys.argv[1], chunks={"time": 36})
p = ds["precip"].sel(**BOX)
monthly = p.resample(time="MS").sum(min_count=3)


def coarsen(da, factor):
    valid = da.notnull().coarsen(lat=factor, lon=factor, boundary="trim").mean()
    mean = da.coarsen(lat=factor, lon=factor, boundary="trim").mean()
    return mean.where(valid >= 0.5)


def save(da, name, title):
    da = da.rename("rain")
    da.attrs = {"units": "mm", "long_name": title}
    out = da.to_dataset()
    out.attrs = {"title": title, "source": "CHIRPS v3.0, Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P",
                 "history": "made by data/make_chirps3_idn.py from the CHIRPS v3 global dekadal data"}
    out.to_netcdf(OUT / name, encoding=ENC)
    print(f"{name}: {dict(out.sizes)}, {(OUT / name).stat().st_size / 1e6:.2f} MB")


clim = monthly.sel(time=slice("1991", "2020")).groupby("time.month").mean()
save(coarsen(clim, 2).compute(), "chirps3-idn-clim-1991-2020-010.nc",
     "CHIRPS v3 mean monthly rainfall 1991-2020, 0.1 degree")
save(coarsen(monthly.sel(time=slice("1981", "2025")), 5).compute(), "chirps3-idn-monthly-1981-2025-025.nc",
     "CHIRPS v3 monthly rainfall 1981-2025, 0.25 degree")
