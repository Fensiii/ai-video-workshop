"""Opening title (global 0-6 s) and finale comparison (global 194-206 s) for the XRP + DOGE video.

Reuses the drawing primitives of render.py (imported with the default ASSET) and loads both
price series itself.
"""
import math
import os

import numpy as np
import skia

import assets as S
import common as B
import render as R
from render import (W, H, FPS, P, col, mix, clamp, smooth, ease_out, ease_io, env, font, text_width,
                    draw_text, radial, hstreak, star4, draw_background, draw_dust, draw_vignette)

XRP_C = (120, 196, 255)
DOGE_C = (255, 198, 104)

SERIES = {}
for _name in ('xrp', 'doge'):
    _d, _p = B.load_series(_name)
    SERIES[_name] = (_d, _p)

OPEN_G0 = S.seg_start('opening')
FIN_G0 = S.seg_start('finale')
NF_OPEN = int(round(S.OPENING_LEN * FPS))
NF_FIN = int(round(S.FINALE_LEN * FPS))

# ----------------------------------------------------------------------------
# shared: a history curve drawn as a glowing polyline with a racing head
# ----------------------------------------------------------------------------

def glow_path(c, pts, rgb, a, width=1.0):
    if len(pts) < 2 or a <= 0.003:
        return
    pth = skia.Path.Polygon(pts, False)
    c.drawPath(pth, P(rgb, 0.40 * a, stroke=13 * width, blur=10 * width, plus=True))
    c.drawPath(pth, P(rgb, 0.75 * a, stroke=4.5 * width, blur=2.4 * width, plus=True))
    c.drawPath(pth, P(mix(rgb, (255, 255, 255), 0.55), a, stroke=1.9 * width))


def glow_head(c, x, y, rgb, a, scale=1.0, t=0.0):
    if a <= 0.003:
        return
    radial(c, x, y, 150 * scale, rgb, 0.30 * a)
    radial(c, x, y, 34 * scale, mix(rgb, (255, 255, 255), 0.6), 0.85 * a)
    radial(c, x, y, 9 * scale, (255, 255, 255), a, stops=[(1, 0), (0.9, 0.5), (0, 1)])
    hstreak(c, x, y, 300 * scale, 2.0, rgb, 0.7 * a)
    star4(c, x, y, 30 * scale, (255, 252, 244), 0.55 * a, rot=t * 0.5)

# ----------------------------------------------------------------------------
# opening: "瑞波币 × 狗狗币"
# ----------------------------------------------------------------------------
OP_X0, OP_X1 = 150.0, 1770.0
OP_DATE0 = SERIES['doge'][0][0]       # earliest date of the two
OP_DATE1 = SERIES['xrp'][0][-1]
OP_SPAN = (OP_DATE1 - OP_DATE0).days


def _op_curve(name, y_top, y_bot, step=3):
    d, p = SERIES[name]
    lp = np.log10(p)
    idx = np.arange(0, len(p), step)
    days = np.array([(d[i] - OP_DATE0).days for i in idx], float)
    x = OP_X0 + (OP_X1 - OP_X0) * days / OP_SPAN
    y = y_bot + (lp[idx] - lp.min()) / (lp.max() - lp.min()) * (y_top - y_bot)
    return x, y


OP_CURVES = {'xrp': _op_curve('xrp', 250.0, 860.0), 'doge': _op_curve('doge', 230.0, 900.0)}
OP_DRAW0, OP_DRAW1 = 0.25, 4.0


def render_opening(fi, arr=None):
    t = fi / FPS
    tg = OPEN_G0 + t
    if arr is None:
        arr = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(arr)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0.004, 0.012, 0.047, 1))
    draw_background(c, tg, 0.0, 0.0)
    draw_dust(c, tg)
    draw_vignette(c)
    # ---- two histories race across the screen behind the title
    out = 1.0 - smooth((t - 4.4) / 0.9)
    prog = ease_io((t - OP_DRAW0) / (OP_DRAW1 - OP_DRAW0))
    if prog > 0 and out > 0:
        xend = OP_X0 + (OP_X1 - OP_X0) * prog
        for name, rgb in (('xrp', XRP_C), ('doge', DOGE_C)):
            xs, ys = OP_CURVES[name]
            n = int(np.searchsorted(xs, xend))
            if n >= 2:
                pts = [skia.Point(float(a), float(b)) for a, b in zip(xs[:n], ys[:n])]
                glow_path(c, pts, rgb, 0.42 * out, 0.8)
                glow_head(c, float(xs[n - 1]), float(ys[n - 1]), rgb, 0.9 * out * smooth((t - OP_DRAW0) / 0.3), 0.8, t)
    # ---- title block
    ta = smooth((t - 0.05) / 0.7) * (1.0 - smooth((t - 4.6) / 0.8))
    if ta > 0.002:
        blur = 9 * (1 - ease_out((t - 0.05) / 0.8)) + 12 * smooth((t - 4.6) / 0.8)
        lp = skia.Paint(Alphaf=ta)
        if blur > 0.3:
            lp.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        c.saveLayer(None, lp)
        # dark scrim so the racing curves never fight the title
        sh = skia.GradientShader.MakeRadial(skia.Point(0, 0), 1.0,
                                            [col((1, 4, 14), 0.78), col((1, 4, 14), 0.5), col((1, 4, 14), 0)],
                                            [0.0, 0.6, 1.0])
        c.save()
        c.translate(960, 545)
        c.scale(820, 300)
        c.drawCircle(0, 0, 1.0, skia.Paint(AntiAlias=True, Shader=sh))
        c.restore()
        draw_text(c, 'XRP   ×   DOGE   ·   2014 — 2026', 960, 372, font('semi', 18), P((160, 162, 176), 1.0),
                  spacing=9.0, align='center')
        f = font('serif', 128)
        fx = font('xlight', 110)
        parts = [('瑞波币', f, 24, 'xrp'), ('×', fx, 0, None), ('狗狗币', f, 24, 'doge')]
        gap = 54
        widths = [text_width(f_, s_, sp) for s_, f_, sp, _ in parts]
        total = sum(widths) + gap * 2
        x = 960 - total / 2
        for (s_, f_, sp, key), w_ in zip(parts, widths):
            if key is None:
                draw_text(c, s_, x, 560, f_, P((235, 230, 220), 0.85), spacing=sp)
            else:
                tint = XRP_C if key == 'xrp' else DOGE_C
                draw_text(c, s_, x, 572, f_, P(tint, 0.42, blur=16), spacing=sp)
                sh = skia.GradientShader.MakeLinear([skia.Point(0, 450), skia.Point(0, 580)],
                                                    [col(mix((252, 240, 210), tint, 0.25)), col(mix((241, 220, 165), tint, 0.35)),
                                                     col(mix((218, 180, 112), tint, 0.45))], [0.0, 0.5, 1.0])
                draw_text(c, s_, x, 572, f_, skia.Paint(AntiAlias=True, Shader=sh), spacing=sp)
            x += w_ + gap
        la = ease_out((t - 0.3) / 0.9)
        if la > 0:
            hl = 300 * la
            sh2 = skia.GradientShader.MakeLinear([skia.Point(960 - hl, 0), skia.Point(960 + hl, 0)],
                                                 [col((210, 200, 180), 0), col((225, 215, 195), 0.7), col((210, 200, 180), 0)],
                                                 [0, 0.5, 1])
            c.drawRect(skia.Rect(960 - hl, 628, 960 + hl, 629.6), skia.Paint(AntiAlias=True, Shader=sh2))
        sa = smooth((t - 1.9) / 0.8)
        if sa > 0:
            draw_text(c, '一个为银行而生，一个生于玩笑', 960, 712, font('sans_m', 40), P((242, 245, 253), sa),
                      spacing=13, align='center')
        c.restore()
    # ---- fade in from black
    fa = 1.0 - smooth(t / 0.7)
    if fa > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), fa))
    return arr

# ----------------------------------------------------------------------------
# finale: both coins from the same starting line (multiple of the first price)
# ----------------------------------------------------------------------------
FX0, FX1 = 210.0, 1640.0
FY_TOP, FY_BOT = 330.0, 900.0
F_DATE0 = SERIES['doge'][0][0]
F_DATE1 = SERIES['xrp'][0][-1]
F_SPAN = (F_DATE1 - F_DATE0).days
F_LMIN, F_LMAX = math.log10(0.04), math.log10(900.0)


def fx_of(date):
    return FX0 + (FX1 - FX0) * (date - F_DATE0).days / F_SPAN


def fy_of(mult_log):
    return FY_BOT + (mult_log - F_LMIN) / (F_LMAX - F_LMIN) * (FY_TOP - FY_BOT)


def _fin_curve(name, step=2):
    d, p = SERIES[name]
    lm = np.log10(p / p[0])
    idx = np.arange(0, len(p), step)
    if idx[-1] != len(p) - 1:
        idx = np.append(idx, len(p) - 1)
    xs = np.array([fx_of(d[i]) for i in idx])
    ys = np.array([fy_of(lm[i]) for i in idx])
    return xs, ys, lm, d, p


FIN = {n: _fin_curve(n) for n in ('xrp', 'doge')}
F_DRAW0, F_DRAW1 = 0.35, 3.0


def _fin_marker(c, name, date_s, text, rgb, a, above=True):
    xs, ys, lm, d, p = FIN[name]
    i = d.index(B.dt.date.fromisoformat(date_s))
    x, y = fx_of(d[i]), fy_of(lm[i])
    c.drawCircle(x, y, 5.0, P(rgb, a))
    c.drawCircle(x, y, 2.0, P((255, 255, 255), a))
    yy = y - 18 if above else y + 34
    draw_text(c, text, x, yy, font('sans_b', 19), P(mix(rgb, (255, 255, 255), 0.15), a), spacing=1.0, align='center')


def render_finale(fi, arr=None):
    t = fi / FPS
    tg = FIN_G0 + t
    if arr is None:
        arr = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(arr)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0.004, 0.012, 0.047, 1))
    draw_background(c, tg, 0.0, 0.0)
    draw_dust(c, tg)
    draw_vignette(c)
    ga = smooth(t / 0.6)
    # ---- grid: multiples of the first close
    for lv, lab in ((0.1, '0.1×'), (1, '1×  起点'), (10, '10×'), (100, '100×')):
        y = fy_of(math.log10(lv))
        p_ = P((175, 190, 225), (0.36 if lv == 1 else 0.20) * ga, stroke=1.2 if lv == 1 else 1.0)
        if lv != 1:
            p_.setPathEffect(skia.DashPathEffect.Make([14.0, 10.0], 0.0))
        c.drawLine(FX0 - 30, y, FX1 + 60, y, p_)
        draw_text(c, lab, FX0 - 44, y + 6, font('sans_m', 16), P((150, 156, 175), 0.9 * ga), spacing=0.8, align='right')
    for yr in (2015, 2018, 2021, 2024):
        x = fx_of(B.dt.date(yr, 1, 1))
        draw_text(c, str(yr), x, FY_BOT + 62, font('med', 15), P((122, 121, 130), ga), spacing=0.8, align='center')
        c.drawLine(x, FY_BOT + 34, x, FY_BOT + 42, P((150, 160, 190), 0.4 * ga, stroke=1))
    c.drawLine(FX0 - 30, FY_BOT + 38, FX1 + 60, FY_BOT + 38, P((150, 160, 190), 0.18 * ga, stroke=1))
    # ---- curves race to the end
    prog = ease_io((t - F_DRAW0) / (F_DRAW1 - F_DRAW0))
    if prog > 0:
        xend = FX0 + (FX1 - FX0) * prog
        for name, rgb in (('doge', DOGE_C), ('xrp', XRP_C)):
            xs, ys = FIN[name][0], FIN[name][1]
            n = int(np.searchsorted(xs, xend))
            if n >= 2:
                pts = [skia.Point(float(a), float(b)) for a, b in zip(xs[:n], ys[:n])]
                glow_path(c, pts, rgb, 0.95, 0.9)
                done = n >= len(xs)
                glow_head(c, float(xs[n - 1]), float(ys[n - 1]), rgb, 1.0 if not done else 0.85, 0.9 if not done else 0.7, t)
    # ---- markers: start, peak, end multiple
    ma = env(t, 1.6, 0.4, 99, 0)
    if ma > 0:
        _fin_marker(c, 'xrp', '2025-07-21', 'XRP 最高 ×635', XRP_C, ma)
    mb = env(t, 1.1, 0.4, 99, 0)
    if mb > 0:
        _fin_marker(c, 'doge', '2021-05-07', 'DOGE 最高 ×445', DOGE_C, mb)
    ea = env(t, 3.0, 0.35, 99, 0)
    if ea > 0:
        pop = 1.0 + 0.18 * (1 - ease_out((t - 3.0) / 0.5))
        for name, rgb, txt, dy in (('xrp', XRP_C, 'XRP  ×243', -14), ('doge', DOGE_C, 'DOGE  ×67', 34)):
            xs, ys = FIN[name][0], FIN[name][1]
            x, y = float(xs[-1]) + 30, float(ys[-1]) + dy
            c.save()
            c.translate(x, y)
            c.scale(pop, pop)
            c.translate(-x, -y)
            draw_text(c, txt, x, y, font('light', 40), P(rgb, 0.5 * ea, blur=8), spacing=0.5)
            draw_text(c, txt, x, y, font('light', 40), P(mix(rgb, (255, 255, 255), 0.25), ea), spacing=0.5)
            c.restore()
    # ---- closing lines
    a1 = env(t, 4.0, 0.7, 99, 0)
    if a1 > 0:
        blur = 8 * (1 - ease_out((t - 4.0) / 0.7))
        lp = skia.Paint(Alphaf=a1)
        if blur > 0.3:
            lp.setImageFilter(skia.ImageFilters.Blur(blur, blur))
        c.saveLayer(None, lp)
        draw_text(c, '一个为银行而生，一个生于玩笑。', 960, 158, font('serif', 50), P((236, 238, 245), 1.0), spacing=6, align='center')
        c.restore()
    a2 = env(t, 6.0, 0.6, 99, 0)
    if a2 > 0:
        sc = 1.0 + 0.07 * (1 - ease_out((t - 6.0) / 0.7))
        c.save()
        c.translate(960, 250)
        c.scale(sc, sc)
        c.translate(-960, -250)
        f = font('serif', 76)
        draw_text(c, '十二年后，它们都还在。', 960, 262, f, P((245, 196, 110), 0.45 * a2, blur=16), spacing=8, align='center')
        sh = skia.GradientShader.MakeLinear([skia.Point(0, 190), skia.Point(0, 268)],
                                            [col((252, 230, 175), a2), col((243, 198, 112), a2)], [0, 1])
        draw_text(c, '十二年后，它们都还在。', 960, 262, f, skia.Paint(AntiAlias=True, Shader=sh), spacing=8, align='center')
        c.restore()
    a3 = env(t, 8.0, 0.8, 99, 0)
    if a3 > 0:
        draw_text(c, '数据来源：Coin Metrics（XRP/USD、DOGE/USD 日收盘价，截至 2026.05.23）  ｜  本视频仅为历史数据回顾，不构成任何投资建议',
                  960, 1031, font('sans', 17), P((132, 135, 149), a3), spacing=1.4, align='center')
    # ---- fade to black at the very end
    fo = smooth((t - (S.FINALE_LEN - 1.6)) / 1.5)
    if fo > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), fo))
    return arr


if __name__ == '__main__':
    import sys
    out = os.path.join(B.WORK_DIR, 'test_bookends')
    os.makedirs(out, exist_ok=True)
    for a in sys.argv[1:]:
        which, tt = a.split(':')
        tt = float(tt)
        fi = int(round(tt * FPS))
        arr = render_opening(fi) if which == 'o' else render_finale(fi)
        im = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
        im.save(os.path.join(out, f't_{which}{tt:06.2f}.png'), skia.kPNG)
        print(which, tt)
