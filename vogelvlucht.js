// WANDELING VOOR CONFERENTIEWONING STERKAMP — apart bestand vogelvlucht.js
// Route: aanvliegen vanaf rechtsboven, halve cirkel naar de ingang, door alle kamers,
// achterdeur uit en weer wegvliegen. Beheren via menu -> Wandeling beheren.
(function(){
if(window.__wandeling_geinstalleerd)return;window.__wandeling_geinstalleerd=true;
const WANDELING_VERSIE='2026-12-11 · rustpunt-V + tijdlijn + stop';console.log('🚶 Wandeling geladen:',WANDELING_VERSIE);
// Wandeling: camera vliegt de route (wereld: x=oost, z=-noord).
// Route samenstellen via "Wandeling beheren" in het menu.
const VLUCHT_PUNTEN=[[22, 24, 2, 3, 18, 55, 20], [14, 19, 2, 3, 15, 70, 20], [4, 16, 2, 2, 12, 80, 20], [-6, 14, 2, 2, 10, 75, 20], [-14, 11, 1, 1, 5, 55, 30], [-16, 4, 0, 1, 0, 35, 40], [-12, 7.5, 0, 1, 0, 10, 50], [-6, 7, 0, 0.5, 0, -10, 60], [0, 6.2, 0, 0.5, 0, 0, 80], [0, 4.6, 0, 0.5, 0, 0, 90], [0, 3.2, 0, 0.5, 0, 0, 90], [0, 1.6, 0, 0.5, 0, 0, 70], [1.4, 0.7, 0, 0.5, 0, 0, 80], [2.6, 0.7, 0, 0.5, 0, 0, 90], [4.6, 1.6, 0, 0.5, 0, 0, 60], [4.75, 0.2, 0, 0.5, 0, 0, 85], [4.9, -0.7, 0, 0.5, 0, 0, 85], [5.6, -1.2, 0, 0.5, 0, 0, 80], [6.0, -2.4, 0, 0.5, 0, 0, 70], [5.2, -2.8, 0, 0.5, 0, 0, 80], [4.9, -1.7, 0, 0.5, 0, 0, 80], [4.2, -1.25, 0, 0.5, 0, 0, 90], [3.0, -2.3, 0, 0.5, 0, 0, 70], [2.2, -1.4, 0, 0.5, 0, 0, 85], [1.8, -1.4, 0, 0.5, 0, 0, 90], [0.6, -2.6, 0, 0.5, 0, 0, 70], [0, -5.2, 0, 0.5, 0, 0, 70], [0, -7.0, 0, 0.5, 0, 0, 60], [0, -5.0, 0, 0.5, 0, 0, 70], [0, -2.0, 0, 0.5, 0, 0, 70], [-1.4, -0.15, 0, 0.5, 0, 0, 80], [-2.6, -0.15, 0, 0.5, 0, 0, 90], [-3.9, -0.15, 0, 0.5, 0, 0, 80], [-4.0, 0.44, 0, 0.5, 0, 0, 90], [-4.6, 2.1, 0, 0.5, 0, 0, 60], [-4.0, 0.6, 0, 0.5, 0, 0, 85], [-4.6, -0.15, 0, 0.5, 0, 0, 80], [-5.3, -0.15, 0, 0.5, 0, 0, 90], [-6.0, -0.15, 0, 0.5, 0, 0, 70], [-5.3, -0.15, 0, 0.5, 0, 0, 85], [-5.1, -0.73, 0, 0.5, 0, 0, 90], [-5.4, -2.3, 0, 0.5, 0, 0, 70], [-4.6, -1.9, 0, 0.5, 0, 0, 85], [-4.2, -1.9, 0, 0.5, 0, 0, 90], [-3.0, -2.3, 0, 0.5, 0, 0, 70], [-2.3, -3.2, 0, 0.5, 0, 0, 85], [-2.3, -4.4, 0, 0.5, 0, 0, 85], [-2.3, -6.0, 0, 1, 0, 0, 60], [1, -8.5, 1, 1, 5, -30, 40], [7, -8, 1, 2, 8, -55, 30], [13, -3, 2, 2, 12, -70, 25], [17, 6, 2, 3, 15, -60, 20], [21, 17, 2, 3, 18, -40, 20], [24, 26, 2, 3, 18, -30, 20]];
const VLUCHT_KEY='wandeling_route_v1';
const ET1_VLOER=2.6,ET2_HOOGTE=9,BASIS_SNELHEID=1.4;
function niveauY(n){const oog=(typeof OOG!=='undefined'?OOG:1.7);return n===0?oog:(n===1?ET1_VLOER+oog:ET2_HOOGTE);}
function vliegOudeRouteNaarDelen(chain){
  if(!chain||!chain.length)return [];
  if(chain.length<2)return chain.map(p=>p.slice());
  const V=(p)=>new THREE.Vector3(p[0],niveauY(p[2]),p[1]);
  const uit=[chain[0].slice()];
  for(let i=1;i<chain.length-1;i++){
    const a=V(chain[i-1]),b=V(chain[i]),c=V(chain[i+1]);
    const lenIn=b.distanceTo(a),lenOut=c.distanceTo(b);
    const r=Math.min(vliegRonding(chain[i][6]!==undefined?chain[i][6]:50),0.45*lenIn,0.45*lenOut);
    const dIn=new THREE.Vector3().subVectors(b,a).normalize(),dOut=new THREE.Vector3().subVectors(c,b).normalize();
    const sIn=new THREE.Vector3().copy(b).addScaledVector(dIn,-r),sUit=new THREE.Vector3().copy(b).addScaledVector(dOut,r);
    const pIn=chain[i].slice();pIn[0]=Math.round(sIn.x*100)/100;pIn[1]=Math.round(sIn.z*100)/100;
    const pUit=chain[i].slice();pUit[0]=Math.round(sUit.x*100)/100;pUit[1]=Math.round(sUit.z*100)/100;
    uit.push(pIn,pUit);
  }
  uit.push(chain[chain.length-1].slice());
  return uit;
}
function vluchtRoute(){
  try{
    const r=JSON.parse(localStorage.getItem(VLUCHT_KEY));
    if(r&&r.delen&&r.delen.length>1)return{punten:r.delen.map(p=>p.slice()),rustpunten:(r.rustpunten||[]).map(p=>p.slice())};
    if(r&&r.punten&&r.punten.length>1){
      if(r.punten[0].length>=4){const mig=vliegOudeRouteNaarDelen(r.punten);try{localStorage.setItem(VLUCHT_KEY,JSON.stringify({delen:mig,rustpunten:(r.rustpunten||[])}));}catch(e){}return{punten:mig,rustpunten:(r.rustpunten||[]).map(p=>p.slice())};}
      if(r.punten[0].length===3){const pts=r.punten.map((p,i)=>{const niv=p[1]<2.5?0:(p[1]<7?1:2);const s=(r.snelheden&&r.snelheden[i]!==undefined)?r.snelheden[i]:6;const fac=s<=7?1:(s<=14?2:3);return[p[0],p[2],niv,fac];});const mig=vliegOudeRouteNaarDelen(pts);try{localStorage.setItem(VLUCHT_KEY,JSON.stringify({delen:mig,rustpunten:(r.rustpunten||[])}));}catch(e){}return{punten:mig,rustpunten:(r.rustpunten||[]).map(p=>p.slice())};}
    }
  }catch(e){}
  return{punten:vliegOudeRouteNaarDelen(VLUCHT_PUNTEN),rustpunten:[]};
}

let vluchtActief=false,vluchtGepauzeerd=false,vluchtCurve=null,vluchtLengte=0,vluchtAfstand=0,vluchtCum=[],vluchtLaatst=performance.now(),vluchtYaw=0,vluchtPitch=0,vluchtFactoren=[],vluchtHoeken=[],vluchtHoekenH=[],vluchtBochten=[];
let vogelTopView=false,vliegMarkAan=true,vliegMini=false,vliegMarkGroep=null,topBewaard=null,topHoogte=32,topMidden=null,topMiddenAantal=-1;let vliegNummersVlucht=(function(){try{return localStorage.getItem('wandeling_nummers_vlucht')==='1';}catch(e){return false;}})();
// Bocht per punt (0–100): afsnijstraal van de hoek. 0 = vloeiend (6 m, de bocht
// begint ver vóór het punt), 100 = scherp (0,3 m, de route gaat bijna door
// het punt zelf en draait daar pas — dus pas binnen, bij een deuropening).
function vliegRonding(b){const bb=Math.max(0,Math.min(100,b===undefined?50:b));return 0.3+(1-bb/100)*5.7;}
function startVlucht(metNummers){vogelTopView=false;topBewaard=null;setTopViewKnoppen();const mn=document.getElementById('vliegMini');if(mn)mn.style.display='none';const vb=document.getElementById('vliegBeheer');if(vb)vb.style.display='none';if(metNummers){vliegBeheerAan=true;updateVliegMarkeringen();}else if(vliegNummersVlucht){vliegBeheerAan=true;updateVliegMarkeringen();}else{vliegBeheerZet(false);}const rt=vluchtRoute();stopTour();exitOverzicht();vlieg=true;document.getElementById('ruimtes').style.display='none';document.getElementById('panel').style.display='none';const _inv=vliegRouteInvoeg(rt.punten,rt.rustpunten||[]);const _ptsData=_inv.punten;const pts=_ptsData.map(p=>new THREE.Vector3(p[0],niveauY(p[2]),p[1]));vluchtFactoren=_ptsData.map(p=>p[3]||1);vluchtHoeken=_ptsData.map(p=>p[4]||0);vluchtHoekenH=_ptsData.map(p=>p[5]||0);vluchtCurve=new THREE.CurvePath();vluchtCum=[0];let loop=0;vluchtGaten=[];
const deelDir=(k)=>{const B=pts[2*k],E=pts[2*k+1];if(!B||!E)return null;const d=new THREE.Vector3().subVectors(E,B);if(d.length()<0.001)return null;return d.normalize();};
for(let k=0;k<pts.length;k+=2){
  const B=pts[k],E=pts[k+1];if(!E)break;
  if(B.distanceTo(E)>0.001){const ln=new THREE.LineCurve3(B,E);vluchtCurve.add(ln);loop+=ln.getLength();}
  vluchtCum.push(loop);
  if(k+2<pts.length){
    const B2=pts[k+2],E2=pts[k+3];if(!E2)break;
    const gap=E.distanceTo(B2);
    let d1=deelDir(k/2),d2=deelDir(k/2+1);
    if(!d1&&!d2){d1=new THREE.Vector3(0,0,1);d2=d1;}
    if(!d1)d1=d2;if(!d2)d2=d1;
    const gapEff=Math.max(gap,0.6);
    const c1=new THREE.Vector3().copy(E).addScaledVector(d1,gapEff/3);
    const c2=new THREE.Vector3().copy(B2).addScaledVector(d2,-gapEff/3);
    const bz=new THREE.CubicBezierCurve3(E,c1,c2,B2);vluchtCurve.add(bz);
    const gapLen=bz.getLength();loop+=gapLen;
    const hoekTussen=Math.acos(Math.max(-1,Math.min(1,d1.dot(d2))));
    vluchtGaten.push({midden:loop-gapLen/2,scherp:Math.min(1,(hoekTussen/Math.max(gap,0.8))/1.2)});
    vluchtCum.push(loop);
  }
}
vluchtLengte=loop;vluchtRustLijst=[];vluchtPauzeVerbruikt=new Set();vliegPauzePuntStop();const _rp=rt.rustpunten||[];for(let ri=0;ri<_rp.length;ri++){const rx=+_rp[ri][0]||0,rz=+_rp[ri][1]||0,duur=Math.max(0,+_rp[ri][2]||0),draai=_rp[ri][3]===1?1:(_rp[ri][3]===-1?-1:0);let bestS=0,bestD=1e18;const NS=400;const rVoor=typeof _rp[ri][4]==='number'?_rp[ri][4]:-1;let sMin=0,sMax=vluchtLengte;for(let si=0;si<=NS;si++){const s=sMin+(sMax-sMin)*si/NS;const u=vluchtLengte>0?Math.max(0,Math.min(1,s/vluchtLengte)):0;const pt=vluchtCurve.getPointAt(u);const dd=(pt.x-rx)*(pt.x-rx)+(pt.z-rz)*(pt.z-rz);if(dd<bestD){bestD=dd;bestS=s;}}const koersBij=(s)=>{const u=vluchtLengte>0?Math.max(0,Math.min(1,s/vluchtLengte)):0;const tg=vluchtCurve.getTangentAt(u);return vliegKompasNorm(-Math.atan2(-tg.x,-tg.z)*180/Math.PI);};const basis=koersBij(bestS);const kStart=(typeof _rp[ri][8]==='number'?_rp[ri][8]:basis),kEnd=(typeof _rp[ri][9]==='number'?_rp[ri][9]:basis);const H0=((kStart-basis+540)%360)-180,H1=((kEnd-basis+540)%360)-180;let delta;if(draai===1){delta=((H1-H0)%360+360)%360;}else if(draai===-1){delta=-(((H0-H1)%360+360)%360);}else{delta=((H1-H0+540)%360)-180;}const _p0=vluchtCurve.getPointAt(vluchtLengte>0?Math.max(0,Math.min(1,bestS/vluchtLengte)):0);const _dist=Math.hypot(rx-_p0.x,rz-_p0.z);vluchtRustLijst.push({punt:ri,cum:bestS,duur:duur,basis:basis,H0:H0,H1:H1,delta:delta,V:vluchtHoek(bestS),V0:(typeof _rp[ri][6]==='number'?_rp[ri][6]:vluchtHoek(bestS)),V1:(typeof _rp[ri][7]==='number'?_rp[ri][7]:(typeof _rp[ri][6]==='number'?_rp[ri][6]:vluchtHoek(bestS))),pr:[rx,rz],dist:_dist,kop:'Rustpunt '+(ri+1)+' — kijk '+Math.round(kStart)+'° → '+Math.round(kEnd)+'° ('+duur+' s)'});}vluchtRustLijst.sort((a,b)=>a.cum-b.cum);vliegRustInfoToon();
vluchtKompasBouw(rt.punten);vluchtYawStart=yaw;vluchtBlendT=0;vluchtAfstand=0;vluchtActief=true;vluchtGepauzeerd=false;vluchtYaw=yaw;vluchtPitch=pitch;vliegStopBalk('vlieg');}
function vliegStopBalk(stand){const bar=document.getElementById('vliegStop');if(!bar)return;const s=document.getElementById('vliegStopBtn'),v=document.getElementById('vliegVervolgBtn'),b=document.getElementById('vliegBeeindigBtn');if(stand==='uit'){bar.style.display='none';vliegProgressToon(false);return;}bar.style.display='flex';vliegProgressToon(true);vliegProgressUpdate();if(s)s.style.display=stand==='vlieg'?'':'none';if(v)v.style.display=stand==='pauze'?'':'none';if(b)b.style.display=stand==='pauze'?'':'none';}
let vliegProgressSleep=false;
let vliegProgZoom=(function(){try{const z=parseFloat(localStorage.getItem('wandeling_prog_zoom'));return (z>=1&&z<=4)?z:1;}catch(e){return 1;}})();
function vliegProgZoomZet(z){vliegProgZoom=Math.max(1,Math.min(4,Math.round(z*2)/2));const bn=document.getElementById('vliegProgBinnen');if(bn)bn.style.width=(vliegProgZoom*100)+'%';const lb=document.getElementById('vliegProgZoomPct');if(lb)lb.textContent=Math.round(vliegProgZoom*100)+'%';try{localStorage.setItem('wandeling_prog_zoom',String(vliegProgZoom));}catch(e){}vliegProgVolg(true);}
function vliegProgVolg(force){const sc=document.getElementById('vliegProgScroll');if(!sc||!vluchtLengte)return;if(vliegProgressSleep&&!force)return;const frac=Math.max(0,Math.min(1,vluchtAfstand/vluchtLengte));const target=frac*sc.scrollWidth;const marge=60;if(force||target<sc.scrollLeft+marge||target>sc.scrollLeft+sc.clientWidth-marge){sc.scrollLeft=Math.max(0,target-sc.clientWidth/2);}}
function vliegProgressMaak(){if(document.getElementById('vliegProgress'))return;document.body.insertAdjacentHTML('beforeend','<div id="vliegProgress" style="position:fixed;left:12px;right:12px;bottom:64px;z-index:13;display:none;gap:10px;align-items:center;background:rgba(20,26,20,.88);border:1px solid #d8cdb4;border-radius:999px;padding:8px 12px;box-shadow:0 2px 10px #0003;color:#fff;font-size:12px"><button id="vliegProgPlay" style="flex:0 0 auto;width:36px;height:36px;border-radius:50%;padding:0;font-size:16px">\u23f8</button><span id="vliegProgPunt" style="flex:0 0 auto;min-width:64px;text-align:right;font-weight:700">Punt 1 / 1</span><div id="vliegProgScroll" style="flex:1;overflow-x:auto;overscroll-behavior:contain;scrollbar-width:thin"><div id="vliegProgBinnen" style="position:relative;min-width:100%;display:flex;flex-direction:column;gap:2px"><div id="vliegProgTicks" style="position:relative;height:18px"></div><input id="vliegProgSlider" type="range" min="0" max="1000" step="1" value="0" style="flex:1;width:100%;accent-color:#e8a33d;cursor:pointer"></div></div><span style="flex:0 0 auto;display:flex;gap:2px;align-items:center"><button id="vliegProgZoomUit" title="Tijdlijn uitzoomen">−</button><span id="vliegProgZoomPct" style="min-width:40px;text-align:center;font-weight:700">100%</span><button id="vliegProgZoomIn" title="Tijdlijn inzoomen — vluchtpunten verder uit elkaar">+</button></span><span id="vliegProgPct" style="flex:0 0 auto;min-width:44px;text-align:left">0%</span><button id="vliegProgNummers" style="flex:0 0 auto;background:#fff;color:#1e3a2a;border:1px solid #1e3a2a;padding:8px 10px;border-radius:999px;font-weight:600;cursor:pointer;font-size:12px">123 Nummers: uit</button><button id="vliegProgBewaar" style="flex:0 0 auto;background:#e8a33d;color:#1e3a2a;border:1px solid #1e3a2a;padding:8px 10px;border-radius:999px;font-weight:600;cursor:pointer;font-size:12px">📌 Bewaar kijkrichting</button><button id="vliegProgStop" style="flex:0 0 auto;background:#9a3b2e;color:#fff;border:0;padding:8px 12px;border-radius:999px;font-weight:600;cursor:pointer">\u25a0 Stop</button></div>');
const play=document.getElementById('vliegProgPlay');const slider=document.getElementById('vliegProgSlider');const stop=document.getElementById('vliegProgStop');if(play)play.addEventListener('click',()=>{if(vluchtPauzePunt){vliegPauzeBevroren=!vliegPauzeBevroren;vliegPauzeBanner(true,vliegPauzeTekst());}else if(vluchtActief)pauzeerVlucht();else if(vluchtGepauzeerd)hervatVlucht();});if(stop)stop.addEventListener('click',()=>beeindigVlucht());const _pzi=document.getElementById('vliegProgZoomIn');if(_pzi)_pzi.addEventListener('click',()=>vliegProgZoomZet(vliegProgZoom+0.5));const _pzu=document.getElementById('vliegProgZoomUit');if(_pzu)_pzu.addEventListener('click',()=>vliegProgZoomZet(vliegProgZoom-0.5));const _psc=document.getElementById('vliegProgScroll');if(_psc)_psc.addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();vliegProgZoomZet(vliegProgZoom+(e.deltaY<0?0.5:-0.5));},{passive:false});vliegProgZoomZet(vliegProgZoom);
if(play)play.addEventListener('click',()=>{if(vluchtActief)pauzeerVlucht();else if(vluchtGepauzeerd)hervatVlucht();});
if(stop)stop.addEventListener('click',()=>beeindigVlucht());const bw=document.getElementById('vliegProgBewaar');if(bw)vliegTikKnop(bw,()=>vliegKijkBewaar());
const num=document.getElementById('vliegProgNummers');if(num){num.textContent=vliegNummersVlucht?'123 Nummers: aan':'123 Nummers: uit';num.style.background=vliegNummersVlucht?'#e8a33d':'#fff';num.addEventListener('click',()=>vliegNummersVluchtToggle());}
if(slider){slider.addEventListener('pointerdown',()=>{vliegProgressSleep=true;});slider.addEventListener('pointerup',()=>{vliegProgressSleep=false;vliegProgressUpdate();});slider.addEventListener('input',()=>{const frac=Number(slider.value)/1000;vliegProgressSpring(frac);});}}
function vliegKijkBewaar(){if(!vluchtCurve||(!vluchtActief&&!vluchtGepauzeerd))return;const h=Math.round((((-yaw*180/Math.PI)%360)+360)%360);let bi=0,bd=1e9;vluchtCum.forEach((c,i)=>{const d=Math.abs(c-vluchtAfstand);if(d<bd){bd=d;bi=i;}});const rt=vluchtRoute();if(!rt.punten[bi])return;rt.punten[bi][7]=h;try{localStorage.setItem(VLUCHT_KEY,JSON.stringify({delen:rt.punten}));}catch(e){}omSnapOpslaan();vluchtKompasBouw(rt.punten);const b=document.getElementById('vliegProgBewaar');if(b){b.textContent='\u2713 Bewaard bij punt '+(bi+1)+' ('+h+'\u00b0 '+vliegKompasNaam(h)+')';setTimeout(()=>{const b2=document.getElementById('vliegProgBewaar');if(b2)b2.textContent='\uD83D\uDCCC Bewaar kijkrichting';},2500);}}
function vliegNummersVluchtToggle(){vliegNummersVlucht=!vliegNummersVlucht;try{localStorage.setItem('wandeling_nummers_vlucht',vliegNummersVlucht?'1':'0');}catch(e){}if(vluchtActief||vluchtGepauzeerd){vliegBeheerAan=vliegNummersVlucht;updateVliegMarkeringen();}const b=document.getElementById('vliegProgNummers');if(b){b.textContent=vliegNummersVlucht?'123 Nummers: aan':'123 Nummers: uit';b.style.background=vliegNummersVlucht?'#e8a33d':'#fff';}}
function vliegProgressTicksBouw(){const wrap=document.getElementById('vliegProgTicks');if(!wrap)return;wrap.innerHTML='';if(!vluchtCum||vluchtCum.length<2||!vluchtLengte)return;for(let i=0;i<vluchtCum.length;i++){const frac=vluchtCum[i]/vluchtLengte;const tick=document.createElement('button');tick.type='button';tick.textContent=String(Math.floor(i/2)+1)+(i%2?'E':'B');tick.title='Spring naar deel '+(Math.floor(i/2)+1)+(i%2?' (eind)':' (begin)');tick.dataset.frac=String(frac);tick.style.cssText='position:absolute;top:0;left:'+(frac*100)+'%;transform:translateX(-50%);width:20px;height:18px;padding:0;font-size:9px;line-height:1;font-weight:700;border:0;border-radius:999px;background:#fff;color:#1e3a2a;cursor:pointer;box-shadow:0 1px 3px #0005';tick.addEventListener('click',()=>{vliegProgressSpring(Number(tick.dataset.frac));});wrap.appendChild(tick);}for(const pp of vluchtRustLijst){if(!vluchtLengte)break;const frac=pp.cum/vluchtLengte;const tick=document.createElement('button');tick.type='button';tick.textContent='⏸';tick.title='Spring naar rustpunt '+(pp.punt+1);tick.dataset.pauze='1';tick.dataset.frac=String(Math.max(0,(pp.cum-0.5)/vluchtLengte));tick.style.cssText='position:absolute;top:0;left:'+(frac*100)+'%;transform:translateX(-50%);width:20px;height:18px;padding:0;font-size:9px;line-height:1;font-weight:700;border:0;border-radius:999px;background:#e8a33d;color:#1e3a2a;cursor:pointer;box-shadow:0 1px 3px #0005';tick.addEventListener('click',()=>{vliegProgressSpring(Number(tick.dataset.frac));});wrap.appendChild(tick);}}
function vliegProgressTicksUpdate(){const wrap=document.getElementById('vliegProgTicks');if(!wrap)return;if(!vluchtCum||!vluchtLengte)return;let cur=0;for(let i=0;i<vluchtCum.length-1;i++){if(vluchtAfstand>=vluchtCum[i])cur=i;}let di=-1;Array.from(wrap.children).forEach((tick)=>{if(tick.dataset.pauze){tick.style.background='#e8a33d';tick.style.color='#1e3a2a';tick.style.transform='translateX(-50%)';return;}di++;const on=di===cur;tick.style.background=on?'#e8a33d':'#fff';tick.style.color=on?'#fff':'#1e3a2a';tick.style.transform='translateX(-50%) scale('+(on?'1.25':'1')+')';});}
function vliegProgressToon(aan){vliegProgressMaak();const el=document.getElementById('vliegProgress');if(el)el.style.display=aan?'flex':'none';if(aan){vliegProgressTicksBouw();const nb=document.getElementById('vliegProgNummers');if(nb){nb.textContent=vliegNummersVlucht?'123 Nummers: aan':'123 Nummers: uit';nb.style.background=vliegNummersVlucht?'#e8a33d':'#fff';}}}
function vliegProgressSpring(frac){if(!vluchtCurve||!vluchtLengte)return;frac=Math.max(0,Math.min(1,frac));vluchtAfstand=frac*vluchtLengte;if(typeof vliegPauzePuntStop==='function')vliegPauzePuntStop();for(const pp of vluchtRustLijst){if(pp.cum>=vluchtAfstand-0.01)vluchtPauzeVerbruikt.delete(pp.punt);}const u=frac;const p=vluchtCurve.getPointAt(u);const d=vluchtCurve.getTangentAt(u);vluchtYawStart=yaw;vluchtBlendT=0;vluchtYaw=vliegYawVanHeading(vluchtHeading(vluchtAfstand));vluchtPitch=-vluchtHoek(vluchtAfstand)*Math.PI/180;yaw=vluchtYaw;pitch=vluchtPitch;pos.set(p.x,p.y-OOG,p.z);vliegProgressUpdate(true);}
function vliegProgressUpdate(vanScrub){if(!vluchtCurve||!vluchtLengte)return;const el=document.getElementById('vliegProgress');if(!el||el.style.display==='none')return;const frac=Math.max(0,Math.min(1,vluchtAfstand/vluchtLengte));const slider=document.getElementById('vliegProgSlider');if(slider&&!vliegProgressSleep&&!vanScrub)slider.value=String(Math.round(frac*1000));vliegProgVolg(false);const pct=document.getElementById('vliegProgPct');if(pct)pct.textContent=Math.round(frac*100)+'%';const puntEl=document.getElementById('vliegProgPunt');if(puntEl){let idxP=0;for(let i=0;i<vluchtCum.length-1;i++){if(vluchtAfstand>=vluchtCum[i])idxP=i;}const totaal=Math.max(1,Math.floor(vluchtCum.length/2));puntEl.textContent='Deel '+(Math.floor(idxP/2)+1)+' / '+totaal;}const play=document.getElementById('vliegProgPlay');if(play)play.textContent=(vluchtGepauzeerd?'\u25b6':'\u23f8');vliegProgressTicksUpdate();}

// ---------- Rustpunt: stoppen + draaien van invlieg- naar uitvliegrichting ----------
let vluchtRustLijst=[],vluchtPauzeVerbruikt=new Set(),vluchtPauzePunt=null,vliegPauzeSleep=false;
let vliegPauzeBevroren=false;
function vliegPauzeBanner(aan,tekst){let b=document.getElementById('vliegPauzeBanner');if(aan){if(!b){document.body.insertAdjacentHTML('beforeend','<div id="vliegPauzeBanner" style="position:fixed;left:50%;transform:translateX(-50%);bottom:124px;z-index:12;display:flex;gap:8px;align-items:center;background:#1e3a2a;color:#fff;border:1px solid #e8a33d;border-radius:999px;padding:8px 14px;box-shadow:0 2px 12px rgba(0,0,0,.4);font-size:13px;white-space:nowrap"><span id="vliegPauzeTekst">⏸ Pauze</span><button id="vliegPauzeVerder" style="background:#e8a33d;color:#1e3a2a;border:0;padding:7px 14px;border-radius:999px;font-weight:700;cursor:pointer">▶ Verder</button></div>');vliegTikKnop(document.getElementById('vliegPauzeVerder'),()=>hervatVlucht());b=document.getElementById('vliegPauzeBanner');}b.style.display='flex';if(tekst){const t=document.getElementById('vliegPauzeTekst');if(t)t.textContent=tekst;}}else if(b){b.style.display='none';}}
function vliegPauzePuntStop(){vluchtPauzePunt=null;vliegPauzeSleep=false;vliegPauzeBevroren=false;vliegPauzeBanner(false);}
function vliegRustInfoToon(){if(!vluchtRustLijst.length)return;let b=document.getElementById('vliegPauzeInfo');if(!b){document.body.insertAdjacentHTML('beforeend','<div id="vliegPauzeInfo" style="position:fixed;left:50%;transform:translateX(-50%);top:70px;z-index:14;display:none;background:#1e3a2a;color:#fff;border:1px solid #e8a33d;border-radius:999px;padding:8px 16px;box-shadow:0 2px 12px rgba(0,0,0,.4);font-size:13px;white-space:nowrap"></div>');b=document.getElementById('vliegPauzeInfo');}b.textContent='⏸ Rustpunt(en) in deze vlucht: '+vluchtRustLijst.map(pp=>pp.kop).join(' · ');b.style.display='block';setTimeout(()=>{const b2=document.getElementById('vliegPauzeInfo');if(b2)b2.style.display='none';},5000);}
function vliegPauzeTekst(){const q=vluchtPauzePunt;if(!q)return '⏸ Pauze';if(q.fase==='heen')return '⏸ Naar rustpunt '+(q.punt+1)+'…';if(q.fase==='terug')return '⏸ Terug naar de route…';if(vliegPauzeBevroren)return '⏸ Rustpunt '+(q.punt+1)+' — gepauzeerd, druk ▶ om door te gaan';let s='⏸ Rustpunt '+(q.punt+1)+' — kijk rustig rond';if(q.duur>0){const over=Math.max(0,Math.ceil(q.duur-q.t));s+=' — nog '+over+' s';}return s;}
function vliegPauzePuntStart(pp){vluchtPauzeVerbruikt.add(pp.punt);vluchtPauzePunt={punt:pp.punt,cum:pp.cum,t:0,duur:pp.duur,V0:(typeof pp.V0==='number'?pp.V0:pp.V),H0:pp.H0,V1:(typeof pp.V1==='number'?pp.V1:pp.V),delta:pp.delta,basis:pp.basis,yawStart:yaw,pitchStart:pitch,blend:0,laatsteSec:-1};vluchtPauzePunt.detour=false;vluchtPauzePunt.fase='pauze';vluchtActief=false;vluchtGepauzeerd=true;vlieg=true;vliegStopBalk('pauze');vliegPauzeBanner(true,vliegPauzeTekst());}
function vliegHoekLerp(a,b,f){const d=((b-a+Math.PI*3)%(Math.PI*2))-Math.PI;return a+d*f;}
function updatePauzePunt(dt){const q=vluchtPauzePunt;if(!q)return;if(vliegPauzeSleep||vliegPauzeBevroren)return;if(q.fase==='heen'||q.fase==='terug'){const heen=q.fase==='heen';q.t+=dt;const dur=heen?q.durHeen:q.durTerug;const f=Math.min(1,q.t/dur),fs=f*f*(3-2*f);const ax=heen?q.van.x:q.naar.x,az=heen?q.van.z:q.naar.z,bx=heen?q.naar.x:q.van.x,bz=heen?q.naar.z:q.van.z;pos.set(ax+(bx-ax)*fs,pos.y,az+(bz-az)*fs);const dx=bx-pos.x,dz=bz-pos.z;if(Math.hypot(dx,dz)>0.05){const doelYaw=vliegYawVanHeading(vliegKompasNorm(-Math.atan2(-dx,-dz)*180/Math.PI));yaw=vliegHoekLerp(q.yawStart,doelYaw,Math.min(1,q.t/0.6));}if(q.t>=dur){if(heen){q.fase='pauze';q.t=0;q.yawStart=yaw;q.pitchStart=pitch;q.blend=0;q.laatsteSec=-1;vliegPauzeBanner(true,vliegPauzeTekst());}else{vliegPauzePuntStop();hervatVlucht();}}return;}if(q.blend<1)q.blend=Math.min(1,q.blend+dt/0.6);if(q.duur>0)q.t+=dt;const f=q.duur>0?Math.min(1,q.t/q.duur):0;const fs=f*f*(3-2*f);const H=q.H0+q.delta*fs,V=q.V0+(q.V1-q.V0)*fs;const doelYaw=vliegYawVanHeading(vliegKompasNorm(q.basis+H));const doelPitch=-V*Math.PI/180;const bf=q.blend*q.blend*(3-2*q.blend);yaw=vliegHoekLerp(q.yawStart,doelYaw,bf);pitch=q.pitchStart+(doelPitch-q.pitchStart)*bf;const sec=q.duur>0?Math.max(0,Math.ceil(q.duur-q.t)):-1;if(sec!==q.laatsteSec){q.laatsteSec=sec;vliegPauzeBanner(true,vliegPauzeTekst());}if(q.duur>0&&q.t>=q.duur){if(q.detour){q.fase='terug';q.t=0;q.yawStart=yaw;vliegPauzeBanner(true,vliegPauzeTekst());}else{vliegPauzePuntStop();hervatVlucht();}}}
function pauzeerVlucht(){if(!vluchtActief)return;vluchtActief=false;vluchtGepauzeerd=true;vlieg=true;vliegStopBalk('pauze');}
function hervatVlucht(){if(!vluchtGepauzeerd)return;const _q=vluchtPauzePunt;if(_q&&_q.detour&&(_q.fase==='pauze'||_q.fase==='heen')){if(_q.fase==='heen'){pos.set(_q.naar.x,pos.y,_q.naar.z);}_q.fase='terug';_q.t=0;_q.yawStart=yaw;vliegPauzeBanner(true,vliegPauzeTekst());return;}vliegPauzePuntStop();vluchtGepauzeerd=false;vluchtActief=true;vluchtYaw=yaw;vluchtPitch=pitch;vluchtYawStart=yaw;vluchtBlendT=0;vliegStopBalk('vlieg');}
function beeindigVlucht(){vliegPauzePuntStop();vluchtActief=false;vluchtGepauzeerd=false;vluchtAfstand=0;vliegStopBalk('uit');pos.y=Math.max(0,pos.y-OOG);vlieg=false;vliegBeheerZet(false);}
function stopVlucht(landen){if(!vluchtActief&&!vluchtGepauzeerd)return;vliegPauzePuntStop();vluchtActief=false;vluchtGepauzeerd=false;vliegBeheerZet(false);vliegStopBalk('uit');if(landen!==false){pos.y=Math.max(0,pos.y-OOG);vlieg=false;}}
// ---------- Opname: vogelvlucht als video (SBS 3D / VR180 / VR180 4K / VR360 / VR360 4K / 3D VR360 / 3D VR360 4K / 2D Full HD / 2D 4K) ----------
// Bediening: formaat + afspeelsnelheid (+ VR180-kwaliteit) kiezen, 🎥 Opnemen
// zet de opname scherp (knop wordt rood). ▶ Opslaan + vliegen start dan de
// opname i.p.v. live vliegen. De vlucht wordt beeldje voor beeldje gestuurd
// met vaste 30 fps, dus de opname duurt langer dan de vlucht zelf, maar elk
// beeldje is scherp en de snelheid is overal gelijk. De fotocode wordt hier
// niet gebruikt of veranderd.
// Timing: de opname loopt via WebCodecs (VideoEncoder) als de browser dat
// kan — elk beeldje krijgt een exact 30 fps-tijdstempel, zodat de snelheid
// klopt ongeacht hoe snel het renderen gaat. Zonder WebCodecs valt hij
// terug op MediaRecorder; dan stempelt de browser de beeldjes met de
// muurklok en loopt Full HD te snel en VR180 te langzaam/met stootjes.
// SBS: elk beeldje 2x gerenderd (linkeroog / rechteroog, 3,25 cm uit elkaar).
// VR180: per oog een GPU-kubus + equirect-shader. Scherp = kubus 2048,
//   video 5120×2560, 50 Mbps; Snel = kubus 1024, video 3840×1920, 30 Mbps.
//   Dezelfde kijkrichting- en oogafstand-logica als de VR180-foto.
//   Het canvas is van boven naar beneden georiënteerd, dus theta is hier
//   (vUv.y-0.5)*PI — andersom dan in de fotocode, waar de GL-readback
//   de rijen al omdraait en de foto daardoor rechtop uitkomt.
//   Anisotropie op de kubustextuur houdt de randen (kijkrichting ±90°)
//   scherper. VR180 blijft zachter dan SBS: dezelfde pixels dekken 180°
//   in plaats van ~70° gezichtsveld.
// Full HD: elk beeldje 1x gerenderd, gewone 2D-video.
// 4K 2D: hetzelfde als Full HD, maar 3840×2160 (60 Mbps) — scherper, zwaardere bestanden.
// Snelheid: de vlucht loopt per beeldje langzamer/sneller door (0,25×–2×),
//   dus de video speelt in slow motion of versneld af.
let vliegOpname=null;
let vliegOpnameGewapend=false;
let vliegOpnameFormaat='sbs';
let vliegOpnameSnelheid=1;
let vliegOpnameVR180Kwaliteit='scherp';
let vliegOpnameVanFrame=0,vliegOpnameTotFrame=0,vliegOpnameDeelNr=1,vliegOpnameTotaalFrames=0;
let vliegOpnameLogoCanvasVooraf=null;
let vliegOpnameLogoAan=false,vliegOpnameLogoPlek='rechts-onder',vliegOpnameLogoGrootte=384,vliegOpnameLogoImg=null,vliegOpnameLogoNaam='Conferentiewoning',vliegOpnameLogoDoorzichtigheid=100,vliegOpnameLogoMargeX=80,vliegOpnameLogoMargeY=20;
function vliegOpnameLogoLaad(src,naam){try{const img=new Image();img.onload=()=>{vliegOpnameLogoImg=img;vliegOpnameLogoNaam=naam||'Logo';const pv=document.getElementById('vliegOpnameLogoVoorbeeld');if(pv)pv.src=img.src;const tx=document.getElementById('vliegOpnameLogoTekst');if(tx)tx.textContent='Logo: '+vliegOpnameLogoNaam;};img.onerror=()=>{};img.src=src;return img;}catch(e){return null;}}
function vliegLogoVoorbeeldUpdate(){try{const img=document.getElementById('vliegOpnameLogoVoorbeeld');const box=document.getElementById('vliegLogoVoorbeeldBox');if(!img||!box)return;const bw=box.clientWidth||320,bh=box.clientHeight||150;const _afm=vliegOpnameAfmetingen(vliegOpnameFormaat);const w=Math.round(bw*(vliegOpnameLogoGrootte||384)/(_afm.W||3840));const h=Math.round(w*(img.naturalHeight||1)/(img.naturalWidth||1));const mx=Math.round(bw*(vliegOpnameLogoMargeX!=null?vliegOpnameLogoMargeX:80)/(_afm.W||3840)),my=Math.round(bh*(vliegOpnameLogoMargeY!=null?vliegOpnameLogoMargeY:20)/(_afm.H||1080));img.style.width=w+'px';img.style.height=h+'px';img.style.opacity=(vliegOpnameLogoDoorzichtigheid/100);img.style.left='auto';img.style.right='auto';img.style.top='auto';img.style.bottom='auto';if(vliegOpnameLogoPlek==='links-onder'){img.style.left=mx+'px';img.style.bottom=my+'px';}else if(vliegOpnameLogoPlek==='links-boven'){img.style.left=mx+'px';img.style.top=my+'px';}else if(vliegOpnameLogoPlek==='rechts-boven'){img.style.right=mx+'px';img.style.top=my+'px';}else if(vliegOpnameLogoPlek==='midden'){img.style.left=Math.round((bw-w)/2)+'px';img.style.top=Math.round((bh-h)/2)+'px';}else if(vliegOpnameLogoPlek==='midden-boven'){img.style.left=Math.round((bw-w)/2)+'px';img.style.top=my+'px';}else if(vliegOpnameLogoPlek==='midden-onder'){img.style.left=Math.round((bw-w)/2)+'px';img.style.bottom=my+'px';}else if(vliegOpnameLogoPlek==='midden-links'){img.style.left=mx+'px';img.style.top=Math.round((bh-h)/2)+'px';}else if(vliegOpnameLogoPlek==='midden-rechts'){img.style.right=mx+'px';img.style.top=Math.round((bh-h)/2)+'px';}else{img.style.right=mx+'px';img.style.bottom=my+'px';}}catch(e){}}
function vliegOpnameLogoBron(op){if(!op.logoAan||!op.logoImg||!op.logoImg.complete||!op.logoImg.naturalWidth)return renderer.domElement;try{if(!op.logoCanvas){op.logoCanvas=document.createElement('canvas');op.logoCanvas.width=op.W;op.logoCanvas.height=op.H;op.logoCtx=op.logoCanvas.getContext('2d');}const ctx=op.logoCtx;ctx.globalAlpha=1;ctx.shadowColor='transparent';ctx.shadowBlur=0;ctx.drawImage(renderer.domElement,0,0,op.W,op.H);const img=op.logoImg;const logoW=Math.round(op.logoGrootte!=null?op.logoGrootte:384);const logoH=Math.round(logoW*img.naturalHeight/img.naturalWidth);const margeX=Math.round(op.logoMargeX!=null?op.logoMargeX:80);const margeY=Math.round(op.logoMargeY!=null?op.logoMargeY:20);const isStereo=(op.formaat!=='hd2d'&&op.formaat!=='4k2d'&&!vliegOpnameIsVR360Mono(op.formaat));const isVR=(vliegOpnameIsVR180(op.formaat)||vliegOpnameIsVR360(op.formaat)||vliegOpnameIsVR360_3D(op.formaat));ctx.save();ctx.shadowColor='transparent';ctx.shadowBlur=0;ctx.shadowOffsetY=0;ctx.globalAlpha=(op.logoDoorzichtigheid!=null?op.logoDoorzichtigheid:100)/100;const teken=(x0,breedte,y0,hoogte)=>{y0=y0||0;hoogte=hoogte||hoogte;let x,y,w=logoW,h=logoH;if(isVR){const lat=75*Math.PI/180,rek=1/Math.cos(lat);w=Math.round(logoW*rek);if(op.logoPlek==='links-boven'||op.logoPlek==='rechts-boven'||op.logoPlek==='midden-boven'){y=Math.round(hoogte*(0.5-75/180)-h/2+margeY);}else if(op.logoPlek==='midden'||op.logoPlek==='midden-links'||op.logoPlek==='midden-rechts'){y=Math.round(hoogte*0.5-h/2);}else{y=Math.round(hoogte*(0.5+75/180)-h/2-margeY);}y=Math.max(0,Math.min(hoogte-h,y));if(op.logoPlek==='links-onder'||op.logoPlek==='links-boven'||op.logoPlek==='midden-links'){x=x0+margeX;}else if(op.logoPlek==='midden'||op.logoPlek==='midden-boven'||op.logoPlek==='midden-onder'){x=x0+Math.round((breedte-w)/2);}else{x=x0+breedte-margeX-w;}if(w<=breedte)x=Math.max(x0,Math.min(x0+breedte-w,x));}else{if(op.logoPlek==='links-onder'){x=x0+margeX;y=hoogte-margeY-h;}else if(op.logoPlek==='links-boven'){x=x0+margeX;y=margeY;}else if(op.logoPlek==='rechts-boven'){x=x0+breedte-margeX-w;y=margeY;}else if(op.logoPlek==='midden'){x=x0+Math.round((breedte-w)/2);y=Math.round((hoogte-h)/2);}else if(op.logoPlek==='midden-boven'){x=x0+Math.round((breedte-w)/2);y=margeY;}else if(op.logoPlek==='midden-onder'){x=x0+Math.round((breedte-w)/2);y=hoogte-margeY-h;}else if(op.logoPlek==='midden-links'){x=x0+margeX;y=Math.round((hoogte-h)/2);}else if(op.logoPlek==='midden-rechts'){x=x0+breedte-margeX-w;y=Math.round((hoogte-h)/2);}else{x=x0+breedte-margeX-w;y=hoogte-margeY-h;}}y+=y0;ctx.drawImage(img,x,y,w,h);};if(vliegOpnameIsTB(op.formaat)){teken(0,op.W,0,op.H/2);teken(0,op.W,op.H/2,op.H/2);}else if(isStereo){const half=op.W/2;teken(0,half);teken(half,half);}else teken(0,op.W);ctx.globalAlpha=1;ctx.restore();return op.logoCanvas;}catch(e){return renderer.domElement;}}
function vliegOpnameTotaalToon(){const el=document.getElementById('vliegOpnameTotaalTekst');if(el){el.textContent=vliegOpnameTotaalFrames?('✅ Totaal: '+vliegOpnameTotaalFrames+' frames ('+(vliegOpnameTotaalFrames/30).toFixed(1)+' s) — Van 0 tot '+(vliegOpnameTotaalFrames-1)+' ingevuld'):'';if(vliegOpnameTotaalFrames){el.style.background='#e8f5e9';el.style.border='2px solid #2e7d32';el.style.padding='4px 8px';el.style.borderRadius='6px';el.style.fontWeight='700';el.style.color='#1b5e20';}}}
function vliegOpnameTotaalToast(tekst){let b=document.getElementById('vliegTotaalToast');if(!b){document.body.insertAdjacentHTML('beforeend','<div id="vliegTotaalToast" style="position:fixed;left:50%;transform:translateX(-50%);bottom:110px;z-index:210;display:none;background:#1b5e20;color:#fff;border-radius:999px;padding:10px 18px;box-shadow:0 4px 24px rgba(0,0,0,.4);font-weight:700;font-size:14px;white-space:nowrap"></div>');b=document.getElementById('vliegTotaalToast');}b.textContent=tekst;b.style.display='block';clearTimeout(vliegOpnameTotaalToast._t);vliegOpnameTotaalToast._t=setTimeout(()=>{const x=document.getElementById('vliegTotaalToast');if(x)x.style.display='none';},5000);}
async function vliegOpnameTotaalBereken(){const _btn=document.getElementById('vliegOpnameTotaal');const _el=document.getElementById('vliegOpnameTotaalTekst');if(_el){_el.textContent='⏳ Bezig met berekenen…';_el.style.background='#fff3cd';_el.style.border='2px solid #e8a33d';_el.style.padding='4px 8px';_el.style.borderRadius='6px';}if(_btn){_btn.disabled=true;_btn.textContent='⏳ Bezig…';}await new Promise(r=>setTimeout(r,50));try{vliegOpslaan();startVlucht(false);let n=0,ss=0;while(ss<vluchtLengte&&n<144000){n++;ss+=vluchtSnelheid(ss)/OPNAME_FPS*vliegOpnameSnelheid;}n++;vliegOpnameTotaalFrames=n;vliegOpnameVanFrame=0;vliegOpnameTotFrame=n-1;vliegOpnameDeelNr=1;const _v=document.getElementById('vliegOpnameVan');if(_v)_v.value='0';const _t=document.getElementById('vliegOpnameTot');if(_t)_t.value=String(n-1);const _d=document.getElementById('vliegOpnameDeel');if(_d)_d.value='1';}catch(e){vliegOpnameTotaalToast('❌ Totaal berekenen lukte niet.');}try{stopVlucht(false);}catch(_){}try{openVliegBeheer();}catch(_){}vliegOpnameTotaalToon();if(_btn){_btn.disabled=false;_btn.textContent='🔢 Totaal berekenen';}if(vliegOpnameTotaalFrames)vliegOpnameTotaalToast('✅ Totaal berekend: '+vliegOpnameTotaalFrames+' frames ('+(vliegOpnameTotaalFrames/30).toFixed(1)+' s)');}
function vliegOpnameDeelZet(k,aantal){if(!vliegOpnameTotaalFrames){alert('Klik eerst op 🔢 Totaal berekenen.');return;}const T=vliegOpnameTotaalFrames,deel=Math.ceil(T/aantal);vliegOpnameDeelNr=k;vliegOpnameVanFrame=(k-1)*deel;vliegOpnameTotFrame=(k===aantal)?T-1:Math.min(k*deel-1,T-1);const v=document.getElementById('vliegOpnameVan');if(v)v.value=String(vliegOpnameVanFrame);const t=document.getElementById('vliegOpnameTot');if(t)t.value=String(vliegOpnameTotFrame);const d=document.getElementById('vliegOpnameDeel');if(d)d.value=String(k);vliegOpnameKnopUpdate();}
function vliegOpnameKwartZet(k){vliegOpnameDeelZet(k,4);}
const OPNAME_FPS=30,OPNAME_BREEDTE=1920,OPNAME_HOOGTE=1080,OPNAME_OOG=0.0325,OPNAME_OOG180=0.0315;
const vliegOpnameNoop=function(){};
function vliegOpnameIsVR180(f){return f==='vr180'||f==='vr180_4k';}
function vliegOpnameIsVR360(f){return f==='vr360'||f==='vr360_4k';}
function vliegOpnameIsVR360_3D(f){return f==='vr360_3d'||f==='vr360_3d_4k'||f==='vr360_3d_5760';}
function vliegOpnameIsTB(f){return f==='vr360_3d_5760';}
function vliegOpnameIsVR360Mono(f){return f==='vr360'||f==='vr360_4k';}
let vliegOpnameAanHetOpslaan=false,vliegOpnameOpslaanLabel='';
function vliegOpnameFormaatLabelVoor(f){if(f==='sbs_4k')return '3D SBS 4K';if(f==='vr180')return 'VR180';if(f==='vr180_4k')return 'VR180 4K';if(f==='vr360')return 'VR360';if(f==='vr360_4k')return 'VR360 4K';if(f==='vr360_3d')return 'VR360 3D';if(f==='vr360_3d_4k')return 'VR360 3D 4K';if(f==='vr360_3d_5760')return 'VR360 3D 5760 TB';if(f==='hd2d')return 'Full HD';if(f==='4k2d')return '4K 2D';return 'SBS 3D';}
function vliegOpnameFormaatLabel(){return vliegOpnameFormaatLabelVoor(vliegOpnameFormaat);}
function vliegOpnameAfmetingen(f){if(f==='sbs_4k')return{W:7680,H:2160,aspect:1920/1080};if(f==='hd2d')return{W:1920,H:1080,aspect:1920/1080};if(f==='4k2d')return{W:3840,H:2160,aspect:1920/1080};if(f==='vr180_4k')return{W:7680,H:3840,aspect:1};if(f==='vr360')return{W:5120,H:2560,aspect:2};if(f==='vr360_3d')return{W:7680,H:1920,aspect:4};if(f==='vr360_3d_4k')return{W:8192,H:2048,aspect:4};if(f==='vr360_3d_5760')return{W:5760,H:5760,aspect:1};if(f==='vr360_4k')return{W:7680,H:3840,aspect:2};if(f==='vr180')return vliegOpnameVR180Kwaliteit==='scherp'?{W:5120,H:2560,aspect:1}:{W:3840,H:1920,aspect:1};return{W:3840,H:1080,aspect:1920/1080};}
function vliegOpnameKnopUpdate(){const b=document.getElementById('vliegOpnemen');if(!b)return;const lb=vliegOpnameFormaatLabel();if(vliegOpnameGewapend){b.style.background='#c0392b';b.style.color='#fff';b.style.borderColor='#c0392b';b.textContent='● Opname aan ('+lb+')';}else{b.style.background='';b.style.color='';b.style.borderColor='';b.textContent='🎥 Opnemen ('+lb+')';}}
function vliegOpnameWapen(){if(vliegOpname)return;vliegOpnameGewapend=!vliegOpnameGewapend;vliegOpnameKnopUpdate();}
function vliegOpnameStatusToon(aan){let b=document.getElementById('vliegOpnameStatus');if(aan){if(!b){document.body.insertAdjacentHTML('beforeend','<div id="vliegOpnameStatus" style="position:fixed;left:50%;top:16px;transform:translateX(-50%);z-index:200;max-width:94vw;background:rgba(10,10,10,.92);color:#fff;border:2px solid #ff3b30;border-radius:14px;padding:12px 18px;box-shadow:0 4px 24px rgba(0,0,0,.5);text-align:center;font-family:sans-serif"><div id="vliegOpnameStatusTitel" style="font-size:20px;font-weight:800">🔴 OPNAME BEZIG — niet sluiten of verversen</div><div id="vliegOpnameStatusRegel" style="font-size:17px;font-weight:700;margin-top:4px">…</div><div style="height:14px;background:rgba(255,255,255,.18);border-radius:999px;overflow:hidden;margin:8px 6px 0"><div id="vliegOpnameStatusBalk" style="height:100%;width:0%;background:#7CFC00;border-radius:999px;transition:width .2s"></div></div><div id="vliegOpnameStatusPct" style="font-size:34px;font-weight:800;color:#7CFC00;margin-top:2px">0%</div><div style="font-size:12px;opacity:.85;margin-top:4px">Het beeld hieronder is de opname-canvas (7680×3840 bij VR180 4K) — daarom ziet het er half leeg / uitgerekt uit. Dat hoort zo; de opname zelf is wel goed.<br>Elk beeldje duurt bij 4K een paar seconden. Zolang het percentage oploopt, is hij bezig.</div><div style="margin-top:8px"><button id="vliegOpnameStatusStop" style="background:#c0392b;color:#fff;border:0;padding:9px 18px;border-radius:999px;font-weight:700;cursor:pointer;font-size:15px">■ Stoppen (dit deel opslaan)</button></div></div>');const sb=document.getElementById('vliegOpnameStatusStop');if(sb)vliegTikKnop(sb,()=>vliegOpnameStop());b=document.getElementById('vliegOpnameStatus');}if(b)b.style.display='block';}else if(b){b.style.display='none';}}
function vliegOpnameOpslaanToon(titel,regel,pc){let b=document.getElementById('vliegOpnameStatus');if(!b){vliegOpnameStatusToon(true);b=document.getElementById('vliegOpnameStatus');}if(b)b.style.display='block';const _lb=vliegOpnameOpslaanLabel||'';if(_lb){if(titel.indexOf('VIDEO OPSLAAN')>=0&&titel.indexOf(_lb)<0)titel=titel.replace('VIDEO OPSLAAN','VIDEO OPSLAAN — '+_lb);if(regel.indexOf(_lb)!==0)regel=_lb+' — '+regel;}const t=document.getElementById('vliegOpnameStatusTitel');if(t)t.textContent=titel;const r=document.getElementById('vliegOpnameStatusRegel');if(r)r.textContent=regel;const pp=document.getElementById('vliegOpnameStatusPct');if(pp)pp.textContent=(pc>=100?'Klaar':pc+'%');const bb=document.getElementById('vliegOpnameStatusBalk');if(bb)bb.style.width=pc+'%';const el=document.getElementById('vliegOpnameTekst');if(el)el.textContent=titel+' — '+regel+' ('+pc+'%)';}
function vliegOpnameWacht(ms){return new Promise(r=>setTimeout(r,ms));}
async function webmMuxAsync(frames,W,H,fps,opVoortgang){
  frames=frames.slice().sort((a,b)=>a.index-b.index);
  const msPerFrame=1000/fps;const duurMs=frames.length*msPerFrame;
  const ebml=webmEl('1A45DFA3',webmConcat([webmEl('4286',webmUint(1,1)),webmEl('42F7',webmUint(1,1)),webmEl('42F2',webmUint(4,1)),webmEl('42F3',webmUint(8,1)),webmEl('4282',webmStr('webm')),webmEl('4287',webmUint(2,1)),webmEl('4285',webmUint(2,1))]));
  const duurBuf=new Uint8Array(8);new DataView(duurBuf.buffer).setFloat64(0,duurMs,false);
  const info=webmEl('1549A966',webmConcat([webmEl('2AD7B1',webmUint(1000000,3)),webmEl('4489',duurBuf),webmEl('5741',webmStr('Conferentiewoning')),webmEl('5742',webmStr('Conferentiewoning'))]));
  const tracks=webmEl('1654AE6B',webmEl('AE',webmConcat([webmEl('D7',webmUint(1,1)),webmEl('73C5',webmUint(1,1)),webmEl('83',webmUint(1,1)),webmEl('86',webmStr('V_VP9')),webmEl('E0',webmConcat([webmEl('B0',webmUint(W,2)),webmEl('BA',webmUint(H,2)),webmEl('54B0',webmUint(W,2)),webmEl('54BA',webmUint(H,2))]))])));
  const nClusters=Math.max(1,Math.ceil(frames.length/150));const clusters=[];
  for(let start=0;start<frames.length;start+=150){
    const deel=frames.slice(start,start+150);const clusterTs=Math.round(deel[0].index*msPerFrame);
    const blokken=[webmEl('E7',webmUint(clusterTs,4))];
    deel.forEach(fr=>{const tc=Math.round(fr.index*msPerFrame)-clusterTs;const kop=new Uint8Array(4);kop[0]=0x81;kop[1]=(tc>>8)&0xFF;kop[2]=tc&0xFF;kop[3]=fr.key?0x80:0x00;blokken.push(webmEl('A3',webmConcat([kop,fr.data])));});
    clusters.push(webmEl('1F43B675',webmConcat(blokken)));
    if(opVoortgang)opVoortgang(clusters.length,nClusters);
    await vliegOpnameWacht(0);
  }
  const segmentPayload=webmConcat([info,tracks].concat(clusters));const segId=webmId('18538067');const segSize=new Uint8Array(8);segSize.fill(0xFF);segSize[0]=0x01;
  return new Blob([webmConcat([ebml,webmConcat([segId,segSize,segmentPayload])])],{type:'video/webm'});
}
function vliegOpnameBalkUpdate(){const op=vliegOpname;if(!op||vliegOpnameAanHetOpslaan)return;const pc=Math.round(100*op.frame/op.frames);const globaalVan=(op.vanFrame||0);const globaalTot=globaalVan+op.frames-1;const deelTxt=(op.deelTekst||'');const regel='Opname '+vliegOpnameFormaatLabelVoor(op.formaat||vliegOpnameFormaat)+deelTxt+' — beeldje '+(globaalVan+(op.frame||0))+' van '+globaalTot;const el=document.getElementById('vliegOpnameTekst');if(el)el.textContent='🔴 '+regel+' ('+pc+'%)';const r=document.getElementById('vliegOpnameStatusRegel');if(r)r.textContent=regel;const p=document.getElementById('vliegOpnameStatusPct');if(p)p.textContent=pc+'%';const _b=document.getElementById('vliegOpnameStatusBalk');if(_b)_b.style.width=pc+'%';}
// ---------- WebM-muxer (minimaal, voor VP9-frames uit WebCodecs) ----------
// WebCodecs geeft losse geëncodeerde frames zonder container; deze muxer
// schrijft ze weg als een afspeelbaar .webm-bestand (geen SeekHead/Cues —
// afspelen werkt, zoeken is wat minder precies).
function webmVint(n){
  for(let len=1;len<=8;len++){
    if(n<Math.pow(2,7*len)){
      const out=new Uint8Array(len);let v=n;
      for(let i=len-1;i>=1;i--){out[i]=v&0xFF;v=Math.floor(v/256);}
      out[0]=(1<<(8-len))|v;
      return out;
    }
  }
  throw new Error('webm: te groot');
}
function webmUint(n,bytes){
  const out=new Uint8Array(bytes);
  for(let i=bytes-1;i>=0;i--){out[i]=n&0xFF;n=Math.floor(n/256);}
  return out;
}
function webmStr(s){
  const out=new Uint8Array(s.length);
  for(let i=0;i<s.length;i++)out[i]=s.charCodeAt(i)&0xFF;
  return out;
}
function webmId(hex){
  const out=new Uint8Array(hex.length/2);
  for(let i=0;i<out.length;i++)out[i]=parseInt(hex.substr(i*2,2),16);
  return out;
}
function webmEl(idHex,payload){
  const id=webmId(idHex),size=webmVint(payload.length);
  const out=new Uint8Array(id.length+size.length+payload.length);
  out.set(id,0);out.set(size,id.length);out.set(payload,id.length+size.length);
  return out;
}
function webmConcat(list){
  let len=0;list.forEach(a=>{len+=a.length;});
  const out=new Uint8Array(len);let o=0;
  list.forEach(a=>{out.set(a,o);o+=a.length;});
  return out;
}
function webmMux(frames,W,H,fps){
  frames=frames.slice().sort((a,b)=>a.index-b.index);
  const msPerFrame=1000/fps;
  const duurMs=frames.length*msPerFrame;
  const ebml=webmEl('1A45DFA3',webmConcat([
    webmEl('4286',webmUint(1,1)),
    webmEl('42F7',webmUint(1,1)),
    webmEl('42F2',webmUint(4,1)),
    webmEl('42F3',webmUint(8,1)),
    webmEl('4282',webmStr('webm')),
    webmEl('4287',webmUint(2,1)),
    webmEl('4285',webmUint(2,1))
  ]));
  const duurBuf=new Uint8Array(8);new DataView(duurBuf.buffer).setFloat64(0,duurMs,false);
  const info=webmEl('1549A966',webmConcat([
    webmEl('2AD7B1',webmUint(1000000,3)),
    webmEl('4489',duurBuf),
    webmEl('5741',webmStr('Conferentiewoning')),
    webmEl('5742',webmStr('Conferentiewoning'))
  ]));
  const tracks=webmEl('1654AE6B',webmEl('AE',webmConcat([
    webmEl('D7',webmUint(1,1)),
    webmEl('73C5',webmUint(1,1)),
    webmEl('83',webmUint(1,1)),
    webmEl('86',webmStr('V_VP9')),
    webmEl('E0',webmConcat([
      webmEl('B0',webmUint(W,2)),
      webmEl('BA',webmUint(H,2)),
      webmEl('54B0',webmUint(W,2)),
      webmEl('54BA',webmUint(H,2))
    ]))
  ])));
  // Clusters om de 150 frames (5 s), zodat de SimpleBlock-tijdstempels
  // klein blijven (int16, milliseconden, relatief aan de cluster)
  const clusters=[];
  for(let start=0;start<frames.length;start+=150){
    const deel=frames.slice(start,start+150);
    const clusterTs=Math.round(deel[0].index*msPerFrame);
    const blokken=[webmEl('E7',webmUint(clusterTs,4))];
    deel.forEach(fr=>{
      const tc=Math.round(fr.index*msPerFrame)-clusterTs;
      const kop=new Uint8Array(4);
      kop[0]=0x81;kop[1]=(tc>>8)&0xFF;kop[2]=tc&0xFF;kop[3]=fr.key?0x80:0x00;
      blokken.push(webmEl('A3',webmConcat([kop,fr.data])));
    });
    clusters.push(webmEl('1F43B675',webmConcat(blokken)));
  }
  const segmentPayload=webmConcat([info,tracks].concat(clusters));
  const segId=webmId('18538067');
  const segSize=new Uint8Array(8);segSize.fill(0xFF);segSize[0]=0x01; // onbekende grootte
  return new Blob([webmConcat([ebml,webmConcat([segId,segSize,segmentPayload])])],{type:'video/webm'});
}
// VR180-spullen: kubussen worden opnieuw gebouwd als de kwaliteit wisselt;
// shader/scene blijven staan
let vr180CubeL=null,vr180CubeR=null,vr180EqScene=null,vr180EqMat=null,vr180Dummy=null,vr180KwaliteitGebouwd='';
function vr180Voorbereid(kwaliteit){
  if(!vr180CubeL||vr180KwaliteitGebouwd!==kwaliteit){
    if(vr180CubeL){try{vr180CubeL.renderTarget.dispose();}catch(e){}try{vr180CubeR.renderTarget.dispose();}catch(e){}}
    const kubusMaat=kwaliteit==='4k'?3072:(kwaliteit==='scherp'?2048:1024);
    const rtOpt={generateMipmaps:true,minFilter:THREE.LinearMipmapLinearFilter};
    vr180CubeL=new THREE.CubeCamera(0.05,2000,new THREE.WebGLCubeRenderTarget(kubusMaat,rtOpt));
    vr180CubeR=new THREE.CubeCamera(0.05,2000,new THREE.WebGLCubeRenderTarget(kubusMaat,rtOpt));
    let maxAniso=1;try{maxAniso=renderer.capabilities.getMaxAnisotropy();}catch(e){}
    vr180CubeL.renderTarget.texture.anisotropy=maxAniso;
    vr180CubeR.renderTarget.texture.anisotropy=maxAniso;
    vr180KwaliteitGebouwd=kwaliteit;
  }
  if(vr180EqMat)return;
  vr180EqMat=new THREE.ShaderMaterial({
    uniforms:{tCube:{value:null},uFwd:{value:new THREE.Vector3(0,0,-1)},uRgt:{value:new THREE.Vector3(1,0,0)},uUp:{value:new THREE.Vector3(0,1,0)},u360:{value:0}},
    vertexShader:'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy, 0.0, 1.0); }',
    fragmentShader:'uniform samplerCube tCube; uniform vec3 uFwd; uniform vec3 uRgt; uniform vec3 uUp; uniform float u360; varying vec2 vUv;\n'+
      'vec3 lin2srgb(vec3 c){ return mix(c*12.92, 1.055*pow(max(c, vec3(0.0)), vec3(1.0/2.4))-0.055, step(0.0031308, c)); }\n'+
      'void main(){ float phi=(vUv.x-0.5)*3.14159265*(u360>0.5?2.0:1.0); float theta=(vUv.y-0.5)*3.14159265; float cT=cos(theta); vec3 dir=uFwd*(cos(phi)*cT)+uRgt*(sin(phi)*cT)+uUp*sin(theta); vec3 col=textureCube(tCube, dir).rgb; gl_FragColor=vec4(lin2srgb(col), 1.0); }',
    side:THREE.DoubleSide,depthTest:false,depthWrite:false
  });
  vr180EqScene=new THREE.Scene();
  const quad=new THREE.Mesh(new THREE.PlaneGeometry(2,2),vr180EqMat);
  quad.frustumCulled=false;
  vr180EqScene.add(quad);
  vr180Dummy=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
}
let vliegOpnameWatchdog=0,vliegOpnameAlHerstart=false;
function vliegOpnameHerstart(){
  const op=vliegOpname;if(!op)return;
  op.gestopt=true;
  if(op.raf){try{cancelAnimationFrame(op.raf);}catch(_){}try{clearTimeout(op.raf);}catch(_){}}
  try{if(op.encoder)op.encoder.close();}catch(_){}
  try{if(op.recorder&&op.recorder.state!=='inactive')op.recorder.stop();}catch(_){}
  try{if(op.stream)op.stream.getTracks().forEach(x=>x.stop());}catch(_){}
  try{renderer.render=op.renderOrig;renderer.setPixelRatio(op.pixelRatioOrig||1);renderer.setSize(innerWidth,innerHeight);camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();}catch(_){}
  vliegOpname=null;vliegOpnameAanHetOpslaan=false;vliegOpnameOpslaanLabel='';
  try{const _r=document.getElementById('vliegOpnameStatusRegel');if(_r)_r.textContent='Eerste beeldje kwam niet door — opname wordt automatisch opnieuw gestart…';}catch(_){}
  try{const _b=document.getElementById('vliegOpnameBalk');if(_b)_b.style.display='none';}catch(_){}
  setTimeout(()=>{try{stopVlucht();}catch(_){}try{startVliegOpname();}catch(_){}},400);
}
const vliegOpnameBitrateStandaard={sbs:20,sbs_4k:80,vr180_4k:140,vr180:50,vr360_4k:80,vr360_3d_4k:80,vr360_3d_5760:120,vr360_3d:60,vr360:50,hd2d:20,'4k2d':60};
let vliegOpnameBitratePerFormaat=Object.assign({},vliegOpnameBitrateStandaard);
try{const _op=JSON.parse(localStorage.getItem('vliegOpnameBitrate')||'{}');for(const k in _op){if(vliegOpnameBitrateStandaard[k]!=null)vliegOpnameBitratePerFormaat[k]=Math.max(5,Math.min(300,Math.round(+_op[k])||vliegOpnameBitrateStandaard[k]));}}catch(_){}
function vliegOpnameBitrateVoor(f){const v=vliegOpnameBitratePerFormaat[f];if(v!=null)return v*1000000;return 20000000;}
function vliegOpnameBitrateOpslaan(){try{localStorage.setItem('vliegOpnameBitrate',JSON.stringify(vliegOpnameBitratePerFormaat));}catch(_){}}
function vliegOpnameBitrateVeldVernieuwen(){const el=document.getElementById('vliegOpnameBitrate');if(el)el.value=String(vliegOpnameBitratePerFormaat[vliegOpnameFormaat]??vliegOpnameBitrateStandaard[vliegOpnameFormaat]??20);}

// Encoder-test voor VR360 3D 4K: probeer meerdere configuraties echt uit
// (2 testbeeldjes encoderen), zodat we niet stil terugvallen op MediaRecorder.
async function vliegEncoderTest360_4K(W,H,bitrate){
  const niveaus=['51','52','60','61','62'];
  const versnellingen=['prefer-hardware','prefer-software','no-preference'];
  const latenties=['quality','realtime'];
  const bitrates=[bitrate,40000000];
  const pogingen=[];
  // Eerst de huidige configuratie, daarna variaties in een vaste volgorde.
  pogingen.push({codec:'vp09.00.51.08',hardwareAcceleration:'prefer-software',latencyMode:'quality',bitrate:bitrate});
  pogingen.push({codec:'vp09.00.60.08',hardwareAcceleration:'prefer-hardware',latencyMode:'quality',bitrate:bitrate});
  for(const hw of versnellingen)for(const niv of niveaus)for(const lat of latenties)for(const br of bitrates){
    const c={codec:'vp09.00.'+niv+'.08',hardwareAcceleration:hw,latencyMode:lat,bitrate:br};
    if(!pogingen.some(x=>x.codec===c.codec&&x.hardwareAcceleration===c.hardwareAcceleration&&x.latencyMode===c.latencyMode&&x.bitrate===c.bitrate))pogingen.push(c);
  }
  const regels=[];let gevonden=null;
  const testCanvas=document.createElement('canvas');testCanvas.width=W;testCanvas.height=H;
  const tctx=testCanvas.getContext('2d');tctx.fillStyle='#336699';tctx.fillRect(0,0,W,H);
  tctx.fillStyle='#ffffff';tctx.fillRect(0,0,400,400);
  for(const p of pogingen){
    const cfg={codec:p.codec,width:W,height:H,bitrate:p.bitrate,framerate:OPNAME_FPS,keyframeInterval:90,hardwareAcceleration:p.hardwareAcceleration,latencyMode:p.latencyMode};
    const label=p.codec+' / '+p.hardwareAcceleration+' / '+p.latencyMode+' / '+Math.round(p.bitrate/1000000)+' Mbps';
    try{
      const sup=await VideoEncoder.isConfigSupported(cfg);
      if(!sup||!sup.supported){regels.push('✗ '+label+' — niet ondersteund');continue;}
      let uit=0,fout=null;
      const enc=new VideoEncoder({output:()=>{uit++;},error:e=>{fout=e;}});
      enc.configure(cfg);
      for(let i=0;i<2;i++){const vf=new VideoFrame(testCanvas,{timestamp:Math.round(i*1000000/OPNAME_FPS),duration:Math.round(1000000/OPNAME_FPS),alpha:'discard'});enc.encode(vf,{keyFrame:i===0});vf.close();}
      await Promise.race([enc.flush(),new Promise((_,rej)=>setTimeout(()=>rej(new Error('time-out')),15000))]);
      enc.close();
      if(fout)throw fout;
      if(uit<2){regels.push('✗ '+label+' — maar '+uit+' van 2 testbeeldjes terug');continue;}
      regels.push('✓ '+label+' — WERKT');
      gevonden=cfg;break;
    }catch(e){regels.push('✗ '+label+' — fout: '+((e&&e.message)||e));}
  }
  return {gevonden:gevonden,rapport:regels.join('\n'),direct:(!!gevonden&&regels.length===1)};
}


async function vliegEncoderTest8K(){
  if(!window.VideoEncoder||!window.VideoFrame){alert('Deze browser heeft geen WebCodecs.');return;}
  const maten=[{W:5760,H:5760,br:120000000,label:'VR360 3D 5760 top-bottom (per oog 5760×2880)'},{W:5120,H:5120,br:100000000,label:'VR360 3D 5120 top-bottom (per oog 5120×2560)'}];
  let rapport='ENCODER-TEST 360 3D GROOT\n';
  for(const m of maten){
    rapport+='\n'+m.label+'\n'+m.W+'×'+m.H+' bij '+Math.round(m.br/1000000)+' Mbps\n';
    const t0=performance.now();
    try{
      const test=await vliegEncoderTest360_4K(m.W,m.H,m.br);
      const sec=((performance.now()-t0)/1000).toFixed(1);
      rapport+=test.rapport+'\nTestduur: '+sec+' sec\n';
    }catch(e){rapport+='✗ test zelf mislukt: '+((e&&e.message)||e)+'\n';}
  }
  alert(rapport);
}

async function startVliegOpname(){
  if(vliegOpname)return;
  if(!window.MediaRecorder&&!window.VideoEncoder){alert('Deze browser kan geen video opnemen.');return;}
  const rt=vluchtRoute();if(!rt.punten||rt.punten.length<2){alert('Maak eerst een route met minstens 2 punten.');return;}
  vliegOpslaan();
  const formaat=vliegOpnameFormaat;
  const snelheid=vliegOpnameSnelheid;
  const kwaliteit=formaat==='vr180_4k'||formaat==='vr360_4k'||formaat==='vr360_3d_4k'||formaat==='vr360_3d_5760'?'4k':(formaat==='vr360'||formaat==='vr360_3d'?'scherp':vliegOpnameVR180Kwaliteit);
  const afm=vliegOpnameAfmetingen(formaat);
  const renderOrig=renderer.render.bind(renderer);
  const pixelRatioOrig=renderer.getPixelRatio();
  let bitrate=vliegOpnameBitrateVoor(formaat);
  // WebCodecs proberen: exacte 30 fps-tijdstempels, ongeacht de rendersnelheid
  let encoder=null,webmChunks=[],encoderFouten=[];
  if(window.VideoEncoder&&window.VideoFrame){
    try{
      let cfg=null;
      if(formaat==='vr360_3d_4k'||formaat==='vr360_3d_5760'){
        const test=await vliegEncoderTest360_4K(afm.W,afm.H,bitrate);
        if(test.gevonden){
          cfg=test.gevonden;
          if(!test.direct&&!confirm('ENCODER-TEST '+vliegOpnameFormaatLabelVoor(formaat)+' ('+afm.W+'×'+afm.H+')\n\n'+test.rapport+'\n\nMet de werkende configuratie wordt opgenomen via WebCodecs (exacte 30 fps).\n\nOK = opname starten, Annuleren = stoppen.'))return;
        }else{
          if(!confirm('ENCODER-TEST '+vliegOpnameFormaatLabelVoor(formaat)+' ('+afm.W+'×'+afm.H+')\n\nGEEN enkele configuratie werkt:\n\n'+test.rapport+'\n\nDoorgaan kan alleen via MediaRecorder en dat geeft een schokkerige opname.\n\nOK = toch opnemen via MediaRecorder, Annuleren = stoppen.'))return;
        }
      }else{
        const codec=afm.W>4096?'vp09.00.60.08':'vp09.00.51.08';
        cfg={codec:codec,width:afm.W,height:afm.H,bitrate:bitrate,framerate:OPNAME_FPS,keyframeInterval:90,hardwareAcceleration:'prefer-hardware',latencyMode:'quality'};
      }
      const sup=cfg?await VideoEncoder.isConfigSupported(cfg):null;
      if(sup&&sup.supported){
        encoder=new VideoEncoder({
          output:(chunk,meta)=>{
            const buf=new Uint8Array(chunk.byteLength);chunk.copyTo(buf);
            const idx=Math.round(chunk.timestamp/(1000000/OPNAME_FPS));
            webmChunks.push({data:buf, key:chunk.type==='key', index:idx});
          },
          error:(e)=>{encoderFouten.push(e);try{console.error('VideoEncoder-fout:',e);}catch(_){}}
        });
        encoder.configure(cfg);
      }
    }catch(e){encoder=null;webmChunks=[];encoderFouten=[];}
  }
  // MediaRecorder als terugval (oud gedrag: snelheid hangt dan van de rendersnelheid af)
  let stream=null,track=null,recorder=null,mime='';
  if(!encoder){
    mime=['video/webm;codecs=vp9','video/webm;codecs=vp8','video/webm'].find(m=>MediaRecorder.isTypeSupported(m))||'';
  }
  try{
    renderer.render=vliegOpnameNoop; // animate-loop rendert even niets
    renderer.setPixelRatio(1); // canvas wordt precies afm.W × afm.H (geen retina-vergroting)
    renderer.setSize(afm.W,afm.H,false);
    camera.aspect=afm.aspect;camera.updateProjectionMatrix();
    if(vliegOpnameIsVR180(formaat)||vliegOpnameIsVR360(formaat)||vliegOpnameIsVR360_3D(formaat))vr180Voorbereid(kwaliteit);
    if(!encoder){
      if(vliegOpnameLogoAan&&vliegOpnameLogoImg){const _lc=document.createElement('canvas');_lc.width=afm.W;_lc.height=afm.H;vliegOpnameLogoCanvasVooraf=_lc;stream=_lc.captureStream(0);track=stream.getVideoTracks()[0];}else{stream=renderer.domElement.captureStream(0);track=stream.getVideoTracks()[0];}
      if(!track||!track.requestFrame){try{stream.getTracks().forEach(x=>x.stop());}catch(e){}stream=renderer.domElement.captureStream(OPNAME_FPS);track=null;}
      recorder=new MediaRecorder(stream,{mimeType:mime||undefined,videoBitsPerSecond:bitrate});
    }
  }catch(e){
    if(encoder){try{encoder.close();}catch(_){}}
    renderer.render=renderOrig;renderer.setPixelRatio(pixelRatioOrig);renderer.setSize(innerWidth,innerHeight);
    camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
    alert('Opname kon niet starten.');return;
  }
  const chunks=[];
  if(recorder){
    recorder.ondataavailable=e=>{if(e.data&&e.data.size)chunks.push(e.data);};
    recorder.onstop=()=>{vliegOpnameKlaar();};
  }
  startVlucht(false);
  vluchtActief=false;vluchtGepauzeerd=true; // live-vlucht uit: de opname stuurt
  vliegStopBalk('uit');
  // Beeldje-afstanden: vlucht stap voor stap met 1/30 s doorlopen,
  // met de gekozen afspeelsnelheid (0,25× = 4x zoveel beeldjes = slow motion)
  const afstanden=[];let s=0;
  while(s<vluchtLengte&&afstanden.length<144000){afstanden.push(s);s+=vluchtSnelheid(s)/OPNAME_FPS*snelheid;}
  afstanden.push(vluchtLengte);
  let opVan=Math.max(0,Math.floor(vliegOpnameVanFrame)||0);let opTot=(vliegOpnameTotFrame>0)?Math.floor(vliegOpnameTotFrame):afstanden.length-1;opTot=Math.min(opTot,afstanden.length-1);
  if(opVan>=afstanden.length){alert('Van-frame '+opVan+' ligt voorbij het einde (totaal '+afstanden.length+' frames).');try{stopVlucht();}catch(_){}return;}
  if(opTot<opVan){alert('Tot-frame moet groter zijn dan Van-frame.');try{stopVlucht();}catch(_){}return;}
  const opDeelTekst=(opVan>0||opTot<afstanden.length-1)?(' · deel '+vliegOpnameDeelNr+' (frame '+opVan+'–'+opTot+')'):'';
  const afstandenDeel=afstanden.slice(opVan,opTot+1);
  const s0=afstandenDeel[0];yaw=vliegYawVanHeading(vluchtHeading(s0));pitch=-vluchtHoek(s0)*Math.PI/180;
  vliegOpname={recorder,chunks,mime,stream,track,encoder,webmChunks,encoderFouten,logoAan:vliegOpnameLogoAan,logoImg:vliegOpnameLogoImg,logoPlek:vliegOpnameLogoPlek,logoGrootte:vliegOpnameLogoGrootte,logoDoorzichtigheid:vliegOpnameLogoDoorzichtigheid,logoMargeX:vliegOpnameLogoMargeX,logoMargeY:vliegOpnameLogoMargeY,logoCanvas:(typeof vliegOpnameLogoCanvasVooraf!=='undefined'?vliegOpnameLogoCanvasVooraf:null),logoCtx:(typeof vliegOpnameLogoCanvasVooraf!=='undefined'&&vliegOpnameLogoCanvasVooraf?vliegOpnameLogoCanvasVooraf.getContext('2d'):null),frame:0,frames:afstandenDeel.length,afstanden:afstandenDeel,renderOrig,gestopt:false,raf:0,yaw:yaw,pitch:pitch,formaat:formaat,snelheid:snelheid,kwaliteit:kwaliteit,W:afm.W,H:afm.H,aspect:afm.aspect,pixelRatioOrig:pixelRatioOrig,vanFrame:opVan,totFrame:opTot,deelNr:vliegOpnameDeelNr,deelTekst:opDeelTekst};
  const balk=document.getElementById('vliegOpnameBalk');if(balk)balk.style.display='flex';try{vliegOpnameStatusToon(true);}catch(_){}try{vliegOpnameBalkUpdate();}catch(_){}
  if(recorder){
    try{recorder.start(250);}catch(e){
      vliegOpname=null;renderer.render=renderOrig;renderer.setPixelRatio(pixelRatioOrig);renderer.setSize(innerWidth,innerHeight);
      camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
      try{stopVlucht();}catch(_){}
      vliegOpnameGewapend=false;vliegOpnameKnopUpdate();
      alert('Opname kon niet starten.');return;
    }
  }
  vliegOpname.raf=requestAnimationFrame(vliegOpnameStap);
  try{clearTimeout(vliegOpnameWatchdog);}catch(_){}
  vliegOpnameWatchdog=setTimeout(()=>{const o=vliegOpname;if(o&&!o.gestopt&&o.frame===0&&!vliegOpnameAlHerstart){vliegOpnameAlHerstart=true;vliegOpnameHerstart();}},45000);
}
function vliegOpnameStap(){
  const op=vliegOpname;if(!op)return;
  if(op.frame===0&&!op.eersteFrameVrijgegeven){op.eersteFrameVrijgegeven=true;try{const _r=document.getElementById('vliegOpnameStatusRegel');if(_r)_r.textContent='Opname '+vliegOpnameFormaatLabelVoor(op.formaat||vliegOpnameFormaat)+(op.deelTekst||'')+' — beeldje '+(op.vanFrame||0)+' van '+((op.vanFrame||0)+op.frames-1)+' — eerste beeldje wordt opgebouwd, dit kan 10–30 seconden duren, even geduld…';}catch(_){}op.raf=setTimeout(()=>{op.raf=requestAnimationFrame(vliegOpnameStap);},150);return;}
  if(op.gestopt||op.frame>=op.frames){vliegOpnameStop();return;}
  renderer.render=op.renderOrig; // tijdens dit beeldje mag er gerenderd worden (nodig voor de VR180-kubus)
  // Herstel formaat als het venster tussendoor is versleept
  if(renderer.domElement.width!==op.W||renderer.domElement.height!==op.H){
    renderer.setSize(op.W,op.H,false);
    camera.aspect=op.aspect;camera.updateProjectionMatrix();
  }
  const s=op.afstanden[op.frame];
  const u=Math.min(1,s/vluchtLengte);
  const p=vluchtCurve.getPointAt(u);
  const d=vluchtCurve.getTangentAt(u);
  const ty=vliegYawVanHeading(vluchtHeading(s)),tp=-vluchtHoek(s)*Math.PI/180;
  op.yaw=vliegYawVolg(ty,1/OPNAME_FPS);
  op.pitch+=(tp-op.pitch)*Math.min(1,(1/OPNAME_FPS)*1.5);
  pos.set(p.x,p.y-OOG,p.z);yaw=op.yaw;pitch=op.pitch;vluchtAfstand=s;
  const eul=new THREE.Euler(pitch,yaw,0,'YXZ');
  const fwd=new THREE.Vector3(0,0,-1).applyEuler(eul);
  const rgt=new THREE.Vector3(1,0,0).applyEuler(eul);
  const upv=new THREE.Vector3(0,1,0).applyEuler(eul);
  if(op.formaat==='hd2d'||op.formaat==='4k2d'){
    camera.position.set(p.x,p.y,p.z);camera.rotation.set(pitch,yaw,0);
    renderer.setScissorTest(true);
    renderer.setViewport(0,0,op.W,op.H);renderer.setScissor(0,0,op.W,op.H);
    op.renderOrig(scene,camera);
    renderer.setScissorTest(false);renderer.setViewport(0,0,op.W,op.H);
  }else if(vliegOpnameIsVR360_3D(op.formaat)){
    const half=op.W/2;
    vr180CubeL.position.set(p.x-rgt.x*OPNAME_OOG180,p.y-rgt.y*OPNAME_OOG180,p.z-rgt.z*OPNAME_OOG180);vr180CubeL.update(renderer,scene);
    vr180CubeR.position.set(p.x+rgt.x*OPNAME_OOG180,p.y+rgt.y*OPNAME_OOG180,p.z+rgt.z*OPNAME_OOG180);vr180CubeR.update(renderer,scene);
    vr180EqMat.uniforms.uFwd.value.copy(fwd);vr180EqMat.uniforms.uRgt.value.copy(rgt);vr180EqMat.uniforms.uUp.value.copy(upv);vr180EqMat.uniforms.u360.value=1;
    renderer.setScissorTest(true);
    vr180EqMat.uniforms.tCube.value=vr180CubeL.renderTarget.texture;
    if(vliegOpnameIsTB(op.formaat)){renderer.setViewport(0,op.H/2,op.W,op.H/2);renderer.setScissor(0,op.H/2,op.W,op.H/2);}
    else{renderer.setViewport(0,0,half,op.H);renderer.setScissor(0,0,half,op.H);}
    op.renderOrig(vr180EqScene,vr180Dummy);
    vr180EqMat.uniforms.tCube.value=vr180CubeR.renderTarget.texture;
    if(vliegOpnameIsTB(op.formaat)){renderer.setViewport(0,0,op.W,op.H/2);renderer.setScissor(0,0,op.W,op.H/2);}
    else{renderer.setViewport(half,0,half,op.H);renderer.setScissor(half,0,half,op.H);}
    op.renderOrig(vr180EqScene,vr180Dummy);
    vr180EqMat.uniforms.u360.value=0;
    renderer.setScissorTest(false);renderer.setViewport(0,0,op.W,op.H);
  }else if(vliegOpnameIsVR360Mono(op.formaat)){
    vr180CubeL.position.set(p.x,p.y,p.z);vr180CubeL.update(renderer,scene);
    vr180EqMat.uniforms.uFwd.value.copy(fwd);vr180EqMat.uniforms.uRgt.value.copy(rgt);vr180EqMat.uniforms.uUp.value.copy(upv);vr180EqMat.uniforms.u360.value=1;
    renderer.setScissorTest(true);
    vr180EqMat.uniforms.tCube.value=vr180CubeL.renderTarget.texture;
    renderer.setViewport(0,0,op.W,op.H);renderer.setScissor(0,0,op.W,op.H);
    op.renderOrig(vr180EqScene,vr180Dummy);
    vr180EqMat.uniforms.u360.value=0;
    renderer.setScissorTest(false);renderer.setViewport(0,0,op.W,op.H);
  }else if(vliegOpnameIsVR180(op.formaat)){
    const half=op.W/2;
    vr180CubeL.position.set(p.x-rgt.x*OPNAME_OOG180,p.y-rgt.y*OPNAME_OOG180,p.z-rgt.z*OPNAME_OOG180);vr180CubeL.update(renderer,scene);
    vr180CubeR.position.set(p.x+rgt.x*OPNAME_OOG180,p.y+rgt.y*OPNAME_OOG180,p.z+rgt.z*OPNAME_OOG180);vr180CubeR.update(renderer,scene);
    vr180EqMat.uniforms.uFwd.value.copy(fwd);vr180EqMat.uniforms.uRgt.value.copy(rgt);vr180EqMat.uniforms.uUp.value.copy(upv);
    renderer.setScissorTest(true);
    vr180EqMat.uniforms.tCube.value=vr180CubeL.renderTarget.texture;
    renderer.setViewport(0,0,half,op.H);renderer.setScissor(0,0,half,op.H);
    op.renderOrig(vr180EqScene,vr180Dummy);
    vr180EqMat.uniforms.tCube.value=vr180CubeR.renderTarget.texture;
    renderer.setViewport(half,0,half,op.H);renderer.setScissor(half,0,half,op.H);
    op.renderOrig(vr180EqScene,vr180Dummy);
    renderer.setScissorTest(false);renderer.setViewport(0,0,op.W,op.H);
  }else{
    const rx=Math.cos(yaw),rz=-Math.sin(yaw);
    camera.rotation.set(pitch,yaw,0);
    const _half=op.W/2;
    renderer.setScissorTest(true);
    camera.position.set(p.x-rx*OPNAME_OOG,p.y,p.z-rz*OPNAME_OOG);
    renderer.setViewport(0,0,_half,op.H);renderer.setScissor(0,0,_half,op.H);
    op.renderOrig(scene,camera);
    camera.position.set(p.x+rx*OPNAME_OOG,p.y,p.z+rz*OPNAME_OOG);
    renderer.setViewport(_half,0,_half,op.H);renderer.setScissor(_half,0,_half,op.H);
    op.renderOrig(scene,camera);
    renderer.setScissorTest(false);renderer.setViewport(0,0,op.W,op.H);
  }
  renderer.render=vliegOpnameNoop; // animate-loop weer stil
  // Beeldje vastleggen: WebCodecs met exact 30 fps-tijdstempel,
  // of MediaRecorder (terugval) met de muurklok
  let wacht=false;
  if(op.encoder){
    if(op.encoderFouten&&op.encoderFouten.length){vliegOpnameStop();return;}
    try{
      const ts=Math.round(op.frame*1000000/OPNAME_FPS);
      const vf=new VideoFrame(vliegOpnameLogoBron(op),{timestamp:ts,duration:Math.round(1000000/OPNAME_FPS),alpha:'discard'});
      op.encoder.encode(vf);
      vf.close();
    }catch(e){if(op.frame===0&&!vliegOpnameAlHerstart){vliegOpnameAlHerstart=true;try{clearTimeout(vliegOpnameWatchdog);}catch(_){}vliegOpnameHerstart();return;}vliegOpnameStop();return;}
    if(op.encoder.encodeQueueSize>20)wacht=true; // encoder even laten bijbenen
  }else if(op.track&&op.track.requestFrame){if(op.logoAan)vliegOpnameLogoBron(op);op.track.requestFrame();}
  op.frame++;
  if(op.frame===1){try{clearTimeout(vliegOpnameWatchdog);}catch(_){}}
  vliegOpnameBalkUpdate();
  if(wacht){op.raf=setTimeout(()=>{op.raf=requestAnimationFrame(vliegOpnameStap);},20);}
  else op.raf=requestAnimationFrame(vliegOpnameStap);
}
function vliegOpnameStop(){
  const op=vliegOpname;if(!op)return;
  try{clearTimeout(vliegOpnameWatchdog);}catch(_){}
  op.gestopt=true;
  if(op.raf){cancelAnimationFrame(op.raf);clearTimeout(op.raf);}
  if(op.encoder){vliegOpnameKlaar();}
  else{
    try{if(op.recorder.state!=='inactive')op.recorder.stop();}catch(e){vliegOpnameKlaar();}
  }
}
async function vliegOpnameKlaar(){
  const op=vliegOpname;if(!op)return;vliegOpname=null;vliegOpnameAanHetOpslaan=true;vliegOpnameOpslaanLabel=vliegOpnameFormaatLabelVoor(op.formaat);
  renderer.render=op.renderOrig;
  renderer.setPixelRatio(op.pixelRatioOrig||1);
  renderer.setSize(innerWidth,innerHeight);
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  if(op.stream){try{op.stream.getTracks().forEach(x=>x.stop());}catch(e){}}
  const balk=document.getElementById('vliegOpnameBalk');if(balk)balk.style.display='none';
  vliegOpnameOpslaanToon('⏳ VIDEO OPSLAAN — niet sluiten of verversen','Laatste beeldjes worden afgemaakt…',0);
  await vliegOpnameWacht(150);
  try{stopVlucht();}catch(e){}
  vliegOpnameGewapend=false;vliegOpnameKnopUpdate();
  const snelSuffix=(op.snelheid&&op.snelheid!==1)?('-'+op.snelheid+'x'):'';
  const kwalSuffix=((op.formaat==='vr180')?('-'+(op.kwaliteit||'scherp')):'');
  let basis='wandeling_SBS';if(op.formaat==='sbs_4k')basis='wandeling_SBS_4K';else if(op.formaat==='vr180_4k')basis='wandeling_180_LR_4K';else if(op.formaat==='vr180')basis='wandeling_180_LR';else if(op.formaat==='vr360_3d_4k')basis='wandeling_360_LR_4K';else if(op.formaat==='vr360_3d_5760')basis='wandeling_360_TB_5760';else if(op.formaat==='vr360_3d')basis='wandeling_360_LR';else if(op.formaat==='vr360_4k')basis='wandeling_360_4K';else if(op.formaat==='vr360')basis='wandeling_360';else if(op.formaat==='hd2d')basis='wandeling_2D';else if(op.formaat==='4k2d')basis='wandeling_2D_4K';
  const isDeel=(op.vanFrame>0||op.deelTekst);const naam=basis+kwalSuffix+snelSuffix+(isDeel?('-deel'+(op.deelNr||1)+'-f'+op.vanFrame+'-t'+(op.vanFrame+op.frames-1)):'')+'.webm';
  let blob=null;
  if(op.encoder){
    vliegOpnameOpslaanToon('⏳ VIDEO OPSLAAN — niet sluiten of verversen','Encoder leegmaken: laatste beeldjes uitlezen…',5);
    await vliegOpnameWacht(50);
    try{await op.encoder.flush();op.encoder.close();}catch(e){try{op.encoder.close();}catch(_){}}
    if(op.webmChunks&&op.webmChunks.length){
      vliegOpnameOpslaanToon('⏳ VIDEO OPSLAAN — niet sluiten of verversen','Video in elkaar zetten: '+op.webmChunks.length+' beeldjes…',10);
      await vliegOpnameWacht(50);
      blob=await webmMuxAsync(op.webmChunks,op.W,op.H,OPNAME_FPS,(gedaan,totaal)=>{vliegOpnameOpslaanToon('⏳ VIDEO OPSLAAN — niet sluiten of verversen','Video in elkaar zetten: deel '+gedaan+' van '+totaal+'…',Math.round(10+80*gedaan/totaal));});
    }
  }else{
    vliegOpnameOpslaanToon('⏳ VIDEO OPSLAAN — niet sluiten of verversen','Video in elkaar zetten…',50);
    await vliegOpnameWacht(50);
    if(op.chunks&&op.chunks.length)blob=new Blob(op.chunks,{type:op.mime||'video/webm'});
  }
  if(!blob){vliegOpnameStatusToon(false);alert('Opname mislukt: er is geen beeld opgenomen.');return;}
  vliegOpnameOpslaanToon('⏳ VIDEO OPSLAAN — niet sluiten of verversen','Download starten, hij verschijnt zo in Downloads…',100);
  await vliegOpnameWacht(250);
  const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=naam;
  document.body.appendChild(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(a.href),10000);
  vliegOpnameAanHetOpslaan=false;vliegOpnameOpslaanLabel='';
  vliegOpnameStatusToon(false);
  if(op.formaat==='vr360_3d_5760')alert('Opname klaar! Bestand '+naam+' is gedownload (VR360 3D 5760 TB: 5760×5760, per oog 5760×2880, stereo top-bottom). Je bril herkent het formaat zelf aan _360_TB in de bestandsnaam.');
  else if(op.formaat==='vr360_3d_4k')alert('Opname klaar! Bestand '+naam+' is gedownload (VR360 3D 4K: 8192×2048, per oog 4096×2048, stereo side-by-side). Je bril herkent het formaat zelf aan _360_LR in de bestandsnaam.');
  else if(op.formaat==='vr360_3d')alert('Opname klaar! Bestand '+naam+' is gedownload (VR360 3D: 7680×1920, per oog 3840×1920, stereo side-by-side). Speel hem in een VR-speler af als 360° + stereo (side-by-side).');
  else if(op.formaat==='vr360_4k')alert('Opname klaar! Bestand '+naam+' is gedownload (VR360 4K: 7680×3840, mono 360°). Je bril herkent het formaat zelf aan _360 in de bestandsnaam.');
  else if(op.formaat==='vr360')alert('Opname klaar! Bestand '+naam+' is gedownload (VR360: 5120×2560, mono 360°). Speel hem in een VR-speler af als 360° (mono).');
  else if(op.formaat==='vr180_4k')alert('Opname klaar! Bestand '+naam+' is gedownload (VR180 4K: 7680×3840). Je bril herkent het formaat zelf aan _180_LR in de bestandsnaam.');
  else if(op.formaat==='vr180')alert('Opname klaar! Bestand '+naam+' is gedownload. Je bril herkent het formaat zelf aan _180_LR in de bestandsnaam.');
  else if(op.formaat==='hd2d')alert('Opname klaar! Bestand '+naam+' is gedownload (gewone Full HD-video).');
   else if(op.formaat==='4k2d')alert('Opname klaar! Bestand '+naam+' is gedownload (4K-video).');
  if(op.deelTekst)alert('Dit was '+op.deelTekst+'. Volgende deel: Van-frame '+(op.vanFrame+op.frames)+'. Plak de delen daarna in volgorde achter elkaar.');
  else if(op.formaat==='sbs_4k')alert('Opname klaar! Bestand '+naam+' is gedownload (3D SBS 4K: 7680×2160, per oog 3840×2160, stereo side-by-side). Je bril herkent het formaat zelf aan _SBS in de bestandsnaam.');
  else alert('Opname klaar! Bestand '+naam+' is gedownload. Speel hem in je headset af als side-by-side 3D-video.');
}
// Bocht bij afstand s (0–1): hoe scherp de dichtstbijzijnde bocht is,
// met een zachte overgang over ±4 m rond het punt. 0 als er nog geen
// vlucht loopt (dan zijn vluchtBochten/vluchtCum nog leeg).
let vluchtGaten=[];
function vluchtBochtBij(s){
  if(!vluchtGaten.length)return 0;
  let scherp=0;
  for(let i=0;i<vluchtGaten.length;i++){
    const g=vluchtGaten[i];const d=Math.abs(s-g.midden);const w=4;
    if(d<w){const k=Math.cos((d/w)*Math.PI/2);const v=g.scherp*k*k;if(v>scherp)scherp=v;}
  }
  return scherp;
}
// Snelheidsfactor in een bocht: hoe scherper de draai in de tussenruimte
// (grote richtingsverandering over een korte afstand), hoe langzamer.
function vluchtBochtFactor(s){return 1-vluchtBochtBij(s)*0.75;}
// Kijkrichting exact volgen: geeft de gewenste kijkrichting (ty) en de
// tijd sinds de vluchtstart (dt); de eerste 0,8 s loopt de camera rustig
// in van de kijkrichting waarmee je de vlucht startte, daarna staat hij
// precies op ty — dus bij elk punt precies op de ingestelde H.
// ---------- Kompas: kijkrichting in graden t.o.v. het noorden ----------
// Wereld: x = oost, z = -noord (dus noord = -z). 0 = N, 90 = O, 180 = Z, 270 = W.
function vliegKompasNorm(g){return ((g%360)+360)%360;}
function vliegKompasNaam(g){const n=['N','NNO','NO','ONO','O','OZO','ZO','ZZO','Z','ZZW','ZW','WZW','W','WNW','NW','NNW'];return n[Math.round(vliegKompasNorm(g)/22.5)%16];}
// Camera-yaw (radialen, -PI..PI) bij een kompasrichting.
function vliegYawVanHeading(h){return (((-vliegKompasNorm(h)+540)%360)-180)*Math.PI/180;}
// Kompasrichting per punt uit de route: het Kompas-veld, of anders de
// raaklijn bij het punt + H. Daarna interpoleert de vlucht de richting
// (zachte in- en uitloop, kortste kant), zodat de camera bij elk punt
// precies de ingestelde kant op kijkt.
let vluchtKompas=[];
function vluchtKompasBouw(punten){
  vluchtKompas=[];
  (punten||[]).forEach((pt,i)=>{
    const k=pt[7];
    if(typeof k==='number'&&!isNaN(k)){vluchtKompas.push(vliegKompasNorm(k));return;}
    let h=0;
    try{
      const u=(vluchtLengte>0&&isFinite(vluchtCum[i]))?vluchtCum[i]/vluchtLengte:0;
      const tg=vluchtCurve.getTangentAt(u);
      h=vliegKompasNorm(-Math.atan2(-tg.x,-tg.z)*180/Math.PI+(pt[5]||0));
    }catch(e){h=vliegKompasNorm(pt[5]||0);}
    if(!isFinite(h))h=vliegKompasNorm(pt[5]||0);
    vluchtKompas.push(h);
  });
}
function vluchtHeading(s){
  if(!vluchtKompas.length||!vluchtCum.length)return 0;
  let i=0;while(i<vluchtCum.length-1&&s>vluchtCum[i+1])i++;
  const seg=(vluchtCum[i+1]-vluchtCum[i])||1;
  const f=Math.max(0,Math.min(1,(s-vluchtCum[i])/seg));
  const fs=f*f*(3-2*f);
  const a=vluchtKompas[i]||0,b=vluchtKompas[i+1]!==undefined?vluchtKompas[i+1]:a;
  const d=((b-a+540)%360)-180;
  return vliegKompasNorm(a+d*fs);
}
// Tekst achter het Kompas-veld in de beheerlijst: vast Kompas, of de
// richting die uit H volgt (richting uit punt ervoor/erna + H).
function vliegPuntHeading(punten,i){
  const p=punten[i];if(!p)return 0;
  const d0=Math.floor(i/2)*2;const B=punten[d0],E=punten[d0+1];
  let dx=0,dz=0;
  if(B&&E){dx=E[0]-B[0];dz=E[1]-B[1];}
  if(!dx&&!dz){
    if(punten[i+1]){dx=punten[i+1][0]-p[0];dz=punten[i+1][1]-p[1];}
    if(!dx&&!dz&&i>0){dx=p[0]-punten[i-1][0];dz=p[1]-punten[i-1][1];}
  }
  return vliegKompasNorm(-Math.atan2(-dx,-dz)*180/Math.PI+(p[5]||0));
}
function vliegKompasTekst(i){
  const p=editPunten[i];if(!p)return '';
  if(typeof p[7]==='number'&&!isNaN(p[7]))return vliegKompasNaam(p[7])+' '+Math.round(vliegKompasNorm(p[7]))+'° (vast)';
  const h=vliegPuntHeading(editPunten,i);
  return '→ '+vliegKompasNaam(h)+' '+Math.round(h)+'° (via H)';
}
let vluchtYawStart=0,vluchtBlendT=1;
function vliegYawVolg(ty,dt){
  if(vluchtBlendT<1){
    vluchtBlendT=Math.min(1,vluchtBlendT+dt/0.8);
    const f=vluchtBlendT*vluchtBlendT*(3-2*vluchtBlendT);
    const d=((ty-vluchtYawStart+Math.PI*3)%(Math.PI*2))-Math.PI;
    return vluchtYawStart+d*f;
  }
  return ty;
}
function vluchtSnelheid(s){let v=(vluchtFactoren[vluchtFactoren.length-1]||1)*BASIS_SNELHEID;for(let i=0;i<vluchtCum.length-1;i++){if(s<=vluchtCum[i+1]){const seg=vluchtCum[i+1]-vluchtCum[i];const f=seg>0?(s-vluchtCum[i])/seg:0;const a=vluchtFactoren[i]||1;const b=vluchtFactoren[i+1]!==undefined?vluchtFactoren[i+1]:a;v=(a+(b-a)*f)*BASIS_SNELHEID;break;}}return v*vluchtBochtFactor(s);}
function vluchtHoek(s){if(!vluchtCum.length)return 0;let i=0;while(i<vluchtCum.length-1&&s>vluchtCum[i+1])i++;const seg=(vluchtCum[i+1]-vluchtCum[i])||1;const f=Math.max(0,Math.min(1,(s-vluchtCum[i])/seg));const a=vluchtHoeken[i]||0;const b=vluchtHoeken[i+1]!==undefined?vluchtHoeken[i+1]:a;return a+(b-a)*f;}
function vluchtHoekH(s){if(!vluchtCum.length)return 0;let i=0;while(i<vluchtCum.length-1&&s>vluchtCum[i+1])i++;const seg=(vluchtCum[i+1]-vluchtCum[i])||1;const f=Math.max(0,Math.min(1,(s-vluchtCum[i])/seg));let a=vluchtHoekenH[i]||0;let b=vluchtHoekenH[i+1]!==undefined?vluchtHoekenH[i+1]:a;a=((a+540)%360)-180;b=((b+540)%360)-180;const d=((b-a+540)%360)-180;const fs=f*f*(3-2*f);return a+d*fs;}
function updateVlucht(dt){const stap=vluchtSnelheid(vluchtAfstand)*dt;let nieuw=vluchtAfstand+stap;let pauze=null;for(let k=0;k<vluchtRustLijst.length;k++){const pp=vluchtRustLijst[k];if(!vluchtPauzeVerbruikt.has(pp.punt)&&pp.cum>=vluchtAfstand&&pp.cum<=nieuw){pauze=pp;break;}}if(pauze)nieuw=pauze.cum;vluchtAfstand=nieuw;if(vluchtAfstand>=vluchtLengte&&!pauze){const e=vluchtCurve.getPointAt(1);const d=vluchtCurve.getTangentAt(1);let ty=vliegYawVanHeading(vluchtHeading(vluchtAfstand)),tp=-vluchtHoek(vluchtAfstand)*Math.PI/180;vluchtYaw=vliegYawVolg(ty,dt);vluchtPitch+=(tp-vluchtPitch)*Math.min(1,dt*1.5);yaw=vluchtYaw;pitch=vluchtPitch;pos.set(e.x,e.y-OOG,e.z);stopVlucht();return;}const u=vluchtAfstand/vluchtLengte;const p=vluchtCurve.getPointAt(u);const d=vluchtCurve.getTangentAt(u);let ty=vliegYawVanHeading(vluchtHeading(vluchtAfstand)),tp=-vluchtHoek(vluchtAfstand)*Math.PI/180;vluchtYaw=vliegYawVolg(ty,dt);vluchtPitch+=(tp-vluchtPitch)*Math.min(1,dt*1.5);yaw=vluchtYaw;pitch=vluchtPitch;pos.set(p.x,p.y-OOG,p.z);if(pauze)vliegPauzePuntStart(pauze);}
function vluchtLus(){requestAnimationFrame(vluchtLus);const nu=performance.now();const dt=Math.min((nu-vluchtLaatst)/1000,0.05);vluchtLaatst=nu;if(vluchtActief)updateVlucht(dt);if(vluchtPauzePunt)updatePauzePunt(dt);if(vluchtActief||vluchtGepauzeerd)vliegProgressUpdate();}
vluchtLus();
let vliegSleepStart=null;
renderer.domElement.addEventListener('pointerdown',e=>{if(vluchtActief&&!vluchtGepauzeerd)vliegSleepStart={x:e.clientX,y:e.clientY};},true);
renderer.domElement.addEventListener('pointermove',e=>{if(!vliegSleepStart)return;if(Math.hypot(e.clientX-vliegSleepStart.x,e.clientY-vliegSleepStart.y)>4){vliegSleepStart=null;pauzeerVlucht();}},true);
renderer.domElement.addEventListener('pointerup',()=>{vliegSleepStart=null;},true);
renderer.domElement.addEventListener('pointerdown',()=>{if(vluchtPauzePunt)vliegPauzeSleep=true;},true);
window.addEventListener('pointerup',()=>{if(vliegPauzeSleep&&vluchtPauzePunt){vliegPauzeSleep=false;vluchtPauzePunt.yawStart=yaw;vluchtPauzePunt.pitchStart=pitch;vluchtPauzePunt.blend=0;}else vliegPauzeSleep=false;},true);
window.addEventListener('pointercancel',()=>{vliegPauzeSleep=false;},true);
renderer.domElement.addEventListener('pointercancel',()=>{vliegSleepStart=null;},true);
// Menu-knoppen — reageren op aanraken én op klikken. Op een touchscreen kan de
// klik na een tik verloren gaan (het menu sluit al bij het neerzetten van de
// vinger), dus de actie hangt óók aan pointerdown. De tijdslimiet voorkomt dat
// één tik de actie twee keer uitvoert.
let vliegTikLaatst=0;
function vliegTikKnop(el,fn){if(!el)return;el.addEventListener('pointerdown',e=>{e.preventDefault();const nu=Date.now();if(nu-vliegTikLaatst<600)return;vliegTikLaatst=nu;fn();});el.addEventListener('click',()=>{const nu=Date.now();if(nu-vliegTikLaatst<600)return;vliegTikLaatst=nu;fn();});}
const mTour=document.getElementById('mTour');
// Oud vogelvlucht-blok in index.html kan dezelfde knoppen al hebben gemaakt,
// met oude code die 5-getallen-punten niet leest en dan de standaardroute vliegt.
// Daarom: bestaande knoppen eerst weghalen en opnieuw aanmaken met deze code.
['mVlieg','mVliegBeheer'].forEach(id=>{const oud=document.getElementById(id);if(oud)oud.remove();});
if(mTour){mTour.insertAdjacentHTML('afterend','<button id="mVlieg">🚶 Wandeling</button>');vliegTikKnop(document.getElementById('mVlieg'),()=>{setMenuActief('mVlieg');sluitMenu();startVlucht();});}
if(mTour){const ref=document.getElementById('mVlieg')||mTour;ref.insertAdjacentHTML('afterend','<button id="mVliegBeheer">🚶 Wandeling beheren</button>');vliegTikKnop(document.getElementById('mVliegBeheer'),()=>{setMenuActief('mVliegBeheer');sluitMenu();openVliegBeheer();});}
if(!document.getElementById('vliegStop')){document.body.insertAdjacentHTML('beforeend','<div id="vliegStop" style="position:fixed;left:50%;transform:translateX(-50%);bottom:14px;z-index:12;display:none;gap:6px"><button id="vliegStopBtn" class="warn">■ Stop wandeling</button><button id="vliegVervolgBtn" style="display:none">▶ Vervolg wandeling</button><button id="vliegBeeindigBtn" class="warn" style="display:none">✖ Beëindig wandeling</button></div>');vliegTikKnop(document.getElementById('vliegStopBtn'),()=>pauzeerVlucht());vliegTikKnop(document.getElementById('vliegVervolgBtn'),()=>hervatVlucht());vliegTikKnop(document.getElementById('vliegBeeindigBtn'),()=>beeindigVlucht());}
if(!document.getElementById('vliegOpnameBalk')){document.body.insertAdjacentHTML('beforeend','<div id="vliegOpnameBalk" style="position:fixed;left:50%;transform:translateX(-50%);bottom:14px;z-index:12;display:none;gap:8px;align-items:center;background:#1a1a1a;color:#fff;border-radius:999px;padding:8px 14px;box-shadow:0 2px 12px rgba(0,0,0,.4);white-space:nowrap"><span style="color:#ff3b30">●</span><span id="vliegOpnameTekst">Opname…</span><button id="vliegOpnameStop" class="warn">■ Stoppen</button></div>');vliegTikKnop(document.getElementById('vliegOpnameStop'),()=>vliegOpnameStop());}
// Noodgreep: test wees uit dat een echte tik NOOIT bij de menuknoppen aankomt
// (geen enkel event op de knop), terwijl elementFromPoint de knop wel als
// bovenste element aanwijst. Iets in de app houdt de tik dus al tegen voordat
// hij de knop bereikt. Daarom vangen we de tik hier af op window-niveau in de
// capture-fase: dat is het vroegste moment waarop de tik bestaat, vóór elk
// onderdeel van de app hem kan tegenhouden. De 600 ms-dedup (vliegTikLaatst)
// voorkomt dat de actie twee keer loopt als de tik de knop wél bereikt.
window.addEventListener('pointerdown',e=>{const t=e.target&&e.target.closest?e.target.closest('#mVlieg,#mVliegBeheer'):null;if(!t)return;const nu=Date.now();if(nu-vliegTikLaatst<600)return;vliegTikLaatst=nu;if(t.id==='mVlieg'){setMenuActief('mVlieg');sluitMenu();startVlucht();}else{setMenuActief('mVliegBeheer');sluitMenu();openVliegBeheer();}},true);
const _sma=setMenuActief;
setMenuActief=function(id){_sma(id);const mv=document.getElementById('mVlieg');if(mv)mv.classList.toggle('actief',id==='mVlieg');const mb=document.getElementById('mVliegBeheer');if(mb)mb.classList.toggle('actief',id==='mVliegBeheer');if(id==='mVlieg')vliegBeheerZet(false);if(id!=='mVlieg')stopVlucht(false);};
// --- Wandeling beheren: route zelf samenstellen ---
let vliegBeheerGeopend=false,omAccount='';
function omSnapKey(){return 'conferentiewoning_acc_'+omAccount;}
function omSnapOpslaan(){if(!omAccount)return;try{localStorage.setItem(omSnapKey(),JSON.stringify({vlucht:localStorage.getItem(VLUCHT_KEY),bollen:localStorage.getItem('wandeling_bollen')}));}catch(e){}}
function omSnapLaden(){if(!omAccount)return;try{const s=JSON.parse(localStorage.getItem(omSnapKey())||'null');if(!s)return;if(s.vlucht!==null&&s.vlucht!==undefined)localStorage.setItem(VLUCHT_KEY,s.vlucht);if(s.bollen!==null&&s.bollen!==undefined)localStorage.setItem('wandeling_bollen',s.bollen);}catch(e){}}
let editPunten=null,vliegSel=null,vliegDrag=null,vliegInvoeg=false,vliegInvoegVooraf=null,vliegPlaats=null,vliegMarkSprites=[],vliegRustSprites=[],vliegPan=null,vliegPanelSleep=null,vliegJoyAan=false,vliegTouchBlok=false,vliegJoyMuise=false,vliegBeheerAan=false,vliegBollenAan=true;
omAccount=localStorage.getItem('conferentiewoning_account')||'';omSnapLaden();vliegBollenAan=(localStorage.getItem('wandeling_bollen')!=='0');
const vliegRaycaster=new THREE.Raycaster(),vliegPlak=new THREE.Plane(new THREE.Vector3(0,1,0),0),vliegSleepPlak=new THREE.Plane(new THREE.Vector3(0,1,0),0);
function vliegPuntHier(){
  vliegZorgEdit();
  const niv=vogelTopView?0:(pos.y<1.7?0:(pos.y<5?1:2));
  const snel=editPunten.length?editPunten[editPunten.length-1][3]:2;
  const hoek=editPunten.length?(editPunten[editPunten.length-1][4]||0):0;
  const hoekH=editPunten.length?(editPunten[editPunten.length-1][5]||0):0;
  const komp=editPunten.length?editPunten[editPunten.length-1][7]:undefined;
  if(!editPunten.length){
    const p=[Math.round(pos.x*100)/100,Math.round(pos.z*100)/100,niv,snel,hoek,hoekH,50];
    if(typeof komp==='number'&&!isNaN(komp))p[7]=komp;
    editPunten.push(p.slice(),p.slice());
  }else{
    const b=editPunten[editPunten.length-1].slice();b.length=8; // nieuw punt erft geen pauze van het vorige punt
    const e=[Math.round(pos.x*100)/100,Math.round(pos.z*100)/100,niv,snel,hoek,hoekH,50];
    if(typeof komp==='number'&&!isNaN(komp))e[7]=komp;
    editPunten.push(b,e);
  }
  vliegSel=editPunten.length-2;
  renderVliegLijst();vliegOpslaan();vliegAutoSaveToon();
}
function vliegBekijkPunt(i){vliegZorgEdit();if(!editPunten[i])return;vliegSel=i;if(vogelTopView)setTopView(false);const p=editPunten[i];const y=niveauY(p[2]);let dx=0,dz=-1,dy=0;if(i<editPunten.length-1){const q=editPunten[i+1];dx=q[0]-p[0];dy=niveauY(q[2])-y;dz=q[1]-p[1];}else if(i>0){const q=editPunten[i-1];dx=p[0]-q[0];dy=y-niveauY(q[2]);dz=p[1]-q[1];}const l=Math.hypot(dx,dy,dz)||1;const hl=Math.hypot(dx,dz)||1;pos.set(p[0]-dx/hl*2.5,y-OOG,p[1]-dz/hl*2.5);vlieg=true;yaw=(typeof p[7]==='number'&&!isNaN(p[7]))?vliegYawVanHeading(p[7]):Math.atan2(-dx,-dz)-(p[5]||0)*Math.PI/180;pitch=-(p[4]||0)*Math.PI/180;renderVliegLijst();}
function setTopViewKnoppen(){const b1=document.getElementById('vliegTopBtn');if(b1)b1.textContent=vogelTopView?'👁️ Normaal beeld':'🗺️ Bovenaanzicht';const b2=document.getElementById('vliegMiniTop');if(b2)b2.textContent=vogelTopView?'👁️ Normaal':'🗺️ Bovenaanzicht';['vliegTopZoomIn','vliegTopZoomUit','vliegMiniZoomIn','vliegMiniZoomUit','vliegTopCentreer','vliegMiniCentreer'].forEach(function(id){var el=document.getElementById(id);if(el)el.style.display=vogelTopView?'':'none';});}
function topZoom(inzoomen){topHoogte=Math.max(6,Math.min(80,inzoomen?topHoogte*0.8:topHoogte*1.25));if(vogelTopView)pos.y=topHoogte-OOG;}
// Middelpunt van het complex = midden van de omvattende doos van het geladen model.
// Opnieuw berekenen als er meshes bijkomen (deel 2 laadt later dan deel 1).
// Terugval (0,0) = het middelpunt dat ook het Overzicht gebruikt, als het model nog laadt.
function topMiddenpunt(){
  try{
    if(typeof vloerMeshes!=='undefined' && vloerMeshes.length && vloerMeshes.length!==topMiddenAantal){
      var box=new THREE.Box3();
      vloerMeshes.forEach(function(m){ try{ box.expandByObject(m); }catch(e){} });
      if(!box.isEmpty()){ topMidden={x:(box.min.x+box.max.x)/2, z:(box.min.z+box.max.z)/2}; topMiddenAantal=vloerMeshes.length; }
    }
  }catch(e){}
  return topMidden || {x:0, z:0};
}
function topCentreer(){ if(!vogelTopView) return; var mc=topMiddenpunt(); pos.x=mc.x; pos.z=mc.z; }
function setTopView(aan){if(aan===vogelTopView)return;if(aan){topBewaard={x:pos.x,y:pos.y,z:pos.z,yaw:yaw,pitch:pitch,vlieg:vlieg};vogelTopView=true;vlieg=true;var mc=topMiddenpunt();pos.x=mc.x;pos.z=mc.z;pos.y=topHoogte-OOG;pitch=-Math.PI/2*0.96;yaw=0;}else{vogelTopView=false;if(topBewaard){pos.set(topBewaard.x,topBewaard.y,topBewaard.z);yaw=topBewaard.yaw;pitch=topBewaard.pitch;vlieg=topBewaard.vlieg;topBewaard=null;}else{vlieg=false;}}setTopViewKnoppen();updateVliegMarkeringen();}
function vliegMarkToggle(){vliegMarkAan=!vliegMarkAan;updateVliegMarkeringen();const t=vliegMarkAan?'📍 Punten aan':'📍 Punten uit';const a=document.getElementById('vliegMarkBtn');if(a)a.textContent=t;const b=document.getElementById('vliegMiniMark');if(b)b.textContent=t;}
function vliegBollenToggle(){vliegBollenAan=!vliegBollenAan;localStorage.setItem('wandeling_bollen',vliegBollenAan?'1':'0');omSnapOpslaan();vliegZetInfoBollen(vliegBollenAan);const t=vliegBollenAan?'🔘 Bollen aan':'🔘 Bollen uit';const a=document.getElementById('vliegBollenBtn');if(a)a.textContent=t;const b=document.getElementById('vliegMiniBollen');if(b)b.textContent=t;}
let vliegInfoBollenCache=null;
function vliegIsOranje(mat){if(!mat||!mat.color)return false;const c=mat.color;return c.r>0.75&&c.g>0.3&&c.g<0.75&&c.b<0.35;}
function vliegIsRood(mat){if(!mat||!mat.color)return false;const c=mat.color;return c.r>0.65&&c.g<0.35&&c.b<0.35;}
function vliegVindInfoBollen(){if(vliegInfoBollenCache&&vliegInfoBollenCache.length)return vliegInfoBollenCache;const gevonden=new Set();const namen=['infoBollen','bollenGroep','hotspotGroep','markerGroep','tourBollen','stopBollen','ruimteBollen','infoBollenGroep','klikBollen'];namen.forEach(n=>{const g=window[n];if(g&&typeof g==='object'&&'visible' in g)gevonden.add(g);});if(typeof scene!=='undefined'&&scene){scene.traverse(o=>{if(o.userData&&(o.userData.bol===true||o.userData.infoBol===true||o.userData.hotspot===true))gevonden.add(o);if(o.isMesh&&o.geometry&&(o.geometry.type==='SphereGeometry'||o.geometry.type==='SphereBufferGeometry')&&vliegIsOranje(o.material)){const groep=o.parent;let heeftRing=false;if(groep&&groep!==scene)groep.traverse(k=>{if(k.isMesh&&(k.geometry.type==='TorusGeometry'||k.geometry.type==='TorusBufferGeometry'||k.geometry.type==='RingGeometry'||k.geometry.type==='RingBufferGeometry')&&vliegIsRood(k.material))heeftRing=true;});if(heeftRing){if(groep&&groep!==scene)gevonden.add(groep);else gevonden.add(o);}}});}vliegInfoBollenCache=Array.from(gevonden);return vliegInfoBollenCache;}
function vliegZetInfoBollen(aan){window.vliegInfoBollenAan=aan;if(typeof zetInfoBollen==='function'){try{zetInfoBollen(aan);}catch(e){}}const lijst=vliegVindInfoBollen();lijst.forEach(g=>{try{g.visible=aan;}catch(e){}});}
function omAccountBar(){const t=document.getElementById('vliegAccountTekst');if(t)t.textContent=omAccount?('👤 '+omAccount):'👤 Geen account — instellingen staan alleen op dit apparaat';}
function omAccountDlg(aan){const d=document.getElementById('vliegAccountDlg');if(d)d.style.display=aan?'block':'none';if(aan){const n=document.getElementById('omAccNaam');if(n&&omAccount)n.value=omAccount;}}
function omAccountLogin(nieuw){const n=(document.getElementById('omAccNaam').value||'').trim();const c=(document.getElementById('omAccCode').value||'').trim();if(!n||!c){alert('Vul een accountnaam en een code in.');return;}const lijst=JSON.parse(localStorage.getItem('conferentiewoning_accounts')||'{}');if(nieuw){if(lijst[n]){alert('Dit account bestaat al — klik op Inloggen.');return;}lijst[n]=c;localStorage.setItem('conferentiewoning_accounts',JSON.stringify(lijst));}else{if(!lijst[n]){alert('Onbekend account — klik op Nieuw account om het aan te maken.');return;}if(lijst[n]!==c){alert('Verkeerde code.');return;}}omAccount=n;localStorage.setItem('conferentiewoning_account',n);omSnapLaden();vliegBollenAan=(localStorage.getItem('wandeling_bollen')!=='0');vliegZetInfoBollen(vliegBollenAan);editPunten=null;vliegZorgEdit();omAccountBar();omAccountDlg(false);updateVliegMarkeringen();renderVliegLijst();}
function omAccountUitloggen(){omSnapOpslaan();omAccount='';localStorage.removeItem('conferentiewoning_account');omAccountBar();omAccountDlg(false);}
function omAccountExport(){if(!omAccount){alert('Log eerst in.');return;}omSnapOpslaan();const data={account:omAccount,instellingen:JSON.parse(localStorage.getItem(omSnapKey())||'{}')};const code=btoa(unescape(encodeURIComponent(JSON.stringify(data))));const v=document.getElementById('omAccCodeVeld');if(v)v.value=code;if(navigator.clipboard)navigator.clipboard.writeText(code).catch(()=>{});alert('Accountcode gekopieerd. Plak hem op een ander apparaat via Importeer.');}
function omAccountImport(){const v=document.getElementById('omAccCodeVeld');const code=(v.value||'').trim();if(!code){alert('Plak eerst een accountcode in het veld.');return;}try{const data=JSON.parse(decodeURIComponent(escape(atob(code))));if(!data.account||!data.instellingen)throw new Error('x');const lijst=JSON.parse(localStorage.getItem('conferentiewoning_accounts')||'{}');if(!lijst[data.account]){const c=prompt('Nieuw account '+data.account+' — kies een code voor dit apparaat:');if(!c)return;lijst[data.account]=c;localStorage.setItem('conferentiewoning_accounts',JSON.stringify(lijst));}omAccount=data.account;localStorage.setItem('conferentiewoning_account',omAccount);localStorage.setItem(omSnapKey(),JSON.stringify(data.instellingen));omSnapLaden();vliegBollenAan=(localStorage.getItem('wandeling_bollen')!=='0');vliegZetInfoBollen(vliegBollenAan);editPunten=null;vliegZorgEdit();omAccountBar();omAccountDlg(false);updateVliegMarkeringen();renderVliegLijst();alert('Account '+data.account+' geïmporteerd.');}catch(e){alert('Deze code is niet geldig.');}}
function vliegRouteInvoeg(punten,rustpunten){const uit=(punten||[]).map(q=>q.slice());const kaart=new Map();(punten||[]).forEach((q,i)=>kaart.set(i,i));const rustKaart=new Map();const ingevoegd=new Set();const lijst=[...(rustpunten||[])].map((r,ri)=>({r:r,ri:ri})).filter(o=>typeof o.r[4]==='number'&&typeof o.r[5]==='number'&&o.r[5]>=0&&o.r[5]<=punten.length).sort((a,b)=>b.r[5]-a.r[5]);for(const o of lijst){const r=o.r,na=r[5];const voor=(punten||[])[r[4]]||(punten||[])[na]||[0,0,0,1,0,0];const R=[r[0],r[1],voor[2]||0,voor[3]||1,voor[4]||0,voor[5]||0];uit.splice(na,0,R.slice(),R.slice());for(const k of Array.from(kaart.keys())){if(kaart.get(k)>=na)kaart.set(k,kaart.get(k)+2);}for(const k of Array.from(rustKaart.keys())){if(rustKaart.get(k)>=na)rustKaart.set(k,rustKaart.get(k)+2);}rustKaart.set(o.ri,na);ingevoegd.add(o.ri);}return{punten:uit,kaart:kaart,rustKaart:rustKaart,ingevoegd:ingevoegd};}
function updateVliegMarkeringen(){if(!vliegMarkGroep){vliegMarkGroep=new THREE.Group();scene.add(vliegMarkGroep);}while(vliegMarkGroep.children.length){const o=vliegMarkGroep.children[0];vliegMarkGroep.remove(o);if(o.material){if(o.material.map)o.material.map.dispose();o.material.dispose();}if(o.geometry)o.geometry.dispose();}vliegMarkGroep.visible=vliegMarkAan&&vliegBeheerAan;vliegMarkSprites=[];if(!vliegMarkGroep.visible)return;const pts=(editPunten&&editPunten.length)?editPunten:vluchtRoute().punten;const kleuren=['#2e7d32','#ef6c00','#1565c0'];const posArr=[];pts.forEach((p,i)=>{const y=niveauY(p[2]);posArr.push(new THREE.Vector3(p[0],y,p[1]));const cv=document.createElement('canvas');cv.width=96;cv.height=96;const g=cv.getContext('2d');g.beginPath();g.arc(48,48,44,0,Math.PI*2);g.fillStyle=(i===vliegSel?'#9a3b2e':(kleuren[p[2]]||'#1565c0'));g.fill();g.lineWidth=5;g.strokeStyle='#fff';g.stroke();g.fillStyle='#fff';g.font='bold 44px sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(String(Math.floor(i/2)+1)+(i%2?'E':'B'),48,50);const tx=new THREE.CanvasTexture(cv);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tx,depthTest:false,transparent:true,depthWrite:false}));sp.scale.set(1,1,1);sp.position.set(p[0],y,p[1]);sp.renderOrder=10;sp.userData.vliegIdx=i;vliegMarkGroep.add(sp);vliegMarkSprites.push(sp);});const _inv=vliegRouteInvoeg(pts,editRustpunten||[]);posArr.length=0;_inv.punten.forEach(q=>posArr.push(new THREE.Vector3(q[0],niveauY(q[2]),q[1])));(editRustpunten||[]).forEach((r,ri)=>{const cv=document.createElement('canvas');cv.width=96;cv.height=96;const g=cv.getContext('2d');g.beginPath();g.arc(48,48,44,0,Math.PI*2);g.fillStyle='#e8a33d';g.fill();g.lineWidth=5;g.strokeStyle='#fff';g.stroke();g.fillStyle='#1e3a2a';g.fillRect(34,28,11,36);g.fillRect(52,28,11,36);g.font='bold 22px sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText('R'+(ri+1),48,80);const tx=new THREE.CanvasTexture(cv);const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:tx,depthTest:false,transparent:true,depthWrite:false}));sp.scale.set(1,1,1);sp.position.set(r[0],niveauY(0),r[1]);sp.renderOrder=10;sp.userData.rustIdx=ri;vliegMarkGroep.add(sp);vliegRustSprites.push(sp);});if(posArr.length>1){const lg=new THREE.BufferGeometry().setFromPoints(posArr);const ln=new THREE.Line(lg,new THREE.LineBasicMaterial({color:0xff5252,depthTest:false,transparent:true,opacity:0.9}));ln.renderOrder=9;vliegMarkGroep.add(ln);}vliegSchaalMarkers();}
function vliegBeheerZet(aan){vliegBeheerAan=aan;if(!aan){const ac=document.getElementById('vliegActie');if(ac)ac.style.display='none';vliegSel=null;}updateVliegMarkeringen();}
function vliegSchaalMarkers(){const cp=camera.position;for(const sp of vliegMarkSprites){const d=Math.max(1,Math.hypot(cp.x-sp.position.x,cp.y-sp.position.y,cp.z-sp.position.z));const s=d*0.05*(sp.userData.vliegIdx===vliegSel?1.3:1);sp.scale.set(s,s,1);}for(const sp of (vliegRustSprites||[])){const d=Math.max(1,Math.hypot(cp.x-sp.position.x,cp.y-sp.position.y,cp.z-sp.position.z));const s=d*0.05*(sp.userData.rustIdx===vliegRustSel?1.3:1);sp.scale.set(s,s,1);}}
function vliegSchaalLus(){requestAnimationFrame(vliegSchaalLus);if(vliegMarkGroep&&vliegMarkGroep.visible&&vliegMarkSprites.length)vliegSchaalMarkers();}
let vliegLijstZoom=(function(){try{const z=parseFloat(localStorage.getItem('wandeling_lijst_zoom'));return (z>=1&&z<=2.5)?z:1;}catch(e){return 1;}})();
function vliegLijstZoomZet(z){vliegLijstZoom=Math.max(1,Math.min(2.5,Math.round(z*4)/4));const el=document.getElementById('vliegLijst');if(el)el.style.setProperty('--lz',String(vliegLijstZoom));const lb=document.getElementById('vliegLijstZoomPct');if(lb)lb.textContent=Math.round(vliegLijstZoom*100)+'%';try{localStorage.setItem('wandeling_lijst_zoom',String(vliegLijstZoom));}catch(e){}}
function vliegMaakUI(){if(document.getElementById('vliegBeheer'))return;document.body.insertAdjacentHTML('beforeend','<style id="vliegBeheerStijl">#vliegBeheer button{padding:4px 9px;font-size:12px;font-weight:400;border:1px solid #c9c9c9;background:#f4f4f4;color:#111;border-radius:6px;cursor:pointer;line-height:1.35}#vliegBeheer button:hover{background:#e9e9e9}#vliegBeheer select,#vliegBeheer input{font-size:12px;padding:3px 4px;border:1px solid #c9c9c9;border-radius:6px;background:#fff}#vliegBeheer .vliegVak{border:1px solid #ddd;border-radius:10px;padding:8px 10px;margin:0 10px 10px;background:#fbfbfb}#vliegBeheer .vliegVakTitel{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:#555;margin-bottom:6px}#vliegBeheer .vliegRij{display:flex;flex-wrap:wrap;gap:6px;align-items:center}</style><div id="vliegBeheer" style="position:fixed;top:60px;right:10px;bottom:70px;width:460px;max-width:94vw;background:#fff;color:#111;border-radius:12px;box-shadow:0 4px 24px rgba(0,0,0,.35);z-index:130;display:none;flex-direction:column;overflow:hidden;touch-action:pan-y"><div id="vliegBeheerKop" style="padding:10px 12px;background:#1565c0;color:#fff;font-weight:700;display:flex;justify-content:space-between;align-items:center;cursor:move;touch-action:none"><span>🚶 Wandeling beheren <small style="opacity:.75;font-weight:400">· versie 2026-12-14l · export-bestandsnaam uit inhoud</small></span><span style="display:flex;gap:4px"><button id="vliegBeheerMini" style="background:none;border:none;color:#fff;font-size:20px;cursor:pointer;line-height:1">—</button><button id="vliegInfoBtn" title="Uitleg tonen/verbergen" style="background:none;border:none;color:#fff;font-size:14px;cursor:pointer;line-height:1;font-weight:700">ℹ️ Info</button><button id="vliegBeheerX" title="Annuleren — wijzigingen ongedaan maken" style="background:none;border:none;color:#fff;font-size:20px;cursor:pointer;line-height:1">×</button></span></div><div id="vliegAccountBar" style="padding:8px 12px;background:#eef3fb;border-bottom:1px solid #ddd;font-size:13px;display:flex;justify-content:space-between;align-items:center;gap:6px;flex:0 0 auto"><span id="vliegAccountTekst">👤 Geen account</span></div><div id="vliegInfoTekst" style="display:none;padding:10px 12px;font-size:13px;line-height:1.45;flex:0 1 auto;overflow-y:auto;max-height:38%;min-height:0;touch-action:pan-y;overscroll-behavior:contain">Een vlucht bestaat uit <b>delen</b>. Elk deel heeft een <b>Begin</b>- en een <b>Eind</b>punt (in het model: 1B = begin deel 1, 1E = eind deel 1). Tussen het eindpunt van een deel en het beginpunt van het volgende deel vult de app zelf een bocht in: hoe verder die twee punten uit elkaar staan, hoe ruimer de bocht; hoe dichter bij elkaar, hoe scherper. Sleep een genummerd rondje in het model om dat punt te verplaatsen (ook in bovenaanzicht). Klik een rondje aan om het te bewerken. Klik op Begin of Eind in deze lijst om in normaal beeld 2,5 m vóór dat punt te gaan staan voor fijne afregeling — je kunt dan vrij rondkijken. Een nieuw punt voeg je toe met ➕ Vluchtpunt klikken boven de delenlijst: klik in het model waar het nieuwe punt moet komen en kies daarna tussen welke twee punten het komt. Of klik een rondje in het model aan en kies ➕ Deel invoegen na. Verwijderen kan via het rondje of via 🗑 Verwijder in het puntmenu.<br>Per punt kies je de hoogte: <b>BG</b> = ooghoogte grond, <b>ET1</b> = ooghoogte 1e etage, <b>ET2</b> = boven de daken.<br>En de snelheid: <b>0,1x / 0,5x / 1x / 2x / 3x / 4x</b>. De bocht tussen twee delen hangt af van de afstand: verder uit elkaar = ruimere bocht, dichter bij elkaar = scherpere bocht.<br>En de kijkhoek: <b>V (verticaal) 0–90°</b> omlaag — 0 is recht vooruit, 30/45 is 30/45° naar beneden. <b>H (horizontaal) −180–180°</b> — 0 is recht vooruit in de vliegrichting, + is naar rechts, − is naar links (een waarde buiten −180–180°, zoals 270, wordt automatisch teruggezet naar −90 = naar links). H loopt met een zachte in- en uitloop over van punt naar punt: langzaam weg van het vorige punt, het snelst halverwege, en langzaam aankomend op het volgende punt — zodat de camera bij elk punt precies op de ingestelde H staat. Bij 3 punten H0→H90→H0 draait hij dus langzaam naar 90° (precies 90° bij het middelste punt) en daarna langzaam weer terug naar 0. 🧭 <b>Kompas 0–360°</b> — de kijkrichting ten opzichte van het noorden: 0 = N, 90 = O, 180 = Z, 270 = W. Vul je dit in, dan kijkt de camera bij dit punt precies die kant op, ongeacht de vliegrichting — veel makkelijker dan H. Laat je het leeg, dan geldt H. De tekst erachter (→ O 90° via H, of N 0° vast) laat zien waar de camera bij dit punt heen kijkt. ↩ <b>Bocht 0–100%</b> — hoe scherp de camera bij dit punt de hoek om gaat: 0 = vloeiend (ruime bocht, volle snelheid), 100 = scherp (de camera vliegt recht op het punt af, draait pas bij het punt zelf en gaat daar langzamer — tot een kwart van de snelheid). Zet een punt in een deuropening op 100, dan draait de camera niet al buiten het gebouw maar pas binnen.<br>⏸ <b>Rustpunten</b>: los van de vluchtpunten. Klik “Rustpunt klikken” in de Rustpunten-sectie en klik daarna in het model waar het rustpunt moet komen; je kiest dan tussen welke twee vluchtpunten het rustpunt ligt. Of loop naar de plek en klik “Rustpunt hier”. De vlucht stopt daar en draait vanzelf van de invliegrichting naar de uitvliegrichting. Daarna vliegt hij vanzelf verder.<br>🎥 <b>Opnemen</b>: kies het formaat (SBS 3D, 3D SBS 4K, VR180, VR180 4K, VR360, VR360 4K, VR360 3D, VR360 3D 4K, 2D Full HD of 2D 4K) en de afspeelsnelheid (0,25× = extra langzaam, 2× = snel), klik op 🎥 Opnemen om de opname scherp te zetten — de knop wordt rood — en klik daarna op ▶ Opslaan + vliegen: dan wordt de vlucht opgenomen. Met Vliegen met nummers vlieg je gewoon live (controle), zonder op te nemen. De opname duurt langer dan de vlucht zelf, omdat elk beeldje apart wordt gerenderd; VR180 duurt het langst. <b>VR180-kwaliteit</b>: Scherp is veel scherper (kubus 2048, video 5120×2560, 50 Mbps) maar neemt langzamer op; Snel is de oude, snellere versie (kubus 1024, video 3840×1920). VR180 blijft altijd iets zachter dan SBS, omdat dezelfde pixels 180° moeten dekken in plaats van ~70° gezichtsveld. 🪙 <b>Logo in de video</b>: vink “Logo” aan om het Conferentiewoningje in de video te zetten. Standaard staat hij rechtsonder, 10% van de videobreedte. Bij stereo (SBS / VR180) staat hij in elk oog op dezelfde plek, zodat hij in de headset rustig blijft staan. Met “Eigen logo…” kies je een eigen PNG (liefst met transparante achtergrond). Het logo staat in elk deel op exact dezelfde plek, dus je kunt de delen daarna nog steeds verliesloos aan elkaar plakken. Deel-opname (voor zware formaten zoals VR180 4K): klik eerst op 🔢 Totaal berekenen, daarna op een ¼-knop (1, 2, 3 of 4) of vul zelf Van/Tot in. Elk deel krijgt zijn eigen bestand en begint weer bij 0, dus je plakt ze daarna gewoon in volgorde achter elkaar. Tijdens het opnemen zie je bovenin een groot rood opnamescherm met het percentage — het beeld eronder is de opname-canvas en ziet er daarom half leeg / uitgerekt uit; dat hoort zo. De opname krijgt exacte 30 fps-tijdstempels, zodat de snelheid in alle formaten klopt — ook als VR180 langzamer rendert dan realtime.<br>De nummers zijn alleen zichtbaar in Beheer; een normale vogelvlucht vliegt zonder nummers. In normaal beeld zie je alleen de nummers die niet achter een muur of dak zitten; in bovenaanzicht zie je ze allemaal. In bovenaanzicht zoom je met de 🔍＋/🔍－-knoppen of met het scrollwiel op het model. Bij het openen staat het draaipunt in het centrum van het complex; met 🎯 Centreer zet je hem daar later weer neer. Met <b>📍 Punten</b> zet je de genummerde deelpunten aan of uit. Met <b>🔘 Bollen</b> zet je als beheerder de grote oranje bollen met rode ringen in het model aan of uit — uit betekent ook: niet zichtbaar en niet aanklikbaar. Die keuze blijft bewaard. Met <b>Vliegen met nummers</b> vlieg je de route mét nummers in beeld.<br>Sleep het paneel aan de blauwe balk om het te verplaatsen. Met <b>—</b> klap je het in; de kleine balk blijft bovenin.</div><style id="vliegLijstZoomStijl">#vliegLijst>div{margin-bottom:calc(8px + (var(--lz,1) - 1) * 44px) !important;padding:calc(8px + (var(--lz,1) - 1) * 12px) calc(10px + (var(--lz,1) - 1) * 12px) !important;}#vliegLijst [data-vliegkaart]{margin-bottom:calc(6px + (var(--lz,1) - 1) * 44px) !important;padding:calc(6px + (var(--lz,1) - 1) * 12px) calc(10px + (var(--lz,1) - 1) * 12px) !important;}#vliegLijst{font-size:calc(13px + (var(--lz,1) - 1) * 5px);}</style><div id="vliegRustLijst" style="display:none"></div><div style="padding:10px 0 10px;flex:1 1 auto;overflow-y:auto;min-height:0"><div class="vliegVak"><div class="vliegVakTitel">💾 Vluchtinstellingen</div><div class="vliegRij"><input id="vliegProfielNaam" type="text" placeholder="Naam, bijv. VR180 4K avond" style="flex:1;min-width:140px" maxlength="40"> <button id="vliegProfielOpslaanBtn" type="button">💾 Opslaan</button></div><div class="vliegRij" style="margin-top:6px"><button id="vliegProfielExportBtn" type="button">⬆ Exporteer</button> <button id="vliegProfielImportOpenBtn" type="button">⬇ Importeer</button> <span style="font-size:11px;color:#777">voor een ander apparaat of browser</span></div><div id="vliegProfielLijst" style="margin-top:6px;display:flex;flex-direction:column;gap:4px"></div><div id="vliegProfielStatus" style="margin-top:4px;font-size:12px;color:#555"></div></div><div class="vliegVak"><div class="vliegVakTitel">📍 Vluchtpunten</div><div class="vliegRij"><button id="vliegPuntenVensterBtn" type="button">📍 Vluchtpunten…</button> <span id="vliegPuntenAantal" style="font-size:12px;color:#555"></span></div></div><div class="vliegVak"><div class="vliegVakTitel">🎥 Opnemen</div><div class="vliegRij"><select id="vliegOpnameFormaat" title="Opnameformaat"><option value="sbs">3D SBS</option><option value="sbs_4k">3D SBS 4K</option><option value="vr180">VR180</option><option value="vr180_4k">VR180 4K</option><option value="vr360">VR360</option><option value="vr360_4k">VR360 4K</option><option value="vr360_3d">VR360 3D</option><option value="vr360_3d_4k">VR360 3D 4K</option><option value="vr360_3d_5760">VR360 3D 5760 TB</option><option value="hd2d">2D Full HD</option><option value="4k2d">2D 4K</option></select> <label style="white-space:nowrap">Bitrate <input type="number" id="vliegOpnameBitrate" min="5" max="300" step="5" value="80" style="width:64px" title="Bitrate voor dit formaat (Mbit/s). Hoger = scherper beeld, groter bestand."> Mbit/s</label> <span style="font-size:11px;color:#666;white-space:nowrap">Versie 2026-12-14l · export-bestandsnaam uit inhoud</span> Snelheid <select id="vliegOpnameSnelheid" title="Afspeelsnelheid van de opname"><option value="0.25">0,25×</option><option value="0.5">0,5×</option><option value="1">1×</option><option value="2">2×</option></select> VR180-kwaliteit <select id="vliegOpnameVR180Kwaliteit" title="Alleen voor VR180-opnames"><option value="scherp">Scherp</option><option value="snel">Snel</option></select><br>Frames <input id="vliegOpnameVan" type="number" min="0" step="1" value="0" title="Van-frame (0 = begin)" style="width:64px"> – <input id="vliegOpnameTot" type="number" min="0" step="1" placeholder="einde" title="Tot-frame, leeg = tot het einde" style="width:64px"> Deel <input id="vliegOpnameDeel" type="number" min="1" step="1" value="1" title="Deelnummer, alleen voor de bestandsnaam" style="width:44px"><button id="vliegOpnameTotaal" title="Reken uit hoeveel frames de hele vlucht heeft (30 fps)">🔢 Totaal berekenen</button><span id="vliegOpnameTotaalTekst" style="font-size:12px;color:#555"></span><span style="white-space:nowrap">½-delen: <button id="vliegOpnameHelft1" title="Deel 1 van 2 (eerste helft)">1</button><button id="vliegOpnameHelft2" title="Deel 2 van 2 (tweede helft)">2</button></span> <span style="white-space:nowrap">¼-delen: <button id="vliegOpnameKwart1" title="Deel 1 van 4">1</button><button id="vliegOpnameKwart2" title="Deel 2 van 4">2</button><button id="vliegOpnameKwart3" title="Deel 3 van 4">3</button><button id="vliegOpnameKwart4" title="Deel 4 van 4">4</button></span><button id="vliegOpnemen">🎥 Opnemen (SBS 3D)</button> <button id="vliegEncoderTest8KBtn" type="button">🧪 Encoder-test 5760/5120</button></div></div><div class="vliegVak"><div class="vliegVakTitel">🪙 Logo</div><div class="vliegRij">🪙 Logo <button id="vliegLogoVensterBtn" type="button">🪙 Logo instellen…</button> <span id="vliegOpnameLogoTekst" style="font-size:12px;color:#555">Logo: Conferentiewoning</span></div></div><div class="vliegVak"><div class="vliegVakTitel">⏸ Rustpunten</div><div class="vliegRij"><button id="vliegRustVensterBtn" type="button">⏸ Rustpunten…</button> <span id="vliegRustAantal" style="font-size:12px;color:#555"></span></div></div><div class="vliegVak"><div class="vliegVakTitel">🗺️ Weergave</div><div class="vliegRij"><button id="vliegTopBtn">🗺️ Bovenaanzicht</button><button id="vliegTopZoomIn" style="display:none">🔍＋ Inzoomen</button><button id="vliegTopZoomUit" style="display:none">🔍－ Uitzoomen</button><button id="vliegTopCentreer" style="display:none">🎯 Centreer</button><button id="vliegMarkBtn">📍 Punten aan</button><button id="vliegBollenBtn">🔘 Bollen aan</button><button id="vliegJoyBtn">🕹 Joystick</button><span id="vliegAutoSave" style="align-self:center;font-size:12px;color:#2e7d32;font-weight:600">✓ Automatisch opgeslagen</span></div></div><div class="vliegVak"><div class="vliegVakTitel">💾 Route</div><div class="vliegRij"><button id="vliegOpslaan">💾 Opslaan</button><button id="vliegAnnuleren" title="Alle wijzigingen sinds het openen van Beheer (of je laatste Opslaan) ongedaan maken">↩ Annuleren</button><button id="vliegExport">📤 Exporteer route</button><button id="vliegImport">📥 Importeer route</button><button id="vliegVlieg">▶ Opslaan + vliegen</button><button id="vliegVliegNummers">▶ Vliegen met nummers</button></div></div></div></div><div id="vliegPuntenBeheer" style="position:fixed;top:80px;left:20px;width:470px;max-width:94vw;max-height:82vh;background:#fff;color:#111;border-radius:12px;box-shadow:0 4px 24px rgba(0,0,0,.35);z-index:141;display:none;flex-direction:column;overflow:hidden"><div id="vliegPuntenBeheerKop" style="padding:10px 12px;background:#1565c0;color:#fff;font-weight:700;display:flex;justify-content:space-between;align-items:center;cursor:move;flex:0 0 auto"><span>📍 Vluchtpunten</span><button id="vliegPuntenBeheerSluit" style="background:#fff;color:#111;border:0;border-radius:6px;padding:2px 8px;cursor:pointer">✕</button></div><div style="display:flex;gap:6px;align-items:center;padding:8px 10px;flex:0 0 auto"><button id="vliegPuntKlikBtn" style="padding:4px 9px;font-size:12px;border:1px solid #c9c9c9;background:#f4f4f4;border-radius:6px;cursor:pointer">➕ Vluchtpunt klikken</button><span style="font-size:12px;color:#555">Klik in het model; je kiest dan tussen welke twee punten het nieuwe punt komt.</span></div><div id="vliegLijst" style="flex:1 1 auto;overflow-y:auto;min-height:80px;padding:0 10px 10px;touch-action:pan-y;overscroll-behavior:contain"></div><div style="padding:10px;flex:0 0 auto"><button id="vliegPuntenBeheerKlaar" type="button" style="background:#1565c0;color:#fff;border:0;border-radius:6px;padding:8px;cursor:pointer;width:100%;font-weight:700">Klaar</button></div></div><div id="vliegMini" style="position:fixed;top:58px;left:50%;transform:translateX(-50%);z-index:131;display:none;align-items:center;gap:6px;background:rgba(255,255,255,.95);border-radius:999px;padding:6px 8px;box-shadow:0 2px 12px rgba(0,0,0,.3);white-space:nowrap"><button id="vliegMiniBeheren">✏️ Beheren</button><button id="vliegMiniTop">🗺️ Bovenaanzicht</button><button id="vliegMiniZoomIn" style="display:none">🔍＋</button><button id="vliegMiniZoomUit" style="display:none">🔍－</button><button id="vliegMiniCentreer" style="display:none">🎯</button><button id="vliegMiniMark">📍 Punten aan</button><button id="vliegMiniBollen">🔘 Bollen aan</button><button id="vliegMiniJoy">🕹 Joystick</button><button id="vliegMiniSluit" title="Toetsenbalk sluiten (terug via menu: Wandeling beheren)">✖️</button></div><div id="vliegActie" style="position:fixed;top:58px;left:50%;transform:translateX(-50%);z-index:132;display:none;align-items:center;gap:6px;background:#fff;border:1px solid #9a3b2e;border-radius:999px;padding:6px 8px;box-shadow:0 2px 12px rgba(0,0,0,.3);white-space:nowrap"><b id="vliegActieTitel">Punt 1</b><button id="vliegActieBewerk">✏️ Bewerk</button><button id="vliegActieWeg">🗑 Verwijder</button><button id="vliegActieInvoeg">➕ Deel invoegen na</button><button id="vliegActieSluit">✖️</button></div><div id="vliegTussen" style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:133;display:none;background:#fff;border-radius:12px;padding:14px;box-shadow:0 4px 24px rgba(0,0,0,.4);width:280px;max-width:92vw;color:#111"><b>Nieuw punt invoegen</b><div style="font-size:13px;margin:8px 0">Tussen <select id="vliegTussenVoor"></select> en <select id="vliegTussenNa"></select> plaatsen.</div><div style="display:flex;gap:6px"><button id="vliegTussenOk">➕ Invoegen</button><button id="vliegTussenNee" class="sec">Annuleren</button></div></div><div id="vliegRustTussen" style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:133;display:none;background:#fff;border-radius:12px;padding:14px;box-shadow:0 4px 24px rgba(0,0,0,.4);width:280px;max-width:92vw;color:#111"><b>⏸ Nieuw rustpunt</b><div style="font-size:13px;margin:8px 0">Tussen <select id="vliegRustVoor"></select> en <select id="vliegRustNa"></select> plaatsen.</div><div id="vliegRustTussenBevestig" style="font-size:12px;color:#555;margin-top:4px"></div><div style="display:flex;gap:6px"><button id="vliegRustTussenOk">⏸ Rustpunt plaatsen</button><button id="vliegRustTussenNee" class="sec">Annuleren</button></div></div><div id="vliegInvoegHint" style="position:fixed;top:58px;left:50%;transform:translateX(-50%);z-index:132;display:none;align-items:center;gap:8px;background:#1d4ed8;color:#fff;border-radius:999px;padding:8px 12px;font-size:13px;font-weight:600;box-shadow:0 2px 12px rgba(0,0,0,.3);white-space:nowrap">📍 Klik in het model om het nieuwe punt te plaatsen <button id="vliegInvoegStop" style="background:#fff;color:#1d4ed8;padding:4px 10px;font-size:12px">Annuleren</button></div><div id="vliegRustHint" style="position:fixed;top:58px;left:50%;transform:translateX(-50%);z-index:132;display:none;align-items:center;gap:8px;background:#e8a33d;color:#1e3a2a;border-radius:999px;padding:8px 12px;font-size:13px;font-weight:600;box-shadow:0 2px 12px rgba(0,0,0,.3);white-space:nowrap">⏸ Klik in het model waar het rustpunt moet komen <button id="vliegRustHintStop" style="background:#fff;color:#1d4ed8;padding:4px 10px;font-size:12px">Annuleren</button></div><div id="vliegAccountDlg" style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:134;display:none;background:#fff;border-radius:12px;padding:14px;box-shadow:0 4px 24px rgba(0,0,0,.4);width:290px;max-width:92vw;color:#111"><b>🔑 Account</b><div style="font-size:13px;margin:8px 0">Elk account bewaart zijn eigen vluchtroute en bollen-instelling. Log in om je instellingen onder je account op te slaan.</div>Accountnaam<br><input id="omAccNaam" type="text" autocomplete="username" style="width:100%;padding:8px;margin:4px 0 8px"><br>Code<br><input id="omAccCode" type="password" autocomplete="current-password" inputmode="numeric" style="width:100%;padding:8px;margin:4px 0 8px"><div style="display:flex;flex-wrap:wrap;gap:6px"><button id="omAccLogin">Inloggen</button><button id="omAccNieuw">Nieuw account</button><button id="omAccUit" class="sec">Uitloggen</button></div><div style="font-size:12px;color:#555;margin:10px 0 4px">Ander apparaat? Exporteer hier een code en importeer hem daar.</div><textarea id="omAccCodeVeld" rows="3" placeholder="Plak hier een accountcode om te importeren" style="width:100%;padding:6px;font-size:12px"></textarea><div style="display:flex;gap:6px;margin-top:6px"><button id="omAccExp">⬆ Exporteer</button><button id="omAccImp">⬇ Importeer</button><button id="omAccSluit" class="sec">Sluiten</button></div></div><div id="vliegExportDlg" style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:134;display:none;background:#fff;border-radius:12px;padding:14px;box-shadow:0 4px 24px rgba(0,0,0,.4);width:290px;max-width:92vw;color:#111"><b>📤 Route exporteren / importeren</b><div style="font-size:13px;margin:8px 0">Dit is een reservekopie van je route, zoals hij nu in de lijst staat. Bewaar de code ergens (notitie, mail aan jezelf). Plak een bewaarde code terug om de route te herstellen. Inloggen is hiervoor niet nodig.</div><textarea id="vliegExportVeld" rows="4" placeholder="Hier staat de exportcode — of plak hier een bewaarde code om te importeren" style="width:100%;padding:6px;font-size:12px"></textarea><div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px"><button id="vliegExportKopie">📋 Kopieer code</button><button id="vliegExportImp">⬇ Importeer</button><button id="vliegExportSluit" class="sec">Sluiten</button></div></div>');document.getElementById('vliegBeheerX').onclick=()=>{const _pv=document.getElementById('vliegPuntenBeheer');if(_pv)_pv.style.display='none';vliegBeheerAnnuleren();};document.getElementById('vliegInfoBtn').onclick=()=>{const d=document.getElementById('vliegInfoTekst');if(d)d.style.display=d.style.display==='none'?'block':'none';};document.getElementById('omAccLogin').onclick=()=>{omAccountLogin(false);};document.getElementById('omAccNieuw').onclick=()=>{omAccountLogin(true);};document.getElementById('omAccUit').onclick=()=>{omAccountUitloggen();};document.getElementById('omAccExp').onclick=()=>{omAccountExport();};document.getElementById('omAccImp').onclick=()=>{omAccountImport();};document.getElementById('omAccSluit').onclick=()=>{omAccountDlg(false);};{const pb0=document.getElementById('vliegBeheer');pb0.addEventListener('pointerdown',e=>{e.stopPropagation();});pb0.addEventListener('touchstart',e=>{e.stopPropagation();},{passive:true});pb0.addEventListener('touchmove',e=>{e.stopPropagation();},{passive:true});pb0.addEventListener('wheel',e=>{e.stopPropagation();},{passive:true});const dg=document.getElementById('vliegAccountDlg');if(dg){dg.addEventListener('pointerdown',e=>{e.stopPropagation();});dg.addEventListener('touchstart',e=>{e.stopPropagation();},{passive:true});dg.addEventListener('touchmove',e=>{e.stopPropagation();},{passive:true});dg.addEventListener('wheel',e=>{e.stopPropagation();},{passive:true});}const eg=document.getElementById('vliegExportDlg');if(eg){eg.addEventListener('pointerdown',e=>{e.stopPropagation();});eg.addEventListener('touchstart',e=>{e.stopPropagation();},{passive:true});eg.addEventListener('touchmove',e=>{e.stopPropagation();},{passive:true});eg.addEventListener('wheel',e=>{e.stopPropagation();},{passive:true});}}omAccountBar();document.getElementById('vliegBeheerMini').onclick=()=>{vliegMini=true;document.getElementById('vliegBeheer').style.display='none';const _pv=document.getElementById('vliegPuntenBeheer');if(_pv)_pv.style.display='none';document.getElementById('vliegMini').style.display='flex';};
const _pvOpen=()=>{const _w=document.getElementById('vliegPuntenBeheer');if(_w)_w.style.display='flex';};const _pvSluit=()=>{const _w=document.getElementById('vliegPuntenBeheer');if(_w)_w.style.display='none';};const _pvB=document.getElementById('vliegPuntenVensterBtn');if(_pvB)_pvB.onclick=_pvOpen;const _pvS=document.getElementById('vliegPuntenBeheerSluit');if(_pvS)_pvS.onclick=_pvSluit;const _pvK=document.getElementById('vliegPuntenBeheerKlaar');if(_pvK)_pvK.onclick=_pvSluit;const _pvKop=document.getElementById('vliegPuntenBeheerKop');if(_pvKop){let _sx=0,_sy=0,_ox=0,_oy=0,_dr=false;const _w=document.getElementById('vliegPuntenBeheer');_pvKop.addEventListener('pointerdown',e=>{_dr=true;_sx=e.clientX;_sy=e.clientY;const r=_w.getBoundingClientRect();_ox=r.left;_oy=r.top;_pvKop.setPointerCapture(e.pointerId);});_pvKop.addEventListener('pointermove',e=>{if(!_dr)return;_w.style.left=(_ox+e.clientX-_sx)+'px';_w.style.top=(_oy+e.clientY-_sy)+'px';_w.style.right='auto';});_pvKop.addEventListener('pointerup',()=>{_dr=false;});}document.getElementById('vliegMiniBeheren').onclick=()=>{vliegMini=false;document.getElementById('vliegMini').style.display='none';document.getElementById('vliegBeheer').style.display='flex';renderVliegLijst();};document.getElementById('vliegMiniSluit').onclick=()=>{vliegMini=false;document.getElementById('vliegMini').style.display='none';};document.getElementById('vliegTopBtn').onclick=()=>{setTopView(!vogelTopView);};document.getElementById('vliegMiniTop').onclick=()=>{setTopView(!vogelTopView);};document.getElementById('vliegTopZoomIn').onclick=()=>{topZoom(true);};document.getElementById('vliegTopZoomUit').onclick=()=>{topZoom(false);};document.getElementById('vliegMiniZoomIn').onclick=()=>{topZoom(true);};document.getElementById('vliegMiniZoomUit').onclick=()=>{topZoom(false);};document.getElementById('vliegTopCentreer').onclick=()=>{topCentreer();};document.getElementById('vliegMiniCentreer').onclick=()=>{topCentreer();};

if(!document.getElementById('vliegLogoBeheer')){document.body.insertAdjacentHTML('beforeend','<div id="vliegLogoBeheer" style="position:fixed;top:80px;right:20px;width:360px;max-width:94vw;background:#fff;color:#111;border-radius:12px;box-shadow:0 4px 24px rgba(0,0,0,.35);z-index:140;display:none;flex-direction:column;overflow:hidden"><div id="vliegLogoBeheerKop" style="padding:10px 12px;background:#1565c0;color:#fff;font-weight:700;display:flex;justify-content:space-between;align-items:center;cursor:move"><span>🪙 Logo instellen</span><button id="vliegLogoBeheerSluit" style="background:#fff;color:#111;border:0;border-radius:6px;padding:2px 8px;cursor:pointer">✕</button></div><div style="padding:12px;display:flex;flex-direction:column;gap:10px;font-size:13px"><label style="display:flex;gap:6px;align-items:center"><input type="checkbox" id="vliegOpnameLogoAan2"> Logo in de video</label><div style="display:flex;gap:8px;align-items:center"><div id="vliegLogoVoorbeeldBox" style="position:relative;width:100%;height:150px;border-radius:8px;overflow:hidden;background:linear-gradient(135deg,#7cb342 0%,#a5d6a7 45%,#c8e6c9 100%);border:1px solid #ccc;flex:0 0 auto"><div style="position:absolute;left:10px;top:10px;font-size:11px;color:#fff;background:rgba(0,0,0,.45);padding:2px 6px;border-radius:4px">Voorbeeld — zo komt het logo in de video</div><img id="vliegOpnameLogoVoorbeeld" src="logo.png" style="position:absolute;border-radius:50%" title="Logo"></div><span id="vliegOpnameLogoTekst2" style="font-size:12px;color:#555">Logo: Conferentiewoning</span></div><label>Plek <select id="vliegOpnameLogoPlek"><option value="rechts-onder">Rechtsonder</option><option value="links-onder">Linksonder</option><option value="rechts-boven">Rechtsboven</option><option value="links-boven">Linksboven</option><option value="midden">Midden</option><option value="midden-boven">Midden boven</option><option value="midden-onder">Midden onder</option><option value="midden-links">Midden links</option><option value="midden-rechts">Midden rechts</option></select></label><label>Grootte <input type="number" id="vliegOpnameLogoGrootte" min="10" max="2000" step="10" value="384" style="width:80px"> px breed (vrij instelbaar)</label><label>Doorzichtigheid <input type="range" id="vliegOpnameLogoDoorzichtigheid" min="10" max="100" step="5" value="100" style="width:140px"> <span id="vliegOpnameLogoDoorzichtigheidTekst">100%</span></label><label>Afstand tot de rand — zijkant <input type="number" id="vliegOpnameLogoMargeX" min="0" max="500" step="5" value="80" style="width:80px"> <span id="vliegOpnameLogoMargeXTekst">80 px</span></label><label>Afstand tot de rand — boven/onder <input type="number" id="vliegOpnameLogoMargeY" min="0" max="500" step="5" value="20" style="width:80px"> <span id="vliegOpnameLogoMargeYTekst">20 px</span></label><div style="display:flex;gap:6px;flex-wrap:wrap"><label style="cursor:pointer;background:#e3f2fd;border:1px solid #90caf9;border-radius:6px;padding:6px 10px">Eigen logo… <input type="file" id="vliegOpnameLogoBestand" accept="image/*" style="display:none"></label><button id="vliegOpnameLogoStandaard" type="button">Terug naar Conferentiewoning</button></div><div style="font-size:12px;color:#555">Alleen de munt, zonder wit schijfje eronder. Kies een eigen PNG met transparante achtergrond voor het beste resultaat.</div><button id="vliegLogoBeheerKlaar" type="button" style="background:#1565c0;color:#fff;border:0;border-radius:6px;padding:8px;cursor:pointer">Klaar</button></div></div>');}
const _logoWin=document.getElementById('vliegLogoBeheer');const _openLogo=()=>{if(_logoWin){_logoWin.style.display='flex';setTimeout(vliegLogoVoorbeeldUpdate,50);}};const _sluitLogo=()=>{if(_logoWin)_logoWin.style.display='none';};
const _lb=document.getElementById('vliegLogoVensterBtn');if(_lb)_lb.onclick=_openLogo;
const _bi=document.getElementById('vliegOpnameBitrate');if(_bi){vliegOpnameBitrateVeldVernieuwen();_bi.oninput=()=>{const v=Math.max(5,Math.min(300,Math.round(parseFloat(_bi.value)||20)));vliegOpnameBitratePerFormaat[vliegOpnameFormaat]=v;vliegOpnameBitrateOpslaan();};}
const _rb=document.getElementById('vliegRustVensterBtn');if(_rb)_rb.onclick=()=>{vliegRustRender();const _w=document.getElementById('vliegRustBeheer');if(_w)_w.style.display='flex';};
const _ls=document.getElementById('vliegLogoBeheerSluit');if(_ls)_ls.onclick=_sluitLogo;
const _lk=document.getElementById('vliegLogoBeheerKlaar');if(_lk)_lk.onclick=_sluitLogo;
const _syncLogoTekst=()=>{const a=document.getElementById('vliegOpnameLogoTekst');if(a)a.textContent='Logo: '+vliegOpnameLogoNaam;const b=document.getElementById('vliegOpnameLogoTekst2');if(b)b.textContent='Logo: '+vliegOpnameLogoNaam;const pv=document.getElementById('vliegOpnameLogoVoorbeeld');if(pv&&vliegOpnameLogoImg)pv.src=vliegOpnameLogoImg.src;};
const _la=document.getElementById('vliegOpnameLogoAan2');if(_la){_la.checked=vliegOpnameLogoAan;_la.onchange=()=>{vliegOpnameLogoAan=_la.checked;const o=document.getElementById('vliegOpnameLogoAan');if(o)o.checked=_la.checked;};}
const _lp=document.getElementById('vliegOpnameLogoPlek');if(_lp){_lp.value=vliegOpnameLogoPlek;_lp.onchange=()=>{vliegOpnameLogoPlek=_lp.value;vliegLogoVoorbeeldUpdate();};}
const _lg=document.getElementById('vliegOpnameLogoGrootte');if(_lg){_lg.value=String(vliegOpnameLogoGrootte);_lg.oninput=()=>{vliegOpnameLogoGrootte=Math.max(10,Math.min(2000,parseInt(_lg.value,10)||384));vliegLogoVoorbeeldUpdate();};}
const _ld=document.getElementById('vliegOpnameLogoDoorzichtigheid');if(_ld){_ld.value=String(vliegOpnameLogoDoorzichtigheid);_ld.oninput=()=>{vliegOpnameLogoDoorzichtigheid=parseInt(_ld.value,10);const tx=document.getElementById('vliegOpnameLogoDoorzichtigheidTekst');if(tx)tx.textContent=_ld.value+'%';vliegLogoVoorbeeldUpdate();};}
const _mx=document.getElementById('vliegOpnameLogoMargeX');if(_mx){_mx.value=String(vliegOpnameLogoMargeX);_mx.oninput=()=>{vliegOpnameLogoMargeX=Math.max(0,Math.min(500,parseInt(_mx.value,10)||0));const tx=document.getElementById('vliegOpnameLogoMargeXTekst');if(tx)tx.textContent=vliegOpnameLogoMargeX+' px';vliegLogoVoorbeeldUpdate();};}
const _my=document.getElementById('vliegOpnameLogoMargeY');if(_my){_my.value=String(vliegOpnameLogoMargeY);_my.oninput=()=>{vliegOpnameLogoMargeY=Math.max(0,Math.min(500,parseInt(_my.value,10)||0));const tx=document.getElementById('vliegOpnameLogoMargeYTekst');if(tx)tx.textContent=vliegOpnameLogoMargeY+' px';vliegLogoVoorbeeldUpdate();};}
const _lf=document.getElementById('vliegOpnameLogoBestand');if(_lf){_lf.onchange=()=>{const f=_lf.files&&_lf.files[0];if(!f)return;const u=URL.createObjectURL(f);vliegOpnameLogoLaad(u,f.name);setTimeout(()=>{_syncLogoTekst();vliegLogoVoorbeeldUpdate();},150);_lf.value='';};}
const _lstd=document.getElementById('vliegOpnameLogoStandaard');if(_lstd){_lstd.onclick=()=>{vliegOpnameLogoLaad('logo.png','Conferentiewoning');setTimeout(()=>{_syncLogoTekst();vliegLogoVoorbeeldUpdate();},150);};}
// sleepbaar logo-venster
(function(){const kop=document.getElementById('vliegLogoBeheerKop');const win=document.getElementById('vliegLogoBeheer');if(!kop||!win)return;let sx=0,sy=0,ox=0,oy=0,dr=false;kop.addEventListener('pointerdown',e=>{dr=true;sx=e.clientX;sy=e.clientY;const r=win.getBoundingClientRect();ox=r.left;oy=r.top;kop.setPointerCapture(e.pointerId);});kop.addEventListener('pointermove',e=>{if(!dr)return;win.style.left=(ox+e.clientX-sx)+'px';win.style.top=(oy+e.clientY-sy)+'px';win.style.right='auto';});kop.addEventListener('pointerup',()=>{dr=false;});})();
window.addEventListener('wheel',e=>{if(!vogelTopView)return;if(!window.renderer||e.target!==window.renderer.domElement)return;e.preventDefault();topZoom(e.deltaY<0);},{passive:false});document.getElementById('vliegMarkBtn').onclick=()=>{vliegMarkToggle();};document.getElementById('vliegMiniMark').onclick=()=>{vliegMarkToggle();};document.getElementById('vliegBollenBtn').onclick=()=>{vliegBollenToggle();};document.getElementById('vliegMiniBollen').onclick=()=>{vliegBollenToggle();};if(!vliegBollenAan){const bb=document.getElementById('vliegBollenBtn');if(bb)bb.textContent='🔘 Bollen uit';const mb=document.getElementById('vliegMiniBollen');if(mb)mb.textContent='🔘 Bollen uit';}document.getElementById('vliegJoyBtn').onclick=()=>{vliegJoyToggle();};document.getElementById('vliegMiniJoy').onclick=()=>{vliegJoyToggle();};document.getElementById('vliegActieBewerk').onclick=()=>{if(vliegSel!==null)vliegBewerk(vliegSel);};document.getElementById('vliegActieWeg').onclick=()=>{if(vliegSel!==null)vliegPuntVerwijder(vliegSel);};document.getElementById('vliegActieInvoeg').onclick=()=>{if(vliegSel!==null)vliegInvoegStart({naDeel:Math.floor(vliegSel/2)*2});};document.getElementById('vliegActieSluit').onclick=()=>{const ac=document.getElementById('vliegActie');if(ac)ac.style.display='none';vliegSel=null;updateVliegMarkeringen();};document.getElementById('vliegTussenOk').onclick=()=>{vliegTussenBevestig();};document.getElementById('vliegTussenNee').onclick=()=>{vliegInvoegStop();};document.getElementById('vliegInvoegStop').onclick=()=>{vliegInvoegStop();};document.getElementById('vliegRustTussenOk').onclick=()=>{vliegRustPlaatsBevestig();};document.getElementById('vliegRustTussenNee').onclick=()=>{vliegRustKlikStop();};document.getElementById('vliegRustHintStop').onclick=()=>{vliegRustKlikStop();};document.getElementById('vliegPuntKlikBtn').onclick=()=>{vliegInvoegStart(null);};const _vliegLijstEl=document.getElementById('vliegLijst');if(_vliegLijstEl)_vliegLijstEl.addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();vliegLijstZoomZet(vliegLijstZoom+(e.deltaY<0?0.25:-0.25));},{passive:false});vliegLijstZoomZet(vliegLijstZoom);document.getElementById('vliegOpslaan').onclick=(e)=>{vliegOpslaan();vliegBeheerSnapshotMaak();const b=e.target;b.textContent='✓ Opgeslagen';setTimeout(()=>{b.textContent='💾 Opslaan';},1500);};document.getElementById('vliegAnnuleren').onclick=()=>{vliegBeheerAnnuleren();};document.getElementById('vliegVlieg').onclick=()=>{if(vliegOpnameGewapend){vliegOpnameAlHerstart=false;setMenuActief('mVlieg');startVliegOpname();return;}vliegOpslaan();document.getElementById('vliegBeheer').style.display='none';setMenuActief('mVlieg');startVlucht();};document.getElementById('vliegVliegNummers').onclick=()=>{vliegOpslaan();document.getElementById('vliegBeheer').style.display='none';startVlucht(true);};document.getElementById('vliegOpnemen').onclick=()=>{vliegOpnameWapen();};const _etb=document.getElementById('vliegEncoderTest8KBtn');if(_etb)_etb.onclick=()=>{vliegEncoderTest8K();};const vliegFormaatSel=document.getElementById('vliegOpnameFormaat');if(vliegFormaatSel){vliegFormaatSel.value=vliegOpnameFormaat;vliegFormaatSel.onchange=()=>{vliegOpnameFormaat=vliegFormaatSel.value;vliegOpnameKnopUpdate();vliegOpnameBitrateVeldVernieuwen();const _bt=document.getElementById('vliegOpnameTekst');if(_bt&&!vliegOpname)_bt.textContent='Opname '+vliegOpnameFormaatLabel()+' — klaar om te starten';};}const vliegSnelSel=document.getElementById('vliegOpnameSnelheid');if(vliegSnelSel){vliegSnelSel.value=String(vliegOpnameSnelheid);vliegSnelSel.onchange=()=>{vliegOpnameSnelheid=+vliegSnelSel.value;};}vliegOpnameLogoLaad('logo.png','Conferentiewoning');const vliegLogoAan=document.getElementById('vliegOpnameLogoAan');if(vliegLogoAan){vliegLogoAan.checked=vliegOpnameLogoAan;vliegLogoAan.onchange=()=>{vliegOpnameLogoAan=vliegLogoAan.checked;if(vliegOpnameLogoAan&&!vliegOpnameLogoImg)vliegOpnameLogoLaad('logo.png','Conferentiewoning');};}const vliegLogoPlek=document.getElementById('vliegOpnameLogoPlek');if(vliegLogoPlek){vliegLogoPlek.value=vliegOpnameLogoPlek;vliegLogoPlek.onchange=()=>{vliegOpnameLogoPlek=vliegLogoPlek.value;};}const vliegLogoGr=document.getElementById('vliegOpnameLogoGrootte');if(vliegLogoGr){vliegLogoGr.value=String(vliegOpnameLogoGrootte);vliegLogoGr.oninput=()=>{vliegOpnameLogoGrootte=Math.max(10,Math.min(2000,parseInt(vliegLogoGr.value,10)||384));vliegLogoVoorbeeldUpdate();};}const vliegLogoFile=document.getElementById('vliegOpnameLogoBestand');if(vliegLogoFile){vliegLogoFile.onchange=()=>{const f=vliegLogoFile.files&&vliegLogoFile.files[0];if(!f)return;const url=URL.createObjectURL(f);vliegOpnameLogoLaad(url,f.name.replace(/\.[^.]+$/,''));vliegOpnameLogoAan=true;if(vliegLogoAan)vliegLogoAan.checked=true;};}const vliegKwSel=document.getElementById('vliegOpnameVR180Kwaliteit');if(vliegKwSel){vliegKwSel.value=vliegOpnameVR180Kwaliteit;vliegKwSel.onchange=()=>{vliegOpnameVR180Kwaliteit=vliegKwSel.value;};}const vliegVanEl=document.getElementById('vliegOpnameVan');if(vliegVanEl){vliegVanEl.value=String(vliegOpnameVanFrame);vliegVanEl.onchange=()=>{vliegOpnameVanFrame=Math.max(0,Math.floor(+vliegVanEl.value)||0);};}const vliegTotEl=document.getElementById('vliegOpnameTot');if(vliegTotEl){vliegTotEl.value=vliegOpnameTotFrame>0?String(vliegOpnameTotFrame):'';vliegTotEl.onchange=()=>{vliegOpnameTotFrame=Math.max(0,Math.floor(+vliegTotEl.value)||0);};}const vliegDeelEl=document.getElementById('vliegOpnameDeel');if(vliegDeelEl){vliegDeelEl.value=String(vliegOpnameDeelNr);vliegDeelEl.onchange=()=>{vliegOpnameDeelNr=Math.max(1,Math.floor(+vliegDeelEl.value)||1);};}const vliegTotBtn=document.getElementById('vliegOpnameTotaal');if(vliegTotBtn)vliegTotBtn.onclick=()=>{vliegOpnameTotaalBereken();};[1,2,3,4].forEach(k=>{const b=document.getElementById('vliegOpnameKwart'+k);if(b)b.onclick=()=>{vliegOpnameKwartZet(k);};});[1,2].forEach(k=>{const b=document.getElementById('vliegOpnameHelft'+k);if(b)b.onclick=()=>{vliegOpnameDeelZet(k,2);};});vliegOpnameTotaalToon();vliegOpnameKnopUpdate();document.getElementById('vliegExport').onclick=()=>{vliegZorgEdit();const data={delen:editPunten.map(p=>[+p[0],+p[1],+p[2]||0,+p[3]||1,+p[4]||0,+(p[5]||0),+(p[6]!==undefined?p[6]:50),(typeof p[7]==='number'&&!isNaN(p[7])?Math.round(p[7]):null)]),rustpunten:(editRustpunten||[]).map(r=>[+r[0]||0,+r[1]||0,Math.max(0,+r[2]||0),(r[3]===1?1:(r[3]===-1?-1:0)),(typeof r[4]==='number'?r[4]:null),(typeof r[5]==='number'?r[5]:null),(typeof r[6]==='number'?r[6]:null),(typeof r[7]==='number'?r[7]:null),(typeof r[8]==='number'?r[8]:null),(typeof r[9]==='number'?r[9]:null)])};const code=btoa(unescape(encodeURIComponent(JSON.stringify(data))));const v=document.getElementById('vliegExportVeld');if(v)v.value=code;const d=document.getElementById('vliegExportDlg');if(d)d.style.display='block';if(navigator.clipboard)navigator.clipboard.writeText(code).catch(()=>{});};document.getElementById('vliegImport').onclick=()=>{const v=document.getElementById('vliegExportVeld');if(v)v.value='';const d=document.getElementById('vliegExportDlg');if(d)d.style.display='block';};document.getElementById('vliegExportKopie').onclick=()=>{const v=document.getElementById('vliegExportVeld');if(v&&v.value){if(navigator.clipboard)navigator.clipboard.writeText(v.value).catch(()=>{});v.select();alert('Code gekopieerd. Bewaar hem ergens (notitie, mail).');}else{alert('Druk eerst op 📤 Exporteer route om een code te maken.');}};document.getElementById('vliegExportImp').onclick=()=>{const v=document.getElementById('vliegExportVeld');const code=(v.value||'').trim();if(!code){alert('Plak eerst een routecode in het veld.');return;}try{const data=JSON.parse(decodeURIComponent(escape(atob(code))));if(data.delen&&data.delen.length){editPunten=data.delen.map(p=>p.slice());}else if(data.punten&&data.punten.length){editPunten=vliegOudeRouteNaarDelen(data.punten);}else throw new Error('x');editRustpunten=(data.rustpunten||[]).map(r=>[+r[0]||0,+r[1]||0,Math.max(0,+r[2]||0),(r[3]===1?1:(r[3]===-1?-1:0)),(typeof r[4]==='number'?r[4]:null),(typeof r[5]==='number'?r[5]:null)]);vliegOpslaan();renderVliegLijst();const d=document.getElementById('vliegExportDlg');if(d)d.style.display='none';alert('Route geïmporteerd.');}catch(e){alert('Deze code is niet geldig.');}};document.getElementById('vliegExportSluit').onclick=()=>{const d=document.getElementById('vliegExportDlg');if(d)d.style.display='none';};const kop=document.getElementById('vliegBeheerKop');kop.addEventListener('pointerdown',e=>{if(e.target.closest('button'))return;const pb=document.getElementById('vliegBeheer');const r=pb.getBoundingClientRect();vliegPanelSleep={dx:e.clientX-r.left,dy:e.clientY-r.top};pb.style.left=r.left+'px';pb.style.top=r.top+'px';pb.style.height=r.height+'px';pb.style.right='auto';pb.style.bottom='auto';e.preventDefault();});window.addEventListener('pointermove',e=>{if(!vliegPanelSleep)return;const pb=document.getElementById('vliegBeheer');const w=pb.offsetWidth,h=pb.offsetHeight;pb.style.left=Math.max(0,Math.min(innerWidth-w,e.clientX-vliegPanelSleep.dx))+'px';pb.style.top=Math.max(48,Math.min(innerHeight-h,e.clientY-vliegPanelSleep.dy))+'px';});window.addEventListener('pointerup',()=>{vliegPanelSleep=null;});}
let vliegBeheerSnapshot=null,vliegBeheerSnapshotGemaakt=false;
function vliegBeheerSnapshotMaak(){try{vliegBeheerSnapshot=localStorage.getItem(VLUCHT_KEY);}catch(e){vliegBeheerSnapshot=null;}vliegBeheerSnapshotGemaakt=true;}
function vliegBeheerAnnuleren(){let gewijzigd=false;try{gewijzigd=vliegBeheerSnapshotGemaakt&&(localStorage.getItem(VLUCHT_KEY)!==vliegBeheerSnapshot);}catch(e){}if(gewijzigd&&!confirm('Wijzigingen ongedaan maken? De route gaat terug naar de stand van toen je Wandeling beheren opende (of je laatste Opslaan).'))return;if(vliegBeheerSnapshotGemaakt){try{if(vliegBeheerSnapshot===null)localStorage.removeItem(VLUCHT_KEY);else localStorage.setItem(VLUCHT_KEY,vliegBeheerSnapshot);}catch(e){}try{omSnapOpslaan();}catch(e){}}vliegBeheerGeopend=false;editPunten=null;vliegZorgEdit();const b=document.getElementById('vliegBeheer');if(b)b.style.display='none';const mn=document.getElementById('vliegMini');if(mn)mn.style.display='none';vliegMini=false;vliegBeheerZet(false);updateVliegMarkeringen();renderVliegLijst();}
function openVliegBeheer(){vliegBeheerGeopend=true;vliegBeheerSnapshotMaak();vliegZorgEdit();vliegMaakUI();vliegProfielenLijst();vliegBeheerZet(true);vliegMini=false;const mn=document.getElementById('vliegMini');if(mn)mn.style.display='none';document.getElementById('vliegBeheer').style.display='flex';omAccountBar();renderVliegLijst();vliegLijstZoomZet(vliegLijstZoom);}
setTimeout(()=>{if(!vliegBeheerGeopend){const pb=document.getElementById('vliegBeheer');if(pb)pb.style.display='none';const mn=document.getElementById('vliegMini');if(mn)mn.style.display='none';}},50);
// ---------- Rustpunt: los van de vluchtpunten. Kijkrichting automatisch: in = invliegrichting, uit = uitvliegrichting ----------
let editRustpunten=[];
function vliegRustRender(){
  const el=document.getElementById('vliegRustLijst');
  if(!el)return;
  if(!document.getElementById('vliegRustBeheer')){
    document.body.insertAdjacentHTML('beforeend','<div id="vliegRustBeheer" style="position:fixed;top:80px;right:20px;width:400px;max-width:94vw;max-height:80vh;background:#fff;color:#111;border-radius:12px;box-shadow:0 4px 24px rgba(0,0,0,.35);z-index:141;display:none;flex-direction:column;overflow:hidden"><div id="vliegRustBeheerKop" style="padding:10px 12px;background:#e8a33d;color:#111;font-weight:700;display:flex;justify-content:space-between;align-items:center;cursor:move;flex:0 0 auto"><span>⏸ Rustpunten</span><button id="vliegRustBeheerSluit" style="background:#fff;color:#111;border:0;border-radius:6px;padding:2px 8px;cursor:pointer">✕</button></div><div id="vliegRustBeheerInhoud" style="flex:1 1 auto;overflow-y:auto;min-height:0"></div><div style="padding:10px;flex:0 0 auto"><button id="vliegRustBeheerKlaar" type="button" style="background:#e8a33d;color:#111;border:0;border-radius:6px;padding:8px;cursor:pointer;width:100%;font-weight:700">Klaar</button></div></div>');
    const _w=document.getElementById('vliegRustBeheer'),_inh=document.getElementById('vliegRustBeheerInhoud');
    if(_inh&&el.parentNode!==_inh)_inh.appendChild(el);
    el.style.display='block';el.style.maxHeight='none';el.style.overflow='visible';
    const _sluit=()=>{if(_w)_w.style.display='none';};
    const _s=document.getElementById('vliegRustBeheerSluit');if(_s)_s.onclick=_sluit;
    const _k=document.getElementById('vliegRustBeheerKlaar');if(_k)_k.onclick=_sluit;
    const _kop=document.getElementById('vliegRustBeheerKop');
    if(_kop){let _sx=0,_sy=0,_ox=0,_oy=0,_dr=false;_kop.addEventListener('pointerdown',e=>{_dr=true;_sx=e.clientX;_sy=e.clientY;const r=_w.getBoundingClientRect();_ox=r.left;_oy=r.top;_kop.setPointerCapture(e.pointerId);});_kop.addEventListener('pointermove',e=>{if(!_dr)return;_w.style.left=(_ox+e.clientX-_sx)+'px';_w.style.top=(_oy+e.clientY-_sy)+'px';_w.style.right='auto';});_kop.addEventListener('pointerup',()=>{_dr=false;});}
  }
  const _aantal=document.getElementById('vliegRustAantal');if(_aantal)_aantal.textContent=editRustpunten.length?('('+editRustpunten.length+' rustpunt'+(editRustpunten.length===1?'':'en')+')'):'(nog geen rustpunten)';
  let h='<div style="margin:0 10px 10px;border:2px solid #e8a33d;border-radius:10px;padding:8px 10px;background:#fff8ec"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px"><b>⏸ Rustpunten</b><span style="display:flex;gap:4px"><button id="vliegRustKlikBtn">📍 Rustpunt klikken</button><button id="vliegRustHierBtn">⏸ Rustpunt hier</button></span></div><div style="font-size:12px;color:#555;margin-bottom:6px">Het rustpunt ligt IN de route, tussen de twee vluchtpunten die je kiest: de rode routelijn en de vlucht gaan erdoorheen. De camera blijft op de route staan en draait alleen het hoofd: van Kijkrichting-start naar Kijkrichting-eind. Klik “Rustpunt klikken” en klik daarna in het model waar het rustpunt moet komen — je kiest dan tussen welke twee vluchtpunten het ligt. Of loop naar de plek en klik “Rustpunt hier”.</div>';
  if(!editRustpunten.length)h+='<div style="font-size:12px;color:#555">Nog geen rustpunten.</div>';
  editRustpunten.forEach((r,ri)=>{
    h+='<div data-rustkaart="'+ri+'" style="'+(ri===vliegRustSel?'border:3px solid #e8a33d;background:#fff8e6;':'border-top:1px dashed #d8b98a;')+'padding:6px 0"><div style="display:flex;justify-content:space-between;align-items:center"><b>Rustpunt '+(ri+1)+'</b>'+(typeof r[4]==='number'&&typeof r[5]==='number'?' <span style="font-size:11px;color:#555">tussen '+vliegPuntLabel(r[4])+' en '+vliegPuntLabel(r[5])+'</span>':'')+'<span style="display:flex;gap:4px"><button data-rust="kijk" data-ri="'+ri+'" title="Naar dit rustpunt gaan">👁</button><button data-rust="weg" data-ri="'+ri+'" title="Rustpunt verwijderen">🗑</button></span></div>'
    +'<div style="display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin-top:2px">X <input type="number" step="0.1" value="'+r[0]+'" data-rust="x" data-ri="'+ri+'" style="width:54px"> Z <input type="number" step="0.1" value="'+r[1]+'" data-rust="z" data-ri="'+ri+'" style="width:54px"> Duur <input type="number" min="0" max="120" step="1" value="'+r[2]+'" data-rust="duur" data-ri="'+ri+'" style="width:50px"> s</div>'
    +'<div style="display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin-top:2px">Verticaal start <input type="number" min="-90" max="90" step="5" title="Negatief = omhoog kijken, positief = omlaag. Leeg = volg de route." placeholder="route" value="'+(typeof r[6]==='number'?r[6]:'')+'" data-rust="v0" data-ri="'+ri+'" style="width:54px">° → Verticaal eind <input type="number" min="-90" max="90" step="5" title="Negatief = omhoog kijken, positief = omlaag. Leeg = zelfde als start." placeholder="route" value="'+(typeof r[7]==='number'?r[7]:'')+'" data-rust="v1" data-ri="'+ri+'" style="width:54px">°</div>'
    +'<div style="display:flex;flex-wrap:wrap;gap:4px;align-items:center;margin-top:2px">Kijkrichting start <input type="number" min="-180" max="180" step="5" title="Kompasrichting waar de camera heen kijkt bij aankomst. Leeg = vliegrichting." placeholder="route" value="'+(typeof r[8]==='number'?r[8]:'')+'" data-rust="k0" data-ri="'+ri+'" style="width:54px">° → Kijkrichting eind <input type="number" min="-180" max="180" step="5" title="Kompasrichting waar de camera heen kijkt bij vertrek. Leeg = vliegrichting." placeholder="route" value="'+(typeof r[9]==='number'?r[9]:'')+'" data-rust="k1" data-ri="'+ri+'" style="width:54px">°</div>'
    +'<div style="display:flex;gap:4px;align-items:center;margin-top:2px">Draai <select data-rust="draai" data-ri="'+ri+'"><option value="0"'+(r[3]===0?' selected':'')+'>Automatisch (kortste weg)</option><option value="1"'+(r[3]===1?' selected':'')+'>Met klok mee</option><option value="-1"'+(r[3]===-1?' selected':'')+'>Tegen klok in</option></select> <span style="font-size:11px;color:#555">Kijkrichting: automatisch</span></div></div>';
  });
  h+='</div>';
  el.innerHTML=h;
  const hb=document.getElementById('vliegRustHierBtn');if(hb)hb.onclick=()=>{vliegRustHier();};const kb=document.getElementById('vliegRustKlikBtn');if(kb)kb.onclick=()=>{vliegRustKlikStart();};
  el.querySelectorAll('input[data-rust],select[data-rust]').forEach(inp=>{inp.onchange=()=>{const ri=+inp.dataset.ri,k=inp.dataset.rust;if(k==='x')editRustpunten[ri][0]=+inp.value;if(k==='z')editRustpunten[ri][1]=+inp.value;if(k==='duur')editRustpunten[ri][2]=Math.max(0,+inp.value||0);if(k==='draai')editRustpunten[ri][3]=+inp.value;if(k==='v0')editRustpunten[ri][6]=(inp.value===''||isNaN(+inp.value)?undefined:+inp.value);if(k==='v1')editRustpunten[ri][7]=(inp.value===''||isNaN(+inp.value)?undefined:+inp.value);if(k==='k0')editRustpunten[ri][8]=(inp.value===''||isNaN(+inp.value)?undefined:((+inp.value+540)%360)-180);if(k==='k1')editRustpunten[ri][9]=(inp.value===''||isNaN(+inp.value)?undefined:((+inp.value+540)%360)-180);vliegOpslaan();vliegRustRender();vliegAutoSaveToon();};});
  el.querySelectorAll('[data-rustkaart]').forEach(kd=>{kd.onclick=(e)=>{if(e.target.closest('input,select,button'))return;vliegRustSel=+kd.dataset.rustkaart;vliegRustRender();};});
  el.querySelectorAll('button[data-rust]').forEach(btn=>{btn.onclick=()=>{const ri=+btn.dataset.ri,a=btn.dataset.rust;if(a==='weg'){editRustpunten.splice(ri,1);if(vliegRustSel!==null){if(vliegRustSel===ri)vliegRustSel=null;else if(vliegRustSel>ri)vliegRustSel--;}vliegOpslaan();vliegRustRender();}if(a==='kijk'){const r=editRustpunten[ri];if(r)pos.set(r[0],pos.y,r[1]);};};});
updateVliegMarkeringen();
}
function vliegRustHier(){
  if(!editRustpunten)editRustpunten=[];
  editRustpunten.push([Math.round(pos.x*10)/10,Math.round(pos.z*10)/10,10,0]);
  vliegOpslaan();vliegRustRender();vliegAutoSaveToon();
}
let vliegRustKlik=false,vliegRustPlaats=null,vliegRustSel=null,vliegRustDrag=null;
function vliegRustKlikStart(){vliegZorgEdit();vliegRustKlik=true;vliegRustPlaats=null;const h=document.getElementById('vliegRustHint');if(h)h.style.display='flex';const a=document.getElementById('vliegActie');if(a)a.style.display='none';}
function vliegRustKlikStop(){vliegRustKlik=false;vliegRustPlaats=null;const h=document.getElementById('vliegRustHint');if(h)h.style.display='none';const t=document.getElementById('vliegRustTussen');if(t)t.style.display='none';}
function vliegPuntLabel(i){return 'Deel '+(Math.floor(i/2)+1)+' — '+(i%2?'Eind':'Begin');}
function vliegDichtsteSegment(px,pz){vliegZorgEdit();const dist=(i)=>{const a=editPunten[i],b=editPunten[i+1];const dx=b[0]-a[0],dz=b[1]-a[1];const L2=dx*dx+dz*dz;let f=L2>0?((px-a[0])*dx+(pz-a[1])*dz)/L2:0;f=Math.max(0,Math.min(1,f));return Math.hypot(px-(a[0]+dx*f),pz-(a[1]+dz*f));};let best=-1,bestD=1e18,bestGap=-1,bestGapD=1e18;for(let i=0;i+1<editPunten.length;i++){const d=dist(i);if(d<bestD){bestD=d;best=i;}if(i%2===1&&d<bestGapD){bestGapD=d;bestGap=i;}}if(bestGap>=0&&bestGapD<=bestD+1)return bestGap;return best;}
function vliegRustTussenVul(){const s1=document.getElementById('vliegRustVoor'),s2=document.getElementById('vliegRustNa');if(!s1||!s2)return;vliegZorgEdit();let o='';for(let i=0;i<editPunten.length;i++){o+='<option value="'+i+'">'+vliegPuntLabel(i)+'</option>';}s1.innerHTML=o;s2.innerHTML=o;const d=vliegRustPlaats?vliegDichtsteSegment(vliegRustPlaats[0],vliegRustPlaats[1]):-1;if(d>=0){s1.value=String(d);s2.value=String(Math.min(d+1,editPunten.length-1));}else if(editPunten.length>1){s1.value='0';s2.value='1';}const _upd=()=>{const t=document.getElementById('vliegRustTussenBevestig');if(t)t.textContent='Je plaatst het rustpunt tussen '+vliegPuntLabel(+s1.value)+' en '+vliegPuntLabel(+s2.value)+'.';};s1.onchange=()=>{if(editPunten.length>1)s2.value=String(Math.min(+s1.value+1,editPunten.length-1));_upd();};s2.onchange=()=>{if(editPunten.length>1)s1.value=String(Math.max(0,+s2.value-1));_upd();};_upd();}
function vliegRustSelecteer(ri){vliegRustSel=ri;vliegRustRender();const k=document.querySelector('[data-rustkaart="'+ri+'"]');if(k)k.scrollIntoView({block:'center'});}
function vliegRustPlaatsBevestig(){if(!vliegRustPlaats)return;const s1=document.getElementById('vliegRustVoor'),s2=document.getElementById('vliegRustNa');const voor=s1?+s1.value:0,na=s2?+s2.value:voor;vliegZorgEdit();editRustpunten.push([vliegRustPlaats[0],vliegRustPlaats[1],10,0,voor,na]);vliegRustKlikStop();vliegOpslaan();vliegRustRender();vliegAutoSaveToon();}
function vliegPuntKaart(i,naam,p){
  const y=niveauY(p[2]);
  return '<div data-vliegkaart="'+i+'" style="'+(i===vliegSel?'border:3px solid #9a3b2e;background:#fff3f0;':'border:2px solid #888;background:#fbfbfb;')+'border-radius:10px;padding:6px 10px;margin-bottom:6px;box-shadow:0 1px 4px rgba(0,0,0,.12)">'
  +'<button data-vlieg="bekijk" data-i="'+i+'" title="Klik om in normaal beeld naar dit punt te gaan" style="font-weight:700;margin-bottom:2px;background:none;border:none;padding:0;cursor:pointer;text-align:left;font-size:inherit;color:inherit">'+naam+' — <span data-y="'+i+'">≈ '+y.toFixed(1).replace('.',',')+' m</span> 👁</button>'
  +'<div style="display:flex;gap:4px;align-items:center">X<input data-vlieg="x" data-i="'+i+'" type="number" step="0.1" value="'+p[0]+'" style="width:54px"> Z<input data-vlieg="z" data-i="'+i+'" type="number" step="0.1" value="'+p[1]+'" style="width:54px"></div>'
  +'<div style="display:flex;gap:4px;align-items:center;margin-top:2px">Hoogte <select data-vlieg="n" data-i="'+i+'"><option value="0"'+(p[2]===0?' selected':'')+'>BG (grond)</option><option value="1"'+(p[2]===1?' selected':'')+'>ET1 (1e etage)</option><option value="2"'+(p[2]===2?' selected':'')+'>ET2 (boven daken)</option></select> Snelheid <select data-vlieg="s" data-i="'+i+'"><option value="0.1"'+(p[3]===0.1?' selected':'')+'>0,1x</option><option value="0.5"'+(p[3]===0.5?' selected':'')+'>0,5x</option><option value="1"'+(p[3]===1?' selected':'')+'>1x</option><option value="2"'+(p[3]===2?' selected':'')+'>2x</option><option value="3"'+(p[3]===3?' selected':'')+'>3x</option><option value="4"'+(p[3]===4?' selected':'')+'>4x</option></select></div>'
  +'<div style="display:block;margin-top:2px"><div style="display:flex;gap:4px;align-items:center">👇 V <input type="number" min="0" max="90" step="5" value="'+(p[4]||0)+'" data-vlieg="h" data-i="'+i+'" style="width:54px">° H <input type="number" min="-180" max="180" step="5" value="'+(((p[5]||0)+540)%360-180)+'" data-vlieg="hh" data-i="'+i+'" style="width:54px">°</div>'
  +'<div style="display:flex;gap:4px;align-items:center;margin-top:2px">🧭 Kompas <input type="number" min="0" max="360" step="5" value="'+(typeof p[7]==='number'&&!isNaN(p[7])?p[7]:'')+'" data-vlieg="k" data-i="'+i+'" style="width:54px">° <span data-kompas="'+i+'">'+vliegKompasTekst(i)+'</span></div></div></div>';
}
function renderVliegLijst(){
  const el=document.getElementById('vliegLijst');
  if(!el){updateVliegMarkeringen();return;}
  let h='';
  for(let d=0;d<editPunten.length;d+=2){
    const B=editPunten[d],E=editPunten[d+1];if(!E)break;
    const dn=d/2+1;
    h+='<div style="border:2px solid #1565c0;border-radius:10px;padding:8px 10px;margin-bottom:8px;background:#f2f7ff;box-shadow:0 1px 4px rgba(0,0,0,.12)"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px"><b>Deel '+dn+'</b></div>';
    h+=vliegPuntKaart(d,'Begin',B);
    h+=vliegPuntKaart(d+1,'Eind',E);
    if(d+2<editPunten.length){
      const gap=Math.hypot(editPunten[d+2][0]-E[0],editPunten[d+2][1]-E[1]);
      h+='<div style="margin-top:2px;font-size:12px;color:#555">↪ Bocht naar deel '+(dn+1)+': '+gap.toFixed(1).replace('.',',')+' m tussenruimte — verder uit elkaar = ruimere bocht</div>';
    }
    h+='</div>';
  }
  el.innerHTML=h||'<div style="font-size:13px;color:#555">Nog geen delen. Loop naar de eerste plek en klik <button id="vliegEersteDeel">➕ Eerste deel hier toevoegen</button>.</div>';const eb=document.getElementById('vliegEersteDeel');if(eb)eb.onclick=()=>{vliegPuntHier();};
  el.querySelectorAll('input[data-vlieg],select[data-vlieg]').forEach(inp=>{inp.onchange=()=>{const i=+inp.dataset.i;const k=inp.dataset.vlieg;if(k==='x')editPunten[i][0]=+inp.value;if(k==='z')editPunten[i][1]=+inp.value;if(k==='n'){editPunten[i][2]=+inp.value;const lb=el.querySelector('[data-y="'+i+'"]');if(lb)lb.textContent='≈ '+niveauY(+inp.value).toFixed(1).replace('.',',')+' m';}if(k==='s')editPunten[i][3]=+inp.value;if(k==='h')editPunten[i][4]=+inp.value;if(k==='hh'){let hv=+inp.value;if(isNaN(hv))hv=0;hv=((hv+540)%360)-180;editPunten[i][5]=hv;inp.value=hv;}if(k==='k'){const v=inp.value.trim();if(v===''){delete editPunten[i][7];}else{let kv=+v;if(isNaN(kv))kv=0;editPunten[i][7]=vliegKompasNorm(kv);inp.value=editPunten[i][7];}}
if(k==='k'||k==='hh'){const sp=el.querySelector('[data-kompas="'+i+'"]');if(sp)sp.textContent=vliegKompasTekst(i);}updateVliegMarkeringen();vliegOpslaan();vliegAutoSaveToon();};});
  el.querySelectorAll('button[data-vlieg]').forEach(btn=>{btn.onclick=()=>{vliegBekijkPunt(+btn.dataset.i);};});
  el.querySelectorAll('button[data-deel]').forEach(btn=>{btn.onclick=()=>{const d=+btn.dataset.d;const a=btn.dataset.deel;
    if(a==='voeg'){vliegInvoegStart({naDeel:d});}
    if(a==='weg'){editPunten.splice(d,2);}
    if(a==='omhoog'&&d>0){const a0=editPunten[d-2],a1=editPunten[d-1];editPunten[d-2]=editPunten[d];editPunten[d-1]=editPunten[d+1];editPunten[d]=a0;editPunten[d+1]=a1;}
    if(a==='omlaag'&&d+3<editPunten.length){const a0=editPunten[d+2],a1=editPunten[d+3];editPunten[d+2]=editPunten[d];editPunten[d+3]=editPunten[d+1];editPunten[d]=a0;editPunten[d+1]=a1;}
    renderVliegLijst();vliegOpslaan();vliegAutoSaveToon();};});
  updateVliegMarkeringen();vliegRustRender();const _pa=document.getElementById('vliegPuntenAantal');if(_pa)_pa.textContent='('+editPunten.length+' punten)';
}
function vliegAutoSaveToon(){const a=document.getElementById('vliegAutoSave');if(a){const d=new Date();a.textContent='\u2713 Automatisch opgeslagen om '+String(d.getHours()).padStart(2,'0')+':'+String(d.getMinutes()).padStart(2,'0')+':'+String(d.getSeconds()).padStart(2,'0');}}

const VLUCHT_PROFIELEN_KEY='conferentiewoning_vluchtprofielen';
function vliegProfielEsc(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}
function vliegProfielenLees(){try{const r=JSON.parse(localStorage.getItem(VLUCHT_PROFIELEN_KEY)||'{}');return r&&typeof r==='object'?r:{};}catch(e){return{};}}
function vliegProfielenSchrijf(o){try{localStorage.setItem(VLUCHT_PROFIELEN_KEY,JSON.stringify(o));}catch(e){}}
function vliegProfielSnapshot(){return{v:1,formaat:vliegOpnameFormaat,snelheid:vliegOpnameSnelheid,vr180Kwaliteit:vliegOpnameVR180Kwaliteit,vanFrame:vliegOpnameVanFrame,totFrame:vliegOpnameTotFrame,deelNr:vliegOpnameDeelNr,bitrate:JSON.parse(JSON.stringify(vliegOpnameBitratePerFormaat||{})),logo:{aan:vliegOpnameLogoAan,plek:vliegOpnameLogoPlek,grootte:vliegOpnameLogoGrootte,doorzichtigheid:vliegOpnameLogoDoorzichtigheid,margeX:vliegOpnameLogoMargeX,margeY:vliegOpnameLogoMargeY,naam:vliegOpnameLogoNaam},punten:JSON.parse(JSON.stringify(editPunten||[])),rustpunten:JSON.parse(JSON.stringify(editRustpunten||[]))};}
function vliegProfielStatus(txt){const el=document.getElementById('vliegProfielStatus');if(el)el.textContent=txt;}
function vliegProfielOpslaan(){const inp=document.getElementById('vliegProfielNaam');const naam=inp?inp.value.trim():'';if(!naam){vliegProfielStatus('Geef eerst een naam in, bijv. “VR180 4K avond”.');return;}const alle=vliegProfielenLees();const bestond=!!alle[naam];alle[naam]=vliegProfielSnapshot();vliegProfielenSchrijf(alle);vliegProfielenLijst();vliegProfielStatus((bestond?'Bijgewerkt: ':'Opgeslagen: ')+'“'+naam+'”.');}
function vliegProfielenLijst(){const lijst=document.getElementById('vliegProfielLijst');if(!lijst)return;const alle=vliegProfielenLees();const namen=Object.keys(alle);if(!namen.length){lijst.innerHTML='<span style="font-size:12px;color:#777">Nog geen opgeslagen instellingen. Stel alles in zoals je het wilt, geef een naam en druk op Opslaan.</span>';return;}lijst.innerHTML= namen.map(function(n){const pr=alle[n];const lbl=vliegOpnameFormaatLabelVoor(pr.formaat||'sbs');const np=(pr.punten||[]).length;return '<div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;border:1px solid #e2e2e2;border-radius:6px;padding:4px 6px;background:#fff"><b style="font-size:12px">'+vliegProfielEsc(n)+'</b><span style="font-size:11px;color:#555">'+vliegProfielEsc(lbl)+' · deel '+(pr.deelNr||1)+' · '+np+' vluchtpunten</span><span style="margin-left:auto;display:flex;gap:4px"><button type="button" data-profiel-export="'+vliegProfielEsc(n)+'" title="Exporteer als '+vliegProfielEsc(vliegProfielBestandsnaam(n))+'">⬆ Exporteer</button><button type="button" data-profiel-gebruik="'+vliegProfielEsc(n)+'">▶ Gebruik</button><button type="button" data-profiel-weg="'+vliegProfielEsc(n)+'" title="Verwijderen">✕</button></span></div>';}).join('');}
function vliegProfielVeldenSync(){const zet=function(id,v){const el=document.getElementById(id);if(el)el.value=v;};zet('vliegOpnameFormaat',vliegOpnameFormaat);zet('vliegOpnameSnelheid',String(vliegOpnameSnelheid));zet('vliegOpnameVR180Kwaliteit',vliegOpnameVR180Kwaliteit);zet('vliegOpnameVan',String(vliegOpnameVanFrame));zet('vliegOpnameTot',vliegOpnameTotFrame>0?String(vliegOpnameTotFrame):'');zet('vliegOpnameDeel',String(vliegOpnameDeelNr));const la=document.getElementById('vliegOpnameLogoAan');if(la)la.checked=vliegOpnameLogoAan;const la2=document.getElementById('vliegOpnameLogoAan2');if(la2)la2.checked=vliegOpnameLogoAan;zet('vliegOpnameLogoPlek',vliegOpnameLogoPlek);zet('vliegOpnameLogoGrootte',String(vliegOpnameLogoGrootte));zet('vliegOpnameLogoDoorzichtigheid',String(vliegOpnameLogoDoorzichtigheid));zet('vliegOpnameLogoMargeX',String(vliegOpnameLogoMargeX));zet('vliegOpnameLogoMargeY',String(vliegOpnameLogoMargeY));const t1=document.getElementById('vliegOpnameLogoDoorzichtigheidTekst');if(t1)t1.textContent=vliegOpnameLogoDoorzichtigheid+'%';const t2=document.getElementById('vliegOpnameLogoMargeXTekst');if(t2)t2.textContent=vliegOpnameLogoMargeX+' px';const t3=document.getElementById('vliegOpnameLogoMargeYTekst');if(t3)t3.textContent=vliegOpnameLogoMargeY+' px';const lt=document.getElementById('vliegOpnameLogoTekst');if(lt)lt.textContent='Logo: '+vliegOpnameLogoNaam;const lt2=document.getElementById('vliegOpnameLogoTekst2');if(lt2)lt2.textContent='Logo: '+vliegOpnameLogoNaam;try{vliegOpnameBitrateVeldVernieuwen();}catch(e){}try{vliegOpnameKnopUpdate();}catch(e){}try{vliegLogoVoorbeeldUpdate();}catch(e){}const bt=document.getElementById('vliegOpnameTekst');if(bt&&!vliegOpname)bt.textContent='Opname '+vliegOpnameFormaatLabel()+' — klaar om te starten';}
function vliegProfielGebruiken(naam){const alle=vliegProfielenLees();const pr=alle[naam];if(!pr)return;vliegOpnameFormaat=pr.formaat||'sbs';vliegOpnameSnelheid=pr.snelheid||1;vliegOpnameVR180Kwaliteit=pr.vr180Kwaliteit||'scherp';vliegOpnameVanFrame=pr.vanFrame||0;vliegOpnameTotFrame=pr.totFrame||0;vliegOpnameDeelNr=pr.deelNr||1;if(pr.bitrate&&typeof pr.bitrate==='object'){vliegOpnameBitratePerFormaat=Object.assign({},vliegOpnameBitratePerFormaat,pr.bitrate);try{vliegOpnameBitrateOpslaan();}catch(e){}}if(pr.logo){vliegOpnameLogoAan=!!pr.logo.aan;vliegOpnameLogoPlek=pr.logo.plek||'rechts-onder';vliegOpnameLogoGrootte=pr.logo.grootte!=null?pr.logo.grootte:384;vliegOpnameLogoDoorzichtigheid=pr.logo.doorzichtigheid!=null?pr.logo.doorzichtigheid:100;vliegOpnameLogoMargeX=pr.logo.margeX!=null?pr.logo.margeX:80;vliegOpnameLogoMargeY=pr.logo.margeY!=null?pr.logo.margeY:20;vliegOpnameLogoNaam=pr.logo.naam||'Conferentiewoning';if(vliegOpnameLogoNaam==='Conferentiewoning'){try{vliegOpnameLogoLaad('logo.png','Conferentiewoning');}catch(e){}}}editPunten=JSON.parse(JSON.stringify(pr.punten||[]));editRustpunten=JSON.parse(JSON.stringify(pr.rustpunten||[]));try{vliegOpslaan();}catch(e){}vliegProfielVeldenSync();try{renderVliegLijst();}catch(e){}try{vliegRustRender();}catch(e){}try{updateVliegMarkeringen();}catch(e){}try{vliegOpnameTotaalBereken();}catch(e){}vliegProfielStatus('Geladen: “'+naam+'” — klaar om op te nemen.');}
function vliegProfielVerwijderen(naam){if(!confirm('“'+naam+'” verwijderen?'))return;const alle=vliegProfielenLees();delete alle[naam];vliegProfielenSchrijf(alle);vliegProfielenLijst();vliegProfielStatus('Verwijderd: “'+naam+'”.');}
document.addEventListener('click',function(e){try{const ex=e.target&&e.target.closest?e.target.closest('[data-profiel-export]'):null;if(ex){vliegProfielExportEén(ex.getAttribute('data-profiel-export'));return;}const g=e.target&&e.target.closest?e.target.closest('[data-profiel-gebruik]'):null;if(g){vliegProfielGebruiken(g.getAttribute('data-profiel-gebruik'));return;}const w=e.target&&e.target.closest?e.target.closest('[data-profiel-weg]'):null;if(w){vliegProfielVerwijderen(w.getAttribute('data-profiel-weg'));return;}if(e.target&&e.target.id==='vliegProfielOpslaanBtn'){vliegProfielOpslaan();}}catch(err){}});
document.addEventListener('keydown',function(e){try{if(e.target&&e.target.id==='vliegProfielNaam'&&e.key==='Enter'){e.preventDefault();vliegProfielOpslaan();}}catch(err){}});


let vliegProfielExportBestandsnaam='conferentiewoning-vluchtinstellingen.json';
function vliegProfielBestandsnaam(naam){let s=String(naam==null?'':naam).replace(/[\/\\:*?"<>|]/g,'-').replace(/\s+/g,' ').trim().replace(/^[.\s]+|[.\s]+$/g,'').slice(0,80);return (s||'vluchtinstelling')+'.json';}
function vliegProfielExportEén(naam){const alle=vliegProfielenLees();const pr=alle[naam];if(!pr)return;vliegProfielExportBestandsnaam=vliegProfielBestandsnaam(naam);const d=vliegProfielExportDlgZorg();const v=document.getElementById('vliegProfielExportVeld');if(v)v.value=JSON.stringify({app:'conferentiewoning-vluchtinstellingen',versie:1,profielen:{[naam]:pr}},null,2);const _u2=document.getElementById('vliegProfielExportUitleg');if(_u2)_u2.textContent='Export van één profiel: “'+naam+'”. Het bestand krijgt de naam '+vliegProfielExportBestandsnaam+'.';vliegProfielExportStatus('Export van “'+naam+'” — het bestand heet straks '+vliegProfielExportBestandsnaam+'.');d.style.display='block';if(v)v.focus();}
function vliegProfielExportTekst(){return JSON.stringify({app:'conferentiewoning-vluchtinstellingen',versie:1,profielen:vliegProfielenLees()},null,2);}
function vliegProfielExportDlgZorg(){let d=document.getElementById('vliegProfielExportDlg');if(d)return d;document.body.insertAdjacentHTML('beforeend','<div id="vliegProfielExportDlg" style="position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);z-index:135;display:none;background:#fff;border-radius:12px;padding:14px;box-shadow:0 4px 24px rgba(0,0,0,.4);width:340px;max-width:92vw;color:#111"><b>💾 Vluchtinstellingen exporteren / importeren</b><div id="vliegProfielExportUitleg" style="font-size:13px;margin:8px 0">Alle opgeslagen vluchtinstellingen in één keer. Bewaar de code of het bestand ergens (notitie, mail aan jezelf). Op een ander apparaat of in een andere browser plak je hem hier terug om alles weer te gebruiken.</div><textarea id="vliegProfielExportVeld" rows="5" placeholder="Hier staat de exportcode — of plak hier een bewaarde code om te importeren" style="width:100%;padding:6px;font-size:12px"></textarea><div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px"><button id="vliegProfielExportKopieBtn">📋 Kopieer code</button><button id="vliegProfielExportDownloadBtn">💾 Download bestand</button><button id="vliegProfielExportBestandBtn">📂 Bestand kiezen…</button><button id="vliegProfielImportBtn">⬇ Importeer</button><button id="vliegProfielExportSluitBtn" class="sec">Sluiten</button></div><input type="file" id="vliegProfielExportBestand" accept=".json,application/json" style="display:none"><div id="vliegProfielExportStatus" style="font-size:12px;color:#555;margin-top:6px"></div></div>');return document.getElementById('vliegProfielExportDlg');}
function vliegProfielExportStatus(txt){const el=document.getElementById('vliegProfielExportStatus');if(el)el.textContent=txt;}
function vliegProfielExportOpen(vullen){vliegProfielExportBestandsnaam='conferentiewoning-vluchtinstellingen.json';if(vullen){const _alle=vliegProfielenLees();const _nm=Object.keys(_alle);if(_nm.length===1)vliegProfielExportBestandsnaam=vliegProfielBestandsnaam(_nm[0]);}const d=vliegProfielExportDlgZorg();const _u=document.getElementById('vliegProfielExportUitleg');if(_u){const _alle2=vliegProfielenLees();const _nm2=Object.keys(_alle2);if(vullen&&_nm2.length===1)_u.textContent='Export van één profiel: “'+_nm2[0]+'”. Het bestand krijgt de naam '+vliegProfielExportBestandsnaam+'.';else _u.textContent='Alle opgeslagen vluchtinstellingen in één keer. Bewaar de code of het bestand ergens (notitie, mail aan jezelf). Op een ander apparaat of in een andere browser plak je hem hier terug om alles weer te gebruiken.';}const v=document.getElementById('vliegProfielExportVeld');if(v)v.value=vullen?vliegProfielExportTekst():'';vliegProfielExportStatus(vullen?'Kopieer de code of download het bestand.':'Plak een bewaarde code, of kies een eerder gedownload bestand.');d.style.display='block';if(v)v.focus();}
function vliegProfielExportSluit(){const d=document.getElementById('vliegProfielExportDlg');if(d)d.style.display='none';}
function vliegProfielExportKopie(){const v=document.getElementById('vliegProfielExportVeld');if(!v||!v.value){vliegProfielExportStatus('Er staat geen code om te kopiëren — druk eerst op Exporteer.');return;}if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(v.value).then(function(){vliegProfielExportStatus('Code gekopieerd.');}).catch(function(){v.select();document.execCommand('copy');vliegProfielExportStatus('Code gekopieerd.');});}else{v.select();document.execCommand('copy');vliegProfielExportStatus('Code gekopieerd.');}}
function vliegProfielExportDownload(){try{const _v=document.getElementById('vliegProfielExportVeld');const _txt=(_v&&_v.value)?_v.value:vliegProfielExportTekst();try{const _d=JSON.parse(_txt);const _nm=_d&&_d.profielen?Object.keys(_d.profielen):[];if(_nm.length===1)vliegProfielExportBestandsnaam=vliegProfielBestandsnaam(_nm[0]);}catch(e){}const blob=new Blob([_txt],{type:'application/json'});const url=URL.createObjectURL(blob);const a=document.createElement('a');a.href=url;a.download=vliegProfielExportBestandsnaam;document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(url);},2000);vliegProfielExportStatus('Bestand gedownload: '+vliegProfielExportBestandsnaam);}catch(e){vliegProfielExportStatus('Downloaden lukte niet — kopieer de code.');}}
function vliegProfielImporteer(){const v=document.getElementById('vliegProfielExportVeld');const txt=v?v.value.trim():'';if(!txt){vliegProfielExportStatus('Plak eerst een bewaarde code, of kies een bestand.');return;}let data;try{data=JSON.parse(txt);}catch(e){vliegProfielExportStatus('Dit is geen geldige code — controleer of je alles hebt gekopieerd.');return;}let nieuw=null;if(data&&data.profielen&&typeof data.profielen==='object')nieuw=data.profielen;else if(data&&typeof data==='object'&&!Array.isArray(data))nieuw=data;if(!nieuw){vliegProfielExportStatus('Geen vluchtinstellingen gevonden in deze code.');return;}const alle=vliegProfielenLees();let n=0,ov=0;const toegevoegd=[];Object.keys(nieuw).forEach(function(k){const pr=nieuw[k];if(!pr||typeof pr!=='object'||(!pr.formaat&&!pr.punten))return;if(alle[k])ov++;alle[k]=pr;toegevoegd.push(k);n++;});if(!n){vliegProfielExportStatus('Geen geldige vluchtinstellingen gevonden in deze code.');return;}vliegProfielenSchrijf(alle);vliegProfielenLijst();if(toegevoegd.length===1){vliegProfielGebruiken(toegevoegd[0]);vliegProfielStatus('Geïmporteerd en meteen geladen: “'+toegevoegd[0]+'”.');vliegProfielExportStatus('Geïmporteerd en meteen geladen: “'+toegevoegd[0]+'”. Je ziet de instellingen nu in het formulier en in het Logo-venster.');}else{vliegProfielStatus('Geïmporteerd: '+n+' profiel(en)'+(ov?' ('+ov+' bijgewerkt)':'')+'.');vliegProfielExportStatus('Geïmporteerd: '+n+' profiel(en)'+(ov?' ('+ov+' bijgewerkt)':'')+'. Sluit dit venster en klik op ▶ Gebruik bij het profiel dat je wilt.');}}
document.addEventListener('click',function(e){try{const t=e.target;if(!t||!t.id)return;if(t.id==='vliegProfielExportBtn'){vliegProfielExportOpen(true);}else if(t.id==='vliegProfielImportOpenBtn'){vliegProfielExportOpen(false);}else if(t.id==='vliegProfielExportSluitBtn'){vliegProfielExportSluit();}else if(t.id==='vliegProfielExportKopieBtn'){vliegProfielExportKopie();}else if(t.id==='vliegProfielExportDownloadBtn'){vliegProfielExportDownload();}else if(t.id==='vliegProfielExportBestandBtn'){const f=document.getElementById('vliegProfielExportBestand');if(f)f.click();}else if(t.id==='vliegProfielImportBtn'){vliegProfielImporteer();}}catch(err){}});
document.addEventListener('change',function(e){try{const t=e.target;if(t&&t.id==='vliegProfielExportBestand'&&t.files&&t.files[0]){const r=new FileReader();r.onload=function(){const v=document.getElementById('vliegProfielExportVeld');if(v)v.value=String(r.result||'');vliegProfielExportStatus('Bestand geladen — druk op Importeer.');};r.readAsText(t.files[0]);t.value='';}}catch(err){}});

function vliegOpslaan(){const punten=editPunten.map(p=>[+p[0],+p[1],+p[2]||0,+p[3]||1,+p[4]||0,+(p[5]||0),+(p[6]!==undefined?p[6]:50),(typeof p[7]==='number'&&!isNaN(p[7])?Math.round(p[7]):null)]);const rust=(editRustpunten||[]).map(r=>[+r[0]||0,+r[1]||0,Math.max(0,+r[2]||0),(r[3]===1?1:(r[3]===-1?-1:0)),(typeof r[4]==='number'?r[4]:null),(typeof r[5]==='number'?r[5]:null),(typeof r[6]==='number'?r[6]:null),(typeof r[7]==='number'?r[7]:null),(typeof r[8]==='number'?r[8]:null),(typeof r[9]==='number'?r[9]:null)]);localStorage.setItem(VLUCHT_KEY,JSON.stringify({delen:punten,rustpunten:rust}));omSnapOpslaan();vliegAutoSaveToon();}
let vliegToastTimer=null;
function vliegToonOpgeslagen(idxPunt){let el=document.getElementById('vliegOpgeslagen');if(!el){document.body.insertAdjacentHTML('beforeend','<div id="vliegOpgeslagen" style="position:fixed;left:50%;transform:translateX(-50%);bottom:120px;z-index:14;display:none;gap:10px;align-items:center;background:#1e3a2a;color:#fff;border:1px solid #e8a33d;border-radius:999px;padding:8px 12px;box-shadow:0 2px 12px #0005;font-size:13px"><span id="vliegOpgeslagenTekst">\u2713 Opgeslagen</span><button id="vliegOpgeslagenTest" style="background:#e8a33d;color:#1e3a2a;border:0;padding:7px 12px;border-radius:999px;font-weight:700;cursor:pointer">\u25b6 Testvlucht</button><button id="vliegOpgeslagenX" style="background:none;border:none;color:#fff;font-size:16px;cursor:pointer;line-height:1">\u00d7</button></div>');const t=document.getElementById('vliegOpgeslagenTest');if(t)t.addEventListener('click',()=>{try{vliegOpslaan();}catch(e){}const vb=document.getElementById('vliegBeheer');if(vb)vb.style.display='none';const mn=document.getElementById('vliegMini');if(mn)mn.style.display='none';const e2=document.getElementById('vliegOpgeslagen');if(e2)e2.style.display='none';setMenuActief('mVlieg');startVlucht();});const x=document.getElementById('vliegOpgeslagenX');if(x)x.addEventListener('click',()=>{const e2=document.getElementById('vliegOpgeslagen');if(e2)e2.style.display='none';});el=document.getElementById('vliegOpgeslagen');}const txt=document.getElementById('vliegOpgeslagenTekst');if(txt)txt.textContent='\u2713 Punt '+(idxPunt+1)+' opgeslagen';el.style.display='flex';if(vliegToastTimer)clearTimeout(vliegToastTimer);vliegToastTimer=setTimeout(()=>{const e2=document.getElementById('vliegOpgeslagen');if(e2)e2.style.display='none';},6000);}

function vliegZorgEdit(){const rt=vluchtRoute();editPunten=rt.punten.map(p=>p.slice());editRustpunten=(rt.rustpunten||[]).map(r=>[+r[0]||0,+r[1]||0,Math.max(0,+r[2]||0),(r[3]===1?1:(r[3]===-1?-1:0)),(typeof r[4]==='number'?r[4]:null),(typeof r[5]==='number'?r[5]:null)]);}
function vliegSelecteerEnBewerk(i){vliegZorgEdit();vliegSel=i;updateVliegMarkeringen();const t=document.getElementById('vliegActieTitel');if(t)t.textContent=vliegPuntLabel(i);const a=document.getElementById('vliegActie');if(a)a.style.display='flex';vliegBewerk(i);}
function vliegBewerk(i){if(i===null||i===undefined)return;const _vb=document.getElementById('vliegBeheer');if(!_vb||_vb.style.display!=='flex')vliegBeheerSnapshotMaak();vliegSel=i;vliegMini=false;const mn=document.getElementById('vliegMini');if(mn)mn.style.display='none';document.getElementById('vliegBeheer').style.display='flex';renderVliegLijst();const k=document.querySelector('[data-vliegkaart="'+i+'"]');if(k)k.scrollIntoView({block:'center'});}
function vliegPuntVerwijder(i){
  if(i===null||i===undefined)return;
  const d=Math.floor(i/2)*2;const dn=d/2+1;
  if(!confirm('Deel '+dn+' verwijderen?'))return;
  vliegZorgEdit();
  editPunten.splice(d,2);
  if(vliegSel!==null){if(vliegSel===d||vliegSel===d+1)vliegSel=null;else if(vliegSel>d+1)vliegSel-=2;}
  const a=document.getElementById('vliegActie');if(a)a.style.display='none';
  renderVliegLijst();vliegOpslaan();vliegAutoSaveToon();
}
function vliegInvoegStart(vooraf){vliegZorgEdit();vliegInvoeg=true;vliegInvoegVooraf=vooraf||null;const h=document.getElementById('vliegInvoegHint');if(h)h.style.display='flex';const a=document.getElementById('vliegActie');if(a)a.style.display='none';}
function vliegInvoegStop(){vliegInvoeg=false;vliegInvoegVooraf=null;vliegPlaats=null;const h=document.getElementById('vliegInvoegHint');if(h)h.style.display='none';const t=document.getElementById('vliegTussen');if(t)t.style.display='none';}
function vliegPlaatsTussen(){
  if(!vliegPlaats)return;
  if(vliegInvoegVooraf&&typeof vliegInvoegVooraf.naDeel==='number'){vliegInvoegBevestig();return;}
  vliegZorgEdit();
  const s1=document.getElementById('vliegTussenVoor'),s2=document.getElementById('vliegTussenNa');
  if(!s1||!s2||editPunten.length<2){vliegInvoegBevestig();return;}
  let o='';for(let i=0;i<editPunten.length;i++){o+='<option value="'+i+'">'+vliegPuntLabel(i)+'</option>';}
  s1.innerHTML=o;s2.innerHTML=o;
  const d=vliegDichtsteSegment(vliegPlaats[0],vliegPlaats[1]);
  if(d>=0){s1.value=String(d);s2.value=String(Math.min(d+1,editPunten.length-1));}else{s1.value='0';s2.value='1';}
  s1.onchange=()=>{s2.value=String(Math.min(+s1.value+1,editPunten.length-1));};
  s2.onchange=()=>{s1.value=String(Math.max(0,+s2.value-1));};
  const h=document.getElementById('vliegInvoegHint');if(h)h.style.display='none';
  const t=document.getElementById('vliegTussen');if(t)t.style.display='block';
}
function vliegTussenBevestig(){
  const s1=document.getElementById('vliegTussenVoor');const voor=s1?+s1.value:0;
  vliegInvoegVooraf={naDeel:Math.floor(voor/2)*2};
  vliegInvoegBevestig();
}
function vliegInvoegBevestig(){
  if(!vliegPlaats)return;
  vliegZorgEdit();
  const n=editPunten.length;
  let naDeel=0;
  if(vliegInvoegVooraf&&typeof vliegInvoegVooraf.naDeel==='number'){naDeel=vliegInvoegVooraf.naDeel;}
  else if(vliegSel!==null&&vliegSel!==undefined){naDeel=Math.floor(vliegSel/2)*2;}
  else if(n>1){
    let best=1e9;
    for(let d=0;d<n;d+=2){
      const a=editPunten[d],b=editPunten[d+1];if(!b)continue;
      const dx=b[0]-a[0],dz=b[1]-a[1];const L2=dx*dx+dz*dz;
      let f=L2>0?((vliegPlaats[0]-a[0])*dx+(vliegPlaats[1]-a[1])*dz)/L2:0;f=Math.max(0,Math.min(1,f));
      const dist=Math.hypot(vliegPlaats[0]-(a[0]+dx*f),vliegPlaats[1]-(a[1]+dz*f));
      if(dist<best){best=dist;naDeel=d;}
    }
  }
  if(n>1)naDeel=Math.max(0,Math.min(naDeel,n-2));
  const bron=(naDeel<n)?editPunten[naDeel]:(n?editPunten[n-1]:null);
  const niv=bron?bron[2]:0,snel=bron?bron[3]:2,hoek=bron?(bron[4]||0):0,hoekH=bron?(bron[5]||0):0;
  const p1=[vliegPlaats[0],vliegPlaats[1],niv,snel,hoek,hoekH,50];
  const p2=[vliegPlaats[0],vliegPlaats[1],niv,snel,hoek,hoekH,50];
  if(bron&&typeof bron[7]==='number'&&!isNaN(bron[7])){p1[7]=bron[7];p2[7]=bron[7];}
  editPunten.splice(naDeel+2,0,p1,p2);
  vliegSel=naDeel+2;
  vliegInvoegStop();
  renderVliegLijst();vliegOpslaan();vliegAutoSaveToon();
  const k=document.querySelector('[data-vliegkaart="'+(naDeel+2)+'"]');if(k)k.scrollIntoView({block:'center'});
}
function vliegRay(e){const r=renderer.domElement.getBoundingClientRect();const mx=((e.clientX-r.left)/r.width)*2-1,my=-((e.clientY-r.top)/r.height)*2+1;vliegRaycaster.setFromCamera({x:mx,y:my},camera);return vliegRaycaster.ray;}
function vliegJoyToggle(){vliegJoyAan=!vliegJoyAan;const j=document.getElementById('joy');if(j){j.style.display=vliegJoyAan?'block':'none';j.classList.toggle('vliegJoyForce',vliegJoyAan);}const b1=document.getElementById('vliegJoyBtn');if(b1)b1.textContent=vliegJoyAan?'🕹 Joystick aan':'🕹 Joystick';const b2=document.getElementById('vliegMiniJoy');if(b2)b2.textContent=vliegJoyAan?'🕹 Joystick aan':'🕹 Joystick';}
function vliegJoyZet(e){const j=document.getElementById('joy');if(!j)return;const r=j.getBoundingClientRect();let dx=(e.clientX-(r.left+60))/50,dy=(e.clientY-(r.top+60))/50;const l=Math.hypot(dx,dy);if(l>1){dx/=l;dy/=l;}joyDX=dx;joyDY=dy;joyAct=true;const k=document.getElementById('knob');if(k){k.style.left=(40+dx*30)+'px';k.style.top=(40+dy*30)+'px';}}
window.addEventListener('pointerdown',e=>{if(e.target!==renderer.domElement)return;const ray=vliegRay(e);if(vliegRustKlik){const pt=new THREE.Vector3();if(ray.intersectPlane(vliegPlak,pt)){vliegRustPlaats=[Math.round(pt.x*100)/100,Math.round(pt.z*100)/100];const h=document.getElementById('vliegRustHint');if(h)h.style.display='none';vliegRustTussenVul();const t=document.getElementById('vliegRustTussen');if(t)t.style.display='block';}e.stopPropagation();e.preventDefault();vliegTouchBlok=true;return;}if(vliegInvoeg){const pt=new THREE.Vector3();if(ray.intersectPlane(vliegPlak,pt)){vliegZorgEdit();if(!editPunten.length){const nx=Math.round(pt.x*100)/100,nz=Math.round(pt.z*100)/100;editPunten.push([nx,nz,0,2,0,0,50],[nx,nz,0,2,0,0,50]);vliegInvoegStop();renderVliegLijst();vliegOpslaan();vliegAutoSaveToon();}else{vliegPlaats=[Math.round(pt.x*100)/100,Math.round(pt.z*100)/100];vliegPlaatsTussen();}}e.stopPropagation();e.preventDefault();vliegTouchBlok=true;return;}const hits=vliegRaycaster.intersectObjects(vliegMarkSprites,false).filter(h=>h.object.position.distanceTo(camera.position)>0.5);if(hits.length){const i=hits[0].object.userData.vliegIdx;vliegZorgEdit();const p=editPunten[i];if(vogelTopView){vliegSleepPlak.set(new THREE.Vector3(0,1,0),0);}else{const _dir=new THREE.Vector3();try{camera.getWorldDirection(_dir);}catch(e){_dir.set(0,0,-1);}if(_dir.lengthSq()<0.001)_dir.set(0,0,-1);_dir.normalize();vliegSleepPlak.setFromNormalAndCoplanarPoint(_dir,new THREE.Vector3(p[0],niveauY(p[2]),p[1]));}const _gp=new THREE.Vector3();let _dx=0,_dz=0;if(vliegRay(e).intersectPlane(vliegSleepPlak,_gp)){_dx=p[0]-_gp.x;_dz=p[1]-_gp.z;}vliegDrag={i:i,sx:e.clientX,sy:e.clientY,bewogen:false,dx:_dx,dz:_dz};e.stopPropagation();e.preventDefault();vliegTouchBlok=true;}else{const rhits=vliegRaycaster.intersectObjects(vliegRustSprites||[],false).filter(h=>h.object.position.distanceTo(camera.position)>0.5);if(rhits.length){const ri=rhits[0].object.userData.rustIdx;vliegZorgEdit();const r=editRustpunten[ri];if(vogelTopView){vliegSleepPlak.set(new THREE.Vector3(0,1,0),0);}else{const _dir=new THREE.Vector3();try{camera.getWorldDirection(_dir);}catch(e){_dir.set(0,0,-1);}if(_dir.lengthSq()<0.001)_dir.set(0,0,-1);_dir.normalize();vliegSleepPlak.setFromNormalAndCoplanarPoint(_dir,new THREE.Vector3(r[0],niveauY(0),r[1]));}const _gp=new THREE.Vector3();let _dx=0,_dz=0;if(vliegRay(e).intersectPlane(vliegSleepPlak,_gp)){_dx=r[0]-_gp.x;_dz=r[1]-_gp.z;}vliegRustDrag={ri:ri,sx:e.clientX,sy:e.clientY,bewogen:false,dx:_dx,dz:_dz};e.stopPropagation();e.preventDefault();vliegTouchBlok=true;}else if(vogelTopView){vliegPan={x:e.clientX,y:e.clientY};e.stopPropagation();e.preventDefault();vliegTouchBlok=true;}}},true);
function vliegSleepLijnBij(i,x,z){try{if(!vliegMarkGroep)return;const _inv=vliegRouteInvoeg(editPunten,editRustpunten||[]);const ii=_inv.kaart.get(i);if(ii===undefined)return;for(const o of vliegMarkGroep.children){if(o.isLine){const a=o.geometry.attributes.position;if(a&&ii<a.count){a.setXYZ(ii,x,niveauY(editPunten[i][2]),z);a.needsUpdate=true;}}}}catch(e){}}
function vliegRustLijnBij(ri,x,z){try{if(!vliegMarkGroep)return;const _inv=vliegRouteInvoeg(editPunten,editRustpunten||[]);const ii=_inv.rustKaart.get(ri);if(ii===undefined)return;const y=niveauY(_inv.punten[ii][2]||0);for(const o of vliegMarkGroep.children){if(o.isLine){const a=o.geometry.attributes.position;if(a&&ii+1<a.count){a.setXYZ(ii,x,y,z);a.setXYZ(ii+1,x,y,z);a.needsUpdate=true;}}}}catch(e){}}
window.addEventListener('pointermove',e=>{if(vliegRustDrag){const ray=vliegRay(e);const pt=new THREE.Vector3();if(ray.intersectPlane(vliegSleepPlak,pt)){const sp=vliegRustSprites[vliegRustDrag.ri];if(sp){sp.position.set(pt.x+(vliegRustDrag.dx||0),sp.position.y,pt.z+(vliegRustDrag.dz||0));const ri=vliegRustDrag.ri;if(editRustpunten[ri]){editRustpunten[ri][0]=Math.round(sp.position.x*100)/100;editRustpunten[ri][1]=Math.round(sp.position.z*100)/100;const ix=document.querySelector('input[data-rust="x"][data-ri="'+ri+'"]');if(ix)ix.value=editRustpunten[ri][0];const iz=document.querySelector('input[data-rust="z"][data-ri="'+ri+'"]');if(iz)iz.value=editRustpunten[ri][1];vliegRustLijnBij(ri,editRustpunten[ri][0],editRustpunten[ri][1]);}}}if(Math.hypot(e.clientX-vliegRustDrag.sx,e.clientY-vliegRustDrag.sy)>6)vliegRustDrag.bewogen=true;e.stopPropagation();e.preventDefault();return;}if(!vliegDrag)return;const ray=vliegRay(e);const pt=new THREE.Vector3();if(ray.intersectPlane(vliegSleepPlak,pt)){const sp=vliegMarkSprites[vliegDrag.i];if(sp){sp.position.set(pt.x+(vliegDrag.dx||0),sp.position.y,pt.z+(vliegDrag.dz||0));const ii=vliegDrag.i;if(editPunten[ii]){editPunten[ii][0]=Math.round(sp.position.x*100)/100;editPunten[ii][1]=Math.round(sp.position.z*100)/100;const ix=document.querySelector('input[data-vlieg="x"][data-i="'+ii+'"]');if(ix)ix.value=editPunten[ii][0];const iz=document.querySelector('input[data-vlieg="z"][data-i="'+ii+'"]');if(iz)iz.value=editPunten[ii][1];vliegSleepLijnBij(ii,sp.position.x,sp.position.z);}}if(Math.hypot(e.clientX-vliegDrag.sx,e.clientY-vliegDrag.sy)>6)vliegDrag.bewogen=true;}e.stopPropagation();e.preventDefault();},true);
window.addEventListener('pointerup',e=>{if(vliegRustDrag){const d=vliegRustDrag;vliegRustDrag=null;e.stopPropagation();if(!d.bewogen){vliegRustSelecteer(d.ri);}else{try{vliegOpslaan();}catch(err){}vliegRustRender();}return;}if(!vliegDrag)return;const d=vliegDrag;vliegDrag=null;e.stopPropagation();if(!d.bewogen){vliegSelecteerEnBewerk(d.i);}else{const sp=vliegMarkSprites[d.i];if(sp&&editPunten[d.i]){editPunten[d.i][0]=Math.round(sp.position.x*100)/100;editPunten[d.i][1]=Math.round(sp.position.z*100)/100;}try{vliegOpslaan();}catch(e){}renderVliegLijst();vliegToonOpgeslagen(d.i);}},true);
window.addEventListener('pointermove',e=>{if(!vliegPan)return;const a=new THREE.Vector3(),b=new THREE.Vector3();if(vliegRay({clientX:vliegPan.x,clientY:vliegPan.y}).intersectPlane(vliegPlak,a)&&vliegRay(e).intersectPlane(vliegPlak,b)){pos.x+=a.x-b.x;pos.z+=a.z-b.z;}vliegPan.x=e.clientX;vliegPan.y=e.clientY;e.stopPropagation();e.preventDefault();},true);
window.addEventListener('pointerup',()=>{vliegPan=null;},true);
window.addEventListener('touchstart',e=>{if(vliegTouchBlok){e.stopPropagation();e.preventDefault();vliegTouchBlok=false;}else if(vliegDrag){e.stopPropagation();e.preventDefault();}},true);
window.addEventListener('touchmove',e=>{if(vliegDrag){e.stopPropagation();e.preventDefault();}},true);
const _joyEl=document.getElementById('joy');
if(_joyEl){_joyEl.addEventListener('pointerdown',e=>{if(e.pointerType!=='mouse')return;vliegJoyMuise=true;vliegJoyZet(e);e.preventDefault();});}
window.addEventListener('pointermove',e=>{if(!vliegJoyMuise)return;vliegJoyZet(e);});
window.addEventListener('pointerup',()=>{if(!vliegJoyMuise)return;vliegJoyMuise=false;joyAct=false;joyDX=joyDY=0;const k=document.getElementById('knob');if(k){k.style.left='40px';k.style.top='40px';}});
if(!document.getElementById('vliegJoyCss')){const st=document.createElement('style');st.id='vliegJoyCss';st.textContent='body.controls-hidden #joy.vliegJoyForce{opacity:1!important;pointer-events:auto!important}';document.head.appendChild(st);}
vliegMaakUI();updateVliegMarkeringen();vliegSchaalLus();
setTimeout(()=>{vliegZetInfoBollen(vliegBollenAan);},800);
})();
