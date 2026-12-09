"""Ek kaynaklar (hepsi ücretsiz):
  1. openfootball UEFA (ŞL/AL/KL, İY dahil)
  2. API-Football günlük arşiv: dünün biten maçları (1 istek/gün)
  3. API-Football geçmiş sezon doldurma: fixtures?league=&season= (ücretsiz planın izin verdiği sezonlar, İY dahil),
     günlük kota payına göre her gün biraz; durum archive/api-hist/state.json'da
  4. ESPN herkese açık skor servisi (anahtarsız): tüm ESPN futbol ligleri, son 4 yıl, aylık parçalar, İY yarı skorlarından
  5. football-data.co.uk ek ligler (16 lig, sadece MS)
Satır biçimi sts-fd-1: [tarih dd/mm/yyyy (Londra), saat, grup, ev, dep, İYev, İYdep, MSev, MSdep]. İY bilinmiyorsa None.
Takım ve grup adları otomatik eşleşir: kaynak ligi, ortak takımlarına bakılarak mevcut gruba bağlanır."""
import csv, io, json, os, re, time, datetime, unicodedata, urllib.request, urllib.error
from zoneinfo import ZoneInfo

LON = ZoneInfo("Europe/London")
UA = {"User-Agent": "Mozilla/5.0 (personal STS app)"}

def fetch(url, headers=None, timeout=90):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()

def jload(path, default):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except Exception: return default

def jsave(path, obj):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))

def utc_to_row_date(iso):
    """API/ESPN UTC zamanı -> (dd/mm/yyyy, HH:MM) Londra yerel saati (uygulama Londra saati bekliyor)."""
    try:
        d = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
        if d.tzinfo is None: d = d.replace(tzinfo=datetime.timezone.utc)
        d = d.astimezone(LON)
        return d.strftime("%d/%m/%Y"), d.strftime("%H:%M")
    except Exception:
        return None, ""

def api_group(country, league):
    """Uygulamadaki apiToMatch ile birebir aynı grup adı: 'Ülke · Lig'."""
    return f"{country} · {league}" if country else (league or "")

# ---------------------------------------------------------------- isim eşleştirme
STOP = set("fc cf sk ac afc sc ssc club de du futbol football fk nk sv vfl vfb as us rc cd ud sd sporting clube calcio "
           "1 1. bk if ik aik ss sl cp ca rsc kv kaa krc spor kulubu jk fsv tsg bsc hsk gnk pfc the".split())

def key(name):
    s = re.sub(r"\s*\([A-Z]{2,3}\)\s*$", "", name or "")
    s = s.replace("ı", "i").replace("İ", "i")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    for a, b in (("saint germain", "sg"), ("atletico", "ath"), ("athletic club", "ath bilbao"), ("internazionale", "inter"),
                 ("manchester united", "man united"), ("manchester city", "man city")):
        s = s.replace(a, b)
    toks = [t for t in re.split(r"[^a-z0-9]+", s) if t and t not in STOP]
    return " ".join(toks) or s.strip()

CUP = re.compile(r"cup|copa|coupe|pokal|coppa|ta[cç]a|beker|kupa|trophy|shield|super ?cup|supercopa|play-?off|friendl|champions|europa|conference|libertadores|sudamericana|nations|world|qualif", re.I)
def is_cup(g): return bool(CUP.search(g or ""))
def _cty(g): return key(g.split(" · ")[0]) if " · " in (g or "") else None
def same_country(a, b):
    ca, cb = _cty(a), _cty(b)
    return ca is None or cb is None or ca == cb

YOUTH = re.compile(r"\b(u\d\d|ii|b|w|women|reserves|youth|res)\b")

class Pool:
    """Mevcut grup -> takım adları havuzu. Yeni kaynakların adlarını buna bağlar."""
    def __init__(self):
        self.groups, self.bykey = {}, {}
    def add_rows(self, rows):
        for r in rows:
            g = self.groups.setdefault(r[2], {})
            for n in (r[3], r[4]):
                k = key(n); g.setdefault(k, n); self.bykey.setdefault(k, set()).add(n)

    def _fuzzy(self, k, cand):
        toks = set(k.split())
        if not toks: return None
        hit = [v for kk, v in cand.items() if kk and kk.split()[0] == k.split()[0] and (set(kk.split()) <= toks or toks <= set(kk.split()))]
        return hit[0] if len(set(hit)) == 1 else None

    def align(self, rows, protect=()):
        """Satırları kaynak grubuna göre mevcut havuza bağlar. protect: hiç eklenmeyecek gruplar (ör. football-data ligleri)."""
        by = {}
        for r in rows: by.setdefault(r[2], []).append(r)
        out = []
        for src, rs in by.items():
            names = {n for r in rs for n in (r[3], r[4])}
            keys = {key(n) for n in names}
            if src in self.groups: target = src
            else:
                best, bc = None, 0
                for g, gm in self.groups.items():
                    if is_cup(g) != is_cup(src) or not same_country(g, src): continue
                    c = len(keys & gm.keys())
                    if c > bc: best, bc = g, c
                target = best if best and bc >= 4 and bc >= 0.6 * len(keys) else None
            if target in protect: continue          # bu lig zaten ana kaynakta tam: kopya ekleme
            gm = self.groups.get(target, {})
            mp = {}
            for n in names:
                k = key(n)
                if k in gm: mp[n] = gm[k]; continue
                f = self._fuzzy(k, gm) if gm else None
                if f and not YOUTH.search(k): mp[n] = f; continue
                glob = self.bykey.get(k)
                mp[n] = next(iter(glob)) if glob and len(glob) == 1 else re.sub(r"\s*\([A-Z]{2,3}\)\s*$", "", n).strip()
            grp = target or src
            for r in rs: out.append([r[0], r[1], grp, mp[r[3]], mp[r[4]], *r[5:]])
        return out

def _d(s):
    try: return datetime.datetime.strptime(s, "%d/%m/%Y").date()
    except ValueError:
        try: return datetime.datetime.strptime(s, "%d/%m/%y").date()
        except ValueError: return None

def merge(base, extra):
    """Aynı maç (±1 gün, aynı takımlar) zaten varsa eklenmez; ana kaynağın İY'si yoksa yenisinden tamamlanır."""
    seen = {}
    for r in base:
        d = _d(r[0])
        if d: seen[(d, key(r[3]), key(r[4]))] = r
    add = []
    for r in extra:
        d = _d(r[0])
        if not d: continue
        k3, k4 = key(r[3]), key(r[4])
        old = next((seen[(d + datetime.timedelta(days=o), k3, k4)] for o in (0, -1, 1) if (d + datetime.timedelta(days=o), k3, k4) in seen), None)
        if old is not None:
            if old[5] is None and r[5] is not None and old[7] == r[7] and old[8] == r[8]: old[5], old[6] = r[5], r[6]
            continue
        seen[(d, k3, k4)] = r; add.append(r)
    return base + add

# ---------------------------------------------------------------- 1. openfootball UEFA
OF = "https://raw.githubusercontent.com/openfootball/champions-league/master/{}/{}.txt"
UEFA = {"cl": "UEFA Champions League", "el": "UEFA Europa League", "conf": "UEFA Europa Conference League"}
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}

def openfootball(seasons):
    rows, log = [], []
    for s in seasons:
        for code, lg in UEFA.items():
            try: text = fetch(OF.format(s, code)).decode("utf-8")
            except Exception: continue
            y1, y2 = int(s[:4]), int(s[:4]) + 1
            day, tm, n = None, "", 0
            for line in text.splitlines():
                m = re.match(r"\s*(?:\w{3}\s+)?(\w{3})\s+(\d{1,2})(?:\s+(\d{4}))?\s*$", line)
                if m and m.group(1) in MON:
                    mo = MON[m.group(1)]; yr = int(m.group(3)) if m.group(3) else (y1 if mo >= 7 else y2)
                    day = f"{int(m.group(2)):02d}/{mo:02d}/{yr}"; continue
                m = re.match(r"\s*(?:(\d{1,2}[:.]\d{2})\s+)?(.+?)\s+v\s+(.+?)\s+(\d+)-(\d+)\s+\((\d+)-(\d+)\)", line)
                if m and day:
                    if m.group(1): tm = m.group(1).replace(".", ":")
                    away = re.split(r"\s{2,}|\s@\s", m.group(3))[0]
                    fh, fa, hh, ha = map(int, m.group(4, 5, 6, 7))
                    rows.append([day, tm, api_group("World", lg), m.group(2).strip(), away.strip(), hh, ha, fh, fa]); n += 1
            log.append(f"openfootball {s} {lg}: {n}")
    return rows, log

# ---------------------------------------------------------------- 2+3. API-Football
API = "https://v3.football.api-sports.io/"
ARCH = "archive"
HIST = os.path.join(ARCH, "api-hist")

def api_call(path, k):
    resp = json.loads(fetch(API + path, {"x-apisports-key": k}))
    err = resp.get("errors")
    if err and (isinstance(err, dict) and err or isinstance(err, list) and err):
        raise RuntimeError(" ".join(map(str, err.values() if isinstance(err, dict) else err)))
    return resp

def fx_rows(resp):
    """API fixtures cevabı -> sıkıştırılmış kayıtlar (sadece biten maçlar)."""
    out = []
    for f in resp.get("response", []):
        st = f["fixture"]["status"]["short"]
        sc = f.get("score") or {}
        ht, ft = sc.get("halftime") or {}, sc.get("fulltime") or {}
        if st not in ("FT", "AET", "PEN") or ft.get("home") is None or ft.get("away") is None: continue
        lg = f["league"]
        out.append({"id": f["fixture"]["id"], "date": f["fixture"]["date"], "country": lg.get("country"), "league": lg.get("name"),
                    "home": f["teams"]["home"]["name"], "away": f["teams"]["away"]["name"],
                    "ht": [ht.get("home"), ht.get("away")], "ft": [ft["home"], ft["away"]]})
    return out

def x_to_row(x):
    d, t = utc_to_row_date(x["date"])
    if not d: return None
    hh, ha = x["ht"] if x.get("ht") else (None, None)
    if hh is None or ha is None: hh = ha = None
    return [d, t, api_group(x.get("country"), x.get("league")), x["home"], x["away"], hh, ha, x["ft"][0], x["ft"][1]]

def api_quota(k):
    try:
        r = api_call("status", k)["response"]
        req = r.get("requests", {}) if isinstance(r, dict) else {}
        return int(req.get("current", 0)), int(req.get("limit_day", 100))
    except Exception:
        return None, 100

def api_archive(k, log):
    """Dünün biten maçları (1 istek)."""
    d = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
    path = os.path.join(ARCH, f"api-{d[:7]}.json")
    try:
        got = fx_rows(api_call(f"fixtures?date={d}", k))
        old = jload(path, [])
        ids = {x["id"] for x in old}; old += [g for g in got if g["id"] not in ids]
        jsave(path, old); log.append(f"API dün ({d}): {len(got)} biten maç arşive")
    except Exception as e:
        log.append(f"API dün HATA {e}")

def api_backfill(k, budget, protect_groups, log, wait=6.5):
    """Ücretsiz planın açık olduğu geçmiş sezonları lig lig indirir. Önce uygulamada görülen ligler."""
    st = jload(os.path.join(HIST, "state.json"), {"range": None, "done": {}, "fail": {}, "leagues_at": 0})
    used = 0
    leagues = jload(os.path.join(HIST, "leagues.json"), None)
    if leagues is None or time.time() - st.get("leagues_at", 0) > 14 * 86400:
        if budget - used < 1: return
        try:
            resp = api_call("leagues", k); used += 1
            leagues = [{"id": x["league"]["id"], "name": x["league"]["name"], "type": x["league"]["type"],
                        "country": (x.get("country") or {}).get("name"), "seasons": [s["year"] for s in x.get("seasons", [])]}
                       for x in resp.get("response", [])]
            jsave(os.path.join(HIST, "leagues.json"), leagues); st["leagues_at"] = time.time()
            log.append(f"API lig listesi: {len(leagues)} lig")
        except Exception as e:
            log.append(f"API lig listesi HATA {e}"); return
    # Öncelik: günlük arşivde kaç maçı var (kullanıcının gördüğü ligler), sonra lig > kupa, sonra id
    seen = {}
    for fn in os.listdir(ARCH):
        if fn.startswith("api-") and fn.endswith(".json"):
            for x in jload(os.path.join(ARCH, fn), []):
                g = api_group(x.get("country"), x.get("league")); seen[g] = seen.get(g, 0) + 1
    lo, hi = (st["range"] or [None, None])
    queue = []
    for L in leagues:
        g = api_group(L["country"], L["name"])
        if g in protect_groups: continue
        for y in sorted(L["seasons"], reverse=True):
            if lo is not None and not (lo <= y <= hi): continue
            if lo is None and y > datetime.date.today().year - 1: continue
            kk = f"{L['id']}-{y}"
            if kk in st["done"] or st["fail"].get(kk, 0) >= 2: continue
            queue.append((-seen.get(g, 0), 0 if L["type"] == "League" else 1, -y, L["id"], y, g))
    queue.sort()
    n_ok = n_rows = 0
    for _, _, _, lid, y, g in queue:
        if used >= budget: break
        if st["range"] and not (st["range"][0] <= y <= st["range"][1]): continue
        kk = f"{lid}-{y}"
        try:
            if used: time.sleep(wait)              # ücretsiz plan: dakikada 10 istek
            resp = api_call(f"fixtures?league={lid}&season={y}", k); used += 1
            rows = fx_rows(resp)
            jsave(os.path.join(HIST, f"{kk}.json"), rows); st["done"][kk] = len(rows); n_ok += 1; n_rows += len(rows)
        except Exception as e:
            used += 1; msg = str(e)
            m = re.search(r"from (\d{4}) to (\d{4})", msg)
            if m:
                st["range"] = [int(m.group(1)), int(m.group(2))]; lo, hi = st["range"]
                if not (lo <= y <= hi): continue      # sezon aralık dışı: sayma, aralık öğrenildi
            if re.search(r"request|limit|quota", msg, re.I) and not m:
                log.append(f"API kota/sınır: {msg[:120]}"); break
            st["fail"][kk] = st["fail"].get(kk, 0) + 1
    jsave(os.path.join(HIST, "state.json"), st)
    left = sum(1 for q in queue if f"{q[3]}-{q[4]}" not in st["done"] and (st["range"] is None or st["range"][0] <= q[4] <= st["range"][1]))
    log.append(f"API geçmiş doldurma: bu çalışmada {n_ok} lig-sezon, {n_rows} maç ({used} istek). "
               f"Açık sezon aralığı: {st['range'] or 'henüz öğrenilmedi'}. Toplam tamamlanan: {len(st['done'])} lig-sezon, kalan ~{left}.")

def api_rows(log):
    rows = []
    for fn in sorted(os.listdir(ARCH)):
        if fn.startswith("api-") and fn.endswith(".json"):
            rows += [r for r in map(x_to_row, jload(os.path.join(ARCH, fn), [])) if r]
    hist = []
    if os.path.isdir(HIST):
        for fn in sorted(os.listdir(HIST)):
            if re.match(r"\d+-\d{4}\.json$", fn):
                hist += [r for r in map(x_to_row, jload(os.path.join(HIST, fn), [])) if r]
    log.append(f"API arşiv: {len(rows)} maç (günlük), {len(hist)} maç (geçmiş sezonlar)")
    return hist + rows

# ---------------------------------------------------------------- 4. ESPN
ESPN_SB = "https://site.api.espn.com/apis/site/v2/sports/soccer/{}/scoreboard?dates={}-{}&limit=1000"
ESPN_LG = "https://sports.core.api.espn.com/v2/sports/soccer/leagues?limit=1000"
EDIR = os.path.join(ARCH, "espn")
# ESPN kodu -> API-Football ülke adı (grup adı için; eşleşme ayrıca takımlardan yapılır)
CC = {"eng": "England", "sco": "Scotland", "wal": "Wales", "nir": "Northern-Ireland", "irl": "Ireland", "esp": "Spain", "ger": "Germany",
      "ita": "Italy", "fra": "France", "ned": "Netherlands", "bel": "Belgium", "por": "Portugal", "tur": "Turkey", "gre": "Greece",
      "aut": "Austria", "sui": "Switzerland", "den": "Denmark", "nor": "Norway", "swe": "Sweden", "fin": "Finland", "isl": "Iceland",
      "pol": "Poland", "cze": "Czech-Republic", "svk": "Slovakia", "hun": "Hungary", "rou": "Romania", "bul": "Bulgaria", "srb": "Serbia",
      "cro": "Croatia", "svn": "Slovenia", "bih": "Bosnia", "ukr": "Ukraine", "rus": "Russia", "blr": "Belarus", "cyp": "Cyprus",
      "isr": "Israel", "ksa": "Saudi-Arabia", "uae": "United-Arab-Emirates", "qat": "Qatar", "egy": "Egypt", "mar": "Morocco",
      "tun": "Tunisia", "alg": "Algeria", "rsa": "South-Africa", "nga": "Nigeria", "gha": "Ghana", "ken": "Kenya", "uga": "Uganda",
      "zam": "Zambia", "zim": "Zimbabwe", "tan": "Tanzania", "usa": "USA", "can": "Canada", "mex": "Mexico", "crc": "Costa-Rica",
      "hon": "Honduras", "gua": "Guatemala", "slv": "El-Salvador", "pan": "Panama", "jam": "Jamaica", "bra": "Brazil", "arg": "Argentina",
      "uru": "Uruguay", "par": "Paraguay", "chi": "Chile", "col": "Colombia", "per": "Peru", "ecu": "Ecuador", "bol": "Bolivia",
      "ven": "Venezuela", "jpn": "Japan", "kor": "South-Korea", "chn": "China", "aus": "Australia", "ind": "India", "idn": "Indonesia",
      "mys": "Malaysia", "tha": "Thailand", "sgp": "Singapore", "vie": "Vietnam", "irn": "Iran", "irq": "Iraq", "jor": "Jordan",
      "kuw": "Kuwait", "bhr": "Bahrain", "omn": "Oman", "syr": "Syria", "lbn": "Lebanon"}
ESPN_FALLBACK = ("eng.1 eng.2 eng.3 eng.4 eng.5 eng.fa eng.league_cup sco.1 sco.2 sco.3 sco.4 sco.tennents ger.1 ger.2 ger.3 ger.dfb_pokal "
                 "esp.1 esp.2 esp.copa_del_rey ita.1 ita.2 ita.coppa_italia fra.1 fra.2 fra.coupe_de_france ned.1 ned.2 ned.cup bel.1 por.1 "
                 "por.taca.portugal tur.1 gre.1 aut.1 sui.1 den.1 nor.1 swe.1 fin.1 pol.1 cze.1 rou.1 rus.1 ukr.1 cyp.1 isr.1 irl.1 "
                 "ksa.1 uae.1 qat.1 egy.1 mar.1 rsa.1 nga.1 gha.1 ken.1 uga.1 zam.1 usa.1 usa.open mex.1 bra.1 bra.2 arg.1 uru.1 par.1 "
                 "chi.1 col.1 per.1 ecu.1 bol.1 ven.1 jpn.1 kor.1 chn.1 aus.1 ind.1 idn.1 mys.1 tha.1 uefa.champions uefa.europa "
                 "uefa.europa.conf uefa.nations conmebol.libertadores conmebol.sudamericana concacaf.champions afc.champions "
                 "caf.champions fifa.world fifa.worldq.uefa fifa.friendly club.friendly").split()

def espn_slugs(log):
    try:
        j = json.loads(fetch(ESPN_LG))
        s = sorted({re.search(r"/leagues/([^/?]+)", it["$ref"]).group(1) for it in j.get("items", []) if "$ref" in it})
        if len(s) > 20: return s
    except Exception as e:
        log.append(f"ESPN lig listesi alınamadı ({e}); hazır liste kullanılıyor")
    return ESPN_FALLBACK

def _ht_from_event(comp, hid, aid, fh, fa):
    """İY skoru: önce yarı skorları (linescores), yoksa gol dakikaları. Toplam MS ile tutmazsa None."""
    cs = {c.get("homeAway"): c for c in comp.get("competitors", [])}
    try:
        lh, la = cs["home"].get("linescores") or [], cs["away"].get("linescores") or []
        if len(lh) >= 2 and len(la) >= 2:
            h1, a1 = int(float(lh[0]["value"])), int(float(la[0]["value"]))
            h2, a2 = int(float(lh[1]["value"])), int(float(la[1]["value"]))
            if h1 + h2 == fh and a1 + a2 == fa: return h1, a1
    except Exception:
        pass
    goals = [d for d in comp.get("details", []) if d.get("scoringPlay")]
    if len(goals) != fh + fa: return None
    for flip in (False, True):
        h = a = h1 = a1 = 0
        for d in goals:
            tid = str((d.get("team") or {}).get("id"))
            home = tid == hid
            if flip and d.get("ownGoal"): home = not home
            m = re.match(r"\s*(\d+)", str((d.get("clock") or {}).get("displayValue", "")))
            if not m: return None
            first = int(m.group(1)) <= 45
            if home: h += 1; h1 += first
            else: a += 1; a1 += first
        if (h, a) == (fh, fa): return h1, a1
    return None

def espn_parse(j, slug):
    lname = ((j.get("leagues") or [{}])[0]).get("name") or slug
    cc = CC.get(slug.split(".")[0])
    grp = api_group(cc, lname) if cc else lname
    out = {}
    for ev in j.get("events", []):
        try:
            comp = ev["competitions"][0]
            if not ((comp.get("status") or ev.get("status") or {}).get("type") or {}).get("completed"): continue
            cs = {c.get("homeAway"): c for c in comp["competitors"]}
            h, a = cs["home"], cs["away"]
            fh, fa = int(h["score"] if not isinstance(h["score"], dict) else h["score"]["value"]), int(a["score"] if not isinstance(a["score"], dict) else a["score"]["value"])
            ht = _ht_from_event(comp, str(h["team"]["id"]), str(a["team"]["id"]), fh, fa)
            out[str(ev["id"])] = {"date": ev["date"], "g": grp, "h": h["team"].get("displayName") or h["team"].get("name"),
                                  "a": a["team"].get("displayName") or a["team"].get("name"), "ht": list(ht) if ht else None, "ft": [fh, fa]}
        except Exception:
            continue
    return out

def months_back(n):
    t = datetime.date.today().replace(day=1); out = []
    for i in range(n):
        y, m = t.year, t.month - i
        while m <= 0: m += 12; y -= 1
        out.append((y, m))
    return out

def espn_update(log, max_req=2500, max_sec=1500, years=4):
    st = jload(os.path.join(EDIR, "state.json"), {"done": {}, "dead": {}})
    slugs = espn_slugs(log)
    t0, req, new = time.time(), 0, 0
    recent = {months_back(2)[0], months_back(2)[1]}
    store = {}
    for (y, m) in months_back(years * 12 + 1):          # en yeni aydan geriye: önce güncel veri
        for slug in slugs:
            if st["dead"].get(slug, 0) >= 3: continue
            mk = f"{y}-{m:02d}"
            if (y, m) not in recent and mk in st["done"].get(slug, []): continue
            if req >= max_req or time.time() - t0 > max_sec: break
            last = (datetime.date(y + (m == 12), m % 12 + 1, 1) - datetime.timedelta(days=1)).day
            try:
                j = json.loads(fetch(ESPN_SB.format(slug, f"{y}{m:02d}01", f"{y}{m:02d}{last}"), timeout=40)); req += 1
            except urllib.error.HTTPError as e:
                req += 1
                if e.code in (400, 404): st["dead"][slug] = st["dead"].get(slug, 0) + 1
                continue
            except Exception:
                req += 1; continue
            got = espn_parse(j, slug)
            if slug not in store: store[slug] = jload(os.path.join(EDIR, f"{slug}.json"), {})
            before = len(store[slug]); store[slug].update(got); new += len(store[slug]) - before
            if (y, m) not in recent: st["done"].setdefault(slug, []).append(mk)
            time.sleep(0.15)
    for slug, d in store.items():
        if d: jsave(os.path.join(EDIR, f"{slug}.json"), d)
    jsave(os.path.join(EDIR, "state.json"), st)
    total_m = years * 12 + 1
    complete = sum(1 for s in slugs if st["dead"].get(s, 0) < 3 and len(st["done"].get(s, [])) >= total_m - 2)
    log.append(f"ESPN: {req} istek, {new} yeni maç, {len(slugs)} lig kodu, 4 yılı tamamlanan lig: {complete}")

def espn_rows(log):
    rows, n_ht = [], 0
    if not os.path.isdir(EDIR): return rows
    for fn in sorted(os.listdir(EDIR)):
        if fn == "state.json" or not fn.endswith(".json"): continue
        for x in jload(os.path.join(EDIR, fn), {}).values():
            d, t = utc_to_row_date(x["date"])
            if not d: continue
            ht = x.get("ht") or [None, None]; n_ht += ht[0] is not None
            rows.append([d, t, x["g"], x["h"], x["a"], ht[0], ht[1], x["ft"][0], x["ft"][1]])
    log.append(f"ESPN arşiv: {len(rows)} maç ({n_ht} İY'li)")
    return rows

# ---------------------------------------------------------------- 5. football-data.co.uk ek ligler (sadece MS)
FD_NEW = "ARG AUT BRA CHN DNK FIN IRL JPN MEX NOR POL ROU RUS SWE SWZ USA".split()
FD_NEW_C = {"Denmark": "Denmark", "Switzerland": "Switzerland", "USA": "USA", "Russia": "Russia"}

def fd_new(years, log):
    rows, cut = [], datetime.date.today() - datetime.timedelta(days=int(365.25 * years) + 200)
    for c in FD_NEW:
        n = 0
        try:
            raw = fetch(f"https://www.football-data.co.uk/new/{c}.csv")
            try: text = raw.decode("utf-8-sig")
            except UnicodeDecodeError: text = raw.decode("cp1252")
            for r in csv.DictReader(io.StringIO(text)):
                d = _d(r.get("Date") or "")
                try: fh, fa = int(float(r.get("HG"))), int(float(r.get("AG")))
                except (TypeError, ValueError): continue
                if not d or d < cut or not r.get("Home"): continue
                rows.append([d.strftime("%d/%m/%Y"), r.get("Time") or "", api_group(r.get("Country"), r.get("League")),
                             r["Home"].strip(), r["Away"].strip(), None, None, fh, fa]); n += 1
            log.append(f"football-data ek {c}: {n} (sadece MS)")
        except Exception as e:
            log.append(f"football-data ek {c}: HATA {e}")
    return rows
