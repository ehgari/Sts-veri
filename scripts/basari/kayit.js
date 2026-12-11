/* Toplam başarı formülü testi 1/2: her biten maç için, o maçtan ÖNCEKİ veriyle üretilen sabit protokollerin
   (pencere 9) her türdeki tahmini ve tutup tutmadığını kaydeder. Sızıntı yok: buildPreds sadece maçtan öncekini kullanır.
   Kullanım: node scripts/basari/kayit.js sts-data.json kayit.json [pencere=9] [baslangic=2023-01-01] */
const {load}=require('../headless.js');const fs=require('fs');
const A=load(__dirname+'/../../index.html');const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const WIN=+(process.argv[4]||9),T0=Date.parse(process.argv[5]||'2023-01-01');
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
const L=A.uniqFinished.filter(m=>A.tOf(m)>=T0).sort((a,b)=>A.tOf(a)-A.tOf(b));
const ET=A.ET,CK=A.CK,o=new Int8Array(ET.length);
const bases=[],bi=new Map(),leagues=[],li=new Map();const id=(a,m,k)=>{if(!m.has(k)){m.set(k,a.length);a.push(k);}return m.get(k);};
let R=new Int32Array(7*12e6),np=0;/* 7 sütun: maçNo, gün, lig, protokol, tür, anahtar, tuttu */
const keys=[],ki=new Map();
L.forEach((m,mi)=>{const act=A.actOf(m),lg=id(leagues,li,A.leagueOf(m)||'?'),day=Math.floor(A.tOf(m)/864e5);
 A.buildPreds(m,WIN,false).forEach((pr,b)=>{A.evalFast(pr,act,o,m);
  for(let j=0;j<ET.length;j++){const r=o[j];if(r<0)continue;const t=ET[j];let k=CK[t]?A.keyOf(pr,t):'';
   {if((np+1)*7>R.length){const N=new Int32Array(R.length*2);N.set(R);R=N;}let q=np*7;R[q]=mi;R[q+1]=day;R[q+2]=lg;R[q+3]=id(bases,bi,b);R[q+4]=j;R[q+5]=id(keys,ki,k);R[q+6]=r;np++;}}});});
fs.writeFileSync(process.argv[3]+'.json',JSON.stringify({win:WIN,ET,bases,leagues,keys,n:L.length,np}));
fs.writeFileSync(process.argv[3]+'.bin',Buffer.from(R.buffer,0,np*28));
console.log('maç',L.length,'kayıt',np);
