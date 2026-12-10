/* "İki pencere uyumu" testi: aynı protokolün iki penceresi aynı MS skorunu veriyorsa tam skor tutuyor mu?
   Sızıntısız: maçlar zamana göre sıralı, eski %75 (kur) ve yeni %25 (doğrulama, iki yarı) ayrı sayılır; taban = aynı protokolün tüm maçlardaki tam skor oranı.
   Kullanım: node scripts/uyum_test.js sts-data.json */
"use strict";
const fs=require("fs"),path=require("path"),{load}=require("./headless.js");
const A=load(path.join(__dirname,"..","index.html"));A.__ctx.HEADLESS=true;
const d=JSON.parse(fs.readFileSync(process.argv[2]||"sts-data.json","utf8"));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
const C=A,FAMS=A.FAMS,mk=A.mkPred,comb=A.comb,capP=A.capP,ET=A.ET,leagueOf=A.leagueOf;
const INTL=/UEFA|Champions|Europa|Conference|World|Nations|Copa|Libertadores|Sudamericana|Euro |International|Friendl|AFC|CAF|CONCACAF|Cup Qual|Qualif/i;
const cut=Date.now()-1461*864e5;
let rows=A.uniqFinished.filter(m=>A.tOf(m)>=cut).sort((a,b)=>A.tOf(a)-A.tOf(b));
const nF=Math.floor(rows.length*.75),val=rows.length-nF,h2=nF+Math.floor(val/2);
const seg=i=>i<nF?0:i<h2?1:2;
const PAIRS=[[5,8],[4,6],[3,6],[6,9]],GR=["Hepsi","Ulusal lig","Uluslararası"];
const res={};
const o=new Int8Array(ET.length);
for(let i=0;i<rows.length;i++){
  const m=rows[i],T=A.tab(m);if(T[168]<3||T[169]<3)continue;const act=A.actOf(m),intl=INTL.test(leagueOf(m))?2:1;
  for(let p=0;p<C.NF0;p++){
    const cap=capP(T,p),pr={};
    const get=x=>{if(x>cap)return null;if(!(x in pr)){const c=comb(T,p,x);pr[x]=c?mk("",c,x):null;}return pr[x];};
    for(const [a,b] of PAIRS){
      const pa=get(a),pb=get(b);if(!pa||!pb)continue;
      const sa=A.pairs(pa,"fs"),sb=A.pairs(pb,"fs");if(!sa||!sb||!sa[1]||!sb[1])continue;
      // taban: pencere b'nin tam skor isabeti (tüm maçlar)
      A.evalFast(pb,act,o,m);const hb=o[1];
      const same=sa[1][0]===sb[1][0]&&sa[1][1]===sb[1][1];
      let hf=same?(sa[1][0]===act.fH&&sa[1][1]===act.fA?1:0):-1;
      for(const g of [0,intl]){const k=p+"|"+a+"|"+b+"|"+g,r=res[k]||(res[k]=[...Array(3)].map(()=>[0,0,0,0]));const q=r[seg(i)];
        if(hb>=0){q[2]++;q[3]+=hb;}if(hf>=0){q[0]++;q[1]+=hf;}}
    }
  }
}
// özet: aile × (a,b) × grup: ürün oranı / taban, kur ve iki doğrulama yarısı
const out=[];
for(const k in res){const [p,a,b,g]=k.split("|"),r=res[k];const f=x=>x[0]?x[1]/x[0]:NaN,t=x=>x[2]?x[3]/x[2]:NaN;
  out.push({fam:FAMS[+p],a:+a,b:+b,grup:GR[+g],n:r.map(x=>x[0]),kur:f(r[0]),v1:f(r[1]),v2:f(r[2]),tabanKur:t(r[0]),tabanV:(r[1][3]+r[2][3])/(r[1][2]+r[2][2]),nV:r[1][0]+r[2][0],hV:r[1][1]+r[2][1]});}
const pc=x=>isNaN(x)?"  - ":(x*100).toFixed(1).padStart(5)+"%";
console.log("maç:",rows.length,"kur:",nF,"doğrulama:",val);
for(const pr of PAIRS){for(const g of GR){
  const L=out.filter(x=>x.a===pr[0]&&x.b===pr[1]&&x.grup===g&&x.n[0]>=100&&x.nV>=60);
  const tot=L.reduce((s,x)=>[s[0]+x.nV,s[1]+x.hV],[0,0]);
  const ok=L.filter(x=>x.kur>x.tabanKur&&x.v1>x.tabanV&&x.v2>x.tabanV);
  console.log(`\n== ${pr[0]}=${pr[1]} · ${g}: ${L.length} aile, doğrulamada toplam ${tot[0]} maç, tam skor ${pc(tot[1]/tot[0])}; kur+iki yarıda tabanı geçen: ${ok.length}`);
  L.sort((x,y)=>Math.min(y.kur,y.v1,y.v2)-Math.min(x.kur,x.v1,x.v2)).slice(0,5).forEach(x=>console.log(`  ${x.fam.padEnd(9)} n[${x.n.join("/")}] kur ${pc(x.kur)} v1 ${pc(x.v1)} v2 ${pc(x.v2)} taban kur ${pc(x.tabanKur)} v ${pc(x.tabanV)}`));
}}
