import numpy as np,itertools,sys,warnings;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/F4.npz');X=z['X'];y=z['y'];D=z['D'];names=list(z['names']);M=len(D)
MIN=int([a for a in sys.argv if a.isdigit()][0]) if any(a.isdigit() for a in sys.argv) else 5
valid=D>=D.min()+120;idx=np.where(valid)[0];ntr=int(len(idx)*.75);nh=(len(idx)-ntr)//2
tr=np.zeros(M,bool);tr[idx[:ntr]]=1;h1=np.zeros(M,bool);h1[idx[ntr:ntr+nh]]=1;h2=np.zeros(M,bool);h2[idx[ntr+nh:]]=1;te=h1|h2
if 'perm' in sys.argv:
    r=np.random.default_rng(3);ti=np.where(te)[0];y=y.copy();y[ti]=y[r.permutation(ti)]
WT=(D[te].max()-D[te].min()+1)/7;base=y[te].mean()
def wil(h,n,zz=1.64):
    n=np.maximum(n,1);p=h/n;z2=zz*zz;return (p+z2/(2*n)-zz*np.sqrt(p*(1-p)/n+z2/(4*n*n)))/(1+z2/n)
F={}
for i,nm in enumerate(names):
    a=X[:,i];ok=np.isfinite(a)
    if nm.endswith('gol'):F[nm+'≤']=(np.where(ok,-a,-1e9),-1)
    else:F[nm+'≥']=(np.where(ok,a,-1e9),1)
TH={}
for k,(a,s) in F.items():
    v=a[tr&(a>-1e8)]
    TH[k]=np.unique(np.quantile(v,[.5,.7,.85,.95,.99])) if len(v)>100 else []
def ev(m):
    n=(m&tr).sum();return (wil((y&m&tr).sum(),n),n) if n>=MIN else (-1,n)
c1=[(ev(F[k][0]>=t)[0],((k,t),)) for k in F for t in TH[k]]
c1.sort(key=lambda x:-x[0]);top=[c[1][0] for c in c1[:80]]
C=list(c1)
for (a,ta),(b,tb) in itertools.combinations(top,2):
    if a==b:continue
    C.append((ev((F[a][0]>=ta)&(F[b][0]>=tb))[0],((a,ta),(b,tb))))
C.sort(key=lambda x:-x[0]);t2=[c[1] for c in C if len(c[1])==2][:60]
for r in t2:
    for k,t in top[:40]:
        if k in (r[0][0],r[1][0]):continue
        C.append((ev((F[r[0][0]][0]>=r[0][1])&(F[r[1][0]][0]>=r[1][1])&(F[k][0]>=t))[0],r+((k,t),)))
C.sort(key=lambda x:-x[0])
out=[];seen=set()
fmt=lambda k,t:f"{k[:-1]}{k[-1]}{(-t if k.endswith('≤') else t):.2f}"
for sc,r in C:
    if sc<=0:continue
    key=tuple(sorted(fmt(k,t) for k,t in r))
    if key in seen:continue
    seen.add(key);m=np.ones(M,bool)
    for k,t in r:m&=F[k][0]>=t
    n0,n1,n2=(m&tr).sum(),(m&h1).sum(),(m&h2).sum()
    r0=y[m&tr].mean();r1=y[m&h1].mean() if n1 else np.nan;r2=y[m&h2].mean() if n2 else np.nan
    ok='TUTTU' if n1 and n2 and min(r1,r2)>=2*base else ('kısmen' if (n1+n2) and y[m&te].mean()>=2*base else 'tutmadı')
    out.append((sc,' & '.join(key),r0,n0,r1,n1,r2,n2,(n1+n2)/WT,ok))
    if len(out)>=400:break
print(f'taban %{100*base:.1f}; TUTTU {sum(o[-1]=="TUTTU" for o in out)}/{len(out)}')
if 'perm' not in sys.argv:
    with open('/mnt/project-files/sts/tutarlilik/matris/sifir2_n{MIN}.txt','w') as f:
        f.write(f'MS 0-0 denklemleri (400, egitim guvenine gore sirali). Taban test %{100*base:.1f}. TUTTU = yeni verinin iki yarisinda da >= 2x taban\nkural | egitim % (n) | yari1 % (n) | yari2 % (n) | mac/hafta | durum\n')
        for o in out:f.write(f'{o[1]} | {100*o[2]:.0f} ({o[3]}) | {100*o[4]:.0f} ({o[5]}) | {100*o[6]:.0f} ({o[7]}) | {o[8]:.2f} | {o[9]}\n')
    T=[o for o in out if o[-1]=='TUTTU'];T.sort(key=lambda o:-min(o[4],o[6]))
    for o in T[:12]:print(o[1],f'{100*o[2]:.0f}({o[3]}) {100*o[4]:.0f}({o[5]}) {100*o[6]:.0f}({o[7]}) {o[8]:.2f}/hf')
