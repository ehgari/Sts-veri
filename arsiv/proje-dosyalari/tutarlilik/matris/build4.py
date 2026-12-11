import json,datetime,collections as C,numpy as np
d=json.load(open('/home/user/d/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
PER=[(70,'10hf'),(30,'1ay'),(61,'2ay'),(183,'6ay'),(365,'1y'),(1461,'4y')];NS=[3,5,10,20,40,90]
ST=['00','u15','u25','iy00','atamama','yememe','gol']
L=[C.defaultdict(list) for _ in range(3)];H2=C.defaultdict(list);LG=C.defaultdict(list)
M=len(R);NF=4*6*6*7+6*2+6*2;X=np.full((M,NF),np.nan,np.float32);y=np.zeros(M,bool);D=np.zeros(M,int)
def feat(a,o):
    out=[]
    if not len(a):return [np.nan]*(6*6*7)
    A=np.array(a[-90:][::-1],float);age=o-A[:,0];V=A[:,1:]
    cs=np.nancumsum(V,0);cn=np.cumsum(~np.isnan(V),0)
    for pd,_ in PER:
        k=int((age<=pd).sum())
        for N in NS:
            if k>=N:out+=list(cs[N-1]/np.maximum(cn[N-1],1)) if True else None
            else:out+=[np.nan]*7
    return out
for i,m in enumerate(R):
    Dd,_,div,H,A,hh,ha,fh,fa=m;o=Dd.toordinal()
    row=feat(L[0][H],o)+feat(L[1][A],o)+feat(L[2][H],o)+feat(L[2][A],o)
    for src in (H2[tuple(sorted((H,A)))],LG[div]):
        a=src[-400:]
        for pd,_ in PER:
            x=[v for v in a if o-v[0]<=pd]
            row+=[np.mean([v[1] for v in x]),np.mean([v[2] for v in x])] if len(x)>=(1 if src is not LG[div] else 20) else [np.nan,np.nan]
    X[i]=row;y[i]=fh+fa==0;D[i]=o
    hv=hh is not None;hs,hc=(hh,ha) if hv else (np.nan,np.nan)
    rh=(o,fh+fa==0,fh+fa<=1,fh+fa<=2,(hs+hc==0) if hv else np.nan,fh==0,fa==0,fh+fa)
    ra=(o,fh+fa==0,fh+fa<=1,fh+fa<=2,(hs+hc==0) if hv else np.nan,fa==0,fh==0,fh+fa)
    L[0][H].append(rh);L[1][A].append(ra);L[2][H].append(rh);L[2][A].append(ra)
    H2[tuple(sorted((H,A)))].append((o,fh+fa==0,fh+fa));LG[div].append((o,fh+fa==0,fh+fa))
names=[f'{l}·{p}·son{N}·{s}' for l in ('evEvde','depDepte','evTüm','depTüm') for _,p in PER for N in NS for s in ST]+[f'{l}·{p}·{s}' for l in ('karşılıklı','lig') for _,p in PER for s in ('00','gol')]
np.savez('/home/user/mx/F5.npz',X=X,y=y,D=D,names=np.array(names));print(X.shape)
