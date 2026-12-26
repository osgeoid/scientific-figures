"""Monthly sea surface temperature along the equator, 40 E to 80 W, from NOAA OISST v2.1, read over OPeNDAP.

Usage:
  python data/make_oisst_equator.py

Reads only a sample of the global file (about 5 MB, not the full 2 GB): every fourth latitude row between
5 S and 5 N (10 rows, 1 degree apart) and every fourth longitude (1 degree), all months. Averages the rows into
one value per longitude and month, keeping a longitude only where at least half the rows are ocean.
Writes data/oisst-equator-monthly.nc. Data: NOAA/NCEI OISST v2.1, provided by NOAA PSL, Boulder, Colorado,
USA (ledger L101).
"""
from pathlib import Path

import xarray as xr

URL = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.mon.mean.nc"
ds = xr.open_dataset(URL)
lat_idx = [i for i, v in enumerate(ds.lat.values) if -5 < v < 5][::4]
lon_idx = [i for i, v in enumerate(ds.lon.values) if 40 <= v <= 280][::4]
parts = []
for start in range(0, ds.sizes["time"], 120):                 # ten years per request
    parts.append(ds.sst.isel(time=slice(start, start + 120), lat=lat_idx, lon=lon_idx).load())
sst = xr.concat(parts, dim="time")
ocean = sst.notnull().mean("lat") >= 0.5
band = sst.mean("lat").where(ocean)
band.attrs = {"units": "degC", "long_name": f"SST, mean of {len(lat_idx)} rows between 5 S and 5 N"}
out = band.rename("sst").to_dataset()
out.attrs = {"title": "OISST v2.1 monthly SST along the equator, 5 S-5 N, 40 E-280 E, 1 degree",
             "source": "NOAA/NCEI OISST v2.1 (Huang et al. 2021, doi:10.1175/JCLI-D-20-0166.1), via NOAA PSL",
             "history": "made by data/make_oisst_equator.py over OPeNDAP",
             "rows_used": ", ".join(f"{v:.3f}" for v in ds.lat.values[lat_idx])}
path = Path(__file__).with_name("oisst-equator-monthly.nc")
out.to_netcdf(path, encoding={"sst": {"zlib": True, "complevel": 9, "dtype": "float32"}})
print(f"{path.name}: {dict(out.sizes)}, {str(out.time.values[0])[:7]} to {str(out.time.values[-1])[:7]}, "
      f"{path.stat().st_size / 1e6:.2f} MB")
