"""Daily rain over, and river discharge out of, the river basins of Java, 2010-2019.

Usage:
  python data/make_java_basins.py HYBAS_LEV07_SHP HYDRORIVERS_SHP DAILY_DIR CACHE_DIR

HYBAS_LEV07_SHP   hybas_au_lev07_v1c.shp, HydroBASINS v1c level 7, region "au" (it covers Java), from
                  https://www.hydrosheds.org/products/hydrobasins
HYDRORIVERS_SHP   HydroRIVERS_v10_au.shp, from https://www.hydrosheds.org/products/hydrorivers
DAILY_DIR         the CHIRPS v3 daily files of make_chirps3_rx1day.py (chirps3_rnl_daily_idn_YYYY.nc)
CACHE_DIR         a folder for the Flood API answers, one JSON file per basin, so a stopped run resumes

Steps:
1. Basins: the level-7 units whose representative point lies on Java (the Natural Earth 1:10m land polygon that
   holds 110.4 E, 7.3 S). Coastal strips that HydroBASINS lumps together (COAST = 1) are left out.
2. Outlet: in each unit, the HydroRIVERS reach with the largest upstream area; its downstream end is the outlet.
   The discharge is asked for at the upstream end of that reach, so that the Flood API, which returns the largest
   river within about 5 km, is less likely to pick the bigger river the unit drains into.
3. Rain: the CHIRPS v3 daily mean over the cells whose centres lie in the unit's whole upstream area, that is the
   unit and every unit that drains into it (HydroBASINS NEXT_DOWN).
4. Discharge: GloFAS v4 reanalysis from the Open-Meteo Flood API (ledger L115, L116), one point per request.
   Open-Meteo counts each two weeks of data at one point as one call, against free limits of 600 calls a
   minute, 5 000 an hour and 10 000 a day, so ten years at one point are about 261 calls: the script waits about
   four minutes between requests, and an hour after an HTTP 429, and the 32 basins take two to three hours.
   For 14 of the 32 basins the API returned a small stream (mean discharge 0.4-6% of HydroRIVERS), for one a
   larger river and for one no data. Asking at the downstream end of the reach, or with cell_selection=land,
   returned the same GloFAS cell in the cases tried (2026-12-25), so the chapter flags those basins instead.
   That cost is why the period is 2010-2019, not the 2000-2019 of Chapter 15.
   The GloFAS cell's mean discharge is kept next to HydroRIVERS' long-term mean (DIS_AV_CMS, an estimate from a
   different source) so the chapter can test whether the API found the intended river.

Writes data/java-basins-lev07.geojson (outlines simplified to about 500 m, one row per unit) and
data/java-basins-daily-2010-2019.nc (rain and discharge, day by basin). HydroSHEDS data are free to use, with the
notice in data/hydrosheds-notice.txt (Lehner and Grill 2013, doi:10.1002/hyp.9740).
"""
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

import cartopy.io.shapereader as shpreader
import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio.features
import xarray as xr
from rasterio.transform import from_origin
from shapely.geometry import Point

hybas_shp, rivers_shp, daily, cache = (Path(a) for a in sys.argv[1:5])
cache.mkdir(parents=True, exist_ok=True)
YEARS = range(2010, 2020)
here = Path(__file__).parent
BBOX = (105.0, -9.0, 115.0, -5.5)

# 1. Basins on Java.
land = gpd.read_file(shpreader.natural_earth("10m", "physical", "land"))
# the Natural Earth feature is one multipolygon of all land: keep the part that contains the point
java = next(g for g in land[land.contains(Point(110.4, -7.3))].geometry.iloc[0].geoms
            if g.contains(Point(110.4, -7.3)))
b = gpd.read_file(hybas_shp, bbox=BBOX)
b = b[b.representative_point().within(java) & (b.COAST == 0)].copy().set_index("HYBAS_ID")
print(f"{len(b)} level-7 units on Java (coastal strips left out)")

# Upstream sets: every unit whose NEXT_DOWN chain passes through the unit.
down = b.NEXT_DOWN.to_dict()
ups = {h: {h} for h in b.index}
for h in b.index:
    k = down.get(h, 0)
    while k in ups:
        ups[k].add(h)
        k = down.get(k, 0)
b["n_units_up"] = [len(ups[h]) for h in b.index]

# 2. Outlets on HydroRIVERS.
r = gpd.read_file(rivers_shp, bbox=BBOX)
r = r[r.geometry.representative_point().within(java)]
mid = r.copy()
mid["geometry"] = [g.interpolate(0.5, normalized=True) for g in r.geometry]   # halfway along, in degrees
hit = gpd.sjoin(mid, b[["geometry"]].reset_index(), predicate="within")
best = hit.groupby("HYBAS_ID").UPLAND_SKM.idxmax()        # index labels of r, one per unit
main = hit.loc[best.values].set_index("HYBAS_ID")
geoms = r.loc[best.values].geometry.values
start = [Point(g.coords[0]) for g in geoms]
end = [Point(g.coords[-1]) for g in geoms]
nxt = r.set_index("HYRIV_ID").geometry
for h, e, (_, row) in zip(main.index, end, main.iterrows()):   # HydroRIVERS lines run downstream
    if row.NEXT_DOWN in nxt.index:
        assert Point(nxt[row.NEXT_DOWN].coords[0]).distance(e) < 1e-6, f"reach of {h} not oriented downstream"
b = b.loc[main.index]
b["outlet_lon"] = [p.x for p in end]
b["outlet_lat"] = [p.y for p in end]
b["ask_lon"] = [p.x for p in start]
b["ask_lat"] = [p.y for p in start]
b["river_upland_km2"] = main.UPLAND_SKM.round(0)
b["hydrorivers_q_m3s"] = main.DIS_AV_CMS.round(1)
print(f"{len(b)} units with a HydroRIVERS reach; upstream area of the outlet reach "
      f"{b.river_upland_km2.min():.0f} to {b.river_upland_km2.max():.0f} km2")

# 3. Rain over each upstream area, on the CHIRPS grid.
with xr.open_dataset(daily / f"chirps3_rnl_daily_idn_{YEARS[0]}.nc") as ds:
    grid = ds.precip.sel(lon=slice(BBOX[0], BBOX[2]), lat=slice(BBOX[3], BBOX[1])).isel(time=0)
lon, lat = grid.lon.values, grid.lat.values
dx, dy = float(lon[1] - lon[0]), float(lat[0] - lat[1])
transform = from_origin(lon[0] - dx / 2, lat[0] + dy / 2, dx, dy)
masks = []
for h in b.index:
    area = b.loc[list(ups[h])].geometry.union_all()
    m = rasterio.features.rasterize([(area, 1)], out_shape=(len(lat), len(lon)), transform=transform, fill=0)
    masks.append(m.ravel().astype(bool))
masks = np.array(masks)
b["rain_cells"] = masks.sum(1)
assert b.rain_cells.min() > 0
rain = []
for year in YEARS:
    with xr.open_dataset(daily / f"chirps3_rnl_daily_idn_{year}.nc") as ds:
        p = ds.precip.sel(lon=slice(BBOX[0], BBOX[2]), lat=slice(BBOX[3], BBOX[1])).load()
    v = p.values.reshape(p.sizes["time"], -1)
    ok = ~np.isnan(v)
    num = np.where(ok, v, 0) @ masks.T
    rain.append(pd.DataFrame(num / (ok.astype(float) @ masks.T), index=pd.to_datetime(p.time.values).normalize(),
                             columns=b.index))
rain = pd.concat(rain)

# 4. Discharge from the Open-Meteo Flood API, one point per request, paced and cached.
def fetch(f, lat, lon, label):
    while not f.exists():
        query = urllib.parse.urlencode({"latitude": f"{lat:.4f}", "longitude": f"{lon:.4f}",
                                        "daily": "river_discharge", "start_date": f"{YEARS[0]}-01-01",
                                        "end_date": f"{YEARS[-1]}-12-31"})
        try:
            with urllib.request.urlopen(f"https://flood-api.open-meteo.com/v1/flood?{query}", timeout=300) as resp:
                f.write_bytes(resp.read())
            print(f"fetched {label}", flush=True)
            time.sleep(240)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            print(f"{label}: limit reached: {e.read().decode()[:120]}; waiting an hour", flush=True)
            time.sleep(3600)
    d = json.loads(f.read_text())
    return (pd.Series(d["daily"]["river_discharge"], index=pd.to_datetime(d["daily"]["time"]), dtype=float),
            (d["latitude"], d["longitude"]))


q, cells = {}, {}
ids = list(b.index)
for n, h in enumerate(ids, 1):
    q[h], cells[h] = fetch(cache / f"{h}.json", b.ask_lat[h], b.ask_lon[h], f"{n}/{len(ids)} basin {h}")
q = pd.DataFrame(q)[ids]
b["glofas_lat"] = [cells[h][0] for h in ids]
b["glofas_lon"] = [cells[h][1] for h in ids]
b["glofas_q_m3s"] = q.mean().round(1)
assert (q.index == rain.index).all()

ds = xr.Dataset({"rain": (("time", "basin"), rain.values.astype("float32"), {"units": "mm/day",
                          "long_name": "CHIRPS v3 daily rainfall, mean over the upstream area"}),
                 "discharge": (("time", "basin"), q.values.astype("float32"), {"units": "m3/s",
                               "long_name": "GloFAS v4 reanalysis river discharge via the Open-Meteo Flood API"})},
                coords={"time": rain.index.values, "basin": np.array(ids, dtype="int64")},
                attrs={"source": "CHIRPS v3 (Climate Hazards Center, UC Santa Barbara); GloFAS v4 via Open-Meteo "
                                 "(CC BY 4.0, doi:10.24381/cds.a4fdd6b9); basins HydroBASINS v1c level 7 "
                                 "(see data/hydrosheds-notice.txt)",
                       "history": "made by data/make_java_basins.py"})
enc = {v: {"zlib": True, "complevel": 5} for v in ("rain", "discharge")}
ds.to_netcdf(here / "java-basins-daily-2010-2019.nc", encoding=enc)

keep = ["NEXT_DOWN", "UP_AREA", "SUB_AREA", "n_units_up", "outlet_lon", "outlet_lat", "ask_lon", "ask_lat",
        "river_upland_km2", "hydrorivers_q_m3s", "glofas_lat", "glofas_lon", "glofas_q_m3s", "rain_cells"]
out = b[keep + ["geometry"]].copy()
out["geometry"] = out.geometry.simplify(0.005, preserve_topology=True)
out.reset_index().to_file(here / "java-basins-lev07.geojson", driver="GeoJSON", COORDINATE_PRECISION=4)
(here / "hydrosheds-notice.txt").write_text(
    "java-basins-lev07.geojson and the basin outlines behind java-basins-daily-2010-2019.nc incorporate data from\n"
    "the HydroSHEDS version 1 database which is (c) World Wildlife Fund, Inc. (2006-2022) and has been used herein\n"
    "under license. WWF has not evaluated the data as altered and incorporated within this tutorial, and therefore\n"
    "gives no warranty regarding its accuracy, completeness, currency or suitability for any particular purpose.\n"
    "Portions of the HydroSHEDS v1 database incorporate data which are the intellectual property rights of (c) USGS\n"
    "(2006-2008), NASA (2000-2005), ESRI (1992-1998), CIAT (2004-2006), UNEP-WCMC (1993), WWF (2004), Commonwealth of\n"
    "Australia (2007), and Her Royal Majesty and the British Crown and are used under license. The HydroSHEDS v1\n"
    "database and more information are available at https://www.hydrosheds.org.\n\n"
    "Changes made here: level-7 basins on Java only, coastal strips left out, outlines simplified to about 500 m,\n"
    "attributes added (outlet, discharge, rain cells) by data/make_java_basins.py.\n\n"
    "Citations: Lehner, B., Grill, G. (2013). Global river hydrography and network routing: baseline data and new\n"
    "approaches to study the world's large river systems. Hydrological Processes 27(15), 2171-2186,\n"
    "doi:10.1002/hyp.9740. Lehner, B., Verdin, K., Jarvis, A. (2008). New global hydrography derived from\n"
    "spaceborne elevation data. Eos, Transactions, AGU 89(10), 93-94.\n", encoding="utf-8", newline="\n")
ratio = (b.glofas_q_m3s / b.hydrorivers_q_m3s)
print(f"{len(ids)} basins; GloFAS / HydroRIVERS mean discharge: median {ratio.median():.2f}, "
      f"within 0.5-2 for {int(ratio.between(0.5, 2).sum())}; missing discharge values {int(q.isna().sum().sum())}")
