"""Light UI sound effects under the score: push-in whooshes, lock-on clicks, measurement swishes,
milestone sparkles and title glints. No tonal elements (bells/pings), so nothing clashes with the music.
Writes out/sfx.wav on the global timeline.
"""
import json
import math
import os

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

import assets as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(ROOT, 'work')
OUT = os.path.join(ROOT, 'out')
SR = 48000
TOTAL = S.TOTAL_LEN
N = int(TOTAL * SR)
RNG = np.random.default_rng(99)
L = np.zeros(N)
R = np.zeros(N)


def add(sig, t0, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    a = (pan + 1) * math.pi / 4
    L[i0:i0 + n] += sig[:n] * gain * math.cos(a)
    R[i0:i0 + n] += sig[:n] * gain * math.sin(a)


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def sweep_bp(x, f0, f1, q=1.2, curve=1.0):
    out = np.zeros_like(x)
    blk = 256
    nb = (len(x) + blk - 1) // blk
    zi = None
    for b in range(nb):
        u = (b / max(nb - 1, 1)) ** curve
        fc = f0 * (f1 / f0) ** u
        lo, hi = fc / (1 + 0.5 / q), min(fc * (1 + 0.5 / q), SR * 0.45)
        sos = butter(2, [lo, hi], btype='band', fs=SR, output='sos')
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        seg = x[b * blk:(b + 1) * blk]
        y, zi = sosfilt(sos, seg, zi=zi)
        out[b * blk:b * blk + len(seg)] = y
    return out


def whoosh(dur=0.7, f0=300, f1=4000, peak=0.6, q=0.9):
    n = int(dur * SR)
    y = sweep_bp(RNG.standard_normal(n), f0, f1, q=q)
    t = np.arange(n) / n
    e = np.where(t < peak, (t / peak) ** 2, ((1 - t) / (1 - peak)) ** 1.6)
    return norm(y * e)


def click(freq=2500, dur=0.03, noise=0.4):
    t = np.arange(int(dur * SR)) / SR
    s = np.sin(2 * np.pi * freq * t) * np.exp(-t / (dur / 4))
    hp = butter(2, 3000, 'high', fs=SR, output='sos')
    s += noise * sosfilt(hp, RNG.standard_normal(len(t))) * np.exp(-t / (dur / 6))
    return norm(s)


def sparkle(dur=1.4, n=18, fmin=3000, fmax=9000, seed=0):
    rng = np.random.default_rng(seed)
    out = np.zeros(int(dur * SR))
    for _ in range(n):
        t0 = rng.uniform(0, dur * 0.7) ** 1.4 / (dur * 0.7) ** 0.4
        f = rng.uniform(fmin, fmax)
        d = rng.uniform(0.05, 0.25)
        tl = np.arange(int(d * SR)) / SR
        tone = np.sin(2 * np.pi * f * tl) * np.exp(-tl / (d / 3)) * rng.uniform(0.3, 1.0)
        i0 = int(t0 * SR)
        out[i0:i0 + len(tone)] += tone[:len(out) - i0]
    return norm(out)


def main():
    # opening
    add(whoosh(1.6, 150, 2400, peak=0.3), 0.15, 0.06, -0.2)
    add(sparkle(1.6, 14, seed=1), 0.35, 0.05, 0.2)
    add(whoosh(1.0, 3000, 300, peak=0.3), 4.5, 0.05, 0.0)
    for asset in ('xrp', 'doge'):
        tl = json.load(open(os.path.join(WORK, f'timeline_{asset}.json')))
        g0 = tl['g0']
        add(sparkle(1.4, 12, seed=int(g0)), g0 + 0.1, 0.05, 0.3)
        add(whoosh(1.2, 250, 3000, peak=0.8), g0 + 3.0, 0.05, -0.3)
        add(sparkle(1.4, 22, 4000, 10000, seed=int(g0) + 1), g0 + 3.1, 0.05, 0.3)
        add(whoosh(0.6, 3500, 250, peak=0.25), g0 + 4.55, 0.05, 0.2)
        add(whoosh(0.9, 400, 3000, peak=0.6), g0 + 5.05, 0.05, -0.4)
        add(whoosh(0.7, 600, 2500, peak=0.5), g0 + 5.8, 0.03, 0.2)
        for k, f in enumerate((1760, 2093, 2637, 3136)):
            add(click(f, 0.04, 0.2), g0 + 6.8 + 0.07 * k, 0.035, -0.6 + 0.4 * k)
        for e in tl['events']:
            g = e['g']
            add(whoosh(0.4, 900, 6000, peak=0.35, q=1.4), g - 0.6, 0.035, 0.6)
            add(click(2200, 0.03, 0.3), g - 0.48, 0.03, 0.6)
            if e['zoom'] > 0:
                add(whoosh(0.85, 180, 1400, peak=0.7, q=1.1), g - 0.6, 0.04 + 0.09 * e['zoom'], 0.25)
            if e['cat'] != '开端':
                add(click(2900, 0.025, 0.2), g + 0.03, 0.03, 0.3)
                add(click(3900, 0.02, 0.2), g + 0.11, 0.025, 0.35)
            if e['bracket_g'] is not None:
                add(whoosh(0.4, 2500, 600, peak=0.3, q=1.6), e['bracket_g'], 0.03, 0.35)
                add(click(1600, 0.04, 0.3), e['bracket_g'] + 0.42, 0.03, 0.35)
        for m in tl['milestones']:
            add(sparkle(2.0, 36, 4000, 11000, seed=int(m['g'] * 10)), m['g'], 0.07, -0.2)
        for er in tl['eras']:
            add(whoosh(1.1, 150, 1800, peak=0.55), er['g'] - 0.5, 0.06, -0.6)
        # ending: pull back, overview labels, summary lines
        add(whoosh(3.2, 120, 1500, peak=0.85), g0 + tl['end_t0'], 0.06, 0.0)
        for k in range(9):
            add(click(2600 + 200 * (k % 3), 0.03, 0.3), g0 + tl['end_t1'] - 1.0 + 0.09 * k, 0.022, -0.5 + 0.1 * k)
        add(click(1800, 0.05, 0.3), g0 + tl['sum_t'] - 1.0, 0.035, -0.6)
        add(click(1400, 0.05, 0.3), g0 + tl['sum_t'] - 0.6, 0.035, -0.6)
        add(sparkle(2.2, 30, 4000, 11000, seed=int(g0) + 7), g0 + tl['sum_t'], 0.06, -0.3)
        add(whoosh(1.5, 200, 2000, peak=0.4), g0 + tl['sum_t'] + 1.0, 0.035, 0.3)
    # finale
    g0 = S.seg_start('finale')
    add(whoosh(2.8, 150, 2500, peak=0.85), g0 + 0.3, 0.05, 0.0)
    for k in range(2):
        add(click(2600 + 300 * k, 0.03, 0.3), g0 + 1.1 + 0.5 * k, 0.025, 0.3)
    add(click(1800, 0.05, 0.3), g0 + 3.0, 0.035, 0.4)
    add(whoosh(1.2, 300, 2400, peak=0.5), g0 + 3.6, 0.035, -0.2)
    add(sparkle(2.5, 40, 4000, 11000, seed=900), g0 + 6.0, 0.06, -0.3)
    st = np.stack([L, R], axis=1)
    wavfile.write(os.path.join(OUT, 'sfx.wav'), SR, (np.clip(st, -1, 1) * 32767).astype(np.int16))
    print('sfx peak', np.max(np.abs(st)))


if __name__ == '__main__':
    main()
