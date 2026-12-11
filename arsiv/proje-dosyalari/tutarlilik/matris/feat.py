import numpy as np,warnings;warnings.filterwarnings('ignore')
z=np.load('/home/user/mx/P.npz');P=z['P'];ACT=z['ACT'];DAY=z['DAY'];DIV=z['DIV']
M=len(DAY)
# protokoller: 0..5 kaynak, 6=71EO2D,7=83TO4D,8=9EOD
Q=np.full(P.shape[:3]+(9,4),np.nan,np.float32);Q[...,:6,:]=P
Q[...,6,:]=(P[...,0,:]+P[...,1,:])/2;Q[...,7,:]=(P[...,2,:]+P[...,3,:])/2;Q[...,8,:]=np.nanmean(P,axis=3)
ih,ia,fh,fa=[Q[...,k] for k in range(4)]
nan=np.isnan
def enc(cond_nan,val):v=val.astype(np.int16);v[cond_nan]=-1;return v
fi,fia=np.floor(ih),np.floor(ia);ff,ffa=np.floor(fh),np.floor(fa)
T={}
T['IYskor']=enc(nan(ih)|nan(ia),np.clip(fi,0,6)*7+np.clip(fia,0,6))
T['MSskor']=enc(nan(fh)|nan(fa),np.clip(ff,0,6)*7+np.clip(ffa,0,6))
T['IYS']=enc(nan(ih)|nan(ia),np.sign(fi-fia)+1)
rf,rfa=np.floor(fh+.5),np.floor(fa+.5)
T['MS1X2']=enc(nan(fh)|nan(fa),np.sign(rf-rfa)+1)
T['IYMS']=enc(nan(ih)|nan(fh),(np.sign(fi-fia)+1)*3+np.sign(rf-rfa)+1)
T['IY25U']=enc(nan(ih)|nan(ia),(ih+ia)>=2.5)
T['MS35U']=enc(nan(fh)|nan(fa),(fh+fa)>=3.5)
T['MS05A']=enc(nan(fh)|nan(fa),(fh+fa)<0.75)
ah,aa,bh,ba=ACT.T
A={}
okI=~nan(ah);
A['IYskor']=np.where(okI,np.clip(ah,0,6)*7+np.clip(aa,0,6),-9)
A['MSskor']=np.clip(bh,0,6)*7+np.clip(ba,0,6)
A['IYS']=np.where(okI,np.sign(ah-aa)+1,-9);A['MS1X2']=np.sign(bh-ba)+1
A['IYMS']=np.where(okI,(np.sign(ah-aa)+1)*3+np.sign(bh-ba)+1,-9)
A['IY25U']=np.where(okI,(ah+aa)>=3,-9);A['MS35U']=(bh+ba)>=4;A['MS05A']=(bh+ba)==0
np.savez('/home/user/mx/T.npz',**{'T_'+k:v for k,v in T.items()},**{'A_'+k:v.astype(np.int16) for k,v in A.items()})
print('ok')
