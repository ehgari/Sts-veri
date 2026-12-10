/* "Tam isabet ihtimali" eşiği testi (sızıntısız, ileriye doğru): her maçta protokol başarıları SADECE o maçtan önceki maçlarla sayılır.
   En başarılı protokol (19 aile, pencere 9) skoru + aynı skoru veren protokol sayısı k. Kutular: (başarı eşiği, k) -> kaç maçta çıkar, tam skor isabeti.
   Kullanım: node scripts/tam_esik.js sts-data.json */
"use strict";
const fs=require("fs"),path=require("path"),{load}=require("./headless.js");
const A=load(path.join(__dirname,"..","index.html"));A.__ctx.HEADLESS=true;
const d=JSON.parse(fs.readFileSync(process.argv[2]||"sts-data.json","utf8"));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
const cut=Date.now()-1461*864e5;
const rows=A.uniqFinished.filter(m=>A.tOf(m)>=cut).sort((a,b)=>A.tOf(a)-A.tOf(b));
const start=Math.floor(rows.length*.5);   // ilk yarı ısınma (sadece sayaç), ikinci yarı ölçüm
const cnt=[...Array(A.NF0)].map(()=>[0,0]),out=[];
for(let i=0;i<rows.length;i++){
  const m=rows[i],T=A.tab(m);if(T[168]<3||T[169]<3)continue;const act=A.actOf(m);if(!act.fok)continue;
  const pr=[];
  for(let p=0;p<A.NF0;p++){const x=Math.min(9,A.capP(T,p));if(x<3)continue;const c=A.comb(T,p,x);if(!c)continue;const q=A.mkPred("",c,x),P=A.pairs(q,"fs");if(!P||!P[1])continue;pr.push([p,P[1]]);}
  if(i>=start&&pr.length){
    let best=null;for(const [p,s] of pr){const c=cnt[p];if(c[1]<100)continue;const r=c[0]/c[1];if(!best||r>best.r)best={r,s};}
    if(best){const k=pr.filter(([p,s])=>s[0]===best.s[0]&&s[1]===best.s[1]).length;out.push([best.r*100,k,best.s[0]===act.fH&&best.s[1]===act.fA?1:0]);}
  }
  for(const [p,s] of pr){cnt[p][1]++;if(s[0]===act.fH&&s[1]===act.fA)cnt[p][0]++;}
}
const N=out.length,base=out.reduce((s,x)=>s+x[2],0)/N;
console.log("ölçülen maç",N,"· hepsinde en iyi protokolün tam skoru %"+(base*100).toFixed(1));
const pc=x=>(x*100).toFixed(1).padStart(5)+"%";
console.log("başarı eşiği × k (aynı skoru veren protokol sayısı ≥ k): çıkış payı / isabet / n");
for(const th of [0,10,10.5,10.8,11]){let line=("başarı≥"+th).padEnd(10);
  for(const k of [6,8,10,12,14,16]){const L=out.filter(x=>x[0]>=th&&x[1]>=k),n=L.length,h=L.reduce((s,x)=>s+x[2],0);line+=` | k≥${k}: ${n?(n/N*100).toFixed(0).padStart(3)+"% "+pc(h/n)+" n"+n:"  -"}`;}
  console.log(line);}
