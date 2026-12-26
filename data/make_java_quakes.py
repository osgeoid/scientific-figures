"""Earthquakes and the Sumatra-Java slab around Java, for Chapter 20.

Usage:
  python data/make_java_quakes.py SAMPLE_DATA_DIR

SAMPLE_DATA_DIR holds two files made for the OSGeo ID tutorial "earthquake-expressions" (not in this repository):

- earthquakes.csv: the USGS earthquake catalogue (ComCat) for 92-143 E, 13 S-8 N, 1900-01-01 to 2026-01-01 UTC,
  magnitude 4.5 and above, as the FDSN event service wrote it, fetched 2026-12-15 (ledger L137).
- slab2_depth.tif: the Slab2 depth grids (Hayes 2018, doi:10.5066/F7PV6JNV) on one 0.05 degree grid; band 1 is the
  Sumatra-Java slab, depth in km, negative downwards, NoData outside the slab (ledger L141).

Both are U.S. public domain (ledger L136).

Writes, for the box 104-117 E, 13-2 S:
- data/usgs-quakes-java.csv: the catalogue rows whose epicentre is in the box, every field unchanged.
- data/slab2-java.nc: band 1 as `slab_depth` (lat, lon), km, negative down, NaN where Slab2 has no value, the cells
  of the source grid unchanged. Only this script's own attributes are written.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import rasterio
import xarray as xr

WEST, EAST, SOUTH, NORTH = 104.0, 117.0, -13.0, -2.0
src = Path(sys.argv[1])
here = Path(__file__).parent

# 1. Catalogue: keep rows, change nothing in them
with open(src / "earthquakes.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.reader(f))
head, body = rows[0], rows[1:]
ilat, ilon = head.index("latitude"), head.index("longitude")
keep = [r for r in body if WEST <= float(r[ilon]) <= EAST and SOUTH <= float(r[ilat]) <= NORTH]
out = here / "usgs-quakes-java.csv"
with open(out, "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(head)
    w.writerows(keep)
print(f"{out.name}: {len(keep)} of {len(body)} events, {len(head)} fields, {out.stat().st_size / 1e6:.2f} MB")

# 2. Slab2, Sumatra-Java band
with rasterio.open(src / "slab2_depth.tif") as r:
    assert r.descriptions[0].startswith("sum"), r.descriptions[0]
    z = r.read(1).astype("float64")
    z[z == r.nodata] = np.nan
    t = r.transform
    lon = np.round(t.c + t.a * (np.arange(r.width) + 0.5), 4)
    lat = np.round(t.f + t.e * (np.arange(r.height) + 0.5), 4)
da = xr.DataArray(z, coords={"lat": lat, "lon": lon}, dims=("lat", "lon")).sortby("lat")
da = da.sel(lat=slice(SOUTH, NORTH), lon=slice(WEST, EAST)).astype("float32")
res = xr.Dataset({"slab_depth": da})
res.slab_depth.attrs = {"units": "km", "long_name": "depth of the Sumatra-Java slab surface (negative: below sea level)"}
res.lat.attrs = {"units": "degrees_north", "comment": "Slab2 nodes, every 0.05 degrees"}
res.lon.attrs = {"units": "degrees_east", "comment": "Slab2 nodes, every 0.05 degrees"}
res.attrs = {
    "title": "Slab2 depth, Sumatra-Java slab, subset 104-117 E, 13-2 S",
    "source": "Slab2 depth grid sum_slab2_dep, via slab2_depth.tif of the OSGeo ID tutorial earthquake-expressions",
    "references": "Hayes, G., 2018, Slab2 - A Comprehensive Subduction Zone Geometry Model: U.S. Geological Survey "
                  "data release, doi:10.5066/F7PV6JNV",
    "license": "U.S. Geological Survey data, U.S. public domain; credit: U.S. Geological Survey",
    "history": "subset by data/make_java_quakes.py",
}
out = here / "slab2-java.nc"
res.to_netcdf(out, encoding={"slab_depth": {"zlib": True, "complevel": 6}})
print(f"{out.name}: {res.slab_depth.shape}, {int(res.slab_depth.notnull().sum())} cells with a value, "
      f"{float(res.slab_depth.min()):.0f} to {float(res.slab_depth.max()):.0f} km, {out.stat().st_size / 1e6:.2f} MB")
