/* KOMB üreteci (kombinasyon / ana-alt protokol keşfi) — GitHub Actions: komb.yml
   Ne yapar: uygulamanın etken hücrelerini (İÖ/İG/GD/ÖK/2P × pencere × taraf × dönem + protokol olasılık hücreleri: O/X/L/Ş) eşik koşullarına çevirir;
   her tür×sınıf için koşulları 1–5 etkenli kesişimlere matematikle genişletir (ışın araması); eğitimde en iyi adayları EĞİTİM DIŞI doğrulama
   döneminde sınar (n≥25, iki yarının ikisinde taban üstü, %95 Wilson alt sınır > doğrulama tabanı); geçenleri ürün (gen.json, g="KOMB") yapar.
   1 etken = ana protokol, 2–5 etken = alt protokol. Dönemsel sonuç verenler de eklenir (genel başarı şartı yok), ama doğrulamayı geçmek şart.
   Karıştırılmış etiketle (aynı ay içinde karıştırma) aynı arama yapılır: şansla geçen aday sayısı raporlanır.
   Artımlı: komb/durum.json son işlenen maç gününü ve ürün anahtarlarını tutar; yeni veri (≥7 gün) yoksa çıkar; varsa yeni kesim noktasıyla yeniden arar,
   eski ürünler kalır (kendi kesim tarihleriyle ölçülür), aynı kural tekrar eklenmez, her ürünün test sayıları yeni maçlarla güncellenir.
   Sızıntı yok: etkenler maçtan ÖNCEKİ verilerle (kVal), seçim ve doğrulama kesimden önce, test kesimden sonra.
   Kullanım: node scripts/komb_uretec.js sts-data.json gen.json komb [sınıf-süzgeci regex] */
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
const { load } = require("./headless.js");
const dataPath = process.argv[2] || "sts-data.json", genPath = process.argv[3] || "gen.json", outDir = process.argv[4] || "komb", CLSF = process.argv[5] ? new RegExp(process.argv[5]) : null;
const DAY = 864e5, NULLRUN = process.env.NULLRUN !== "0", MAXCELL = +(process.env.MAXCELL || 0);
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;
const ctx = A.__ctx, run = s => vm.runInContext(s, ctx);
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
const wil = (h, n, z = 1.645) => { if (!n) return 0; const p = h / n, z2 = z * z; return (p + z2 / (2 * n) - z * Math.sqrt(p * (1 - p) / n + z2 / (4 * n * n))) / (1 + z2 / n); };
const pc32 = v => { v = v - ((v >>> 1) & 0x55555555); v = (v & 0x33333333) + ((v >>> 2) & 0x33333333); return (((v + (v >>> 4)) & 0x0F0F0F0F) * 0x01010101) >>> 24; };
(async () => {
  const t0 = Date.now(), el = () => Math.round((Date.now() - t0) / 1000);
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  fs.mkdirSync(outDir, { recursive: true });
  const durumP = path.join(outDir, "durum.json");
  let durum = { bitis: 0, kesim: 0, calisma: 0, urunler: {}, toplamDenenen: 0, toplamDogrulanan: 0, toplamGecen: 0, gecmis: [] };
  try { durum = Object.assign(durum, JSON.parse(fs.readFileSync(durumP, "utf8"))); } catch (e) {}
  const all = A.uniqFinished.slice().sort((a, b) => A.tOf(a) - A.tOf(b));
  const last = A.tOf(all[all.length - 1]), lastDay = Math.floor(last / DAY) * DAY;
  if (durum.bitis && lastDay - durum.bitis < 7 * DAY && process.env.FORCE !== "1") { console.log(`Yeni veri yok (son işlenen ${new Date(durum.bitis).toISOString().slice(0, 10)}, şimdi ${new Date(lastDay).toISOString().slice(0, 10)}): artımlı çalışma atlandı.`); return; }
  // kesimler: test = son 90 gün; doğrulama = ondan önceki 180 gün; eğitim = T0'dan doğrulamaya kadar
  const CUT = lastDay - 90 * DAY, VAL0 = CUT - 180 * DAY, T0 = Date.UTC(2024, 4, 1);
  const rows = all.filter(m => A.tOf(m) >= T0);
  // ---- etken tablosu (maçtan ÖNCEKİ veriyle; kendi uygulamanın kVal/kLam'ı) ----
  const KPMOD = run("KPMOD"), names = new Set(); for (const k in KPMOD) for (const n of KPMOD[k].uf) names.add(n);
  const FRE = /^(İÖ|İG|GD|ÖK|2P)\d+(E[KG]|D[KG])·\w+$/;
  let fN = [...names].filter(n => FRE.test(n)).sort(), mN = [...names].filter(n => !FRE.test(n) && /^[OXLŞ]\d+E[KGZ]D[KGZ]T?·\w+$/.test(n)).sort();
  if (MAXCELL) { fN = fN.slice(0, MAXCELL); mN = mN.filter((_, i) => i % Math.ceil(mN.length / MAXCELL) === 0); }
  const kVal = ctx.kVal, kLam = ctx.kLam, kProb = ctx.kProb;
  const N = rows.length, tt = new Float64Array(N), FV = fN.map(() => new Float32Array(N)), LM = mN.map(() => new Float32Array(N * 4).fill(NaN));
  for (let i = 0; i < N; i++) { const m = rows[i], cx = { m, T: A.tab(m) }; tt[i] = A.tOf(m);
    fN.forEach((n, j) => { FV[j][i] = kVal(cx, n, ["MS", "1"]); });
    mN.forEach((n, j) => { const l = kLam(cx, n); if (l && l.every(x => x === x)) for (let q = 0; q < 4; q++) LM[j][i * 4 + q] = l[q]; });
    if (i % 2000 === 0) console.log(`etken ${i}/${N} ${el()} sn`); }
  // ---- sınıflar ----
  vm.runInContext(`globalThis.__hit=function(m,k,cl){const r=(a,b)=>a>b?"1":a<b?"2":"X";let fh=sc(m,"FT","H"),fa=sc(m,"FT","A"),hh=sc(m,"HT","H"),ha=sc(m,"HT","A");
   if(k==="MS")return r(fh,fa)===cl;if(k==="IYS")return hh===null?null:r(hh,ha)===cl;if(k==="IYMS")return hh===null?null:r(hh,ha)===cl[0]&&r(fh,fa)===cl[2];
   if(k==="IYMSskor")return hh===null?null:cl===hh+"-"+ha+"/"+fh+"-"+fa;if(k==="MSskor")return cl===fh+"-"+fa;if(k==="IYskor")return hh===null?null:cl===hh+"-"+ha;
   let t=k==="IYAU"?(hh===null?null:hh+ha):fh+fa;if(t===null)return null;let L=parseFloat(cl);return cl.endsWith("Ü")?t>L:t<L;}`, ctx);
  const hit = ctx.__hit, CL = [];
  for (const cl of ["1", "X", "2"]) { CL.push(["MS", cl]); CL.push(["IYS", cl]); }
  for (const a of "1X2") for (const b of "1X2") CL.push(["IYMS", a + "/" + b]);
  for (const l of ["0.5", "1.5", "2.5", "3.5", "4.5"]) for (const s of ["Ü", "A"]) CL.push(["MSAU", l + s]);
  for (const l of ["0.5", "1.5", "2.5"]) for (const s of ["Ü", "A"]) CL.push(["IYAU", l + s]);
  for (let a = 0; a <= 4; a++) for (let b = 0; b <= 4; b++) { CL.push(["MSskor", a + "-" + b]); if (a <= 3 && b <= 3) CL.push(["IYskor", a + "-" + b]); }
  const Y0 = {}; // sınıf -> Int8Array (1/0/-1)
  const ymat = (k, cl) => { const y = new Int8Array(N); for (let i = 0; i < N; i++) { const h = hit(rows[i], k, cl); y[i] = h === null ? -1 : h ? 1 : 0; } return y; };
  // ---- arama ----
  const Q = [["≥", 1, .5], ["≥", 1, .75], ["≥", 1, .9], ["≤", 0, .5], ["≤", 0, .25], ["≤", 0, .1]];
  const NC = fN.length + mN.length;
  const total = { denenen: 0, dogrulanan: 0, gecen: 0, nullGecen: 0, nullDogrulanan: 0, nullDenenen: 0 };
  const monthKey = new Int32Array(N); for (let i = 0; i < N; i++) { const x = new Date(tt[i]); monthKey[i] = x.getUTCFullYear() * 12 + x.getUTCMonth(); }
  let seed = 12345; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
  function permute(y) { const o = Int8Array.from(y), g = new Map(); for (let i = 0; i < N; i++) { if (y[i] < 0) continue; (g.get(monthKey[i]) || g.set(monthKey[i], []).get(monthKey[i])).push(i); }
    for (const ix of g.values()) { const v = ix.map(i => y[i]); for (let a = v.length - 1; a > 0; a--) { const b = Math.floor(rnd() * (a + 1)); [v[a], v[b]] = [v[b], v[a]]; } ix.forEach((i, a) => { o[i] = v[a]; }); } return o; }
  function search(k, cl, y, isNull) {
    // sütunlar
    const cols = [...FV]; const sp = [k, cl];
    for (let j = 0; j < mN.length; j++) { const c = new Float32Array(N); const L4 = [0, 0, 0, 0]; for (let i = 0; i < N; i++) { const o = i * 4, a = LM[j][o]; if (a !== a) { c[i] = NaN; continue; } L4[0] = a; L4[1] = LM[j][o + 1]; L4[2] = LM[j][o + 2]; L4[3] = LM[j][o + 3]; c[i] = kProb(sp, L4); } cols.push(c); }
    const cn = [...fN, ...mN];
    const tr = [], va = [], te = []; for (let i = 0; i < N; i++) { if (y[i] < 0) continue; (tt[i] < VAL0 ? tr : tt[i] < CUT ? va : te).push(i); }
    if (tr.length < 500 || va.length < 150) return null;
    const vh = Math.floor(va.length / 2), va1 = va.slice(0, vh), va2 = va.slice(vh);
    const W = (tr.length + 31) >> 5, rate = (ix) => ix.reduce((s, i) => s + y[i], 0) / (ix.length || 1);
    const baseT = rate(tr), baseV = rate(va), baseV1 = rate(va1), baseV2 = rate(va2), baseTe = rate(te);
    const ev = tr.reduce((s, i) => s + y[i], 0); if (ev < 60 || rate(va) * va.length < 8) return null;
    // koşullar: bitset (eğitim satırları)
    const conds = [], yb = new Int32Array(W); tr.forEach((i, r) => { if (y[i]) yb[r >> 5] |= 1 << (r & 31); });
    for (let c = 0; c < NC; c++) { const v = tr.map(i => cols[c][i]).filter(x => x === x).sort((a, b) => a - b); if (v.length < tr.length * .6) continue;
      const seen = new Set(); for (const [sg, ge, q] of Q) { const th = v[Math.floor(q * (v.length - 1))]; const key = sg + th; if (seen.has(key)) continue; seen.add(key);
        const b = new Int32Array(W); let n = 0; tr.forEach((i, r) => { const x = cols[c][i]; if (x === x && (ge ? x >= th : x <= th)) { b[r >> 5] |= 1 << (r & 31); n++; } });
        if (n >= 40 && n <= tr.length * .9) conds.push({ c, ge, th, b, n }); } }
    const cnt = (b) => { let n = 0, h = 0; for (let w = 0; w < W; w++) { const x = b[w]; if (x) { n += pc32(x); h += pc32(x & yb[w]); } } return [n, h]; };
    let tried = 0; const score = (n, h) => wil(h, n, 1.28);
    const lvl1 = conds.map((c, id) => { const [n, h] = [c.n, cnt(c.b)[1]]; tried++; return { ids: [id], b: c.b, n, h, s: score(n, h) }; }).filter(r => r.n >= 40 && r.h / r.n > baseT * 1.04).sort((a, b) => b.s - a.s);
    const top1 = lvl1.slice(0, 120);
    const lvl2 = []; const seenK = new Set();
    for (const r of top1) for (let id = 0; id < conds.length; id++) { if (conds[id].c === conds[r.ids[0]].c || id <= r.ids[0] && top1.find(z => z.ids[0] === id)) continue; const b = new Int32Array(W); let n = 0, h = 0; const cb = conds[id].b;
      for (let w = 0; w < W; w++) { const x = r.b[w] & cb[w]; b[w] = x; if (x) { n += pc32(x); h += pc32(x & yb[w]); } } tried++;
      if (n >= 40 && h / n > baseT * 1.06) { const key = [...r.ids, id].sort().join(","); if (seenK.has(key)) continue; seenK.add(key); lvl2.push({ ids: [...r.ids, id], b, n, h, s: score(n, h) }); } }
    lvl2.sort((a, b) => b.s - a.s); const top2 = lvl2.slice(0, 120), lvl3 = [];
    for (const r of top2.slice(0, 60)) for (const r1 of top1.slice(0, 80)) { const id = r1.ids[0]; if (r.ids.some(j => conds[j].c === conds[id].c)) continue; const b = new Int32Array(W); let n = 0, h = 0;
      for (let w = 0; w < W; w++) { const x = r.b[w] & r1.b[w]; b[w] = x; if (x) { n += pc32(x); h += pc32(x & yb[w]); } } tried++;
      if (n >= 40 && h / n > baseT * 1.08) { const key = [...r.ids, id].sort().join(","); if (seenK.has(key)) continue; seenK.add(key); lvl3.push({ ids: [...r.ids, id], b, n, h, s: score(n, h) }); } }
    lvl3.sort((a, b) => b.s - a.s);
    const extend = (beam, depth) => {
      const next = [], seen = new Set();
      for (const r of beam.slice(0, 60)) {
        for (const single of top1.slice(0, 80)) {
          const id = single.ids[0], condition = conds[id];
          if (r.ids.some(j => conds[j].c === condition.c)) continue;
          const ids = [...r.ids, id].sort((a, b) => a - b), key = ids.join(",");
          if (seen.has(key)) continue;
          seen.add(key);
          const bits = new Int32Array(W);
          let n = 0, h = 0;
          for (let w = 0; w < W; w++) {
            const x = bits[w] = r.b[w] & condition.b[w];
            if (x) { n += pc32(x); h += pc32(x & yb[w]); }
          }
          tried++;
          if (n >= 40 && h / n > baseT * (1 + .02 * (depth + 1))) next.push({ ids, b: bits, n, h, s: score(n, h) });
        }
      }
      return next.sort((a, b) => b.s - a.s).slice(0, 60);
    };
    const lvl4 = extend(lvl3, 4), lvl5 = extend(lvl4, 5);
    const cand = [...top1.slice(0, 60), ...top2.slice(0, 60), ...lvl3.slice(0, 60), ...lvl4, ...lvl5];
    // doğrulama: eğitim dışı
    const fire = (r, i) => { for (const id of r.ids) { const cd = conds[id], x = cols[cd.c][i]; if (!(x === x) || (cd.ge ? x < cd.th : x > cd.th)) return false; } return true; };
    const stat = (r, ix) => { let n = 0, h = 0; for (const i of ix) if (fire(r, i)) { n++; h += y[i]; } return [n, h]; };
    const pass = [];
    for (const r of cand) { const [n1, h1] = stat(r, va1), [n2, h2] = stat(r, va2), n = n1 + n2, h = h1 + h2;
      if (n >= 25 && n1 >= 8 && n2 >= 8 && h1 / n1 > baseV1 && h2 / n2 > baseV2 && wil(h, n, 1.645) > baseV && r.h / r.n > baseT) pass.push({ ...r, n1, h1, n2, h2, nv: n, hv: h }); }
    pass.sort((a, b) => wil(b.hv, b.nv) - wil(a.hv, a.nv));
    // Önce 1–3 etkenli ürünler, ardından farklı çalışan en fazla üç 4–5 etkenli aday.
    const keep = [];
    for (const group of [pass.filter(r => r.ids.length <= 3), pass.filter(r => r.ids.length >= 4)]) {
      let added = 0;
      for (const r of group) {
        if (added >= 3) break;
        const duplicate = keep.some(q => {
          let common = 0, union = 0;
          for (let w = 0; w < W; w++) {
            common += pc32(r.b[w] & q.b[w]);
            union += pc32(r.b[w] | q.b[w]);
          }
          return union > 0 && common / union > .8;
        });
        if (duplicate) continue;
        keep.push(r);
        added++;
      }
    }
    const prods = keep.map(r => { const [nt, ht] = stat(r, te); return { rule: r.ids.map(id => [cn[conds[id].c], conds[id].ge, +conds[id].th.toPrecision(6)]), depth: r.ids.length, trN: r.n, trH: r.h, v1: [r.n1, r.h1], v2: [r.n2, r.h2], nv: r.nv, hv: r.hv, te: [nt, ht], baseT, baseV, baseV1, baseV2, baseTe }; });
    return { tried, validated: cand.length, passed: pass.length, prods, baseT, baseV, baseTe, nTr: tr.length, nVa: va.length, nTe: te.length };
  }
  const classes = CL.filter(([k, cl]) => !CLSF || CLSF.test(k + cl));
  const out = [], rep = [];
  for (const [k, cl] of classes) {
    const y = ymat(k, cl), r = search(k, cl, y, false);
    if (!r) { rep.push({ k, cl, atla: true }); continue; }
    total.denenen += r.tried; total.dogrulanan += r.validated; total.gecen += r.passed;
    let nr = null; if (NULLRUN) { nr = search(k, cl, permute(y), true); if (nr) { total.nullDenenen += nr.tried; total.nullDogrulanan += nr.validated; total.nullGecen += nr.passed; } }
    rep.push({ k, cl, tried: r.tried, validated: r.validated, passed: r.passed, nullPassed: nr ? nr.passed : null, kept: r.prods.length, baseTe: r.baseTe, nTe: r.nTe, prods: r.prods });
    r.prods.forEach((p, i) => out.push({ k, cl, ...p, i }));
    console.log(`${k} ${cl}: denenen ${r.tried}, doğrulanan ${r.validated}, geçen ${r.passed}${nr ? " (karıştırılmış etiket: " + nr.passed + ")" : ""}, ürün ${r.prods.length} · ${el()} sn`);
  }
  // ---- ürünler (gen.json, g="KOMB") ----
  const have = new Set(Object.values(durum.urunler).map(u => u.anahtar));
  const ruleKey = (k, cl, rule) => k + cl + "|" + rule.map(x => x.join(":")).sort().join("&");
  const newProd = [], cutS = CUT, lbl = { MS: "MS", IYS: "IY", IYMS: "IYMS", MSAU: "MSAU", IYAU: "IYAU", IYskor: "IYSKOR", MSskor: "MSSKOR", IYMSskor: "IYMSSKOR" };
  for (const p of out) {
    const key = ruleKey(p.k, p.cl, p.rule); if (have.has(key)) continue; have.add(key);
    const ana = p.rule[0][0].split("·")[0], n = Object.keys(durum.urunler).filter(c => c.startsWith(`KOMB-${ana}-${lbl[p.k]}${p.cl}.`)).length + newProd.filter(x => x.code.startsWith(`KOMB-${ana}-${lbl[p.k]}${p.cl}.`)).length + 1;
    const code = `KOMB-${ana}-${lbl[p.k]}${p.cl}.${n}`, pct = (h, n) => n ? +(h / n * 100).toFixed(1) : 0;
    const st = [pct(p.v1[1], p.v1[0]), pct(p.v2[1], p.v2[0]), p.v1[0], p.v2[0], pct(p.trH, p.trN), +(p.nv / (180 / 7)).toFixed(1), pct(p.baseV * 1000, 1000)];
    const [t] = (() => { try { return run(`kZ(${JSON.stringify(p.k)},${JSON.stringify(p.cl)})`).slice(0, 1); } catch (e) { return [null]; } })();
    newProd.push({ g: "KOMB", code, kp: 1, t, cut: cutS, key: "KP|" + code, kb: { c: code, g: "KOMB", k: p.k, cl: p.cl, st, d: p.depth, e: { r: p.rule }, te: p.te, bt: +(p.baseTe * 100).toFixed(1) }, _anahtar: key });
  }
  // eski ürünlerin test sayılarını yeni maçlarla güncelle (kendi kesimlerinden sonrası)
  let gen = { list: [] }; try { gen = JSON.parse(fs.readFileSync(genPath, "utf8")); } catch (e) {}
  gen.list = (gen.list || []).filter(g => !(g.g === "KOMB" && !durum.urunler[g.code]));   // durumda olmayan KOMB kayıtları (eski/yarım) atılır
  const kept = gen.list.filter(g => g.g === "KOMB");
  for (const g of newProd) { durum.urunler[g.code] = { anahtar: g._anahtar, kesim: cutS, eklendi: new Date().toISOString().slice(0, 10) }; delete g._anahtar; gen.list.push(g); }
  total.eklenen = newProd.length;
  gen.at = Date.now(); gen.last = `KOMB: +${newProd.length} ürün (toplam ${gen.list.filter(g => g.g === "KOMB").length})`;
  fs.writeFileSync(genPath, JSON.stringify(gen));
  durum.bitis = lastDay; durum.kesim = cutS; durum.calisma++; durum.toplamDenenen += total.denenen; durum.toplamDogrulanan += total.dogrulanan; durum.toplamGecen += total.gecen;
  durum.gecmis.push({ at: new Date().toISOString(), bitis: new Date(lastDay).toISOString().slice(0, 10), kesim: new Date(cutS).toISOString().slice(0, 10), ...total, sn: el() }); durum.gecmis = durum.gecmis.slice(-30);
  fs.writeFileSync(durumP, JSON.stringify(durum, null, 1));
  // ---- rapor ----
  const pcs = (h, n) => n ? (100 * h / n).toFixed(1) + "% (" + h + "/" + n + ")" : "-";
  const all_ = gen.list.filter(g => g.g === "KOMB").map(g => g.kb), tn = all_.reduce((s, p) => s + p.te[0], 0), th = all_.reduce((s, p) => s + p.te[1], 0), tb = all_.reduce((s, p) => s + p.bt / 100 * p.te[0], 0);
  const md = [`# KOMB üreteci raporu`, "", `Veri son maç günü ${new Date(lastDay).toISOString().slice(0, 10)}. Kesimler: eğitim ${new Date(T0).toISOString().slice(0, 10)} → ${new Date(VAL0).toISOString().slice(0, 10)}; doğrulama (eğitim dışı) → ${new Date(CUT).toISOString().slice(0, 10)}; test (hiç kullanılmamış) bundan sonrası.`, "",
    `**Bu çalışma:** denenen kural ${total.denenen.toLocaleString("tr")}; eğitimde elenmeden doğrulamaya giren ${total.dogrulanan}; doğrulamayı geçen ${total.gecen}; sisteme eklenen ürün ${newProd.length}.`,
    NULLRUN ? `**Şans kontrolü (karıştırılmış etiket, aynı arama):** denenen ${total.nullDenenen.toLocaleString("tr")}, doğrulamaya giren ${total.nullDogrulanan}, geçen ${total.nullGecen}. Gerçek geçen / şansla geçen = ${total.gecen} / ${total.nullGecen}. Şansla geçen sayısı kadarı gerçek bulgu olmayabilir.` : "",
    `**Toplam (tüm çalışmalar):** denenen ${durum.toplamDenenen.toLocaleString("tr")}, doğrulanan ${durum.toplamDogrulanan}, geçen ${durum.toplamGecen}; ürün ${all_.length}.`, "",
    `**Hiç görülmemiş test dönemi (kesimden sonra), tüm KOMB ürünleri birlikte (tetik başına, aynı maç birden çok sayılır):** isabet ${pcs(th, tn)}; aynı maçların türlerinin tabanı ≈ ${tn ? (100 * tb / tn).toFixed(1) : "-"}%.`, "",
    "| Tür / sınıf | Denenen | Doğrulanan | Geçen | Şansla geçen | Ürün | Test taban |", "|---|---|---|---|---|---|---|",
    ...rep.map(r => r.atla ? `| ${r.k} ${r.cl} | (az olay, atlandı) | | | | | |` : `| ${r.k} ${r.cl} | ${r.tried} | ${r.validated} | ${r.passed} | ${r.nullPassed ?? "-"} | ${r.kept} | ${(100 * r.baseTe).toFixed(1)}% (n ${r.nTe}) |`), "",
    "## Ürünler (bu çalışma)", "| Kod | Kural | Eğitim | Doğrulama 1 | Doğrulama 2 | Test | Test taban |", "|---|---|---|---|---|---|---|",
    ...newProd.map(g => { const p = g.kb; return `| ${g.code} | ${p.e.r.map(r => r[0] + (r[1] ? "≥" : "≤") + r[2]).join(" ve ")} | %${p.st[4]} | %${p.st[0]} (n ${p.st[2]}) | %${p.st[1]} (n ${p.st[3]}) | ${pcs(p.te[1], p.te[0])} | %${p.bt} |`; })];
  fs.writeFileSync(path.join(outDir, "rapor.md"), md.join("\n") + "\n");
  console.log(md.slice(0, 8).join("\n")); console.log(`bitti ${el()} sn`);
})().catch(e => { console.error(e); process.exit(1); });
