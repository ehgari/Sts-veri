/* "İki pencere uyumu" YIL YIL testi (son 12 ay, 12-24 ay, 24-36 ay, 36-48 ay ayrı): aynı protokolün iki penceresi aynı MS skorunu veriyorsa tam skor tutuyor mu?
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
const now=Date.now(),seg=i=>{const y=Math.floor((now-A.tOf(rows[i]))/(365*864e5));return Math.min(3,y);}; // 0=son 12 ay, 1=12-24 ay önce, 2, 3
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
      for(const g of [0,intl]){const k=p+"|"+a+"|"+b+"|"+g,r=res[k]||(res[k]=[...Array(4)].map(()=>[0,0,0,0]));const q=r[seg(i)];
        if(hb>=0){q[2]++;q[3]+=hb;}if(hf>=0){q[0]++;q[1]+=hf;}}
    }
  }
}
// özet: (a=b) × grup × yıl: tüm ailelerin toplamı
const pc=x=>isNaN(x)?"  - ":(x*100).toFixed(1).padStart(5)+"%";
const YN=["son 12 ay","12-24 ay önce","24-36 ay önce","36-48 ay önce"];
console.log("maç:",rows.length,"(yıllar bugünden geriye 12'şer ay)");
for(const pr of PAIRS){for(let g=0;g<3;g++){
  console.log(`\n== ${pr[0]}=${pr[1]} · ${GR[g]}: 19 ailenin toplamı; uyum n / tam skor % / taban % / tabanı geçen aile (n≥30)`);
  for(let y=0;y<4;y++){let n=0,h=0,tn=0,th=0,beat=0,fam=0;
    for(let p=0;p<C.NF0;p++){const r=res[p+"|"+pr[0]+"|"+pr[1]+"|"+g];if(!r)continue;const q=r[y];n+=q[0];h+=q[1];tn+=q[2];th+=q[3];if(q[0]>=30){fam++;if(q[1]/q[0]>q[3]/q[2])beat++;}}
    console.log(`  ${YN[y].padEnd(14)} n ${String(n).padStart(6)} · tam skor ${pc(h/n)} · taban ${pc(th/tn)} · fark ${((h/n-th/tn)*100).toFixed(1).padStart(5)} puan · tabanı geçen ${beat}/${fam}`);}
}}
