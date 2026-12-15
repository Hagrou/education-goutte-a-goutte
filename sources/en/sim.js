const Sim=(function(){
"use strict";
const GW=44, GH=30, N=GW*GH, DT=1/6, GMAX=600, DAQ=15, KG=0.8, NSUB=4, NRIV=0.04, GRIV=0.88*GMAX, DX=250, QK=DX*DX/1000/600, FLOOD=150;
// inf : infiltration max (mm/h) · cap : réserve du sol (mm) · n : rugosité de Manning · kc : transpiration · cost : crédits par case
const C=[
 {name:"Forest",inf:40,cap:200,n:0.40,kc:1.0,cost:3,col:[72,122,86],txt:"Humus and roots act like a sponge: rain soaks in fast and the leaf litter slows runoff. In return, trees draw a lot of water from the soil to transpire."},
 {name:"Grassland",inf:25,cap:150,n:0.15,kc:0.8,cost:1,col:[150,178,104],txt:"Soil covered all year round: good infiltration, flow slowed by the grass, moderate transpiration."},
 {name:"Crops",inf:12,cap:130,n:0.08,kc:0.9,cost:1,col:[214,190,110],txt:"Tilled, often compacted soil: it absorbs more slowly and water runs between the rows. Crops suffer as soon as soil moisture drops below a quarter."},
 {name:"Bare soil",inf:4,cap:100,n:0.04,kc:0.3,cost:0,col:[186,150,112],txt:"Raindrops seal the surface into a crust: very little infiltration, fast runoff."},
 {name:"Town",inf:1,cap:30,n:0.015,kc:0.1,cost:0,col:[170,168,172],txt:"Impervious surfaces: almost all the rain runs off, and fast. The flood comes sooner and higher, and the groundwater is no longer recharged."},
 {name:"Wetland",inf:15,cap:250,n:0.50,kc:1.1,cost:3,col:[96,146,132],txt:"Dense vegetation that spreads and holds water. It stores the flood and releases it slowly, at the cost of heavy evaporation."}
];
// qualité : SRC = charge du ruissellement produit par chaque occupation (indice, en mg/L) · TRAP = part retenue à chaque pas par la végétation
const SRC=[2,5,100,60,40,0], TRAP=[0.03,0.03,0,0,0,0.08], SEUIL=50, ATH=30, SEAK=0.3, REC=0.5;   // REC : part de l'évaporation des terres qui retombe sur place, le reste part avec le vent
const COST_RES=20;
const COST_UP=5, COST_DOWN=4, COST_PUMP=10, COST_SLOW=2, COST_UNFAST=1;
// fr : 0 rien · 1 frein (haies, méandres) · 2 accélérateur (fossés, lit rectifié)
function nOf(i){const riv=dist[i]===0,b=riv?NRIV:C[cov[i]].n;return fr[i]===1?(riv?0.12:Math.max(b,0.35)):fr[i]===2?(riv?0.02:Math.min(b,0.03)):b}
const h=new Float32Array(N), W=new Float32Array(N), S=new Float32Array(N), G=new Float32Array(N),
      dW=new Float32Array(N), dG=new Float32Array(N), cropFl=new Float32Array(N), cropDry=new Float32Array(N), L=new Float32Array(N), dL=new Float32Array(N), V=new Float32Array(N),
      cov=new Uint8Array(N), sea=new Uint8Array(N), pump=new Uint8Array(N), fr=new Uint8Array(N), rough=new Float32Array(N), dist=new Float32Array(N), side=new Int8Array(N);
let pumps=[], oris=[];
// réserve (retenue de substitution) : bassin bâché, isolé du sol, rempli en hiver en pompant la nappe, vidé en été pour irriguer
// sol vivant (couverts, matière organique) sur les cultures : +8 mm/h d'infiltration, +20 mm de réserve ; haie voisine : -10 % d'évaporation du champ
const soilv=new Uint8Array(N), windF=new Float32Array(N).fill(1); let windDirty=true;
const capOf=i=>C[cov[i]].cap+(soilv[i]&&cov[i]===2?20:0), infOf=i=>C[cov[i]].inf+(soilv[i]&&cov[i]===2?8:0);
function updWind(){for(let i=0;i<N;i++)windF[i]=cov[i]===2&&hedgeNb(i)>0?0.9:1;windDirty=false}
function setSoil(i,on){soilv[i]=on?1:0}
const res=new Uint8Array(N); let resTiles=[], resServe=[], resSrc=[];
const RES_D=5000, RES_FILL=2, RES_R=6, RES_SEUIL=0.5, CN=20;   // 5 m d'eau par case pleine · remplissage max 2 mm/pas et par case · rayon d'irrigation 6 cases · seuil de nappe 45 % · nappe à 20 mg/L (indice)
function rebuildRes(){resTiles=[];resServe=[];resSrc=[];const src=new Uint8Array(N),srv=new Uint8Array(N);
  for(let i=0;i<N;i++)if(res[i])resTiles.push(i);
  for(const i of resTiles){const x=i%GW,y=i/GW|0;
    for(let dy=-RES_R;dy<=RES_R;dy++)for(let dx=-RES_R;dx<=RES_R;dx++){const xx=x+dx,yy=y+dy;if(xx<0||yy<0||xx>=GW||yy>=GH-2)continue;const j=yy*GW+xx;
      if(Math.abs(dx)<=1&&Math.abs(dy)<=1&&!sea[j])src[j]=1;if(!res[j])srv[j]=1}}
  for(let i=0;i<N;i++){if(src[i])resSrc.push(i);if(srv[i])resServe.push(i)}}
function setRes(i,on){res[i]=on?1:0;rebuildRes()}
const inWin=(ws,t)=>{for(const w of ws)if(t>=w[0]*144&&t<w[1]*144)return true;return false};
const fillWins=sc=>sc.fill||[[0,sc.fillUntil||0]], lowWins=sc=>sc.low||[[sc.lowFrom,1e9]];
function gAvg(){let g=0;for(let i=0;i<N;i++)if(!sea[i])g+=G[i];return g/st.nLand/GMAX}
const QORI=30*600/(DX*DX/1000);   // pertuis d'un barrage écrêteur : 30 m³/s quand la retenue est pleine
const st={t:0,rain:{left:0,int:0},etpDay:3,meteo:"temp",script:null,nLand:1,axis:[],noise:null,
  A:20,loop:false,cumSea:0,cap:0,cumP:0,cumE:0,cumQ:0,qAcc:0,qNow:0,lastPeak:0,prevPeak:0,hist:[],m:null};
function resetMetrics(){st.m={lowW:[],fillSteps:0,fillOk:0,gEnd:0,algae:0,qWin:0,nWin:0,resIn:0,resEvap:0,resOut:0,resRain:0,resCmax:CN,rechW:0,Gfill:null,infl:0,polOut:0,cMax:0,cHours:0,cNow:0,rains:0,rain:0,peakT:0,peak:0,minQ:1e9,floodMax:0,floodH:0,stress:0,evapOpen:0,pumpG:0,pumpW:0,floodNow:0,dryNow:0}}
resetMetrics();
function rng(seed){let s=seed>>>0;return()=>{s=(s+0x6D2B79F5)>>>0;let r=Math.imul(s^s>>>15,1|s);r=(r+Math.imul(r^r>>>7,61|r))^r;return((r^r>>>14)>>>0)/4294967296}}
function each(fn){for(let y=0;y<GH-2;y++)for(let x=0;x<GW;x++)fn(y*GW+x,x,y,dist[y*GW+x])}
function inTown(x,y){const i=y*GW+x;return y>=GH-13&&y<=GH-8&&side[i]>0&&dist[i]>=1&&dist[i]<=4}

function generate(seed,setup){
  const R=rng(seed);
  const mk=(sz)=>{const w=Math.ceil(GW/sz)+2,hh=Math.ceil(GH/sz)+2,a=[];for(let i=0;i<w*hh;i++)a.push(R());
    return(x,y)=>{const fx=x/sz,fy=y/sz,x0=fx|0,y0=fy|0;let u=fx-x0,v=fy-y0;u=u*u*(3-2*u);v=v*v*(3-2*v);
      const g=(i,j)=>a[j*w+i];return g(x0,y0)*(1-u)*(1-v)+g(x0+1,y0)*u*(1-v)+g(x0,y0+1)*(1-u)*v+g(x0+1,y0+1)*u*v}};
  const n1=mk(9),n2=mk(4),n3=mk(6),ph=R()*6,amp=3+R()*2;
  st.noise=n3; st.axis=[]; for(let y=0;y<GH;y++)st.axis.push(Math.round(GW/2+Math.sin(y*0.18+ph)*amp));
  st.nLand=0; st.cap=(GH-13)*GW+st.axis[GH-13];
  for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){const i=y*GW+x; pump[i]=0; fr[i]=0;
    if(y>=GH-2){sea[i]=1;h[i]=-1;cov[i]=0;continue}
    sea[i]=0;st.nLand++;oris=[];
    // lit de la rivière : un chemin continu de case en case, au creux d'un fond de vallée en V très ouvert
    const a0=st.axis[y],a1=st.axis[Math.min(y+1,GH-3)],lo=Math.min(a0,a1),hi=Math.max(a0,a1);
    const d=x<lo?lo-x:x>hi?x-hi:0; dist[i]=d; side[i]=x<lo?-1:x>hi?1:0;
    const cs=d<=3?0.5*d:1.5+Math.pow((d-3)/GW,1.2)*100, nz=Math.min(1,Math.max(0,d-4)/6);
    let z=1+(GH-3-y)/(GH-3)*14+cs+((n1(x,y)-.5)*12+(n2(x,y)-.5)*3)*nz;
    h[i]=Math.max(0.5,z);
  }
  pumps=[]; res.fill(0); soilv.fill(0); rebuildRes();
  // comblement des cuvettes pour que les rivières atteignent la mer
  const F=new Float32Array(N);for(let i=0;i<N;i++)F[i]=sea[i]?h[i]:1e9;
  for(let ch=true,it=0;ch&&it<400;it++){ch=false;
    for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){const i=y*GW+x;if(sea[i]||F[i]<=h[i])continue;
      const nb=[x>0?i-1:-1,x<GW-1?i+1:-1,y>0?i-GW:-1,y<GH-1?i+GW:-1];
      for(const j of nb){if(j<0)continue;const v=F[j]+0.03;
        if(h[i]>=v){F[i]=h[i];ch=true;break}
        if(F[i]>v){F[i]=v;ch=true}}}}
  for(let i=0;i<N;i++)if(!sea[i])h[i]=F[i];
  each((i,x,y,d)=>{const z=h[i],m=n3(x,y);
    let c=z>36?0:z>16?(m>.6?0:m>.3?1:2):(m>.7?1:2);
    if(z>12&&z<26&&m<.22)c=3;
    if(d<1)c=1;
    if(inTown(x,y))c=4;
    cov[i]=c});
  if(setup)setup(api);
  each(i=>{S[i]=C[cov[i]].cap*0.55;G[i]=GMAX*0.6;W[i]=0});
  const e=st.etpDay,m=st.meteo,sc=st.script;st.etpDay=0;st.meteo="none";st.script=null;
  st.t=1;st.rain={left:288,int:2};for(let k=0;k<3000;k++)step();
  st.etpDay=e;st.meteo=m;st.script=sc;
  L.fill(0); resetRun();
}
function resetRun(){st.res={V:0,M:0,age:0};st.A=20;st.cumSea=0;st.t=0;st.rain={left:0,int:0};st.cumP=st.cumE=st.cumQ=0;st.qAcc=0;st.qNow=0;st.lastPeak=st.prevPeak=0;st.hist=[];cropFl.fill(0);cropDry.fill(0);resetMetrics()}
function startRain(int,hours){ if(st.lastPeak>0)st.prevPeak=st.lastPeak; st.lastPeak=0; st.rain={left:Math.round(hours*6),int:int}; }
function setPump(i,on){pump[i]=on?1:0;pumps=[];for(let k=0;k<N;k++)if(pump[k])pumps.push(k)}
function snapshot(){return{W:W.slice(),S:S.slice(),G:G.slice(),L:L.slice()}}
function restore(s){W.set(s.W);S.set(s.S);G.set(s.G);L.set(s.L);windDirty=true;for(let i=0;i<N;i++){const c=capOf(i);if(S[i]>c)S[i]=c}}
const lst=[];

function step(){
  const sc=st.script, m=st.m; st.loop=sc?!!sc.loop:st.meteo==="cycle";
  if(sc){ for(const ev of sc.rain)if(ev[0]*6===st.t)startRain(ev[1],ev[2]);
    for(const ev of sc.etp)if(ev[0]*144<=st.t)st.etpDay=ev[1]; }
  else if(st.rain.left<=0&&st.meteo!=="none"){const r=Math.random(),mt=st.meteo;
    if(mt==="temp"&&r<1/500){const k=Math.random();k<.5?startRain(8,4):k<.85?startRain(3,24):startRain(40,2)}
    else if(mt==="sec"&&r<1/2600){Math.random()<.5?startRain(8,3):startRain(40,1.5)}
    else if(mt==="orage"&&r<1/420){Math.random()<.7?startRain(30+Math.random()*25,2):startRain(8,4)}}
  const rain=st.rain, rs=rain.left>0?rain.int*DT:0; if(rain.left>0)rain.left--;
  const etp=st.etpDay/144, wetF=rs>0?0.2:1; if(windDirty||st.t%144===0)updWind();
  let cE=0; const inF=sc?inWin(fillWins(sc),st.t):false;
  for(let i=0;i<N;i++){ if(sea[i])continue; if(res[i]){W[i]=0;L[i]=0;continue}
    const c=C[cov[i]],cap=capOf(i); let w=W[i]+rs, s=S[i]; rough[i]=nOf(i);
    const inf=Math.min(w,infOf(i)*DT*(1-0.8*s/cap),cap-s); let l=L[i];
    if(inf>0){l*=1-inf/w;w-=inf;s+=inf;m.infl+=inf}                                  // ce qui s'infiltre est filtré par le sol
    if(rs>inf)l+=SRC[cov[i]]*(rs-(inf>0?inf:0));                          // le ruissellement produit ici se charge
    if(l>0){const tr=(dist[i]>0?TRAP[cov[i]]:0)+(fr[i]===1?(dist[i]===0?0.02:0.04):0);L[i]=l*(1-tr)}else L[i]=0;
    const fc=cap*0.5;
    if(s>fc){ if(G[i]<GMAX){const p=Math.min((s-fc)*0.008,GMAX-G[i]);s-=p;G[i]+=p;if(inF)m.rechW+=p} }
    else if(G[i]>0.97*GMAX){const p=Math.min(0.05,fc-s);s+=p;G[i]-=p}   // remontée capillaire
    const e1=Math.min(w,etp); w-=e1; if(w>100)m.evapOpen+=e1;
    const e2=Math.min(s,etp*c.kc*windF[i]*Math.min(1,s/(0.4*cap))*wetF); s-=e2; cE+=e1+e2;
    W[i]=w;S[i]=s; }
  // la réserve : pluie directe, évaporation, remplissage d'hiver par la nappe, irrigation d'été
  if(resTiles.length){const R=st.res,nR=resTiles.length,cap=nR*RES_D,fill=sc?inWin(fillWins(sc),st.t):st.etpDay<=2;
    const v0=R.V; R.V+=rs*nR; m.resRain+=rs*nR;
    if(R.V>0){const e=Math.min(R.V,etp*1.1*nR);R.V-=e;cE+=e;m.resEvap+=e}
    if(fill&&R.V<cap&&resSrc.length){m.fillSteps++;
      if(gAvg()>RES_SEUIL){m.fillOk++;const per=Math.min(RES_FILL*nR,cap-R.V)/resSrc.length;let got=0;   // piézomètre de référence : la nappe moyenne doit dépasser le seuil
        for(const c of resSrc){const q=Math.min(per,Math.max(0,G[c]-0.15*GMAX));G[c]-=q;got+=q}R.V+=got;R.M+=got*CN;m.resIn+=got}}
    if(!fill&&R.V>0){const tgt=C[2].cap*0.48;let need=0;lst.length=0;
      for(const j of resServe)if(cov[j]===2&&S[j]<tgt){const nd=Math.min(tgt-S[j],0.2);need+=nd;lst.push(j,nd)}
      if(need>0){const take=Math.min(need,R.V),r=take/need,cc=R.M/R.V;R.V-=take;R.M-=take*cc;m.resOut+=take;for(let k=0;k<lst.length;k+=2)S[lst[k]]+=lst[k+1]*r}}
    // âge moyen de l'eau stockée : l'eau neuve rajeunit le stock, le temps le vieillit
    if(R.V>1){const nw=Math.max(0,R.V-v0);R.age=(R.age*Math.max(0,R.V-nw))/R.V+DT/24;const cc=R.M/R.V;if(cc>m.resCmax)m.resCmax=cc;
      if(st.etpDay>=5&&R.age>20)m.algae+=DT/24}else R.age=0}
  st.cumE+=cE; st.cumP+=rs*st.nLand;
  // boucle fermée : l'atmosphère se charge de l'évaporation de la mer et des terres, et se vide en pluie
  if(st.loop){const es=st.etpDay*SEAK/144; st.A+=es+REC*cE/st.nLand; st.cumSea+=es;
    if(rain.left<=0&&st.A>=ATH){const amt=st.A*0.85; st.A-=amt; startRain(amt/4,4); m.rains++}}
  // pompes : irriguent les cultures dans un rayon de 3 cases, en prenant l'eau de surface puis la nappe
  for(let q=0;q<pumps.length;q++){const p=pumps[q],px=p%GW,py=p/GW|0,tgt=C[2].cap*0.48;let need=0;lst.length=0;
    for(let y=py-3;y<=py+3;y++)for(let x=px-3;x<=px+3;x++){ if(x<0||y<0||x>=GW||y>=GH-2)continue;const j=y*GW+x;
      if(cov[j]===2&&S[j]<tgt){const nd=Math.min(tgt-S[j],0.2);need+=nd;lst.push(j,nd)}}
    if(need<=0)continue;
    const tw=Math.min(need,Math.max(0,W[p]-2)), tg=Math.min(need-tw,G[p]*0.25), r=(tw+tg)/need;
    if(tw>0)L[p]*=1-tw/W[p];
    W[p]-=tw;G[p]-=tg;m.pumpW+=tw;m.pumpG+=tg;
    for(let k=0;k<lst.length;k+=2)S[lst[k]]+=lst[k+1]*r; }
  // nappe : écoulement latéral lent, de la nappe haute vers la nappe basse
  const kg=sc&&sc.kg?sc.kg:KG;
  dG.fill(0);
  for(let y=0;y<GH;y++)for(let x=0;x<GW;x++){const a=y*GW+x;
    for(let k=0;k<2;k++){ if(k===0&&x===GW-1)continue; if(k===1&&y===GH-1)continue;
      const b=k===0?a+1:a+GW; if(sea[a]&&sea[b])continue;
      const za=sea[a]?0:h[a]-DAQ*(1-G[a]/GMAX), zb=sea[b]?0:h[b]-DAQ*(1-G[b]/GMAX);
      let q=kg*(za-zb);
      if(q>0){ if(sea[a])continue; q=Math.min(q,G[a]*0.2); dG[a]-=q; if(sea[b])st.cumQ+=q; else dG[b]+=q; }
      else if(q<0){ if(sea[b])continue; q=Math.min(-q,G[b]*0.2); dG[b]-=q; if(sea[a])st.cumQ+=q; else dG[a]+=q; } } }
  // le lit, entaillé dans le terrain, draine la nappe dès qu'elle monte assez haut
  for(let i=0;i<N;i++){ if(sea[i])continue; let g=G[i]+dG[i]; if(g>GMAX){W[i]+=g-GMAX;g=GMAX}
    if(dist[i]===0&&g>GRIV){const ex=(g-GRIV)*0.05;g-=ex;W[i]+=ex} G[i]=g<0?0:g; }
  // surface : vitesse de Manning v = (1/n) · d^(2/3) · √pente
  let qs=0,po=0;
  for(let sub=0;sub<NSUB;sub++){ dW.fill(0); dL.fill(0);
  for(let y=0;y<GH-2;y++)for(let x=0;x<GW;x++){const i=y*GW+x,w=W[i]; V[i]=0; if(w<0.01)continue;
    const Hi=h[i]+w/1000; let d0=0,d1=0,d2=0,d3=0,j,d;
    if(x>0){j=i-1;d=Hi-h[j]-W[j]/1000;if(d>0&&!res[j])d0=d}
    if(x<GW-1){j=i+1;d=Hi-h[j]-W[j]/1000;if(d>0&&!res[j])d1=d}
    if(y>0){j=i-GW;d=Hi-h[j]-W[j]/1000;if(d>0&&!res[j])d2=d}
    j=i+GW;d=Hi-(sea[j]?0:h[j]+W[j]/1000);if(d>0&&!res[j])d3=d;
    const sum=d0+d1+d2+d3; if(sum<=0)continue;
    const mx=Math.max(d0,d1,d2,d3), v=Math.pow(w/1000,0.667)*Math.sqrt(mx/DX)/rough[i];
    V[i]=v; const out=w*Math.min(0.8,v*150/DX);
    let mv; const lr=L[i]/w;                                             // la pollution voyage avec l'eau
    if(d0>0){mv=Math.min(out*d0/sum,d0*200);dW[i]-=mv;dW[i-1]+=mv;dL[i]-=mv*lr;dL[i-1]+=mv*lr}
    if(d1>0){mv=Math.min(out*d1/sum,d1*200);dW[i]-=mv;dW[i+1]+=mv;dL[i]-=mv*lr;dL[i+1]+=mv*lr}
    if(d2>0){mv=Math.min(out*d2/sum,d2*200);dW[i]-=mv;dW[i-GW]+=mv;dL[i]-=mv*lr;dL[i-GW]+=mv*lr}
    if(d3>0){mv=Math.min(out*d3/sum,d3*200);dW[i]-=mv;dL[i]-=mv*lr;if(sea[i+GW]){qs+=mv;po+=mv*lr}else{dW[i+GW]+=mv;dL[i+GW]+=mv*lr}}
  }
  for(let i=0;i<N;i++)if(!sea[i]){const w=W[i]+dW[i];W[i]=w<0?0:w;const l=L[i]+dL[i];L[i]=l<0?0:l} }
  // pertuis : l'eau passe sous le barrage écrêteur, d'autant plus vite que la retenue est haute
  for(const o of oris){const u=o.u,d=o.d,w=W[u];if(w<=0)continue;const head=h[u]+w/1000-o.bed;if(head<=0)continue;
    const q=Math.min(w*0.8,QORI*Math.sqrt(Math.min(1,head/o.H))),lr=L[u]/w;W[u]-=q;L[u]-=q*lr;
    if(sea[d]){qs+=q;po+=q*lr}else{W[d]+=q;L[d]+=q*lr}}
  m.polOut+=po;
  let fl=0,dr=0; const dryT=C[2].cap*0.25;
  for(let i=0;i<N;i++)if(!sea[i]){
    if(cov[i]===4){if(W[i]>FLOOD)fl++}else if(cov[i]===2){if(S[i]<dryT){dr++;cropDry[i]++}if(W[i]>FLOOD)cropFl[i]++}}
  m.floodNow=fl;m.dryNow=dr;if(fl>m.floodMax)m.floodMax=fl;m.floodH+=fl*DT;m.stress+=dr/144;
  st.cumQ+=qs; st.qAcc+=qs; st.t++;
  if(sc&&st.t===fillWins(sc)[0][1]*144)m.Gfill=G.slice();   // nappe à la fin du premier remplissage, pour mesurer le rabattement
  if(st.t%3===0){ const q=st.qNow=st.qAcc/3*QK; st.qAcc=0; if(q>st.lastPeak)st.lastPeak=q; if(q>m.peak){m.peak=q;m.peakT=st.t}
    if(sc&&inWin(lowWins(sc),st.t)&&q<m.minQ)m.minQ=q;
    if(sc&&sc.low)sc.low.forEach((w,k)=>{if(st.t>=w[0]*144&&st.t<w[1]*144&&!(m.lowW[k]<=q))m.lowW[k]=q});
    if(sc&&(sc.fill||sc.fillUntil)&&st.t>=4*144&&inWin(fillWins(sc),st.t)){m.qWin+=q;m.nWin++}
    const cw=W[st.cap],c=cw>3?L[st.cap]/cw:0; m.cNow=c; if(c>m.cMax)m.cMax=c; if(c>SEUIL)m.cHours+=0.5; m.rain=st.cumP/st.nLand; m.et=st.cumE/st.nLand;
    st.hist.push({q:q,r:rs/DT,c:c,g:gAvg(),o:st.cumQ}); if(!sc&&st.hist.length>432)st.hist.shift(); }
}
// instant où la moitié du volume de la crue (au-dessus du débit de départ) est passée, en pas de temps
function half(){const H=st.hist;if(!H.length)return 0;const q0=H[0].q;let tot=0,a=0;for(const p of H)tot+=Math.max(0,p.q-q0);
  for(let k=0;k<H.length;k++){a+=Math.max(0,H[k].q-q0);if(a>=tot/2)return(k+1)*3}return H.length*3}
// récolte : chaque case cultivée rapporte 1 au mieux. Une haie prend un dixième de la parcelle ;
// un champ noyé perd jusqu'à 60 % (au bout d'un jour sous l'eau) ; un champ assoiffé jusqu'à 70 % (au bout de 10 jours)
function hedgeNb(i){const x=i%GW,y=i/GW|0;let n=0;
  for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){if(!dx&&!dy)continue;const xx=x+dx,yy=y+dy;if(xx<0||yy<0||xx>=GW||yy>=GH-2)continue;if(fr[yy*GW+xx]===1)n++}return n}
// une haie voisine abrite le champ du vent, protège son sol et héberge des insectes utiles : +5 % de récolte, +8 % avec deux haies ou plus
function harvest(){let y=0;for(let i=0;i<N;i++){if(cov[i]!==2||sea[i])continue;const nb=hedgeNb(i);let r=(fr[i]===1?0.9:1)*(1+(nb>=2?0.08:nb===1?0.05:0));
  r*=1-Math.min(0.6,cropFl[i]*DT/24*0.6); r*=1-Math.min(0.7,cropDry[i]/144/10*0.7); y+=r}return y}
// barrage : posé d'un clic, il barre la vallée perpendiculairement à la pente, d'un versant à l'autre, avec une crête de niveau
function damPlan(i,H){ if(i<0||sea[i]||cov[i]===4)return null; const x=i%GW,y=i/GW|0;
  const hh=(xx,yy)=>{xx=Math.max(0,Math.min(GW-1,xx));yy=Math.max(0,Math.min(GH-1,yy));const k=yy*GW+xx;return sea[k]?0:h[k]};
  const gx=hh(x+2,y)-hh(x-2,y), gy=hh(x,y+2)-hh(x,y-2), along=Math.abs(gy)>=Math.abs(gx);   // along : l'eau descend selon y, le barrage suit x
  const crest=h[i]+H, line=[i]; let ends=0, why="";
  for(const sgn of [-1,1])for(let k=1;k<=19;k++){const xx=along?x+sgn*k:x,yy=along?y:y+sgn*k;
    if(xx<0||yy<0||xx>=GW||yy>=GH-2||k===19){why="bord";break}const j=yy*GW+xx;
    if(h[j]>=crest){ends++;break} if(sea[j]){why="bord";break} if(cov[j]===4){why="ville";break} line.push(j)}
  // la retenue : les cases en amont, reliées entre elles, dont le sol est sous la crête
  const up=[],seen=new Uint8Array(N);for(const j of line)seen[j]=1;
  const ux=along?0:(gx>0?1:-1), uy=along?(gy>0?1:-1):0, q=[];               // l'amont est du côté où le terrain monte
  for(const j of line){const a=(j/GW|0)+uy,b=j%GW+ux;if(a>=0&&a<GH-2&&b>=0&&b<GW){const k=a*GW+b;if(!seen[k]&&h[k]<crest){seen[k]=1;q.push(k)}}}
  while(q.length&&up.length<700){const k=q.shift();up.push(k);const a=k/GW|0,b=k%GW;
    for(const [da,db] of [[1,0],[-1,0],[0,1],[0,-1]]){const aa=a+da,bb=b+db;if(aa<0||bb<0||aa>=GH-2||bb>=GW)continue;const n=aa*GW+bb;if(!seen[n]&&!sea[n]&&h[n]<crest){seen[n]=1;q.push(n)}}}
  const ok=ends===2&&up.length<700; if(!ok&&!why)why="bord";
  return{line,crest,up,along,ok,why,dn:[-ux,-uy]}}
function orificeFor(p,i){return{u:i-p.dn[0]-p.dn[1]*GW,d:i+p.dn[0]+p.dn[1]*GW,bed:h[i],H:p.crest-h[i]}}
function setOrifices(l){oris=l}
// construit un barrage sur le seul moteur (banc de test, solutions) ; l'interface a sa propre version qui garde la trace des barrages
function buildDam(i,H,ecr){const p=damPlan(i,H);if(!p||!p.ok)return null;const o=ecr?orificeFor(p,i):null;
  for(const j of p.line)h[j]=Math.max(h[j],p.crest);if(o)oris.push(o);return p}
// rabattement de la nappe (en m) entre une référence et un essai, hors réserves : moyenne sur le territoire et maximum local
function cone(gb,ga){if(!gb||!ga)return null;let s=0,n=0,mx=0;for(let i=0;i<N;i++){if(sea[i]||res[i])continue;const d=(gb[i]-ga[i])/GMAX*DAQ;s+=d;n++;if(d>mx)mx=d}return{avg:s/n,max:mx}}
function runAll(){while(st.t<st.script.days*144)step();st.m.gEnd=gAvg();st.m.t50=half();st.m.harvest=harvest()}
const api={cone,soilv,setSoil,capOf,gAvg,inWin,fillWins,COST_RES,res,setRes,RES_D,RES_R,RES_SEUIL,CN,QORI,orificeFor,setOrifices,buildDam,damPlan,hedgeNb,harvest,cropFl,cropDry,L,SRC,TRAP,SEUIL,ATH,SEAK,REC,half,fr,nOf,COST_SLOW,COST_UNFAST,NRIV,dist,side,GW,GH,N,DT,GMAX,DAQ,DX,FLOOD,C,COST_UP,COST_DOWN,COST_PUMP,h,W,S,G,V,cov,sea,pump,st,each,inTown,generate,resetRun,startRain,setPump,snapshot,restore,step,runAll};
return api;
})();

/* ---------- missions ---------- */
const WET=[[2,8,6],[40,10,4],[80,6,10],[130,12,4],[170,8,5]];           // saison humide : heures de début, mm/h, durée
const SEASON={days:34,rain:WET,etp:[[0,1],[8,3.5],[11,6]],lowFrom:24};
const f1=v=>v.toFixed(v<10?1:0);
const pct=x=>Math.round(x*100);
const oPeak=(k)=>({txt:"Cut the flood peak by at least "+pct(k)+"%",ok:(m,b)=>m.peak<=b.peak*(1-k),cur:(m,b)=>"peak "+f1(m.peak)+" m³/s · reference "+f1(b.peak)});
const oPeakMax=(k)=>({txt:"Don't make the flood peak worse (at most +"+pct(k)+"%)",ok:(m,b)=>m.peak<=b.peak*(1+k),cur:(m,b)=>"peak "+f1(m.peak)+" m³/s · reference "+f1(b.peak)});
const oFlood=()=>({txt:"No flooded town tile",ok:m=>m.floodMax===0,cur:(m,b)=>"up to "+m.floodMax+" tile(s) · reference "+b.floodMax});
const oLow=(k)=>({txt:k>=1?"Raise the summer flow by at least "+pct(k-1)+"%":"Keep at least "+pct(k)+"% of the reference summer flow",ok:(m,b)=>m.minQ>=b.minQ*k,cur:(m,b)=>"lowest flow "+(m.minQ>1e8?"…":m.minQ.toFixed(2))+" m³/s · reference "+b.minQ.toFixed(2)});
const oStress=(k)=>({txt:"Cut crop water shortage by at least "+pct(k)+"%",ok:(m,b)=>m.stress<=b.stress*(1-k),cur:(m,b)=>Math.round(m.stress)+" tile·days · reference "+Math.round(b.stress)});
const hh=t=>{const x=t/6;return "day "+((x/24|0)+1)+" at "+Math.round(x%24)+":00"};
const oLag=(k)=>({txt:"Delay the flood by at least "+k+" hour"+(k>1?"s":""),ok:(m,b)=>m.t50-b.t50>=k*6,cur:(m,b)=>"half of the flood passed on "+(m.t50?hh(m.t50):"…")+" · reference "+hh(b.t50)});
const oLoad=(k)=>({txt:"Cut by at least "+pct(k)+"% the pollution flowing out to sea",ok:(m,b)=>m.polOut<=b.polOut*(1-k),cur:(m,b)=>Math.round(m.polOut*62.5e-6)+" tonnes · reference "+Math.round(b.polOut*62.5e-6)});
const oCap=(k)=>({txt:"Cut by at least "+pct(k)+"% the pollution peak at the water intake",ok:(m,b)=>m.cMax<=b.cMax*(1-k),cur:(m,b)=>"peak "+Math.round(m.cMax)+" mg/L · reference "+Math.round(b.cMax)});
const oEt=(k)=>({txt:"Send at least "+pct(k)+"% more water back to the sky",ok:(m,b)=>m.et>=b.et*(1+k),cur:(m,b)=>Math.round(m.et||0)+" mm evaporated by the land · reference "+Math.round(b.et)});
const oHarvest=(k)=>({txt:"Keep at least "+pct(k)+"% of the harvest",ok:(m,b)=>m.harvest>=b.harvest*k,cur:(m,b)=>(m.harvest==null?"…":Math.round(m.harvest/b.harvest*100)+"% of the reference harvest")});
const oInf=(k)=>({txt:"Get at least "+pct(k)+"% more rain into the soil",ok:(m,b)=>m.infl>=b.infl*(1+k),cur:(m,b)=>Math.round(m.infl/Sim.st.nLand)+" mm infiltrated · reference "+Math.round(b.infl/Sim.st.nLand)});
const oNoPump=()=>({txt:"No irrigation: no pumps",live:true,ok:(m,b,x)=>x.pumps===0,cur:(m,b,x)=>x.pumps+" pump"+(x.pumps>1?"s":"")});
const oLowEach=(k)=>({txt:"Keep, every summer, at least "+pct(k)+" of the reference summer flow".replace(" of","% of"),ok:(m,b)=>b.lowW.every((v,j)=>m.lowW[j]!=null&&m.lowW[j]>=v*k),cur:(m,b)=>{const r=b.lowW.map((v,j)=>m.lowW[j]!=null?Math.round(m.lowW[j]/v*100)+"%":"…");return "summer by summer: "+r.join(" · ")}});
const oNappe=()=>({txt:"End with groundwater at least as high as without changes",ok:(m,b)=>m.gEnd>=b.gEnd-0.002,cur:(m,b)=>(m.gEnd?Math.round(m.gEnd*100)+"%":"…")+" full · reference "+Math.round(b.gEnd*100)+"%"});
const f2=v=>v.toFixed(2);
const oCrops=(k)=>({txt:"Keep at least "+pct(k)+"% of the farmland",live:true,ok:(m,b,x)=>x.crops>=x.crops0*k,cur:(m,b,x)=>x.crops+" tiles out of "+x.crops0});
const oTown=(n)=>({txt:"Build "+n+" new town tiles",live:true,ok:(m,b,x)=>x.newTown>=n,cur:(m,b,x)=>x.newTown+" / "+n});

// opérations utilisées par les solutions ; dam est fourni par l'appelant (l'interface garde la trace des barrages)
function solOps(dam){const S=Sim;return{
  cover:(n,f,c,srt)=>{const o=[];S.each((i,x,y,d)=>{if(S.cov[i]!==4&&f(i,x,y,d))o.push(i)});if(srt)o.sort(srt);o.slice(0,n).forEach(i=>S.cov[i]=c)},
  slow:f=>S.each((i,x,y,d)=>{if(S.cov[i]!==4&&f(i,x,y,d))S.fr[i]=1}),
  soil:(n,f)=>{let k=0;S.each((i,x,y,d)=>{if(k<n&&S.cov[i]===2&&f(i,x,y,d)){S.setSoil(i,1);k++}})},
  pumps:(ys,ds)=>{for(const y of ys)for(const dd of ds){const x=S.st.axis[y]+dd;if(x>=0&&x<S.GW)S.setPump(y*S.GW+x,1)}},
  dam:(y,H,ecr)=>dam(y*S.GW+S.st.axis[y],H,ecr),
  res:(y,dx,n)=>{const x0=S.st.axis[y]+dx;for(let yy=y;yy<y+n;yy++)for(let xx=x0;xx<x0+n;xx++)S.setRes(yy*S.GW+xx,1)},
  low:(a,b)=>S.h[a]-S.h[b]}}
const MISSIONS=[
{ id:"m1", name:"First storm", theme:"Runoff and infiltration",
  brief:"The hillsides have been stripped bare. With every storm, water rushes down the slopes without soaking in and swells the river within hours. Replant so that rain enters the soil instead of running off.",
  hint:"Probe a hillside during the storm: on bare soil, water races at tens of cm/s. The “Room for rain” view shows where the storm will run off.",
  learn:"The same rain does not make the same flood. What decides is how the ground splits it between infiltration and runoff: covered soil absorbs and slows, bare or compacted soil sheds everything, straight away.",
  tools:["c0","c1"], budget:700, speed:1, meteo:"3 days · an 80 mm storm in 2 hours",
  setup:s=>s.each((i,x,y,d)=>{if(s.h[i]>13&&s.cov[i]!==4)s.cov[i]=3}),
  script:{days:3,rain:[[6,40,2]],etp:[[0,3]],lowFrom:0}, sol:{txt:"Plant forest on the lowest bare hillsides, just above the plain: 230 tiles, 690 credits. That is where water reaches the river fastest, at the same time as the peak. There, the forest absorbs up to 40 mm/h and slows the rest: the peak drops from about 126 to 50 m³/s and infiltration rises by more than 70%. The same forest high on the slopes does much less, because water from up there arrives after the peak anyway.",apply:o=>o.cover(230,(i)=>Sim.cov[i]===3,0,o.low)},
  obj:[oPeak(0.30),oInf(0.4)] },
{ id:"mv", name:"The water race", theme:"Flow speed",
  brief:"To dry the fields and drain water as fast as possible, ditches were dug across the whole plain and the river was straightened. Water no longer lingers anywhere: it all reaches the bottom at once. Slow it down to spread the flood, without cutting too far into the harvest: a hedge takes a little room in the field but shelters its neighbours, and slowed water can drown crops.",
  hint:"Switch to the “Speed” view and run once to see where the water races. The last few hundred metres before the river matter a lot. And a slowed river rises higher: in front of the town, that is a risk.",
  learn:"A flood is a volume of water arriving over a given time. For the same volume, the faster the water moves, the more bunched up it arrives and the higher the peak. Slowing it spreads it over time and gives it a chance to soak in. But slower water is also higher water: slow it where it can spread out harmlessly, not in front of houses. For farming, it is a matter of dosage: a few well-spread hedges shelter the fields and raise the harvest, a plain covered in hedges lowers it, and replacing fields with forest makes it collapse.",
  tools:["slow"], budget:300, speed:1, meteo:"3 days · a 100 mm storm in 2 hours",
  setup:s=>s.each((i,x,y,d)=>{if(d===0||s.cov[i]===2||s.cov[i]===3)s.fr[i]=2}),
  script:{days:3,rain:[[6,50,2]],etp:[[0,3]],lowFrom:0}, sol:{txt:"Put hedges on the two tiles along each bank of the river, over its whole length: about 100 tiles, 200 credits. All the water from the slopes has to cross this strip before entering the river; slowed at the last moment, it arrives spread out. The peak goes from about 121 to 71 m³/s and half of the flood passes more than two hours later. The hedges take up a little land but shelter the neighbouring fields: the harvest stays around 98%. Avoid slowing the river bed in front of the town, where the water would rise.",apply:o=>o.slow((i,x,y,d)=>d>=1&&d<=2)},
  obj:[oPeak(0.2),oLag(1),oFlood(),oHarvest(0.95)] },
{ id:"m2", name:"The town grows", theme:"Soil sealing",
  brief:"The town needs new neighbourhoods. Each built tile sends almost all its rain to the river. Find where to build, and how to compensate, so that the flood does not grow and nobody ends up with wet feet.",
  hint:"The valley floor is where the river goes in flood. A basin dug below a neighbourhood, or hillsides replanted elsewhere, make up for what the town no longer absorbs.",
  learn:"Sealing the soil moves water downstream, faster. You can compensate with more absorbent soils elsewhere or with storage, but location matters as much as area: building in the river's flood bed still means exposure to risk.",
  tools:["c4","c0","c1","c5","down"], budget:260, speed:1, meteo:"3 days · a 100 mm storm in 2 hours",
  setup:null,
  script:{days:3,rain:[[6,50,2]],etp:[[0,3]],lowFrom:0}, sol:{txt:"Build the 60 town tiles on the hillsides, away from the valley floor (7 to 11 tiles from the river), then turn 260 tiles of crops and bare soil into grassland. Outside the flood bed, the new neighbourhoods do not flood. Grassland absorbs twice as fast as crops and more than makes up for the water the town sheds: the peak even drops from about 84 to 64 m³/s. Cost: 260 credits.",apply:o=>{o.cover(60,(i,x,y,d)=>d>=7&&d<=11&&y>6,4);o.cover(260,(i)=>Sim.cov[i]===2||Sim.cov[i]===3,1)}},
  obj:[oTown(60),oFlood(),oPeakMax(0.05)] },
{ id:"m3", name:"When the soil is full", theme:"Flood on saturated soil",
  brief:"It has been raining for a whole day, then the storm arrives. The soils are waterlogged: even the forest can no longer absorb anything. This time you need to hold the water at the surface while the flood goes by.",
  hint:"A dam only holds water coming from upstream: placed too high, it lets through everything that falls further down. It must also be high enough not to overflow, and it floods the land behind it.",
  learn:"Infiltration has a limit: the room left in the soil. After long rains, almost everything runs off, whatever the vegetation. You then need empty volume to hold back the flood, in the right place, and to accept that some land gets flooded instead of the town. A levee along the town, on the other hand, pushes the problem downstream.",
  tools:["c0","c1","c5","up","down"], budget:320, speed:1, meteo:"4 days · 150 mm of steady rain, then a 110 mm storm in 2 hours",
  setup:null,
  script:{days:4,rain:[[2,5,30],[36,55,2]],etp:[[0,2]],lowFrom:0}, sol:{txt:"Build a 4 m solid dam on the river, two tiles above the first houses: 65 credits. With the soils saturated, no vegetation can absorb the storm any more; you need empty volume. The reservoir stores the flood from upstream while it passes: the peak drops from about 136 to 104 m³/s and the town stays dry. Higher up the valley, the dam would let through all the rain falling below it. A flood-control dam works too, but it needs 6 m, because its bottom outlet lets 30 m³/s through.",apply:o=>o.dam(15,4,false)},
  obj:[oFlood(),oPeak(0.15)] },
{ id:"mq", name:"What water carries", theme:"Water quality",
  brief:"The plain is farmed right up to the riverbank. With every rain, water running off the fields carries away soil, fertilisers and pesticides. The town draws its drinking water from the river: the intake is marked with a diamond. Keep the crops, but stop the pollution before it reaches the water.",
  hint:"Switch to the “Quality” view during a rain to see where the pollution starts and where it reaches the river. A strip of vegetation only acts on the water that crosses it: its location matters more than its size.",
  learn:"Water carries the mark of what it has crossed. Water running off bare or farmed soil picks up a load; water that soaks in or slowly crosses dense vegetation sheds it. A grass strip, a hedge or a wetland placed between field and river protects the water for a small area. The game does not show everything: nitrates also move down to the groundwater with infiltrating water.",
  tools:["c1","c5","c0","slow"], budget:260, speed:2, quality:true, meteo:"5 days · a shower, a 60 mm storm, then 30 mm of rain",
  setup:s=>s.each((i,x,y,d)=>{if(s.h[i]<19&&d>=1&&s.cov[i]!==4)s.cov[i]=2}),
  script:{days:5,rain:[[4,8,4],[30,30,2],[70,10,3]],etp:[[0,3]],lowFrom:0}, sol:{txt:"Turn the tile along each bank of the river into wetland, over its whole length: about 50 tiles, 150 credits. All the water running off the fields has to cross it before reaching the river; the dense vegetation slows it and holds back the pollution. Pollution flowing out to sea falls from about 99 to 35 tonnes and the peak at the intake from 54 to 20 mg/L, while keeping more than 90% of the fields. The same area of grassland in the middle of the plain changes almost nothing: what counts is being on the water's path.",apply:o=>o.cover(999,(i,x,y,d)=>d===1&&Sim.cov[i]===2,5)},
  obj:[oLoad(0.5),oCap(0.45),oCrops(0.85)] },
{ id:"m4", name:"The river in summer", theme:"Groundwater and low flow",
  brief:"Eight days of winter rain, then twenty-six days without a drop. In summer, the river only flows thanks to the groundwater slowly draining out. Make sure winter water gets into the ground so it comes back out when the rain has stopped.",
  hint:"What runs off in winter is lost for the summer. Compare the cost of a forest tile and a grassland tile, and what each one uses in summer. A reservoir keeps its water to itself and evaporates part of it.",
  learn:"The summer river is made of winter rain. Infiltrated water takes weeks to reach the stream, while runoff is at sea within hours. Protecting groundwater recharge means protecting low flows.",
  tools:["c0","c1","c5","up","down"], budget:450, speed:8, sqrt:true, meteo:"34 days · 8 days of winter rain (236 mm), then 26 hot, dry days",
  setup:s=>s.each((i,x,y,d)=>{if(s.h[i]>12&&s.cov[i]!==4&&s.st.noise(x,y)<0.72)s.cov[i]=3}),
  script:SEASON, sol:{txt:"Sow grassland on 450 tiles of bare soil, starting with the lowest: 450 credits. In winter, bare soil lets the rain run off, and it reaches the sea within hours; grassland lets it into the soil, from where it slowly seeps down to the groundwater. In summer, this better-filled groundwater feeds the river: its lowest flow rises from about 0.83 to 1.05 m³/s. Forest recharges too, but it costs three times as much and drinks more in summer. Reservoirs keep their water to themselves and evaporate it.",apply:o=>o.cover(450,(i)=>Sim.cov[i]===3,1,o.low)},
  obj:[oLow(1.15)] },
{ id:"m5", name:"Sharing water", theme:"Irrigation and minimum flow",
  brief:"In summer, the crops on the plain run short of water. Pumps can irrigate them, drawing from the river or from the groundwater. But that water is then missing from the stream, which must keep a minimum flow to stay alive.",
  hint:"A pump irrigates crops within 3 tiles around it. Placed on the river, it takes the water flowing by; elsewhere, it draws from the groundwater and digs a cone you can see in the “Groundwater” view. A reservoir filled in winter can also serve as a store.",
  learn:"River and groundwater are the same reservoir seen in two places: pumping from one lowers the other. Pumping far from the stream delays the effect without removing it, and too many pumps always end up showing in the river. Storing winter water shifts the withdrawal in time, but part of it evaporates.",
  tools:["pump","c5","up","down"], budget:220, speed:8, sqrt:true, meteo:"34 days · 8 days of winter rain (236 mm), then 26 hot, dry days",
  setup:s=>s.each((i,x,y,d)=>{if(s.h[i]<19&&d>=1&&s.cov[i]!==4)s.cov[i]=2}),
  script:SEASON, sol:{txt:"Install 8 pumps on the plain, 8 tiles from the river on each side, on rows 6, 12, 18 and 24: 80 credits. They draw from the groundwater far from the stream, so the effect on the river arrives slowly and stays limited during the season. Crop water shortage falls by about half and the river keeps nearly two thirds of its summer flow. Pumps in the river, or too close to it, nearly empty it; too many pumps, even far away, end up showing too.",apply:o=>o.pumps([6,12,18,24],[-8,8])},
  obj:[oStress(0.45),oLow(0.6),oCrops(0.9)] },
{ id:"mc", name:"Where rain comes from", theme:"The full loop",
  brief:"Until now the rain fell by itself. Here, there is no set weather: the atmosphere takes up water evaporated by the sea and the land, and it only rains when it is full. On this land with bare hillsides, almost nothing goes back up to the sky and rain is rare. Get the water cycling more often so the crops hold out, without irrigation.",
  hint:"Watch the “Atmosphere” gauge in the diagram: it is filled by the sea and by evapotranspiration from the land. Bare or dry soil evaporates almost nothing. Half of what the land evaporates falls back on the spot, the rest leaves with the wind. For this mission, the map stands for a large region.",
  learn:"Water is not lost, it cycles. The sea provides the net supply, and that is what ends up in the rivers. But a region covered in vegetation sends part of its rain back to the sky, and it falls again further on: the same water is used several times. This recycling matters at the scale of a large region or a continent; in a small watershed, most of the rain comes from elsewhere.",
  tools:["c0","c1","c5"], budget:500, speed:8, sqrt:true, meteo:"45 hot days · it rains as soon as the atmosphere holds 30 mm of water",
  setup:s=>s.each((i,x,y,d)=>{if(s.cov[i]===4)return;if(s.h[i]<19&&d>=1)s.cov[i]=2;else if(s.h[i]>=19&&s.st.noise(x,y)<0.75)s.cov[i]=3}),
  script:{days:45,loop:true,rain:[],etp:[[0,5]],lowFrom:0}, sol:{txt:"Sow grassland on 450 tiles of bare soil: 450 credits, without touching the crops or installing a pump. Dry bare soil evaporates almost nothing; covered in vegetation, it sends water back to the sky as long as it has some. The atmosphere fills faster, rain comes back sooner and the crops suffer much less. The number of rains changes little: it is their rhythm that counts.",apply:o=>o.cover(450,(i)=>Sim.cov[i]===3,1)},
  obj:[oEt(0.12),oStress(0.4),oCrops(0.9),oNoPump()] },
{ id:"md", name:"The dry years", theme:"Healthy water cycle or reservoirs?",
  brief:"Three years in a row, drier and drier: winters with less and less rain, scorching summers. The farmed plain is thirsty every summer. Two approaches are often set against each other: store winter water in reservoirs, or help the land keep its own water (living soils, hedges, grassland, wetlands). Try one, the other, or a mix, and see what holds up over three years.",
  hint:"A reservoir only fills if the average groundwater level is above 50% during the winter: in a dry winter, it may stay half empty. Living soil (Living soil tool, on crops) infiltrates better and holds 20 mm more water; a hedge reduces evaporation from neighbouring fields. Watch the groundwater curve below the hydrograph.",
  learn:"Over several dry years, what matters is what the land keeps from one year to the next. Reservoirs depend on winter rain to fill and draw from the groundwater and the winter river; living soils, hedges and cover crops keep water where it falls, without pumping, but their effect on a thirsty crop is more limited. The two approaches do not meet the same goals: the game shows what each one brings and what it costs, with simplified assumptions, not a verdict on real cases.",
  tools:[], budget:500, speed:32, sqrt:true, meteo:"3 years · winters with less and less rain (filling allowed), very dry summers",
  setup:s=>s.each((i,x,y,d)=>{if(s.cov[i]===4)return;if(s.h[i]<19&&d>=1)s.cov[i]=2;else if(s.h[i]>=19&&s.st.noise(x,y)<0.45)s.cov[i]=3}),
  script:{days:120,kg:0.3,fill:[[0,15],[40,55],[80,95]],low:[[15,40],[55,80],[95,120]],rain:[[2,6.8,6],[60,8.5,4],[130,5.1,10],[220,10.2,4],[300,6.8,5],[620,4.2,2],[962,4.8,6],[1020,6.0,4],[1090,3.6,10],[1180,7.2,4],[1260,4.8,5],[1580,3.0,2],[1922,3.6,6],[1980,4.5,4],[2050,2.7,10],[2140,5.4,4],[2220,3.6,5],[2540,2.2,2]],etp:[[0,1],[15,6.5],[40,1],[55,6.5],[80,1],[95,6.5]],lowFrom:15},
  sol:{txt:"In this model, no single approach meets all four goals. Four reservoirs bring crops a lot of relief, especially in the first year, but they hardly fill at all after two dry winters, and winter pumping cuts the first summer's flow by 20%. Living soils, hedges and grassland protect the river and the groundwater but only cut water shortage by 7 to 16% in such extreme summers. What works is a sober mix, for 485 credits: 45 crop plots along the river returned to grassland, a single 25 ha reservoir, living soil on 300 plots and 30 hedges. Water shortage falls by about 30%, every summer keeps at least 95% of its flow, and the groundwater ends at the reference level. These figures rest on simplified assumptions, notably the effect of living soil (+20 mm), and are only an order of magnitude.",
    apply:o=>{o.cover(45,(i,x,y,d)=>Sim.cov[i]===2&&d<=2,1);o.res(14,7,2);o.soil(300,()=>true);let n=0;o.slow((i,x,y,d)=>Sim.cov[i]===2&&y%3===0&&n++<30)}},
  obj:[oStress(0.25),oLowEach(0.9),oNappe(),oCrops(0.9)] },
{ id:"m6", name:"One land, four seasons", theme:"Balancing it all",
  brief:"A whole year in fast-forward: winter rain with a big storm on saturated soil, then a dry summer. Protect the town, keep the crops alive and the river flowing, with a budget that cannot do everything.",
  hint:"Every measure has two sides: forest absorbs the flood but drinks in summer, a reservoir protects and irrigates but evaporates, a pump saves the harvest but takes from the river.",
  learn:"There is no miracle measure. Managing water in a watershed means trading off uses and risks that all depend on the same stock, from one season to the next and from upstream to downstream.",
  tools:["c0","c1","c5","slow","up","down","pump"], budget:500, speed:8, sqrt:true, meteo:"34 days · winter rain, an 80 mm storm on day 8, then 26 hot, dry days",
  setup:s=>s.each((i,x,y,d)=>{if(s.cov[i]===4)return;if(s.h[i]<19&&d>=1)s.cov[i]=2;else if(s.h[i]>19&&s.st.noise(x,y)<0.45)s.cov[i]=3}),
  script:{days:34,rain:WET.concat([[176,40,2]]),etp:[[0,1],[8,3.5],[11,6]],lowFrom:24}, sol:{txt:"Combine three measures, for about 395 credits. A 4 m flood-control dam just above the town holds back the storm, then empties through its bottom outlet: it does not cut off the river and evaporates little in summer. 200 tiles of bare soil become grassland, to soak up winter rain and support the groundwater. 12 pumps, 8 tiles from the river, irrigate the plain without drying up the stream. With a solid dam instead of the flood-control dam, the reservoir evaporates about fifteen times more water and the summer flow drops markedly.",apply:o=>{o.dam(15,4,true);o.cover(200,(i)=>Sim.cov[i]===3,1);o.pumps([4,8,12,16,20,24],[-8,8])}},
  obj:[oFlood(),oPeak(0.15),oStress(0.4),oLow(0.5),oCrops(0.8)] }
];
if(typeof module!=="undefined")module.exports={Sim,MISSIONS,solOps};
