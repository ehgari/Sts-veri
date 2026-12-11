# Set istatistikleri: 16 veri seti x 23 (dönem,N) x 4 (at,yedi,İY at,İY yedi)
import json,datetime,collections as C,numpy as np,time
d=json.load(open('/home/user/d/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
PD={'10hf':70,'1ay':30,'2ay':61,'6ay':183,'1y':365,'4y':1461}
CMB=[('10hf',n) for n in (1,3,5,7,10)]+[('1ay',n) for n in (1,3,5)]+[('2ay',n) for n in (3,5,7)]+[('6ay',n) for n in (5,7,10,20)]+[('1y',n) for n in (7,10,20,40)]+[('4y',n) for n in (10,20,40,90)]
SETS=['EK','EZ','EG','DK','DZ','DG','AK','AG'];SETS=SETS+[s+'T' for s in SETS]
M=len(R);S=np.full((M,16,len(CMB),4),np.nan,np.float32)
LGP=['10hf','6ay','1y'];LG=np.full((M,3,4),np.nan,np.float32)  # lig: ev gol, dep gol, iy ev, iy dep
H=C.defaultdict(list);A=C.defaultdict(list);G=C.defaultdict(list);HA=C.defaultdict(list);HH=C.defaultdict(list);L=C.defaultdict(list)
pdv=np.array([PD[p] for p,_ in CMB]);nv=np.array([n for _,n in CMB])
def feat(a,o):
    if not a:return None
    X=np.array([r[:5] for r in a[-90:][::-1]],float);age=o-X[:,0];V=X[:,1:5]
    cs=np.nancumsum(V,0);cn=np.cumsum(~np.isnan(V),0)
    k=(age[None,:]<=pdv[:,None]).sum(1);use=np.minimum(k,nv);ok=use>=np.maximum(1,(nv+1)//2)
    out=np.full((len(CMB),4),np.nan)
    i=np.where(ok)[0];j=use[i]-1
    out[i]=cs[j]/np.maximum(cn[j],1);out[i][cn[j]==0]=np.nan
    return out
DAY=np.zeros(M,int);DIV=[];ACT=np.zeros((M,4),float);HT=[];AT=[]
t=time.time()
for i,m in enumerate(R):
    Dd,_,dv,h,a,hh,ha,fh,fa=m;o=Dd.toordinal();DAY[i]=o;DIV.append(dv);HT.append(h);AT.append(a)
    ACT[i]=[np.nan if hh is None else hh,np.nan if ha is None else ha,fh,fa]
    src=[H[h],A[h],G[h],A[a],H[a],G[a],HA[(h,a)],HH[(h,a)]]
    for s,lst in enumerate(src):
        f=feat(lst,o)
        if f is not None:S[i,s]=f
        lt=[r for r in lst[-200:] if r[5]==dv]
        f=feat(lt,o)
        if f is not None:S[i,8+s]=f
    # AG yönlendirme: HH kaydı (o, h-perspektif) -> h'ye göre çevir
    lg=L[dv][-800:]
    for pi,p in enumerate(LGP):
        x=[r for r in lg if o-r[0]<=PD[p]]
        if len(x)>=20:LG[i,pi]=np.nanmean(np.array([r[1:] for r in x],float),0)
    hv=hh is not None;ih,ia=(hh,ha) if hv else (np.nan,np.nan)
    rh=(o,fh,fa,ih,ia,dv);ra=(o,fa,fh,ia,ih,dv)
    H[h].append(rh);A[a].append(ra);G[h].append(rh);G[a].append(ra);HA[(h,a)].append(rh)
    L[dv].append((o,fh,fa,ih,ia))
    HH[(h,a)].append(rh);HH[(a,h)].append(ra)
    if i%10000==0:print(i,time.time()-t,flush=True)
np.savez('/home/user/mx/K.npz',S=S,LG=LG,DAY=DAY,DIV=np.array(DIV),ACT=ACT,HT=np.array(HT),AT=np.array(AT))
print('ok',time.time()-t)
