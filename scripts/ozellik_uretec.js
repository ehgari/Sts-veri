/* ÖZ üreteci (sonuç profili denklemi) — GitHub Actions.
   Her tür × her sonuç (tüm skorlar, İY/MS dönüşleri, 1X2, İYS, 0-0, üst/alt çizgileri) için: o sonucun gerçekleştiği TÜM maçlardan lojistik denklem öğrenir,
   ortak değerleri (profil) çıkarır, ileri testte (en yeni %15, hiç kullanılmamış) ölçer. Zayıfsa "zayıf" işaretler AMA yine ürün üretir.
   Etken azalt/çoğalt: 3 etken kümesi (A: özet+lig, B: 9. pencere+özet, C: hepsi) denenir, doğrulamada en iyisi seçilir.
   Çıktı: gen.json'a ÖZ ürünleri, ozellik/rapor.md, ozellik/kalibrasyon.json, ozellik/profil.json
   Kullanım: node scripts/ozellik_uretec.js sts-data.json gen.json ozellik [azami_sinif] */
"use strict";
const fs = require("fs"), path = require("path");
const { load } = require("./headless.js");
const dataPath = process.argv[2] || "sts-data.json", out = process.argv[3] || "gen.json", outDir = process.argv[4] || "ozellik", MAXC = +(process.argv[5] || 1e9);
const ONLY_WEAK = process.env.ONLY_WEAK === "1";   // zayıf türlere hedefli üretim (zayif.yml)
const WEAK = new Set(["u05", "i05a", "r21", "r12", "r11", "r22", "r00", "hs", "fs", "hfs", "r10", "r20", "r01", "r02"]);
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
const t0 = Date.now(), el = () => Math.round((Date.now() - t0) / 1000);
const wil = (h, n) => { if (!n) return 0; const z = 1.64, p = h / n, z2 = z * z; return (p + z2 / (2 * n) - z * Math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))) / (1 + z2 / n); };
const F = 246;
const LNS = { i05a: ["h", .5, 0], i05u: ["h", .5, 1], i15a: ["h", 1.5, 0], i15u: ["h", 1.5, 1], i25a: ["h", 2.5, 0], m05u: ["f", .5, 1], m15a: ["f", 1.5, 0], m15u: ["f", 1.5, 1], m25a: ["f", 2.5, 0], m25u: ["f", 2.5, 1], m35a: ["f", 3.5, 0], m45a: ["f", 4.5, 0], m45u: ["f", 4.5, 1] };
const RTC = ["11", "01", "21", "20", "00", "10", "12", "02", "22"];
const s0 = (h, a) => h > a ? "1" : h < a ? "2" : "0";
const PAIR = { "1": [1, 0], "0": [0, 0], "2": [0, 1] };
function fname(i) {
  const K = ["İYev", "İYdep", "MSev", "MSdep"];
  if (i < 216) { const W = i < 108 ? 9 : 5, j = i % 108; return `${A.FAMS[Math.floor(j / 4)]}(${W})·${K[j % 4]}`; }
  if (i < 236) { const j = (i - 216) % 10, W = i < 226 ? 9 : 5; return `özet(${W})·${["İYev", "İYdep", "MSev", "MSdep", "MStoplam", "İYtoplam", "MSfark", "İYfark", "MStoplam²", "MSfark²"][j]}`; }
  if (i < 240) return "lig·" + ["İYev", "İYdep", "MSev", "MSdep"][i - 236];
  return "maçsayısı·" + ["ev", "dep", "evT", "depT", "karşılıklı", "karşılıklıT"][i - 240];
}
(async () => {
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  let fin = A.uniqFinished.slice().sort((a, b) => A.tOf(a) - A.tOf(b)), rows = [], Xs = [];
  for (const m of fin) { const T = A.tab(m); if (T[168] < 3 || T[169] < 3) continue; rows.push(m); }
  const N = rows.length, X = new Float32Array(N * F), act = new Array(N);
  for (let i = 0; i < N; i++) { const f = A.ozFeat({ m: rows[i], T: A.tab(rows[i]) }); for (let k = 0; k < F; k++) X[i * F + k] = f[k]; act[i] = A.actOf(rows[i]); }
  const iTr = Math.floor(N * .7), iVa = Math.floor(N * .85), cutT = A.tOf(rows[iVa - 1]);
  console.log(`Satır ${N}, eğitim ${iTr}, doğrulama ${iVa - iTr}, ileri test ${N - iVa}, ${el()} sn`);
  // standardizasyon (eğitimden)
  const mu = new Float64Array(F), sd = new Float64Array(F), Z = new Float32Array(N * F);
  for (let k = 0; k < F; k++) { let s = 0, q = 0, n = 0; for (let i = 0; i < iTr; i++) { const v = X[i * F + k]; if (v === v) { s += v; q += v * v; n++; } }
    mu[k] = n ? s / n : 0; sd[k] = n > 1 ? Math.sqrt(Math.max(q / n - mu[k] * mu[k], 0)) : 0; if (sd[k] < 1e-9) sd[k] = 0; }
  for (let i = 0; i < N; i++) for (let k = 0; k < F; k++) { const v = X[i * F + k]; Z[i * F + k] = (v === v && sd[k]) ? (v - mu[k]) / sd[k] : 0; }
  // sınıf tanımları
  const classes = [];
  const add = (t, cls, pr, y, grp) => classes.push({ t, cls, pr, y, grp });
  const cnt = (f) => { const c = new Map(); for (let i = 0; i < iVa; i++) { const k = f(act[i]); if (k !== null) c.set(k, (c.get(k) || 0) + 1); } return c; };
  const sc = (c, mn) => [...c].filter(x => x[1] >= mn).sort((a, b) => b[1] - a[1]).map(x => x[0]);
  for (const k of sc(cnt(a => a.fok ? a.fH + "-" + a.fA : null), ONLY_WEAK ? 8 : 12)) { const [h, aw] = k.split("-").map(Number); add("fs", k, { ft: [h, aw] }, a => a.fok ? +(a.fH === h && a.fA === aw) : -1, "fs"); }
  for (const k of sc(cnt(a => a.hok ? a.hH + "-" + a.hA : null), ONLY_WEAK ? 8 : 12)) { const [h, aw] = k.split("-").map(Number); add("hs", k, { ht: [h, aw] }, a => a.hok ? +(a.hH === h && a.hA === aw) : -1, "hs"); }
  for (const k of sc(cnt(a => a.hok && a.fok ? a.hH + "-" + a.hA + "/" + a.fH + "-" + a.fA : null), ONLY_WEAK ? 10 : 20)) { const [x, z] = k.split("/"), [h1, a1] = x.split("-").map(Number), [h2, a2] = z.split("-").map(Number);
    add("hfs", k, { ht: [h1, a1], ft: [h2, a2] }, a => a.hok && a.fok ? +(a.hH === h1 && a.hA === a1 && a.fH === h2 && a.fA === a2) : -1, "hfs"); }
  for (const r of ["1", "0", "2"]) { add("hr", r, { ht: PAIR[r] }, a => a.hok ? +(s0(a.hH, a.hA) === r) : -1, "hr"); add("fr", r, { ft: PAIR[r] }, a => a.fok ? +(s0(a.fH, a.fA) === r) : -1, "fr"); }
  for (const c of RTC) add("r" + c, c, { ht: PAIR[c[0]], ft: PAIR[c[1]] }, a => a.hok && a.fok ? +(s0(a.hH, a.hA) === c[0] && s0(a.fH, a.fA) === c[1]) : -1, "r");
  add("u05", "0-0", { ft: [0, 0] }, a => a.fok ? +(a.fH + a.fA === 0) : -1, "u05");
  add("o35", "3.5Ü", { ft: [2, 2] }, a => a.fok ? +(a.fH + a.fA >= 4) : -1, "o35");
  add("h25", "İY2.5Ü", { ht: [2, 1] }, a => a.hok ? +(a.hH + a.hA >= 3) : -1, "h25");
  for (const t in LNS) { const [pt, l, u] = LNS[t]; const pr = pt === "h" ? { ht: u ? [Math.floor(l) + 1, 0] : [0, 0] } : { ft: u ? [Math.floor(l) + 1, 0] : [0, 0] };
    add(t, t, pr, a => { if (pt === "h" ? !a.hok : !a.fok) return -1; const ta = pt === "h" ? a.hH + a.hA : a.fH + a.fA; return +(u ? ta > l : ta < l); }, t); }
  const todo = classes.filter(c => !ONLY_WEAK || WEAK.has(c.t)).slice(0, MAXC);
  console.log(`Sınıf (tür×sonuç): ${todo.length}`);
  // LR
  const colsA = [...Array(30).keys()].map(i => 216 + i), colsB = [...[...Array(108).keys()], ...colsA], colsC = [...Array(F).keys()];
  const usable = c => c.filter(k => sd[k]);
  const VAR = [["A", usable(colsA), 100], ["B", usable(colsB), 120], ["C", usable(colsC), 140]];
  function train(idx, yv, cols, iters, lam) {
    const nc = cols.length, w = new Float64Array(nc), m1 = new Float64Array(nc), v1 = new Float64Array(nc), g = new Float64Array(nc), n = idx.length; let b = 0, mb = 0, vb = 0;
    for (let it = 1; it <= iters; it++) {
      g.fill(0); let gb = 0;
      for (let q = 0; q < n; q++) { const r = idx[q], base = r * F; let s = b; for (let c = 0; c < nc; c++) s += w[c] * Z[base + cols[c]];
        const e = 1 / (1 + Math.exp(-s)) - yv[q]; gb += e; for (let c = 0; c < nc; c++) g[c] += e * Z[base + cols[c]]; }
      const lr = 0.05, b1 = .9, b2 = .999, c1 = 1 - Math.pow(b1, it), c2 = 1 - Math.pow(b2, it);
      for (let c = 0; c < nc; c++) { const gc = g[c] / n + lam * w[c]; m1[c] = b1 * m1[c] + (1 - b1) * gc; v1[c] = b2 * v1[c] + (1 - b2) * gc * gc; w[c] -= lr * (m1[c] / c1) / (Math.sqrt(v1[c] / c2) + 1e-8); }
      const gbb = gb / n; mb = b1 * mb + (1 - b1) * gbb; vb = b2 * vb + (1 - b2) * gbb * gbb; b -= lr * (mb / c1) / (Math.sqrt(vb / c2) + 1e-8);
    }
    return { w, b, cols };
  }
  const scoreRow = (M, r) => { let s = M.b; const base = r * F; for (let c = 0; c < M.cols.length; c++) s += M.w[c] * Z[base + M.cols[c]]; return 1 / (1 + Math.exp(-s)); };
  const prod = [], rep = [], prof = {}, P = {}; // P[class key] = {p: Float32Array(N), y: Int8Array(N), base}
  for (let ci = 0; ci < todo.length; ci++) {
    const c = todo[ci], y = new Int8Array(N); for (let i = 0; i < N; i++) y[i] = c.y(act[i]);
    const trI = [], trY = []; let pos = 0; for (let i = 0; i < iTr; i++) if (y[i] >= 0) { trI.push(i); trY.push(y[i]); pos += y[i]; }
    if (pos < 8) continue;
    const vaI = [], teI = []; for (let i = iTr; i < iVa; i++) if (y[i] >= 0) vaI.push(i); for (let i = iVa; i < N; i++) if (y[i] >= 0) teI.push(i);
    if (vaI.length < 50 || teI.length < 50) continue;
    const idx = Int32Array.from(trI), yv = Float64Array.from(trY);
    let best = null;
    for (const [vn, cols, it] of VAR) { const M = train(idx, yv, cols, it, 0.002); let ll = 0; for (const r of vaI) { const p = Math.min(1 - 1e-6, Math.max(1e-6, scoreRow(M, r))); ll -= y[r] ? Math.log(p) : Math.log(1 - p); } ll /= vaI.length;
      if (!best || ll < best.ll) best = { M, ll, vn }; }
    const M = best.M, p = new Float32Array(N); for (let i = 0; i < N; i++) p[i] = scoreRow(M, i);
    const baseTe = teI.reduce((s, r) => s + y[r], 0) / teI.length, baseTr = pos / trI.length;
    P[c.t + "|" + c.cls] = { p, y, baseTr, grp: c.grp, t: c.t, cls: c.cls };
    // model (ham uzay)
    const ii = [], ww = [], mm = []; let b0 = M.b; M.cols.forEach((k, j) => { if (Math.abs(M.w[j]) < 1e-6) return; const wr = M.w[j] / sd[k]; ii.push(k); ww.push(+wr.toPrecision(4)); mm.push(+mu[k].toPrecision(5)); b0 -= M.w[j] * mu[k] / sd[k]; });
    const mdl = { b: +b0.toPrecision(5), i: ii, w: ww, mu: mm };
    // profil: pozitiflerin ortak değerleri
    const pf = []; for (let k = 0; k < F; k++) { if (!sd[k]) continue; let sp = 0, np = 0; for (const r of trI) if (y[r]) { sp += Z[r * F + k]; np++; } pf.push([k, sp / Math.max(np, 1)]); }
    pf.sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])); prof[c.t + "|" + c.cls] = pf.slice(0, 6).map(([k, z]) => ({ etken: fname(k), pozitiflerde: +(mu[k] + z * sd[k]).toFixed(3), genel: +mu[k].toFixed(3), sapma: +z.toFixed(2) }));
    // eşikler: doğrulamada en yüksek %5 / %20
    const vp = vaI.map(r => p[r]).sort((a, b) => b - a), hist = [];
    let ref = null;
    for (const q of [0.05, 0.20]) {
      const thr = vp[Math.max(0, Math.floor(vp.length * q) - 1)];
      let th = 0, tn = 0; for (const r of teI) if (p[r] >= thr) { tn++; th += y[r]; }
      let vh = 0, vn_ = 0; for (const r of vaI) if (p[r] >= thr) { vn_++; vh += y[r]; }
      let rh = 0, rn = 0; for (const r of trI) if (p[r] >= thr) { rn++; rh += y[r]; }
      const ph = tn ? th / tn : 0, zq = tn ? (ph - baseTe) / Math.sqrt(Math.min(.98, Math.max(.02, baseTe)) * (1 - Math.min(.98, Math.max(.02, baseTe))) / tn) : 0, pc = x => +(x * 100).toFixed(1);
      const zayif = !(tn >= 15 && ph > baseTe && wil(th, tn) > baseTe);
      const code = `ÖZ-${c.t}-${c.cls.replace(/\//g, "_")}.${Math.round(q * 100)}`;
      const g = { g: "ÖZ", code, t: c.t, cut: cutT, key: "OZ|" + code, zayif: zayif ? 1 : 0, st: [pc(ph), tn, pc(baseTe), +zq.toFixed(1), pc(wil(th, tn)), pc(rn ? rh / rn : 0), pc(vn_ ? vh / vn_ : 0)],
        oz: ref ? { ref, thr: +thr.toPrecision(5) } : { cls: c.cls, vn: best.vn, pr: c.pr, mdl, thr: +thr.toPrecision(5) } };
      if (!ref) ref = code; prod.push(g); hist.push({ q, tn, ph, lift: baseTe ? ph / baseTe : 0, zayif });
    }
    rep.push({ t: c.t, cls: c.cls, grp: c.grp, base: baseTe, h5: hist[0], h20: hist[1], etken: best.M.cols.length, vn: best.vn, pos });
    if (ci % 10 === 0) console.log(`  ${ci + 1}/${todo.length} sınıf, ${el()} sn`);
  }
  // sistem başarısı (ileri test): çok sınıflı gruplarda her maçta ilk öneri
  const groups = {}; for (const k in P) (groups[P[k].grp] || (groups[P[k].grp] = [])).push(P[k]);
  const sysRows = [], cal = { tur: {} }, allPY = [];
  for (const gname of ["fs", "hs", "hfs", "hr", "fr", "r"]) {
    const L = groups[gname]; if (!L || L.length < 2) continue; let nA = 0, hA = 0, hL = 0, hB = 0, hK = 0; const bins = [];
    const topBase = L.slice().sort((a, b) => b.baseTr - a.baseTr)[0];
    for (let i = iVa; i < N; i++) { if (L[0].y[i] < 0) continue; // grup içinde mevcut maç: tüm sınıflar aynı satırda tanımlı (y>=0)
      let bp = -1, bi = null, bl = -1, bli = null; for (const c of L) { if (c.y[i] < 0) { bp = -2; break; } const p = c.p[i]; if (p > bp) { bp = p; bi = c; } const lf = p / Math.max(c.baseTr, 1e-6); if (lf > bl) { bl = lf; bli = c; } }
      if (bp < 0) continue; nA++; hA += bi.y[i]; hL += bli.y[i]; hB += topBase.y[i]; bins.push([bp, bi.y[i]]); }
    if (!nA) continue;
    bins.sort((a, b) => a[0] - b[0]); const nb = 5, bs = []; for (let b = 0; b < nb; b++) { const s = bins.slice(Math.floor(bins.length * b / nb), Math.floor(bins.length * (b + 1) / nb)); bs.push([s.reduce((x, y) => x + y[0], 0) / s.length, s.reduce((x, y) => x + y[1], 0) / s.length]); }
    const reg = ols(bs); cal.tur[gname] = { n: nA, enSikP: +(hA / nA * 100).toFixed(1), enYuksekLift: +(hL / nA * 100).toFixed(1), enSikSinif: +(hB / nA * 100).toFixed(1), kalibrasyon: { a: reg.a, b: reg.b }, kutular: bs.map(x => [+(x[0] * 100).toFixed(1), +(x[1] * 100).toFixed(1)]) };
    sysRows.push({ grp: gname, n: nA, argmaxP: hA / nA, lift: hL / nA, taban: hB / nA });
  }
  // tüm (p,y) çiftleri: tahmin edilen yüzde → gerçek (genel kalibrasyon)
  { const bs = Array.from({ length: 10 }, () => [0, 0, 0]); for (const k in P) { const c = P[k]; for (let i = iVa; i < N; i++) if (c.y[i] >= 0) { const b = Math.min(9, Math.floor(Math.sqrt(c.p[i]) * 10)); bs[b][0] += c.p[i]; bs[b][1] += c.y[i]; bs[b][2]++; } }
    const pts = bs.filter(x => x[2] > 200).map(x => [x[0] / x[2], x[1] / x[2]]); cal.genel = { kutular: pts.map(x => [+(x[0] * 100).toFixed(2), +(x[1] * 100).toFixed(2)]), ...ols(pts) }; }
  function ols(pts) { const n = pts.length; if (n < 2) return { a: 0, b: 1 }; const mx = pts.reduce((s, x) => s + x[0], 0) / n, my = pts.reduce((s, x) => s + x[1], 0) / n; let sxx = 0, sxy = 0; for (const x of pts) { sxx += (x[0] - mx) ** 2; sxy += (x[0] - mx) * (x[1] - my); } const b = sxx ? sxy / sxx : 1; return { a: +(my - b * mx).toFixed(4), b: +b.toFixed(3) }; }
  // mevcut ürünlerin (kart %) → ileri test % ilişkisi (gen.json st: [ileri, n, taban, z, wil, eğitim, doğrulama])
  let old = []; if (fs.existsSync(out)) { try { old = JSON.parse(fs.readFileSync(out, "utf8")).list || []; } catch (e) { } }
  { const pts = []; for (const g of old.concat(prod)) { const s = g.st; if (Array.isArray(s) && s[1] >= 30 && s[2] > 0 && s[6] > 0) pts.push([s[6] - s[2], s[0] - s[2], s[1]]); }
    let sxx = 0, sxy = 0; for (const x of pts) { sxx += x[2] * x[0] * x[0]; sxy += x[2] * x[0] * x[1]; } cal.urunK = { urun: pts.length, k: sxx ? +(sxy / sxx).toFixed(3) : null, aciklama: "ileri test farkı ≈ k × (doğrulama farkı); fark = yüzde − taban (puan). k<1: kart yüzdesi iyimser." }; }
  // yaz
  fs.mkdirSync(outDir, { recursive: true });
  const keep = old.filter(g => g.g !== "ÖZ" || (ONLY_WEAK && !WEAK.has(g.t))), list = keep.concat(prod);
  let G = {}; try { G = JSON.parse(fs.readFileSync(out, "utf8")); } catch (e) { }
  fs.writeFileSync(out, JSON.stringify({ at: Date.now(), last: `ÖZ: ${prod.length} ürün`, std: G.std || 15, list }));
  if (!ONLY_WEAK || !fs.existsSync(path.join(outDir, "kalibrasyon.json"))) fs.writeFileSync(path.join(outDir, "kalibrasyon.json"), JSON.stringify(cal, null, 1));
  fs.writeFileSync(path.join(outDir, ONLY_WEAK ? "profil_zayif.json" : "profil.json"), JSON.stringify(prof, null, 1));
  const by = {}; for (const r of rep) { const x = by[r.t] || (by[r.t] = { t: r.t, sinif: 0, urun: 0, guclu: 0, zayif: 0, bestLift: 0, base: r.base }); x.sinif++; x.urun += 2; for (const h of [r.h5, r.h20]) { if (h.zayif) x.zayif++; else x.guclu++; if (h.tn >= 15 && h.lift > x.bestLift) x.bestLift = h.lift; } }
  const md = ["# ÖZ (sonuç profili denklemi) raporu", "", `Satır ${N} · ileri test son %15 (${N - iVa} maç, eğitimde/doğrulamada hiç kullanılmadı) · ${el()} sn`, "",
    "| Tür | Sonuç sayısı | Ürün | Güçlü | Zayıf | En iyi ileri lift (n≥15) |", "|---|---|---|---|---|---|", ...Object.values(by).map(x => `| ${x.t} | ${x.sinif} | ${x.urun} | ${x.guclu} | ${x.zayif} | ${x.bestLift ? x.bestLift.toFixed(2) : "-"} |`), "",
    "## Sistem başarısı (her maçta ilk öneri, ileri test)", "| Grup | n | En olası sonuç (argmax P) % | En yüksek lift % | Hep en sık sonuç (taban) % |", "|---|---|---|---|---|", ...sysRows.map(x => `| ${x.grp} | ${x.n} | ${(x.argmaxP * 100).toFixed(1)} | ${(x.lift * 100).toFixed(1)} | ${(x.taban * 100).toFixed(1)} |`), "",
    `Kalibrasyon (tüm tahminler): gerçek ≈ ${cal.genel.a} + ${cal.genel.b} × tahmin. Ürün kartları: ileri fark ≈ ${cal.urunK.k} × doğrulama farkı (${cal.urunK.urun} ürün).`];
  fs.writeFileSync(path.join(outDir, ONLY_WEAK ? "rapor_zayif.md" : "rapor.md"), md.join("\n"));
  console.log(md.join("\n"));
})().catch(e => { console.error(e); process.exit(1); });
