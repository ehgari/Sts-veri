/* Yerel/Action testi: node scripts/alt_test.js sts-data.json gen.json [çıktı.json] -> alt protokol sayıları ve örnekler */
"use strict";
const fs=require("fs"),path=require("path"),{load}=require("./headless.js");
const A=load(path.join(__dirname,"..","index.html"));A.__ctx.HEADLESS=true;
const d=JSON.parse(fs.readFileSync(process.argv[2],"utf8")),j=JSON.parse(fs.readFileSync(process.argv[3],"utf8"));
A.matches=A.fdPackToMatches(d);A.parseAliases();A.buildAutoAlias();A.buildIndex();A.normGen(j.list);A.GEN={ver:1,at:j.at||0,list:j.list,std:j.std};A.genStd(A.GEN);
(async()=>{const t0=Date.now();await A.runAlt();const L=A.GEN.list.filter(g=>g.alt||g.uya);console.log("süre",Math.round((Date.now()-t0)/1000),"sn; alt+uy:",L.length);
 const k={};L.forEach(g=>{const n=g.alt?g.alt.k:"UYA";k[n]=(k[n]||0)+1});console.log(JSON.stringify(k));
 L.slice(0,12).forEach(g=>console.log(g.code,JSON.stringify(g.st)));
 if(process.argv[4])fs.writeFileSync(process.argv[4],JSON.stringify({at:A.GEN.at,std:A.GEN.std,list:A.GEN.list}));
})().catch(e=>{console.error(e);process.exit(1)});
