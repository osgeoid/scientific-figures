"""Hero image of the two home pages (en/index.qmd, id/index.qmd): Java between the Java Sea and the Indian Ocean.

Reads data/etopo1-java.nc (ETOPO1 Ice Surface, 1 arc-minute, ledger L133-L134) and draws it as panel a of
Chapter 19 draws it: land in nine classes of ColorBrewer YlOrBr, sea in nine classes of Blues, both darker away
from sea level, at the chapter's breaks, lit from the north-north-west (337.5 degrees, 45 degrees up) with a
vertical exaggeration of 10 and a soft blend, with the chapter's Natural Earth coastline (1:10m, figkit's dark grey),
needed because the two lightest classes are both near white. The window, 104.4-116.6 E by 9.3-5.8 S on the plate
carree of the chapters, has the shape of the image, so the island fills its length. No text, no frame.
Writes assets/hero/hero.webp, 1800 x 517 px like the hero of the other OSGeo Indonesia tutorials.
Run with the climate environment: python figures/hero.py
"""
import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np
import xarray as xr
from matplotlib.colors import BoundaryNorm, LightSource
from PIL import Image
from pyproj import Geod

import figkit as fk
from figkit import maps

ROOT = Path(__file__).resolve().parents[1]
W, H = 1800, 517
WINDOW = [104.4, 116.6, -9.3, -5.8]                    # 12.2 by 3.5 degrees: 3.49, the image's 1800 / 517 = 3.48
LAND_BREAKS = [0, 50, 100, 250, 500, 1000, 1500, 2000, 2500, 3500]          # Chapter 19
SEA_BREAKS = [-7500, -5500, -4000, -3000, -2000, -1000, -200, -100, -50, 0]

z = xr.open_dataset(ROOT / "data" / "etopo1-java.nc").altitude.astype(float)
zn = z.sel(lon=slice(WINDOW[0], WINDOW[1]), lat=slice(WINDOW[2], WINDOW[3])).values[::-1]   # row 0 north
geod = Geod(ellps="WGS84")
lat0 = (WINDOW[2] + WINDOW[3]) / 2
dy = geod.inv(110.0, lat0, 110.0, lat0 + 1 / 60)[2]
dx = geod.inv(110.0, lat0, 110.0 + 1 / 60, lat0)[2]

land, sea = BoundaryNorm(LAND_BREAKS, 9), BoundaryNorm(SEA_BREAKS, 9)
c_land, c_sea = fk.palettes.get("cb-YlOrBr-9"), fk.palettes.get("cb-Blues-9_r")
colours = np.where((zn > 0)[..., None], c_land(land(np.clip(zn, 0, 3499)))[..., :3],
                   c_sea(sea(np.clip(zn, -7499, 0)))[..., :3])
shaded = LightSource(azdeg=337.5, altdeg=45).shade_rgb(colours, zn, blend_mode="soft", vert_exag=10, dx=dx, dy=dy)

half = 1 / 120                                         # half a cell: image edges sit on cell edges
fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
ax = fig.add_axes([0, 0, 1, 1], projection=maps.PC)
ax.imshow(np.clip(shaded, 0, 1), origin="upper", transform=maps.PC, interpolation="lanczos",
          extent=[WINDOW[0] - half, WINDOW[1] + half, WINDOW[2] - half, WINDOW[3] + half])
maps.coastline(ax, scale="10m", lw=0.7)
ax.set_extent(WINDOW, crs=maps.PC)
ax.axis("off")
buf = io.BytesIO()
fig.savefig(buf, format="png", dpi=100)
plt.close(fig)
img = Image.open(buf).convert("RGB")
assert img.size == (W, H), img.size
out = ROOT / "assets" / "hero" / "hero.webp"
out.parent.mkdir(parents=True, exist_ok=True)
img.save(out, "WEBP", quality=88, method=6)
print(f"{out.relative_to(ROOT).as_posix()}: {W} x {H} px from {zn.shape[1]} x {zn.shape[0]} cells, "
      f"{out.stat().st_size / 1024:.0f} KB")
