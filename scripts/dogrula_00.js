/* 0-0 ürünleri uygulamanın kendi koduyla gerçek veride: kaç maçta tetiklendi, kaçı 0-0 bitti (test dönemi: KP_CUT sonrası, iki yarı). Kullanım: node scripts/dogrula_00.js sts-data.json */
const {load}=require('./headless.js');const fs=require('fs');
const A=load(__dirname+'/../index.html');const d=JSON.parse(fs.readFileSync(process.argv[2]||'sts-data.json','utf8'));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
const CUT=Date.UTC(2025,10,6),ms=A.uniqFinished.filter(m=>A.tOf(m)>=Date.UTC(2023,0,1)).sort((a,b)=>A.tOf(a)-A.tOf(b));
const te=ms.filter(m=>A.tOf(m)>=CUT),mid=A.tOf(te[te.length>>1]),wk=(A.tOf(te[te.length-1])-CUT)/6048e5;
const P=A.KPDATA.filter(p=>p.k==='MSskor'&&p.cl==='0-0'),is00=m=>A.__ctx.eval?0:0;
const sc=(m,a,b)=>require('vm').runInContext(`sc(${JSON.stringify(0)},0,0)`,A.__ctx);
require('vm').runInContext(`globalThis.__z=m=>sc(m,"FT","H")===0&&sc(m,"FT","A")===0`,A.__ctx);
const z=A.__ctx.__z;let tb=[0,0];te.forEach(m=>{tb[1]++;if(z(m))tb[0]++});
console.log(`taban: %${(100*tb[0]/tb[1]).toFixed(1)} (${tb[1]} maç, ${wk.toFixed(0)} hf)`);
for(const p of P){const r=[[0,0],[0,0],[0,0]];for(const m of te){const cx={m,T:A.tab(m)};let f=false;try{f=A.kFire(cx,p)}catch(e){}if(f){const i=A.tOf(m)<mid?0:1;r[i][0]++;r[2][0]++;if(z(m)){r[i][1]++;r[2][1]++}}}
 const pc=a=>a[0]?Math.round(100*a[1]/a[0]):'-';console.log(p.c.padEnd(14),'tetik',r[2][0],'=',(r[2][0]/wk).toFixed(2)+'/hf','isabet %'+pc(r[2]),'| y1 %'+pc(r[0])+' ('+r[0][0]+') y2 %'+pc(r[1])+' ('+r[1][0]+')');}
