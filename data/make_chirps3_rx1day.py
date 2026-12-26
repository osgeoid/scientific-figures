"""Annual maximum 1-day rainfall (Rx1day) over Indonesia, 2000-2019, at 0.25 degree, from CHIRPS v3 daily.

Usage:
  python data/make_chirps3_rx1day.py DAILY_DIR

DAILY_DIR holds one CHIRPS v3 daily (rnl) file per year for the box 94-142 E, 12 S-7 N at 0.05 degree, named
chirps3_rnl_daily_idn_YYYY.nc, with a variable "precip" in mm/day. They are not in the repository (about 10 GB);
the CHIRPS v3 daily data are published by the Climate Hazards Center, UC Santa Barbara (ledger L89, L91).

Each day is first averaged over blocks of 5 x 5 cells (0.25 degree, the grid of chirps3-idn-monthly-1981-2025-025.nc),
keeping a block where at least half of its cells have data; the largest block value of each year is that year's
Rx1day (ETCCDI, ledger L113, applied per year instead of per month). The script also reports, as a measurement, how
much lower the block value is than the largest single 0.05 degree cell in the block.
Writes data/chirps3-idn-rx1day-2000-2019-025.nc (about 0.5 MB).
"""
import sys
from pathlib import Path

import numpy as np
import xarray as xr

src = Path(sys.argv[1])
years = range(2000, 2020)
rx_block, rx_cell = [], []
for year in years:
    ds = xr.open_dataset(src / f"chirps3_rnl_daily_idn_{year}.nc")
    p = ds.precip.sel(lat=slice(7.0, -12.0), lon=slice(94.0, 142.0))
    assert p.sizes["lat"] == 380 and p.sizes["lon"] == 960, p.sizes
    blocks = p.coarsen(lat=5, lon=5)
    valid = p.notnull().coarsen(lat=5, lon=5).mean() >= 0.5
    rx_block.append(blocks.mean().where(valid).max("time").load())
    rx_cell.append(blocks.max().where(valid).max("time").load())
    print(year, "done")
    ds.close()
rx = xr.concat(rx_block, dim="year").assign_coords(year=list(years))
cell = xr.concat(rx_cell, dim="year").assign_coords(year=list(years))
ratio = (rx / cell).values
print(f"block Rx1day / largest 0.05-degree cell Rx1day: median {np.nanmedian(ratio):.2f}, "
      f"10th-90th percentile {np.nanpercentile(ratio, 10):.2f}-{np.nanpercentile(ratio, 90):.2f}")
rx = rx.rename("rx1day")
rx.attrs = {"units": "mm/day", "long_name": "annual maximum of daily rainfall averaged over 0.25 degree blocks"}
out = rx.to_dataset()
out.attrs = {"title": "CHIRPS v3 Rx1day, 2000-2019, 0.25 degree, 94-142 E, 12 S-7 N",
             "source": "CHIRPS v3.0 daily (rnl), Climate Hazards Center, UC Santa Barbara, doi:10.15780/G2JQ0P",
             "history": "made by data/make_chirps3_rx1day.py: 5 x 5 block mean of each day, then the annual maximum",
             "block_to_cell_ratio_median": float(np.nanmedian(ratio))}
path = Path(__file__).with_name("chirps3-idn-rx1day-2000-2019-025.nc")
out.to_netcdf(path, encoding={"rx1day": {"zlib": True, "complevel": 9, "dtype": "int16", "scale_factor": 0.1,
                                         "_FillValue": -32768}})
print(f"{path.name}: {dict(out.sizes)}, {path.stat().st_size / 1e6:.2f} MB")
