"""Epic orchestral score for one standalone English video (ASSET=xrp|doge), built from sampled instruments.

* Samples: FluidR3_GM soundfont by Frank Wen (CC BY 3.0) as pre-rendered by gleitz/midi-js-soundfonts,
  one file per note, decoded once into samples/npz_fl/<instrument>.npz (see setup.sh).
  (CC BY, not the CC BY-SA MusyngKite set, so the YouTube upload only needs a credit line.)
* 120 BPM, 4/4 -> one bar = 2 s. Every picture event sits on a beat, so impacts are locked to it.
* Keys: opening + XRP act in D minor, DOGE act in E minor (a whole step of lift), finale back to D
  and resolving to D major.
* Arrangement is driven by an energy curve per act (market mood) plus event hits:
  crashes -> braam / gap before the hit, peaks -> tutti + choir, milestones -> glockenspiel sparkle.

Writes out/music.wav (score only). sfx.py adds the UI sound effects, mix.py masters both.
"""
import json
import math
import os

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt

import assets as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSET = os.environ.get('ASSET', 'xrp')
NPZ = os.path.join(ROOT, 'samples', 'npz_fl')
WORK = os.path.join(ROOT, 'work')
OUT = os.path.join(ROOT, 'out')
os.makedirs(OUT, exist_ok=True)

SR = 48000
TOTAL = S.DURATION
N = int((TOTAL + 0.5) * SR)
BEAT = 0.5
BAR = 2.0
NBARS = int(round(TOTAL / BAR))
RNG = np.random.default_rng(2026)

# ----------------------------------------------------------------------------
# sample library
# ----------------------------------------------------------------------------
NAMES = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
PC = {n: i for i, n in enumerate(NAMES)}
PC.update({'C#': 1, 'D#': 3, 'F#': 6, 'G#': 8, 'A#': 10})
SUSTAIN = {'string_ensemble_1', 'cello', 'contrabass', 'choir_aahs', 'french_horn', 'trombone', 'brass_section',
           'tuba', 'tremolo_strings', 'synth_strings_1', 'violin', 'voice_oohs', 'trumpet'}
_LIB = {}
CAL = {}


def nname(m):
    return f'{NAMES[m % 12]}{m // 12 - 1}'


def lib(inst):
    if inst not in _LIB:
        z = np.load(os.path.join(NPZ, inst + '.npz'))
        _LIB[inst] = {k: z[k].astype(np.float32) for k in z.files}
        keys = sorted(_LIB[inst], key=lambda k: (int(k[-1]), PC[k[:-1]]))
        ref = _LIB[inst][keys[len(keys) // 2]]
        if inst in SUSTAIN:
            seg = ref[int(0.3 * SR):int(1.5 * SR)]
        else:
            seg = ref[:int(0.25 * SR)]
        CAL[inst] = 0.1 / (np.sqrt(np.mean(seg ** 2)) + 1e-9)
    return _LIB[inst]


def sample(inst, m):
    L = lib(inst)
    k = nname(m)
    if k in L:
        return L[k]
    for d in (1, -1, 2, -2, 3, -3, 4, -4, 5, -5, 6, -6, 7, -7):
        k2 = nname(m - d)
        if k2 in L:
            x = L[k2]
            ratio = 2 ** (d / 12)
            idx = np.arange(0, len(x) - 1, ratio)
            return np.interp(idx, np.arange(len(x)), x).astype(np.float32)
    raise KeyError((inst, m))


def extend(x, n):
    """loop the steady part (0.9 s .. end) with equal-power crossfades until length n"""
    if len(x) >= n:
        return x[:n]
    a = int(0.9 * SR)
    b = len(x) - int(0.05 * SR)
    loop = x[a:b]
    xf = int(0.3 * SR)
    fi = np.sin(np.linspace(0, math.pi / 2, xf)) ** 2
    fo = 1 - fi
    out = x[:b].copy()
    while len(out) < n:
        tail = out[-xf:] * np.sqrt(fo) + loop[:xf] * np.sqrt(fi)
        out = np.concatenate([out[:-xf], tail, loop[xf:]])
    return out[:n]

# ----------------------------------------------------------------------------
# buses
# ----------------------------------------------------------------------------
BUSES = ('str', 'low', 'brs', 'chr', 'prc', 'key', 'fx')
BUS = {b: np.zeros((2, N), np.float32) for b in BUSES}
SEND = {'str': 0.45, 'low': 0.18, 'brs': 0.35, 'chr': 0.55, 'prc': 0.22, 'key': 0.5, 'fx': 0.3}
BUS_GAIN = {'str': 1.0, 'low': 0.95, 'brs': 0.9, 'chr': 0.8, 'prc': 1.0, 'key': 0.7, 'fx': 0.9}


def put(bus, sig, t0, pan=0.0):
    i0 = int(round(t0 * SR))
    if i0 >= N or len(sig) == 0:
        return
    if i0 < 0:
        sig = sig[-i0:]
        i0 = 0
    n = min(len(sig), N - i0)
    a = (max(-1.0, min(1.0, pan)) + 1) * math.pi / 4
    BUS[bus][0, i0:i0 + n] += sig[:n] * math.cos(a)
    BUS[bus][1, i0:i0 + n] += sig[:n] * math.sin(a)


_SOS = {}


def lowpass(x, fc, order=1):
    k = (int(fc), order, 'low')
    if k not in _SOS:
        _SOS[k] = butter(order, min(fc, SR * 0.45), 'low', fs=SR, output='sos')
    return sosfilt(_SOS[k], x)


def highpass(x, fc, order=2):
    k = (int(fc), order, 'high')
    if k not in _SOS:
        _SOS[k] = butter(order, fc, 'high', fs=SR, output='sos')
    return sosfilt(_SOS[k], x)


def bandpass(x, lo, hi, order=2):
    k = (int(lo), int(hi), order, 'band')
    if k not in _SOS:
        _SOS[k] = butter(order, [lo, hi], 'band', fs=SR, output='sos')
    return sosfilt(_SOS[k], x)


def note(bus, inst, m, t0, dur=0.0, vel=0.8, pan=0.0, att=0.0, rel=0.3, gain=1.0, tone=None, human=0.006):
    """play one sampled note. sustained instruments last dur (+release); percussive ones ring out."""
    if vel <= 0.01:
        return
    x = sample(inst, int(m))
    if inst in SUSTAIN or dur > 0:
        n = int((max(dur, 0.05) + rel) * SR)
        x = extend(x, n) if inst in SUSTAIN else x[:n]
        x = np.array(x, dtype=np.float32)
        nd = min(int(max(dur, 0.05) * SR), len(x))
        nr = len(x) - nd
        if nr > 0:
            x[nd:] *= np.cos(np.linspace(0, math.pi / 2, nr)) ** 2
    else:
        x = np.array(x, dtype=np.float32)
    if att > 0:
        na = min(int(att * SR), len(x))
        x[:na] *= np.sin(np.linspace(0, math.pi / 2, na)) ** 2
    if tone is None and inst in ('brass_section', 'trombone', 'french_horn', 'string_ensemble_1', 'choir_aahs', 'tuba'):
        tone = 900 + 7000 * vel ** 2
    if tone is not None:
        x = lowpass(x, tone, 1)
    jitter = RNG.normal(0, human) if human > 0 else 0.0
    put(bus, x * (gain * CAL[inst] * vel ** 1.5), t0 + jitter, pan)

# ----------------------------------------------------------------------------
# synthesised elements
# ----------------------------------------------------------------------------

def tt(d):
    return np.arange(int(d * SR)) / SR


def norm(x):
    return x / (np.max(np.abs(x)) + 1e-9)


def boom_sig(dur=2.6, f0=90, f1=34, tail=0.8):
    t = tt(dur)
    f = f1 + (f0 - f1) * np.exp(-t / 0.10)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / tail)
    click = lowpass(RNG.standard_normal(len(t)), 2500, 2) * np.exp(-t / 0.012) * 0.7
    rum = lowpass(RNG.standard_normal(len(t)), 140, 4) * np.exp(-t / (tail * 1.3)) * 2.2
    s = body + click + rum
    s *= np.minimum(1, t / 0.003)
    return norm(s).astype(np.float32)


def crash_sig(dur=3.2, decay=1.1):
    t = tt(dur)
    x = RNG.standard_normal(len(t))
    y = highpass(x, 3000, 2) * 0.6
    for lo, hi, g in ((3300, 3900, 0.9), (5000, 6100, 0.8), (7400, 8600, 0.6), (10000, 12500, 0.5)):
        y += bandpass(x, lo, hi, 2) * g
    env = np.exp(-t / decay) * (1 - np.exp(-t / 0.0015)) + 0.6 * np.exp(-t / 0.05)
    return (norm(y * env) * 0.9).astype(np.float32)


def riser_sig(dur=2.0, f0=200, f1=5000):
    n = int(dur * SR)
    t = np.arange(n) / SR
    x = RNG.standard_normal(n)
    out = np.zeros(n)
    blk = 512
    zi = None
    for b in range(0, n, blk):
        u = (b / n) ** 1.6
        fc = f0 * (f1 / f0) ** u
        sos = butter(2, [fc / 1.4, min(fc * 1.4, SR * 0.45)], 'band', fs=SR, output='sos')
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        y, zi = sosfilt(sos, x[b:b + blk], zi=zi)
        out[b:b + len(y)] = y
    e = (t / dur) ** 2.4
    return norm(out * e).astype(np.float32)


def whoosh_sig(dur=1.0, f0=150, f1=2000):
    n = int(dur * SR)
    t = np.arange(n) / n
    x = RNG.standard_normal(n)
    out = np.zeros(n)
    blk = 512
    zi = None
    for b in range(0, n, blk):
        fc = f0 * (f1 / f0) ** (b / n)
        sos = butter(2, [fc / 1.5, min(fc * 1.5, SR * 0.45)], 'band', fs=SR, output='sos')
        if zi is None:
            zi = np.zeros((sos.shape[0], 2))
        y, zi = sosfilt(sos, x[b:b + blk], zi=zi)
        out[b:b + len(y)] = y
    e = np.where(t < 0.7, (t / 0.7) ** 2, ((1 - t) / 0.3) ** 1.5)
    return norm(out * e).astype(np.float32)


BOOM = boom_sig()
BOOM_S = boom_sig(1.8, 110, 45, 0.45)
CRASH = crash_sig()
CRASH_R = crash_sig()
CRASH_S = crash_sig(2.0, 0.6)
CRASH_SR = crash_sig(2.0, 0.6)


def boom(t, v=1.0, small=False):
    put('fx', (BOOM_S if small else BOOM) * 0.55 * v, t, 0.0)


def crash(t, v=1.0, small=False):
    s, s2 = (CRASH_S, CRASH_SR) if small else (CRASH, CRASH_R)
    put('prc', s * 0.16 * v, t, -0.55)
    put('prc', s2 * 0.14 * v, t + 0.011, 0.55)


def reverse_cymbal(t_hit, v=1.0):
    x = sample('reverse_cymbal', 62)
    env = np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, 'same'))
    pk = int(np.argmax(env))
    seg = np.array(x[:pk + int(0.02 * SR)], dtype=np.float32)
    lib('reverse_cymbal')
    put('prc', seg * CAL['reverse_cymbal'] * 0.55 * v, t_hit - pk / SR, -0.2)
    put('prc', seg * CAL['reverse_cymbal'] * 0.45 * v, t_hit - pk / SR + 0.007, 0.3)


def riser(t_hit, dur=2.0, v=1.0):
    put('fx', riser_sig(dur) * 0.10 * v, t_hit - dur, 0.0)

# ----------------------------------------------------------------------------
# harmony helpers
# ----------------------------------------------------------------------------

def chord_pcs(ch):
    r = PC[ch[0]]
    third = 3 if ch[1] == 'm' else 4
    return r, (r + third) % 12, (r + 7) % 12


def pick(pc, lo, hi):
    for m in range(lo, hi + 1):
        if m % 12 == pc:
            return m
    raise ValueError((pc, lo, hi))


def bass_note(ch):
    return pick(chord_pcs(ch)[0], 33, 44)


def pad_voicing(ch):
    r, th, fi = chord_pcs(ch)
    r3 = pick(r, 48, 59)
    return [r3, r3 + 7, r3 + 12, pick(th, 60, 71)]


def choir_voicing(ch):
    r, th, fi = chord_pcs(ch)
    return [pick(r, 62, 73), pick(th, 62, 73), pick(fi, 62, 73)]


def horn_voicing(ch):
    r, th, fi = chord_pcs(ch)
    rr = pick(r, 50, 61)
    return [rr, rr + 7]


def bone_voicing(ch):
    r, th, fi = chord_pcs(ch)
    rr = pick(r, 43, 54)
    return [rr, pick(th, rr + 1, rr + 12), rr + 7]


def violin_tones(ch):
    r, th, fi = chord_pcs(ch)
    rr = pick(r, 72, 83)
    return [rr, pick(th, rr + 1, rr + 12), pick(fi, rr + 1, rr + 12), rr + 12]


def key_chords(key, kind):
    """D minor: heroic i VI III VII, dark i VI iv V. key = tonic pitch-class name."""
    k = PC[key]

    def nm(off, q):
        return (NAMES[(k + off) % 12], q)
    if kind == 'heroic':
        return [nm(0, 'm'), nm(8, 'M'), nm(3, 'M'), nm(10, 'M')]
    return [nm(0, 'm'), nm(8, 'M'), nm(5, 'm'), nm(7, 'M')]

# melody: heroic 8-bar theme relative to the tonic (D -> 0), (start beat, beats, semitone offset)
THEME = [
    [(0, 3, 12), (3, 1, 14)],
    [(0, 3, 15), (3, 1, 12)],
    [(0, 2, 10), (2, 2, 15)],
    [(0, 4, 14)],
    [(0, 3, 19), (3, 1, 17)],
    [(0, 2, 15), (2, 2, 12)],
    [(0, 2, 10), (2, 1, 15), (3, 1, 19)],
    [(0, 4, 17)],
]
# dark 4-bar motif (i VI iv V), offsets from tonic
DARK = [
    [(0, 4, 7)],
    [(0, 2, 8), (2, 2, 7)],
    [(0, 4, 5)],
    [(0, 2, 7), (2, 2, 11)],
]

# ----------------------------------------------------------------------------
# score plan: per bar chord / energy / mode / flags
# ----------------------------------------------------------------------------
TL = json.load(open(os.path.join(WORK, f'timeline_{ASSET}.json')))
KEY = {'xrp': 'D', 'doge': 'E'}[ASSET]

# Energy (market mood) and mode keyframes, written against the earlier 94-s acts and mapped onto
# this video's event times (piecewise linear between the matching events and milestones).
OLD = {
    'xrp': dict(ev=[8, 11, 13, 15, 19, 22, 27, 29, 33, 36, 40, 44, 47, 51, 55, 58, 61, 65, 68, 70, 74, 77, 80, 83],
                ms=[10, 20, 25], end=86),
    'doge': dict(ev=[8, 11, 15, 19, 24, 28, 31, 34, 37, 40, 43, 48, 52, 55, 59, 62, 65, 69, 72, 76, 79, 83],
                 ms=[22, 46], end=86),
}
ENERGY_OLD = {
    'xrp': [(8, 0.45), (10.5, 0.42), (11, 0.55), (13, 0.42), (15, 0.32), (18, 0.42), (19, 0.72), (22, 0.82),
            (25, 0.9), (27, 1.0), (28.5, 0.72), (29, 0.55), (33, 0.45), (36, 0.4), (38, 0.5), (39.5, 0.6),
            (40, 0.28), (41.5, 0.5), (42.5, 0.7), (44, 0.92), (46.5, 0.62), (47, 0.48), (51, 0.36), (54.5, 0.45),
            (55, 0.72), (58, 0.62), (61, 0.78), (65, 0.9), (68, 0.95), (70, 0.95), (74, 1.0), (75.5, 0.75),
            (77, 0.6), (80, 0.55), (83, 0.45), (86, 0.4)],
    'doge': [(8, 0.45), (11, 0.45), (13, 0.36), (15, 0.3), (18, 0.45), (19, 0.68), (22, 0.86), (24, 0.96),
             (25.5, 0.62), (28, 0.5), (30.5, 0.42), (31, 0.42), (34, 0.62), (37, 0.72), (39.5, 0.82), (40, 1.0),
             (43, 0.9), (46, 0.95), (48, 1.0), (52, 1.0), (53.5, 0.72), (55, 0.45), (59, 0.62), (61.5, 0.5),
             (62, 0.4), (65, 0.56), (68.5, 0.72), (69, 0.82), (72, 0.96), (73.5, 0.72), (76, 0.56), (79, 0.5),
             (83, 0.4), (86, 0.4)],
}
MODES_OLD = {
    'xrp': [(0, 'heroic'), (8, 'dark'), (19, 'heroic'), (27.5, 'dark'), (41.5, 'heroic'), (46.5, 'dark'),
            (55, 'heroic'), (75, 'dark')],
    'doge': [(0, 'heroic'), (8, 'dark'), (19, 'heroic'), (25, 'dark'), (33, 'heroic'), (53.5, 'dark'),
             (68, 'heroic'), (74, 'dark')],
}


def _remap():
    o = OLD[ASSET]
    xs = [0.0] + o['ev'] + o['ms'] + [o['end']]
    ys = [0.0] + [e['t'] for e in TL['events']] + [m['t'] for m in TL['milestones']] + [TL['t_end']]
    assert len(xs) == len(ys), (len(xs), len(ys))
    pairs = sorted(zip(xs, ys))
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    assert all(b > a for a, b in zip(ys, ys[1:])), 'event order changed'

    def f(t):
        if t >= xs[-1]:
            return ys[-1] + (t - xs[-1])
        return float(np.interp(t, xs, ys))
    return f


REMAP = _remap()
ENERGY = [(REMAP(t), e) for t, e in ENERGY_OLD[ASSET]]
MODES = [(REMAP(t), m) for t, m in MODES_OLD[ASSET]] + [(TL['t_end'], 'outro')]
_k = PC[KEY]
OUTRO_CHORDS = [(NAMES[_k], 'm'), (NAMES[(_k + 8) % 12], 'M'), (NAMES[(_k + 3) % 12], 'M'), (NAMES[_k], 'M')]


def energy_at(lt):
    ks = ENERGY
    if lt <= ks[0][0]:
        return ks[0][1]
    for (t0, e0), (t1, e1) in zip(ks, ks[1:]):
        if t0 <= lt <= t1:
            return e0 + (e1 - e0) * (lt - t0) / max(t1 - t0, 1e-6)
    return ks[-1][1]


def mode_at(lt):
    m = MODES[0][1]
    for t0, mm in MODES:
        if lt >= t0:
            m = mm
    return m


def build_plan():
    plan = []
    t_start, t_end = TL['t_start'], TL['t_end']
    nb0 = int(round(t_start / BAR))
    for b in range(NBARS):
        g = b * BAR
        d = dict(bar=b, g=g, E=0.5, mode='heroic', key=KEY, section='', asset=ASSET, lb=b)
        if g < t_start:
            d.update(section='intro', chord=key_chords(KEY, 'heroic')[b % 4], E=0.3 + 0.12 * b)
        elif g < t_end:
            mode = mode_at(g + 0.25)
            ph = (b - nb0) % 4
            E = max(energy_at(g + x) for x in (0.0, 0.5, 1.0, 1.5))
            d.update(section='chart', mode=mode, chord=key_chords(KEY, mode)[ph], E=E,
                     theme_bar=(b - nb0) % 8, ph=ph)
        else:
            ob = int(round((g - t_end) / BAR))
            d.update(section='outro', chord=OUTRO_CHORDS[min(ob, 3)], E=0.5, ob=ob)
        plan.append(d)
    return plan


PLAN = build_plan()


def bar_at(g):
    return PLAN[min(max(int(g // BAR), 0), NBARS - 1)]


def chord_at(g):
    return bar_at(g)['chord']

# ----------------------------------------------------------------------------
# events -> hits, gaps (pre-hit silence)
# ----------------------------------------------------------------------------
HITS = []      # (t, kind, strength)
GAPS = []      # (t0, t1) rhythmic layers silent


def collect_hits():
    for e in TL['events']:
        g, cat = e['t'], e['cat']
        if cat == '开端':
            HITS.append((g, 'start', 0.9))
        elif e['black_swan'] and e['negative']:
            HITS.append((g, 'braam', 1.0))
            GAPS.append((g - 0.5, g))
        elif e['black_swan'] and e['positive']:
            HITS.append((g, 'tutti', 1.0))
            GAPS.append((g - 0.5, g))
        elif cat in ('顶点', '新高'):
            HITS.append((g, 'tutti', 0.95 if cat == '顶点' else 0.85))
            GAPS.append((g - 0.5, g))
        elif e['negative']:
            HITS.append((g, 'braam', 0.8 if e['shake'] >= 12 else 0.68))
        elif e['positive'] or e.get('value', '').startswith('+'):
            HITS.append((g, 'stab', 0.85 if e['shake'] >= 8 else 0.75))
        else:
            HITS.append((g, 'info', 0.75))
    for m in TL['milestones']:
        HITS.append((m['t'], 'milestone', 0.8))
    HITS.append((0.0, 'chapter', 1.0))
    HITS.append((TL['sum_t'], 'summary', 0.9))
    HITS.sort()


collect_hits()


def in_gap(g):
    return any(a <= g < b for a, b in GAPS)


def hit_near(g, kinds, win=0.26):
    return any(abs(h - g) < win and k in kinds for h, k, _ in HITS)

# ----------------------------------------------------------------------------
# layers
# ----------------------------------------------------------------------------

def gate(E, thr, width=0.15):
    return max(0.0, min(1.0, (E - thr) / width))


def layer_pads(d):
    g, ch, E = d['g'], chord_at(d['g']), d['E']
    if d['section'] == 'finale':
        return
    v = 0.32 + 0.42 * E
    for i, m in enumerate(pad_voicing(ch)):
        note('str', 'string_ensemble_1', m, g, BAR + 0.05, v, pan=-0.35 + 0.23 * i, att=0.12, rel=0.55)
    # dark colour: tremolo strings in the bear phases
    if d.get('mode') == 'dark' and d['section'] == 'chart':
        r, th, fi = chord_pcs(ch)
        for m in (pick(fi, 64, 75), pick(r, 69, 80)):
            note('str', 'tremolo_strings', m, g, BAR, 0.32 + 0.25 * E, pan=0.3, att=0.3, rel=0.5)


def layer_bass(d):
    """low string ostinato: 8ths, 16ths at high energy (contrabass), pizzicato for low-energy DOGE"""
    g, E = d['g'], d['E']
    if d['section'] not in ('chart', 'intro', 'finale'):
        return
    ch = chord_at(g)
    r = bass_note(ch)
    if d['section'] == 'intro' and d['lb'] < 2:
        return
    sixteen = E >= 0.78
    step = 0.125 if sixteen else 0.25
    nsteps = int(BAR / step)
    acc8 = [1.0, 0.55, 0.72, 0.55, 0.92, 0.55, 0.72, 0.6]
    for k in range(nsteps):
        t = g + k * step
        if in_gap(t):
            continue
        ch_k = chord_at(t)
        rk = bass_note(ch_k)
        a = acc8[(k // 2) % 8] if sixteen else acc8[k % 8]
        if sixteen and k % 2 == 1:
            a *= 0.8
        m = rk + (12 if (k % 8 in (3, 7) and not sixteen) or (sixteen and k % 16 in (6, 14)) else 0)
        v = (0.45 + 0.5 * E) * a
        if d['asset'] == 'doge' and E < 0.5 and d['section'] == 'chart':
            note('low', 'pizzicato_strings', m + 12, t, 0, v * 0.9, pan=0.25)
            continue
        note('low', 'contrabass', m, t, step * 0.8, v, pan=0.28, rel=0.07, human=0.003)
        if E >= 0.6:
            note('low', 'cello', m + 12, t, step * 0.8, v * 0.55 * gate(E, 0.6), pan=0.18, rel=0.06, human=0.003)


def layer_violins(d):
    g, E = d['g'], d['E']
    if d['section'] != 'chart' or E < 0.62:
        return
    gv = gate(E, 0.62, 0.2)
    pat = [0, 2, 1, 2, 0, 2, 1, 2, 0, 2, 1, 3, 1, 2, 0, 2]
    for k in range(16):
        t = g + k * 0.125
        if in_gap(t):
            continue
        tones = [m - 12 for m in violin_tones(chord_at(t))]
        v = (0.38 + 0.3 * (k % 4 == 0)) * gv * (0.6 + 0.4 * E)
        note('str', 'synth_strings_1', tones[pat[k]], t, 0.1, v * 0.85, pan=-0.45, rel=0.05, human=0.003)
        if k % 2 == 0:
            note('str', 'pizzicato_strings', tones[pat[k]], t, 0, v * 0.7, pan=-0.3, human=0.003)


def layer_brass(d):
    g, E, ch = d['g'], d['E'], chord_at(d['g'])
    if d['section'] not in ('chart', 'finale'):
        return
    if E >= 0.55:
        for m in horn_voicing(ch):
            note('brs', 'french_horn', m, g, BAR - 0.05, (0.35 + 0.45 * E) * gate(E, 0.55), pan=-0.2, att=0.05, rel=0.4)
    if E >= 0.75:
        for m in bone_voicing(ch):
            note('brs', 'trombone', m, g, BAR - 0.1, (0.35 + 0.5 * E) * gate(E, 0.75), pan=0.25, rel=0.35)
    if E >= 0.85:
        note('low', 'tuba', bass_note(ch), g, BAR - 0.1, 0.6 * gate(E, 0.85), pan=0.1, rel=0.3)


def layer_choir(d):
    g, E, ch = d['g'], d['E'], chord_at(d['g'])
    if d['section'] != 'chart' or E < 0.8:
        return
    for i, m in enumerate(choir_voicing(ch)):
        note('chr', 'choir_aahs', m, g, BAR + 0.1, (0.4 + 0.4 * E) * gate(E, 0.8, 0.12), pan=-0.5 + 0.5 * i, att=0.08, rel=0.6)


def layer_melody(d):
    g, E = d['g'], d['E']
    if d['section'] != 'chart':
        return
    tonic = PC[d['key']]
    base = pick(tonic, 50, 61)        # D3 / E3
    if d['mode'] == 'heroic' and E >= 0.8:
        gm = gate(E, 0.8, 0.12)
        for sb, nb, off in THEME[d['theme_bar']]:
            t = g + sb * BEAT
            dur = nb * BEAT
            note('brs', 'french_horn', base + off, t, dur - 0.03, 0.85 * gm, pan=-0.1, att=0.03, rel=0.25)
            if E >= 0.9:   # violins double an octave up at the climaxes
                note('str', 'string_ensemble_1', base + off + 12, t, dur, 0.55 * gate(E, 0.9, 0.08), pan=-0.3, rel=0.3)
    elif d['mode'] == 'dark' and 0.4 <= E < 0.8:
        for sb, nb, off in DARK[d['ph']]:
            t = g + sb * BEAT
            note('str', 'cello', base + off - 12 + 12, t, nb * BEAT, 0.55 + 0.3 * E, pan=0.2, att=0.05, rel=0.4)


TAIKO_LO, TAIKO_MID, TAIKO_HI = 38, 45, 52
GROOVE = {
    1: [(0, 'lo', 1.0), (4, 'lo', 0.8), (6, 'mid', 0.6), (7, 'mid', 0.5)],
    2: [(0, 'lo', 1.0), (2, 'mid', 0.6), (3, 'mid', 0.5), (4, 'lo', 0.9), (6, 'mid', 0.7), (7, 'hi', 0.6)],
    3: [(0, 'lo', 1.0), (1, 'hi', 0.5), (2, 'mid', 0.7), (3, 'lo', 0.8), (4, 'lo', 1.0), (5, 'hi', 0.5),
        (6, 'mid', 0.8), (7, 'hi', 0.7)],
}


def layer_drums(d):
    g, E = d['g'], d['E']
    if d['section'] not in ('chart', 'finale'):
        return
    lvl = 3 if E >= 0.85 else 2 if E >= 0.65 else 1 if E >= 0.45 else 0
    if lvl == 0:
        # heartbeat pulse in the quiet stretches
        for k in (0, 4):
            t = g + k * 0.25
            if not in_gap(t):
                note('prc', 'taiko_drum', TAIKO_LO, t, 0, 0.42, pan=0.0)
        return
    pitch = {'lo': TAIKO_LO, 'mid': TAIKO_MID, 'hi': TAIKO_HI}
    for pos, p, v in GROOVE[lvl]:
        t = g + pos * 0.25
        if in_gap(t):
            continue
        note('prc', 'taiko_drum', pitch[p], t, 0, v * (0.55 + 0.45 * E), pan={'lo': 0.0, 'mid': -0.3, 'hi': 0.35}[p])
        if p == 'lo':
            note('prc', 'taiko_drum', pitch[p] - 5, t + 0.004, 0, v * 0.5 * E, pan=0.1)
    # fill on the last beat of every 4th bar at high energy
    if lvl >= 2 and d.get('ph', 0) == 3:
        for k in range(4):
            t = g + 1.5 + k * 0.125
            if not in_gap(t):
                note('prc', 'taiko_drum', TAIKO_HI - 2 * k, t, 0, (0.5 + 0.12 * k) * E, pan=0.3 - 0.2 * k)
    # timpani on the downbeat
    if E >= 0.5 and not in_gap(g):
        note('prc', 'timpani', bass_note(chord_at(g)) + 12, g, 0, 0.55 + 0.35 * E, pan=0.15)


def layer_celesta(d):
    """XRP flavour: crystalline arpeggio in the intro and the quiet stretches"""
    g, E = d['g'], d['E']
    if d['asset'] != 'xrp' or not (d['section'] == 'intro' or (d['section'] == 'chart' and E < 0.5)):
        return
    r, th, fi = chord_pcs(chord_at(g))
    rr = pick(r, 74, 85)
    arp = [rr, pick(fi, rr, rr + 11), pick(th, rr + 1, rr + 12), pick(fi, rr, rr + 11)]
    for k in range(8):
        t = g + k * 0.25
        if in_gap(t):
            continue
        note('key', 'celesta', arp[k % 4] + (12 if k == 4 else 0), t, 0, 0.42 if k % 2 == 0 else 0.32, pan=0.4)


def layer_pizz(d):
    """DOGE flavour: bouncy pizzicato + glockenspiel in the intro"""
    g = d['g']
    if d['asset'] != 'doge' or d['section'] != 'intro':
        return
    r, th, fi = chord_pcs(chord_at(g))
    rr = pick(r, 52, 63)
    pat = [(0, rr, 0.8), (0.5, pick(fi, rr, rr + 11), 0.6), (0.75, rr + 12, 0.55), (1.0, pick(th, rr + 1, rr + 12), 0.7),
           (1.5, pick(fi, rr, rr + 11), 0.6), (1.75, rr + 12, 0.5)]
    for sb, m, v in pat:
        note('key', 'pizzicato_strings', m, g + sb, 0, v, pan=-0.3)
    if d['lb'] in (1, 3):
        for k, m in enumerate((rr + 24, pick(fi, rr + 24, rr + 35), rr + 36)):
            note('key', 'glockenspiel', m, g + 1.0 + 0.125 * k, 0, 0.35, pan=0.45)


def layer_intro_build(d):
    g = d['g']
    if d['section'] != 'intro':
        return
    lb = d['lb']
    if lb >= 2:   # taiko pulses that grow into the chart start
        n = 4 if lb == 2 else 8
        for k in range(n):
            t = g + k * (BAR / n)
            v = 0.45 + 0.45 * (k / n) * (lb - 1) / 2
            note('prc', 'taiko_drum', TAIKO_LO if k % 2 == 0 else TAIKO_MID, t, 0, v, pan=0.0 if k % 2 == 0 else -0.25)
    if lb == 3:
        timp_roll(g + 1.0, g + 2.0, bass_note(chord_at(g)) + 12, 0.35, 0.95)
        reverse_cymbal(g + 2.0, 0.9)
        riser(g + 2.0, 2.0, 0.9)

# ----------------------------------------------------------------------------
# hits
# ----------------------------------------------------------------------------

def timp_roll(t0, t1, m, v0, v1):
    t = t0
    k = 0
    while t < t1:
        u = (t - t0) / (t1 - t0)
        note('prc', 'timpani', m, t, 0, (v0 + (v1 - v0) * u ** 1.4) * RNG.uniform(0.88, 1.0), pan=0.1 if k % 2 else 0.2, human=0.003)
        t += 1 / 14
        k += 1


def braam(g, ch, v=1.0):
    r = bass_note(ch)
    for m, inst, pan in ((r, 'brass_section', -0.1), (r + 7, 'brass_section', 0.1), (r + 12, 'brass_section', 0.0),
                         (r + 12, 'trombone', 0.25), (r + 7, 'trombone', 0.3)):
        note('brs', inst, m, g, 1.4, v, pan=pan, rel=1.3, tone=600 + 3500 * v)
    note('low', 'tuba', r, g, 1.6, v, pan=0.0, rel=1.2)
    note('low', 'contrabass', r, g, 1.4, v, pan=0.25, rel=1.0)
    note('prc', 'timpani', r + 12, g, 0, 0.95 * v, pan=0.15)
    note('prc', 'taiko_drum', TAIKO_LO - 5, g, 0, 1.0 * v, pan=0.0)
    note('prc', 'taiko_drum', TAIKO_LO, g + 0.006, 0, 0.9 * v, pan=-0.1)
    boom(g, v)
    crash(g, 0.7 * v)


def tutti(g, ch, v=1.0, choir=True):
    for m in pad_voicing(ch):
        note('brs', 'brass_section', m, g, 1.0, 0.85 * v, pan=0.0, rel=0.9)
    for m in choir_voicing(ch):
        if choir:
            note('chr', 'choir_aahs', m, g, 1.9, 0.85 * v, pan=-0.4 + 0.4 * (m % 3), att=0.02, rel=1.4)
        note('str', 'string_ensemble_1', m + 12, g, 1.6, 0.6 * v, pan=-0.3, rel=1.0)
    note('key', 'orchestra_hit', pick(chord_pcs(ch)[0], 55, 66), g, 0, 0.9 * v, pan=0.0)
    note('low', 'tuba', bass_note(ch), g, 1.2, 0.85 * v, rel=0.8)
    note('prc', 'timpani', bass_note(ch) + 12, g, 0, 1.0 * v, pan=0.15)
    note('prc', 'taiko_drum', TAIKO_LO - 5, g, 0, 1.0 * v)
    boom(g, 0.8 * v)
    crash(g, 1.0 * v)


def stab(g, ch, v=0.8):
    for m in horn_voicing(ch) + [pick(chord_pcs(ch)[1], 60, 71)]:
        note('brs', 'brass_section', m, g, 0.35, v, pan=0.05, rel=0.5)
    note('prc', 'taiko_drum', TAIKO_LO, g, 0, 0.95 * v)
    note('prc', 'timpani', bass_note(ch) + 12, g, 0, 0.8 * v, pan=0.15)
    crash(g, 0.55 * v, small=True)
    boom(g, 0.5 * v, small=True)


def info_hit(g, ch, v=0.6):
    note('prc', 'timpani', bass_note(ch) + 12, g, 0, 0.85 * v, pan=0.15)
    note('prc', 'taiko_drum', TAIKO_LO, g, 0, 0.8 * v)
    for m in horn_voicing(ch):
        note('brs', 'french_horn', m, g, 0.9, 0.6 * v, pan=-0.15, rel=0.6)
    crash(g, 0.35 * v, small=True)
    r, th, fi = chord_pcs(ch)
    for k, m in enumerate((pick(r, 72, 83), pick(fi, 72, 83), pick(th, 84, 95))):
        note('key', 'glockenspiel', m, g + 0.06 * k, 0, 0.42 * v, pan=0.35)
    boom(g, 0.35 * v, small=True)


def milestone_hit(g, ch, v=0.8):
    r, th, fi = chord_pcs(ch)
    for k, m in enumerate((pick(r, 72, 83), pick(fi, 76, 87), pick(th, 79, 90), pick(r, 84, 95))):
        note('key', 'glockenspiel', m, g + 0.07 * k, 0, 0.55 * v, pan=0.2 + 0.1 * k)
        note('key', 'celesta', m - 12, g + 0.07 * k, 0, 0.45 * v, pan=-0.2)
    reverse_cymbal(g, 0.6 * v)
    crash(g, 0.5 * v, small=True)
    for m in choir_voicing(ch):
        note('chr', 'choir_aahs', m + 12 if m < 67 else m, g, 1.2, 0.55 * v, pan=0.0, att=0.06, rel=0.9)


def render_hits():
    for g, kind, s in HITS:
        ch = chord_at(g + 0.01)
        if kind in ('braam',):
            if s >= 0.95:
                reverse_cymbal(g, 0.9)
            braam(g, ch, s)
        elif kind == 'tutti':
            reverse_cymbal(g, 0.9 * s)
            riser(g, 1.5, 0.6 * s)
            tutti(g, ch, s)
        elif kind == 'stab':
            stab(g, ch, s)
        elif kind == 'info':
            info_hit(g, ch, s)
        elif kind == 'milestone':
            milestone_hit(g, ch, s)
        elif kind == 'start':
            tutti(g, ch, 0.8, choir=True)
        elif kind == 'chapter':
            braam(g, ch, 0.85)
            for m in choir_voicing(ch):
                note('chr', 'choir_aahs', m, g + 0.05, 3.6, 0.55, att=0.4, rel=1.5)
        elif kind == 'summary':
            tutti(g, ch, 0.85)
        elif kind == 'opening':
            pass   # handled in opening()

# ----------------------------------------------------------------------------
# hand-written sections: opening, act outros, finale
# ----------------------------------------------------------------------------

def outro():
    """108 i -> 110 VI -> 112 III (summary tutti) -> 114 tonic MAJOR, then let it ring to the fade"""
    t_end, sum_t = TL['t_end'], TL['sum_t']
    i_ch, vi_ch, iii_ch, I_ch = OUTRO_CHORDS
    for i, ch in enumerate((i_ch, vi_ch)):
        g = t_end + i * BAR
        for j, m in enumerate(pad_voicing(ch)):
            note('str', 'string_ensemble_1', m, g, BAR + 0.05, 0.62, pan=-0.35 + 0.23 * j, att=0.15 if i == 0 else 0.05, rel=0.5)
        for m in choir_voicing(ch):
            note('chr', 'choir_aahs', m, g, BAR + 0.05, 0.5, att=0.2 if i == 0 else 0.05, rel=0.6)
        for m in horn_voicing(ch):
            note('brs', 'french_horn', m, g, BAR - 0.05, 0.55, att=0.1, rel=0.4)
        note('low', 'contrabass', bass_note(ch), g, BAR - 0.05, 0.7, rel=0.4)
        note('prc', 'taiko_drum', TAIKO_LO, g, 0, 0.6)
        note('prc', 'taiko_drum', TAIKO_LO, g + 1.0, 0, 0.45)
    note('prc', 'timpani', bass_note(i_ch) + 12, t_end, 0, 0.75)
    riser(sum_t, 2.0, 0.7)
    # bar on III under the summary (the tutti itself comes from render_hits)
    for j, m in enumerate(pad_voicing(iii_ch)):
        note('str', 'string_ensemble_1', m, sum_t, BAR + 0.05, 0.66, pan=-0.35 + 0.23 * j, rel=0.4)
    for m in choir_voicing(iii_ch):
        note('chr', 'choir_aahs', m, sum_t, BAR, 0.62, rel=0.3)
    note('low', 'contrabass', bass_note(iii_ch), sum_t, BAR - 0.05, 0.75, rel=0.3)
    timp_roll(sum_t + 1.0, sum_t + 2.0, bass_note(I_ch) + 12, 0.35, 0.95)
    reverse_cymbal(sum_t + 2.0, 0.9)
    # horn line resolving onto the major third of the tonic
    base = pick(PC[KEY], 50, 61)
    for t0, beats, off in ((sum_t, 2, 22), (sum_t + 1.0, 1, 19), (sum_t + 1.5, 1, 17)):
        note('brs', 'french_horn', base + off, t0, beats * BEAT - 0.03, 0.8, pan=-0.1, rel=0.2)
    # final chord: tonic major, big then ringing out until the picture fades
    g = sum_t + 2.0
    tutti(g, I_ch, 1.0)
    ring = TOTAL - g - 1.6
    for j, m in enumerate(pad_voicing(I_ch)):
        note('str', 'string_ensemble_1', m, g, ring, 0.7, pan=-0.35 + 0.23 * j, rel=1.6)
    for m in choir_voicing(I_ch):
        note('chr', 'choir_aahs', m, g, ring - 0.4, 0.7, att=0.05, rel=1.6)
    for m in horn_voicing(I_ch):
        note('brs', 'french_horn', m, g, ring - 0.6, 0.66, rel=1.5)
    note('brs', 'french_horn', base + 16, g, ring - 0.6, 0.85, pan=-0.1, rel=1.5)
    note('str', 'string_ensemble_1', base + 28, g, ring - 0.4, 0.55, pan=-0.3, rel=1.5)
    note('low', 'contrabass', bass_note(I_ch), g, ring, 0.8, rel=1.4)
    note('low', 'tuba', bass_note(I_ch), g, 2.5, 0.7, rel=1.2)
    note('prc', 'timpani', bass_note(I_ch) + 12, g + 4.0, 0, 0.5)
    r, th, fi = chord_pcs(I_ch)
    for k, m in enumerate((pick(r, 84, 95), pick(fi, 84, 95), pick(th, 84, 95), pick(r, 72, 83))):
        note('key', 'glockenspiel', m, g + 2.0 + 0.12 * k, 0, 0.3, pan=0.3)
    boom(g + 4.0, 0.3, small=True)


# ----------------------------------------------------------------------------
# reverb + render
# ----------------------------------------------------------------------------

def hall_ir(seconds=3.4, rt60=2.6, seed=7):
    rng = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR
    tau = rt60 / 6.91
    irs = []
    for ch in range(2):
        x = rng.standard_normal(n) * np.exp(-t / tau)
        x = lowpass(x, 5200, 2)
        x = highpass(x, 120, 1)
        pre = int((0.022 + 0.006 * ch) * SR)
        x[:pre] = 0
        # a few early reflections
        for d, g in ((0.031, 0.5), (0.047, 0.38), (0.063, 0.3), (0.089, 0.22)):
            i = int((d + 0.004 * ch) * SR)
            x[i] += g * (1 if ch == 0 else -1) * 8
        x /= np.sqrt(np.sum(x ** 2))
        irs.append(x.astype(np.float32))
    return irs


def main():
    for d in PLAN:
        if d['section'] in ('chart', 'intro'):
            layer_pads(d)
            layer_bass(d)
            layer_violins(d)
            layer_brass(d)
            layer_choir(d)
            layer_melody(d)
            layer_drums(d)
            layer_celesta(d)
            layer_pizz(d)
            layer_intro_build(d)
    outro()
    render_hits()
    dry = np.zeros((2, N), np.float32)
    wet_in = np.zeros((2, N), np.float32)
    for b in BUSES:
        dry += BUS[b] * BUS_GAIN[b]
        wet_in += BUS[b] * BUS_GAIN[b] * SEND[b]
    irl, irr = hall_ir()
    wet = np.stack([fftconvolve(wet_in[0], irl)[:N], fftconvolve(wet_in[1], irr)[:N]]).astype(np.float32)
    mix = dry + 0.85 * wet
    mix = np.stack([highpass(mix[0], 28, 2), highpass(mix[1], 28, 2)])
    n_out = int(TOTAL * SR)
    mix = mix[:, :n_out]
    t = np.arange(n_out) / SR
    mix *= np.clip((TOTAL - t) / 2.2, 0, 1) ** 1.5
    pk = np.max(np.abs(mix))
    mix = mix / pk * 0.89
    wavfile.write(os.path.join(OUT, f'music_{ASSET}.wav'), SR, (mix.T * 32767).astype(np.int16))
    print(ASSET, 'music written, peak before norm', round(float(pk), 3), 'hits', len(HITS), 'gaps', len(GAPS))


if __name__ == '__main__':
    main()
