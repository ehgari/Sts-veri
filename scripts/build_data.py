"""Tüm geçmiş veriyi tek sts-data.json'da toplar (hepsi ücretsiz kaynak):
  - football-data.co.uk: 22 ana lig, son 4 sezon + bu sezon (İY + MS)        [ana kaynak]
  - openfootball: UEFA ŞL/AL/KL (İY + MS)
  - API-Football (secret APIFOOTBALL_KEY): sadece dünün tüm biten maçları, günde 1 istek (İY + MS)
  - ESPN herkese açık skor servisi: tüm ESPN futbol ligleri, son 4 yıl, her çalışmada biraz daha (İY çoğunda var)
  - football-data.co.uk ek 16 lig (sadece MS)
Kullanım:
  python scripts/build_data.py              # internetten
  python scripts/build_data.py --local DIR  # DIR içindeki data*.zip dosyalarından (sadece 22 lig)
Ortam: APIFOOTBALL_KEY, ESPN_MAX_REQ (vars. 2500)
"""
import extra_sources as X
import csv, io, json, sys, os, zipfile, datetime, urllib.request

LEAGUES = ["E0","E1","E2","E3","EC","SC0","SC1","SC2","SC3","D1","D2","I1","I2",
           "SP1","SP2","F1","F2","N1","B1","P1","T1","G1"]
FD_NAMES = {"E0":"England · Premier League","E1":"England · Championship","E2":"England · League One","E3":"England · League Two",
            "EC":"England · National League","SC0":"Scotland · Premiership","SC1":"Scotland · Championship","SC2":"Scotland · League One",
            "SC3":"Scotland · League Two","D1":"Germany · Bundesliga","D2":"Germany · 2. Bundesliga","I1":"Italy · Serie A",
            "I2":"Italy · Serie B","SP1":"Spain · La Liga","SP2":"Spain · Segunda División","F1":"France · Ligue 1","F2":"France · Ligue 2",
            "N1":"Netherlands · Eredivisie","B1":"Belgium · Jupiler Pro League","P1":"Portugal · Primeira Liga","T1":"Turkey · Süper Lig",
            "G1":"Greece · Super League 1"}   # uygulamadaki FD_LEAGUES ile aynı
BASE = "https://football-data.co.uk/mmz4281/{}/data.zip"

def seasons(years=4):
    t = datetime.date.today()
    start = t.year if t.month >= 7 else t.year - 1          # içinde bulunulan sezonun başlangıç yılı
    return [f"{y%100:02d}{(y+1)%100:02d}" for y in range(start - years, start + 1)]

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (personal STS app)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()

def to_int(v):
    try: return int(float(v))
    except (TypeError, ValueError): return None

def rows_from_zip(data):
    out = []
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for name in z.namelist():
            div = os.path.splitext(os.path.basename(name))[0]
            if div not in LEAGUES: continue
            raw = z.read(name)
            try: text = raw.decode("utf-8-sig")
            except UnicodeDecodeError: text = raw.decode("cp1252")
            for r in csv.DictReader(io.StringIO(text)):
                d, h, a = r.get("Date"), r.get("HomeTeam"), r.get("AwayTeam")
                fh, fa, hh, ha = (to_int(r.get(k)) for k in ("FTHG","FTAG","HTHG","HTAG"))
                if not (d and h and a) or None in (fh, fa):
                    continue
                if hh is None or ha is None: hh = ha = None
                out.append([d, r.get("Time") or "", r.get("Div") or div, h.strip(), a.strip(), hh, ha, fh, fa])
    return out

def apply_halftime_repairs(rows):
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "halftime-repairs.json")
    if not os.path.isfile(path):
        return 0
    with open(path, encoding="utf-8") as source:
        repairs = json.load(source)["rows"]
    key = lambda r: (r[0], r[2], r[3], r[4], r[7], r[8])
    fixes = {key(r): tuple(r[5:7]) for r in repairs}
    updated = 0
    for row in rows:
        patch = fixes.get(key(row))
        if patch and None in row[5:7] and all(current is None or current == value for current, value in zip(row[5:7], patch)):
            row[5:7] = patch
            updated += 1
    return updated

def main():
    local = sys.argv[sys.argv.index("--local")+1] if "--local" in sys.argv else None
    rows, log = [], []
    for s in seasons():
        try:
            data = open(os.path.join(local, f"data{s}.zip"), "rb").read() if local else fetch(BASE.format(s))
            r = rows_from_zip(data); rows += r; log.append(f"football-data {s}: {len(r)}")
        except Exception as e:
            log.append(f"football-data {s}: HATA {e}")
    if not local:
        pool = X.Pool(); pool.add_rows([[r[0], r[1], FD_NAMES.get(r[2], r[2]), *r[3:]] for r in rows])
        protect = set(FD_NAMES.values())
        def add(name, fn):
            nonlocal rows
            try:
                got = pool.align(fn(), protect)
                before = len(rows); rows = X.merge(rows, got); pool.add_rows(rows[before:])
                log.append(f"{name}: +{len(rows) - before} yeni maç eklendi")
            except Exception as e:
                log.append(f"{name}: HATA {e}")
        ofs = [f"{2000+int(x[:2])}-{x[2:]}" for x in seasons()]
        def of():
            r, l = X.openfootball(ofs); log.extend(l); return r
        add("openfootball UEFA", of)
        k = os.environ.get("APIFOOTBALL_KEY")
        if k:
            X.api_archive(k, log)          # sadece dünün maçları: günde 1 istek
        else:
            log.append("API: APIFOOTBALL_KEY secret yok -> API-Football geçmişi ve günlük arşiv atlandı")
        add("API-Football", lambda: X.api_rows(log))
        try: X.espn_update(log, max_req=int(os.environ.get("ESPN_MAX_REQ", "2500")))
        except Exception as e: log.append(f"ESPN güncelleme HATA {e}")
        try: X.espn_days(log, 10)
        except Exception as e: log.append(f"ESPN gün HATA {e}")
        add("ESPN", lambda: X.espn_rows(log))
        add("football-data ek ligler", lambda: X.fd_new(4, log))
        add("openfootball ülke ligleri (İY)", lambda: X.openfootball_leagues(4, log, rows))
        try:
            import isim_esle; isim_esle.finalize(rows, FD_NAMES, log)
        except Exception as e: log.append(f"Ad birleştirme HATA {e}")
    up = []
    if not local:
        try:
            text = fetch("https://football-data.co.uk/fixtures.csv").decode("utf-8-sig", "replace")
            for r in csv.DictReader(io.StringIO(text)):
                if r.get("Div") in LEAGUES and r.get("HomeTeam"):
                    up.append([r["Date"], r.get("Time") or "", r["Div"], r["HomeTeam"].strip(), r["AwayTeam"].strip()])
        except Exception as e:
            log.append(f"fixtures: HATA {e}")
    halftime_repairs = apply_halftime_repairs(rows)
    log.append(f"Football Charts (Devetak, CC BY 4.0): {halftime_repairs} ilk yarı skoru · https://doi.org/10.5281/zenodo.23348754")
    # Kapsam özeti (uygulamada ve raporda gösterilir)
    cov = {}
    for r in rows:
        g = FD_NAMES.get(r[2], r[2]); c = cov.setdefault(g, [0, 0]); c[0] += 1; c[1] += r[5] is not None
    out = {"format": "sts-fd-1", "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "cols": ["date","time","div","home","away","htHome","htAway","ftHome","ftAway"],
           "rows": rows, "fixtures": up, "coverage": {"groups": len(cov), "matches": len(rows),
           "withHT": sum(c[1] for c in cov.values()), "halftimeRepairs": halftime_repairs, "noHT": sorted(g for g, c in cov.items() if c[1] == 0)}}
    with open("sts-data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    with open("coverage.txt", "w", encoding="utf-8") as f:
        f.write(f"Üretildi: {out['generated']}\nToplam {len(rows)} maç, {len(cov)} grup (lig/kupa)\n\n")
        f.write("\n".join(log) + "\n\nGrup · maç · İY'li maç\n")
        for g, c in sorted(cov.items(), key=lambda x: -x[1][0]): f.write(f"{g} · {c[0]} · {c[1]}\n")
    # Açılışta hızlı güncelleme için küçük dosya: son 14 gün + fikstür
    def dt(d):
        for f in ("%d/%m/%Y", "%d/%m/%y"):
            try: return datetime.datetime.strptime(d, f).date()
            except ValueError: pass
    since = datetime.date.today() - datetime.timedelta(days=14)
    recent = {**out, "rows": [r for r in rows if (dt(r[0]) or since) >= since]}
    with open("sts-recent.json", "w", encoding="utf-8") as f:
        json.dump(recent, f, ensure_ascii=False, separators=(",", ":"))
    print("\n".join(log)); print(f"Toplam {len(rows)} maç, {len(cov)} grup, {len(up)} fikstür")
    print(f"Son 14 gün: {len(recent['rows'])} maç")
    if not rows: sys.exit(1)

if __name__ == "__main__":
    main()
