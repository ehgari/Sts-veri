"""football-data.co.uk sezon ZIP'lerinden tek sts-data.json üretir.
Sadece İY + MS skoru olan 22 ana lig alınır. Kullanım:
  python scripts/build_data.py            # son 4 yıl + bu sezon, internetten
  python scripts/build_data.py --local DIR  # DIR içindeki data*.zip dosyalarından
"""
import extra_sources as X
import csv, io, json, sys, os, zipfile, datetime, urllib.request

LEAGUES = ["E0","E1","E2","E3","EC","SC0","SC1","SC2","SC3","D1","D2","I1","I2",
           "SP1","SP2","F1","F2","N1","B1","P1","T1","G1"]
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
                if not (d and h and a) or None in (fh, fa, hh, ha):   # İY veya MS eksikse alma
                    continue
                out.append([d, r.get("Time") or "", r.get("Div") or div, h.strip(), a.strip(), hh, ha, fh, fa])
    return out

def main():
    local = sys.argv[sys.argv.index("--local")+1] if "--local" in sys.argv else None
    rows, log = [], []
    for s in seasons():
        try:
            data = open(os.path.join(local, f"data{s}.zip"), "rb").read() if local else fetch(BASE.format(s))
            r = rows_from_zip(data); rows += r; log.append(f"{s}: {len(r)}")
        except Exception as e:
            log.append(f"{s}: HATA {e}")
    if not local:
        m = X.Matcher({r[3] for r in rows} | {r[4] for r in rows})
        ofs = [f"{2000+int(x[:2])}-{x[2:]}" for x in seasons()]
        for fn in (lambda: X.openfootball(ofs, m), lambda: X.api_archive(m)):
            try: r, l = fn(); rows = X.merge(rows, r); log += l
            except Exception as e: log.append(f"ek kaynak HATA {e}")
    up = []
    if not local:
        try:
            text = fetch("https://football-data.co.uk/fixtures.csv").decode("utf-8-sig", "replace")
            for r in csv.DictReader(io.StringIO(text)):
                if r.get("Div") in LEAGUES and r.get("HomeTeam"):
                    up.append([r["Date"], r.get("Time") or "", r["Div"], r["HomeTeam"].strip(), r["AwayTeam"].strip()])
        except Exception as e:
            log.append(f"fixtures: HATA {e}")
    out = {"format": "sts-fd-1", "generated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "cols": ["date","time","div","home","away","htHome","htAway","ftHome","ftAway"],
           "rows": rows, "fixtures": up}
    with open("sts-data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    # Açılışta hızlı güncelleme için küçük dosya: son 14 gün + fikstür
    def dt(d):
        for f in ("%d/%m/%Y", "%d/%m/%y"):
            try: return datetime.datetime.strptime(d, f).date()
            except ValueError: pass
    since = datetime.date.today() - datetime.timedelta(days=14)
    recent = {**out, "rows": [r for r in rows if (dt(r[0]) or since) >= since]}
    with open("sts-recent.json", "w", encoding="utf-8") as f:
        json.dump(recent, f, ensure_ascii=False, separators=(",", ":"))
    print("\n".join(log)); print(f"Toplam {len(rows)} maç, {len(up)} fikstür")
    print(f"Son 14 gün: {len(recent['rows'])} maç")
    if not rows: sys.exit(1)

if __name__ == "__main__":
    main()
