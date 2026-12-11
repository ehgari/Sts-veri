"""Keşif/zincir/uyum/0-0 bulgularından app için ürün listesi (KPDATA) üretir ve index.html içine yazar.
Kullanım: python3 scripts/kp_build.py   (scripts/kp/ klasöründeki kaynaklar; index.html /*KPDATA*/ ... /*KPEND*/ arası güncellenir)"""
import json, re, glob, os
D = os.path.join(os.path.dirname(__file__), 'kp'); IDX = os.path.join(os.path.dirname(__file__), '..', 'index.html')
P = []
LBL = [('İY+MS skor ', 'IYMSskor'), ('MS skor ', 'MSskor'), ('İY skor ', 'IYskor'), ('İY/MS ', 'IYMS'), ('İY A/Ü ', 'IYAU'), ('MS A/Ü ', 'MSAU'), ('İYS ', 'IYS'), ('MS ', 'MS')]
den = json.load(open(f'{D}/kesif_denklem.json'))
MOD = json.load(open(f'{D}/kesif_modeller.json')) if os.path.exists(f'{D}/kesif_modeller.json') else {}
if os.path.exists(f'{D}/zayif_denklem.json'):   # zayıf ama dönemsel ürünler (kullanıcı önceliği: 2/1, 1/2, İY/MS 0/0, İY 0.5 Alt); kesif.py KESIF_ZAYIF
    den.update(json.load(open(f'{D}/zayif_denklem.json')))
    MOD.update(json.load(open(f'{D}/zayif_modeller.json')))
USED = set()
rows = {}
for l in [*open(f'{D}/kesif_sonuc.md', encoding='utf8'), *(open(f'{D}/zayif_sonuc.md', encoding='utf8') if os.path.exists(f'{D}/zayif_sonuc.md') else [])]:
    c = [x.strip() for x in l.strip().strip('|').split('|')]
    if len(c) >= 7 and c[1] in den: rows[c[1]] = c
def num(s): return [float(x) for x in re.findall(r'[\d.]+', s)]
for code, e in den.items():
    if code not in rows: continue
    c = rows[code]; lab = c[0]
    for pre, k in LBL:
        if lab.startswith(pre): cl = lab[len(pre):]; break
    y = num(c[2]); st = [y[0], y[1], int(y[2]), int(y[3]), num(c[3])[0], num(c[4])[0], num(c[5])[0]]
    g = code.split('-')[0]
    if 'cells' in e:
        P.append(dict(c=code, g='DN', k=k, cl=cl, st=st, e=dict(cells=e['cells'], w=[round(x, 5) for x in e['w']], mu=[round(x, 5) for x in e['mu']],
                      sd=[round(x, 5) for x in e['sd']], med=[round(x, 5) for x in e['med']], b=round(e['b'], 5), th=round(e['eşik'], 5))))
    elif g == 'AĞ': P.append(dict(c=code, g='AĞ', k=k, cl=cl, st=st, e=dict(ag=e['ag'], th=round(e['th'], 6))))
    elif g == 'DA': USED.add(e['da']); P.append(dict(c=code, g='DA', k=k, cl=cl, st=st, e=dict(da=e['da'], th=round(e['th'], 6))))
    elif g == 'DNDA':
        USED.add(e['da']); d = e['dn']
        P.append(dict(c=code, g='DNDA', k=k, cl=cl, st=st, e=dict(da=e['da'], th=round(e['th'], 6), qdn=e['qdn'], qda=e['qda'],
              dn=dict(cells=d['cells'], w=[round(x, 5) for x in d['w']], mu=[round(x, 5) for x in d['mu']], sd=[round(x, 5) for x in d['sd']], med=[round(x, 5) for x in d['med']], b=round(d['b'], 5)))))
    elif g == 'ZN' and 'zn' in e: P.append(dict(c=code, g='ZN', k=k, cl=cl, st=st, e=dict(zn=e['zn'], th=int(e['th'] + 1e-6))))
    elif g == 'AĞK': P.append(dict(c=code, g='AĞK', k=k, cl=cl, st=st, e=dict(agk=e['agk'])))
    elif g == 'KŞ':
        r = []
        for t in e['kural']:
            m = re.match(r'(.+) ([≥≤]) ([\d.eE+-]+)$', t); r.append([m.group(1), 1 if m.group(2) == '≥' else 0, float(m.group(3))])
        P.append(dict(c=code, g=g, k=k, cl=cl, st=st, e=dict(r=r)))
OLDZN = []
# ZN: eski matris zincirleri (saf zincir; lig/uyum koşullu olanlar hariç), tür×sınıf başına en iyi 3 farklı küme
CLS = {'MS1X2': ('MS', ['2', 'X', '1']), 'IYS': ('IYS', ['2', 'X', '1']), 'IYMS': ('IYMS', None), 'MS35U': ('MSAU', None), 'IY25U': ('IYAU', None)}
seen = {}
for f in sorted(glob.glob(f'{D}/zincir_*.json')):
    for t, v in json.load(open(f)).items():
        if t not in CLS: continue
        for z in v['zincirler']:
            if any(w in z['zincir'] for w in ('lig', 'uyum', 'saf')): continue
            if not (min(z['y1'], z['y2']) >= z['taban'] + 10 and z['n1'] >= 15 and z['n2'] >= 15 and z['hf'] >= 0.3): continue
            ch = []
            for p in z['zincir'].split(' + '):
                m = re.match(r'(\w+?)x(\d+)·(\w+)·(Grup|Genel)$', p); ch.append([m.group(1), int(m.group(2)), m.group(3)])
            seen.setdefault((t, z['sinif']), []).append((min(z['y1'], z['y2']), z, ch))
for (t, s), L in sorted(seen.items()):
    L.sort(key=lambda x: -x[0]); used = []; n = 0
    for _, z, ch in L:
        key = {tuple(x) for x in ch}
        if any(len(key & u) / len(key | u) > .5 for u in used): continue
        used.append(key); n += 1
        if t == 'MS1X2' or t == 'IYS': k, cl = CLS[t][0], CLS[t][1][s]
        elif t == 'IYMS': k, cl = 'IYMS', '/'.join(['2', 'X', '1'][i] for i in divmod(s, 3))
        elif t == 'MS35U': k, cl = 'MSAU', '3.5Ü'
        else: k, cl = 'IYAU', '2.5Ü'
        FD = {'1E':'EK','2D':'DK','3ET':'EKT','4TD':'DKT','5ED':'AK','6ETD':'AKT','71EO2D':'EKDK','83TO4D':'EKTDKT','9EOD':'HEP'}
        ana = 'O' + str(ch[0][1]) + FD[ch[0][0]]   # ana halka yeni kod standardında (hesap+sayı+veri); kalan halkalar açıklamada
        OLDZN.append(dict(c=f'ZN-{ana}-{ {"MS":"MS","IYS":"IY","IYMS":"IYMS","MSAU":"MS","IYAU":"IY"}[k]}{cl}.{n}', g='ZN', k=k, cl=cl,
                      st=[z['y1'], z['y2'], z['n1'], z['n2'], z['egitim'], z['hf'], z['taban']], e=dict(ch=ch)))
        if n >= 3: break
# Eski zincir ZN ürünleri: yeni keşif ZN'si aynı tür+sınıfı kapsıyorsa onunla değişir (seçimler taşınır), kapsamıyorsa kalır
NEWZN = {}
for p in P:
    if p['g'] == 'ZN': NEWZN.setdefault((p['k'], p['cl']), []).append(p['c'])
MIG = {}
for o in OLDZN:
    nz = NEWZN.get((o['k'], o['cl']))
    if nz: MIG[o['c']] = nz[0]
    elif o['c'] not in {x['c'] for x in P}: P.append(o)
# UY: 288 hücrenin uyum oranı (9 protokol × x3-9,x40 × 4 dönem); zincir.md bölüm A
UY = [('MS', '1', .95, [64, 64, 65, 0, 64, 12.3, 44]), ('MS', '1', 1.0, [69, 65, 0, 0, 64, 5.3, 44]), ('MS', '2', .95, [59, 69, 0, 0, 58, .9, 30]),
      ('MSAU', '3.5Ü', .9, [41, 49, 0, 0, 43, 3.0, 31]), ('IYS', '1', .8, [42, 51, 0, 0, 47, 4.5, 34])]
cnt = {}
for k, cl, u, st in UY:
    tk = {'MS': 'MS', 'MSAU': 'MS', 'IYS': 'IY'}[k]; cnt[(k, cl)] = cnt.get((k, cl), 0) + 1
    P.append(dict(c=f'UY-HEP-{tk}{cl}.{cnt[(k, cl)]}', g='UY', k=k, cl=cl, st=st, e=dict(u=u)))
# KŞ 0-0 (16-n): 1032 etkenli tarama; sifir4_16.txt
LIGQ = {'10hf': 2.10, '6ay': 2.21, '1y': 2.19, '4y': 2.18}   # scripts/kalibre_00.js ile uygulama verisinden: kLigP gol dağılımının %5'lik dilimi
SD = {'evEvde': 'EK', 'depDepte': 'DK', 'evTüm': 'EG', 'depTüm': 'DG'}; cnt = {}
for l in open(f'{D}/sifir4_16.txt', encoding='utf8'):
    c = [x.strip() for x in l.split('|')]
    if len(c) < 5: continue
    if re.search(r'lig·\w+·00', c[1]): continue   # lig 0-0 oranı eşiği: uygulamada karşılığı doğrulanmadı, eklenmez
    conds = []
    for t in c[1].split(' & '):
        m = re.match(r'(lig)·(\w+)·(gol|00)([≥≤])([\d.]+)$', t)
        if m:
            v = LIGQ[m.group(2)] if m.group(3) == 'gol' else float(m.group(5))   # lig gol eşiği: uygulamanın kendi lig ortalamasında alt %5 (eğitim dönemi)
            conds.append(['lig', m.group(2), m.group(3), 1 if m.group(4) == '≥' else 0, v]); continue
        m = re.match(r'(\w+)·(\w+)·son(\d+)·(\w+)([≥≤])([\d.]+)$', t)
        conds.append([SD[m.group(1)], m.group(2), int(m.group(3)), m.group(4), 1 if m.group(5) == '≥' else 0, float(m.group(6))])
    a = num(c[3].replace('(', ' ').replace(';', ' ').replace(')', ' ')); tr = num(c[2].split('(')[0])[0]
    ana = 'LİG' if conds[0][0] == 'lig' else conds[0][0] + str(conds[0][2]); cnt[ana] = cnt.get(ana, 0) + 1
    P.append(dict(c=f'KŞ-{ana}-MS0-0.{cnt[ana]}', g='KŞ', k='MSskor', cl='0-0', st=[a[2], a[3], int(a[1]), 0, tr, num(c[4])[0], 6.5], e=dict(z=conds)))
js = '/*KPDATA*/const KPDATA=' + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + ';/*KPEND*/'
s = open(IDX, encoding='utf8').read()
mj = '/*KPMOD*/const KPMOD=' + json.dumps({k: MOD[k] for k in USED}, ensure_ascii=False, separators=(',', ':')) + ';/*KPMEND*/'
s = re.sub(r'/\*KPMIG\*/.*?/\*KPMIGEND\*/', lambda m: '/*KPMIG*/const KPMIG=' + json.dumps(MIG, ensure_ascii=False, separators=(',', ':')) + ';/*KPMIGEND*/', s, flags=re.S)
s = re.sub(r'/\*KPMOD\*/.*?/\*KPMEND\*/', lambda m: mj, s, flags=re.S)
if '/*KPDATA*/' in s: s = re.sub(r'/\*KPDATA\*/.*?/\*KPEND\*/', lambda m: js, s, flags=re.S)
else: raise SystemExit('işaret yok')
open(IDX, 'w', encoding='utf8').write(s)
from collections import Counter
print(len(P), Counter(p['g'] for p in P), len(js))
