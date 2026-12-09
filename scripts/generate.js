/* GitHub Action: üreteçlerin (10FLT, 11EN6, 12UYM, 13KRM) günlük ağır taraması. Uygulamanın kendi kodu (index.html) kullanılır.
   Önceki gen.json (varsa) okunur, yeni ürünler eklenir, gen.json yazılır; telefon bunu indirir ve çevrimdışı kullanır.
   Kullanım: node scripts/generate.js [sts-data.json] [gen.json] */
"use strict";
const fs = require("fs"), path = require("path");
const { load } = require("./headless.js");
const dataPath = process.argv[2] || "sts-data.json", out = process.argv[3] || "gen.json";
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
(async () => {
  const t0 = Date.now();
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  if (fs.existsSync(out)) { try { const j = JSON.parse(fs.readFileSync(out, "utf8")); if (Array.isArray(j.list)) A.GEN = { ver: 1, at: j.at || 0, list: j.list }; } catch (e) {} }
  const before = A.GEN.list.length;
  await A.runGen(true);
  const G = A.GEN;
  fs.writeFileSync(out, JSON.stringify({ at: G.at, last: G.last, list: G.list }));
  console.log(`Üretim: önce ${before}, şimdi ${G.list.length} (${G.last}), ${Math.round((Date.now() - t0) / 1000)} sn`);
})().catch(e => { console.error(e); process.exit(1); });
