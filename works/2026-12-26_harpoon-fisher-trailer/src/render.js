// node render.js en,de,zh   → 每个镜头拍成帧和音效，再由 mix.sh 剪起来
const {chromium}=require('playwright'),fs=require('fs'),rig=require('./rig.js'),SC=require('./scenes.js');const J=[];
for(const l of process.argv[2].split(','))for(const s of SC)J.push([l,s]);J.sort((a,b)=>b[1].dur-a[1].dur);
(async()=>{const b=await chromium.launch(),t=Date.now();const w=async()=>{while(J.length){const [l,s]=J.shift(),o=`${__dirname}/fr/${l}-${s.name}`;fs.mkdirSync(o,{recursive:true});try{const r=await rig(b,s,{lang:l,out:o,log:x=>console.log(l,s.name,x.slice(0,150))});console.log(l,s.name,JSON.stringify(r),Math.round((Date.now()-t)/1000)+'s')}catch(e){console.log('FAIL',l,s.name,e.message.slice(0,300))}}};await Promise.all([w(),w(),w(),w()]);await b.close();console.log('ALL DONE')})()
