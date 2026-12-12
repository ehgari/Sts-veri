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
  const all = A.periodList("auto");
  const forward = all.length ? (A.tOf(all[0]) + now) / 2 : now;
  const cut = list.length ? A.tOf(list[list.length - 1]) : 0;
  // 16.2: 6 dilim (35,70,182,365,730,1461 gün); ileri test = dönemin son yarısı (10w:0, 1y:0-2, 2y:0-3, 4y:0-4)
  const bd = [35, 70, 182, 365, 730, 1461].map(d => now - d * 864e5), parts = [[], [], [], [], [], []]; list.forEach(m => parts[bd.findIndex(x => A.tOf(m) >= x)].push(m));
  const PM = [[1, 0], [3, 2], [4, 3], [5, 4]];
  fs.mkdirSync(outDir, { recursive: true });
  const add = (dst, src, fwd) => { for (const lk in src) for (const b in src[lk]) for (const t in src[lk][b]) { const x = dst[lk] || (dst[lk] = {}), q = x[b] || (x[b] = {}), c = q[t] || (q[t] = [0, 0, 0, 0]), a = src[lk][b][t]; c[0] += a[0]; c[1] += a[1]; if (fwd) { c[2] += a[0]; c[3] += a[1]; } } };
  const meta = { ver: A.PRE_VER, generated: d.generated, cut };
  for (const n of A.WINS) {
    const B = [];
    for (let bi = 0; bi < 6; bi++) B.push(await A.statsAdd({}, parts[bi], n, "fixed", true));
    for (let pi = 0; pi < 4; pi++) {
      const acc = {}; for (let bi = 0; bi <= PM[pi][0]; bi++) add(acc, B[bi], bi <= PM[pi][1]);
      const per = A.PERIODS[pi][0], cnt = parts.slice(0, PM[pi][0] + 1).reduce((s, p) => s + p.length, 0);
      fs.writeFileSync(path.join(outDir, `S-${per}-${n}.json`), JSON.stringify({ ...meta, count: cnt, S: acc }));
    }
    const fullStats = await A.statsAdd({}, all, n, "fixed", true, null, forward);
    fs.writeFileSync(path.join(outDir, `S-auto-${n}.json`), JSON.stringify({ ...meta, count: all.length, S: fullStats }));
    console.log(`son ${n}: bitti (${Math.round((Date.now() - t0) / 1000)} sn)`);
  }
  fs.writeFileSync(path.join(outDir, "info.json"), JSON.stringify({ ...meta, matches: A.matches.length, measured: list.length, seconds: Math.round((Date.now() - t0) / 1000) }));
  console.log(`Hazır hesap: ${list.length} maç, ${Math.round((Date.now() - t0) / 1000)} sn`);
})().catch(e => { console.error(e); process.exit(1); });
