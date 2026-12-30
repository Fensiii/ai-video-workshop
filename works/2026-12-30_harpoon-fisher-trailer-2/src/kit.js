/* 录像用的小帮手：准备场面、自己瞄准、自己走路。只在录像时用，不进游戏 */
const hush_v = () => { ribbons = []; letter = null; note.life = 0; };
const look_v = () => { conf.gfx = 'high'; conf.fps = 60; res9 = 1; thin9 = 0; resize(); relay9(); };
/* 换到一片准备好的海：o = { seed, day, wx, score, up, sack, diary… } */
const sea_v = (o = {}) => {
  newSlot(); seed = o.seed ?? 77; if (typeof hide8 === 'object') hide8.seed = null; openSea(); toMap(); nap7 = false; open7 = 0; $('overlay').hidden = true;
  day = o.day ?? 200; sky_v(o.wx || 'sun'); score = o.score ?? 0; total = Math.max(total, score); up = { ...up, ...(o.up || {}) }; if (o.sack) for (const [k, n] of o.sack) for (let i = 0; i < n; i++) put(k, TYPES[k].value);
  bigT = smallT = 999; foes = []; hush_v(); for (const k of o.know || []) diary[k] = diary[k] || []; look_v(); fade = .5; dives = 30; if (!o.rib) ribbon7 = () => {}; if (o.at) { Object.assign(boat, { x: o.at[0], y: o.at[1], vx: 0, vy: 0 }); seenAt = null; loadSea(true); }
};
const sky_v = (k, left = 9999) => { wx.k = wx.prev = k; wx.mix = 1; wx.left = left; wx.next = null; wx.said = true; };
/* 眼睛看着鱼叉摆到位了就点一下 */
const FISHER_v = { on: false, wait: 0, like: null, spot: null, shots: 0, max: 99, gap: .5, last: 0 };
const fisher_v = (t, dt) => {
  const F = FISHER_v; F.wait -= dt; if (!F.on || F.wait > 0 || state !== 'play' || onLand() || HAND8.busy() || hook.mode !== 'swing' || time <= 0 || F.shots >= F.max || wheelDue) return;
  const ok = f => preyOK(f) && (!F.like || F.like(f)), jel = fish.filter(f => BADHIT.has(f.kind)); let b = null, bd = .035;
  for (const f of fish) if (ok(f)) { const m = meet9(f), d = Math.abs(m.a - hook.angle); if (m.x < 50 || m.x > W - 50 || Math.abs(m.a) > CFG.maxAngle || d > bd) continue; /* 路上有水母就不叉 */
    const L = Math.hypot(m.x - PIVOT.x, m.y - PIVOT.y); if (jel.some(j => { const q = meet9(j), l = Math.hypot(q.x - PIVOT.x, q.y - PIVOT.y); return l < L + 60 && Math.abs(q.a - m.a) * l < j.t.rx + 46; })) continue; b = m; bd = d; }
  if (b) { F.shots++; F.wait = F.gap; const [x, y] = F.spot || [W * .72, H * .8]; HAND8.tap(x + rand(-14, 14), y + rand(-14, 14), .1); }
};
each(fisher_v);
/* 屏幕上看得见的地图位置：给世界坐标，回屏幕坐标 */
const scr_v = (x, y) => [(x - boat.x - cam.ox) * cam.z + W / 2, (y - boat.y - cam.oy) * cam.z + H / 2];
const box_v = b => HAND8.tap(b.x + b.w / 2, b.y + b.h / 2);
/* 往一个地方开：看得见就点那儿，看不见就点屏幕边上那个方向 */
const sail_v = (x, y) => { let [a, b] = scr_v(x, y); const cx = W / 2, cy = H / 2, k = Math.max(Math.abs(a - cx) / (W / 2 - 110), Math.abs(b - cy) / (H / 2 - 420), 1); a = cx + (a - cx) / k; b = cy + (b - cy) / k; HAND8.tap(a, b); };
const nearest_v = l => l.slice().sort((a, b) => Math.hypot(a.x - boat.x, a.y - boat.y) - Math.hypot(b.x - boat.x, b.y - boat.y))[0];
const when = (test, f, delay = 0) => { let t0 = null, done = false; each(t => { if (done) return; if (t0 === null) { if (test()) t0 = t; else return; } if (t - t0 >= delay) { done = true; f(t); } }); };
const log_v = (a, b, f) => { for (let t = a; t < b; t++) at(t, () => print(t, f())); };
/* 岛上：世界坐标 → 屏幕坐标 */
const land_v = (x, y) => { const a = landWorld(W / 2, H / 2), b = landWorld(W / 2 + 100, H / 2 + 100); return [W / 2 + (x - a.x) / (b.x - a.x) * 100, H / 2 + (y - a.y) / (b.y - a.y) * 100]; };
const walk_v = (x, y) => { let [a, b] = land_v(x, y); const cx = W / 2, cy = H / 2, k = Math.max(Math.abs(a - cx) / (W / 2 - 90), Math.abs(b - cy) / (H / 2 - 430), 1); HAND8.tap(cx + (a - cx) / k, cy + (b - cy) / k); };
/* 一步一步来：每一步 [做什么, 等几秒 或 等到什么时候（最多 9 秒）] */
const seq_v = (list, from = 0) => { let i = -1, t0 = 0, w = from; each(t => { if (i >= list.length) return; const ok = typeof w === 'function' ? w() || t - t0 > 9 : t - t0 >= w; if (!ok) return; i++; t0 = t; if (i >= list.length) return; const [f, n] = list[i]; w = n; f(t); }); };
const go_v = (x, y, r = 90) => [() => { let tp = -9; const me = () => land.me; GOING_v = t => { if (Math.hypot(me().x - x, me().y - y) < r) { GOING_v = null; return; } if (t - tp > 1.5 && !HAND8.busy()) { tp = t; walk_v(x, y); } }; }, () => !GOING_v]; let GOING_v = null; each(t => { if (GOING_v) GOING_v(t); });
const isle_v = k => islands.slice().sort((a, b) => Math.hypot(a.x, a.y) - Math.hypot(b.x, b.y))[k];
const near_v = (l, f = () => true) => l.filter(f).sort((a, b) => Math.hypot(a.x - land.me.x, a.y - land.me.y) - Math.hypot(b.x - land.me.x, b.y - land.me.y))[0];
/* 整页的画面（海图、背包、比赛……）用自己的坐标，这里换成屏幕上的 */
const page_v = (x, y, hold) => { const p = PAGES[state] ? pageAt(state) : { x: 0, y: 0, z: 1 }; HAND8.tap(x * p.z + p.x, y * p.z + p.y, hold); };
const pbox_v = b => page_v(b.x + b.w / 2, b.y + b.h / 2);
const tool_v = re => HAND8.el([...document.querySelectorAll('#tools button')].find(b => !b.hidden && re.test(b.textContent + b.title)));
const btn_v = (root, re) => HAND8.el([...document.querySelectorAll(root + ' button')].find(b => !b.hidden && b.offsetWidth && re.test(b.textContent + b.title)));
const KNOW_v = ['sardine', 'clown', 'puffer', 'tuna', 'jelly'];
/* 从这儿往外 d 远，找一个四周没有岛的方向 */
const open_v = (d, m = 420) => { for (let i = 0; i < 24; i++) { const a = -1.2 + i * .52, x = boat.x + Math.cos(a) * d, y = boat.y + Math.sin(a) * d; if (islands.every(q => shore(q, x, y) > m && shore(q, (x + boat.x) / 2, (y + boat.y) / 2) > m)) return { x, y, a }; } return null; };

/* 网页里的长页：手指往上推，页面跟着走 */
const roll_v = (sel, dy, sec = .8) => { const e = document.querySelector(sel), r = e.getBoundingClientRect(), x = r.left + r.width * .62, y0 = r.top + r.height * (dy > 0 ? .78 : .3), y1 = y0 - Math.sign(dy) * r.height * .46; HAND8.drag([[x, y0], [x, y1]], sec, true); const s0 = e.scrollTop, t0 = PLAY8.t; let end = false; each(t => { if (end) return; const u = Math.min(1, (t - t0) / (sec * 1.7)); e.scrollTop = s0 + dy * (1 - (1 - u) ** 3); if (u >= 1) end = true; }); };
const card_v = (sel, i = 0) => HAND8.el([...document.querySelectorAll(sel)].filter(b => { const r = b.getBoundingClientRect(); return r.width && r.top > 90 && r.bottom < innerHeight - 80; })[i]);
