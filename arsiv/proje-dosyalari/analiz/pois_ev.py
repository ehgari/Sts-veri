import numpy as np,pickle,warnings;warnings.filterwarnings('ignore')
from math import factorial
FAC=np.array([factorial(i) for i in range(7)],float)
X,te,trn,fit1,val,act,D=pickle.load(open('pois_in.pkl','rb'));L1,L,_=pickle.load(open('pois_lam.pkl','rb'))
ah,aa,bh,ba=act.T;N=len(D);G=7;g=np.arange(G);W=56
def pm(l):return np.exp(-l[:,None])*l[:,None]**g[None,:]/FAC[None,:]
def dc(J,lh,la,rho):
    J=J.copy();J[:,0,0]*=1-lh*la*rho;J[:,0,1]*=1+lh*rho;J[:,1,0]*=1+la*rho;J[:,1,1]*=1-rho;return J/J.sum((1,2),keepdims=True)
def probs(Lx,rho_i,rho_f):
    ph,pa=pm(Lx['ih']),pm(Lx['ia']);HT=dc(ph[:,:,None]*pa[:,None,:],Lx['ih'],Lx['ia'],rho_i)
    l2h=np.maximum(Lx['fh']-Lx['ih'],.05);l2a=np.maximum(Lx['fa']-Lx['ia'],.05)
    SH=pm(l2h)[:,:,None]*pm(l2a)[:,None,:]
    FT=dc(pm(Lx['fh'])[:,:,None]*pm(Lx['fa'])[:,None,:],Lx['fh'],Lx['fa'],rho_f)
    # HT/FT sonucu ortak
    sg=np.sign(g[:,None]-g[None,:])
    HF=np.zeros((N,3,3))
    for h1 in g:
        for a1 in g:
            p1=HT[:,h1,a1];r1=int(np.sign(h1-a1))+1
            for h2 in g:
                for a2 in g:
                    r2=int(np.sign(h1+h2-a1-a2))+1;HF[:,r1,r2]+=p1*SH[:,h2,a2]
    return HT,FT,HF
def evalset(Lx,ri,rf):
    HT,FT,HF=probs(Lx,ri,rf);o={}
    hti=HT.reshape(N,-1).argmax(1);o['İY skor']=(np.ones(N,bool),(hti//G==ah)&(hti%G==aa),HT.reshape(N,-1).max(1))
    fti=FT.reshape(N,-1).argmax(1);o['MS skor']=(np.ones(N,bool),(fti//G==bh)&(fti%G==ba),FT.reshape(N,-1).max(1))
    sg=np.sign(np.arange(G)[:,None]-np.arange(G)[None,:])
    pI=np.stack([(HT*(sg==k)).sum((1,2)) for k in (-1,0,1)],1);pF=np.stack([(FT*(sg==k)).sum((1,2)) for k in (-1,0,1)],1)
    o['İYS']=(np.ones(N,bool),pI.argmax(1)-1==np.sign(ah-aa),pI.max(1));o['MS 1X2']=(np.ones(N,bool),pF.argmax(1)-1==np.sign(bh-ba),pF.max(1))
    ev={'1/1':(HF[:,2,2],(ah>aa)&(bh>ba)),'2/2':(HF[:,0,0],(ah<aa)&(bh<ba)),'1/2':(HF[:,2,0],(ah>aa)&(bh<ba)),'2/1':(HF[:,0,2],(ah<aa)&(bh>ba)),
        'İY 2.5 Üst':(1-sum(HT[:,i,j] for i in g for j in g if i+j<=2),ah+aa>=3),'MS 3.5 Üst':(1-sum(FT[:,i,j] for i in g for j in g if i+j<=3),bh+ba>=4),'MS 0.5 Alt':(FT[:,0,0],bh+ba==0)}
    return o,ev
best=(0,0,0)
for ri in (0,-.05,-.1,-.15):
    for rf in (0,-.05,-.1,-.15):
        o,_=evalset(L1,ri,rf);s=o['İY skor'][1][val].mean()+o['MS skor'][1][val].mean()
        if s>best[0]:best=(s,ri,rf)
_,ri,rf=best;print('rho',ri,rf)
o1,e1=evalset(L1,ri,rf);o,e=evalset(L,ri,rf)
RES={}
for k,(pr,h,cf) in o.items():
    q=np.quantile(cf[trn],.8);hi=te&(cf>=q)
    RES[k]=(h[te].mean(),te.sum(),h[hi].mean(),hi.sum());print(k,f"%{100*h[te].mean():.1f} n{te.sum()} | ust%20 guven %{100*h[hi].mean():.1f} n{hi.sum()}")
for k,(p,y) in e.items():
    p1,_=e1[k];best=None
    for qq in np.arange(.80,.9995,.0025):
        thr=np.quantile(p1[fit1],qq);m=val&(p1>=thr)
        if m.sum()<100:break
        if best is None or y[m].mean()>best[0]:best=(y[m].mean(),qq)
    qq=best[1];thr=np.quantile(p[trn],qq);m=te&(p>=thr)
    RES[k]=(y[m].mean(),m.sum(),qq,y[te].mean());print(k,f"%{100*y[m].mean():.1f} n{m.sum()} hf{m.sum()/W:.1f} esik ust%{100*(1-qq):.2f} ort.olasilik %{100*p[m].mean():.1f} taban %{100*y[te].mean():.1f}")
pickle.dump(RES,open('pois_res.pkl','wb'))
