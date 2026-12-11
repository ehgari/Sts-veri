/* Görev 10/2 · Hesap harfleri × 18 veri alanı × n=1..10 (GitHub Action'da; telefonda tarama yok).
   Harfler: O ortalama, X çapraz, L grup (maçın organizasyonu) ortalamasına oran, Ş geometrik, P Poisson, Y yakınlık ağırlıklı,
            M medyan, H harmonik, C Dixon-Coles, B negatif binom, R Elo, İ iki değişkenli Poisson.
   Alanlar (ev/dep takımı açısından; EK'da rakip kim olursa olsun dep sayılır, tersi de):
     EK ev evde · DK dep depte · EG ev tüm · DG dep tüm · EZ ev depte · DZ dep evde · AK aralarında aynı konum · AG aralarında konumsuz · AZ aralarında zıt konum; + her birinin T (aynı grup) hali = 18.
   n: iki tarafta eşit; ikili harflerde (X, Ş) yeterli maç yoksa iki listenin ortak en küçüğü. Sızıntı yok: yalnız maçtan ÖNCEKİ maçlar.
   Başarı: Wilson %95 alt sınırı; puan = alt sınır / türün taban oranı. Çıktı: <out>/ozet.json, <out>/durum.json (artımlı).
   Kullanım: node scripts/hesap/hesap.js sts-data.json hesap [gün=365] */
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const { load } = require("../headless.js");
const dataPath = process.argv[2] || "sts-data.json", outDir = process.argv[3] || "hesap", DAYS = +(process.argv[4] || 365);
const A = load(path.join(__dirname, "..", "..", "index.html")), X = c => vm.runInContext(c, A.__ctx);

const HARF = ["O", "X", "L", "Ş", "P", "Y", "M", "H", "C", "B", "R", "İ"];
const ALAN0 = ["EK", "DK", "EG", "DG", "EZ", "DZ", "AK", "AG", "AZ"], ALAN = [...ALAN0, ...ALAN0.map(a => a + "T")];
const MIRROR = { EK: "DK", DK: "EK", EG: "DG", DG: "EG", EZ: "DZ", DZ: "EZ" };
const TUR = ["hs", "fs", "hr", "fr", "o25", "kg"], NMAX = 10;

const sc = (m, p, s) => A.__ctx.sc(m, p, s);
const sgn = (a, b) => a > b ? 1 : a < b ? 2 : 0;
const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
const med = a => { let b = [...a].sort((x, y) => x - y), k = b.length >> 1; return b.length % 2 ? b[k] : (b[k - 1] + b[k]) / 2; };
const harm = a => a.length / a.reduce((s, v) => s + 1 / (v + .5), 0) - .5;
const ywm = a => { let s = 0, w = 0; a.forEach((v, i) => { let q = a.length - i; s += q * v; w += q; }); return s / w; }; // a: yeniden eskiye
const fact = [1, 1, 2, 6, 24, 120, 720, 5040, 40320];
const pois = (k, l) => Math.exp(-l) * Math.pow(l, k) / fact[k];

/* Bir alanın listesi: her öğe [İY ev-tarafı, İY dep-tarafı, MS ev-tarafı, MS dep-tarafı, org ort. 4'lü]; ev-tarafı = tahminde ev takımına yazılan gol */
function alanList(m, a, n) {
  const T = a.endsWith("T"), b = T ? a.slice(0, -1) : a, hk = m._hk, ak = m._ak, ctx = A.__ctx, ti = X("teamIdx"), out = [];
  let src, me, homeSide;
  switch (b) {
    case "EK": src = X("homeIdx").get(hk); me = hk; break;
    case "DK": src = X("awayIdx").get(ak); me = ak; break;
    case "EG": src = ti.get(hk); me = hk; break;
    case "DG": src = ti.get(ak); me = ak; break;
    case "EZ": src = X("awayIdx").get(hk); me = hk; break;
    case "DZ": src = X("homeIdx").get(ak); me = ak; break;
    case "AK": src = X("h2hIdx").get(hk + "|" + ak); me = hk; break;
    case "AZ": src = X("h2hIdx").get(ak + "|" + hk); me = hk; break;
    case "AG": src = [...(X("h2hIdx").get(hk + "|" + ak) || []), ...(X("h2hIdx").get(ak + "|" + hk) || [])].sort((x, y) => A.tOf(y) - A.tOf(x)); me = hk; break;
  }
  homeSide = me === hk; // ev takımının listesi ise kendi golleri ev-tarafına yazılır
  for (const x of ctx.before(src, m, n, T)) {
    let mine = x._hk === me, hh = sc(x, "HT", "H"), ha = sc(x, "HT", "A"), fh = sc(x, "FT", "H"), fa = sc(x, "FT", "A");
    let [gH, cH, gF, cF] = mine ? [hh, ha, fh, fa] : [ha, hh, fa, fh];
    let o = ctx.lgAvg(x), lg = mine ? [o[0], o[1], o[2], o[3]] : [o[1], o[0], o[3], o[2]];
    out.push(homeSide ? [gH, cH, gF, cF, lg] : [cH, gH, cF, gF, [lg[1], lg[0], lg[3], lg[2]]]);
  }
  return out;
}

/* λ hesapları: L listesi, part 0=İY 1=MS; dönüş [λev, λdep] */
function lamOf(h, L, Lm, part, LGc, m) {
  const i = part * 2, hv = L.map(r => r[i]), av = L.map(r => r[i + 1]);
  if (hv.some(v => v == null) || av.some(v => v == null)) return null;
  const lgH = LGc[i], lgA = LGc[i + 1];
  switch (h) {
    case "O": case "P": case "C": case "İ": return [mean(hv), mean(av)];
    case "Y": return [ywm(hv), ywm(av)];
    case "M": return [med(hv), med(av)];
    case "H": return [Math.max(0, harm(hv)), Math.max(0, harm(av))];
    case "B": return [mean(hv), mean(av)];
    case "L": { let r = L.map(q => [q[i] / Math.max(.05, q[4][i]), q[i + 1] / Math.max(.05, q[4][i + 1])]); return [mean(r.map(q => q[0])) * lgH, mean(r.map(q => q[1])) * lgA]; }
    case "X": case "Ş": { // ikili: bu alanın atak/savunması × ayna alanın (öteki takım) atak/savunması
      if (!Lm) Lm = L; // aralarında alanlarında ayna = kendisi
      const mh = Lm.map(r => r[i]), ma = Lm.map(r => r[i + 1]); if (mh.some(v => v == null) || ma.some(v => v == null)) return null;
      const atH = mean(hv), dfH = mean(av), atA = mean(ma), dfA = mean(mh); // ayna listede dep-tarafı = öteki takımın attığı
      return h === "X" ? [atH * dfA / Math.max(.05, lgH), atA * dfH / Math.max(.05, lgA)] : [Math.sqrt(atH * dfA), Math.sqrt(atA * dfH)];
    }
    case "R": { // Elo: listedeki maçlarla (eskiden yeniye) ev-tarafı reytingi; fark gol beklentisine
      let r = 0; for (let k = L.length - 1; k >= 0; k--) { let q = L[k], e = 1 / (1 + Math.pow(10, -r / 400)), s = q[i] > q[i + 1] ? 1 : q[i] < q[i + 1] ? 0 : .5; r += 40 * (s - e); }
      return [lgH * Math.exp(r / 800), lgA * Math.exp(-r / 800)];
    }
  }
}
/* Skor ızgarası (0..7): olasılıklı harfler için */
function grid(h, l1, l2, L, i) {
  const G = [];
  let l3 = 0;
  if (h === "İ" && L.length > 1) { let a = L.map(r => r[i]), b = L.map(r => r[i + 1]), ma = mean(a), mb = mean(b); l3 = Math.max(0, Math.min(Math.min(l1, l2) * .9, mean(a.map((v, k) => (v - ma) * (b[k] - mb))))); }
  let r1 = 1, r2 = 1; if (h === "B") { const disp = (arr, mu) => { let v = arr.length > 1 ? arr.reduce((s, x) => s + (x - mu) ** 2, 0) / (arr.length - 1) : mu; return v > mu + .01 ? mu * mu / (v - mu) : 0; }; r1 = disp(L.map(q => q[i]), l1); r2 = disp(L.map(q => q[i + 1]), l2); }
  const nb = (k, mu, r) => { if (!r) return pois(k, mu); let p = r / (r + mu), c = Math.exp(lgam(k + r) - lgam(r) - lgam(k + 1)); return c * Math.pow(p, r) * Math.pow(1 - p, k); };
  for (let x = 0; x < 8; x++) for (let y = 0; y < 8; y++) {
    let p;
    if (h === "İ") { p = 0; for (let k = 0; k <= Math.min(x, y); k++) p += pois(x - k, l1 - l3) * pois(y - k, l2 - l3) * pois(k, l3); }
    else if (h === "B") p = nb(x, l1, r1) * nb(y, l2, r2);
    else p = pois(x, l1) * pois(y, l2);
    if (h === "C") { const rho = -.1; p *= x === 0 && y === 0 ? 1 - l1 * l2 * rho : x === 0 && y === 1 ? 1 + l1 * rho : x === 1 && y === 0 ? 1 + l2 * rho : x === 1 && y === 1 ? 1 - rho : 1; }
    G.push(p);
  }
  return G;
}
function lgam(z) { const c = [76.18009172947146, -86.50532032941677, 24.01409824083091, -1.231739572450155, .1208650973866179e-2, -.5395239384953e-5]; let x = z, y = z, t = x + 5.5; t -= (x + .5) * Math.log(t); let s = 1.000000000190015; for (const v of c) s += v / ++y; return -t + Math.log(2.5066282746310005 * s / x); }
const PROB = new Set(["P", "C", "B", "İ"]);
/* Bir harfin tahmini: {hs:[a,b], fs:[a,b], hr, fr, o25, kg} */
function tahmin(h, L, Lm, LGc) {
  const o = {};
  for (const part of [0, 1]) {
    const lam = lamOf(h, L, Lm, part, LGc); if (!lam || !isFinite(lam[0]) || !isFinite(lam[1])) continue;
    let s;
    if (PROB.has(h)) {
      const G = grid(h, Math.max(.01, lam[0]), Math.max(.01, lam[1]), L, part * 2); let bi = 0, r = [0, 0, 0], ov = 0, kg = 0;
      G.forEach((p, k) => { if (p > G[bi]) bi = k; let x = k >> 3, y = k & 7; r[sgn(x, y)] += p; if (x + y > 2) ov += p; if (x && y) kg += p; });
      s = [bi >> 3, bi & 7]; o[part ? "fr" : "hr"] = r.indexOf(Math.max(...r)); if (part) { o.o25 = ov > .5 ? 1 : 0; o.kg = kg > .5 ? 1 : 0; }
    } else {
      s = [Math.round(lam[0]), Math.round(lam[1])]; o[part ? "fr" : "hr"] = sgn(...s); if (part) { o.o25 = lam[0] + lam[1] > 2.5 ? 1 : 0; o.kg = lam[0] >= .5 && lam[1] >= .5 ? 1 : 0; }
    }
    o[part ? "fs" : "hs"] = s;
  }
  return o;
}
function gercek(m) {
  const hh = sc(m, "HT", "H"), ha = sc(m, "HT", "A"), fh = sc(m, "FT", "H"), fa = sc(m, "FT", "A"), o = { fs: [fh, fa], fr: sgn(fh, fa), o25: fh + fa > 2 ? 1 : 0, kg: fh && fa ? 1 : 0 };
  if (hh !== null && ha !== null) { o.hs = [hh, ha]; o.hr = sgn(hh, ha); } return o;
}
const tut = (t, p, g) => g[t] === undefined || p[t] === undefined ? null : Array.isArray(p[t]) ? p[t][0] === g[t][0] && p[t][1] === g[t][1] : p[t] === g[t];

function w95(h, n) { if (!n) return 0; const z2 = 3.8416, p = h / n; return (p + z2 / (2 * n) - Math.sqrt(z2 * (p * (1 - p) / n + z2 / (4 * n * n)))) / (1 + z2 / n); }

(async () => {
  const t0 = Date.now(), d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  fs.mkdirSync(outDir, { recursive: true });
  const durP = path.join(outDir, "durum.json"), cut = Date.now() - DAYS * 864e5;
  let D = fs.existsSync(durP) ? JSON.parse(fs.readFileSync(durP, "utf8")) : null;
  if (!D || D.ver !== 2 || D.days !== DAYS) D = { ver: 2, days: DAYS, done: {}, C: {} }; // C[kod][tür][30 günlük dilim] = [tutan, maç]: kayan pencere için dilim dilim düşer
  const list = A.uniqFinished.filter(m => A.tOf(m) >= cut && !D.done[m.id]);
  let cnt = 0;
  for (const m of list) {
    const g = gercek(m), LGc = A.__ctx.lgAvg(m), day = Math.floor(A.tOf(m) / 864e5);
    const full = {}; for (const a of ALAN) full[a] = alanList(m, a, NMAX);
    for (const a of ALAN) {
      const La = full[a], mir = MIRROR[a.replace(/T$/, "")], Lm0 = mir ? full[mir + (a.endsWith("T") ? "T" : "")] : null;
      for (let n = 1; n <= NMAX; n++) {
        const ne = Lm0 ? Math.min(n, La.length, Lm0.length) : Math.min(n, La.length);
        if (ne < n) break; // n sağlanmıyorsa (ortak en küçük n'ler zaten kendi adımında sayılır)
        const L = La.slice(0, n), Lm = Lm0 ? Lm0.slice(0, n) : null;
        for (const h of HARF) {
          const p = tahmin(h, L, (h === "X" || h === "Ş") ? Lm : null, LGc), kod = h + n + a;
          const c = D.C[kod] || (D.C[kod] = {});
          for (const t of TUR) { const r = tut(t, p, g); if (r === null) continue; const q = c[t] || (c[t] = {}), k = String(Math.floor(day / 30)), e = q[k] || (q[k] = [0, 0]); e[1]++; if (r) e[0]++; }
        }
      }
    }
    D.done[m.id] = day; cnt++;
    if (cnt % 2000 === 0) console.log(`${cnt}/${list.length} maç (${Math.round((Date.now() - t0) / 1000)} sn)`);
  }
  // pencere dışına düşen günleri at (artımlı, kayan DAYS gün)
  const cd = Math.floor(cut / 864e5);
  for (const id in D.done) if (D.done[id] < cd) delete D.done[id];
  const base = {}, oz = [];
  for (const kod in D.C) for (const t in D.C[kod]) { const q = D.C[kod][t]; let h = 0, n = 0; for (const k in q) { if (+k < Math.floor(cd / 30)) { delete q[k]; continue; } h += q[k][0]; n += q[k][1]; } if (!n) continue; oz.push([kod, t, h, n]); const b = base[t] || (base[t] = [0, 0]); b[0] += h; b[1] += n; }
  const taban = {}; for (const t in base) taban[t] = base[t][0] / base[t][1];
  const P = oz.map(([kod, t, h, n]) => { const lb = w95(h, n); return { k: kod, t, h, n, pct: +(100 * h / n).toFixed(1), lb: +(100 * lb).toFixed(1), puan: +(lb / taban[t]).toFixed(3) }; }).sort((a, b) => b.puan - a.puan);
  fs.writeFileSync(durP, JSON.stringify(D));
  fs.writeFileSync(path.join(outDir, "ozet.json"), JSON.stringify({ ver: 1, generated: d.generated, days: DAYS, harf: HARF, alan: ALAN, tur: TUR, taban, protokol: P }));
  const top = TUR.map(t => `${t}: ` + P.filter(x => x.t === t).slice(0, 3).map(x => `${x.k} %${x.pct} (alt %${x.lb}, ${x.n})`).join(" · ")).join("\n");
  fs.writeFileSync(path.join(outDir, "rapor.md"), `# Hesap harfleri × 18 alan\nYeni işlenen maç: ${cnt}, süre ${Math.round((Date.now() - t0) / 1000)} sn, son ${DAYS} gün.\n\n${top}\n`);
  console.log(top);
})().catch(e => { console.error(e); process.exit(1); });
