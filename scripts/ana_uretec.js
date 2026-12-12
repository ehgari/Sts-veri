/* ANA (yönetici) üreteç — GitHub Actions. Hangi üretecin hangi türe, kaç tur çalışacağını kendisi belirler.
   Tur 1: (isteğe bağlı) tüm üreteçler + alt protokoller + UY-DA (runGen). Sonra döngü: AĞN ağ büyütme, çıktılar sonraki turun GİRDİSİ olur
   (üyeler ana/alt/UY/önceki AĞN ürünleri). Zayıf türlere (kapsamı az / ileri lift'i düşük) daha çok tohum ve derinlik verilir.
   Tür bazında DURMA: yeni tur o türde ileri test lift'ini veya pozitif ürün sayısını artırmıyorsa o tür biter. Elenen yok (silinmez).
   Kullanım: node scripts/ana_uretec.js sts-data.json gen.json kapsam [maxTur=6] [tam=0|1] [kalibrasyon.json]
   Bağlı üreteç tanımı: DÖN (scripts/donusum_uretec.js, donusum.yml): İY/MS 2/1, 1/2, 0/0 ve İY 0.5 Alt için maç öncesi İY/2.Y etkenleriyle yürüyen ileri test; testte taban üstü kanıt yoksa ürün olarak EKLENMEZ (donusum/rapor.md).
   Kalibrasyon (ÖZ üretecinden): ürün sıralaması = taban + k·(eğitim yüzdesi − taban), k ileri testten ölçülür (ham yüzde iyimser). */
"use strict";
const fs = require("fs"), path = require("path");
const { load } = require("./headless.js");
const { definitions, verifyRegistry, protocolTasks, validateScoreContract, verifyStage, describeTask } = require("./uretec_sistemi.js");
const dataPath = process.argv[2] || "sts-data.json", out = process.argv[3] || "gen.json", outDir = process.argv[4] || "kapsam";
const MAXR = +(process.argv[5] || 6), FULL = process.argv[6] === "1";
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;
let KAL = null; try { KAL = JSON.parse(fs.readFileSync(process.argv[7] || "ozellik/kalibrasyon.json", "utf8")); } catch (e) {}
const KK = KAL && KAL.urunK && KAL.urunK.k != null ? Math.min(1, Math.max(0, KAL.urunK.k)) : null;   // kalibrasyon: ileri fark ≈ k × doğrulama farkı; ana üreteç ürünleri bu küçültülmüş tahminle sıralar
const d = JSON.parse(fs.readFileSync(dataPath, "utf8"));
const WEAK = new Set(["u05", "r21", "r12", "r11", "r22", "r00", "hs", "fs", "hfs", "r10", "r20", "r01", "r02"]);   // kullanıcının zayıf türleri: 0-0, İY/MS 0/0, 0.5 alt, 2/1, 1/2, skorlar
const ONLY_WEAK = process.env.ONLY_WEAK === "1";   // sadece zayıf türlere tur ver
WEAK.add("i05a");
(async () => {
  const t0 = Date.now(), el = () => Math.round((Date.now() - t0) / 1000);
  A.matches = A.fdPackToMatches(d); A.parseAliases(); A.buildAutoAlias(); A.buildIndex();
  if (fs.existsSync(out)) { try { const j = JSON.parse(fs.readFileSync(out, "utf8")); if (Array.isArray(j.list)) { A.normGen(j.list); A.GEN = { ver: 1, at: j.at || 0, list: j.list, std: j.std }; } } catch (e) {} }
  A.genStd(A.GEN);
  verifyRegistry(A.GENS);
  validateScoreContract(A.consChoose, A.consVariants, A.outOk);
  const stage = (label, run) => verifyStage(label, () => A.GEN.list, run);
  if (FULL) {
    await stage("Temel üretim ve alt protokoller", () => A.runGen(true));
    console.log(`Tur 0 (temel üretim): ${A.GEN.list.length} ürün, ${el()} sn`);
  } else {
    await stage("13KRM pencere uyumu", () => A.trainWindowProducts());
    await stage("Alt protokoller", () => A.runAlt());
  }
  const eff = {}, done = new Set(), hist = [];
  let cov = {}, sys = {}, totalAdded = 0;
  for (let r = 1; r <= MAXR; r++) {
    const res = await stage("AĞN, tur " + r, () => A.runAgn(eff, { k: KK }));
    const prev = cov; cov = res.cov; sys = res.sys; totalAdded += res.added.length;
    hist.push({ tur: r, eklenen: res.added.length, sn: el() });
    console.log(`Tur ${r}: yeni ${res.added.length}, ${el()} sn`);
    // yönetici: her türde kapsam; iyileşme yoksa tür biter, zayıf türlere sonraki turda daha çok tohum/derinlik
    for (const tt of Object.keys(cov)) {
      const c = cov[tt], p = prev[tt];
      const better = !p || c.pozitif > p.pozitif || c.enIyiLift > p.enIyiLift + 0.01;
      const gained = res.added.filter(x => x.startsWith("AĞN-") && A.GEN.list.find(g => g.code === x && g.t === tt)).length;
      if (r > 1 && !gained && !better) done.add(tt);
      const weak = WEAK.has(tt) || c.pozitif < 3 || c.enIyiLift < 1.15;
      eff[tt] = weak ? { seeds: 8 + 2 * r, depth: 20, nmin: 20, maxNew: 20 } : { seeds: 3 + r, depth: 12, nmin: 30, maxNew: 12 };
    }
    if (ONLY_WEAK) for (const tt of Object.keys(cov)) if (!WEAK.has(tt)) done.add(tt);
    for (const tt of done) eff[tt] = { seeds: 0, depth: 0, nmin: 1e9 };
    if (!res.added.length || res.added.every(code =>
      A.GEN.list.find(g => g.code === code)?.cut >= A.tOf(A.uniqFinished[0]))) break;
  }
  const G = A.GEN; G.at = Date.now(); G.last = `ana üreteç: ${totalAdded} yeni AĞN`;
  fs.writeFileSync(out, JSON.stringify({ at: G.at, last: G.last, std: G.std, list: G.list }));
  fs.mkdirSync(outDir, { recursive: true });
  const rows = Object.keys(cov).map(tt => ({ tur: tt, ...cov[tt], sistem: sys[tt] ? sys[tt].pct : null, sistemN: sys[tt] ? sys[tt].n : 0, zayifMi: WEAK.has(tt) }));
  rows.sort((a, b) => a.pozitif - b.pozitif);
  const audit = protocolTasks(G.list);
  const generators = [...definitions.values()].map(def => ({
    ...def,
    main: [...audit.tasks.values()].filter(task => task.generator === def && !task.product.alt)
      .map(task => describeTask(task, A.FAMS, A.calcOf, A.FDO)),
  }));
  fs.writeFileSync(path.join(outDir, "kapsam.json"), JSON.stringify({
    uretildi: new Date().toISOString(), turlar: rows, tur: hist,
    uretecler: generators, eskiUrunSorunlari: audit.issues,
  }, null, 1));
  const md = ["# Tür başına kapsam (üretilmiş ürünler; son %20 hiç kullanılmamış test)", "",
    "| Tür | Ürün | Pozitif ürün (n≥30, lift>1.05, güven>taban) | En iyi ileri lift | Taban (test) % | Sistem başarısı % (n) |", "|---|---|---|---|---|---|",
    ...rows.map(x => `| ${x.tur}${x.zayifMi ? " (zayıf)" : ""} | ${x.urun} | ${x.pozitif} | ${x.enIyiLift} (n ${x.enIyiN}) | ${x.tabanTest} | ${x.sistem ?? "-"} (${x.sistemN}) |`), "",
    "Not: sadece üretilmiş ürünler sayılır (1-9 sabit protokoller dahil değil). Pozitif ürünü 0 olan tür: bulunamadı.", "",
    `Turlar: ${hist.map(h => `${h.tur}:+${h.eklenen}`).join(" ")} · toplam ${totalAdded} · ${el()} sn`];
  fs.writeFileSync(path.join(outDir, "kapsam.md"), md.join("\n"));
  console.log(md.join("\n"));
})().catch(e => { console.error(e); process.exit(1); });
