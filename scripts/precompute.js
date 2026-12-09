/* GitHub Action: sabit protokollerin (1-9 × son 3-9) başarı sayımlarını her dönem için hazır hesaplar.
   Uygulamanın kendi kodu (index.html) kullanılır. Çıktı: pre/S-<dönem>-<pencere>.json, pre/C-<dönem>.json
   Kullanım: node scripts/precompute.js [sts-data.json] [çıktı klasörü] */
"use strict";
const fs = require("fs"), path = require("path");
const { load } = require("./headless.js");
const dataPath = process.argv[2] || "sts-data.json", outDir = process.argv[3] || "pre";
const A = load(path.join(__dirname, "..", "index.html"));
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
(async () => {
  const t0 = Date.now();
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  const now = Date.now(), cuts = A.PERIODS.map(p => now - p[2] * 864e5);
  const list = A.uniqFinished.filter(m => A.tOf(m) >= cuts[3]).sort((a, b) => A.tOf(a) - A.tOf(b));
  const cut = list.length ? A.tOf(list[list.length - 1]) : 0;
  const parts = [[], [], [], []]; list.forEach(m => parts[cuts.findIndex(x => A.tOf(m) >= x)].push(m));
  fs.mkdirSync(outDir, { recursive: true });
  const add = (dst, src) => { for (const lk in src) for (const b in src[lk]) for (const t in src[lk][b]) { const x = dst[lk] || (dst[lk] = {}), q = x[b] || (x[b] = {}), c = q[t] || (q[t] = [0, 0]); c[0] += src[lk][b][t][0]; c[1] += src[lk][b][t][1]; } };
  const C = [{}, {}, {}, {}], meta = { ver: A.PRE_VER, generated: d.generated, cut };
  for (const n of A.WINS) {
    const B = [];
    for (let pi = 0; pi < 4; pi++) B.push(await A.statsAdd({}, parts[pi], n, "fixed", true));
    const acc = {};
    for (let pi = 0; pi < 4; pi++) {
      add(acc, B[pi]);
      const per = A.PERIODS[pi][0], cnt = parts.slice(0, pi + 1).reduce((s, p) => s + p.length, 0);
      fs.writeFileSync(path.join(outDir, `S-${per}-${n}.json`), JSON.stringify({ ...meta, count: cnt, S: acc }));
      for (const lk in acc) for (const b in acc[lk]) for (const t in acc[lk][b]) if (!t.includes("|")) {
        const x = C[pi][lk] || (C[pi][lk] = {}), q = x[b] || (x[b] = {}); q[t] = acc[lk][b][t].slice(); }
    }
    console.log(`son ${n}: bitti (${Math.round((Date.now() - t0) / 1000)} sn)`);
  }
  A.PERIODS.forEach((p, pi) => fs.writeFileSync(path.join(outDir, `C-${p[0]}.json`), JSON.stringify({ ...meta, C: C[pi] })));
  fs.writeFileSync(path.join(outDir, "info.json"), JSON.stringify({ ...meta, matches: A.matches.length, measured: list.length, seconds: Math.round((Date.now() - t0) / 1000) }));
  console.log(`Hazır hesap: ${list.length} maç, ${Math.round((Date.now() - t0) / 1000)} sn`);
})().catch(e => { console.error(e); process.exit(1); });
