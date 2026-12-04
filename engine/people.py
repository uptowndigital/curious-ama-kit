"""Flat-modern people (style E, chosen by Ricardo Dec 2026): no outlines, natural proportions, eyes that blink.
person(ctx, x, g, s, p, t, ...) draws one figure with feet on ground line g.
  p: dict(skin, hair, hs='short'|'puffs'|'long'|'bald', shirt, pants)
  pose: 'stand' | 'wave' | 'type' (arms forward to the left) | 'point' (right arm out to the right)
  look: (dx, dy) in -1..1, where the pupils point.  mouth: 'smile' | 'flat' | 'o' | 'grin'
  blinks: extra blink times (s) on top of the automatic blink every few seconds.  brow: -1..1 (raise)."""
import math, cairo
from gfx import *
pi = math.pi
INK = hx('#2A1C14')

NEIL = dict(skin=hx('#F1C9A5'), hair=hx('#5B3A22'), hs='short', shirt=hx('#5A6E8C'), pants=hx('#3B3F4A'))


def eye_open(t, blinks=(), seed=0.0, period=3.7):
    """1 = open, 0 = closed. Automatic blink every `period` s (offset by seed) plus forced blinks."""
    o = 1.0
    times = list(blinks) + [math.floor((t - seed) / period) * period + seed + period * 0.5]
    for b in times:
        d = t - b
        if 0 <= d < 0.18: o = min(o, abs(d - 0.09) / 0.09)
    return o


def _limb(ctx, pts, c, w):
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.move_to(*pts[0])
    for q in pts[1:]: ctx.line_to(*q)
    col(ctx, c); ctx.set_line_width(w); ctx.stroke()


def _hair(ctx, cx, cy, r, p):
    if p['hs'] == 'bald': return
    if p['hs'] == 'puffs':
        for sx in (-1, 1): circle(ctx, cx + sx * r * 0.95, cy - r * 0.7, r * 0.55); col(ctx, p['hair']); ctx.fill()
    ctx.new_sub_path(); ctx.arc(cx, cy - r * 0.1, r * 1.05, pi * 1.0, pi * 2.0); ctx.close_path(); col(ctx, p['hair']); ctx.fill()


def person(ctx, x, g, s, p, t, pose='stand', look=(0, 0), mouth='smile', blinks=(), brow=0.0, seed=0.0, a=1.0, face_dir=0):
    if a <= 0.01 or s <= 0.02: return
    ctx.save(); ctx.translate(x, g); ctx.scale(s, s)
    if a < 1: ctx.push_group()
    bob = 3 * math.sin(t * 1.7 + seed)                                    # breathing
    # legs + shoes
    _limb(ctx, [(-24, -200), (-30, -14)], p['pants'], 36); _limb(ctx, [(24, -200), (34, -14)], p['pants'], 36)
    for sx in (-1, 1): rrect(ctx, sx * 34 - 30, -20, 62, 22, 11); col(ctx, hx('#F4EFE6')); ctx.fill()
    ctx.translate(0, bob)
    sh_l, sh_r = (-52, -330), (52, -330)
    if pose == 'type':
        j1 = 6 * math.sin(t * 19); j2 = 6 * math.sin(t * 23 + 1)
        arms = [([sh_r, (-10, -262), (-150, -252 + j2)], (-162, -250 + j2)), ([sh_l, (-96, -268), (-186, -252 + j1)], (-198, -250 + j1))]
    elif pose == 'wave':
        w = 0.35 * math.sin(t * 9)
        hx_, hy_ = 92 + 70 * math.sin(0.3 + w), -372 - 70 * math.cos(0.3 + w)
        arms = [([sh_l, (-70, -250), (-58, -190)], (-58, -180)), ([sh_r, (92, -372), (hx_, hy_)], (hx_ + 4, hy_ - 12))]
    elif pose == 'point':
        arms = [([sh_l, (-70, -250), (-58, -190)], (-58, -180)), ([sh_r, (110, -322), (176, -340)], (190, -343))]
    else:
        arms = [([sh_l, (-70, -250), (-58, -190)], (-58, -180)), ([sh_r, (70, -250), (58, -190)], (58, -180))]
    back, front = (arms[0], arms[1]) if pose != 'type' else (arms[0], arms[1])
    _limb(ctx, back[0], mix(p['shirt'], INK, 0.15) if pose == 'type' else p['shirt'], 30); circle(ctx, *back[1], 17); col(ctx, p['skin']); ctx.fill()
    rrect(ctx, -60, -350, 120, 170, 36); col(ctx, p['shirt']); ctx.fill()                       # torso
    rrect(ctx, -14, -374, 28, 38, 10); col(ctx, mix(p['skin'], INK, 0.14)); ctx.fill()           # neck
    _limb(ctx, front[0], p['shirt'], 30); circle(ctx, *front[1], 17); col(ctx, p['skin']); ctx.fill()
    # head
    hcx, hcy, r = face_dir * 6, -424, 62
    if p['hs'] == 'long':                                                  # long hair falls behind the head, not over the face
        rr = r * 0.9; rrect(ctx, hcx - rr * 1.06, hcy - 2 - rr * 0.3, rr * 2.12, rr * 1.7, rr * 0.4); col(ctx, p['hair']); ctx.fill()
    ctx.save(); ctx.translate(hcx, hcy); ctx.scale(0.9, 1.0); circle(ctx, 0, 0, r); ctx.restore(); col(ctx, p['skin']); ctx.fill()
    _hair(ctx, hcx, hcy - 2, r * 0.9, p)
    fx = hcx + face_dir * 12
    o = eye_open(t, blinks, seed)
    for sx in (-1, 1):
        ex, ey = fx + sx * 22, hcy + 4
        if o > 0.2:
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1.0, max(o, 0.2)); circle(ctx, 0, 0, 12.5); ctx.restore(); col(ctx, (1, 1, 1)); ctx.fill()
            ctx.save(); ctx.translate(ex, ey); ctx.scale(1.0, max(o, 0.2)); circle(ctx, 0, 0, 12.5); ctx.restore(); ctx.save(); ctx.clip()
            circle(ctx, ex + look[0] * 5.5, ey + look[1] * 5, 6.5); col(ctx, INK); ctx.fill(); ctx.restore()
        else:                                                              # closed: a soft lid line
            ctx.move_to(ex - 12, ey); ctx.curve_to(ex - 5, ey + 6, ex + 5, ey + 6, ex + 12, ey)
            col(ctx, INK); ctx.set_line_width(4); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
        by = hcy - 18 - 7 * brow                                            # eyebrow
        ctx.move_to(ex - 12, by + (2 if sx < 0 else 0) * 0); ctx.line_to(ex + 12, by)
        col(ctx, mix(p['hair'], INK, 0.3) if p['hs'] != 'bald' else INK); ctx.set_line_width(5); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
    my = hcy + 32
    col(ctx, INK); ctx.set_line_width(4.5); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    if mouth == 'smile': ctx.new_sub_path(); ctx.arc(fx, my - 8, 16, 0.3, pi - 0.3); ctx.stroke()
    elif mouth == 'grin':
        ctx.new_sub_path(); ctx.arc(fx, my - 8, 17, 0.15, pi - 0.15); ctx.close_path(); ctx.fill()
    elif mouth == 'o': circle(ctx, fx, my, 7); ctx.fill()
    else: ctx.move_to(fx - 12, my); ctx.line_to(fx + 12, my); ctx.stroke()
    if a < 1: ctx.pop_group_to_source(); ctx.paint_with_alpha(a)
    ctx.restore()
