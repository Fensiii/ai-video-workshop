"""Shared data, timeline and camera precompute for one standalone English video (XRP or DOGE).

The active asset is chosen with the ASSET environment variable ('xrp' or 'doge').
`load_series(name)` / `Act(name)` give access to any asset without touching the globals
(used by the opening/finale renderer and the audio scripts).
"""
import csv
import datetime as dt
import math
import os

import numpy as np

import assets as S

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(ROOT, 'fonts')
DATA_DIR = os.path.join(ROOT, 'data')
WORK_DIR = os.path.join(ROOT, 'work')
os.makedirs(WORK_DIR, exist_ok=True)

W, H = 1920, 1080
FPS = S.FPS

ASSET = os.environ.get('ASSET', 'xrp')
CFG = S.ASSETS[ASSET]
GT0 = 0.0                          # standalone video: local time == video time
DURATION = S.DURATION
NFRAMES = int(round(DURATION * FPS))
T_START, T_END = S.T_START, S.T_END
END_T0, END_T1, SUM_T, FADE_T = S.END_T0, S.END_T1, S.SUM_T, S.FADE_T
VOL = 1.5   # altcoins swing harder than bitcoin: thresholds scaled by this

# ----------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------

def load_series(name):
    rows = list(csv.DictReader(open(os.path.join(DATA_DIR, S.ASSETS[name]['csv']))))
    dates, prices = [], []
    for r in rows:
        if r['PriceUSD'] and r['time'] <= S.DATA_END:
            dates.append(dt.date.fromisoformat(r['time']))
            prices.append(float(r['PriceUSD']))
    return dates, np.array(prices, dtype=np.float64)


DATES, PRICE = load_series(ASSET)
D0 = DATES[0]
NDAYS = len(DATES)
LOGP = np.log10(PRICE)
DAYS = np.arange(NDAYS, dtype=np.float64)


def day_of(s):
    return (dt.date.fromisoformat(s) - D0).days


def date_of(day):
    return D0 + dt.timedelta(days=int(day))


def _ret(n):
    r = np.zeros(NDAYS)
    r[n:] = LOGP[n:] - LOGP[:-n]
    return r


RET1 = _ret(1)
RET5 = _ret(5)
RET10 = _ret(10)
RET30 = _ret(30)
ATH = np.maximum.accumulate(PRICE)
ATH_DAY = np.zeros(NDAYS, dtype=int)
_cur = 0
for _i in range(NDAYS):
    if PRICE[_i] >= ATH[_i]:
        _cur = _i
    ATH_DAY[_i] = _cur
DRAWDOWN = 1.0 - PRICE / ATH

# ----------------------------------------------------------------------------
# palette
# ----------------------------------------------------------------------------
GOLD = (236, 200, 132)
BLUE = (150, 190, 250)
TEAL = (84, 206, 188)
RED = (244, 128, 100)
PURPLE = (178, 170, 246)
# Western convention for the English videos: green = up, red = down
UP = TEAL
DOWN = RED
COLORS = {'GOLD': GOLD, 'BLUE': BLUE, 'UP': UP, 'DOWN': DOWN, 'PURPLE': PURPLE}

CATS = {
    '开端': GOLD, '顶点': GOLD, '新高': GOLD,
    '上线': BLUE, '入场': BLUE, '上市': BLUE, '获批': BLUE, '政策': BLUE, '合作': BLUE,
    '社区': BLUE, '结案': BLUE,
    '托管': PURPLE, '科技': PURPLE,
    '危机': DOWN, '暴跌': DOWN, '谷底': DOWN, '监管': DOWN, '起诉': DOWN,
    '暴涨': UP, '大选': UP, '裁决': UP, '马斯克': UP,
}
POS_CATS = ('开端', '顶点', '新高', '暴涨', '大选', '裁决', '马斯克')
NEG_CATS = ('危机', '暴跌', '谷底', '监管', '起诉')
BLUE_CATS = ('上线', '入场', '上市', '获批', '政策', '合作', '社区', '结案', '托管', '科技')
CAT_EN = {'开端': 'GENESIS', '顶点': 'PEAK', '新高': 'NEW HIGH', '上市': 'LISTING', '政策': 'POLICY',
          '合作': 'PARTNERSHIP', '社区': 'COMMUNITY', '结案': 'CASE CLOSED', '托管': 'ESCROW', '危机': 'CRISIS',
          '暴跌': 'CRASH', '谷底': 'BOTTOM', '监管': 'REGULATION', '起诉': 'LAWSUIT', '暴涨': 'SURGE',
          '大选': 'ELECTION', '裁决': 'RULING', '马斯克': 'ELON MUSK'}


def fmt_date(d):
    """'2020-12-22' or date -> 'Dec 22, 2020'"""
    if isinstance(d, str):
        d = dt.date.fromisoformat(d)
    return f"{d.strftime('%b')} {d.day}, {d.year}"

# ----------------------------------------------------------------------------
# events
# ----------------------------------------------------------------------------
BLACK_SWANS = CFG['black_swans']
SHAKE = CFG['shake']
BRACKETS = CFG['brackets']


class Event:
    def __init__(self, raw):
        (self.t, self.date, self.cat, self.title, self.value, self.desc,
         self.tag, self.label) = raw
        self.t = float(self.t)
        self.day = day_of(self.date)
        self.color = CATS[self.cat]
        self.positive = self.cat in POS_CATS
        self.negative = self.cat in NEG_CATS
        if self.cat == '开端':
            self.zoom = 0.0
        elif self.date in BLACK_SWANS or self.cat in ('顶点', '谷底'):
            self.zoom = 0.42
        elif self.cat in ('危机', '暴跌', '新高', '暴涨', '大选', '起诉', '裁决'):
            self.zoom = 0.30
        else:
            self.zoom = 0.18
        self.shake = SHAKE.get(self.date, {'顶点': 6.0, '谷底': 5.0, '新高': 4.0, '暴涨': 6.0, '裁决': 6.0,
                                           '大选': 6.0, '危机': 8.0, '暴跌': 10.0, '起诉': 12.0,
                                           '马斯克': 4.0}.get(self.cat, 0.0))
        b = BRACKETS.get(self.date)
        self.bracket = (day_of(b[0]), day_of(b[1])) if b else None


EVENTS = [Event(r) for r in CFG['events']]
MILESTONES = [lv for lv, _ in CFG['milestones']]


def fmt_price(p, decimals=None):
    if decimals is None:
        decimals = 4 if p >= 1 else 3 - int(math.floor(math.log10(p)))
    return f'{p:,.{decimals}f}'


def fmt_level(v):
    if v >= 1:
        return f'{v:,.0f}'
    return np.format_float_positional(v, trim='-')


def fmt_level_usd(v):
    return '$' + fmt_level(v)

# ----------------------------------------------------------------------------
# time mapping t -> head day (fractional); events and pinned milestones are anchors
# ----------------------------------------------------------------------------

def _smoother(u):
    return u * u * u * (u * (u * 6 - 15) + 10)


def _crossing_day(price, logp, lv):
    d = int(np.argmax(price >= lv))
    if d > 0:
        l0, l1 = logp[d - 1], logp[d]
        frac = (math.log10(lv) - l0) / (l1 - l0) if l1 != l0 else 1.0
        return d - 1 + frac
    return 0.0


_anchor_list = [(e.t, float(e.day)) for e in EVENTS]
for _lv, _tm in CFG['milestones']:
    _anchor_list.append((float(_tm), _crossing_day(PRICE, LOGP, _lv)))
_anchor_list.append((T_END, float(NDAYS - 1)))
ANCHORS = sorted(_anchor_list)
for _a, _b in zip(ANCHORS, ANCHORS[1:]):
    assert _b[0] > _a[0] and _b[1] > _a[1], ('anchors must increase', _a, _b)


def head_day(t):
    if t <= ANCHORS[0][0]:
        return ANCHORS[0][1]
    if t >= ANCHORS[-1][0]:
        return float(NDAYS - 1)
    for i in range(len(ANCHORS) - 1):
        t0, d0 = ANCHORS[i]
        t1, d1 = ANCHORS[i + 1]
        if t0 <= t < t1:
            u = (t - t0) / (t1 - t0)
            if i == len(ANCHORS) - 2:
                e = _smoother(u)
            else:
                e = 0.75 * _smoother(u) + 0.25 * u
            return d0 + (d1 - d0) * e
    return float(NDAYS - 1)


def logp_at(day):
    """log10 price at fractional day (linear in log space)."""
    day = min(max(day, 0.0), NDAYS - 1.0)
    i = int(math.floor(day))
    if i >= NDAYS - 1:
        return LOGP[-1]
    f = day - i
    return LOGP[i] * (1 - f) + LOGP[i + 1] * f


FRAME_T = np.arange(NFRAMES) / FPS
HEAD = np.array([head_day(t) for t in FRAME_T])


def time_of_day(day):
    """first frame time at which head >= day"""
    idx = np.searchsorted(HEAD, day)
    idx = min(idx, NFRAMES - 1)
    return FRAME_T[idx]


def milestone_times():
    out = []
    for lv, tm in CFG['milestones']:
        out.append((lv, _crossing_day(PRICE, LOGP, lv), float(tm)))
    return out


MILESTONE_T = milestone_times()


def era_times():
    out = []
    for i, (s, label, title) in enumerate(CFG['eras']):
        if i == 0:
            t = T_START + 3.4
        else:
            t = time_of_day(day_of(s)) + 0.6
        out.append((t, label, title))
    return out


ERA_T = era_times()

# ----------------------------------------------------------------------------
# camera precompute (sequential smoothing)
# ----------------------------------------------------------------------------
F_CAM = 1900.0
CX = 960.0
CY = 450.0


def _ema(prev, target, dt_, tau):
    a = 1.0 - math.exp(-dt_ / tau)
    return prev + (target - prev) * a


def theta_at(t):
    return math.radians(36.0 + 3.0 * math.sin(2 * math.pi * (t + GT0) / 41.0))


def precompute_camera():
    n = NFRAMES
    cam = {k: np.zeros(n) for k in ('k', 's', 'C', 'hx', 'hy', 'theta', 'roll', 'vis',
                                       'warm', 'teal', 'valcol', 'hl', 'volshake')}
    vol_s = 0.0
    dt_ = 1.0 / FPS
    k_log = None
    s_log = None
    C = None
    warm = teal = 0.0
    valc = 0.0
    for f in range(n):
        t = FRAME_T[f]
        h = HEAD[f]
        theta = theta_at(t)
        hx = 1173.0 + (1236.0 - 1173.0) * _smoother(min(max((t - T_START) / 7.0, 0), 1)) \
            + 12.0 * math.sin(2 * math.pi * t / 47.0) * min(max((t - T_START - 0.5) / 6, 0), 1)
        xh = hx - CX
        u_left = F_CAM * (CX + xh) / (F_CAM * math.cos(theta) - CX * math.sin(theta))
        vis = min(max(0.70 * h + 60.0, 130.0), 1500.0)
        k_t = u_left / vis
        lh = logp_at(h)
        lo = int(max(0, math.floor(h - vis)))
        hi = int(min(NDAYS - 1, math.ceil(h)))
        seg = LOGP[lo:hi + 1]
        mn = min(seg.min(), lh)
        mx = max(seg.max(), lh)
        rng = max(mx - mn, 0.32)
        s_t = min(390.0 / rng, 1400.0)
        mid = 0.5 * (mn + mx)
        C_t = 0.55 * mid + 0.45 * lh
        if k_log is None:
            k_log, s_log, C = math.log(k_t), math.log(s_t), C_t
        else:
            k_log = _ema(k_log, math.log(k_t), dt_, 0.8)
            s_log = _ema(s_log, math.log(s_t), dt_, 0.7)
            C = _ema(C, C_t, dt_, 0.5)
        s = math.exp(s_log)
        hy = 600.0 - (lh - C) * s
        if hy < 250:
            C = lh - (600 - 250) / s
            hy = 250.0
        elif hy > 860:
            C = lh - (600 - 860) / s
            hy = 860.0
        # mood
        i = int(min(max(round(h), 0), NDAYS - 1))
        m30 = RET30[i]
        m14 = LOGP[i] - LOGP[max(i - 14, 0)]
        dd = DRAWDOWN[i]
        warm_t = min(max((m30 - 0.10) / 0.28, 0), 1) * min(max(1 - dd / 0.30, 0), 1)
        teal_t = min(max((-m14 - 0.06) / 0.16, 0), 1)
        if t < T_START + 0.5 or t > T_END + 1.0:
            warm_t = teal_t = 0.0
        warm = _ema(warm, warm_t, dt_, 1.2)
        teal = _ema(teal, teal_t, dt_, 0.9)
        vt = min(max(m14 / (0.06 * VOL), -1), 1) if T_START + 0.5 <= t <= T_END + 1.0 else 0.0
        valc = _ema(valc, vt, dt_, 0.35)
        cam['k'][f] = math.exp(k_log)
        cam['s'][f] = s
        cam['C'][f] = C
        cam['hx'][f] = hx
        cam['hy'][f] = hy
        cam['theta'][f] = theta
        cam['roll'][f] = math.radians(1.1 * math.sin(2 * math.pi * t / 53.0 + 1.0)) * min(max((t - T_START - 0.5) / 5, 0), 1)
        cam['vis'][f] = vis
        cam['warm'][f] = warm
        cam['teal'][f] = teal
        cam['valcol'][f] = valc
        cam['hl'][f] = lh
        # hand-held wobble while the market swings hard (big daily moves near the head)
        vmax = float(np.max(np.abs(RET1[max(i - 2, 0):i + 1])))
        v_t = 5.0 * min(max((vmax - 0.045) / 0.07, 0), 1) if T_START + 0.5 <= t <= T_END else 0.0
        vol_s = _ema(vol_s, v_t, dt_, 0.22)
        cam['volshake'][f] = vol_s
    return cam


_CAM_CACHE = os.path.join(WORK_DIR, f'cam_cache_{ASSET}.npz')


def get_camera():
    src = max(os.path.getmtime(__file__), os.path.getmtime(S.__file__))
    if os.path.exists(_CAM_CACHE) and os.path.getmtime(_CAM_CACHE) > src:
        z = np.load(_CAM_CACHE)
        return {k: z[k] for k in z.files}
    cam = precompute_camera()
    np.savez(_CAM_CACHE, **cam)
    return cam


if __name__ == '__main__':
    print(ASSET, 'days', NDAYS, D0, DATES[-1], 'GT0', GT0)
    for e in EVENTS:
        print(f'{e.t:6.1f} G={e.t + GT0:6.1f} {e.date} {e.cat} {e.title} price={fmt_price(PRICE[e.day])}')
    print('milestones', [(lv, round(fd, 1), tm, str(date_of(fd))) for lv, fd, tm in MILESTONE_T])
    print('eras', [(round(t, 2), l, ti) for t, l, ti in ERA_T])
    for t in [8, 10, 12, 20, 30, 50, 70, 85, 86]:
        h = head_day(t)
        print(t, round(h, 1), date_of(h))


def dump_timeline(path):
    """event / milestone / era timing of the active act in global seconds (used by the audio scripts)"""
    import json
    evs = []
    for e in EVENTS:
        tb = None
        if e.bracket:
            tb = max(e.t, float(time_of_day(e.bracket[1])))
        evs.append(dict(t=e.t, g=e.t + GT0, date=e.date, cat=e.cat, value=e.value, zoom=e.zoom, shake=e.shake,
                        black_swan=e.date in BLACK_SWANS, positive=e.positive, negative=e.negative,
                        bracket_t=tb, bracket_g=None if tb is None else tb + GT0))
    out = dict(asset=ASSET, g0=GT0, t_start=T_START, t_end=T_END, end_t0=END_T0, end_t1=END_T1, sum_t=SUM_T,
               events=evs,
               milestones=[dict(level=lv, t=tm, g=tm + GT0) for lv, fd, tm in MILESTONE_T],
               eras=[dict(t=float(t), g=float(t) + GT0, title=ti) for t, l, ti in ERA_T])
    with open(path, 'w') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
