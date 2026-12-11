import json,datetime,collections as C,numpy as np
d=json.load(open('/home/user/sts-veri/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
home=C.defaultdict(list);away=C.defaultdict(list);h2h=C.defaultdict(list);rows=[];divs=[]
def g(L,f):return sum(f(x) for x in L)/len(L) if L else np.nan
for m in R:
    D,_,div,H,A,hh,ha,fh,fa=m
    if D>=datetime.date(2022,10,1):
        Hl=home[H][::-1][:9];Al=away[A][::-1][:9];E=h2h[H+'|'+A][::-1][:5]
        pH=g(Hl[:5],lambda x:3*(x[7]>x[8])+(x[7]==x[8]));pA=g(Al[:5],lambda x:3*(x[8]>x[7])+(x[7]==x[8]))
        rows.append([pH-pA,
          g(Hl,lambda x:x[7])+g(Al,lambda x:x[8]),            # atilan gol toplam
          g(Hl,lambda x:x[8])+g(Al,lambda x:x[7]),            # yenen gol toplam
          g(Hl[:3],lambda x:x[7]+x[8])+g(Al[:3],lambda x:x[7]+x[8])-(g(Hl,lambda x:x[7]+x[8])+g(Al,lambda x:x[7]+x[8])), # trend son3-son9
          g(Hl[:3],lambda x:x[7]+x[8])+g(Al[:3],lambda x:x[7]+x[8]),  # son3 toplam gol
          g(Hl,lambda x:x[5]>x[6]),g(Al,lambda x:x[6]>x[5]),  # IY onde bitirme ev / dep
          g(Hl,lambda x:x[7]>x[8]),g(Al,lambda x:x[8]>x[7]),  # galibiyet ev/dep
          g(Hl,lambda x:x[8]==0),g(Al,lambda x:x[7]==0),      # gol yememe ev/dep
          g(Hl,lambda x:x[5]+x[6]==0)+g(Al,lambda x:x[5]+x[6]==0), # IY golsuz orani
          g(Hl,lambda x:x[5]<x[6] and x[7]>x[8]),g(Al,lambda x:x[6]<x[5] and x[8]>x[7]), # geri donus ev/dep
          g(Hl,lambda x:x[5]>x[6] and x[7]<x[8]),g(Al,lambda x:x[6]>x[5] and x[8]<x[7]), # onde iken kaybetme ev/dep
          g(E,lambda x:x[7]-x[8]) if E else np.nan, len(E)])
        divs.append(div)
    home[H].append(m);away[A].append(m);h2h[H+'|'+A].append(m)
np.savez_compressed('f2.npz',F=np.array(rows,float),div=np.array(divs));print(len(rows))
