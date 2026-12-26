"""Half-hourly and daily IMERG rain at the landslide reports on Java, 2007-2018.

Usage:
  python data/make_landslide_imerg.py IMERG_DIR

IMERG_DIR holds daily files of GPM IMERG Final Precipitation L3 Half Hourly 0.1 degree V07
(GPM_3IMERGHH_07_subset_YYYYMMDD_DDD_halfhourly.nc4, an Indonesia subset; not in the repository). The variable
`precipitation` is a rate in mm/hr for each half-hour; its depth in mm is rate x 0.5. Times are UTC and mark the
start of each half-hour.

Reports: data/coolr-indonesia-landslides.csv (make_coolr_indonesia.py), kept where the point lies on Java (the
Natural Earth 1:10m land polygon that contains 110.4 E, 7.3 S, widened by 0.05 degree so that coastal points stay
in) and the year is 2007 to 2018. Outside those years the catalogue holds almost no Indonesian report (one in 2006,
none in 2019-2020, one in 2021), so days there would wrongly count as days without a landslide.

Each report takes the IMERG cell nearest to its point. Local day: Java keeps Western Indonesia Time, UTC+7, so a
local day D runs from 17:00 UTC of D-1 to 17:00 UTC of D. The catalogue's recorded date is taken as the local
landslide day (see make_landslide_rain.py notes on event_date).

Writes data/landslide-imerg-java-2007-2018.nc:
  daily (day, cell)      local-day totals at every report cell, mm
  window (step, report)  half-hourly depth, mm, for the 31 local days ending at the end of the landslide day;
                         coordinate hours_to_end = hours from the start of the half-hour to that end (negative)
and the report attributes (event_id, day, position, cell, location accuracy, trigger, category, fatalities).
"""
import sys
from pathlib import Path

import cartopy.io.shapereader as shpreader
import geopandas as gpd
import netCDF4
import numpy as np
import pandas as pd
import xarray as xr
from shapely.geometry import Point

src = Path(sys.argv[1])
here = Path(__file__).parent
FIRST, LAST = "2007-01-01", "2018-12-31"
WIN_DAYS = 31
OFFSET_H = 7

ev = pd.read_csv(here / "coolr-indonesia-landslides.csv", comment="#")
ev["day"] = pd.to_datetime(ev.event_date.str[:10])
land = gpd.read_file(shpreader.natural_earth("10m", "physical", "land"))
# the Natural Earth feature is one multipolygon of all land: keep the part that contains the point
java = next(g for g in land[land.contains(Point(110.4, -7.3))].geometry.iloc[0].geoms
            if g.contains(Point(110.4, -7.3))).buffer(0.05)
on_java = np.array([java.contains(Point(x, y)) for x, y in zip(ev.longitude, ev.latitude)])
in_years = ev.day.between(FIRST, LAST)
print(f"{len(ev)} Indonesian reports; {on_java.sum()} on Java; {(on_java & in_years).sum()} on Java in 2007-2018")
ev = ev[on_java & in_years].reset_index(drop=True)


def path_of(day):
    return src / f"GPM_3IMERGHH_07_subset_{day:%Y%m%d}_{day:%Y}{day.dayofyear:03d}_halfhourly.nc4"


days_utc = pd.date_range(pd.Timestamp(FIRST) - pd.Timedelta(days=WIN_DAYS), LAST)
with netCDF4.Dataset(path_of(days_utc[0])) as d:
    lat, lon = d["lat"][:].data, d["lon"][:].data
j = np.abs(lat[:, None] - ev.latitude.values[None, :]).argmin(0)
i = np.abs(lon[:, None] - ev.longitude.values[None, :]).argmin(0)
cells = sorted(set(zip(j, i)))
cell_of = {c: k for k, c in enumerate(cells)}
ev["cell"] = [cell_of[c] for c in zip(j, i)]
ev["cell_lat"], ev["cell_lon"] = lat[j], lon[i]
cj = np.array([c[0] for c in cells])
ci = np.array([c[1] for c in cells])
j0, j1, i0, i1 = cj.min(), cj.max() + 1, ci.min(), ci.max() + 1
print(f"{len(ev)} reports in {len(cells)} IMERG cells; reading box lat {lat[j0]:.2f} to {lat[j1 - 1]:.2f}, "
      f"lon {lon[i0]:.2f} to {lon[i1 - 1]:.2f} from {len(days_utc)} daily files")

# UTC days read one day early and one late, so every local day is complete
read_days = pd.date_range(days_utc[0] - pd.Timedelta(days=1), days_utc[-1])
hh = np.full((len(read_days) * 48, len(cells)), np.nan, dtype="float32")
for n, day in enumerate(read_days):
    with netCDF4.Dataset(path_of(day)) as d:
        t = netCDF4.num2date(d["time"][:], d["time"].units, only_use_cftime_datetimes=False)
        assert pd.Timestamp(str(t[0])) == day and len(t) == 48, f"unexpected times in {path_of(day).name}"
        block = d["precipitation"][:, j0:j1, i0:i1]
    rate = np.ma.filled(block, np.nan)[:, cj - j0, ci - i0]
    rate[rate < 0] = np.nan
    hh[n * 48:(n + 1) * 48] = rate * 0.5
    if day.day == 1 and day.month == 1:
        print(f"  {day:%Y}", flush=True)
starts = pd.date_range(read_days[0], periods=len(hh), freq="30min")
missing = int(np.isnan(hh).sum())
print(f"missing half-hours (cell x step): {missing}")

# local day D = 17:00 UTC of D-1 to 17:00 UTC of D: label each half-hour by (start + 7 h).date
local = (starts + pd.Timedelta(hours=OFFSET_H)).normalize()
frame = pd.DataFrame(hh, index=local)
daily = frame.groupby(level=0).sum(min_count=48)
daily = daily.loc[FIRST:LAST]

end = (ev.day + pd.Timedelta(days=1) - pd.Timedelta(hours=OFFSET_H)).values   # end of the local day, UTC
n_steps = WIN_DAYS * 48
win = np.empty((n_steps, len(ev)), dtype="float32")
pos = pd.Index(starts)
for r, (e, c) in enumerate(zip(end, ev.cell)):
    k = pos.get_loc(pd.Timestamp(e))
    win[:, r] = hh[k - n_steps:k, c]
hours_to_end = -np.arange(n_steps, 0, -1) * 0.5

out = xr.Dataset(
    {"daily": (("day", "cell"), daily.values.astype("float32"),
               {"units": "mm", "long_name": "IMERG Final V07 rain in the local day (UTC+7) at the report cell"}),
     "window": (("step", "report"), win,
                {"units": "mm", "long_name": "IMERG Final V07 half-hourly rain depth before the end of the "
                                             "local landslide day"})},
    coords={"day": daily.index.values, "cell": np.arange(len(cells)),
            "cell_lat_of": ("cell", lat[cj]), "cell_lon_of": ("cell", lon[ci]),
            "step": np.arange(n_steps), "hours_to_end": ("step", hours_to_end),
            "report": np.arange(len(ev))})
for col in ["event_id", "day", "latitude", "longitude", "cell", "cell_lat", "cell_lon", "location_accuracy",
            "landslide_trigger", "landslide_category", "fatality_count", "admin_division_name"]:
    v = ev[col]
    name = "landslide_day" if col == "day" else ("report_cell" if col == "cell" else col)
    text = pd.api.types.is_string_dtype(v) or v.dtype == object
    out[name] = ("report", np.asarray(v.fillna("").astype(str), dtype=str) if text else v.to_numpy())
out.attrs = {"source": "GPM IMERG Final Precipitation L3 Half Hourly 0.1 degree V07 (Huffman et al., NASA GES DISC, "
                       "doi:10.5067/GPM/IMERG/3B-HH/07); landslide reports from NASA COOLR "
                       "(data/coolr-indonesia-landslides.csv, use terms in data/coolr-permission.txt)",
             "history": "made by data/make_landslide_imerg.py"}
enc = {v: {"zlib": True, "complevel": 5} for v in ["daily", "window"]}
path = here / "landslide-imerg-java-2007-2018.nc"
out.to_netcdf(path, encoding=enc)
on_day = win[-48:].sum(0)
print(f"{path.name}: {daily.shape[0]} days x {len(cells)} cells; {len(ev)} report windows of {WIN_DAYS} days")
print(f"rain in the local landslide day: median {np.nanmedian(on_day):.1f} mm, "
      f"under 1 mm at {(on_day < 1).mean():.0%} of reports")
