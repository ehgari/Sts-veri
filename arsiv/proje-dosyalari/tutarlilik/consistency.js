/* GitHub Action: TUTARLILIK ölçümü ve geriye dönük test.
   Her biten maç, sadece kendinden ÖNCEKİ veriyle (sızıntısız) tüm protokol × pencere × tür için tahmin edilir ve gerçek sonuçla karşılaştırılır.
   Çıktılar: cons.json (telefon indirir: son N gün protokol×tür×grup isabeti = tutarlılık), backtest.json + backtest.txt (gün gün test raporu).
   Kullanım: node scripts/consistency.js [sts-data.json] [gen.json] [cons.json] [backtest.json] */
"use strict";
const fs = require("fs"), path = require("path");
const { load } = require("./headless.js");
const dataPath = process.argv[2] || "sts-data.json", genPath = process.argv[3] || "gen.json", outCons = process.argv[4] || "cons.json", outBt = process.argv[5] || "backtest.json";
const LOOK = 62, TEST_DAYS = 10, TEST_LONG = 30, WIN = 28, MINN = 30, MINL = 12;   // kayıt günü; test günü; uzun test; tutarlılık penceresi; küresel min örnek; lig min örnek
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
const wil = (h, n, z = 1) => { if (!n) return 0; const p = h / n, z2 = z * z; return (p + z2 / (2 * n) - z * Math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))) / (1 + z2 / n); };
(async () => {
  const t0 = Date.now();
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  if (fs.existsSync(genPath)) { try { const j = JSON.parse(fs.readFileSync(genPath, "utf8")); if (Array.isArray(j.list)) { A.normGen(j.list); A.GEN = { ver: 1, at: j.at || 0, list: j.list }; } } catch (e) {} }
  const uf = A.uniqFinished, endT = A.tOf(uf[0]), DAY = 864e5;
  const day0 = Math.floor(endT / DAY);                       // son veri günü (UTC)
  const dayOf = m => Math.floor(A.tOf(m) / DAY);
  const L = uf.filter(m => dayOf(m) > day0 - LOOK).sort((a, b) => A.tOf(a) - A.tOf(b));
  const ET = A.ET, NT = ET.length, ids = new Map(), names = [];
  const idOf = c => { let i = ids.get(c); if (i === undefined) { i = names.length; ids.set(c, i); names.push(c); } return i; };
  const genCut = new Map(A.GEN.list.map(g => [g.code, g.cut ?? -Infinity]));
  const o = new Int8Array(NT), recs = [];
  for (let k = 0; k < L.length; k++) {
    const m = L[k], Am = A.actOf(m), seen = new Map(), t = A.tOf(m);
    for (const n of A.WINS) {
      let T = A.__ctx.tab(m); if (T[168] < 3 || T[169] < 3) break;
      const P = A.__ctx.buildPreds(m, n, true, true);
      P.forEach((pr, b) => { if (seen.has(b)) return; seen.set(b, 1);
        if (/-\d+$/.test(b) && t <= (genCut.get(b) ?? Infinity)) return;
        A.evalFast(pr, Am, o, m);
        for (let j = 0; j < NT; j++) if (o[j] >= 0) { (seen.rec || (seen.rec = [])).push(idOf(b) * NT + j, o[j]); }
      });
    }
    if (seen.rec) recs.push({ day: dayOf(m), lg: A.leagueOf(m), r: seen.rec });
  }
  console.log(`kayıt: ${L.length} maç, ${recs.length} tahminli, ${names.length} protokol, ${Math.round((Date.now() - t0) / 1000)} sn`);
  // gün başına sayım: day -> {"*":Map(key->[h,t]), lg:Map}
  const perDay = new Map();
  for (const r of recs) { let pd = perDay.get(r.day); if (!pd) perDay.set(r.day, pd = new Map());
    const add = g => { let mp = pd.get(g); if (!mp) pd.set(g, mp = new Map()); for (let i = 0; i < r.r.length; i += 2) { let c = mp.get(r.r[i]); if (!c) mp.set(r.r[i], c = [0, 0]); c[1]++; c[0] += r.r[i + 1]; } };
    add("*"); if (r.lg) add(r.lg); }
  const sumWin = (dEnd, w) => { const S = new Map(); for (let x = dEnd - w; x < dEnd; x++) { const pd = perDay.get(x); if (!pd) continue;
    pd.forEach((mp, g) => { let G = S.get(g); if (!G) S.set(g, G = new Map()); mp.forEach((c, k) => { let q = G.get(k); if (!q) G.set(k, q = [0, 0]); q[0] += c[0]; q[1] += c[1]; }); }); } return S; };
  // ---- cons.json: son WIN gün (bugüne dek), telefon tutarlılık için kullanır
  const S = sumWin(day0 + 1, WIN), CONS = {};
  S.forEach((G, g) => { const out = {}; G.forEach((c, k) => { if (c[1] < (g === "*" ? 5 : MINL)) return; const code = names[Math.floor(k / NT)], t = ET[k % NT]; (out[code] || (out[code] = {}))[t] = [c[0], c[1]]; }); if (Object.keys(out).length) CONS[g] = out; });
  const dstr = x => new Date(x * DAY).toISOString().slice(0, 10);
  fs.writeFileSync(outCons, JSON.stringify({ ver: 1, asOf: dstr(day0), win: WIN, minN: MINN, minL: MINL, built: new Date().toISOString(), S: CONS }));
  // ---- yürüyen test: her gün D, yalnızca D'den önceki W günle seçim, D maçlarında gerçek sonuç
  const pick = (r, G, Lg, mode) => {   // bir maç için tür -> en tutarlı protokol
    const best = {};
    for (let i = 0; i < r.r.length; i += 2) { const k = r.r[i], j = k % NT, res = r.r[i + 1];
      const gl = Lg && Lg.get(k), gg = G.get(k); let c = null, src = "";
      if (gl && gl[1] >= MINL) { c = gl; src = "L"; } else if (gg && gg[1] >= MINN) { c = gg; src = "G"; } else continue;
      const sc = mode === "wil" ? wil(c[0], c[1]) : mode === "raw" ? c[0] / c[1] : (c[0] + 0.1 * 5) / (c[1] + 5);
      if (!best[j] || sc > best[j].sc) best[j] = { sc, res, c, k, src }; }
    return best; };
  const runTest = (nDays, w, mode) => {
    const st = {}, perDayRes = {};
    for (let di = 0; di < nDays; di++) { const D = day0 - di, S2 = sumWin(D, w), Gg = S2.get("*") || new Map(), rows = recs.filter(r => r.day === D);
      for (const r of rows) { const b = pick(r, Gg, r.lg ? S2.get(r.lg) : null, mode);
        // aday ortalaması (taban): tüm adayların ortalama isabeti
        const base = {}; for (let i = 0; i < r.r.length; i += 2) { const j = r.r[i] % NT; (base[j] || (base[j] = [0, 0]))[0] += r.r[i + 1]; base[j][1]++; }
        for (const j in b) { const t = ET[j], x = st[t] || (st[t] = { n: 0, h: 0, base: 0, bn: 0, bands: {}, days: {}, lg: {} });
          x.n++; x.h += b[j].res; x.base += base[j][0] / base[j][1]; 
          const dd = x.days[dstr(D)] || (x.days[dstr(D)] = [0, 0]); dd[1]++; dd[0] += b[j].res;
          const p = b[j].c[0] / b[j].c[1], bk = p >= .85 ? "85+" : p >= .7 ? "70-85" : p >= .5 ? "50-70" : p >= .3 ? "30-50" : "<30";
          const bd = x.bands[bk] || (x.bands[bk] = [0, 0]); bd[1]++; bd[0] += b[j].res;
          if (r.lg) { const lg = x.lg[r.lg] || (x.lg[r.lg] = [0, 0]); lg[1]++; lg[0] += b[j].res; } } } }
    return st; };
  const rep = { asOf: dstr(day0), lookDays: LOOK, matches: L.length, withPred: recs.length, protocols: names.length, win: WIN, tests: {} };
  // pencere/yöntem karşılaştırması (10 gün): en iyi çıkan seçilir
  const trials = []; for (const w of [7, 14, 21, 28, 42, 52]) for (const mode of ["wil", "raw", "shr"]) { const st = runTest(TEST_DAYS, w, mode), tot = { n: 0, h: 0, base: 0 };
    // karşılaştırma ölçütü: tür başına (isabet - taban) ağırlıklı ortalama lift
    
    for (const t in st) { tot.n += st[t].n; tot.h += st[t].h; tot.base += st[t].base; } trials.push({ w, mode, n: tot.n, rate: tot.h / tot.n, base: tot.base / tot.n, lift: (tot.h - tot.base) / tot.n }); }
  rep.trials = trials;
  const bestT = trials.slice().sort((a, b) => b.lift - a.lift)[0]; rep.chosen = { w: bestT.w, mode: bestT.mode };
  rep.tests.d10 = runTest(TEST_DAYS, bestT.w, bestT.mode); rep.tests.d28 = runTest(TEST_LONG, bestT.w, bestT.mode);
  fs.writeFileSync(outBt, JSON.stringify(rep));
  const f1 = x => (x * 100).toFixed(1), tx = [`Tutarlılık testi · veri sonu ${rep.asOf} · ${rep.matches} maç (son ${LOOK} gün), ${rep.protocols} protokol`, `Seçim: son ${bestT.w} gün, yöntem ${bestT.mode} (en iyi çıkan); her gün yalnız o günden ÖNCEKİ veriyle`, ""];
  for (const [k, ttl] of [["d10", `SON ${TEST_DAYS} GÜN`], ["d28", `SON ${TEST_LONG} GÜN`]]) { tx.push(`== ${ttl} (tür: seçilen maç, isabet%, ortalama protokol%, %85+ bölmesi)`);
    for (const t of Object.keys(rep.tests[k]).sort((a, b) => rep.tests[k][b].h / rep.tests[k][b].n - rep.tests[k][a].h / rep.tests[k][a].n)) { const x = rep.tests[k][t], b85 = x.bands["85+"];
      tx.push(`${t.padEnd(5)} ${String(x.n).padStart(5)} maç  %${f1(x.h / x.n)}  taban %${f1(x.base / x.n)}  ${b85 ? "85+ bölme: " + b85[0] + "/" + b85[1] : ""}`); } tx.push(""); }
  fs.writeFileSync(outBt.replace(/\.json$/, ".txt"), tx.join("\n"));
  console.log(`bitti ${Math.round((Date.now() - t0) / 1000)} sn`);
})().catch(e => { console.error(e); process.exit(1); });
