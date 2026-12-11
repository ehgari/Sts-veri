import numpy as np,itertools,json,sys,warnings;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/F3.npz');X=z['X'];Y=z['Y'];D=z['D'];names=list(z['names']);M=len(D)
t=np.load('/home/user/mx/T.npz')
# protokol matrisi: 288 hucrede MS skor 0-0 (floor) ve toplam<0.75 payi
O=t['T_MSskor'];sel=O[:,[0,3,4,5]][:,:,[0,1,2,3,4,5,6,9]].reshape(M,-1);v=(sel>=0).sum(1)
X=np.column_stack([X,(sel==0).sum(1)/np.maximum(v,1),(t['T_MS05A'][:,[0,3,4,5]][:,:,[0,1,2,3,4,5,6,9]].reshape(M,-1)==1).sum(1)/np.maximum(v,1)]);names+=['prot00pay','prot05Apay']
PERM='perm' in sys.argv
y=(Y[:,2]==0)&(Y[:,3]==0)
valid=(D>=D.min()+120)&(np.isfinite(X[:,names.index('evEv10_r00')]))&(np.isfinite(X[:,names.index('depDep10_r00')]))
idx=np.where(valid)[0];idx=idx[np.argsort(D[idx],kind='stable')];ntr=int(len(idx)*.75);nh=(len(idx)-ntr)//2
tr=np.zeros(M,bool);tr[idx[:ntr]]=1;h1=np.zeros(M,bool);h1[idx[ntr:ntr+nh]]=1;h2=np.zeros(M,bool);h2[idx[ntr+nh:]]=1;te=h1|h2
if PERM:
    rng=np.random.default_rng(2);ti=np.where(te)[0];y=y.copy();y[ti]=y[rng.permutation(ti)]
WT=(D[te].max()-D[te].min()+1)/7
base=y[te].mean();print(f'taban test %{100*base:.1f} egitim %{100*y[tr].mean():.1f} n_te {te.sum()} hafta {WT:.0f}')
def wil(h,n,zz=1.64):
    n=np.maximum(n,1);p=h/n;z2=zz*zz;return (p+z2/(2*n)-zz*np.sqrt(p*(1-p)/n+z2/(4*n*n)))/(1+z2/n)
# yon: her ozellik hem yuksek hem dusuk
F={};
for i,nm in enumerate(names):
    a=X[:,i];F[nm+'↑']=np.where(np.isfinite(a),a,-1e9);F[nm+'↓']=np.where(np.isfinite(a),-a,-1e9)
keys=list(F);MIN=40
TH={k:np.unique(np.quantile(F[k][tr&(F[k]>-1e8)],[.7,.8,.9,.95,.98])) for k in keys}
def ev(m):
    n=(m&tr).sum()
    if n<MIN:return -1
    return wil((y&m&tr).sum(),n)
c1=[]
for k in keys:
    for th in TH[k]:c1.append((ev(F[k]>=th),((k,th),)))
c1.sort(key=lambda x:-x[0]);top=[c[1][0] for c in c1[:60]]
cands=list(c1[:200])
for (a,ta),(b,tb) in itertools.combinations(top,2):
    if a[:-1]==b[:-1]:continue
    cands.append((ev((F[a]>=ta)&(F[b]>=tb)),((a,ta),(b,tb))))
cands.sort(key=lambda x:-x[0]);t2=[c[1] for c in cands if len(c[1])==2][:40]
for r in t2:
    for (k,th) in top[:30]:
        if k[:-1] in [q[0][:-1] for q in r]:continue
        m=(F[r[0][0]]>=r[0][1])&(F[r[1][0]]>=r[1][1])&(F[k]>=th);cands.append((ev(m),r+((k,th),)))
cands.sort(key=lambda x:-x[0])
res=[];seen=set();passed=0
for sc,r in cands[:2000]:
    kk=tuple(sorted(x[0] for x in r))+tuple(round(x[1],3) for x in r)
    if kk in seen or sc<0:continue
    seen.add(kk);m=np.ones(M,bool)
    for k,th in r:m&=F[k]>=th
    n1,n2=(m&h1).sum(),(m&h2).sum()
    if n1<8 or n2<8:continue
    r0,r1,r2=y[m&tr].mean(),y[m&h1].mean(),y[m&h2].mean()
    if min(r1,r2)>=base+0.06 and min(r1,r2)>=r0-0.08:
        passed+=1;res.append((min(r1,r2),' & '.join(f'{k}{th:.2f}' for k,th in r),round(100*r0,1),round(100*r1,1),round(100*r2,1),int(n1+n2),round((n1+n2)/WT,2)))
print('gecen',passed)
res.sort(key=lambda x:-x[0])
for x in res[:15]:print(x[1:])
# denklem: lojistik
Xs=X.copy();mu=np.nanmean(Xs[tr],0);Xs=np.where(np.isfinite(Xs),Xs,mu);sd=Xs[tr].std(0)+1e-9;Xs=np.hstack([(Xs-mu)/sd,np.ones((M,1))])
w=np.zeros(Xs.shape[1]);yt=y[tr].astype(float)
for _ in range(40):
    p=1/(1+np.exp(-Xs[tr]@w));g=Xs[tr].T@(p-yt)+5*w;H=(Xs[tr]*(p*(1-p))[:,None]).T@Xs[tr]+5*np.eye(len(w));w-=np.linalg.solve(H,g)
s=Xs@w
for q in (.9,.95,.98,.99,.995):
    th=np.quantile(s[tr],q);m=s>=th
    print(f'denklem ust%{100*(1-q):.1f}: egitim %{100*y[m&tr].mean():.1f} y1 %{100*y[m&h1].mean():.1f} y2 %{100*y[m&h2].mean():.1f} hf {(m&te).sum()/WT:.1f}')
o=np.argsort(-np.abs(w[:-1]))[:10];print('agirlik',[(names[i],round(w[i],2)) for i in o])
