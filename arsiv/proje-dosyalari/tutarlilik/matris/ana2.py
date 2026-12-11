import numpy as np,warnings,itertools,json,sys;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/T.npz');zp=np.load('/home/user/mx/P.npz');DAY=zp['DAY'];DIV=zp['DIV']
M=len(DAY);PN=['10hf','1ay','2ay','6ay','1y','4y']
def wil(h,n,zz=1.64):
    p=h/np.maximum(n,1);z2=zz*zz;return (p+z2/(2*n)-zz*np.sqrt(p*(1-p)/n+z2/(4*n*n)))/(1+z2/n)
def share(O,pred):  # O (M,K), pred (M,)
    v=O>=0;return (O==pred[:,None]).sum(1)/np.maximum(v.sum(1),1),v.sum(1)
def mode(O,K):
    best=np.full(len(O),-1);bc=np.zeros(len(O))
    for c in range(K):
        n=(O==c).sum(1);u=n>bc;best[u]=c;bc[u]=n[u]
    return best
TYPES=['MS1X2','IYS','IYMS','IYskor','MSskor','IY25U','MS35U','MS05A']
BIN={'IY25U','MS35U','MS05A'};KC={'MS1X2':3,'IYS':3,'IYMS':9,'IYskor':49,'MSskor':49}
out={}
t0=DAY.min()+120
for t in TYPES:
    O=z['T_'+t].astype(np.int16);Act=z['A_'+t]
    P4=O[:,5,0:7,:].reshape(M,-1)
    pred=np.ones(M,int) if t in BIN else mode(P4,KC[t])
    F={}
    F['uyum4y'],nv=share(P4,pred);F['veri']=nv
    for pi in range(5):F['uyum'+PN[pi]],_=share(O[:,pi,0:7,:].reshape(M,-1),pred)
    F['uyumTUM'],_=share(O[:,:,0:7,:].reshape(M,-1),pred)
    F['uyumGRUP'],_=share(O[:,5,0:7][:,:,[2,3,5,7]].reshape(M,-1),pred)
    F['uyumGENEL'],_=share(O[:,5,0:7][:,:,[0,1,4,6]].reshape(M,-1),pred)
    F['uyumH2H'],_=share(O[:,5,0:7][:,:,[4,5]].reshape(M,-1),pred)
    ok58=(O[:,5,2,:]==pred[:,None])&(O[:,5,5,:]==pred[:,None]);F['pencere58']=ok58.sum(1)/9
    F['donemler']=np.min(np.stack([F['uyum10hf'],F['uyum1y'],F['uyum4y']]),0)
    F['uzun']=((O[:,5,7:10][:,:,[0,1,6]]==pred[:,None,None]).reshape(M,-1).sum(1))/9
    F['kisa3']=((O[:,5,0,:]==pred[:,None]).sum(1))/9

    Pz=zp['P'] if 'Pz' not in globals() else Pz
    globals()['Pz']=Pz
    for pi,pn in ((0,'10hf'),(4,'1y'),(5,'4y')):
        for ni,nn in ((2,'x5'),(6,'x9'),(9,'x40')):
            q=np.nanmean(Pz[:,pi,ni,:,:],axis=1)
            if t in ('IYS','IYskor','IY25U'):d=q[:,0]-q[:,1];tot=q[:,0]+q[:,1]
            else:d=q[:,2]-q[:,3];tot=q[:,2]+q[:,3]
            pr=pred if t not in ('IYMS',) else pred%3
            if t in ('IYskor','MSskor'):pr=np.sign(pred//7-pred%7)+1
            if t in BIN:g=tot if t!='MS05A' else -tot
            else:g=np.where(pr==2,d,np.where(pr==0,-d,-np.abs(d)))
            F['guc'+pn+nn]=np.nan_to_num(g,nan=-9)
    valid=(pred>=0)&(Act>-9)&(DAY>=t0)&(nv>=20)
    hit=(Act==pred)&valid
    idx=np.where(valid)[0];idx=idx[np.argsort(DAY[idx],kind='stable')]
    ntr=int(len(idx)*.75);tr=np.zeros(M,bool);tr[idx[:ntr]]=1;te=np.zeros(M,bool);te[idx[ntr:]]=1
    h1=np.zeros(M,bool);h1[idx[ntr:ntr+(len(idx)-ntr)//2]]=1;h2=te&~h1
    wk=lambda m:(DAY[m].max()-DAY[m].min()+1)/7
    WTR,W1,W2=wk(tr),wk(h1),wk(h2)
    # lig taban (train): tahmin edilen sinifin ligdeki gercek orani
    lg=np.zeros(M)
    for dv in np.unique(DIV):
        mk=DIV==dv;trm=tr&mk
        for c in np.unique(pred[mk]):
            mm=mk&(pred==c);base=(Act[trm]==c).mean() if trm.sum()>30 else np.nan;lg[mm]=base
    F['ligtaban']=np.nan_to_num(lg,nan=0)
    # takim cizgisi: ev takiminin gecmiste (bu turde) tahmin isabeti (sızıntısız, son 20)
    import collections as C
    hist=C.defaultdict(list);tm=np.zeros(M)
    HT=zp['HT'];AT=zp['AT']
    for i in np.argsort(DAY,kind='stable'):
        a=hist[HT[i]][-20:];b=hist[AT[i]][-20:];L=a+b
        tm[i]=np.mean(L) if len(L)>=10 else np.nan
        if valid[i]:hist[HT[i]].append(hit[i]);hist[AT[i]].append(hit[i])
    F['takim']=np.nan_to_num(tm,nan=-1)
    base_all=hit[te].sum()/te.sum()
    maj=np.bincount(Act[tr].astype(int)+9).argmax()-9
    majr=(Act[te]==maj).mean()
    single=(O[:,5,4,8]==Act)&valid  # 9EOD x7 4y
    res={'n_tr':int(tr.sum()),'n_te':int(te.sum()),'uzlasi_hepsi_test':round(100*base_all,1),'tek9EOD7_test':round(100*(single[te].sum()/(te&(O[:,5,4,8]>=0)).sum()),1),'cogunluk_sinif_test':round(100*majr,1),'test_hafta':round(W1+W2,1)}
    names=list(F);Fa={k:np.asarray(F[k],float) for k in names}
    minsup=max(40,int(0.5*WTR))  # ~haftada 0.5
    thr={k:np.unique(np.quantile(Fa[k][tr],[.5,.6,.7,.8,.85,.9,.95,.98])) for k in names}
    cands=[]
    def ev(mask):
        a=mask&tr;n=a.sum()
        if n<minsup:return None
        return wil(hit[a].sum(),n),hit[a].sum()/n,n
    single_r={}
    for k in names:
        for th in thr[k]:
            r=ev(Fa[k]>=th)
            if r:cands.append((r[0],((k,th),)))
    cands.sort(key=lambda x:-x[0]);top=[c[1][0] for c in cands[:40]]
    for (k1,t1),(k2,t2) in itertools.combinations(top,2):
        if k1==k2:continue
        r=ev((Fa[k1]>=t1)&(Fa[k2]>=t2))
        if r:cands.append((r[0],((k1,t1),(k2,t2))))
    cands.sort(key=lambda x:-x[0]);top2=[c[1] for c in cands if len(c[1])==2][:30]
    for rule in top2:
        for (k3,t3) in top[:20]:
            if k3 in [a for a,_ in rule]:continue
            mm=np.ones(M,bool)
            for a,b in rule+((k3,t3),):mm&=Fa[a]>=b
            r=ev(mm)
            if r:cands.append((r[0],rule+((k3,t3),)))
    cands.sort(key=lambda x:-x[0])
    seen=set();rules=[]
    for sc,rule in cands:
        key=tuple(sorted(rule))
        if key in seen:continue
        seen.add(key);mm=np.ones(M,bool)
        for a,b in rule:mm&=Fa[a]>=b
        rt=hit[mm&tr].mean();r1=hit[mm&h1].mean();r2=hit[mm&h2].mean()
        n1,n2=(mm&h1).sum(),(mm&h2).sum()
        # ayni hacimde basit secim: 9EOD x7 4y tahminli maclar arasindan esit sayida rastgele -> taban = uzlasi_hepsi
        rules.append({'kural':' & '.join(f'{a}>={b:.2f}' for a,b in rule),'egitim':round(100*rt,1),'yari1':round(100*r1,1) if n1 else None,'yari2':round(100*r2,1) if n2 else None,'n1':int(n1),'n2':int(n2),'mac_hafta':round((n1+n2)/(W1+W2),1)})
        if len(rules)>=8:break
    res['kurallar']=rules
    # denklem: lojistik regresyon (egitimde), test ust %5/%10/%20
    X=np.stack([Fa[k] for k in names],1);mu=X[tr].mean(0);sd=X[tr].std(0)+1e-9;Xs=np.hstack([(X-mu)/sd,np.ones((M,1))])
    w=np.zeros(Xs.shape[1]);y=hit.astype(float)
    for _ in range(30):
        p=1/(1+np.exp(-Xs[tr]@w));g=Xs[tr].T@(p-y[tr])+1.0*w;H=(Xs[tr]*(p*(1-p))[:,None]).T@Xs[tr]+np.eye(len(w))
        w-=np.linalg.solve(H,g)
    s=Xs@w;eq={}
    for q in (.5,.8,.9,.95,.98):
        th=np.quantile(s[tr],q);mm=s>=th
        eq[f'ust%{int(round((1-q)*100))}']=[round(100*hit[mm&tr].mean(),1),round(100*hit[mm&h1].mean(),1),round(100*hit[mm&h2].mean(),1),round((mm&te).sum()/(W1+W2),1)]
    res['denklem']=eq;res['agirlik']={k:round(float(v),2) for k,v in zip(names,w[:-1])}
    # favori karsilastirma: kural#1 ile ayni test hacminde, 9EOD x9 4y ham deger en uc maclar
    out[t]=res;print(t,json.dumps(res,ensure_ascii=False)[:3000]);sys.stdout.flush()
json.dump(out,open('/home/user/mx/sonuc2.json','w'),ensure_ascii=False,indent=1)
