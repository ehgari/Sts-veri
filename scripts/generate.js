/* GitHub Action: üreteçlerin (10FLT, 11ENO6, 11ENX6, 12UYO, 12UYX, 13KRM) günlük ağır taraması. Uygulamanın kendi kodu (index.html) kullanılır.
   Önceki gen.json (varsa) okunur, yeni ürünler eklenir, gen.json yazılır; telefon bunu indirir ve çevrimdışı kullanır.
   Kullanım: node scripts/generate.js [sts-data.json] [gen.json] [pre klasörü] */
"use strict";
const fs = require("fs"), path = require("path"), crypto = require("node:crypto");
const { load } = require("./headless.js");
const dataPath = process.argv[2] || "sts-data.json", out = process.argv[3] || "gen.json", preDir = process.argv[4] || "pre";
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
(async () => {
  const t0 = Date.now();
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  if (fs.existsSync(out)) { try { const j = JSON.parse(fs.readFileSync(out, "utf8")); if (Array.isArray(j.list)) { A.normGen(j.list); A.GEN = { ...j, ver: 1 }; } } catch (e) {} }   // eski adlar (11EN6, 12UYM, M...) yeni adlara
  A.genStd(A.GEN);   // eski ürünler normalize edilir, eksik keşif ürünleri eklenir
  const before = A.GEN.list.length;
  const fingerprint = () => crypto.createHash("sha256")
    .update(JSON.stringify(d.rows))
    .update(JSON.stringify(A.GEN.list))
    .update(fs.readFileSync(path.join(__dirname, "..", "index.html")))
    .digest("hex");
  if (!process.env.SKIP_GEN && A.GEN.inputHash !== fingerprint()) {
    await A.runGen(true);
    A.GEN.inputHash = fingerprint();
  }
  const G = A.GEN;
  const fresh = [];
  // 14.5: üretilmişlerin başarı sayımları da hazır (telefon sadece sonradan biten maçları ekler): pre/G-<dönem>.json
  const now = Date.now(), cuts = A.PERIODS.map(p => now - p[2] * 864e5);
  const list = A.uniqFinished.filter(m => A.tOf(m) >= cuts[3]).sort((a, b) => A.tOf(a) - A.tOf(b)), cut = list.length ? A.tOf(list[list.length - 1]) : 0;
  const bd = [35, 70, 182, 365, 730, 1461].map(d => now - d * 864e5), parts = [[], [], [], [], [], []]; list.forEach(m => parts[bd.findIndex(x => A.tOf(m) >= x)].push(m));
  const PM = [[1, 0], [3, 2], [4, 3], [5, 4]];
  const add = (dst, src, fwd) => { for (const lk in src) for (const b in src[lk]) for (const t in src[lk][b]) { const x = dst[lk] || (dst[lk] = {}), q = x[b] || (x[b] = {}), c = q[t] || (q[t] = [0, 0, 0, 0]), a = src[lk][b][t]; c[0] += a[0]; c[1] += a[1]; if (fwd) { c[2] += a[0]; c[3] += a[1]; } } };
  fs.mkdirSync(preDir, { recursive: true });
  const B = []; for (let bi = 0; bi < 6; bi++) B.push(await A.statsAdd({}, parts[bi], 9, "gen", true));
  for (let pi = 0; pi < 4; pi++) { const acc = {}; for (let bi = 0; bi <= PM[pi][0]; bi++) add(acc, B[bi], bi <= PM[pi][1]); const per = A.PERIODS[pi][0];
    const dest = path.join(preDir, `G-${per}.json`);
    fs.writeFileSync(dest + ".tmp", JSON.stringify({ ver: A.PRE_VER, generated: d.generated, gat: G.at, cut, count: parts.slice(0, PM[pi][0] + 1).reduce((s, p) => s + p.length, 0), S: acc }));
    fresh.push(dest);
  }
  const all = A.periodList("auto");
  const forward = all.length ? (A.tOf(all[0]) + now) / 2 : now;
  const fullStats = await A.statsAdd({}, all, 9, "gen", true, null, forward);
  const fullPath = path.join(preDir, "G-auto.json");
  fs.writeFileSync(fullPath + ".tmp", JSON.stringify({ ver: A.PRE_VER, generated: d.generated, gat: G.at, cut, count: all.length, S: fullStats }));
  fresh.push(fullPath);
  fs.writeFileSync(out + ".tmp", JSON.stringify({ at: G.at, last: G.last, std: G.std, list: G.list, inputHash: G.inputHash }));
  for (const dest of fresh) fs.renameSync(dest + ".tmp", dest);
  fs.renameSync(out + ".tmp", out);
  const release = path.join(preDir, "release.json");
  fs.writeFileSync(release + ".tmp", JSON.stringify({ ver: A.PRE_VER, at: G.at, generated: d.generated }));
  fs.renameSync(release + ".tmp", release);
  console.log(`Üretim: önce ${before}, şimdi ${G.list.length} (${G.last}), ${Math.round((Date.now() - t0) / 1000)} sn`);
})().catch(e => { console.error(e); process.exit(1); });
