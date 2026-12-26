"""NOAA CPC's own classification of each season as El Nino (warm), La Nina (cold) or neither, from its RONI page.

Usage:
  python data/make_roni_episodes.py PATH_TO_SAVED_PAGE.html

Save the page https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/ first (in a browser, or
with curl). The page colours each 3-month season of the Relative Oceanic Nino Index; this script reads the
colour class of every table cell and writes data/roni-episodes-cpc.csv: year, season, value as printed, class.
Chapter 7 checks its own episode rule against this file.
"""
import re
import sys
from datetime import date
from pathlib import Path

SEASONS = ["DJF", "JFM", "FMA", "MAM", "AMJ", "MJJ", "JJA", "JAS", "ASO", "SON", "OND", "NDJ"]
html = Path(sys.argv[1]).read_text(encoding="utf-8", errors="ignore")
rows = re.findall(r'<tr><th scope="row"><p>(\d{4})</p></th>(.*?)</tr>', html, flags=re.S)
out = [f"# NOAA CPC RONI episode classes, read from {date.today().isoformat()} copy of",
       "# https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/roni/ by data/make_roni_episodes.py",
       "year,season,roni,class"]
for year, cells in rows:
    for season, (cls, value) in zip(SEASONS, re.findall(r'class="roni-(\w+)"[^>]*>(-?[\d.]+)<', cells)):
        out.append(f"{year},{season},{value},{cls}")
Path(__file__).with_name("roni-episodes-cpc.csv").write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"{len(out) - 3} seasons from {rows[0][0]} to {rows[-1][0]}")
