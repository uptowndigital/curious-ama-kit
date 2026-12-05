"""Map-driven scenes for Curious Ama (template). Flat Mercator map drawn from Natural Earth coastlines,
crisp at any zoom, in the brand palette. Calm Shorts pacing: slow eased camera moves, icons that pop or travel
on the map, no whooshes.

    cam = MapCam.path([(t0, lat, lon, span_deg), (t1, lat, lon, span_deg), ...])   # camera keyframes
    draw_map(ctx, cam.at(t), t)                                                    # ocean, land, coastline, grid
    x, y = cam.at(t).xy(lat, lon)                                                  # screen position of a place
    pin(ctx, x, y, s) / city_label / route(ctx, cam, pts, k) / traveller(ctx, cam, pts, k, icon)
    icons: ship, plane, envelope, truck (flat, drawn in code)

span_deg = how many degrees of longitude fit across the 1080 px frame (140 = most of the world, 10 = a country).
"""
import os, json, math
import cairo
from gfx import *
from pilot import text, INK, CREAM, PAPER, FOREST, GOLD, GOLD_HI, TERRA, TEAL, SANS, TITLE

W, H = 1080, 1920
GEO = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'geo')
OCEAN_TOP, OCEAN_BOT = hx('#1E5C62'), hx('#123F48')
LAND, LAND_SH = hx('#EFE0BE'), hx('#D9C495')
COAST = hx('#2A1C14')

def _merc_y(lat):
    lat = max(min(lat, 84.0), -84.0)
    return math.degrees(math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)))

_RINGS = None
def rings():
    """All land rings as (lon, mercator-y) lists, loaded once."""
    global _RINGS
    if _RINGS is None:
        gj = json.load(open(os.path.join(GEO, 'ne_50m_land.geojson')))
        out = []
        for f in gj['features']:
            g = f['geometry']; polys = [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']
            for poly in polys:
                for ring in poly[:1]:                                   # outer rings only (holes are tiny lakes)
                    out.append([(lon, _merc_y(lat)) for lon, lat in ring])
        _RINGS = out
    return _RINGS


class View:
    def __init__(self, lat, lon, span):
        self.lat, self.lon, self.span = lat, lon, span
        self.k = W / span                                               # px per degree of longitude
        self.my = _merc_y(lat)
    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * self.k, H / 2 - (_merc_y(lat) - self.my) * self.k
    def apply(self, ctx):
        ctx.translate(W / 2, H / 2); ctx.scale(self.k, -self.k); ctx.translate(-self.lon, -self.my)


class MapCam:
    """Eased camera keyframes. Zoom interpolates in log space so it feels even."""
    def __init__(self, keys): self.keys = sorted(keys)
    @classmethod
    def path(cls, keys): return cls(keys)
    def at(self, t):
        ks = self.keys
        if t <= ks[0][0]: return View(*ks[0][1:])
        for (t0, la0, lo0, s0), (t1, la1, lo1, s1) in zip(ks, ks[1:]):
            if t0 <= t <= t1:
                e = ease_io((t - t0) / max(t1 - t0, 1e-6))
                return View(lerp(la0, la1, e), lerp(lo0, lo1, e), math.exp(lerp(math.log(s0), math.log(s1), e)))
        return View(*ks[-1][1:])


def draw_map(ctx, v, t, grid=True):
    vgrad(ctx, 0, 0, H, [(0, OCEAN_TOP), (1, OCEAN_BOT)])
    if grid:                                                            # faint lat/lon grid, every 10 or 30 degrees
        step = 10 if v.span < 60 else 30
        ctx.save(); v.apply(ctx)
        lo = math.floor((v.lon - v.span) / step) * step
        while lo < v.lon + v.span:
            ctx.move_to(lo, -200); ctx.line_to(lo, 200); lo += step
        for la in range(-80, 81, step):
            y = _merc_y(la); ctx.move_to(v.lon - v.span, y); ctx.line_to(v.lon + v.span, y)
        ctx.restore(); col(ctx, (1, 1, 1), 0.06); ctx.set_line_width(2); ctx.stroke()
    lon_min, lon_max = v.lon - v.span, v.lon + v.span
    ctx.save(); v.apply(ctx)
    for shift in (-360, 0, 360):                                        # wrap around the date line
        for ring in rings():
            xs = [p[0] + shift for p in ring]
            if max(xs) < lon_min or min(xs) > lon_max: continue
            ctx.move_to(ring[0][0] + shift, ring[0][1])
            for lon, y in ring[1:]: ctx.line_to(lon + shift, y)
            ctx.close_path()
    ctx.restore()
    path = ctx.copy_path()
    ctx.save(); ctx.translate(6, 8); ctx.new_path(); ctx.append_path(path); col(ctx, (0, 0, 0), 0.18); ctx.fill(); ctx.restore()   # soft drop shadow
    ctx.new_path(); ctx.append_path(path); col(ctx, LAND); ctx.fill_preserve()
    col(ctx, COAST, 0.85); ctx.set_line_width(3); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke()


# ---------------------------------------------------------------- markers and travellers
def pin(ctx, x, y, s=1.0, c=TERRA):
    if s <= 0.02: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.move_to(0, 0); ctx.curve_to(-26, -30, -30, -50, -30, -62); ctx.arc(0, -62, 30, math.pi, 0); ctx.curve_to(30, -50, 26, -30, 0, 0)
    col(ctx, c); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    circle(ctx, 0, -62, 11); col(ctx, PAPER); ctx.fill(); ctx.restore()

def pulse(ctx, x, y, t, c=GOLD_HI):
    p = (t * 0.9) % 1
    circle(ctx, x, y, 12 + 40 * p); col(ctx, c, 0.55 * (1 - p)); ctx.set_line_width(4); ctx.stroke()

def city_label(ctx, x, y, name, a=1.0, size=34, below=False):
    if a <= 0: return
    from pilot import text_w
    tw = text_w(ctx, name, SANS, size, True); yy = y + (40 if below else -100)
    rrect(ctx, x - tw / 2 - 18, yy - size, tw + 36, size + 22, 14); col(ctx, PAPER, a); ctx.fill_preserve(); col(ctx, INK, a); ctx.set_line_width(3); ctx.stroke()
    text(ctx, name, x, yy + 2, SANS, size, INK, a, align='c', bold=True)

def arc_points(cam_view, a, b, n=60, lift=0.18):
    """Screen points for a curved hop between two (lat, lon) places."""
    (x0, y0), (x1, y1) = cam_view.xy(*a), cam_view.xy(*b)
    d = math.hypot(x1 - x0, y1 - y0)
    return [(lerp(x0, x1, i / (n - 1)), lerp(y0, y1, i / (n - 1)) - lift * d * math.sin(math.pi * i / (n - 1))) for i in range(n)]

def route(ctx, pts, k, c=GOLD_HI, width=6):
    if k <= 0: return
    m = max(2, int(len(pts) * min(k, 1)))
    ctx.move_to(*pts[0])
    for q in pts[1:m]: ctx.line_to(*q)
    col(ctx, c, 0.95); ctx.set_line_width(width); ctx.set_dash([16, 12]); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke(); ctx.set_dash([])

def along(pts, k):
    i = min(int((len(pts) - 1) * min(max(k, 0), 1)), len(pts) - 2)
    (x0, y0), (x1, y1) = pts[i], pts[i + 1]
    return x0, y0, math.atan2(y1 - y0, x1 - x0)

# icons, all drawn facing right at scale 1 ~ 120 px wide
def envelope(ctx, x, y, s=1.0, ang=0.0):
    if s <= 0.02: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang * 0.25); ctx.scale(s, s)
    rrect(ctx, -46, -30, 92, 60, 10); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    ctx.move_to(-40, -22); ctx.line_to(0, 8); ctx.line_to(40, -22); ctx.stroke(); ctx.restore()

def plane(ctx, x, y, s=1.0, ang=0.0):
    if s <= 0.02: return
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.scale(s, s)
    rrect(ctx, -60, -10, 120, 20, 10); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    poly(ctx, [(-6, -8), (-34, -52), (-18, -52), (22, -8)]); col(ctx, TEAL); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
    poly(ctx, [(-6, 8), (-34, 52), (-18, 52), (22, 8)]); col(ctx, TEAL); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
    poly(ctx, [(-52, -8), (-66, -30), (-56, -30), (-40, -8)]); col(ctx, TERRA); ctx.fill(); ctx.restore()

def ship(ctx, x, y, s=1.0, t=0.0, facing=1):
    if s <= 0.02: return
    ctx.save(); ctx.translate(x, y + 4 * math.sin(t * 2.2)); ctx.rotate(0.04 * math.sin(t * 1.7)); ctx.scale(s * facing, s)
    poly(ctx, [(-70, -10), (70, -10), (52, 22), (-58, 22)]); col(ctx, hx('#3A4652')); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    ctx.rectangle(-30, -38, 50, 28); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
    ctx.rectangle(-6, -58, 12, 20); col(ctx, TERRA); ctx.fill()
    ctx.move_to(-80, 26); ctx.curve_to(-60, 18, -40, 34, -20, 26); col(ctx, (1, 1, 1), 0.6); ctx.set_line_width(3); ctx.stroke(); ctx.restore()

def truck(ctx, x, y, s=1.0, facing=1):
    if s <= 0.02: return
    ctx.save(); ctx.translate(x, y); ctx.scale(s * facing, s)
    rrect(ctx, -70, -46, 90, 46, 6); col(ctx, FOREST); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(4); ctx.stroke()
    rrect(ctx, 22, -34, 44, 34, 6); col(ctx, FOREST); ctx.fill_preserve(); col(ctx, INK); ctx.stroke()
    ctx.rectangle(34, -28, 22, 14); col(ctx, hx('#BFE3F0')); ctx.fill()
    for wx in (-48, 0, 46): circle(ctx, wx, 2, 13); col(ctx, INK); ctx.fill()
    ctx.restore()

def count_chip(ctx, x, y, label, value, a=1.0):
    """A big number card that sits on the map ('Texts sent per day', etc.)."""
    if a <= 0: return
    ctx.save(); ctx.translate(x, y); ctx.scale(a, a)
    rrect(ctx, -230, -80, 460, 160, 26); col(ctx, PAPER); ctx.fill_preserve(); col(ctx, INK); ctx.set_line_width(6); ctx.stroke()
    text(ctx, value, 0, 10, TITLE, 74, TERRA, align='c'); text(ctx, label, 0, 58, SANS, 28, INK, align='c', bold=True)
    ctx.restore()
