import json,datetime,collections as C,numpy as np,math
d=json.load(open('/home/user/d/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
nan=float('nan')
# kayit: (gun, atti, yedi, iy_atti, iy_yedi)  takim bakisindan
Hh=C.defaultdict(list);Aa=C.defaultdict(list);TA=C.defaultdict(list);H2=C.defaultdict(list);LG=C.defaultdict(list)
def stats(L,N):
    L=L[-N:]
    if len(L)<min(N,5):return [nan]*10
    n=len(L);a=np.array(L,float)
    s,c,hs,hc=a[:,1],a[:,2],a[:,3],a[:,4];hv=~np.isnan(hs)
    r00=np.mean((s==0)&(c==0));fts=np.mean(s==0);cs=np.mean(c==0);u15=np.mean(s+c<=1);gt=np.mean(s+c)
    if hv.sum()>=3:
        hs2,hc2,s2,c2=hs[hv],hc[hv],s[hv],c[hv]
        h00=np.mean((hs2==0)&(hc2==0));ld=np.mean(hs2>hc2);ldl=np.mean((hs2>hc2)&(s2<c2));tr=np.mean(hs2<hc2);trw=np.mean((hs2<hc2)&(s2>c2))
    else:h00=ld=ldl=tr=trw=nan
    return [r00,fts,cs,u15,gt,h00,ld,ldl,tr,trw]
FN=['r00','fts','cs','u15','gt','h00','ld','ldl','tr','trw']
rows=[];Y=[];DAYS=[];DIVS=[]
for m in R:
    D,_,div,H,A,hh,ha,fh,fa=m;o=D.toordinal()
    f=[]
    for L in (Hh[H],Aa[A],TA[H],TA[A]):
        for N in (5,10,20):f+=stats(L,N)
    k=tuple(sorted((H,A)));E=H2[k][-6:]
    f+=[np.mean([x[0]==0 and x[1]==0 for x in E]) if E else nan,np.mean([x[0]+x[1] for x in E]) if E else nan,len(E)]
    lg=LG[div];l1=lg[-400:];l2=lg[-120:]
    for LL in (l1,l2):
        if len(LL)>=30:
            a=np.array(LL,float);f+=[np.mean((a[:,0]==0)&(a[:,1]==0)),np.mean(a[:,0]+a[:,1]),np.nanmean((a[:,2]>a[:,3])&(a[:,0]<a[:,1])),np.nanmean((a[:,2]<a[:,3])&(a[:,0]>a[:,1]))]
        else:f+=[nan]*4
    # Poisson
    def mean(L,i,N=10):
        L=L[-N:];return np.mean([x[i] for x in L]) if len(L)>=5 else nan
    lh=(mean(Hh[H],1)+mean(Aa[A],2))/2;la=(mean(Aa[A],1)+mean(Hh[H],2))/2
    f+=[math.exp(-(lh+la)) if lh==lh and la==la else nan,lh,la,lh-la]
    rows.append(f);Y.append((hh if hh is not None else nan,ha if ha is not None else nan,fh,fa));DAYS.append(o);DIVS.append(div)
    hv=hh is not None
    Hh[H].append((o,fh,fa,hh if hv else nan,ha if hv else nan));Aa[A].append((o,fa,fh,ha if hv else nan,hh if hv else nan))
    TA[H].append((o,fh,fa,hh if hv else nan,ha if hv else nan));TA[A].append((o,fa,fh,ha if hv else nan,hh if hv else nan))
    H2[tuple(sorted((H,A)))].append((fh,fa));LG[div].append((fh,fa,hh if hv else nan,ha if hv else nan))
names=[f'{l}{N}_{x}' for l in ('evEv','depDep','evTum','depTum') for N in (5,10,20) for x in FN]+['h2h00','h2hgol','h2hn']+[f'lig{w}_{x}' for w in ('400','120') for x in ('00','gol','12','21')]+['pois00','lamEv','lamDep','lamFark']
np.savez('/home/user/mx/F3.npz',X=np.array(rows,float),Y=np.array(Y,float),D=np.array(DAYS),DIV=np.array(DIVS),names=np.array(names))
print(len(rows),len(names))
