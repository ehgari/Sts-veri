/* TİT (Tam isabet takibi) keşfini tek başına çalıştırır ve sonucu yazar. Kullanım: node scripts/tit_test.js sts-data.json */
"use strict";
const fs=require("fs"),path=require("path"),{load}=require("./headless.js");
const A=load(path.join(__dirname,"..","index.html"));A.__ctx.HEADLESS=true;
const d=JSON.parse(fs.readFileSync(process.argv[2]||"sts-data.json","utf8"));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();A.GEN={ver:1,at:0,list:[],std:15};
(async()=>{const t0=Date.now(),cut=Date.now()-1461*864e5,rows=[];
 for(const m of A.uniqFinished){if(A.tOf(m)<cut||!A.htDone(m))continue;const T=A.tab(m);if(T[168]<A.WMIN||T[169]<A.WMIN)continue;rows.push(m);}
 rows.sort((a,b)=>A.tOf(a)-A.tOf(b));const nF=Math.floor(rows.length*.75),val=rows.length-nF,h2=Math.floor(val/2),tw=Date.now()-70*864e5,cutT=A.tOf(rows[nF-1]);
 const added=[];await A.titDiscover(rows,nF,h2,tw,cutT,new Set(),added);
 const G=A.GEN;console.log("satır",rows.length,"kur",nF,"doğrulama",val,"süre",Math.round((Date.now()-t0)/1000),"sn");console.log(JSON.stringify(G.tit));
 const pc=x=>(x*100).toFixed(1)+"%";
 for(const g of G.list.slice(0,12))console.log(g.code,g.t,"p",g.pf,"kapsam",g.sc,"pencere",g.w,"k",g.k,"| kur",pc(g.st[0]),"n",g.st[1],"v1",pc(g.st[2]),"n",g.st[3],"v2",pc(g.st[4]),"n",g.st[5],"| son10hf",pc(g.st[6]),"n",g.st[7],"taban",pc(g.st[8]));
 // tutarlılık: uygulama içi titPred, keşifle aynı kuralı verdiği maçlarda tam isabet oranı (örnek doğrulama)
 const g=G.list.find(x=>x.g==="TİT");if(g){let n=0,h=0;const L=rows.slice(nF);for(const m of L){const T=A.tab(m),pr=A.titPred(m,g,{m,T});if(!pr)continue;n++;const a=A.actOf(m);const o=new Int8Array(64);A.evalFast(pr,a,o,m);const v=o[g.t==="hs"?0:1];if(v===1)h++;}console.log("uygulama kodu ile yeniden ölçüm (doğrulama dönemi):",g.code,"n",n,"tam isabet",n?pc(h/n):"-");}
})();
process.on("exit",()=>{const L=A.GEN.list,by={};L.forEach(g=>{const k=g.g+"/"+g.t;by[k]=(by[k]||0)+1;});console.log("eklenen (tür bazında):",JSON.stringify(by));
 const fsL=L.filter(g=>g.g==="TİT"&&g.t==="fs").slice(0,3);fsL.forEach(g=>console.log("MS skor örnek",g.code,"kur",(g.st[0]*100).toFixed(1),"n",g.st[1],"v",(g.st[2]*100).toFixed(1),(g.st[4]*100).toFixed(1),"taban",(g.st[8]*100).toFixed(1)));});
