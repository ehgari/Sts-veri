import json,datetime,collections as C,numpy as np
d=json.load(open('/home/user/sts-veri/sts-data.json'))
def dt(s):
    for f in("%d/%m/%Y","%d/%m/%y"):
        try:return datetime.datetime.strptime(s,f).date()
        except:pass
R=sorted([[dt(r[0])]+r[1:] for r in d['rows']],key=lambda x:(x[0],x[1]))
home=C.defaultdict(list);away=C.defaultdict(list);h2h=C.defaultdict(list)
PR=['1E','2D','3ET','4TD','5ED','6ETD','7EXD','8EXD','9EXOD']
rows=[];acts=[];dates=[]
nan=float('nan')
def st(L,i,j):return (sum(x[i] for x in L)/len(L),sum(x[j] for x in L)/len(L)) if L else None
for m in R:
    D,_,div,H,A,hh,ha,fh,fa=m
    if D>=datetime.date(2022,10,1):
        Hl=home[H][::-1];Al=away[A][::-1];E=h2h[H+'|'+A][::-1]
        HL=[x for x in Hl if x[2]==div];AL=[x for x in Al if x[2]==div];EL=[x for x in E if x[2]==div]
        vec=np.full((4,9,10),nan)  # (IYh,IYa,MSh,MSa) x prot x window
        for n in range(1,11):
            for p,(i,j) in enumerate(((5,6),(7,8))):
                v={}
                for k,L in (('1E',Hl),('2D',Al),('3ET',HL),('4TD',AL),('5ED',E),('6ETD',EL)):
                    if len(L)>=n:v[k]=st(L[:n],i,j)
                if '1E' in v and '2D' in v:v['7EXD']=tuple((a+b)/2 for a,b in zip(v['1E'],v['2D']))
                if '3ET' in v and '4TD' in v:v['8EXD']=tuple((a+b)/2 for a,b in zip(v['3ET'],v['4TD']))
                if v:
                    q=list(v.values());v['9EXOD']=(sum(t[0] for t in q)/len(q),sum(t[1] for t in q)/len(q))
                for k,(x,y) in v.items():vec[2*p,PR.index(k),n-1]=x;vec[2*p+1,PR.index(k),n-1]=y
        rows.append(vec.reshape(4,90));acts.append((hh,ha,fh,fa));dates.append(D.toordinal())
    home[H].append(m);away[A].append(m);h2h[H+'|'+A].append(m)
np.savez_compressed('k12.npz',V=np.array(rows),act=np.array(acts),D=np.array(dates))
print(len(rows))
