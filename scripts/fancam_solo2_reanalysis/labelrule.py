import json, numpy as np, pandas as pd, sys
sys.path.insert(0,'/tmp/fc/s')
from collections import deque, Counter
LABELS=["Extension derrière","Courus","Échappés","Cabriole devant","Grand jeté","Pirouette","Sissonne fermée","Extension seconde","Tour en l’air","Cabriole derrière","Waltz step / Balancé"]
bank=np.load('/mnt/user-data/uploads/PycharmProjects/dana_new/annchor_studio/reference.npz'); V,C=bank['vectors'],bank['classes']
J=[11,12,13,14,15,16,23,24,25,26,27,28]
def desc(seq):
    a=np.stack(seq); return np.concatenate([a.mean(0),a.std(0),np.abs(np.diff(a,axis=0)).mean(0)]).ravel()
def run(d,w,h):  # labels.py 와 같은 규칙
    n=len(d); hist=deque(maxlen=15); missed=0; rows=[]
    for i in range(n):
        v=d.get(str(i)) or []; pose=None
        if v:
            a=np.array(v); jj=a[J]; core=a[[11,12,23,24]]
            if (jj[:,2]>=.35).sum()>=8 and (core[:,2]>=.35).sum()>=3:
                xy=np.c_[jj[:,0]*w/h,jj[:,1]]; hp=xy[6:8].mean(0); sc=np.linalg.norm(xy[:2].mean(0)-hp)
                if sc>.005: pose=(xy-hp)/sc
        lab_,dist='자세 미검출',None
        if pose is None:
            missed+=1
            if missed>=5: hist.clear()
        else:
            missed=0; hist.append(pose); lab_='관찰 중'
            if len(hist)>=7:
                x=desc(hist); f=np.array(hist)[:,[1,0,3,2,5,4,7,6,9,8,11,10]].copy(); f[:,:,0]*=-1
                ds=np.minimum(np.abs(V-x).mean(1),np.abs(V-desc(f)).mean(1)); k=ds.argmin(); dist=float(ds[k])
                lab_=LABELS[C[k]] if dist<.34 else '유사 예제 없음'
        rows.append(dict(frame=i,label=lab_,dist=dist))
    return pd.DataFrame(rows)
