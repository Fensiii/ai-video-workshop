// 一帧一帧地拍真实游戏：钟、随机数、声音都由拍摄程序控制。node rig.js 任务.json
const {chromium}=require('playwright'),fs=require('fs'),os=require('os'),path=require('path');
const GAME=process.env.GAME||path.resolve(__dirname,'../v43/x/index.html');
const rd=f=>fs.readFileSync(path.join(__dirname,f),'utf8');
const PAGE=path.join(os.tmpdir(),`rig-${process.pid}.html`);
fs.writeFileSync(PAGE,'<script>'+rd('pre.js')+'</script>'+fs.readFileSync(GAME,'utf8')+'<script>'+rd('hand.js')+rd('kit.js')+'</script>');
// 首页背景用：藏掉按钮、血条、提示字
const CLEAN='#tools,#hand8,.toast{visibility:hidden!important}';
async function shoot(b,j){const t0=Date.now(),fps=j.fps||60,out=path.join(__dirname,j.out);fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
 const c=await b.newContext({viewport:{width:j.w||1280,height:j.h||720},deviceScaleFactor:j.dpr||1.5,hasTouch:true,isMobile:true,locale:{en:'en-US',de:'de-DE',zh:'zh-CN'}[j.lang||'en']});const p=await c.newPage(),log={};
 const L=s=>{log[s]=(log[s]||0)+1};p.on('console',m=>/^(OUT|ERR)/.test(m.text())&&L(m.text().slice(0,220)));p.on('pageerror',e=>L('ERR '+e.message.slice(0,300)));
 await p.goto('file://'+PAGE);await p.waitForFunction(()=>typeof frame==='function'&&typeof HAND8==='object',null,{polling:50}).catch(()=>{});
 await p.evaluate(async()=>{for(let i=0;i<4;i++)__frame(16);for(let i=0;i<200&&!fontUp;i++){__frame(16);await new Promise(r=>__real(r,10))}await document.fonts.ready});
 if(j.clean){await p.addStyleTag({content:CLEAN})}
 await p.evaluate(([s,f])=>__audio(s,f),[j.b,fps]);
 const cdp=await c.newCDPSession(p);const run=async s=>{const r=await cdp.send('Runtime.evaluate',{expression:s+'\n;0',userGesture:true});if(r.exceptionDetails)L('ERR play '+r.exceptionDetails.exception.description.slice(0,300))};
 await run((j.pre||'')+(j.play?rd('plays/'+j.play+'.js'):'')+(j.post||''));await p.evaluate(()=>__begin());
 const N=Math.round(j.b*fps),n0=Math.round((j.a||0)*fps),ev=j.every||1;let k=0;
 for(let i=0;i<N;i++){await p.evaluate(()=>__next());if(i>=n0&&(i-n0)%ev==0){const r=await cdp.send('Page.captureScreenshot',{format:'jpeg',quality:j.q||94,optimizeForSpeed:true});fs.writeFileSync(`${out}/${String(k++).padStart(4,'0')}.jpg`,Buffer.from(r.data,'base64'))}}
 if(j.sound){const m=await p.evaluate(b=>__wav(b),j.b),a=[];for(let i=Math.round((j.a||0)*48000)*4;i<m;i+=3e6)a.push(Buffer.from(await p.evaluate(([x,y])=>__pcmPart(x,y),[i,Math.min(m,i+3e6)]),'base64'));fs.writeFileSync(out+'.pcm',Buffer.concat(a))}
 await c.close();console.log(j.out,k+'张',Math.round((Date.now()-t0)/1000)+'s',JSON.stringify(Object.entries(log).filter(([s])=>j.log||s.startsWith('ERR')).slice(0,j.log||6)))}
(async()=>{const J=JSON.parse(fs.readFileSync(process.argv[2])),b=await chromium.launch();const w=async()=>{while(J.length){const j=J.shift();if(j.skip&&fs.existsSync(path.join(__dirname,j.out+'.ok')))continue;try{await shoot(b,j);fs.writeFileSync(path.join(__dirname,j.out+'.ok'),'')}catch(e){console.log('FAIL',j.out,e.message.slice(0,300))}}};
await Promise.all(Array.from({length:+process.env.P||4},w));await b.close();fs.unlinkSync(PAGE);console.log('ALL')})()
