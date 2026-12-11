import numpy as np,warnings;warnings.filterwarnings('ignore')
exec(open('ana.py').read().split("out={}")[0])
z2=np.load('/home/user/mx/P.npz');P=z2['P']
Q9=np.nanmean(P[:,5,6,:,:],axis=1)  # 9EOD x9 4y
t0=DAY.min()+120
for t in ['MS1X2','IYS','IYMS','MS35U','IY25U','MS05A']:
    O=z['T_'+t].astype(np.int16);Act=z['A_'+t];P4=O[:,5,0:7,:].reshape(M,-1)
    pred=np.ones(M,int) if t in BIN else mode(P4,KC[t]);u4,nv=share(P4,pred)
    valid=(pred>=0)&(Act>-9)&(DAY>=t0)&(nv>=20)
    idx=np.where(valid)[0];idx=idx[np.argsort(DAY[idx],kind='stable')];ntr=int(len(idx)*.75);te=idx[ntr:]
    if t=='MS1X2':sc=np.abs(Q9[:,2]-Q9[:,3]);fp=np.sign(Q9[:,2]-Q9[:,3])+1
    elif t=='IYS':sc=np.abs(Q9[:,0]-Q9[:,1]);fp=np.sign(Q9[:,0]-Q9[:,1])+1
    elif t=='IYMS':sc=np.abs(Q9[:,2]-Q9[:,3]);fp=(np.sign(Q9[:,2]-Q9[:,3])+1)*4
    elif t=='MS35U':sc=Q9[:,2]+Q9[:,3];fp=1
    elif t=='IY25U':sc=Q9[:,0]+Q9[:,1];fp=1
    else:sc=-(Q9[:,2]+Q9[:,3]);fp=1
    fp=np.broadcast_to(fp,(M,)) if np.isscalar(fp) else fp
    s=[]
    for q in (.2,.1,.05,.02):
        th=np.quantile(sc[te][~np.isnan(sc[te])],1-q);mm=te[sc[te]>=th]
        s.append(f'ust%{int(q*100)} %{100*(Act[mm]==fp[mm]).mean():.1f}')
    c=[]
    for th in (.8,.9,.95,1.0):
        mm=te[u4[te]>=th];c.append(f'uyum>={th} %{100*(Act[mm]==pred[mm]).mean():.1f} n{len(mm)}')
    hw=(pred[te]==2).mean() if t=='MS1X2' else 0
    print(t,'FAVORI:',' | '.join(s),'\n   SADECE UYUM:',' | '.join(c))
