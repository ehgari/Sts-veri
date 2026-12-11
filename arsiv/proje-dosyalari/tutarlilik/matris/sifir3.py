import numpy as np,sys,warnings;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/F4.npz');X=z['X'];y=z['y'];D=z['D'];names=list(z['names']);M=len(D)
valid=D>=D.min()+120;idx=np.where(valid)[0];ntr=int(len(idx)*.75);nh=(len(idx)-ntr)//2
tr=np.zeros(M,bool);tr[idx[:ntr]]=1;h1=np.zeros(M,bool);h1[idx[ntr:ntr+nh]]=1;h2=np.zeros(M,bool);h2[idx[ntr+nh:]]=1;te=h1|h2
PERM='perm' in sys.argv
if PERM:r=np.random.default_rng(4);ti=np.where(te)[0];y=y.copy();y[ti]=y[r.permutation(ti)]
WT=(D[te].max()-D[te].min()+1)/7;base=y[te].mean()
# 1) profil: 0-0 maclarda vs digerleri, her etkenin ust/alt %20 dilimindeki 0-0 orani (lift)
conds=[]
for i,nm in enumerate(names):
    a=X[:,i];ok=np.isfinite(a)&tr
    if ok.sum()<2000:continue
    for q in (.8,.9,.95):
        hi=np.quantile(a[ok],q);lo=np.quantile(a[ok],1-q)
        for s,th,lab in ((1,hi,'≥'),(-1,lo,'≤')):
            m=np.isfinite(a)&((a>=th) if s>0 else (a<=th))
            if m.sum()==0:continue
            r=y[m&tr].mean()
            conds.append((r/y[tr].mean(),f'{nm}{lab}{th:.2f}',m))
conds.sort(key=lambda c:-c[0])
prof=[(round(c[0],2),c[1]) for c in conds[:20]]
C=conds[:150]
# 2) isin aramasi: kesisim 2..5, daraltarak
def sc(m,minn):
    n=(m&tr).sum()
    if n<minn:return -1
    h=(y&m&tr).sum();return (h+.5)/(n+8)  # kucuk n cezali oran
beam=[((c[1],),c[2]) for c in C[:60]];allr=[]
for depth in range(2,6):
    minn=max(8,40-8*depth)
    nb=[]
    for desc,m in beam:
        for c in C:
            if c[1] in desc or c[1].split('≥')[0].split('≤')[0] in [d.split('≥')[0].split('≤')[0] for d in desc]:continue
            mm=m&c[2];s=sc(mm,minn)
            if s>0:nb.append((s,desc+(c[1],),mm))
    nb.sort(key=lambda x:-x[0]);seen=set();beam=[]
    for s,d,m in nb:
        k=tuple(sorted(d))
        if k in seen:continue
        seen.add(k);beam.append((d,m));allr.append((s,d,m))
        if len(beam)>=150:break
allr.sort(key=lambda x:-x[0]);out=[];seen=set()
for s,d,m in allr:
    k=tuple(sorted(d))
    if k in seen:continue
    seen.add(k)
    n0,n1,n2=(m&tr).sum(),(m&h1).sum(),(m&h2).sum();r0=y[m&tr].mean();r1=y[m&h1].mean() if n1 else np.nan;r2=y[m&h2].mean() if n2 else np.nan;rt=y[m&te].mean() if n1+n2 else np.nan
    st='TUTTU' if n1 and n2 and min(r1,r2)>=.25 else ('yeni veride ≥%25' if rt>=.25 else 'tutmadı')
    out.append((d,r0,n0,r1,n1,r2,n2,rt,n1+n2,(n1+n2)/WT,st))
    if len(out)>=500:break
cnt={k:sum(o[-1]==k for o in out) for k in ('TUTTU','yeni veride ≥%25','tutmadı')}
hi40=[o for o in out if o[1]>=.4]
print('taban',round(100*base,1),cnt,'egitim>=%40:',len(hi40),'bunlarin yeni toplam orani %',round(100*np.nansum([o[7]*o[8] for o in hi40])/max(1,sum(o[8] for o in hi40)),1),'yeni n',sum(o[8] for o in hi40))
if not PERM:
    print('PROFIL',prof[:10])
    with open('/mnt/project-files/sts/tutarlilik/matris/sifir3_tum.txt','w') as f:
        f.write(f'0-0 ters tarama (2-5 halka, daraltma). Taban %{100*base:.1f}. TUTTU = iki yarida da >=%25\nkural | egitim % (n) | yari1 % (n) | yari2 % (n) | yeni toplam % (n) | /hf | durum\n')
        for o in out:f.write(f"{' & '.join(o[0])} | {100*o[1]:.0f} ({o[2]}) | {100*o[3]:.0f} ({o[4]}) | {100*o[5]:.0f} ({o[6]}) | {100*o[7]:.0f} ({o[8]}) | {o[9]:.2f} | {o[10]}\n")
    T=sorted([o for o in out if o[-1]!='tutmadı' and o[8]>=4],key=lambda o:-o[7])
    for o in T[:12]:print(' & '.join(o[0]),f'egit {100*o[1]:.0f}({o[2]}) y1 {100*o[3]:.0f}({o[4]}) y2 {100*o[5]:.0f}({o[6]}) yeni {100*o[7]:.0f}({o[8]}) {o[9]:.2f}/hf {o[10]}')
