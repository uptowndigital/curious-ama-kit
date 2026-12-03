"""Accurate globes and world maps from Natural Earth coastlines (public domain, naturalearthdata.com).
Data: engine/assets/geo/ne_50m_land.geojson. A 4096x2048 land mask is built once and cached as land_mask.png.

globe(ctx, cx, cy, r, lon0, lat0)      orthographic globe, shaded, with atmosphere rim
project(lat, lon, cx, cy, r, lon0, lat0) -> (x, y, visible)   screen position of a place on that globe
"""
import os, json, math
import numpy as np
import cairo
from PIL import Image, ImageDraw

GEO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'geo')
MW, MH = 4096, 2048
_MASK = None
_CACHE = {}


def land_mask():
    global _MASK
    if _MASK is None:
        p = os.path.join(GEO, 'land_mask.png')
        if not os.path.exists(p):
            im = Image.new('L', (MW, MH), 0); d = ImageDraw.Draw(im)
            gj = json.load(open(os.path.join(GEO, 'ne_50m_land.geojson')))
            def ring(coords):
                return [((lon + 180) / 360 * MW, (90 - lat) / 180 * MH) for lon, lat in coords]
            for f in gj['features']:
                g = f['geometry']
                polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
                for poly in polys:
                    d.polygon(ring(poly[0]), fill=255)
                    for hole in poly[1:]: d.polygon(ring(hole), fill=0)
            im.save(p)
        _MASK = np.array(Image.open(p)) > 127
    return _MASK


def _grid(D):
    if D not in _CACHE:
        v = (np.arange(D) + 0.5) / D * 2 - 1
        x, y = np.meshgrid(v, v)
        rr = x * x + y * y
        inside = rr <= 1.0
        z = np.sqrt(np.clip(1 - rr, 0, 1))
        _CACHE[D] = (x, -y, z, inside, rr)
    return _CACHE[D]


OCEAN_HI, OCEAN_LO = np.array([62, 140, 196]), np.array([18, 58, 110])
LAND_HI, LAND_LO = np.array([120, 178, 96]), np.array([54, 104, 52])
ICE = np.array([236, 242, 246])


def globe(ctx, cx, cy, r, lon0, lat0=20.0, light=(-0.55, 0.55, 0.62), alpha=1.0):
    """Draw an orthographic globe centred at (cx, cy), radius r px, looking at (lat0, lon0) in degrees."""
    D = int(2 * r)
    x, y, z, inside, rr = _grid(D)
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(z * math.sin(la0) + y * math.cos(la0), -1, 1))
    lon = lo0 + np.arctan2(x, z * math.cos(la0) - y * math.sin(la0))
    mx = (((np.degrees(lon) + 180) % 360) / 360 * MW).astype(int) % MW
    my = np.clip(((90 - np.degrees(lat)) / 180 * MH).astype(int), 0, MH - 1)
    land = land_mask()[my, mx]
    L = np.array(light); L = L / np.linalg.norm(L)
    shade = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)[..., None]
    ocean = OCEAN_LO + (OCEAN_HI - OCEAN_LO) * shade
    ground = LAND_LO + (LAND_HI - LAND_LO) * shade
    polar = (np.abs(np.degrees(lat)) > 66)[..., None]
    ground = np.where(polar, ICE * (0.55 + 0.45 * shade), ground)
    rgb = np.where(land[..., None], ground, ocean)
    spec = (np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1) ** 40)[..., None] * 60 * (~land[..., None])
    rgb = np.clip(rgb + spec, 0, 255)
    edge = np.clip((1 - np.sqrt(rr)) * r / 1.5, 0, 1)                 # anti-aliased rim
    a = (inside * edge * alpha * 255).astype(np.uint8)
    af = a[..., None] / 255.0
    bgra = np.dstack([rgb[..., 2] * af[..., 0], rgb[..., 1] * af[..., 0], rgb[..., 0] * af[..., 0], a]).astype(np.uint8)
    surf = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, D, D)
    # atmosphere glow behind
    g = cairo.RadialGradient(cx, cy, r * 0.96, cx, cy, r * 1.14)
    g.add_color_stop_rgba(0, 0.55, 0.80, 1.0, 0.45 * alpha); g.add_color_stop_rgba(1, 0.55, 0.80, 1.0, 0.0)
    ctx.set_source(g); ctx.arc(cx, cy, r * 1.14, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_surface(surf, cx - r, cy - r); ctx.paint()


def project(lat, lon, cx, cy, r, lon0, lat0=20.0):
    la, lo, la0, lo0 = map(math.radians, (lat, lon, lat0, lon0))
    cosc = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0)
    X = math.cos(la) * math.sin(lo - lo0)
    Y = math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0)
    return cx + r * X, cy - r * Y, cosc > 0


def great_circle(lat1, lon1, lat2, lon2, n=64):
    """Points along the great circle between two places (degrees)."""
    p1 = np.array([math.cos(math.radians(lat1)) * math.cos(math.radians(lon1)), math.cos(math.radians(lat1)) * math.sin(math.radians(lon1)), math.sin(math.radians(lat1))])
    p2 = np.array([math.cos(math.radians(lat2)) * math.cos(math.radians(lon2)), math.cos(math.radians(lat2)) * math.sin(math.radians(lon2)), math.sin(math.radians(lat2))])
    om = math.acos(np.clip(p1 @ p2, -1, 1)); out = []
    for i in range(n + 1):
        f = i / n
        p = (math.sin((1 - f) * om) * p1 + math.sin(f * om) * p2) / math.sin(om)
        out.append((math.degrees(math.asin(p[2])), math.degrees(math.atan2(p[1], p[0]))))
    return out
