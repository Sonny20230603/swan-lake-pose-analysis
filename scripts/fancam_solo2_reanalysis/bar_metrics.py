"""rescue_solo2_strict.py 와 같은 마디 지표: 연속 프레임쌍 좌우 보정 후 상지(11~16)·하지(23~28) 평균 이동거리/프레임간격/몸통길이, 뒤 프레임 시각으로 마디 배정."""
import json,sys,numpy as np,pandas as pd
from scipy import stats
FPS=30000/1001; UP=[11,12,13,14,15,16]; LO=[23,24,25,26,27,28]; J12=UP+LO
PERM=list(range(33))
for a,b in {11:12,12:11,13:14,14:13,15:16,16:15,23:24,24:23,25:26,26:25,27:28,28:27}.items(): PERM[a]=b
def pairs(d,w,h,keep=None):
    fr={int(k):np.array(v)[:,:2]*[w,h] for k,v in d.items() if v and (keep is None or int(k) in keep)}
    tor=lambda p: np.linalg.norm((p[11]+p[12])/2-(p[23]+p[24])/2); ks=sorted(fr); rows=[]
    for a,b in zip(ks[:-1],ks[1:]):
        p1,p2=fr[a],fr[b]; t,g=(tor(p1)+tor(p2))/2,b-a
        sw=p2[PERM]
        if np.linalg.norm(sw[J12]-p1[J12],axis=1).mean()<np.linalg.norm(p2[J12]-p1[J12],axis=1).mean(): p2=sw
        rows.append((b/FPS,np.linalg.norm(p2[UP]-p1[UP],axis=1).mean()/g/t,np.linalg.norm(p2[LO]-p1[LO],axis=1).mean()/g/t))
    return np.array(rows),len(fr)
def per_bar(P,bars):
    out=[]
    for k,r in bars.iterrows():
        st=bars["끝(초)"].shift(1).fillna(r["시작(초)"])[k]; m=(P[:,0]>=st)&(P[:,0]<r["끝(초)"])
        out.append({"마디":r["마디"],"n":int(m.sum()),"upper":P[m,1].mean() if m.any() else np.nan,"lower":P[m,2].mean() if m.any() else np.nan})
    return pd.DataFrame(out)
def compare(s1,s2,MIN=10):
    ok=(s1.n>=MIN)&(s2.n>=MIN); a,b=s1[ok],s2[ok]; u2,l2=b.upper.to_numpy(),b.lower.to_numpy(); t=stats.ttest_rel(u2,l2)
    r={"유효 마디 수":int(ok.sum()),"solo2 상지 평균(×100)":u2.mean()*100,"solo2 상지 SD(×100)":u2.std(ddof=1)*100,"solo2 하지 평균(×100)":l2.mean()*100,"solo2 하지 SD(×100)":l2.std(ddof=1)*100,
       "solo2 상지>하지 마디 수":int((u2>l2).sum()),"solo2 상지 vs 하지 t":t.statistic,"solo2 상지 vs 하지 p":t.pvalue,"df":len(u2)-1}
    for k,nm in (("upper","상지"),("lower","하지")):
        x1,x2=a[k].to_numpy(),b[k].to_numpy(); tt=stats.ttest_rel(x1,x2)
        r.update({f"{nm} solo1 평균(×100)":x1.mean()*100,f"{nm} solo2 평균(×100)":x2.mean()*100,f"{nm} 비율 solo2/solo1":x2.mean()/x1.mean(),f"{nm} t(solo1-solo2)":tt.statistic,f"{nm} p":tt.pvalue,
                  f"{nm} Wilcoxon p":stats.wilcoxon(x1,x2).pvalue,f"{nm} solo2가 큰 마디":int((x2>x1).sum()),f"{nm} 마디 상관 r":stats.pearsonr(x1,x2)[0],f"{nm} 상관 p":stats.pearsonr(x1,x2)[1]})
    return r,ok
