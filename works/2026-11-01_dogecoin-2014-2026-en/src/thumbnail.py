"""YouTube thumbnail (1280x720 JPG): the chart at its all-time high + big title text.
ASSET=xrp|doge python3 thumbnail.py -> ../out/thumbnail_<asset>.jpg
"""
import os

import numpy as np
import skia

import common as B
import render as R
from render import W, H, FPS, P, col, font, text_width, draw_text, mix

THUMB = {
    'xrp': dict(t=93.0, kicker='2014 — 2026  ·  PRICE HISTORY', title='XRP', title_size=300, title_spacing=36,
                line='$0.0056 → $3.55', pill='635× IN 11 YEARS'),
    'doge': dict(t=64.6, kicker='2014 — 2026  ·  PRICE HISTORY', title='DOGECOIN', title_size=178, title_spacing=12,
                 line='$0.0015 → $0.69', pill='445× IN 7 YEARS'),
}[B.ASSET]


def chart_only(fi):
    t = fi / FPS
    arr = np.zeros((H, W, 4), np.uint8)
    surf = skia.Surface(arr)
    c = surf.getCanvas()
    c.clear(skia.Color4f(0.004, 0.012, 0.047, 1))
    warm, teal = R.CAM['warm'][fi], R.CAM['teal'][fi]
    cam = R.cam_for_frame(fi, t)
    R.draw_background(c, t, warm, teal)
    R.draw_dust(c, t)
    # push the chart right and enlarge it around the head so it fills the right half
    c.save()
    c.translate(210, 10)
    c.translate(float(cam.hx), float(cam.hy))
    c.scale(1.18, 1.18)
    c.translate(-float(cam.hx), -float(cam.hy))
    R.draw_grid(c, cam, t, alpha=0.8, labels=False)
    R.draw_curtains(c, cam, t, intensity=1.15)
    R.draw_line(c, cam, t, style=1.25)
    h = B.HEAD[fi]
    m = float(np.clip(B.RET10[int(min(round(h), B.NDAYS - 1))] / (0.07 * B.VOL), -1, 1))
    R.draw_head(c, cam, t, m, scale=1.35)
    c.restore()
    R.draw_vignette(c)
    return arr, surf, c   # keep arr alive: the surface draws into its memory


def main():
    fi = int(round(THUMB['t'] * FPS))
    arr, surf, c = chart_only(fi)
    # dark wash on the left for the type
    sh = skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(1250, 0)],
                                        [col((2, 5, 16), 0.92), col((2, 5, 16), 0.7), col((2, 5, 16), 0)],
                                        [0.0, 0.55, 1.0])
    c.drawRect(skia.Rect(0, 0, W, H), skia.Paint(Shader=sh))
    x = 96
    draw_text(c, THUMB['kicker'], x + 4, 190, font('semi', 40), P((205, 210, 225), 1.0), spacing=6)
    f = font('cinzel', THUMB['title_size'])
    base = 190 + 40 + THUMB['title_size'] * 0.78
    draw_text(c, THUMB['title'], x, base, f, P((240, 200, 120), 0.6, blur=22), spacing=THUMB['title_spacing'])
    g = skia.GradientShader.MakeLinear([skia.Point(0, base - 0.72 * THUMB['title_size']), skia.Point(0, base)],
                                       [col((255, 242, 205)), col((243, 214, 150)), col((214, 170, 96))], [0, 0.5, 1])
    draw_text(c, THUMB['title'], x, base, f, skia.Paint(AntiAlias=True, Shader=g), spacing=THUMB['title_spacing'])
    fl = font('bold', 108)
    y_line = base + 150
    draw_text(c, THUMB['line'], x + 6, y_line + 4, fl, P((0, 0, 0), 0.6, blur=10), spacing=1)
    draw_text(c, THUMB['line'], x + 6, y_line, fl, P((250, 252, 255), 1.0), spacing=1)
    fp = font('bold', 68)
    pw = text_width(fp, THUMB['pill'], 2) + 60
    y_p = y_line + 60
    rect = skia.Rect(x + 6, y_p, x + 6 + pw, y_p + 104)
    c.drawRoundRect(rect, 18, 18, P(B.UP, 0.95))
    draw_text(c, THUMB['pill'], x + 36, y_p + 76, fp, P((4, 22, 20), 1.0), spacing=2)
    img = surf.makeImageSnapshot()
    out = skia.Surface(1280, 720)
    oc = out.getCanvas()
    oc.drawImageRect(img, skia.Rect(0, 0, 1280, 720), skia.SamplingOptions(skia.CubicResampler.Mitchell()), skia.Paint())
    path = os.path.join(B.ROOT, 'out', f'thumbnail_{B.ASSET}.jpg')
    out.makeImageSnapshot().save(path, skia.kJPEG, 92)
    print('wrote', path, os.path.getsize(path) // 1024, 'KB')


if __name__ == '__main__':
    main()
