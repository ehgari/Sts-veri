/* DÖN üreteci (dönüşüm / 0-0 sonuç üreteci) — GitHub Actions'ta tek komut:
   node scripts/donusum_uretec.js sts-data.json donusum [bitis=GG/AA/YYYY]
   Sınıflar: r21 (İY2/MS1), r12 (İY1/MS2), r00 (İY0/MS0), i05a (İY 0-0 = İY 0.5 Alt).
   Etkenler (SADECE maçtan önceki maçlardan, sızıntı yok): takım başına son 10 maçta İY önde/geride/berabere oranı, geri dönüş (İY geride→MS önde),
   çöküş (İY önde→MS geride), 1. ve 2. yarı gol atma/yeme, İY 0-0 ve MS 0-0 oranı, bu rolde (ev/dep) aynısı + lig sınıf oranı (önceki maçlardan).
   Model: sınıf başına L2'li lojistik denklem. Test: yürüyen ileri test (her test günü için sadece o günden ÖNCEKİ maçlarla eğitilir).
   Ana protokol = geniş (üst %20 skor), alt protokol = daha dar (üst %5 skor ya da son 12 ay modeli). Genelde tutmasa da dönemsel tutuyorsa alt protokol olarak raporlanır. */
"use strict";
const fs = require("fs");
const dataPath = process.argv[2] || "sts-data.json", outDir = process.argv[3] || "donusum";
const d = JSON.parse(fs.readFileSync(dataPath, "utf8")), C = d.cols, ix = Object.fromEntries(C.map((k, i) => [k, i]));
const dt = s => { const [g, a, y] = s.split("/").map(Number); return Date.UTC(y, a - 1, g); };
const sg = (h, a) => h > a ? 1 : h < a ? 2 : 0;
let R = d.rows.filter(r => r[ix.htHome] != null && r[ix.ftHome] != null).map(r => ({ t: dt(r[ix.date]), ds: r[ix.date], lg: r[ix.div], h: r[ix.home], a: r[ix.away], h1: r[ix.htHome], a1: r[ix.htAway], h2: r[ix.ftHome], a2: r[ix.ftAway] }));
R.sort((x, y) => x.t - y.t);
const CLS = { r21: m => sg(m.h1, m.a1) === 2 && sg(m.h2, m.a2) === 1, r12: m => sg(m.h1, m.a1) === 1 && sg(m.h2, m.a2) === 2, r00: m => m.h1 === m.a1 && m.h2 === m.a2, i05a: m => m.h1 + m.a1 === 0 };
const NAMES = { r21: "İY/MS 2/1", r12: "İY/MS 1/2", r00: "İY/MS 0/0", i05a: "İY 0.5 Alt" };
// ---- etkenler ----
const hist = new Map(), lgc = new Map();   // takım -> [{role, own, opp, own1, opp1}] ; lig -> {n, c:{cls:n}}
const push = (k, v) => { let a = hist.get(k); if (!a) hist.set(k, a = []); a.push(v); };
const NF = 32;
function sumT(a, n, role) {
  let c = 0, lead = 0, trail = 0, dr = 0, cb = 0, col = 0, f1 = 0, a1 = 0, f2 = 0, a2 = 0, z1 = 0, z2 = 0;
  for (let i = a.length - 1; i >= 0 && c < n; i--) { const m = a[i]; if (role && m.role !== role) continue; c++;
    const s = sg(m.own1, m.opp1); if (s === 1) lead++; else if (s === 2) trail++; else dr++;
    const e = sg(m.own, m.opp); if (s === 2 && e === 1) cb++; if (s === 1 && e === 2) col++;
    f1 += m.own1; a1 += m.opp1; f2 += m.own - m.own1; a2 += m.opp - m.opp1; if (m.own1 + m.opp1 === 0) z1++; if (m.own + m.opp === 0) z2++; }
  if (c < 3) return null; const q = x => x / c; return [q(lead), q(trail), q(dr), q(cb), q(col), q(f1), q(a1), q(f2), q(a2), q(z1), q(z2)];
}
function feat(m) {
  const H = hist.get(m.lg + "|" + m.h) || hist.get(m.h) || [], A = hist.get(m.a) || [];   // tüm maçlar (lig bağımsız ad)
  const h = sumT(H, 10), a = sumT(A, 10), hr = sumT(H, 6, "h"), ar = sumT(A, 6, "a");
  if (!h || !a || !hr || !ar) return null;
  const L = lgc.get(m.lg) || { n: 0, c: {} }, lr = {}; for (const k in CLS) lr[k] = L.n >= 30 ? (L.c[k] || 0) / L.n : NaN;
  const f = []; for (let i = 0; i < 11; i++) f.push(h[i] + a[i]);            // toplam (ortak eğilim)
  for (let i = 0; i < 5; i++) f.push(Math.abs(h[i] - a[i]));                // fark (zıt eğilim)
  f.push(hr[0], hr[1], hr[3], hr[4], ar[0], ar[1], ar[3], ar[4]);          // role özel İY önde/geride/geri dönüş/çöküş
  f.push(hr[5] + ar[6], hr[7] + ar[8], hr[6] + ar[5], hr[8] + ar[7]);       // ev hücum+dep savunma (1.yarı/2.yarı) ve tersi
  f.push(hr[7] + ar[8] - hr[5] - ar[6]);                                   // 2. yarı - 1. yarı gol eğilimi
  f.push(hr[0] * ar[1] + ar[0] * hr[1]);                                   // zıt İY durumu çarpımı
  f.push(NaN);                                                              // lig sınıf oranı (sınıfa göre doldurulur)
  f.push(Math.log(L.n + 1));
  return f;
}
const rows = [];
for (const m of R) {
  const f = feat(m);
  const L = lgc.get(m.lg) || { n: 0, c: {} };
  if (f) { m.f = f; m.lr = {}; for (const k in CLS) m.lr[k] = L.n >= 30 ? (L.c[k] || 0) / L.n : NaN; rows.push(m); }
  // geçmişe ekle (feat'ten SONRA)
  push(m.h, { role: "h", own: m.h2, opp: m.a2, own1: m.h1, opp1: m.a1 }); push(m.a, { role: "a", own: m.a2, opp: m.h2, own1: m.a1, opp1: m.h1 });
  L.n++; for (const k in CLS) if (CLS[k](m)) L.c[k] = (L.c[k] || 0) + 1; lgc.set(m.lg, L);
}
console.log(`Satır ${R.length}, etkenli ${rows.length}`);
const wil = (h, n) => { if (!n) return 0; const z = 1.64, p = h / n, z2 = z * z; return (p + z2 / (2 * n) - z * Math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))) / (1 + z2 / n); };
function vec(m, k) { const f = m.f.slice(); f[NF - 2] = m.lr[k]; return f.slice(0, NF); }
// ---- lojistik ----
function fit(X, y, iters = 250, lam = 0.01) {
  const n = X.length, p = X[0].length, mu = new Float64Array(p), sd = new Float64Array(p);
  let ok = 0;
  for (let j = 0; j < p; j++) { let s = 0, c = 0; for (const x of X) if (x[j] === x[j]) { s += x[j]; c++; } mu[j] = c ? s / c : 0; let q = 0; for (const x of X) { const v = x[j] === x[j] ? x[j] : mu[j]; q += (v - mu[j]) ** 2; } sd[j] = Math.sqrt(q / n) || 1; }
  const Z = X.map(x => Float64Array.from(x, (v, j) => ((v === v ? v : mu[j]) - mu[j]) / sd[j]));
  const w = new Float64Array(p), m1 = new Float64Array(p), v1 = new Float64Array(p), g = new Float64Array(p); let b = 0, mb = 0, vb = 0;
  for (let it = 1; it <= iters; it++) { g.fill(0); let gb = 0;
    for (let i = 0; i < n; i++) { let s = b; const z = Z[i]; for (let j = 0; j < p; j++) s += w[j] * z[j]; const e = 1 / (1 + Math.exp(-s)) - y[i]; gb += e; for (let j = 0; j < p; j++) g[j] += e * z[j]; }
    const c1 = 1 - Math.pow(.9, it), c2 = 1 - Math.pow(.999, it);
    for (let j = 0; j < p; j++) { const gc = g[j] / n + lam * w[j]; m1[j] = .9 * m1[j] + .1 * gc; v1[j] = .999 * v1[j] + .001 * gc * gc; w[j] -= .05 * (m1[j] / c1) / (Math.sqrt(v1[j] / c2) + 1e-8); }
    const gg = gb / n; mb = .9 * mb + .1 * gg; vb = .999 * vb + .001 * gg * gg; b -= .05 * (mb / c1) / (Math.sqrt(vb / c2) + 1e-8); }
  return x => { let s = b; for (let j = 0; j < p; j++) s += w[j] * (((x[j] === x[j] ? x[j] : mu[j]) - mu[j]) / sd[j]); return 1 / (1 + Math.exp(-s)); };
}
const DAY = 864e5, fmt = t => { const x = new Date(t); return `${String(x.getUTCDate()).padStart(2, "0")}/${String(x.getUTCMonth() + 1).padStart(2, "0")}/${x.getUTCFullYear()}`; };
const lastT = rows[rows.length - 1].t;
const END = process.argv[4] ? dt(process.argv[4]) : lastT;
// test pencereleri: dün (son gün), geçen hafta (son 7 gün), son 90 gün (7'şer günlük yürüyen)
const wins = [["Dün (" + fmt(END) + ")", END, END], ["Son 7 gün", END - 6 * DAY, END], ["Son 90 gün", END - 89 * DAY, END]];
const results = [], products = [];
const calcThr = (P, y, q) => { const s = P.slice().sort((a, b) => b - a); return s[Math.max(0, Math.floor(s.length * q) - 1)]; };
for (const k of Object.keys(CLS)) {
  const out = { k, win: [] };
  // yürüyen: test gününden önceki eğitim; 90 günü 7 günlük bloklarla (eğitim her blok başından önceki maçlar)
  const t0 = END - 89 * DAY, blocks = []; for (let s = t0; s <= END; s += 7 * DAY) blocks.push([s, Math.min(END, s + 7 * DAY - 1)]);
  const preds = [];   // {t, p, y, p12}
  for (const [bs, be] of blocks) {
    const tr = rows.filter(m => m.t < bs), te = rows.filter(m => m.t >= bs && m.t <= be); if (tr.length < 2000 || !te.length) continue;
    const model = fit(tr.map(m => vec(m, k)), tr.map(m => +CLS[k](m)));
    const rec = tr.filter(m => m.t >= bs - 365 * DAY), m12 = rec.length > 1500 ? fit(rec.map(m => vec(m, k)), rec.map(m => +CLS[k](m)), 250, 0.02) : null;
    const bp = []; for (const m of te) { const x = vec(m, k); bp.push({ t: m.t, p: model(x), p12: m12 ? m12(x) : null, y: +CLS[k](m) }); }
    // eşik: o haftanın tahmin dağılımında üst %20/%5 (etiket kullanılmaz; uygulamada günün maçları arasında sıralama)
    const t20 = calcThr(bp.map(x => x.p), 0, .2), t05 = calcThr(bp.map(x => x.p), 0, .05), d05 = m12 ? calcThr(bp.map(x => x.p12), 0, .05) : 0;
    for (const x of bp) { x.thr20 = t20; x.thr05 = t05; x.d05 = d05; preds.push(x); }
  }
  const base = rows.filter(m => m.t < END - 89 * DAY).reduce((s, m) => s + CLS[k](m), 0) / rows.filter(m => m.t < END - 89 * DAY).length;
  for (const [nm, a, b] of wins) {
    const P = preds.filter(p => p.t >= a && p.t <= b), n = P.length, ev = P.reduce((s, p) => s + p.y, 0);
    const pick = (f) => { const S = P.filter(f); return { n: S.length, h: S.reduce((s, p) => s + p.y, 0) }; };
    const tb = n ? ev / n : 0;
    out.win.push({ nm, n, ev, taban: tb, a20: pick(p => p.p >= p.thr20), a05: pick(p => p.p >= p.thr05), d05: pick(p => p.p12 != null && p.p12 >= p.d05) });
  }
  // ürün: son tam eğitimle model (END'den önce) → uygulamaya taşınacak eşik
  results.push(out); out.baseTr = base;
}
const pc = (h, n) => n ? (h / n * 100).toFixed(1) + " (" + h + "/" + n + ")" : "- (0)";
const md = ["# DÖN üreteci (dönüşüm 2/1, 1/2, İY/MS 0/0, İY 0.5 Alt) — yürüyen ileri test", "", `Veri: ${R.length} maç (İY+MS), 4 yıl; etkenli ${rows.length}. Test: maçtan ÖNCEKİ maçlarla etken, test haftasından ÖNCEKİ maçlarla eğitim (sızıntı yok). Son maç günü ${fmt(END)}.`, ""];
const cnt = {}; for (const k in CLS) cnt[k] = rows.reduce((s, m) => s + CLS[k](m), 0);
md.push("4 yıl sayısı (İY+MS verili maç): " + Object.keys(CLS).map(k => `${NAMES[k]} ${cnt[k]} (%${(cnt[k] / rows.length * 100).toFixed(1)})`).join(" · "), "");
for (const r of results) { md.push(`## ${NAMES[r.k]}`, "| Pencere | Maç | Gerçekleşen (taban %) | Ana üst %20 | Alt üst %5 | Alt dönemsel (son 12 ay modeli, üst %5) |", "|---|---|---|---|---|---|");
  for (const w of r.win) md.push(`| ${w.nm} | ${w.n} | ${w.ev} (${(w.taban * 100).toFixed(1)}) | ${pc(w.a20.h, w.a20.n)} | ${pc(w.a05.h, w.a05.n)} | ${pc(w.d05.h, w.d05.n)} |`); md.push(""); }
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(outDir + "/rapor.md", md.join("\n")); fs.writeFileSync(outDir + "/sonuc.json", JSON.stringify({ at: Date.now(), end: fmt(END), sayim: cnt, n: rows.length, results }, null, 1));
console.log(md.join("\n"));
