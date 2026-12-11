import json,os,re
TY=[('MS','MS'),('IYS','IY'),('IYMS','IYMS'),('IYAU','IY'),('MSAU','MS'),('IYskor','IY'),('MSskor','MS')]
L=[];EQ={};perm={}
def code(c):return re.sub('·.*','',c)
for t,tc in TY:
    for kind,suf in (('DN',''),('DA','_hgb')):
        f=f'/home/user/kx/o_{t}{suf}.json'
        if not os.path.exists(f):L.append(f'| {t} | ({kind} çalışmadı) |');continue
        d=json.load(open(f))
        for cl,v in d['cls'].items():
            ok=[r for r in v['rows'] if r['pass'] and r['hf']>=0.3]
            if not ok:continue
            ok.sort(key=lambda r:-min(r['h1'],r['h2']))
            for i,r in enumerate(ok[:2],1):
                main=code(next((c for w,c in v['terms'] if not c.startswith('Lig')),v['terms'][0][1]));k=f"{kind}-{main}-{tc}{cl}.{i}"
                oth=', '.join(f"{c}({w:+.2f})" for w,c in v['terms'][:4])
                L.append(f"| {t} {cl} | {k} | %{100*r['h1']:.0f} / %{100*r['h2']:.0f} ({r['nh1']}/{r['nh2']}) | %{100*r['tr']:.0f} | {r['hf']:.1f} | %{100*v['base']:.0f} | %{100*r['kh1']:.0f} / %{100*r['kh2']:.0f} | %{100*r['uyd']:.0f} ({r['nuyd']}) | ilk %{100*r['q']:g} |"+(f" {oth}" if kind=='DN' else ' ağaç; ana halka DN ile aynı'))
                if kind=='DN':EQ[k]={'eşik':r['th'],**v['eq']}
    f=f'/home/user/kx/o_{t}_perm.json'
    if os.path.exists(f):
        d=json.load(open(f));perm[t]=sum(1 for v in d['cls'].values() for r in v['rows'] if r['pass'])
print('\n'.join(L));print('PERM',perm)
json.dump(EQ,open('/mnt/project-files/sts/tutarlilik/matris/kesif_denklem.json','w'),ensure_ascii=False,indent=0)
