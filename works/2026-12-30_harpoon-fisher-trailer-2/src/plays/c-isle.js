conf.tune=0;conf.film=false;if(typeof intro13!=='undefined'&&intro13)endIntro13();
sea_v({seed:77,day:330,score:1650,know:KNOW_v}); const all=[]; for(let x=-14;x<=14;x++) for(let y=-14;y<=14;y++) for(const i of chunkAt(x,y).isles) all.push(i);
const WANT=['flower'], seen_v=new Set(), POOL={flower:0,snow:2,ash:1};
const jump=t=>{ const l=all.filter(i=>i.b===POOL[t]&&!seen_v.has(i)).sort((a,b)=>Math.hypot(a.x,a.y)-Math.hypot(b.x,b.y)); for(const i of l.slice(0,24)){ Object.assign(boat,{x:i.x+i.r+80,y:i.y}); seenAt=null; loadSea(true); toMap(); startDive(ISLE,i); const f=land.fields.find(f=>f.t===t); if(!f) continue; seen_v.add(i); fade=.4; land.me.x=f.x-250; land.me.y=f.y+230; hush_v(); cam.z=cam.to=.95; for(let j=0;j<260;j++) paintLand(); clock+=2; return; } print('没有',t); };
WANT.forEach((t,k)=>{ at(k?k*2.4:.02,()=>jump(t)); at(.3,()=>walk_v(land.me.x+420,land.me.y+30)); at(2.6,()=>walk_v(land.me.x+420,land.me.y+30));  });
log_v(1,8,()=>[state,land&&[land.me.x|0,land.me.y|0]]);
