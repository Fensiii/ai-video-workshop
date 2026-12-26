// 用虚拟时钟一帧一帧地拍游戏。画面全是游戏自己画的，只摆好场景、替手指点几下
const {chromium}=require('playwright');const fs=require('fs');
const GAME='file:///home/user/cycrabs-games/public/harpoon-fisher/index.html';
const CLOCK=(seed)=>{let t=0,id=1,rs=seed;const raf=new Map,tm=new Map;Math.random=()=>{rs=(rs*1664525+1013904223)>>>0;return rs/4294967296};
const D0=new Date(2026,11,26,12).getTime(),RD=Date;window.__real=window.setTimeout.bind(window);performance.now=()=>t;Date=class extends RD{constructor(...a){a.length?super(...a):super(D0+t)}static now(){return D0+t}};
window.requestAnimationFrame=f=>{raf.set(++id,f);return id};window.cancelAnimationFrame=i=>raf.delete(i);
window.setTimeout=(f,d=0,...a)=>{tm.set(++id,{f,a,at:t+(+d||0)});return id};window.setInterval=(f,d,...a)=>{tm.set(++id,{f,a,at:t+d,every:Math.max(4,d)});return id};window.clearTimeout=window.clearInterval=i=>tm.delete(i);
window.__tick=ms=>{t+=ms;for(const [i,q] of [...tm]){if(q.at>t)continue;if(q.every)q.at+=q.every;else tm.delete(i);try{typeof q.f=='function'&&q.f(...q.a)}catch(e){console.error('T '+e.message)}}const l=[...raf];raf.clear();for(const [,f] of l)f(t)};
// 声音：记进一条离线音轨，时间跟着虚拟时钟
const Off=window.OfflineAudioContext;window.__t0=null;window.__now=()=>t;
window.AudioContext=function(){const c=new Off(2,48000*12,48000);window.__rec=c;Object.defineProperty(c,'currentTime',{get:()=>window.__t0==null?0:Math.max(0,(t-window.__t0)/1000)});Object.defineProperty(c,'state',{get:()=>window.__t0==null||window.__done?'suspended':'running'});c.resume=async()=>{};c.suspend=async()=>{};c.close=async()=>{};return c};
const dis=AudioNode.prototype.disconnect;AudioNode.prototype.disconnect=function(...a){if(this.context!==window.__rec)return dis.apply(this,a)}};
module.exports=async(b,scene,{lang='en',shots=null,out=null,fps=60,log=()=>{}})=>{
 const c=await b.newContext({viewport:{width:1440,height:810},deviceScaleFactor:4/3,locale:{en:'en-US',de:'de-DE',zh:'zh-CN'}[lang]}),p=await c.newPage();p.on('pageerror',e=>log('ERR '+e.message));p.on('console',m=>m.type()=='error'&&log('CON '+m.text()));
 await p.addInitScript(CLOCK,scene.seed||7);await p.goto(GAME);await p.evaluate(()=>document.fonts.ready);
 const run=n=>p.evaluate(async n=>{for(let i=0;i<n;i++){__tick(1000/60);if(i%30==0)await new Promise(r=>__real(r,0))}},n);
 await run(60);
 if(scene.title)await p.evaluate(()=>{(0,eval)('drawTitle='+drawTitle.toString().replace(/const s = tr\([\s\S]*?return true;/,'return true;'));for(const i of ['overlay','menu9'])document.getElementById(i).style.visibility='hidden'});
 else await p.evaluate(()=>{conf.tune=0;conf.autopause=false;document.getElementById('btn').click()});await run(40);
 await p.addStyleTag({content:'#tools{visibility:hidden!important}*{cursor:none!important}'});
 await p.evaluate(()=>{(0,eval)('drawFinger=()=>{}')});
 if(scene.set)await p.evaluate(scene.set);await run(scene.warm??60);if(scene.go){await p.evaluate(scene.go);await run(24)}
 const N=Math.round(scene.dur*60),every=60/fps,acts=(scene.acts||[]).map(a=>[Math.round(a[0]*60),a[1]]);
 await p.evaluate(()=>{window.__t0=__now()});
 for(let i=0;i<N;i++){for(const [k,f] of acts)if(k==i)await p.evaluate(f);
  if(scene.each&&i%4==0)await p.evaluate(scene.each);
  if(shots){await run(1);if(shots.includes(i))await p.screenshot({path:`${out}-${scene.name}-${i}.jpg`,type:'jpeg',quality:80})}
  else{await p.evaluate(()=>__tick(1000/60));if(i%every==0)await p.screenshot({path:`${out}/${String(i/every).padStart(4,'0')}.jpg`,type:'jpeg',quality:95})}}
 if(!shots){const w=await p.evaluate(async d=>{__done=true;const x=await __rec.startRendering(),n=Math.round(d*48000),L=x.getChannelData(0),R=x.getChannelData(1),o=new Int16Array(n*2);for(let i=0;i<n;i++){o[2*i]=Math.max(-1,Math.min(1,L[i]))*32767;o[2*i+1]=Math.max(-1,Math.min(1,R[i]))*32767}let s='';const u=new Uint8Array(o.buffer);for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode(...u.subarray(i,i+32768));return btoa(s)},scene.dur);fs.writeFileSync(out+'.pcm',Buffer.from(w,'base64'))}
 const info=await p.evaluate(()=>({state,level,boss:!!boss,wx:wx.k}));await c.close();return info};
