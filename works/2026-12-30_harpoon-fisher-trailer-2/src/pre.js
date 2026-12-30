/* 录像用：时间、随机数、声音全由录像机掌握，一帧一帧往前走 */
window.KEEPLS = true; try { localStorage.clear(); } catch {}
(() => {
  let V = 0, id = 1, R = []; const T = new Map(), RD = Date, D0 = RD.UTC(2026, 11, 26, 9, 0, 0);
  window.__real = window.setTimeout.bind(window); window.__realNow = performance.now.bind(performance);
  performance.now = () => V; window.Date = class extends RD { constructor(...a) { if (a.length) super(...a); else super(D0 + V); } static now() { return D0 + V; } };
  window.requestAnimationFrame = f => { R.push([id, f]); return id++; }; window.cancelAnimationFrame = i => { R = R.filter(q => q[0] !== i); };
  const add = (f, ms, every, a) => { T.set(id, { f, at: V + Math.max(+ms || 0, 1), every, a }); return id++; };
  window.setTimeout = (f, ms, ...a) => add(f, ms, 0, a); window.setInterval = (f, ms, ...a) => add(f, ms, Math.max(+ms || 0, 4), a); window.clearTimeout = window.clearInterval = i => { T.delete(i); };
  let s = 4242; window.__seed = n => { s = n | 0; }; Math.random = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  /* 网页自己的动画也跟着这只钟 */
  const born = new WeakMap(), anims = () => { for (const a of document.getAnimations()) { if (!born.has(a)) { born.set(a, V - 16); a.pause(); } const t = V - born.get(a), e = a.effect && a.effect.getComputedTiming(); if (e && Number.isFinite(e.endTime) && t >= e.endTime) a.finish(); else a.currentTime = t; } };
  window.__frame = dt => { const to = V + dt; for (;;) { let k = 0, m = null; for (const [i, q] of T) if (q.at <= to && (!m || q.at < m.at)) { m = q; k = i; } if (!m) break; V = Math.max(V, m.at); if (m.every) m.at += m.every; else T.delete(k); try { m.f(...m.a); } catch (e) { console.log('ERR timer ' + String(e.stack || e.message).replace(/file:[^)]*html/g, '').slice(0, 420)); } } V = to; const r = R; R = []; for (const [, f] of r) try { f(V); } catch (e) { console.log('ERR frame ' + e.message + ' ' + (e.stack || '').split('\n').slice(1, 4).join(' | ')); } anims(); };
  window.__V = () => V;
  /* 声音：整段用一个离线的声音机器，走一帧停一下 */
  const OAC = window.OfflineAudioContext, P = OAC.prototype, go = P.startRendering, susp = P.suspend, res = P.resume, jobs = new Set(); let C = null, n = 0, F = 60, hold = null, done = null;
  P.startRendering = function () { const p = go.call(this); if (this !== C) { jobs.add(p); p.finally(() => jobs.delete(p)); } return p; };
  window.__audio = (sec, fps) => { F = fps; C = new OAC(2, Math.ceil((sec + .5) * 48000), 48000); Object.defineProperty(C, 'state', { get: () => 'running' }); C.resume = C.suspend = C.close = () => Promise.resolve(); };
  window.AudioContext = function () { return C; };
  const calm = async () => { while (jobs.size) await Promise.all([...jobs].map(p => p.catch(() => {}))); };
  window.__begin = async () => { const p = new Promise(r => { hold = r; }); susp.call(C, 0).then(() => hold()); done = go.call(C); await p; await calm(); return true; };
  window.__next = async () => { n++; const p = new Promise(r => { hold = r; }); susp.call(C, n / F).then(() => hold()); res.call(C); await p; if (window.__tick) try { __tick(n / F); } catch (e) { console.log('ERR tick ' + e.message + ' ' + (e.stack || '').split('\n').slice(1, 4).join(' | ')); } __frame(1000 / F); await calm(); return n; };
  window.__wav = async (len) => { res.call(C); const b = await done, L = b.getChannelData(0), Q = b.getChannelData(1), N = Math.min(b.length, Math.round(len * 48000)), o = new Int16Array(N * 2); for (let i = 0; i < N; i++) { o[i * 2] = Math.max(-1, Math.min(1, L[i])) * 32767; o[i * 2 + 1] = Math.max(-1, Math.min(1, Q[i])) * 32767; } window.__pcm = new Uint8Array(o.buffer); return __pcm.length; };
  window.__pcmPart = (a, b) => { const u = __pcm.subarray(a, b); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };
  window.print = (...a) => console.log('OUT ' + a.map(x => typeof x === 'string' ? x : JSON.stringify(x)).join(' '));
  window.onerror = (m, s2, l, c, e) => { console.log('ERR ' + m + ' ' + ((e && e.stack) || '').split('\n').slice(1, 4).join(' | ')); };
})();
