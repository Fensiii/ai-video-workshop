for(const n of ['drawSeaHud','drawDiveHud','drawMini5','drawNote','drawLandMini','drawHint','drawFinger','drawKingBar','drawChips9','drawStick9','drawRibbon','drawLetter7','drawKeyed','drawPins','drawFocus','paintBtn','paintTile13','drawPrints9','drawPath9','bossBar','drawFight13','button','drawTrack9','badge13','bubble5','drawFloat__no'].filter(n=>!n.endsWith('__no')))try{(0,eval)(n+'=()=>{}')}catch(e){print('没盖住 '+n+' '+e.message)}
roundBtn=()=>[-999,-999];
try{conf.pops=false}catch{}
pop=()=>{pops=[{text:'',life:0}]};
