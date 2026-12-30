conf.tune=0;conf.film=false;if(typeof intro13!=='undefined'&&intro13)endIntro13();
sea_v({seed:77,day:700,score:5200,know:KNOW_v,up:{rod:1,line:3}}); won=false; kinged=[]; startDive(4,{x:900,y:900,lv:4,king:true,id:5}); fade=.5; hearts=5; let tk=0;
each(t=>{ const k=king; if(!k||state!=='play') return; if(k.caught){ if(t-tk>.17&&!HAND8.busy()){ tk=t; HAND8.tap(W*.72+Math.sin(t*9)*12,H*.8,.06); } return; } if(hook.mode!=='swing'||HAND8.busy()||k.hurt>0||t<1||t-tk<.3) return; const d=Math.hypot(k.x-PIVOT.x,k.y-PIVOT.y), T=d/HV, x=k.x+(k.vx||0)*T, a=Math.atan2(x-PIVOT.x,k.y-PIVOT.y); if(Math.abs(a-hook.angle)<.05){ tk=t; HAND8.tap(W*.72,H*.8,.08); } });
let HV=700,ho=null; each((t,dt)=>{ if(hook.mode==='out'){ if(ho!==null&&dt>0) HV=Math.max(200,Math.min(2500,(hook.len-ho)/dt)); ho=hook.len; } else ho=null; });
log_v(1,40,()=>[state,'king',king&&[king.hp,king.caught?'抓到':'',king.x|0].join('|'),'hearts',hearts]);
