const sun="wx={k:'sun',prev:'sun',mix:1,left:999,bolt:8};";
// 换个离家远的地方，免得老是同一片海；船按着方向键真的开
const away=(x,y)=>`stopTrip();boat.x+=${x};boat.y+=${y};boat.vx=boat.vy=0;cam.x=boat.x;cam.y=boat.y;loadSea(true);`;
const go=(...k)=>`()=>{for(const k of ${JSON.stringify(k)})dispatchEvent(new KeyboardEvent('keydown',{code:k,key:k,bubbles:true}))}`;
// 等鱼叉摆到正对着想要的鱼，再放
const aim=(...k)=>`()=>{if(state!=='play'||hook.mode!=='swing'||(window.__n||0)>=2||performance.now()<(window.__w||0))return;for(const f of fish){if(!${JSON.stringify(k)}.includes(f.kind))continue;const d=Math.hypot(f.x-PIVOT.x,f.y-PIVOT.y),x=f.x+(f.vx||0)*d/900,a=Math.atan2(x-PIVOT.x,f.y-PIVOT.y);if(Math.abs(a-(${'hook.angle'}))<.05||Math.abs(a+hook.angle)<0){__n=(window.__n||0)+1;__w=performance.now()+600;shoot();return}}}`;
const B=.96;
const f=s=>'('+s+')()';
module.exports=[
{name:'sail',dur:4*B,seed:11,warm:200,set:f(`()=>{day=300;${sun}${away(2600,900)}}`),go:f(go('ArrowRight')),each:f(go('ArrowRight'))},
{name:'fish',dur:5*B,seed:5,warm:90,set:f(`()=>{day=300;startDive(1,{x:boat.x,y:boat.y,lv:1})}`),each:f(aim('clown','puffer','sardine'))},
{name:'deep',dur:5*B,seed:9,warm:90,set:f(`()=>{day=300;startDive(3,{x:boat.x,y:boat.y,lv:3})}`),each:f(aim('shark','tuna','sword'))},
{name:'isle',dur:4*B,seed:3,warm:80,set:f(`()=>{day=300;let l=[];const p={x:boat.x,y:boat.y};for(let r=0;r<60&&!l.length;r++){p.x=boat.x+r*600;l=isles9(p)}startDive(ISLE,l[0])}`),go:f(`()=>{landGo(W*.72,H*.36)}`),acts:[[1.9,f(`()=>{landGo(W*.86,H*.62)}`)]]},
{name:'night',dur:4*B,seed:21,warm:170,set:f(`()=>{day=850;${sun}${away(-2400,1500)}begin6('stars')}`),go:f(go('ArrowRight')),each:f(go('ArrowRight'))},
{name:'storm',dur:3*B,seed:31,warm:130,set:f(`()=>{day=330;${away(3100,2600)}wx={k:'storm',prev:'storm',mix:1,left:999,bolt:1};}`),go:f(`()=>{foe6('twister',{x:boat.x+400,y:boat.y+70},{a:Math.PI,s:1,load:['sardine','sardine','clown','tuna']})}`)},
{name:'dream',dur:4*B,seed:8,warm:90,set:f(`()=>{startDive(SKY,{x:boat.x,y:boat.y,lv:SKY})}`),each:f(`()=>{if(!window.__n&&hook.mode==='swing'&&hook.angle<-.3){__n=1;shoot()}}`)},
{name:'boss',dur:5*B,seed:6,warm:260,set:f(`()=>{day=300;${sun}const d=dens()[0];boat.x=d.x-430;boat.y=d.y+90;boat.vx=boat.vy=0;cam.x=boat.x;cam.y=boat.y;loadSea(true)}`),each:f(`()=>{if(boss&&performance.now()>(window.__w||0)){__w=performance.now()+850;poke6(boss)}}`)},
{name:'end',dur:5*B,seed:2,title:true,warm:60},
];
