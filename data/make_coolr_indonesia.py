"""Landslide reports in Indonesia from NASA's Cooperative Open Online Landslide Repository (COOLR).

Usage:
  python data/make_coolr_indonesia.py

COOLR holds NASA's Global Landslide Catalog (GLC; Kirschbaum, Stanley and Zhou 2015, Geomorphology 249, 4-15,
doi:10.1016/j.geomorph.2015.03.016) and reports added later by others. Each report links to its source; for
Indonesia these are almost all news sites (Chapter 17 counts them), so the catalogue holds landslides that reached
the news, with dates and locations as precise as the reports. The query asks NASA's public ArcGIS feature service, linked from the Landslide Viewer
(https://landslides.nasa.gov), for every report with country_name 'Indonesia'. No account is needed.
Use terms: the NASA Landslide Catalog permission to use, reproduce and distribute, written to
data/coolr-permission.txt by this script, which must travel with the CSV (its condition 4a).
Writes data/coolr-indonesia-landslides.csv: one row per report, with dates in UTC as given by the service.
"""
import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd

SERVICE = ("https://gis.earthdata.nasa.gov/portal/rest/services/Landslides/COOLR_Reports_Points/FeatureServer/0")
VIEWER_MAP = "https://gis.earthdata.nasa.gov/portal/sharing/rest/content/items/"
FIELDS = ["event_id", "event_date", "event_title", "location_accuracy", "landslide_category", "landslide_trigger",
          "landslide_size", "landslide_setting", "fatality_count", "injury_count", "latitude", "longitude",
          "admin_division_name", "event_import_source", "source_name", "source_link"]


def get(url, **params):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(params)}", timeout=120) as r:
        return json.load(r)


rows, offset = [], 0
while True:
    page = get(f"{SERVICE}/query", where="country_name='Indonesia'", outFields=",".join(FIELDS), f="json",
               orderByFields="objectid", resultOffset=offset, resultRecordCount=1000)
    rows += [f["attributes"] for f in page["features"]]
    if not page.get("exceededTransferLimit"):
        break
    offset += len(page["features"])
df = pd.DataFrame(rows)[FIELDS]
df["event_date"] = pd.to_datetime(df["event_date"], unit="ms", utc=True).dt.strftime("%Y-%m-%d %H:%M")
df = df.sort_values(["event_date", "event_id"]).reset_index(drop=True)

# The permission text, as the Landslide Viewer's web map gives it.
app = get(VIEWER_MAP + "a7b17eff544a4ce5ae045c32dbb99f7b/data", f="json")
web_map = re.findall(r'"itemId"\s*:\s*"([0-9a-f]{32})"', json.dumps(app))[0]
lic = get(VIEWER_MAP + web_map, f="json").get("licenseInfo") or ""
text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", lic)).split())
text = text[text.find("NASA Landslide Catalog"):]
assert text.startswith("NASA Landslide Catalog") and "Redistribution" in text, "permission text not found"
text = re.sub(r" (\d{1,2}\. [A-Z])", r"\n\n\1", text)

here = Path(__file__).parent
(here / "coolr-permission.txt").write_text(
    "Use terms of the NASA Landslide Catalog (COOLR), copied from the licence of NASA's Landslide Viewer web map,\n"
    "https://landslides.nasa.gov, by data/make_coolr_indonesia.py. coolr-indonesia-landslides.csv is a subset of\n"
    "the catalogue: rows for Indonesia only, a selection of the fields, dates converted to text (condition 4b).\n\n"
    + text + "\n", encoding="utf-8", newline="\n")
path = here / "coolr-indonesia-landslides.csv"
with open(path, "w", encoding="utf-8", newline="\n") as fh:
    fh.write("# NASA COOLR landslide reports, country_name = Indonesia; Global Landslide Catalog: Kirschbaum, Stanley "
             "and Zhou 2015, doi:10.1016/j.geomorph.2015.03.016\n")
    fh.write("# Subset made by data/make_coolr_indonesia.py; use terms in data/coolr-permission.txt\n")
    df.to_csv(fh, index=False)
years = df.event_date.str[:4]
print(f"{path.name}: {len(df)} reports, {years.min()} to {years.max()}; triggers: "
      + ", ".join(f"{k} {v}" for k, v in df.landslide_trigger.value_counts().head(6).items()))
