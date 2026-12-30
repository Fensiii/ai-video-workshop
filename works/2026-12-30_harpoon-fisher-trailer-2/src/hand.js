/* 录像用的手：白圆点就是手指。按下、抬起都是真的触摸事件，跟玩家在手机上按一样 */
const HAND8 = (() => {
  const d = document.createElement('div'); d.id = 'hand8'; d.style.cssText = 'position:fixed;left:0;top:0;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;background:rgba(255,255,255,.5);border:3px solid rgba(255,255,255,.95);box-shadow:0 2px 10px rgba(60,40,90,.35);z-index:99999;pointer-events:none;opacity:0;box-sizing:border-box'; document.body.append(d);
  const d2 = d.cloneNode(); document.body.append(d2); const F = [{ d, x: 0, y: 0, on: false, o: 0, s: 1, id: 11 }, { d: d2, x: 0, y: 0, on: false, o: 0, s: 1, id: 12 }], q = [];
  const ev = (f, type) => { const t = document.elementFromPoint(f.x, f.y) || document.body, el = f.el && f.el.isConnected ? f.el : t; if (type === 'pointerdown') f.el = t; (type === 'pointerdown' ? t : el).dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, composed: true, clientX: f.x, clientY: f.y, pointerId: f.id, pointerType: 'touch', isPrimary: f.id === 11, buttons: type === 'pointerup' ? 0 : 1, button: type === 'pointermove' ? -1 : 0 })); };
  const css = (x, y) => { const r = cv.getBoundingClientRect(); return [r.left + x / W * r.width, r.top + y / H * r.height]; };
  const H8 = {
    css, busy: () => q.length > 0 || F.some(f => f.on),
    press(x, y, i = 0) { const f = F[i]; [f.x, f.y] = [x, y]; f.on = true; f.o = 1; f.s = 1.25; ev(f, 'pointerdown'); },
    move(x, y, i = 0) { const f = F[i]; [f.x, f.y] = [x, y]; if (f.on) ev(f, 'pointermove'); },
    lift(i = 0) { const f = F[i]; if (!f.on) return; f.on = false; const el = f.el; ev(f, 'pointerup'); f.el = null; if (i === 0 && el && el.closest) { const b = el.closest('button, a, input, [role=button], label'); if (b && b.isConnected && !f.far) b.click(); } f.far = false; },
    /* 画布上的一点（游戏里的坐标） */
    tap(x, y, hold = .12) { const [a, b] = css(x, y); this.tapAt(a, b, hold); },
    tapAt(a, b, hold = .12) { this.press(a, b); q.push({ t: hold, f: () => this.lift() }); },
    /* 网页上的按钮 */
    el(sel, hold = .14) { const e = typeof sel === 'string' ? document.querySelector(sel) : sel; if (!e) { print('没有这个按钮 ' + sel); return false; } const r = e.getBoundingClientRect(); this.tapAt(r.left + r.width / 2, r.top + r.height / 2, hold); return true; },
    /* 一段一段滑过去：pts 是 [[x,y],…]（游戏坐标），sec 秒 */
    drag(pts, sec, raw = false) { const P = pts.map(p => raw ? p : css(...p)), at = u => { const k = Math.min(P.length - 2, Math.floor(u * (P.length - 1))), v = u * (P.length - 1) - k; return [P[k][0] + (P[k + 1][0] - P[k][0]) * v, P[k][1] + (P[k + 1][1] - P[k][1]) * v]; }; this.press(...P[0]); F[0].far = true; let t = 0; q.push({ t: sec, each: dt => { t += dt; const u = Math.min(1, t / sec), e = u * u * (3 - 2 * u); this.move(...at(e)); }, f: () => this.lift() }); },
    /* 两根手指：从相隔 a 到相隔 b */
    pinch(x, y, a, b, sec) { const [cx, cy] = css(x, y); this.press(cx - a / 2, cy - a / 3, 0); this.press(cx + a / 2, cy + a / 3, 1); F[0].far = true; let t = 0; q.push({ t: sec, each: dt => { t += dt; const u = Math.min(1, t / sec), e = u * u * (3 - 2 * u), w = a + (b - a) * e; this.move(cx - w / 2, cy - w / 3, 0); this.move(cx + w / 2, cy + w / 3, 1); }, f: () => { this.lift(0); this.lift(1); } }); },
    tick(dt) { for (let i = q.length - 1; i >= 0; i--) { const c = q[i]; if (c.each) c.each(dt); c.t -= dt; if (c.t <= 0) { q.splice(i, 1); c.f(); } } for (const f of F) { f.s += ((f.on ? .9 : 1.5) - f.s) * Math.min(1, dt * 14); f.o = f.on ? 1 : Math.max(0, f.o - dt * 5); f.d.style.opacity = f.o * .85; f.d.style.transform = `translate(${f.x}px, ${f.y}px) scale(${f.s})`; } }
  };
  return H8;
})();
/* 剧本：at(几秒, 做什么)；every(每帧做什么)；说完 cut(总长) */
const PLAY8 = { l: [], e: [], last: 0 }; const at = (t, f) => PLAY8.l.push({ t, f, d: false }), each = f => PLAY8.e.push(f);
window.__tick = t => { const dt = t - PLAY8.last; PLAY8.last = t; PLAY8.t = t; for (const q of PLAY8.l) if (!q.d && q.t <= t) { q.d = true; q.f(t); } for (const f of PLAY8.e) f(t, dt); HAND8.tick(dt); };
