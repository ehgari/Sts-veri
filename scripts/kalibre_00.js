const {load}=require('/home/user/r/scripts/headless.js');const fs=require('fs');
const A=load('/home/user/r/index.html');const d=JSON.parse(fs.readFileSync('/tmp/sts-data.json','utf8'));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();
const CUT=Date.UTC(2025,10,6);
const ctx=A.__ctx;const ev=s=>ctx.eval?0:0;
const run=(s)=>require('vm').runInContext(s,ctx);
run(`globalThis.__cal=function(){const out=[];for(const m of uniqFinished){const t=tOf(m);if(t<Date.UTC(2023,0,1))continue;const cx={m,T:tab(m)};
 const r={t,z:(sc(m,"FT","H")===0&&sc(m,"FT","A")===0)?1:0,lg:{}};
 for(const per of ["10hf","6ay","1y","4y"]){const g=kLigP(cx,per);r.lg[per]=g?[g.gol,g["00"]]:null;}
 r.e5=kMean(cx,"EK","6ay",5,9,1);r.e5b=kMean(cx,"EK","1y",5,9,1);r.e5c=kMean(cx,"EK","4y",5,9,1);out.push(r);}return out;}`);
const out=ctx.__cal();fs.writeFileSync('/tmp/cal.json',JSON.stringify(out));console.log(out.length);
