"""Daily river discharge of the lower Bengawan Solo, 2000-2019, GloFAS v4 reanalysis through the Open-Meteo Flood API.

Usage:
  python data/make_glofas_solo_openmeteo.py [LAT LON]      default 7.15 S, 111.88 E, on the lower Solo

The Flood API (https://open-meteo.com/en/docs/flood-api) serves GloFAS version 4 simulated river discharge at
0.05 degree, reanalysis from 1984 to July 2022, and returns the largest river within about 5 km of the point
asked for; the response gives the coordinates of the cell it used. One request, no account. Data: Open-Meteo,
CC BY 4.0 (Zippenfenig 2023, doi:10.5281/zenodo.7970649), from CEMS GloFAS (doi:10.24381/cds.a4fdd6b9,
CEMS-FLOODS licence); ledger L115, L116. GloFAS discharge is modelled by LISFLOOD driven by ERA5, not measured.
An alternative to make_glofas_solo.py (version 5 from the Early Warning Data Store, whose queue was too slow).
Writes data/glofas-v4-solo-daily-2000-2019.csv.
"""
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

lat, lon = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (-7.15, 111.88)
query = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "daily": "river_discharge",
                                "start_date": "2000-01-01", "end_date": "2019-12-31"})
with urllib.request.urlopen(f"https://flood-api.open-meteo.com/v1/flood?{query}", timeout=120) as r:
    d = json.load(r)
units = d["daily_units"]["river_discharge"]
q = pd.Series(d["daily"]["river_discharge"], index=pd.to_datetime(d["daily"]["time"]), name="discharge_m3s")
q.index.name = "date"
assert units.replace("³", "3").lower().startswith("m3/s"), units
path = Path(__file__).with_name("glofas-v4-solo-daily-2000-2019.csv")
with open(path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(f"# GloFAS v4 reanalysis river discharge (m3/s), daily, via the Open-Meteo Flood API; asked for "
             f"lat {lat} lon {lon}, cell used lat {d['latitude']:.3f} lon {d['longitude']:.3f} (largest river within about 5 km)\n")
    fh.write("# Source: Open-Meteo.com (CC BY 4.0) from CEMS GloFAS, doi:10.24381/cds.a4fdd6b9. "
             "Made by data/make_glofas_solo_openmeteo.py\n")
    q.to_csv(fh)
print(f"{path.name}: {len(q)} days, {int(q.isna().sum())} missing, cell {d['latitude']:.3f} {d['longitude']:.3f}, "
      f"elevation {d.get('elevation')}, mean {q.mean():.0f} m3/s, max {q.max():.0f} on {q.idxmax().date()}")
