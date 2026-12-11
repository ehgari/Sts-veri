import json,datetime,collections as C,numpy as np,sys
d=json.load(open('/home/user/d/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
PER=[70,30,61,183,365,99999]   # 10hf,1ay,2ay,6ay,1y,4y(tumu)
NS=[3,4,5,6,7,8,9,15,20,40]
M=len(R);P=np.full((M,6,10,6,4),np.nan,np.float32)
ACT=np.full((M,4),np.nan,np.float32);DAY=np.zeros(M,np.int32);DIV=[];HT=[];AT=[]
lists=[C.defaultdict(list) for _ in range(4)]  # home, away, h2h, (div-specific computed by filter)
NA=np.nan
for i,m in enumerate(R):
    D,_,div,H,A,hh,ha,fh,fa=m;o=D.toordinal()
    srcs=[lists[0][H][-80:],lists[1][A][-80:],None,None,lists[2][H+'|'+A][-40:],None]
    srcs[2]=[x for x in lists[0][H][-300:] if x[1]==div][-80:]
    srcs[3]=[x for x in lists[1][A][-300:] if x[1]==div][-80:]
    srcs[5]=[x for x in srcs[4] if x[1]==div]
    for s,L in enumerate(srcs):
        if len(L)<3:continue
        L=L[::-1];a=np.array([(x[0],)+x[2:] for x in L],np.float64)  # day,ih,ia,fh,fa
        age=o-a[:,0]
        for pi,pd in enumerate(PER):
            k=int((age<=pd).sum())
            if k<3:continue
            cs=np.cumsum(a[:k,1:],0)
            for ni,n in enumerate(NS):
                if n>k:break
                P[i,pi,ni,s]=cs[n-1]/n
    ACT[i]=[NA if hh is None else hh,NA if ha is None else ha,fh,fa];DAY[i]=o;DIV.append(div);HT.append(H);AT.append(A)
    rec=(o,div,NA if hh is None else hh,NA if ha is None else ha,fh,fa)
    lists[0][H].append(rec);lists[1][A].append(rec);lists[2][H+'|'+A].append(rec)
np.savez('/home/user/mx/P.npz',P=P,ACT=ACT,DAY=DAY,DIV=np.array(DIV),HT=np.array(HT),AT=np.array(AT))
print(M)
