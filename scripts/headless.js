/* index.html içindeki uygulama kodunu tarayıcısız (Node) çalıştırır.
   GitHub Action'da ön hesap (precompute.js) ve yerel testler için. Uygulamanın kendi fonksiyonları kullanılır: sonuçlar telefondakiyle birebir aynıdır. */
"use strict";
const fs = require("fs"), path = require("path"), vm = require("vm");
function load(htmlPath) {
  const html = fs.readFileSync(htmlPath, "utf8");
  const m = html.match(/<script>([\s\S]*?)<\/script>\s*<\/body>/);
  if (!m) throw Error("script bulunamadı");
  let code = m[1].replace(/\(async function init\(\)\{[\s\S]*?\}\)\(\);\s*$/, "");   // açılış otomatik çalışmasın
  const el = () => { const o = { textContent: "", innerHTML: "", value: "", style: {}, disabled: false, dataset: {}, classList: { add() {}, remove() {}, toggle() {} },
    querySelectorAll: () => [], querySelector: () => null, closest: () => null, selectedOptions: [{ text: "" }], click() {} }; return o; };
  const els = new Map(), store = new Map();
  const ctx = {
    console, setTimeout: (f) => { f(); return 0; }, clearTimeout() {}, setInterval() { return 0; }, Date, Math, JSON, Map, Set, Promise,
    Int8Array, Uint8Array, Int16Array, Int32Array, Float64Array, Array, Object, Number, String, Boolean, RegExp, Error, isNaN, isFinite, parseInt, parseFloat,
    TextDecoder, URL, Blob: class {}, Response: class {}, DecompressionStream: class {}, navigator: {}, location: { protocol: "file:", hostname: "" },
    localStorage: { getItem: k => store.has(k) ? store.get(k) : null, setItem: (k, v) => store.set(k, String(v)), removeItem: k => store.delete(k), key: () => null, length: 0 },
    indexedDB: undefined, fetch: undefined, confirm: () => true, alert() {}, window: {},
    document: { getElementById: id => { if (!els.has(id)) els.set(id, el()); return els.get(id); }, querySelectorAll: () => [], addEventListener() {}, createElement: el, hidden: false },
  };
  ctx.globalThis = ctx;
  vm.createContext(ctx);
  vm.runInContext(code + `
;globalThis.__app={get matches(){return matches},set matches(v){matches=v},get S(){return S},get F(){return F},set F(v){F=v},
 get GEN(){return GEN},set GEN(v){GEN=v},get uniqFinished(){return uniqFinished},settings,PERIODS,WINS,FAMS,ET,
 ozFeat,ozScore,genStd,KPDATA,kpEnsure,titDiscover,runAgn,runAlt,titPred,exHit,htDone,WMIN,NF0,mkPred,capP,COMBOS,kFire,kProto,fdPackToMatches,buildAutoAlias,buildIndex,parseAliases,computeStats,statKey,runGen,runAlt,trainWindowProducts,uyumFor,predsFor,bestFor,tab,rd,comb,genPred,rateM,rate,
 upsert,isFinished,tOf,leagueOf,evalType,signals,pairs,buildPreds,actOf,evalFast,addS,keyOf,CK,predsMode,statsAdd,periodList,PRE_VER,normGen,last15,
 computeStats,matchCard,renderAll,renderTop,renderStatic,detailHtml,filterRow,pkDef,applyF,clearStatCache,ui,GENS,FDO,calcOf,consChoose,consVariants,outOk,get statInfo(){return statInfo}};`, ctx);
  ctx.__app.__ctx = ctx;
  return ctx.__app;
}
module.exports = { load };
