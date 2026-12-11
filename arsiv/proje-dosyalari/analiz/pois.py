import numpy as np,datetime,pickle,warnings;warnings.filterwarnings('ignore')
from math import factorial
z=np.load('k12.npz');V=z['V'].reshape(-1,4,9,10).copy();act=z['act'];D=z['D']
V[:,:,8,:]=np.nanmean(V[:,:,:6,:],axis=2)
f=np.load('f2.npz',allow_pickle=True);F=f['F'];div=f['div']
N=len(D);te=D>=datetime.date(2025,7,1).toordinal();trn=~te;fit1=D<datetime.date(2024,7,1).toordinal();val=trn&~fit1
ah,aa,bh,ba=act.T.astype(float)
# ozellikler
cols=[]
for p in range(9):
    for x in (3,6,9):
        for c in range(4):
            v=V[:,c,p,x-1];fill=V[:,c,8,x-1];cols.append(np.where(np.isnan(v),fill,v))
    cols.append(np.isnan(V[:,0,p,5]).astype(float))
for i in range(F.shape[1]):cols.append(F[:,i])
lg={d:(bh[trn&(div==d)]+ba[trn&(div==d)]).mean() for d in np.unique(div)};lgi={d:(ah[trn&(div==d)]+aa[trn&(div==d)]).mean() for d in np.unique(div)}
lgh={d:bh[trn&(div==d)].mean() for d in np.unique(div)};lga={d:ba[trn&(div==d)].mean() for d in np.unique(div)}
for dd in (lg,lgi,lgh,lga):cols.append(np.array([dd[d] for d in div]))
X=np.stack(cols,1);mu=np.nanmean(X[trn],0);X=np.where(np.isnan(X),mu,X);sd=X[trn].std(0)+1e-9;X=(X-mu)/sd
X=np.hstack([X,np.ones((N,1))])
def fit_pois(y,m,l2=10.0,it=25):
    Xm=X[m];ym=y[m];w=np.zeros(X.shape[1]);w[-1]=np.log(ym.mean());R=l2*np.eye(len(w));R[-1,-1]=0
    for i in range(it):
        lam=np.exp(np.clip(Xm@w,-10,5));g=Xm.T@(lam-ym)+R@w;H=(Xm*lam[:,None]).T@Xm+R
        w-=np.linalg.solve(H,g)
    return w
def lams(m):
    W={k:fit_pois(y,m) for k,y in (('ih',ah),('ia',aa),('fh',bh),('fa',ba))}
    return {k:np.exp(X@w) for k,w in W.items()},W
pickle.dump((X,te,trn,fit1,val,act,D),open('pois_in.pkl','wb'))
L1,_=lams(fit1);L,Wt=lams(trn)
pickle.dump((L1,L,Wt),open('pois_lam.pkl','wb'))
for k in L:print(k,'test ort',L[k][te].mean().round(3),'gercek',{'ih':ah,'ia':aa,'fh':bh,'fa':ba}[k][te].mean().round(3))
