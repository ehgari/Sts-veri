"""STS denklem keşfi (bahis oranı yok, API yok). GitHub Actions'ta çalışır.
  python scripts/kesif.py build  DATA.json OUTDIR      # etken matrisi (K.npz)
  python scripts/kesif.py run    TÜR OUTDIR            # TÜR: MS IYS IYMS IYAU MSAU IYskor MSskor
  python scripts/kesif.py rapor  OUTDIR                # kesif_sonuc.md + kesif_denklem.json
Yöntemler: DN seyrek lojistik denklem · DA karar ağacı toplamı · DNDA ikisinin sıra ortalaması ·
ZN zincir (en ilişkili hücrelerin kaç tanesi aynı yönde eşik üstü) · KŞ 2-4 koşullu kesişim kuralı ·
AĞ düğüm-bağ ağı (etken çiftlerinin birlikte ateşlenince taban üstü kaldıracı; AĞK = küçük kesişim kümesi).
Sızıntısız: her maç sadece kendinden önceki maçlarla. Eski %75 kur, yeni %25 iki yarıda doğrula.
"""
import sys, os, json, re, time, datetime, collections as C, warnings
import numpy as np
warnings.filterwarnings('ignore')

PD = {'10hf': 70, '1ay': 30, '2ay': 61, '6ay': 183, '1y': 365, '4y': 1461}
CMB = [('10hf', n) for n in (1, 3, 5, 7, 10)] + [('1ay', n) for n in (1, 3, 5)] + [('2ay', n) for n in (3, 5, 7)] + \
      [('6ay', n) for n in (5, 7, 10, 20)] + [('1y', n) for n in (7, 10, 20, 40)] + [('4y', n) for n in (10, 20, 40, 90)]
SET = ['EK', 'EZ', 'EG', 'DK', 'DZ', 'DG', 'AK', 'AG']
LGP = ['10hf', '6ay', '1y']
FLW = ['İÖ', 'İG', 'GD', 'ÖK', '2P']   # İY önde, İY geride, geri dönüş (geride iken kaybetmeme), önde iken kazanamama, 2. yarı gol payı
FSRC = [0, 2, 3, 5]                     # akış etkeni: EK, EG, DK, DG
NV = 9                                  # kayıt değerleri: fh fa ih ia + 5 akış


# ---------------------------------------------------------------- BUILD
def build(src, out):
    d = json.load(open(src))

    def dt(s):
        for f in ("%d/%m/%Y", "%d/%m/%y"):
            try: return datetime.datetime.strptime(s, f).date()
            except Exception: pass
    R = sorted([[dt(r[0])] + r[1:] for r in d['rows'] if r[7] is not None and r[8] is not None], key=lambda x: (x[0], x[1] or ''))
    lim = int(os.environ.get('KESIF_LIMIT', '0'))
    if lim: R = R[-lim:]
    M = len(R)
    S = np.full((M, 16, len(CMB), 4), np.nan, np.float32)
    F = np.full((M, len(FSRC), len(CMB), 5), np.nan, np.float32)
    LG = np.full((M, 3, NV), np.nan, np.float32)
    pdv = np.array([PD[p] for p, _ in CMB]); nv = np.array([n for _, n in CMB])

    def feat(a, o):
        if not a: return None
        X = np.array([r[:1 + NV] for r in a[-90:][::-1]], float); age = o - X[:, 0]; V = X[:, 1:]
        cs = np.nancumsum(V, 0); cn = np.cumsum(~np.isnan(V), 0)
        k = (age[None, :] <= pdv[:, None]).sum(1); use = np.minimum(k, nv); ok = use >= np.maximum(1, (nv + 1) // 2)
        o_ = np.full((len(CMB), NV), np.nan)
        i = np.where(ok)[0]; j = use[i] - 1
        v = cs[j] / np.maximum(cn[j], 1); v[cn[j] == 0] = np.nan; o_[i] = v
        return o_

    def rec(o, gf, ga, ih, ia, dv):
        if ih is None or np.isnan(ih): fl = [np.nan] * 5
        else:
            tot = gf + ga
            fl = [float(ih > ia), float(ih < ia), float(ih < ia and gf >= ga), float(ih > ia and gf <= ga),
                  (tot - ih - ia) / tot if tot > 0 else np.nan]
        return (o, gf, ga, ih, ia, *fl, dv)

    H = C.defaultdict(list); A = C.defaultdict(list); G = C.defaultdict(list); HA = C.defaultdict(list); HH = C.defaultdict(list); L = C.defaultdict(list)
    DAY = np.zeros(M, int); DIV = []; ACT = np.zeros((M, 4), float); t = time.time()
    for i, m in enumerate(R):
        Dd, _, dv, h, a, hh, ha, fh, fa = m[:9]; o = Dd.toordinal(); DAY[i] = o; DIV.append(dv)
        ACT[i] = [np.nan if hh is None else hh, np.nan if ha is None else ha, fh, fa]
        srcs = [H[h], A[h], G[h], A[a], H[a], G[a], HA[(h, a)], HH[(h, a)]]
        for s, lst in enumerate(srcs):
            f = feat(lst, o)
            if f is not None:
                S[i, s] = f[:, :4]
                if s in FSRC: F[i, FSRC.index(s)] = f[:, 4:]
            f = feat([r for r in lst[-200:] if r[-1] == dv], o)
            if f is not None: S[i, 8 + s] = f[:, :4]
        lg = L[dv][-800:]
        for pi, p in enumerate(LGP):
            x = [r for r in lg if o - r[0] <= PD[p]]
            if len(x) >= 20: LG[i, pi] = np.nanmean(np.array([r[1:1 + NV] for r in x], float), 0)
        ih, ia = (hh, ha) if hh is not None else (np.nan, np.nan)
        rh = rec(o, fh, fa, ih, ia, dv); ra = rec(o, fa, fh, ia, ih, dv)
        H[h].append(rh); A[a].append(ra); G[h].append(rh); G[a].append(ra); HA[(h, a)].append(rh)
        L[dv].append(rh); HH[(h, a)].append(rh); HH[(a, h)].append(ra)
        if i % 10000 == 0: print('build', i, M, round(time.time() - t), flush=True)
    os.makedirs(out, exist_ok=True)
    np.savez_compressed(f'{out}/K.npz', S=S, F=F, LG=LG, DAY=DAY, DIV=np.array(DIV), ACT=ACT)
    print('build ok', M, round(time.time() - t))


# ---------------------------------------------------------------- RUN
HFS = [(0,0,0,0),(0,0,1,0),(0,0,0,1),(0,0,1,1),(1,0,1,0),(1,0,2,0),(1,0,1,1),(1,0,2,1),(0,1,0,1),(0,1,0,2),(0,1,1,1),(1,1,1,1),(1,1,2,1),(1,1,1,2),(1,1,2,2),(2,0,2,0),(2,0,3,0),(2,1,2,1),(0,2,0,2),(2,0,2,1)]   # İY+MS skor: İY a-b / MS c-d
TYPES = {'IYMSskor': 'IYMS', 'MS': 'MS', 'IYS': 'IY', 'IYMS': 'IYMS', 'IYAU': 'IY', 'MSAU': 'MS', 'IYskor': 'IY', 'MSskor': 'MS'}
SCI = [(0, 0), (1, 0), (0, 1), (1, 1), (2, 0), (0, 2), (2, 1), (1, 2), (2, 2)]
SCM = SCI + [(3, 0), (3, 1), (0, 3), (1, 3), (3, 2), (2, 3)]
QS = (0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.3)


def run(TYPE, out):
    from scipy.stats import poisson
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    z = np.load(f'{out}/K.npz', allow_pickle=True); S = z['S']; F = z['F']; LGF = z['LG']; DAY = z['DAY']; ACT = z['ACT']; M = len(DAY)
    lg = np.where(np.isnan(LGF[:, 2, :4]), LGF[:, 1, :4], LGF[:, 2, :4])
    lgH, lgA, liH, liA = [lg[:, k] for k in range(4)]
    REF = {'K': (0, 1), 'Z': (1, 0), 'G': (2, 2)}; DMAP = {'K': (1, 0), 'Z': (0, 1), 'G': (2, 2)}

    def side(E, D, c, io):
        gE, cE, gD, cD = S[:, E, c, 0 + 2 * io], S[:, E, c, 1 + 2 * io], S[:, D, c, 0 + 2 * io], S[:, D, c, 1 + 2 * io]
        h, a = (liH, liA) if io else (lgH, lgA); al = (h + a) / 2; Rr = [h, a, al]
        eK = SET[E % 8][1]; dK = SET[D % 8][1]
        rgE = Rr[REF[eK][0]]; rcE = Rr[REF[eK][1]]; rgD = Rr[DMAP[dK][0]]; rcD = Rr[DMAP[dK][1]]
        return {'O': ((gE + cD) / 2, (gD + cE) / 2), 'X': (gE * cD / al, gD * cE / al),
                'L': (h * (gE / rgE) * (cD / rcD), a * (gD / rgD) * (cE / rcE)), 'Ş': (np.sqrt(gE * cD), np.sqrt(gD * cE))}
    cells = []; LAM = []
    for T in (0, 8):
        for c, (p, n) in enumerate(CMB):
            for e, dd in [(0, 3), (1, 4), (2, 5), (0, 5), (2, 3)]:
                a = side(e + T, dd + T, c, 1); b = side(e + T, dd + T, c, 0)
                for k in 'OXLŞ':
                    cells.append(f"{k}{n}{SET[e]}{SET[dd]}{'T' if T else ''}·{p}"); LAM.append(np.stack([a[k][0], a[k][1], b[k][0], b[k][1]], 1))
            for s in (6, 7):
                cells.append(f"O{n}{SET[s]}{'T' if T else ''}·{p}"); LAM.append(np.stack([S[:, s + T, c, 2], S[:, s + T, c, 3], S[:, s + T, c, 0], S[:, s + T, c, 1]], 1))
    cells.append('Lig·1y'); LAM.append(np.stack([liH, liA, lgH, lgA], 1))
    LAM = np.clip(np.stack(LAM, 1), 0.02, 6).astype(np.float32); K = LAM.shape[1]
    # akış etkenleri (ham oran)
    fnames = []; FX = []
    for si, s in enumerate(FSRC):
        for c, (p, n) in enumerate(CMB):
            for k in range(5): fnames.append(f"{FLW[k]}{n}{SET[s]}·{p}"); FX.append(F[:, si, c, k])
    for pi, p in enumerate(LGP):
        for k in range(5): fnames.append(f"{FLW[k]}Lig·{p}"); FX.append(LGF[:, pi, 4 + k])
    FX = np.stack(FX, 1).astype(np.float32)
    print(TYPE, 'hücre', K, 'akış', FX.shape[1], flush=True)

    ah, aa, bh, ba = ACT.T; Gg = np.arange(10)
    def pmf(l): return poisson.pmf(Gg, l[..., None]).astype(np.float32)
    def rp(ph, pa):
        cdf = np.cumsum(pa, -1); w = (ph[..., 1:] * cdf[..., :-1]).sum(-1); x = (ph * pa).sum(-1); return np.stack([w, x, 1 - w - x], -1)
    def tot(ph, pa):
        t = np.zeros(ph.shape[:-1] + (10,), np.float32)
        for i in range(10): t[..., i:] += ph[..., i:i + 1] * pa[..., :10 - i]
        return t
    def res(x, y): return np.where(x > y, '1', np.where(x == y, 'X', '2'))
    iyok = ~np.isnan(ah); msok = np.ones(M, bool)
    LINES = {'IYAU': ['0.5', '1.5', '2.5'], 'MSAU': ['0.5', '1.5', '2.5', '3.5', '4.5']}.get(TYPE, [])
    if TYPE == 'IYskor': Y = {f'{a}-{b}': (ah == a) & (aa == b) for a, b in SCI}; OK = iyok
    if TYPE == 'MSskor': Y = {f'{a}-{b}': (bh == a) & (ba == b) for a, b in SCM}; OK = msok
    if TYPE == 'IYS': r = res(ah, aa); Y = {k: r == k for k in '1X2'}; OK = iyok
    if TYPE == 'IYMSskor': Y = {f'{a}-{b}/{c}-{d}': (ah == a) & (aa == b) & (bh == c) & (ba == d) for a, b, c, d in HFS}; OK = iyok
    if TYPE == 'MS': r = res(bh, ba); Y = {k: r == k for k in '1X2'}; OK = msok
    if TYPE == 'IYMS': r1 = res(ah, aa); r2 = res(bh, ba); Y = {f'{i}/{j}': (r1 == i) & (r2 == j) for i in '1X2' for j in '1X2'}; OK = iyok
    if TYPE in ('IYAU', 'MSAU'):
        t = ah + aa if TYPE == 'IYAU' else bh + ba; Y = {}; OK = iyok if TYPE == 'IYAU' else msok
        for ln in LINES: Y[ln + 'A'] = t < float(ln); Y[ln + 'Ü'] = t > float(ln)

    def probs(sl):
        Lm = LAM[:, sl]; o = {}
        if TYPE in ('IYskor', 'IYS', 'IYAU', 'IYMS', 'IYMSskor'): pih, pia = pmf(Lm[..., 0]), pmf(Lm[..., 1])
        if TYPE in ('MSskor', 'MS', 'MSAU', 'IYMS', 'IYMSskor'): pmh, pma = pmf(Lm[..., 2]), pmf(Lm[..., 3])
        if TYPE == 'IYskor':
            for a, b in SCI: o[f'{a}-{b}'] = pih[..., a] * pia[..., b]
        if TYPE == 'IYMSskor':   # sıralama için yaklaşık olasılık (İY skor olasılığı × MS skor olasılığı, MS≥İY şartıyla)
            for a, b, c, d in HFS: o[f'{a}-{b}/{c}-{d}'] = pih[..., a] * pia[..., b] * pmh[..., c] * pma[..., d]
        if TYPE == 'MSskor':
            for a, b in SCM: o[f'{a}-{b}'] = pmh[..., a] * pma[..., b]
        if TYPE == 'IYS': r = rp(pih, pia); o.update({'1': r[..., 0], 'X': r[..., 1], '2': r[..., 2]})
        if TYPE == 'MS': r = rp(pmh, pma); o.update({'1': r[..., 0], 'X': r[..., 1], '2': r[..., 2]})
        if TYPE == 'IYMS':
            r1 = rp(pih, pia); r2 = rp(pmh, pma)
            for i in range(3):
                for j in range(3): o[f'{"1X2"[i]}/{"1X2"[j]}'] = r1[..., i] * r2[..., j]
        if TYPE in ('IYAU', 'MSAU'):
            cs = np.cumsum(tot(pih, pia) if TYPE == 'IYAU' else tot(pmh, pma), -1)
            for ln in LINES: k = int(float(ln)); o[f'{ln}A'] = cs[..., k]; o[f'{ln}Ü'] = 1 - cs[..., k]
        return o
    P = {}
    for s0 in range(0, K, 128):
        for k, v in probs(slice(s0, min(K, s0 + 128))).items(): P.setdefault(k, []).append(v.astype(np.float16))
    P = {k: np.concatenate(v, 1) for k, v in P.items()}; del LAM

    t0 = DAY.min() + 120; ci = CMB.index(('4y', 10))
    valid = OK & (DAY >= t0) & ~np.isnan(S[:, 2, ci, 0]) & ~np.isnan(S[:, 5, ci, 0])
    idx = np.where(valid)[0]; idx = idx[np.argsort(DAY[idx], kind='stable')]; ntr = int(len(idx) * .75); nh = (len(idx) - ntr) // 2
    tr, h1, h2 = idx[:ntr], idx[ntr:ntr + nh], idx[ntr + nh:]; te = idx[ntr:]
    WT = (DAY[te].max() - DAY[te].min() + 1) / 7; WTR = (DAY[tr].max() - DAY[tr].min() + 1) / 7
    names = cells + fnames
    print(TYPE, 'maç', len(idx), 'eğitim', ntr, 'test hf', round(WT, 1), flush=True)

    def pct(sc, ref):  # eğitim dağılımına göre yüzdelik
        s = np.sort(ref[~np.isnan(ref)]); return np.searchsorted(s, np.nan_to_num(sc, nan=-1e9)) / max(1, len(s))

    def evalmask(y, kr, mask, q, base):
        thk = np.quantile(kr[tr], 1 - q) if q < 1 else -1
        r = {'q': float(q)}
        for nm, ix in (('tr', tr), ('h1', h1), ('h2', h2)):
            mm = ix[mask[ix]]; mk = ix[kr[ix] >= thk]
            r[nm] = float(y[mm].mean()) if len(mm) else 0.; r['n' + nm] = int(len(mm)); r['k' + nm] = float(y[mk].mean()) if len(mk) else 0.
        r['hf'] = (r['nh1'] + r['nh2']) / WT
        lift = base + 0.10 if base >= 0.10 else 2 * base
        r['pass'] = bool(min(r['nh1'], r['nh2']) >= 15 and min(r['h1'], r['h2']) >= lift and
                         min(r['h1'] - r['kh1'], r['h2'] - r['kh2']) >= 0.02 and r['tr'] - min(r['h1'], r['h2']) <= 0.12)
        return r

    def rows_for(y, kr, sc, base):
        o = []
        for q in QS:
            th = np.quantile(sc[tr], 1 - q); r = evalmask(y, kr, sc >= th, q, base); r['th'] = float(th); o.append(r)
        return o

    rng = np.random.default_rng(7); OUT = {}; PERM = C.Counter()
    KCLS = [x for x in os.environ.get('KESIF_CLS', '').split(',') if x]
    for cl in P:
        if KCLS and cl not in KCLS: continue
        tc = time.time()
        y = Y[cl].astype(int); base = float(y[te].mean())
        X = np.concatenate([P[cl].astype(np.float32), FX], 1)
        med = np.nanmedian(X[tr], 0); med = np.nan_to_num(med); Xi = np.where(np.isnan(X), med, X)
        mu = Xi[tr].mean(0); sd = Xi[tr].std(0) + 1e-6; Z = ((Xi - mu) / sd).astype(np.float32); del Xi
        kr = np.nanmean(P[cl].astype(np.float32), 1)
        res_cl = {'base': base, 'tbase': float(y[tr].mean()), 'M': {}}
        for perm in (False, True):
            ytr = rng.permutation(y[tr]) if perm else y[tr]
            yc = (ytr - ytr.mean()) / (ytr.std() + 1e-9)
            cor = np.nan_to_num((Z[tr] * yc[:, None]).mean(0)); sgn = np.sign(cor); cor = np.abs(cor)
            sel = []; sub = Z[tr[:8000]]
            for j in np.argsort(-cor):
                if len(sel) >= 150: break
                if all(abs(np.corrcoef(sub[:, j], sub[:, s])[0, 1]) < 0.97 for s in sel[-40:]): sel.append(j)
            # DN
            best = None
            for c_ in (0.0002, 0.0005, 0.001, 0.002, 0.004, 0.008, 0.015, 0.03, 0.06):
                m = LogisticRegression(penalty='l1', C=c_, solver='liblinear', max_iter=300).fit(Z[tr][:, sel], ytr)
                nz = (m.coef_[0] != 0).sum()
                if nz > 12: break
                if nz > 0: best = m
            meth = {}
            if best is not None:
                sdn = Z[:, sel] @ best.coef_[0] + best.intercept_[0]; meth['DN'] = sdn
            # KŞ: 2-4 koşullu kesişim kuralları
            nmin = max(40, int(0.3 * WTR * 0.75))
            cand = []
            for j in sel[:60]:
                v = Z[:, j] * sgn[j]
                for qq in (0.5, 0.7, 0.8, 0.9, 0.95): cand.append((j, float(np.quantile(v[tr], qq)), v))
            def prec(mask): m_ = mask[tr]; n_ = m_.sum(); return (ytr[m_].mean() if n_ >= nmin else -1), n_
            singles = sorted([(prec(v >= th)[0], k) for k, (j, th, v) in enumerate(cand)], reverse=True)
            rules = []; used = set()
            for p0, k0 in singles:
                if len(rules) >= 6: break
                if cand[k0][0] in used or p0 < 0: continue
                used.add(cand[k0][0]); conds = [k0]; mask = cand[k0][2] >= cand[k0][1]; pb = p0
                for _ in range(3):
                    bestk = None
                    for k, (j, th, v) in enumerate(cand):
                        if any(cand[c][0] == j for c in conds): continue
                        pk, _ = prec(mask & (v >= th))
                        if pk > pb + 0.005: pb, bestk = pk, k
                    if bestk is None: break
                    conds.append(bestk); mask = mask & (cand[bestk][2] >= cand[bestk][1])
                rules.append((conds, mask))
            # AĞ: düğümler = en ilişkili etkenler (ateşleme = 80. yüzdelik üstü); bağ = birlikte ateşlenince sonucun taban üstü kaldıracı.
            # Küçük kümeler (en az etken) kesişim; skor = bağ ağırlıklı kümeler toplamı (merkeze yakınlık = bağ gücü).
            nd = sel[:60]; Bf = np.stack([(Z[:, j] * sgn[j]) >= np.quantile(Z[tr, j] * sgn[j], 0.8) for j in nd], 1)
            Btr = Bf[tr]; ptr = float(ytr.mean()); edges = []
            for a_ in range(len(nd)):
                for b_ in range(a_ + 1, len(nd)):
                    m_ = Btr[:, a_] & Btr[:, b_]; n_ = int(m_.sum())
                    if n_ >= nmin: edges.append((float(ytr[m_].mean() - ptr), a_, b_))
            edges.sort(reverse=True); topE = [e for e in edges[:40] if e[0] > 0]
            hub = C.Counter()
            for w_, a_, b_ in topE: hub[a_] += w_; hub[b_] += w_
            agsc = np.zeros(M, np.float32)
            for w_, a_, b_ in topE: agsc += w_ * (Bf[:, a_] & Bf[:, b_])
            # 3'lü/4'lü küme: en iyi kenara bağı en güçlü düğümleri ekle
            clusters = []
            for w_, a_, b_ in topE[:8]:
                mem = [a_, b_]; mk_ = Btr[:, a_] & Btr[:, b_]; pb = float(ytr[mk_].mean())
                for _ in range(2):
                    bk = None
                    for c_ in range(len(nd)):
                        if c_ in mem: continue
                        m2 = mk_ & Btr[:, c_]
                        if m2.sum() >= nmin and ytr[m2].mean() > pb + 0.005: pb, bk = float(ytr[m2].mean()), c_
                    if bk is None: break
                    mem.append(bk); mk_ = mk_ & Btr[:, bk]
                clusters.append(mem)
            if perm:
                n = 0
                n += sum(r['pass'] for r in rows_for(y, kr, agsc + 1e-6 * Z[:, nd[0]], base)) if topE else 0
                if 'DN' in meth: n += sum(r['pass'] for r in rows_for(y, kr, meth['DN'], base))
                for conds, mask in rules:
                    n += evalmask(y, kr, mask, max(1e-4, mask[tr].mean()), base)['pass']
                PERM[TYPE] += n; continue
            # DA, DNDA, ZN
            # DA: küçük ağaç toplamı (uygulamaya taşınabilsin diye 60 ağaç, en çok 8 yaprak)
            hg = HistGradientBoostingClassifier(max_iter=60, learning_rate=0.12, max_leaf_nodes=8, min_samples_leaf=80,
                                                l2_regularization=1.0, random_state=1).fit(X[tr][:, sel], ytr)
            meth['DA'] = hg.predict_proba(X[:, sel])[:, 1]
            res_cl['da'] = da_export(hg, sel, names, X, tr)
            QG = np.linspace(0, 1, 201)
            if 'DN' in meth:
                meth['DNDA'] = (pct(meth['DN'], meth['DN'][tr]) + pct(meth['DA'], meth['DA'][tr])) / 2
                res_cl['qdn'] = [round(float(v), 5) for v in np.quantile(meth['DN'][tr], QG)]
                res_cl['qda'] = [round(float(v), 6) for v in np.quantile(meth['DA'][tr], QG)]
            top = sel[:30]; zn = np.zeros(M, np.float32)
            for j in top:
                v = Z[:, j] * sgn[j]; zn += (v >= np.quantile(v[tr], 0.8))
            meth['ZN'] = zn   # saf sayı (eşitlikte hepsi dahil): uygulama 'sayı ≥ eşik' ile birebir aynı
            for k, sc in meth.items(): res_cl['M'][k] = {'rows': rows_for(y, kr, sc, base)}
            if best is not None:
                w = best.coef_[0]; nzi = np.where(w != 0)[0]
                res_cl['terms'] = sorted([(float(w[i]), names[sel[i]]) for i in nzi], key=lambda x: -abs(x[0]))
                res_cl['eq'] = {'cells': [names[sel[i]] for i in nzi], 'w': [float(w[i]) for i in nzi], 'mu': [float(mu[sel[i]]) for i in nzi],
                                'sd': [float(sd[sel[i]]) for i in nzi], 'med': [float(med[sel[i]]) for i in nzi], 'b': float(best.intercept_[0])}
            # ZN: hücre listesi + eşikler kaydedilir (uygulama: sayı ≥ eşik)
            res_cl['znc'] = [[names[j_], int(sgn[j_]), round(float(mu[j_]), 5), round(float(sd[j_]), 5), round(float(med[j_]), 5), round(float(np.quantile(Z[tr, j_] * sgn[j_], 0.8)), 5)] for j_ in top]
            res_cl['topcells'] = [names[j] for j in top[:6]]
            if topE:
                sc_ = agsc + 1e-6 * Z[:, nd[0]]
                res_cl['M']['AĞ'] = {'rows': rows_for(y, kr, sc_, base)}
                un = sorted({a_ for _, a_, b_ in topE} | {b_ for _, a_, b_ in topE})
                res_cl['ag'] = {'nodes': [[names[nd[a_]], int(sgn[nd[a_]]), round(float(mu[nd[a_]]), 5), round(float(sd[nd[a_]]), 5), round(float(med[nd[a_]]), 5),
                                           round(float(np.quantile(Z[tr, nd[a_]] * sgn[nd[a_]], 0.8)), 5)] for a_ in un],
                                'edges': [[round(float(w_), 5), un.index(a_), un.index(b_)] for w_, a_, b_ in topE]}
                res_cl['agn'] = {names[j_]: [int(sgn[j_]), round(float(mu[j_]), 5), round(float(sd[j_]), 5), round(float(med[j_]), 5), round(float(np.quantile(Z[tr, j_] * sgn[j_], 0.8)), 5)] for j_ in nd}
                res_cl['aghub'] = [names[nd[a_]] for a_, _ in hub.most_common(4)]
                res_cl['agedges'] = [(round(w_, 3), names[nd[a_]], names[nd[b_]]) for w_, a_, b_ in topE[:3]]
                cr = []
                for mem in clusters:
                    mk_ = np.ones(M, bool)
                    for a_ in mem: mk_ &= Bf[:, a_]
                    r = evalmask(y, kr, mk_, max(1e-4, float(mk_[tr].mean())), base)
                    r['rule'] = [names[nd[a_]] for a_ in mem]; cr.append(r)
                res_cl['M']['AĞK'] = {'rows': cr}
            krs = []
            for conds, mask in rules:
                r = evalmask(y, kr, mask, max(1e-4, mask[tr].mean()), base)
                r['rule'] = [f"{names[cand[c][0]]} {'≥' if sgn[cand[c][0]] > 0 else '≤'} {float(cand[c][1] * sgn[cand[c][0]] * sd[cand[c][0]] + mu[cand[c][0]]):.3g}" for c in conds]
                krs.append(r)
            res_cl['M']['KŞ'] = {'rows': krs}
        OUT[cl] = res_cl
        np_ = {k: sum(r['pass'] for r in v['rows']) for k, v in res_cl['M'].items()}
        print(TYPE, cl, 'taban %.3f' % base, 'geçen', np_, round(time.time() - tc), 's', flush=True)
    json.dump({'WT': WT, 'ntr': ntr, 'nte': len(te), 'perm': PERM[TYPE], 'cls': OUT}, open(f'{out}/o_{TYPE}.json', 'w'), ensure_ascii=False)


def da_export(hg, sel, names, X, tr):
    """HistGradientBoosting -> küçük JSON: uf=kullanılan hücreler, base=başlangıç log-oran, t=ağaçlar ([f,eşik,sol,sağ,eksikSola] veya [-1,değer])."""
    uf = sorted({int(n['feature_idx']) for pl in hg._predictors for n in pl[0].nodes if not n['is_leaf']})
    trees = []
    for pl in hg._predictors:
        t = []
        for n in pl[0].nodes:
            if n['is_leaf']: t.append([-1, round(float(n['value']), 5)])
            else: t.append([uf.index(int(n['feature_idx'])), float(n['num_threshold']), int(n['left']), int(n['right']), int(n['missing_go_to_left'])])
        trees.append(t)
    return {'uf': [names[sel[i]] for i in uf], 'base': round(float(np.ravel(hg._baseline_prediction)[0]), 5), 't': trees}


# ---------------------------------------------------------------- RAPOR
LBL = {'MS': 'MS', 'IYS': 'İYS', 'IYMS': 'İY/MS', 'IYAU': 'İY A/Ü', 'MSAU': 'MS A/Ü', 'IYskor': 'İY skor', 'MSskor': 'MS skor', 'IYMSskor': 'İY+MS skor'}
def code(c): return re.sub('·.*', '', c)


def rapor(out):
    L = []; EQ = {}; MOD = {}; miss = []; perm = {}; real = {}
    hdr = '| Tür sınıf | Alt protokol | Y1 / Y2 (n) | Eğitim | Maç/hf | Taban | KR Y1/Y2 | Ayrıntı |\n|---|---|---|---|---|---|---|---|'
    for t, tc in TYPES.items():
        f = f'{out}/o_{t}.json'
        if not os.path.exists(f): L.append(f'\n### {LBL[t]}: çalışmadı'); continue
        d = json.load(open(f)); perm[t] = d['perm']; real[t] = 0; part = []
        for cl, v in d['cls'].items():
            found = False
            ZC = [x for x in os.environ.get('KESIF_ZAYIF', '').split(',') if x]   # örn. IYMS2/1,IYMS1/2,IYMS0/0,IYAU0.5A
            def emit(mk, ok, weak):
                nonlocal found
                for i, r in enumerate(ok[:2], 1):
                    found = True
                    if mk == 'AĞK': ana = code(v['aghub'][0] if v.get('aghub') else r['rule'][0]); det = 'küme: ' + ' & '.join(r['rule']) + ' (hepsi üst %20)'
                    elif mk == 'AĞ': ana = code(v['aghub'][0]); det = f"ilk %{100 * r['q']:g}; merkez düğümler: " + ', '.join(v['aghub'][:3]) + '; en güçlü bağ: ' + ' ~ '.join(v['agedges'][0][1:])
                    elif mk == 'KŞ': ana = code(r['rule'][0].split(' ')[0]); det = ' & '.join(r['rule'])
                    else:
                        terms = v.get('terms') or [(0, c) for c in v['topcells']]
                        ana = code(next((c for w, c in terms if not c.startswith('Lig')), terms[0][1]))
                        det = (', '.join(f"{c}({w:+.2f})" for w, c in terms[:4]) if mk == 'DN' else
                               f"ilk %{100 * r['q']:g}; ana halkalar: " + ', '.join(c for _, c in terms[:3]))
                        if mk == 'DN': det = f"ilk %{100 * r['q']:g}; " + det
                    if weak: det = 'ZAYIF (taban üstü şartı geçmedi, kullanıcı önceliği ile eklendi); ' + det
                    k = f"{mk}-{ana}-{tc}{cl}.{i}"
                    part.append(f"| {LBL[t]} {cl} | {k} | %{100 * r['h1']:.0f} / %{100 * r['h2']:.0f} ({r['nh1']}/{r['nh2']}) | %{100 * r['tr']:.0f} | "
                                f"{r['hf']:.1f} | %{100 * v['base']:.0f} | %{100 * r['kh1']:.0f} / %{100 * r['kh2']:.0f} | {det} |")
                    if mk == 'DN' and 'eq' in v: EQ[k] = {'eşik': r['th'], **v['eq']}
                    if mk == 'KŞ': EQ[k] = {'kural': r['rule']}
                    if mk == 'AĞK': EQ[k] = {'agk': [[n_, *v['agn'][n_]] for n_ in r['rule']]}
                    if mk == 'ZN' and v.get('znc'): EQ[k] = {'zn': v['znc'], 'th': r['th']}
                    if mk == 'AĞ': EQ[k] = {'ag': v['ag'], 'th': r['th']}
                    if mk == 'DA': EQ[k] = {'da': f'{t}|{cl}', 'th': r['th']}; MOD[f'{t}|{cl}'] = v['da']
                    if mk == 'DNDA' and 'eq' in v:
                        EQ[k] = {'da': f'{t}|{cl}', 'dn': v['eq'], 'qdn': v['qdn'], 'qda': v['qda'], 'th': r['th']}; MOD[f'{t}|{cl}'] = v['da']
            for mk in ('DN', 'DA', 'DNDA', 'ZN', 'KŞ', 'AĞ', 'AĞK'):
                if mk not in v['M']: continue
                ok = [r for r in v['M'][mk]['rows'] if r['pass'] and r['hf'] >= 0.3]
                real[t] += sum(r['pass'] for r in v['M'][mk]['rows'])
                ok.sort(key=lambda r: -min(r['h1'], r['h2']))
                emit(mk, ok, False)
            if not found and ((t + cl) in ZC or 'ALL' in ZC):   # zayıf ama dönemsel: her yöntemden en iyi (iki yarıda ≥8 maç, ≥0.1 maç/hf), ilk 2 yöntem
                best = []
                for mk in ('DN', 'DA', 'DNDA', 'ZN', 'KŞ', 'AĞ', 'AĞK'):
                    if mk not in v['M']: continue
                    ok = [r for r in v['M'][mk]['rows'] if min(r['nh1'], r['nh2']) >= 8 and r['hf'] >= 0.1 and min(r['h1'], r['h2']) > 0]
                    ok.sort(key=lambda r: -(min(r['h1'], r['h2']) - v['base']))
                    if ok: best.append((min(ok[0]['h1'], ok[0]['h2']) - v['base'], mk, ok[:1]))
                best.sort(key=lambda x: -x[0])
                for _, mk, ok in best[:3]: emit(mk, ok, True)
            if not found: miss.append(f'{LBL[t]} {cl}')
        L.append(f'\n### {LBL[t]} (test {d["WT"]:.0f} hf, şans kontrolü: gerçek {real[t]} geçiş / karıştırılmış {perm[t]})\n' + hdr)
        L += part or ['| — | bulunamadı | | | | | | |']
    flow = sum(1 for l in L if any(f in l for f in FLW))
    top = ['# STS keşif sonucu (GitHub Actions)', f'Tarih: {datetime.date.today()} · bahis oranı yok · sızıntısız, eski %75 kur, yeni %25 iki yarıda doğrula.',
           'Geçme: iki yarıda yarı başına ≥15 maç, ≥ taban+10 puan (nadirde 2×taban), KR karmayı iki yarıda ≥2 puan geç, eğitimden düşüş ≤12 puan, haftada ≥0.3 maç.',
           'Kod: ÜRETEÇ-ana-TÜR.no (DN denklem, DA ağaç, DNDA ikisi birlikte, ZN zincir, KŞ kesişim). Akış etkenleri: İÖ İY önde, İG İY geride, GD geri dönüş, ÖK önde iken kazanamama, 2P 2. yarı gol payı.',
           f'Akış etkeni geçen satırlarda görünüyor: {flow} satır.',
           '\n## Bulunamayanlar\n' + (', '.join(miss) or 'yok')]
    open(f'{out}/kesif_sonuc.md', 'w').write('\n'.join(top + ['\n## Bulunanlar'] + L) + '\n')
    json.dump(EQ, open(f'{out}/kesif_denklem.json', 'w'), ensure_ascii=False, indent=0)
    json.dump(MOD, open(f'{out}/kesif_modeller.json', 'w'), ensure_ascii=False, separators=(',', ':'))
    print('rapor ok', len(EQ))


if __name__ == '__main__':
    a = sys.argv
    if a[1] == 'build': build(a[2], a[3])
    elif a[1] == 'run': run(a[2], a[3])
    elif a[1] == 'rapor': rapor(a[2])
