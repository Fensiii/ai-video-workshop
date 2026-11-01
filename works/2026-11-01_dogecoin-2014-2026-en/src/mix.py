"""Master for YouTube: score + SFX -> glue compression, tone shaping, look-ahead limiter,
-14 LUFS integrated / <= -1.2 dBTP (YouTube normalises playback to about -14 LUFS).
Writes out/mix_<asset>.wav.
"""
import os
import re
import subprocess

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'out')
SR = 48000
SFX_GAIN = float(os.environ.get('SFX_GAIN', 0.9))   # 0 -> music-only master
TARGET_LUFS = -14.0
CEIL_DBTP = -1.2
ASSET = os.environ.get('ASSET', 'xrp')


def read(path):
    sr, x = wavfile.read(path)
    assert sr == SR
    return x.astype(np.float64).T / 32768.0


def compress(x, thr_db=-20.0, ratio=2.4, att=0.015, rel=0.25, blk=48):
    """feed-forward RMS compressor on the stereo-linked level, 1 ms control resolution"""
    lvl = np.sqrt(np.mean(x ** 2, axis=0))
    nb = len(lvl) // blk
    rms = np.sqrt(np.mean(lvl[:nb * blk].reshape(nb, blk) ** 2, axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    target = np.where(db > thr_db, thr_db + (db - thr_db) / ratio, db) - db  # <= 0
    a_att = np.exp(-blk / (att * SR))
    a_rel = np.exp(-blk / (rel * SR))
    g = np.zeros(nb)
    cur = 0.0
    for i in range(nb):
        t = target[i]
        a = a_att if t < cur else a_rel
        cur = a * cur + (1 - a) * t
        g[i] = cur
    gs = np.interp(np.arange(x.shape[1]), np.arange(nb) * blk + blk / 2, g)
    return x * (10 ** (gs / 20))[None, :]


def shelf(x, fc, gain_db, kind):
    """simple shelving via parallel filtered copy"""
    sos = butter(2, fc, kind, fs=SR, output='sos')
    band = sosfilt(sos, x, axis=1)
    return x + band * (10 ** (gain_db / 20) - 1)


def limiter(x, ceil_lin, look=0.006, win=0.012):
    pk = np.max(np.abs(x), axis=0)
    pkenv = maximum_filter1d(pk, size=int(look * SR))
    graw = np.minimum(1.0, ceil_lin / (pkenv + 1e-12))
    w = int(win * SR)
    g = uniform_filter1d(minimum_filter1d(graw, size=2 * w), size=w)
    g = np.minimum(g, graw)
    return x * g[None, :]


def loudness(path):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+([-\d.]+) LUFS', r)[-1])
    tp = float(re.findall(r'Peak:\s+([-\d.]+) dBFS', r)[-1])
    lra = float(re.findall(r'LRA:\s+([-\d.]+) LU', r)[-1])
    return i, tp, lra


def write(path, x):
    wavfile.write(path, SR, (np.clip(x, -1, 1).T * 32767).astype(np.int16))


def main():
    music = read(os.path.join(OUT, f'music_{ASSET}.wav'))
    sfx = read(os.path.join(OUT, f'sfx_{ASSET}.wav'))
    n = min(music.shape[1], sfx.shape[1])
    music = compress(music[:, :n])
    mix = music + SFX_GAIN * sfx[:, :n]
    mix = shelf(mix, 90, -1.5, 'low')       # tame the stacked low end (basses, taiko, booms)
    mix = shelf(mix, 7000, 2.5, 'high')     # a little air on top of the darker samples
    tmp = os.path.join(OUT, f'mix_tmp_{ASSET}.wav')
    gain_db = 0.0
    for it in range(3):
        y = mix * 10 ** (gain_db / 20)
        y = limiter(y, 10 ** ((CEIL_DBTP - 1.1) / 20))   # margin for inter-sample peaks
        write(tmp, y)
        i, tp, lra = loudness(tmp)
        print(f'iter {it}: gain {gain_db:+.2f} dB -> I {i:.2f} LUFS, TP {tp:.2f} dBTP, LRA {lra:.1f}')
        if abs(i - TARGET_LUFS) < 0.15 and tp <= CEIL_DBTP:
            break
        gain_db += TARGET_LUFS - i
    fade = np.clip((n - np.arange(n)) / (0.05 * SR), 0, 1)
    y = y * fade[None, :]
    name = f'mix_{ASSET}.wav' if SFX_GAIN > 0 else f'score_{ASSET}.wav'
    write(os.path.join(OUT, name), y)
    os.remove(tmp)
    print('final', name, loudness(os.path.join(OUT, name)))


if __name__ == '__main__':
    main()
