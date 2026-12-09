"""Ek kaynaklar: openfootball UEFA (ŞL/AL/KL, İY dahil) + API-Football günlük arşiv (tüm kupalar/UEFA/hazırlık).
Satır biçimi sts-fd-1 ile aynı; 'div' alanına organizasyon (grup) adı yazılır. Takım adları otomatik eşleşir."""
import json, os, re, datetime, unicodedata, urllib.request

OF = "https://raw.githubusercontent.com/openfootball/champions-league/master/{}/{}.txt"
UEFA = {"cl": "UEFA Champions League", "el": "UEFA Europa League", "conf": "UEFA Conference League"}
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
STOP = set("fc cf sk ac afc sc ssc club de du futbol football fk nk sv vfl vfb as us rc cd ud sd sporting clube calcio "
           "1 1. bk if ik aik ss sl cp ca rsc kv kaa krc spor kulubu jk fsv tsg bsc hsk gnk pfc".split())

def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (personal STS app)", **(headers or {})})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def key(name):
    s = re.sub(r"\s*\([A-Z]{2,3}\)\s*$", "", name)
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    for a, b in (("saint germain", "sg"), ("atletico", "ath"), ("athletic club", "ath bilbao"), ("internazionale", "inter"), ("manchester united", "man united"), ("manchester city", "man city")):
        s = s.replace(a, b)
    toks = [t for t in re.split(r"[^a-z0-9]+", s) if t and t not in STOP]
    return " ".join(toks) or s

class Matcher:
    """Kaynak adını mevcut (football-data) adına çevirir: anahtar eşitliği, sonra tek aday kapsama."""
    def __init__(self, names):
        self.names = {}
        for n in names: self.names.setdefault(key(n), n)
        self.cache = {}
    def __call__(self, name):
        if name in self.cache: return self.cache[name]
        k, clean = key(name), re.sub(r"\s*\([A-Z]{2,3}\)\s*$", "", name).strip()
        res = self.names.get(k)
        if not res and len(k) >= 4:
            kt = set(k.split())
            c = [v for kk, v in self.names.items() if kk and kk.split()[0] == k.split()[0] and (set(kk.split()) <= kt or kt <= set(kk.split()))]
            res = c[0] if len(set(c)) == 1 else None
        self.cache[name] = res or clean
        return self.cache[name]

def openfootball(seasons, match):
    rows, log = [], []
    for s in seasons:
        for code, grp in UEFA.items():
            try: text = fetch(OF.format(s, code)).decode("utf-8")
            except Exception: continue
            y1, y2 = int(s[:4]), int(s[:4]) + 1
            day, time, n = None, "", 0
            for line in text.splitlines():
                m = re.match(r"\s*(?:\w{3}\s+)?(\w{3})\s+(\d{1,2})(?:\s+(\d{4}))?\s*$", line)
                if m and m.group(1) in MON:
                    mo = MON[m.group(1)]; yr = int(m.group(3)) if m.group(3) else (y1 if mo >= 7 else y2)
                    day = f"{int(m.group(2)):02d}/{mo:02d}/{yr}"; continue
                m = re.match(r"\s*(?:(\d{1,2}[:.]\d{2})\s+)?(.+?)\s+v\s+(.+?)\s+(\d+)-(\d+)\s+\((\d+)-(\d+)\)", line)
                if m and day:
                    if m.group(1): time = m.group(1).replace(".", ":")
                    away = re.split(r"\s{2,}|\s@\s", m.group(3))[0]
                    fh, fa, hh, ha = map(int, m.group(4, 5, 6, 7))
                    rows.append([day, time, grp, match(m.group(2).strip()), match(away.strip()), hh, ha, fh, fa]); n += 1
            log.append(f"{s} {grp}: {n}")
    return rows, log

ARCH = "archive"
def api_archive(match):
    """API-Football: dünün biten maçlarını arşive ekler (1 istek/gün), sonra tüm arşivi döndürür."""
    os.makedirs(ARCH, exist_ok=True); log = []
    k = os.environ.get("APIFOOTBALL_KEY")
    if k:
        d = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        path = os.path.join(ARCH, f"api-{d[:7]}.json")
        try:
            resp = json.loads(fetch(f"https://v3.football.api-sports.io/fixtures?date={d}", {"x-apisports-key": k}))
            got = []
            for f in resp.get("response", []):
                sc, st = f.get("score", {}), f["fixture"]["status"]["short"]
                ht, ft = sc.get("halftime") or {}, sc.get("fulltime") or {}
                if st not in ("FT", "AET", "PEN") or None in (ht.get("home"), ht.get("away"), ft.get("home"), ft.get("away")): continue
                lg = f["league"]; dt = f["fixture"]["date"]
                got.append({"id": f["fixture"]["id"], "date": dt, "country": lg.get("country"), "league": lg.get("name"),
                            "type": lg.get("type"), "home": f["teams"]["home"]["name"], "away": f["teams"]["away"]["name"],
                            "ht": [ht["home"], ht["away"]], "ft": [ft["home"], ft["away"]]})
            old = json.load(open(path)) if os.path.exists(path) else []
            ids = {x["id"] for x in old}; old += [g for g in got if g["id"] not in ids]
            json.dump(old, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
            log.append(f"API {d}: {len(got)} biten maç arşive")
        except Exception as e: log.append(f"API arşiv HATA {e}")
    else: log.append("API arşiv: APIFOOTBALL_KEY secret yok, atlandı")
    rows = []
    for fn in sorted(os.listdir(ARCH)):
        if not fn.startswith("api-"): continue
        for x in json.load(open(os.path.join(ARCH, fn))):
            y, mo, dd = x["date"][:10].split("-")
            grp = x["league"] if (x.get("country") in (None, "World", "Europe") or "UEFA" in (x["league"] or "")) else f"{x['country']} · {x['league']}"
            rows.append([f"{dd}/{mo}/{y}", x["date"][11:16], grp, match(x["home"]), match(x["away"]), *x["ht"], *x["ft"]])
    log.append(f"API arşiv toplam: {len(rows)}")
    return rows, log

def merge(base, extra):
    """Aynı gün aynı eşleşen takımlar varsa ana kaynaktaki kalır."""
    seen = {(r[0], key(r[3]), key(r[4])) for r in base}
    add = [r for r in extra if (r[0], key(r[3]), key(r[4])) not in seen and not seen.add((r[0], key(r[3]), key(r[4])))]
    return base + add
