/* Geriye dönük test (sızıntısız: ürünler KP_CUT'tan (2025-11-06) önceki veriyle kuruldu; burada sadece KP_CUT sonrası maçlar).
   Pencereler: dün, son 7 gün, son 90 gün. Ürün başına tetik/isabet ve türün tabanı. İleri-dönem hesabı yok.
   Kullanım: node scripts/geriye_test.js sts-data.json "IYMS:2/1,IYMS:1/2,IYMS:X/X,IYAU:0.5A" [çıktı.md] */
const {load}=require('./headless.js');const fs=require('fs'),vm=require('vm');
const A=load(__dirname+'/../index.html');const d=JSON.parse(fs.readFileSync(process.argv[2]||'sts-data.json','utf8'));
const want=(process.argv[3]||'').split(',').filter(Boolean);
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
vm.runInContext(`globalThis.__hit=function(m,k,cl){const r=(a,b)=>a>b?"1":a<b?"2":"X";let fh=sc(m,"FT","H"),fa=sc(m,"FT","A"),hh=sc(m,"HT","H"),ha=sc(m,"HT","A");
 if(k==="MS")return r(fh,fa)===cl;if(k==="IYS")return hh===null?null:r(hh,ha)===cl;if(k==="IYMS")return hh===null?null:r(hh,ha)===cl[0]&&r(fh,fa)===cl[2];
 if(k==="IYMSskor")return hh===null?null:cl===hh+"-"+ha+"/"+fh+"-"+fa;if(k==="MSskor")return cl===fh+"-"+fa;if(k==="IYskor")return hh===null?null:cl===hh+"-"+ha;
 let t=k==="IYAU"?(hh===null?null:hh+ha):fh+fa;if(t===null)return null;let L=parseFloat(cl);return cl.endsWith("Ü")?t>L:t<L;}`,A.__ctx);
const hit=A.__ctx.__hit,CUT=Date.UTC(2025,10,6),DAY=864e5;
const all=A.uniqFinished.filter(m=>A.tOf(m)>=CUT&&hit(m,'IYS','1')!==null).sort((a,b)=>A.tOf(a)-A.tOf(b));
const cnt={};all.forEach(m=>{const g=Math.floor(A.tOf(m)/DAY)*DAY;cnt[g]=(cnt[g]||0)+1});const day0=Math.max(...Object.keys(cnt).filter(g=>cnt[g]>=20).map(Number)); /* son 'dolu' gün = dün */
const W=[['Dün',day0,day0+DAY],['Son 7 gün',day0-6*DAY,day0+DAY],['Son 90 gün',day0-89*DAY,day0+DAY]];
const cxs=all.map(m=>({m,T:A.tab(m)}));const out=['# Geriye dönük test (sızıntısız, KP_CUT sonrası)','Son maç günü: '+new Date(day0).toISOString().slice(0,10),''];
for(const w of want){const [k,cl]=w.split(':');out.push('## '+k+' '+cl,'| Ürün | '+W.map(x=>x[0]).join(' | ')+' |','|---|---|---|---|');
 const base=W.map(([n,a,b])=>{let s=cxs.filter(c=>A.tOf(c.m)>=a&&A.tOf(c.m)<b);let h=s.filter(c=>hit(c.m,k,cl)).length;return [s.length,h];});
 out.push('| Taban (tüm maç) | '+base.map(([n,h])=>n?`%${(100*h/n).toFixed(1)} (${h}/${n})`:'-').join(' | ')+' |');
 for(const p of A.KPDATA){if(p.k!==k||p.cl!==cl)continue;
  const cells=W.map(([n,a,b])=>{let f=0,h=0;for(const c of cxs){const t=A.tOf(c.m);if(t<a||t>=b)continue;let ok=false;try{ok=A.kFire(c,p)}catch(e){}if(!ok)continue;f++;if(hit(c.m,k,cl))h++;}return f?`%${(100*h/f).toFixed(1)} (${h}/${f})`:'tetik yok';});
  out.push(`| ${p.c} | ${cells.join(' | ')} |`);}
 out.push('');}
fs.writeFileSync(process.argv[4]||'/dev/stdout',out.join('\n')+'\n');
/* Tüm ürünler: ürünün kendi açıkladığı başarı (min(Y1,Y2)) bandına göre, pencerede gerçek isabet */
if(process.argv[5]==='hepsi'){const B=[[70,101],[60,70],[50,60],[0,50]],R=W.map(()=>B.map(()=>[0,0]));
 for(const p of A.KPDATA){if(p.g==='UY'||!p.st)continue;const s=Math.min(p.st[0],p.st[1]),bi=B.findIndex(([a,b])=>s>=a&&s<b);
  for(const c of cxs){const t=A.tOf(c.m);let ok=null;for(let wi=0;wi<W.length;wi++){if(t<W[wi][1]||t>=W[wi][2])continue;if(ok===null){ok=false;try{ok=A.kFire(c,p)}catch(e){}}if(!ok)break;const h=hit(c.m,p.k,p.cl);if(h===null)continue;R[wi][bi][0]++;if(h)R[wi][bi][1]++;}}}
 const o=['','## Tüm ürünler, açıklanan başarı bandına göre gerçek isabet (tetik başına; aynı maçta çok ürün sayılır)','| Band | '+W.map(x=>x[0]).join(' | ')+' |','|---|---|---|---|'];
 B.forEach((b,i)=>o.push(`| açıklanan %${b[0]}-${b[1]>100?100:b[1]} | `+R.map(r=>r[i][0]?`%${(100*r[i][1]/r[i][0]).toFixed(1)} (${r[i][1]}/${r[i][0]})`:'-').join(' | ')+' |'));
 fs.appendFileSync(process.argv[4],o.join('\n')+'\n');}
