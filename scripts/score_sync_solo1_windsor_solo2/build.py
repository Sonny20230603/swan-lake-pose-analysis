import json,numpy as np,pandas as pd
from scipy import stats
from metrics import pairs,CFG
FPS=30000/1001
def bars(lab):
    o=np.array(json.load(open(CFG[lab]['beats']))); bt=list(o[::2,1])+[CFG[lab]['end']]; return np.array(bt)
SKIP={'관찰 중','자세 미검출','유사 예제 없음'}
res={}
for lab in CFG:
    bt=bars(lab); P,fr=pairs(lab)
    P['t']=P.frame/FPS; P['bar']=np.searchsorted(bt,P.t,side='right'); P.loc[(P.t<bt[0])|(P.t>=bt[-1]),'bar']=0
    L=pd.read_csv(f'{lab}_frame_labels.csv'); L['t']=L.frame/FPS-0.25   # 창 지연 보정
    L['bar']=np.searchsorted(bt,L.t,side='right'); L.loc[(L.t<bt[0])|(L.t>=bt[-1]),'bar']=0
    rows=[]
    for m in range(1,51):
        s,e=bt[m-1],bt[m]; vs=max(s,0); dur=e-s
        nf=int(round(max(0,e-vs)*FPS))
        q=P[P.bar==m]; l=L[(L.bar==m)]
        lv=l[~l.label.isin(SKIP)].label.value_counts()
        top=lv.index[0] if len(lv) else '-'; share=lv.iloc[0]/max(1,len(l)) if len(lv) else 0
        sec=lv.index[1] if len(lv)>1 else ''
        rows.append(dict(bar=m,group=(m-1)//4+1,start=s,end=e,dur=dur,frames_in_video=nf,pairs=len(q),
            coverage=len(q)/nf if nf else np.nan,upper=q.up.mean() if len(q) else np.nan,lower=q.lo.mean() if len(q) else np.nan,
            motion=top,motion_share=share,motion2=sec))
    B=pd.DataFrame(rows); B['total']=(B.upper+B.lower)/2
    G=[]
    for g,q in P[P.bar>0].assign(group=lambda x:(x.bar-1)//4+1).groupby('group'):
        bb=B[B.group==g]
        lv=L[(L.bar>0)&(((L.bar-1)//4+1)==g)&(~L.label.isin(SKIP))].label.value_counts()
        G.append(dict(group=g,bars=f'{(g-1)*4+1}~{min(g*4,50)}',start=bb.start.iloc[0],end=bb.end.iloc[-1],pairs=len(q),upper=q.up.mean(),lower=q.lo.mean(),motions=', '.join(f'{k}({v})' for k,v in lv.head(3).items())))
    res[lab]=(B,pd.DataFrame(G),P,L)
    print(lab,'bars with data',B.pairs.gt(0).sum())
B1,G1,_,_=res['solo1']; B2,G2,_,_=res['solo2']
# paired comparison bars where both have >=10 pairs
M=B1.merge(B2,on='bar',suffixes=('_1','_2'))
ok=M[(M.pairs_1>=10)&(M.pairs_2>=10)]
cmp=[]
for part in ['upper','lower','total']:
    a,b=ok[part+'_1'],ok[part+'_2']; w=stats.wilcoxon(a,b); t=stats.ttest_rel(a,b)
    cmp.append(dict(지표=part,비교마디수=len(ok),solo1평균=a.mean(),solo2평균=b.mean(),비율_solo2_solo1=b.mean()/a.mean(),t=t.statistic,p_t=t.pvalue,W=w.statistic,p_W=w.pvalue,solo2가큰마디=int((b>a).sum()),상관r=stats.pearsonr(a,b)[0],상관p=stats.pearsonr(a,b)[1]))
CMP=pd.DataFrame(cmp); print(CMP.to_string())
# by section
sec=lambda m:'A(1~34)' if m<=34 else 'B(35~42)' if m<=42 else 'C(43~50)'
ok=ok.assign(sec=ok.bar.map(sec))
S=ok.groupby('sec')[['upper_1','lower_1','upper_2','lower_2']].mean(); print(S)
same=(M.motion_1==M.motion_2)&(M.motion_1!='-'); print('same motion bars',same.sum())
pd.to_pickle((res,CMP,S,M),'res.pkl')
