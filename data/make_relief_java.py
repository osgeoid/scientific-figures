"""Land and sea-floor relief around Java from ETOPO1, for Part VII.

Usage:
  python data/make_relief_java.py ETOPO1_NC

ETOPO1_NC is the global ETOPO1 Ice Surface grid at 1 arc-minute as served by ERDDAP (dataset etopo180, variable
`altitude` in metres above mean sea level, negative below; not in the repository; ledger L133, L134). NOAA now lists
ETOPO1 as deprecated in favour of ETOPO 2022 (L133); the 1 arc-minute grid is kept here because it is the copy on
hand and small enough for the repository.

Writes data/etopo1-java.nc: altitude (lat, lon), int16 metres, 104-117 E, 13-4 S, the cells of the source grid
unchanged. Only this script's own attributes are written.
"""
import sys
from pathlib import Path

import numpy as np
import xarray as xr

src = Path(sys.argv[1])
out = Path(__file__).parent / "etopo1-java.nc"
with xr.open_dataset(src) as ds:
    z = ds["altitude"].sel(latitude=slice(-13, -4), longitude=slice(104, 117)).load()
z = z.rename({"latitude": "lat", "longitude": "lon"})
assert np.isfinite(z).all() and float(np.abs(z - z.round()).max()) == 0, "ETOPO1 holds whole metres"
res = xr.Dataset({"altitude": z.round().astype("int16")})
res.altitude.attrs = {"units": "m", "long_name": "height above mean sea level (negative: depth below)"}
res.lat.attrs = {"units": "degrees_north", "comment": "cell centres"}
res.lon.attrs = {"units": "degrees_east", "comment": "cell centres"}
res.attrs = {
    "title": "ETOPO1 Ice Surface relief, 1 arc-minute, subset 104-117 E, 13-4 S",
    "source": "ETOPO1 1 Arc-Minute Global Relief Model, Ice Surface, grid registered (NOAA NGDC), via ERDDAP dataset etopo180",
    "references": "Amante, C. and B. W. Eakins (2009), ETOPO1 1 Arc-Minute Global Relief Model: Procedures, Data "
                  "Sources and Analysis, NOAA Technical Memorandum NESDIS NGDC-24, doi:10.7289/V5C8276M",
    "license": "ETOPO1 may be used and redistributed for free; not intended for legal use; no warranty (ERDDAP etopo180)",
    "history": "subset by data/make_relief_java.py",
}
res.to_netcdf(out, encoding={"altitude": {"zlib": True, "complevel": 6}})
print(f"{out.name}: {res.altitude.shape}, {int(res.altitude.min())} to {int(res.altitude.max())} m, "
      f"{out.stat().st_size / 1e6:.2f} MB")
