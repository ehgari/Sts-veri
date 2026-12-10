/* Keşif ürünleri (DN/DA/DNDA/AĞ/AĞK/KŞ) uygulamanın kendi koduyla gerçek veride: test döneminde (KP_CUT sonrası, iki yarı) tetik sayısı ve isabet.
   Kullanım: node scripts/dogrula_kp.js sts-data.json [grup,grup...] */
const {load}=require('./headless.js');const fs=require('fs'),vm=require('vm');
const A=load(__dirname+'/../index.html');const d=JSON.parse(fs.readFileSync(process.argv[2]||'sts-data.json','utf8'));
const only=(process.argv[3]||'').split(',').filter(Boolean);
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
vm.runInContext(`globalThis.__hit=function(m,k,cl){const r=(a,b)=>a>b?"1":a<b?"2":"X";let fh=sc(m,"FT","H"),fa=sc(m,"FT","A"),hh=sc(m,"HT","H"),ha=sc(m,"HT","A");
 if(k==="MS")return r(fh,fa)===cl;if(k==="IYS")return hh===null?null:r(hh,ha)===cl;if(k==="IYMS")return hh===null?null:r(hh,ha)===cl[0]&&r(fh,fa)===cl[2];
 if(k==="MSskor")return cl===fh+"-"+fa;if(k==="IYskor")return hh===null?null:cl===hh+"-"+ha;
 let t=k==="IYAU"?(hh===null?null:hh+ha):fh+fa;if(t===null)return null;let L=parseFloat(cl);return cl.endsWith("Ü")?t>L:t<L;}`,A.__ctx);
const hit=A.__ctx.__hit,CUT=Date.UTC(2025,10,6);
const te=A.uniqFinished.filter(m=>A.tOf(m)>=CUT).sort((a,b)=>A.tOf(a)-A.tOf(b)),mid=A.tOf(te[te.length>>1]),wk=(A.tOf(te[te.length-1])-CUT)/6048e5;
const cxs=te.map(m=>({m,T:A.tab(m)}));
for(const p of A.KPDATA){if(only.length&&!only.includes(p.g))continue;const r=[[0,0],[0,0]];
 cxs.forEach(cx=>{let f=false;try{f=A.kFire(cx,p)}catch(e){}if(!f)return;let h=hit(cx.m,p.k,p.cl);if(h===null)return;let i=A.tOf(cx.m)<mid?0:1;r[i][0]++;if(h)r[i][1]++;});
 const pc=a=>a[0]?Math.round(100*a[1]/a[0]):'-';
 console.log(p.c.padEnd(26),'tetik',(r[0][0]+r[1][0]),((r[0][0]+r[1][0])/wk).toFixed(1)+'/hf','uyg %'+pc(r[0])+'('+r[0][0]+') / %'+pc(r[1])+'('+r[1][0]+')','| keşif %'+p.st[0]+' / %'+p.st[1]+' taban %'+p.st[6]);}
