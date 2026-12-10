import json,numpy as np,pandas as pd
U='/mnt/user-data/uploads/PycharmProjects/dana_new/'
FPS=30000/1001
CFG={'solo1':dict(lm=U+'data/score_imslp/solo1_zoom_lm.json',log=U+'output/solo1_1080_zoom_log.csv',wh=(960,552),beats='/home/user/w/beatmap.json',end=144.3),
     'solo2':dict(lm=U+'data/score_imslp/solo2_zoom_lm.json',log=U+'output/solo2_zoom_log.csv',wh=(960,540),beats='/home/user/w/beatmap2.json',end=108.0)}
UP=[11,12,13,14,15,16]; LO=[23,24,25,26,27,28]
LR={11:12,12:11,13:14,14:13,15:16,16:15,23:24,24:23,25:26,26:25,27:28,28:27}; J12=list(LR)
def load(lab):
    c=CFG[lab]; w,h=c['wh']
    d=json.load(open(c['lm'])); z=pd.read_csv(c['log']); zoomed=set(z.loc[z.status=='ok','frame'])
    fr={}
    for k,v in d.items():
        if not v: continue
        a=np.array(v)[:, :2]*[w,h]
        torso=np.linalg.norm(a[[11,12]].mean(0)-a[[23,24]].mean(0))
        if int(k) in zoomed or torso>=30: fr[int(k)]=(a,np.array(v)[:,2])
    return fr
def pairs(lab):
    fr=load(lab); ks=sorted(fr); out=[]
    tor=lambda a: np.linalg.norm(a[[11,12]].mean(0)-a[[23,24]].mean(0))
    for p,q in zip(ks,ks[1:]):
        a,_=fr[p]; b,_=fr[q]; gap=q-p
        sw=b.copy(); 
        for x,y in LR.items(): sw[x]=b[y]
        if np.linalg.norm(a[J12]-sw[J12],axis=1).mean()<np.linalg.norm(a[J12]-b[J12],axis=1).mean(): b=sw
        t=(tor(a)+tor(b))/2
        if t>1e-3:
            out.append(dict(frame=q,prev=p,up=np.linalg.norm(a[UP]-b[UP],axis=1).mean()/gap/t,lo=np.linalg.norm(a[LO]-b[LO],axis=1).mean()/gap/t))
    return pd.DataFrame(out),fr
if __name__=='__main__':
    for lab in CFG:
        P,fr=pairs(lab)
        P['ph']=(P.frame/FPS//10).astype(int)+1
        g=P.groupby('ph').agg(n=('up','size'),up=('up','mean'),lo=('lo','mean')).head(4)
        print(lab,len(fr)); print(g)
