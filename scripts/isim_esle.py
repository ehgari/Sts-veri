"""Takım adı birleştirme katmanı (kaynaklar arası ad farkı: ESPN / API / football-data / openfootball).
Kural: tahmin yok. Sadece (1) elle yazılmış ALIAS tablosu, (2) aynı normalleştirilmiş ad + uyumlu ülke,
(3) az maçlı adın, tek ve net aday adla kelime kapsaması + uyumlu ülke birleşir. Belirsizler listelenir, birleşmez.
Kullanım: python scripts/isim_esle.py sts-data.json [rapor.md]   (yerinde düzeltir)  ·  build_data.py de çağırır."""
import json, re, sys, collections
try:
    import extra_sources as X
except ImportError:
    from scripts import extra_sources as X

YOUTH = re.compile(r"\b(u\d\d|ii|iii|b|w|women|reserves|youth)\b")
# normalize ad -> normalize ad (elle, doğrulanmış: iki kaynakta aynı takım). Sol taraf ESPN/API yazımı.
PAIRS = [  # (ESPN/API yazımı, geçmiş verideki yazım) — ikisi de veride görülüp aynı takım olduğu elle doğrulananlar
    ("Sparta Prague", "AC Sparta Praha"), ("Omonia Nicosia", "Omonia Nikosia"), ("FC København", "FC Copenhagen"),
    ("Jagiellonia Bialystok", "Jagiellonia"), ("Ferencvaros", "Ferencvárosi TC"), ("Universitatea Craiova", "Univ. Craiova"),
    ("RB Salzburg", "Salzburg"), ("Red Bull Salzburg", "Salzburg"), ("Austria Wien", "Austria Vienna"),
    ("Akron Tolyatti", "Akron Togliatti"), ("Austria Lustenau", "A. Lustenau"), ("Bristol Rovers", "Bristol Rvs"),
    ("Dinamo Moscow", "Dynamo Moscow"), ("Espanyol", "Espanol"), ("FC Nordsjælland", "Nordsjaelland"),
    ("Fortuna Sittard", "For Sittard"), ("Krylia Sovetov", "Krylya Sovetov"), ("Sheffield Wednesday", "Sheffield Weds"),
    ("Sint-Truidense", "St Truiden"),
    ("AEK Athens", "AEK"), ("AEK Athen", "AEK"), ("Crvena Zvezda", "FK Crvena Zvezda"), ("Shakhtar Donetsk", "FK Shakhtar Donetsk"),
    ("Rapid Wien", "SK Rapid"), ("Rapid Vienna", "SK Rapid"), ("Qarabağ Ağdam FK", "Qarabağ FK"), ("Bayern München", "FC Bayern München"),
    ("HJK Helsinki", "HJK"), ("Royale Union Saint-Gilloise", "Union Saint-Gilloise"), ("ŠK Slovan Bratislava", "Slovan Bratislava"),
]
ALIAS = {}
for _a, _b in PAIRS:
    ALIAS[X.key(_a)] = X.key(_b)

def nk(n):
    k = X.key(n)
    k = re.sub(r"\bpiraeus\b", "", k).strip()
    return ALIAS.get(k, k)

def country(g, fdn):
    g = fdn.get(g, g) or ""
    return g.split(" · ")[0] if " · " in g and not g.startswith("World") else None

def compat(a, b):
    return not a or not b or bool(a & b)

def unify(rows, fdn=None, min_orphan=20, subset=False):
    """rows yerinde değişir. Döner: (eşleme sözlüğü ad->kanonik, belirsiz liste)."""
    fdn = fdn or {}
    cnt, ctry, pair = collections.Counter(), collections.defaultdict(set), set()
    for r in rows:
        c = country(r[2], fdn)
        for n in (r[3], r[4]):
            cnt[n] += 1
            if c: ctry[n].add(c)
        pair.add((r[3], r[4]))
    names = list(cnt)
    par = {n: n for n in names}
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    def clash(a, b):
        ra, rb = find(a), find(b)
        if ra == rb: return False
        ma = [n for n in names if find(n) == ra] if False else None
        return False
    members = collections.defaultdict(set)
    for n in names: members[n].add(n)
    def can_join(a, b):
        ra, rb = find(a), find(b)
        if ra == rb: return False
        if bool(YOUTH.search(nk(a))) != bool(YOUTH.search(nk(b))): return False
        ca = set().union(*(ctry[m] for m in members[ra])); cb = set().union(*(ctry[m] for m in members[rb]))
        if not compat(ca, cb): return False
        return not any((x, y) in pair or (y, x) in pair for x in members[ra] for y in members[rb])
    def join(a, b):
        ra, rb = find(a), find(b)
        if cnt[ra] < cnt[rb] or (cnt[ra] == cnt[rb] and ra > rb): ra, rb = rb, ra
        par[rb] = ra; members[ra] |= members.pop(rb)
    bykey = collections.defaultdict(list)
    for n in names: bykey[nk(n)].append(n)
    for k, g in bykey.items():
        g.sort(key=lambda n: -cnt[n])
        for n in g[1:]:
            if can_join(g[0], n): join(g[0], n)
    # az maçlı adlar: tek net kapsama adayı
    tok = collections.defaultdict(set)
    for k in bykey:
        for t in k.split(): tok[t].add(k)
    ambiguous = []
    for n in sorted(names, key=lambda n: cnt[n]):
        if not subset or cnt[n] > min_orphan or find(n) != n: continue
        kn = set(nk(n).split())
        if len(nk(n)) < 4: continue
        cand = {kk for t in kn for kk in tok[t] if kk != nk(n)}
        hit = {kk for kk in cand if kk.split() and (set(kk.split()) < kn or kn < set(kk.split()))}
        tg = {find(m) for kk in hit for m in bykey[kk] if can_join(n, m)}
        tg = {t for t in tg if cnt[t] > cnt[n]}
        if len(tg) == 1: join(next(iter(tg)), n)
        elif len(tg) > 1: ambiguous.append((n, cnt[n], sorted(tg)[:5]))
    mp = {n: find(n) for n in names if find(n) != n}
    for r in rows:
        r[3] = mp.get(r[3], r[3]); r[4] = mp.get(r[4], r[4])
    return mp, ambiguous

WOMEN = re.compile(r"(\.w\.|\.w$|\.w\b|women|wwcq|wworldq|\bw\b)", re.I)
def tag_women(rows):
    """Kadın ligi/turnuvası satırlarında takım adına ' (K)' eki: erkek takımla (Guadalajara, Monterrey...) geçmişi karışmasın. Tekrar çalışsa aynı sonuç."""
    n = 0
    for r in rows:
        if r[2] and WOMEN.search(r[2]):
            for i in (3, 4):
                if not r[i].endswith(" (K)"): r[i] += " (K)"; n += 1
    return n

def finalize(rows, fdn=None, log=None):
    """Ad birleştir + aynı gün/aynı takım tekrarlarını tek kayda indir (İY'li olan kalır). rows yerinde değişir."""
    nw = tag_women(rows)
    if log is not None: log.append(f"Kadın ligi adı etiketi (K): {nw} ad")
    mp, amb = unify(rows, fdn)
    seen, out, dup = {}, [], 0
    for r in rows:
        k = (r[0], r[3], r[4], r[7], r[8])
        o = seen.get(k)
        if o is None: seen[k] = r; out.append(r)
        else:
            dup += 1
            if o[5] is None and r[5] is not None: o[5], o[6] = r[5], r[6]
    rows[:] = out
    if log is not None:
        log.append(f"Ad birleştirme: {len(mp)} ad, {dup} çift satır, belirsiz {len(amb)}: " + "; ".join(f"{a}({c})" for a, c, _ in amb[:20]))
    return mp, amb

if __name__ == "__main__":
    p = sys.argv[1]; d = json.load(open(p, encoding="utf-8"))
    mp, amb = finalize(d["rows"])
    print(len(mp), "ad birleşti,", len(amb), "belirsiz")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
