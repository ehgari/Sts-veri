import numpy as np,sys,warnings;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/F5.npz');X=z['X'];y=z['y'];D=z['D'];names=list(z['names']);M=len(D)
valid=D>=D.min()+120;idx=np.where(valid)[0];ntr=int(len(idx)*.75);nh=(len(idx)-ntr)//2
tr=np.zeros(M,bool);tr[idx[:ntr]]=1;h1=np.zeros(M,bool);h1[idx[ntr:ntr+nh]]=1;h2=np.zeros(M,bool);h2[idx[ntr+nh:]]=1;te=h1|h2
PERM='perm' in sys.argv
if PERM:r=np.random.default_rng(5);ti=np.where(te)[0];y=y.copy();y[ti]=y[r.permutation(ti)]
WT=(D[te].max()-D[te].min()+1)/7;base=y[te].mean();btr=y[tr].mean()
conds=[]
for i,nm in enumerate(names):
    a=X[:,i];ok=np.isfinite(a)&tr
    if ok.sum()<1500:continue
    low=nm.endswith('gol');
    for q in (.7,.8,.9,.95):
        th=np.quantile(a[ok],1-q if low else q)
        m=np.isfinite(a)&((a<=th) if low else (a>=th))
        n=(m&tr).sum()
        if n<100:continue
        conds.append((y[m&tr].mean()/btr,f"{nm}{'≤' if low else '≥'}{th:.2f}",m,nm))
conds.sort(key=lambda c:-c[0]);C=conds[:200]
def sc(m,minn):
    n=(m&tr).sum()
    return -1 if n<minn else ((y&m&tr).sum()+.5)/(n+10)
beam=[((c[1],),(c[3],),c[2]) for c in C[:80]];allr=[]
for depth in (2,3,4):
    nb=[]
    for d,fam,m in beam:
        for c in C:
            if c[3] in fam:continue
            mm=m&c[2];s=sc(mm,20)
            if s>0:nb.append((s,d+(c[1],),fam+(c[3],),mm))
    nb.sort(key=lambda x:-x[0]);seen=set();beam=[]
    for s,d,f,m in nb:
        k=tuple(sorted(d))
        if k in seen:continue
        seen.add(k);beam.append((d,f,m));allr.append((s,d,m))
        if len(beam)>=200:break
allr.sort(key=lambda x:-x[0]);out=[];seen=set()
for s,d,m in allr:
    k=tuple(sorted(d))
    if k in seen:continue
    seen.add(k);n0,n1,n2=(m&tr).sum(),(m&h1).sum(),(m&h2).sum()
    r0=y[m&tr].mean();r1=y[m&h1].mean() if n1 else np.nan;r2=y[m&h2].mean() if n2 else np.nan;rt=y[m&te].mean() if n1+n2 else np.nan
    st='TUTTU' if n1>=3 and n2>=3 and min(r1,r2)>=2*base else 'tutmadı'
    out.append((d,r0,n0,r1,n1,r2,n2,rt,n1+n2,(n1+n2)/WT,st))
    if len(out)>=600:break
T=[o for o in out if o[-1]=='TUTTU']
print('taban',round(100*base,1),'denklem',len(out),'TUTTU',len(T),'tuttu-ort yeni %',round(100*sum(o[7]*o[8] for o in T)/max(1,sum(o[8] for o in T)),1) if T else '-')
if not PERM:
    print('PROFIL',[(round(c[0],2),c[1]) for c in conds[:8]])
    T.sort(key=lambda o:-o[7])
    with open('/mnt/project-files/sts/tutarlilik/matris/sifir4_tum.txt','w') as f:
        f.write(f'0-0 tam matris (donem x son N x ev/dep/tum, 2-4 halka). Taban %{100*base:.1f}. TUTTU = iki yarida da >=2x taban (>=3 mac)\nkural | egitim % (n) | yari1 % (n) | yari2 % (n) | yeni toplam % (n) | /hf | durum\n')
        for o in out:f.write(f"{' & '.join(o[0])} | {100*o[1]:.0f} ({o[2]}) | {100*o[3]:.0f} ({o[4]}) | {100*o[5]:.0f} ({o[6]}) | {100*o[7]:.0f} ({o[8]}) | {o[9]:.2f} | {o[10]}\n")
    with open('/mnt/project-files/sts/tutarlilik/matris/sifir4_16.txt','w') as f:
        for i,o in enumerate(T):f.write(f"16-{i+1} | {' & '.join(o[0])} | egitim {100*o[1]:.0f}% ({o[2]}) | yeni {100*o[7]:.0f}% ({o[8]}; {100*o[3]:.0f}/{100*o[5]:.0f}) | {o[9]:.2f}/hf\n")
    for o in T[:12]:print(' & '.join(o[0]),f'egit {100*o[1]:.0f}({o[2]}) y1 {100*o[3]:.0f}({o[4]}) y2 {100*o[5]:.0f}({o[6]}) yeni {100*o[7]:.0f}({o[8]}) {o[9]:.2f}/hf')
