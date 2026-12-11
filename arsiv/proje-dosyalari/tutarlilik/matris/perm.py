import numpy as np,warnings,json,sys,collections as C;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/T.npz');zp=np.load('/home/user/mx/P.npz');DAY=zp['DAY'];DIV=zp['DIV'];M=len(DAY)
PN=['10hf','1ay','2ay','6ay','1y','4y'];NS=[3,4,5,6,7,8,9,15,20,40]
PR=['1E','2D','3ET','4TD','5ED','6ETD','71EO2D','83TO4D','9EOD']
PER=[0,3,4,5];NI=[0,1,2,3,4,5,6,9]
cells=[(pi,ni,p) for pi in PER for ni in NI for p in range(9)];K=len(cells)
cname=lambda c:f"{PR[c[2]]}x{NS[c[1]]}·{PN[c[0]]}·{'Grup' if c[2] in (2,3,5,7) else 'Genel'}"
def wil(h,n,zz=1.64):
    n=np.maximum(n,1);p=h/n;z2=zz*zz;return (p+z2/(2*n)-zz*np.sqrt(p*(1-p)/n+z2/(4*n*n)))/(1+z2/n)
TYPES=sys.argv[1:] or ['MS1X2','IYS','IYMS','IYskor','MSskor','IY25U','MS35U','MS05A']
NC={'MS1X2':3,'IYS':3,'IYMS':9,'IYskor':49,'MSskor':49,'IY25U':2,'MS35U':2,'MS05A':2}
OUT={}
t0=DAY.min()+120
for t in TYPES:
    Ofull=z['T_'+t];Act=z['A_'+t].astype(np.int16);nc=NC[t]
    O=np.stack([Ofull[:,a,b,c] for a,b,c in cells],1)
    valid=(Act>-9)&(DAY>=t0)&((O>=0).sum(1)>=40)
    idx=np.where(valid)[0];idx=idx[np.argsort(DAY[idx],kind='stable')];ntr=int(len(idx)*.75);nh=(len(idx)-ntr)//2
    tr=np.zeros(M,bool);tr[idx[:ntr]]=1;h1=np.zeros(M,bool);h1[idx[ntr:ntr+nh]]=1;h2=np.zeros(M,bool);h2[idx[ntr+nh:]]=1;te=h1|h2
    wk=lambda m:(DAY[m].max()-DAY[m].min()+1)/7;WT=wk(te);WTR=wk(tr)
    rng=np.random.default_rng(1);ti=np.where(te)[0];Act=Act.copy();Act[ti]=Act[rng.permutation(ti)]
    cls_base=np.array([(Act[te]==c).mean() for c in range(nc)])
    allowed=[1] if t in ('IY25U','MS35U','MS05A') else list(range(nc))
    MINS=25
    Otr=O[tr];Atr=Act[tr];T=len(Atr)
    # --- 2'li zincirler
    best=[]
    for i in range(K-1):
        a=Otr[:,i:i+1];B=Otr[:,i+1:]
        eq=(B==a)&(a>=0);hit=eq&(a==Atr[:,None])
        cc=np.broadcast_to(a,B.shape)
        jj=np.broadcast_to(np.arange(B.shape[1]),B.shape)
        key=(jj[eq]*nc+cc[eq]).astype(np.int64);n=np.bincount(key,minlength=B.shape[1]*nc);h=np.bincount((jj[hit]*nc+cc[hit]).astype(np.int64),minlength=B.shape[1]*nc)
        w=wil(h,n);w[n<MINS]=0
        for q in np.argsort(-w)[:40]:
            j,c=divmod(q,nc)
            if c in allowed and w[q]>0:best.append((w[q],h[q]/n[q],n[q],(i,i+1+j),c))
    best.sort(key=lambda x:-x[0]);best=best[:400]
    # --- 3. ve 4. halka: hücre, lig, uyum
    P4=O.reshape(M,-1)
    def uy(c):return (O==c).sum(1)/np.maximum((O>=0).sum(1),1)
    UY={c:uy(c) for c in allowed}
    cands=[]
    def add(mask,c,desc):
        n=(mask&tr).sum()
        if n<MINS:return
        h=((Act==c)&mask&tr).sum();cands.append((wil(h,n),mask,c,desc))
    for _,_,_,(i,j),c in best:
        m2=(O[:,i]==c)&(O[:,j]==c);d2=[cname(cells[i]),cname(cells[j])]
        add(m2,c,d2)
        hitK=((O==c)&m2[:,None]&tr[:,None]);nK=hitK.sum(0);hK=(hitK&(Act==c)[:,None]).sum(0)
        wK=wil(hK,nK);wK[nK<MINS]=0;wK[[i,j]]=0
        for k in np.argsort(-wK)[:3]:
            if wK[k]>0:
                m3=m2&(O[:,k]==c);add(m3,c,d2+[cname(cells[k])])
                hitL=((O==c)&m3[:,None]&tr[:,None]);nL=hitL.sum(0);hL=(hitL&(Act==c)[:,None]).sum(0);wL=wil(hL,nL);wL[nL<MINS]=0;wL[[i,j,k]]=0
                l=np.argmax(wL)
                if wL[l]>0:add(m3&(O[:,l]==c),c,d2+[cname(cells[k]),cname(cells[l])])
        for u in (.8,.9,.95):add(m2&(UY[c]>=u),c,d2+[f'uyum≥{u}'])
        dv=C.Counter(DIV[m2&tr])
        for g,cnt in dv.items():
            if cnt>=MINS:add(m2&(DIV==g),c,d2+[f'lig {g}'])
    # saf uyum (uretec adayi)
    for c in allowed:
        for u in (.8,.9,.95,1.0):add(UY[c]>=u,c,[f'saf uyum≥{u}'])
        for g in np.unique(DIV):
            for u in (.9,.95):
                m=(UY[c]>=u)&(DIV==g)
                if (m&tr).sum()>=MINS:add(m,c,[f'saf uyum≥{u}',f'lig {g}'])
    cands.sort(key=lambda x:-x[0])
    res=[];seen=set();ntest=0
    for w,m,c,desc in cands[:3000]:
        k=(c,tuple(desc))
        if k in seen:continue
        seen.add(k);ntest+=1
        n1,n2=(m&h1).sum(),(m&h2).sum()
        if n1<5 or n2<5:continue
        r0=(Act[m&tr]==c).mean();r1=(Act[m&h1]==c).mean();r2=(Act[m&h2]==c).mean();b=cls_base[c]
        ok=min(r1,r2)>=b+0.10 and min(r1,r2)>=r0-0.12
        if ok:res.append({'sinif':int(c),'zincir':' + '.join(desc),'egitim':round(100*r0,1),'y1':round(100*r1,1),'y2':round(100*r2,1),'n1':int(n1),'n2':int(n2),'hf':round((n1+n2)/WT,2),'taban':round(100*b,1),'ntr':int((m&tr).sum())})
    uy_rows=[]
    for c in allowed:
        for u in (.8,.9,.95,1.0):
            m=UY[c]>=u;uy_rows.append({'sinif':int(c),'uyum':u,'egitim':round(100*(Act[m&tr]==c).mean(),1),'y1':round(100*(Act[m&h1]==c).mean(),1),'y2':round(100*(Act[m&h2]==c).mean(),1),'hf':round((m&te).sum()/WT,1),'taban':round(100*cls_base[c],1)})
    OUT[t]={'denenen':ntest,'gecen':len(res),'zincirler':res[:40],'uyum':uy_rows,'test_hafta':round(WT,1)}
    print(t,'denenen',ntest,'gecen',len(res));sys.stdout.flush()
json.dump(OUT,open('/home/user/mx/perm_'+('_'.join(TYPES) if sys.argv[1:] else 'hepsi')+'.json','w'),ensure_ascii=False,indent=1)
