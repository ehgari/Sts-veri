/* node scripts/protokol_denetim.js sts-data.json gen.json [örnek=600] */
"use strict";

const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const path = require("node:path");
const { load } = require("./headless.js");
const { protocolTasks, verifyRegistry, validateScoreContract } = require("./uretec_sistemi.js");
const A = load(path.join(__dirname, "..", "index.html"));
A.__ctx.HEADLESS = true;

const data = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const catalog = JSON.parse(fs.readFileSync(process.argv[3], "utf8"));
const sample = Number(process.argv[4] || 600);
assert(Number.isInteger(sample) && sample > 1);
verifyRegistry(A.GENS);
validateScoreContract(A.consChoose, A.consVariants, A.outOk);

const before = protocolTasks(catalog.list);
A.GEN = { ...catalog, ver: 1 };
A.genStd(A.GEN);
const after = protocolTasks(A.GEN.list);
const generated = new Map(A.GEN.list.map(p => [p.code, p]));
console.log(JSON.stringify({ products: catalog.list.length, before: before.issues, after: after.issues }));
A.matches = A.fdPackToMatches(data);
A.parseAliases();
A.buildAutoAlias();
A.buildIndex();

const matchTime = Math.max(...A.uniqFinished.map(A.tOf));
const recent = A.uniqFinished
  .filter(m => A.htDone(m) && A.tOf(m) >= matchTime - 180 * 864e5)
  .reverse();
const matches = Array.from({ length: Math.min(sample, recent.length) }, (_, i) =>
  recent[Math.floor(i * recent.length / Math.min(sample, recent.length))]);
const mid = Math.floor(matches.length * 0.6);
const targets = ["r21", "r12", "hs", "fs", "hfs"];
const scores = new Map(targets.map(t => [t, new Map()]));
const test = new Map(targets.map(t => [t, { hits: 0, n: 0 }]));
const wilson = vm.runInContext("w95", A.__ctx);
const outcome = new Int8Array(A.ET.length);
const index = new Map(A.ET.map((t, i) => [t, i]));
let predictions = 0;
let derived = 0;

for (let i = 0; i < matches.length; i++) {
  const m = matches[i];
  const gen = A.predsMode(m, 9, "gen");
  const card = A.buildPreds(m, 9, true, true);
  for (const [code, p] of gen) {
    assert.deepEqual(A.pairs(card.get(code), generated.get(code)?.t), A.pairs(p, generated.get(code)?.t));
    const product = generated.get(code);
    assert(A.tOf(m) > (product.cut ?? -Infinity), code);
    if (product.alt || product.agn || product.uya) {
      derived++;
      assert.equal(Object.keys(p.z).length, 1, code);
    }
  }

  const actual = A.actOf(m);
  const chosen = new Map();
  for (const [code, p] of card) {
    predictions++;
    A.evalFast(p, actual, outcome, m);
    for (const t of A.ET) {
      const expected = A.evalType(p, m, t);
      assert.equal(outcome[index.get(t)], expected === null ? -1 : +expected, `${m.id}/${code}/${t}`);
    }
    for (const t of targets) {
      const hit = outcome[index.get(t)];
      if (hit < 0) continue;
      const byCode = scores.get(t);
      const key = code + "|" + A.keyOf(p, t);
      const count = byCode.get(key) || [0, 0];
      if (i < mid) {
        count[0] += hit;
        count[1]++;
        byCode.set(key, count);
      } else if (count[1] >= 5) {
        const rank = wilson(...count);
        const old = chosen.get(t);
        if (!old || rank > old.rank || rank === old.rank && key < old.key) chosen.set(t, { key, rank, hit });
      }
    }
  }
  for (const [target, best] of chosen) {
    const row = test.get(target);
    row.n++;
    row.hits += best.hit;
  }
}
assert(predictions > 0);
console.log(JSON.stringify({
  uniqueFinished: A.uniqFinished.length, checkedMatches: matches.length, predictions, derived,
  trainingMatches: mid, testMatches: matches.length - mid, test: Object.fromEntries(test),
}));
