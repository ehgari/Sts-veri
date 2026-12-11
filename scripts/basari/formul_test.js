/* Toplam başarı formülü testi 2/2: zaman sıralı (walk-forward) karşılaştırma. Her maçta, o güne KADAR olan kayıtlarla her
   formül her protokol tahmininin başarısını kestirir; tür başına en yüksek kestirimli protokol seçilir; gerçek sonuçla karşılaştırılır.
   Sonra o maçın sonuçları sayıma eklenir. Kullanım: node scripts/basari/formul_test.js kayit cikti.md [test_baslangic=2025-12-01] [ayrim=2026-06-01] */
const fs=require('fs');const P=process.argv[2];const M=JSON.parse(fs.readFileSync(P+'.json'));
const B=fs.readFileSync(P+'.bin');const R=new Int32Array(B.buffer,B.byteOffset,B.length/4);
const D=n=>Math.floor(Date.parse(n)/864e5),TS=D(process.argv[4]||'2025-12-01'),TM=D(process.argv[5]||'2026-06-01');
const NB=M.bases.length,NT=M.ET.length,NK=M.keys.length,np=M.np,MIN_N=20,WK=7;
const idx=(b,t,k)=>(b*NT+t)*NK+k, pidx=(b,t)=>b*NT+t;
/* formüller: durum türleri */
const HL=[4,8,13,26,52];
const S={cum:{h:new Float64Array(NB*NT*NK),n:new Float64Array(NB*NT*NK)},cumP:{h:new Float64Array(NB*NT),n:new Float64Array(NB*NT)}};
const dec=HL.map(()=>({h:new Float64Array(NB*NT*NK),n:new Float64Array(NB*NT*NK),t:new Int32Array(NB*NT*NK),ph:new Float64Array(NB*NT),pn:new Float64Array(NB*NT),pt:new Int32Array(NB*NT)}));
const WS=[365,730],win=WS.map(()=>new Map()),winP=WS.map(()=>new Map()),lgS=new Map();/* sliding 1y/2y: [günler],[tuttu],ptr */
const wget=(mp,k)=>{let o=mp.get(k);if(!o){o={d:[],r:[],a:0,h:0,n:0};mp.set(k,o);}return o;};
function wadv(o,day,W){while(o.a<o.d.length&&o.d[o.a]<day-W){o.n--;o.h-=o.r[o.a];o.a++;}}
const wil=(h,n,z=1.28)=>{if(n<=0)return 0;const p=h/n,z2=z*z;return (p+z2/(2*n)-z*Math.sqrt(p*(1-p)/n+z2/(4*n*n)))/(1+z2/n);};
const dh=(o,i,day,hl)=>{const f=Math.pow(.5,(day-o.t[i])/(hl*WK));return [o.h[i]*f,o.n[i]*f];};
const dp=(o,i,day,hl)=>{const f=Math.pow(.5,(day-o.pt[i])/(hl*WK));return [o.ph[i]*f,o.pn[i]*f];};
const F={};/* formül adı -> (b,t,k,day)->{est,ok} */
F['1 Şimdiki: tüm geçmiş + büzme(20)']=(b,t,k)=>{const i=idx(b,t,k),p=pidx(b,t),n=S.cum.n[i];if(n<MIN_N)return null;const p0=S.cumP.h[p]/S.cumP.n[p];return (S.cum.h[i]+20*p0)/(n+20);};
F['2 Tüm geçmiş ham oran']=(b,t,k)=>{const i=idx(b,t,k),n=S.cum.n[i];return n<MIN_N?null:S.cum.h[i]/n;};
F['3 Tüm geçmiş Wilson alt sınır']=(b,t,k)=>{const i=idx(b,t,k),n=S.cum.n[i];return n<MIN_N?null:wil(S.cum.h[i],n);};
[[365,'son 1 yıl'],[730,'son 2 yıl']].forEach((W,wi)=>{
 F['4 Kayan pencere '+W[1]+' + büzme(20)']=(b,t,k,day)=>{const o=wget(win[wi],idx(b,t,k)),q=wget(winP[wi],pidx(b,t));wadv(o,day,W[0]);wadv(q,day,W[0]);if(o.n<MIN_N)return null;const p0=q.n?q.h/q.n:.1;return (o.h+20*p0)/(o.n+20);};
 F['5 Kayan pencere '+W[1]+' Wilson alt sınır']=(b,t,k,day)=>{const o=wget(win[wi],idx(b,t,k));wadv(o,day,W[0]);return o.n<MIN_N?null:wil(o.h,o.n);};});
[10,20,30,60,120].forEach(K=>{F['8 Lig bazlı (Grup) + genel büzme('+String(K).padStart(3,'0')+')']=(b,t,k,day,lg)=>{const g=F['1 Şimdiki: tüm geçmiş + büzme(20)'](b,t,k);if(g===null)return null;const o=lgS.get(lg*1e7+idx(b,t,k));return o?(o[0]+K*g)/(o[1]+K):g;};});
F['9 Ortalama: şimdiki + yarı ömür 26 hafta']=(b,t,k,day)=>{const a=F['1 Şimdiki: tüm geçmiş + büzme(20)'](b,t,k),c=F['6 Üstel azalan, yarı ömür 26 hafta + büzme(20)'](b,t,k,day);return a===null||c===null?null:(a+c)/2;};
HL.forEach((hl,q)=>{
 F['6 Üstel azalan, yarı ömür '+hl+' hafta + büzme(20)']=(b,t,k,day)=>{const i=idx(b,t,k),[h,n]=dh(dec[q],i,day,hl);if(S.cum.n[i]<MIN_N||n<5)return null;const [ph,pn]=dp(dec[q],pidx(b,t),day,hl);return (h+20*(pn?ph/pn:.1))/(n+20);};
 F['7 Üstel azalan, yarı ömür '+hl+' hafta Wilson alt sınır']=(b,t,k,day)=>{const i=idx(b,t,k),[h,n]=dh(dec[q],i,day,hl);return S.cum.n[i]<MIN_N||n<5?null:wil(h,n);};});
const names=Object.keys(F).sort();
const typeOf=j=>M.ET[j];
const res={};names.forEach(f=>res[f]={all:[],half:[[],[]]});/* her seçim: [tür, est, tuttu] */
const rec=(mi)=>0;
let q=0;
while(q<np){const mi=R[q*7],day=R[q*7+1];let e=q;while(e<np&&R[e*7]===mi)e++;
 if(day>=TS){/* tür başına adaylar */
  const byT=new Map();for(let r=q;r<e;r++){const j=R[r*7+4];(byT.get(j)||byT.set(j,[]).get(j)).push(r);}
  for(const [j,rs] of byT)for(const f of names){let best=-1,bh=0;for(const r of rs){const est=F[f](R[r*7+3],j,R[r*7+5],day,R[r*7+2]);if(est!==null&&est>best){best=est;bh=R[r*7+6];}}
   if(best>=0){const a=[j,best,bh];res[f].all.push(a);res[f].half[day<TM?0:1].push(a);}}}
 /* güncelle */
 for(let r=q;r<e;r++){const b=R[r*7+3],t=R[r*7+4],k=R[r*7+5],h=R[r*7+6],i=idx(b,t,k),p=pidx(b,t);
  S.cum.h[i]+=h;S.cum.n[i]++;S.cumP.h[p]+=h;S.cumP.n[p]++;
  HL.forEach((hl,z)=>{const o=dec[z],fi=Math.pow(.5,(day-o.t[i])/(hl*WK)),fp=Math.pow(.5,(day-o.pt[p])/(hl*WK));
   o.h[i]=o.h[i]*fi+h;o.n[i]=o.n[i]*fi+1;o.t[i]=day;o.ph[p]=o.ph[p]*fp+h;o.pn[p]=o.pn[p]*fp+1;o.pt[p]=day;});
  for(let w=0;w<2;w++)for(const [mp,key] of [[win[w],i],[winP[w],p]]){const o=wget(mp,key);o.d.push(day);o.r.push(h);o.n++;o.h+=h;}
  {const key=R[r*7+2]*1e7+i,o=lgS.get(key)||lgS.set(key,[0,0]).get(key);o[0]+=h;o[1]++;}}
 q=e;}
/* ölçüt */
function metr(a){/* a=[tür,est,tuttu] */
 const bt=new Map();for(const x of a)(bt.get(x[0])||bt.set(x[0],[]).get(x[0])).push(x);
 let tq=0,tqh=0,lift=0,br=0,bb=0,cnt=0,e60=0,e60h=0,e70=0,e70h=0,e80=0,e80h=0;
 for(const [j,xs] of bt){if(xs.length<150)continue;const base=xs.reduce((s,x)=>s+x[2],0)/xs.length;xs.sort((x,y)=>y[1]-x[1]);const k=Math.ceil(xs.length*.2);
  let th=0;for(let i=0;i<k;i++){tq++;tqh+=xs[i][2];th+=xs[i][2];}lift+=(th/k-base)*k;
  for(const x of xs){br+=(x[1]-x[2])**2;bb+=(base-x[2])**2;cnt++;if(x[1]>=.6){e60++;e60h+=x[2];}if(x[1]>=.7){e70++;e70h+=x[2];}if(x[1]>=.8){e80++;e80h+=x[2];}}}
 return {tq,lift:tq?lift/tq:0,top20:tq?tqh/tq:0,skill:1-br/bb,cnt,e60,r60:e60?e60h/e60:null,e70,r70:e70?e70h/e70:null,e80,r80:e80?e80h/e80:null};}
const pc=v=>v==null?'-':(100*v).toFixed(1)+'%';
let out=['# Toplam başarı formülü karşılaştırması (zaman sıralı, sızıntısız)','',`Kayıt: ${M.n} maç, sabit protokoller (pencere ${M.win}), ${np} tahmin kaydı. Test: ${process.argv[4]||'2025-12-01'} sonrası; ikinci dönem: ${process.argv[5]||'2026-06-01'} sonrası. Her maçta tür başına en yüksek kestirimli protokol seçilir (kart gibi).`,'',
'Ölçüt: **Tabana göre artı** = her türde en yüksek kestirimli %20 seçimin gerçek isabeti eksi o türün sabit oranı (türler birleşik; formülün gerçekten ayırt edip etmediğini ölçer). **En yüksek %20** = her türün en yüksek kestirimli seçimlerinin %20\'sinde gerçek isabet (türler birleşik, ≥150 seçimli türler). **Beceri** = Brier skoru, türün sabit oranına göre (1=mükemmel, 0=oran kadar, <0 kötü). **≥%70 kestirim**: formülün %70 ve üstü dediği seçimlerin sayısı ve gerçekte tutma oranı.','',
'| Formül | Seçim | En yüksek %20 (tüm test) | Tabana göre artı (tüm / 1. / 2. dönem) | Beceri (tüm) | ≥%70 kestirim: sayı → gerçek | ≥%80: sayı → gerçek |','|---|---|---|---|---|---|---|'];
const sum={};
for(const f of names){const a=metr(res[f].all),h1=metr(res[f].half[0]),h2=metr(res[f].half[1]);sum[f]={a,h1,h2};
 out.push(`| ${f} | ${a.cnt} | ${pc(a.top20)} | ${(100*a.lift).toFixed(2)} / ${(100*h1.lift).toFixed(2)} / ${(100*h2.lift).toFixed(2)} puan | ${a.skill.toFixed(3)} | ${a.e70} → ${pc(a.r70)} | ${a.e80} → ${pc(a.r80)} |`);}
/* seçim: 1. dönemde en iyi (top20 + beceri sırası), 2. dönemde doğrula */
const rank=(k)=>names.slice().sort((x,y)=>sum[y][k].lift-sum[x][k].lift);
const pick=rank('h1')[0];
out.push('','**1. dönemde seçilen (tabana göre artı):** '+pick,`2. dönemde (görülmemiş): tabana göre artı ${(100*sum[pick].h2.lift).toFixed(2)} puan, beceri ${sum[pick].h2.skill.toFixed(3)}; şimdiki formül: ${(100*sum[names[0]].h2.lift).toFixed(2)} puan, beceri ${sum[names[0]].h2.skill.toFixed(3)}.`,'2. dönemde sıralama: '+rank('h2').slice(0,3).join(' > '));
/* türe göre kırılım (seçilen ve şimdiki) */
out.push('','## Tür başına (tüm test): seçilen formül ve şimdiki','| Tür | Seçim | Taban | Şimdiki en yüksek %20 | Seçilen en yüksek %20 |','|---|---|---|---|---|');
const per=(f,j)=>{const xs=res[f].all.filter(x=>x[0]===j).sort((a,b)=>b[1]-a[1]);if(xs.length<150)return null;const k=Math.ceil(xs.length*.2);return {n:xs.length,base:xs.reduce((s,x)=>s+x[2],0)/xs.length,top:xs.slice(0,k).reduce((s,x)=>s+x[2],0)/k};};
for(let j=0;j<NT;j++){const a=per(names[0],j),b=per(pick,j);if(a&&b)out.push(`| ${typeOf(j)} | ${a.n} | ${pc(a.base)} | ${pc(a.top)} | ${pc(b.top)} |`);}
const APP='8 Lig bazlı (Grup) + genel büzme(030)';
out.push('','**Uygulanan:** '+APP+' (büzme 10-120 arası fark gürültü düzeyinde; ortadaki 30 alındı, en iyi sayıya göre seçilmedi).','','## Uygulanan formülde kestirim ≥%70 olan seçimler, türe göre (test dönemi)','| Tür | Sayı | Gerçek tutma | Kestirim ort. |','|---|---|---|---|');
{const bt=new Map();for(const x of res[APP].all)if(x[1]>=.7)(bt.get(x[0])||bt.set(x[0],[]).get(x[0])).push(x);
 for(const [j,xs] of [...bt].sort((a,b)=>b[1].length-a[1].length))if(xs.length>=30)out.push(`| ${typeOf(j)} | ${xs.length} | ${pc(xs.reduce((s,x)=>s+x[2],0)/xs.length)} | ${pc(xs.reduce((s,x)=>s+x[1],0)/xs.length)} |`);}
fs.writeFileSync(process.argv[3],out.join('\n')+'\n');fs.writeFileSync(process.argv[3].replace(/\.md$/,'.json'),JSON.stringify({pick,sum},null,1));
console.log(out.slice(0,40).join('\n'));
