import numpy as np,sys,json,warnings,time;warnings.filterwarnings('ignore')
from scipy.stats import poisson
from sklearn.linear_model import LogisticRegression
z=np.load('/home/user/mx/K.npz',allow_pickle=True);S=z['S'];LG=z['LG'];DAY=z['DAY'];DIV=z['DIV'];ACT=z['ACT'];M=len(DAY)
CMB=[('10hf',n) for n in (1,3,5,7,10)]+[('1ay',n) for n in (1,3,5)]+[('2ay',n) for n in (3,5,7)]+[('6ay',n) for n in (5,7,10,20)]+[('1y',n) for n in (7,10,20,40)]+[('4y',n) for n in (10,20,40,90)]
SET=['EK','EZ','EG','DK','DZ','DG','AK','AG']
lg=np.where(np.isnan(LG[:,2]),LG[:,1],LG[:,2])  # 1y, yoksa 6ay
lgH,lgA,liH,liA=[lg[:,k] for k in range(4)]
REF={'K':(0,1),'Z':(1,0),'G':(2,2)}  # (at ref, yedi ref) 0=ev,1=dep,2=ort (ev takımı bakışı)
cells=[];LAM=[]
def side(E,D,c,io):
    gE,cE,gD,cD=S[:,E,c,0+2*io],S[:,E,c,1+2*io],S[:,D,c,0+2*io],S[:,D,c,1+2*io]
    h,a=(liH,liA) if io else (lgH,lgA);al=(h+a)/2;R=[h,a,al]
    eK=SET[E%8][1];dK=SET[D%8][1]
    # E seti: ev takımı; D seti: dep takımı (dep bakışında K=deplasman)
    rgE=R[REF[eK][0]];rcE=R[REF[eK][1]]
    dmap={'K':(1,0),'Z':(0,1),'G':(2,2)};rgD=R[dmap[dK][0]];rcD=R[dmap[dK][1]]
    return {'O':((gE+cD)/2,(gD+cE)/2),'X':(gE*cD/al,gD*cE/al),
            'L':(h*(gE/rgE)*(cD/rcD),a*(gD/rgD)*(cE/rcE)),'Ş':(np.sqrt(gE*cD),np.sqrt(gD*cE))}
PAIRS=[(0,3),(1,4),(2,5),(0,5),(2,3)]
for T in (0,8):
  for c,(p,n) in enumerate(CMB):
    for e,dd in PAIRS:
        a=side(e+T,dd+T,c,1);b=side(e+T,dd+T,c,0)
        for k in 'OXLŞ':
            cells.append(f"{k}{n}{SET[e]}{SET[dd]}{'T' if T else ''}·{p}");LAM.append(np.stack([a[k][0],a[k][1],b[k][0],b[k][1]],1))
    for s in (6,7):
        cells.append(f"O{n}{SET[s]}{'T' if T else ''}·{p}");LAM.append(np.stack([S[:,s+T,c,2],S[:,s+T,c,3],S[:,s+T,c,0],S[:,s+T,c,1]],1))
cells.append('Lig·1y');LAM.append(np.stack([liH,liA,lgH,lgA],1))
LAM=np.clip(np.stack(LAM,1),0.02,6).astype(np.float32)  # M x K x 4
K=LAM.shape[1];print('hücre',K,flush=True)
ah,aa,bh,ba=ACT.T
G=np.arange(10)
def pmf(l):return poisson.pmf(G,l[...,None]).astype(np.float32)
def rp(ph,pa):  # 1,X,2
    cdf=np.cumsum(pa,-1);w=(ph[...,1:]*cdf[...,:-1]).sum(-1);x=(ph*pa).sum(-1);return np.stack([w,x,1-w-x],-1)
def tot(ph,pa):  # toplam gol pmf 0..9
    t=np.zeros(ph.shape[:-1]+(10,),np.float32)
    for i in range(10):t[...,i:]+=ph[...,i:i+1]*pa[...,:10-i]
    return t
TYPE=sys.argv[1];PERM='perm' in sys.argv;HGB='hgb' in sys.argv
from sklearn.ensemble import HistGradientBoostingClassifier
def probs(sl):  # sl hücre dilimi -> dict sınıf->prob (M,len)
    L=LAM[:,sl];o={}
    if TYPE in('IYskor','IYS','IYAU','IYMS'):pih,pia=pmf(L[...,0]),pmf(L[...,1])
    if TYPE in('MSskor','MS','MSAU','IYMS'):pmh,pma=pmf(L[...,2]),pmf(L[...,3])
    if TYPE=='IYskor':
        for a,b in SC:o[f'{a}-{b}']=pih[...,a]*pia[...,b]
    if TYPE=='MSskor':
        for a,b in SC:o[f'{a}-{b}']=pmh[...,a]*pma[...,b]
    if TYPE=='IYS':r=rp(pih,pia);o.update({'1':r[...,0],'X':r[...,1],'2':r[...,2]})
    if TYPE=='MS':r=rp(pmh,pma);o.update({'1':r[...,0],'X':r[...,1],'2':r[...,2]})
    if TYPE=='IYMS':
        r1=rp(pih,pia);r2=rp(pmh,pma);N='1X2'
        for i in range(3):
            for j in range(3):o[f'{N[i]}/{N[j]}']=r1[...,i]*r2[...,j]
    if TYPE in('IYAU','MSAU'):
        t=tot(pih,pia) if TYPE=='IYAU' else tot(pmh,pma);cs=np.cumsum(t,-1)
        for ln in LINES:o[f'{ln}A']=cs[...,int(float(ln))];o[f'{ln}Ü']=1-cs[...,int(float(ln))]
    return o
# gerçek sınıflar
iyok=~np.isnan(ah);ms=np.ones(M,bool)
def res(x,y):return np.where(x>y,'1',np.where(x==y,'X','2'))
if TYPE=='IYskor':SC=[(0,0),(1,0),(0,1),(1,1),(2,0),(0,2),(2,1),(1,2)];Y={f'{a}-{b}':(ah==a)&(aa==b) for a,b in SC};OK=iyok
if TYPE=='MSskor':SC=[(0,0),(1,0),(0,1),(1,1),(2,0),(0,2),(2,1),(1,2),(2,2),(3,0),(3,1),(0,3),(1,3)];Y={f'{a}-{b}':(bh==a)&(ba==b) for a,b in SC};OK=ms
if TYPE=='IYS':r=res(ah,aa);Y={k:r==k for k in '1X2'};OK=iyok
if TYPE=='MS':r=res(bh,ba);Y={k:r==k for k in '1X2'};OK=ms
if TYPE=='IYMS':r1=res(ah,aa);r2=res(bh,ba);Y={f'{i}/{j}':(r1==i)&(r2==j) for i in '1X2' for j in '1X2'};OK=iyok
if TYPE=='IYAU':LINES=['0.5','1.5','2.5'];t=ah+aa;Y={};OK=iyok
if TYPE=='MSAU':LINES=['0.5','1.5','2.5','3.5'];t=bh+ba;Y={};OK=ms
if TYPE in('IYAU','MSAU'):
    for ln in LINES:Y[ln+'A']=t<float(ln);Y[ln+'Ü']=t>float(ln)
# olasılıklar (parça parça)
P={};
for s0 in range(0,K,128):
    o=probs(slice(s0,min(K,s0+128)))
    for k,v in o.items():P.setdefault(k,[]).append(v.astype(np.float16))
    del o
P={k:np.concatenate(v,1) for k,v in P.items()}
# UY payı: sınıfın hücrelerde en yüksek olduğu oran
keys=list(P);ST=np.stack([P[k] for k in keys],0)
binr=TYPE in('IYAU','MSAU')
if binr:UY={k:(P[k]>0.5).mean(1) for k in keys}
else:
    am=np.argmax(np.nan_to_num(ST,nan=-1),0);UY={k:(am==i).mean(1) for i,k in enumerate(keys)}
del ST
t0=DAY.min()+120;ci=CMB.index(('4y',10))
valid=OK&(DAY>=t0)&~np.isnan(S[:,2,ci,0])&~np.isnan(S[:,5,ci,0])
idx=np.where(valid)[0];idx=idx[np.argsort(DAY[idx],kind='stable')];ntr=int(len(idx)*.75);nh=(len(idx)-ntr)//2
tr,h1,h2=idx[:ntr],idx[ntr:ntr+nh],idx[ntr+nh:]
WT=(DAY[idx[ntr:]].max()-DAY[idx[ntr:]].min()+1)/7
rng=np.random.default_rng(7)
OUT={}
for cl in keys:
    y=Y[cl].astype(int);X=P[cl].astype(np.float32);ytr=y[tr].copy()
    if PERM:ytr=rng.permutation(ytr)
    med=np.nanmedian(X[tr],0);Xi=np.where(np.isnan(X),med,X)
    mu=Xi[tr].mean(0);sd=Xi[tr].std(0)+1e-6;Z=(Xi-mu)/sd
    cor=np.abs((Z[tr]*(ytr-ytr.mean())[:,None]).mean(0))/ (ytr.std()+1e-9);cor=np.nan_to_num(cor)
    sel=[]
    for j in np.argsort(-cor):
        if len(sel)>=120:break
        if all(abs(np.corrcoef(Z[tr[:8000],j],Z[tr[:8000],s])[0,1])<0.97 for s in sel[-40:]):sel.append(j)
    best=None
    for C_ in (3000,1500,800,400,200,100,50):
        m=LogisticRegression(alpha=C_,l1_ratio=1.0,solver='liblinear',max_iter=300).fit(Z[tr][:,sel],ytr)
        nz=(m.coef_[0]!=0).sum()
        if nz<=12 and nz>0:best=m
        if nz>12:break
    if best is None:continue
    sc=Z[:,sel]@best.coef_[0]+best.intercept_[0]
    if HGB:
        hg=HistGradientBoostingClassifier(max_iter=250,learning_rate=0.05,max_leaf_nodes=15,min_samples_leaf=80,l2_regularization=1.0,random_state=1).fit(X[tr][:,sel],ytr);sc=hg.predict_proba(X[:,sel])[:,1]
    kr=np.nanmean(X,1)  # KR/karma taban: tüm hücrelerin ort. olasılığı
    base=y[idx[ntr:]].mean();rows=[]
    for q in (0.005,0.01,0.02,0.05,0.1,0.2,0.3):
        th=np.quantile(sc[tr],1-q);thk=np.quantile(kr[tr],1-q)
        r={'q':q,'th':float(th)}
        for nm,ix in (('tr',tr),('h1',h1),('h2',h2)):
            mm=ix[sc[ix]>=th];mk=ix[kr[ix]>=thk];r[nm]=float(y[mm].mean()) if len(mm) else 0;r['n'+nm]=int(len(mm));r['k'+nm]=float(y[mk].mean()) if len(mk) else 0
        te=np.concatenate([h1,h2]);mm=te[sc[te]>=th];mo=mm[np.array([UY[cl][i] for i in mm])<0.9] if len(mm) else mm
        r['uyd']=float(y[mo].mean()) if len(mo) else 0;r['nuyd']=int(len(mo));r['hf']=len(mm)/WT
        lift=base+0.10 if base>=0.10 else 2*base
        r['pass']=bool(min(r['nh1'],r['nh2'])>=15 and min(r['h1'],r['h2'])>=lift and min(r['h1']-r['kh1'],r['h2']-r['kh2'])>=0.02 and r['tr']-min(r['h1'],r['h2'])<=0.12)
        rows.append(r)
    w=best.coef_[0];terms=sorted([(float(w[i]),cells[sel[i]]) for i in np.where(w!=0)[0]],key=lambda x:-abs(x[0]))
    OUT[cl]={'base':float(base),'tbase':float(y[tr].mean()),'terms':terms,'rows':rows,
      'eq':{'cells':[cells[sel[i]] for i in np.where(w!=0)[0]],'w':[float(w[i]) for i in np.where(w!=0)[0]],'mu':[float(mu[sel[i]]) for i in np.where(w!=0)[0]],'sd':[float(sd[sel[i]]) for i in np.where(w!=0)[0]],'med':[float(med[sel[i]]) for i in np.where(w!=0)[0]],'b':float(best.intercept_[0])}}
    print(TYPE,cl,'base%.3f'%base,'pass',[r['q'] for r in rows if r['pass']],flush=True)
json.dump({'WT':WT,'ntr':ntr,'nte':len(idx)-ntr,'cls':OUT},open(f'/home/user/kx/o_{TYPE}{"_perm" if PERM else ""}{"_hgb" if HGB else ""}.json','w'),ensure_ascii=False)
