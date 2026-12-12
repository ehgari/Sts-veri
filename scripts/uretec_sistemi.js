"use strict";

function registry(groups) {
  const entries = groups.flatMap(([codes, task, calculation, factors, stage]) =>
    codes.map(code => [code, Object.freeze({ code, task, calculation, factors, stage })]));
  const result = new Map(entries);
  if (result.size !== entries.length) throw Error("Yinelenen üreteç tanımı");
  return result;
}

const definitions = registry([
  [["TİT", "TİTD"], "Tam skor uyumunu ölç", "İsabet süzgeci", "Protokol, pencere, dönem ve isabet eşiği", "temel"],
  [["10FLT", "XFLT", "LFLT", "ŞFLT"], "Maç durumuna uygun protokol seç", "O / X / L / Ş", "Durum hücresi, pencere ve veri alanı", "temel"],
  [["11ENO6", "11ENX6", "11ENL6", "11ENŞ6"], "Başarılı protokollerin skorlarını birleştir", "O / X / L / Ş", "Protokol üyeleri ve pencereleri", "temel"],
  [["12UYO", "12UYX"], "Aynı skoru veren hesapları birleştir", "O / X", "Hesap ailesi, pencere ve asgari uyum", "temel"],
  [["13KRM"], "Karma skor veya pencere uyumu üret", "Poisson / pencere karşılaştırması", "Protokol girdileri ve gol geçmişi", "temel"],
  [["DN", "DA", "DNDA"], "Keşfedilen skorlama kurallarını çalıştır", "Denklem / karar ağacı", "Keşif koşulları ve etkenler", "keşif"],
  [["AĞ", "AĞK", "AĞN"], "Birlikte çalışan etkenleri bağla", "Ağ / kesişim", "Ana ve alt protokoller ile etken bağlantıları", "ağ"],
  [["KŞ", "ZN"], "Birlikte isabet eden koşulları çalıştır", "Koşul / zincir", "Eşikler ve sıralı etkenler", "keşif"],
  [["UY"], "Aynı sonucu destekleyen alt protokolleri birleştir", "Destek sayımı", "Sonuç, uyum sayısı ve kaynak alt protokoller", "alt"],
  [["ÖZ"], "Tür ve sonuç başına etkenleri kalibre et", "Lojistik denklem", "Ölçülmüş maç etkenleri", "kalibrasyon"],
  [["KOMB"], "Birlikte çalışan etken kesişimlerini ölç", "Kural kesişimi", "Etken, eşik ve derinlik", "kombinasyon"],
  [["DÖN"], "İlk yarı ve maç sonu dönüşlerini ölç", "İleri testli koşul", "Maç öncesi etkenler ve skor dönüşleri", "dönüşüm"],
  [["UY-K"], "Seçili tahmin türü için ortak İY/MS skoru bul", "Skor uyumu", "Tür, geçmiş başarı ve kaynak protokoller", "maç"],
  [["ALT"], "Ana protokolü ölçülmüş koşul altında çalıştır", "Ana protokolün hesabı", "Lig, dönem ve uyum sayısı", "alt"],
]);

function verifyRegistry(codes) {
  for (const code of codes) if (!definitions.has(code)) throw Error("Tanımsız üreteç: " + code);
}

function describeTask(task, families, calcOf, fields) {
  const { product, generator, children } = task;
  const inputs = product.windowMatch ? product.windowMatch.ns.map(window => [product.windowMatch.family, window])
    : Array.isArray(product.mem) ? product.mem
    : Number.isInteger(product.p) ? [[product.p, product.x1], [product.p2, product.x2]]
    : Number.isInteger(product.pf) ? [[product.pf, null]] : [];
  const sources = inputs.filter(input => Array.isArray(input) && families[input[0]]).map(([index, window]) => ({
    calculation: calcOf(index),
    factor: fields[families[index]],
    window: window ?? null,
  }));
  return {
    code: task.code,
    target: product.t || null,
    calculation: generator.calculation,
    factors: generator.factors,
    sources,
    children,
  };
}

function protocolTasks(products) {
  const tasks = new Map();
  const duplicates = new Set();
  for (const product of products) {
    if (!product?.code) continue;
    if (tasks.has(product.code)) duplicates.add(product.code);
    tasks.set(product.code, { code: product.code, product, generator: definitions.get(product.g), children: [] });
  }
  const issues = [...duplicates].map(code => ({ code, reason: "Tekrarlanan protokol kodu" }));
  for (const task of tasks.values()) {
    const { product, code } = task;
    if (!task.generator) issues.push({ code, reason: "Tanımsız üreteç: " + product.g });
    if (product.agn){
      for(const member of product.agn.mem||[]){
        if(member===code||!tasks.has(member))issues.push({code,reason:"AĞN üyesi bulunamadı: "+member});
      }
    }
    if (!product.alt) continue;
    const parent = tasks.get(product.alt.p);
    if (!parent || parent.product.alt || parent === task) {
      issues.push({ code, reason: "Geçerli ana protokol bulunamadı" });
      continue;
    }
    if (parent.product.t !== product.t) issues.push({ code, reason: "Ana ve alt protokolün tahmin türleri farklı" });
    parent.children.push(code);
  }
  return { tasks, issues };
}

function validateScoreContract(choose, variants, compatible) {
  const first = [0, 0], full = [2, 1];
  const candidate = (t, score, pct, family) => ({ base: t, t, score, family, r: { pct, nn: 100 } });
  const source = [
    [candidate("hs", [first, full], 44, "hs")],
    [candidate("fs", [first, full], 44, "fs")],
    [candidate("m25u", [first, full], 43, "f-gol")],
    [candidate("m35a", [first, full], 42, "f-gol")],
    [candidate("o35", [first, [3, 1]], 45, "f-gol")],
  ];
  const selected = choose(source, "m35a");
  if (!selected || choose(source, "o35") ||
      variants(selected, "m35a").some(v =>
        !v.rows.some(row => row.t === "m35a") ||
        v.rows.some(row => !compatible(row.score, row.t, selected.ht, selected.ft)))) {
    throw Error("İY/MS skor uyumu veya seçili tür koşulu sağlanmadı");
  }
}

async function verifyStage(label, readProducts, run) {
  const before = protocolTasks(readProducts());
  const existing = new Set(before.issues.map(x => JSON.stringify(x)));
  const result = await run();
  const after = protocolTasks(readProducts());
  const newIssues = after.issues.filter(x => !existing.has(JSON.stringify(x)));
  if (newIssues.length) throw Error(label + ": " + JSON.stringify(newIssues.slice(0, 10)));
  return result;
}

module.exports = { definitions, verifyRegistry, protocolTasks, validateScoreContract, verifyStage, describeTask };
