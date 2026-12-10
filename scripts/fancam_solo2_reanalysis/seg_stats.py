import pandas as pd,numpy as np
from scipy import stats
X='/mnt/project-files/music-score-sync/solo1_solo2_per_bar_metrics_movement_candidates.xlsx'
b1=pd.read_excel(X,sheet_name='solo1 마디별'); b2=pd.read_excel(X,sheet_name='solo2 마디별'); bf=pd.read_csv('/tmp/re/fancam_bars.csv')
def load(f,b):
    d=pd.read_csv(f); mid=(d['시작(초)']+d['종료(초)'])/2; lo,hi=b['시작(초)'].iloc[0],b['끝(초)'].iloc[-1]
    d=d[(mid>=lo)&(mid<hi)].copy(); d['마디']=np.searchsorted(b['끝(초)'].values,((d['시작(초)']+d['종료(초)'])/2).values,side='right')+1
    return d
S1=load('/tmp/re/seg/solo1_seg.csv',b1); S2=load('/tmp/re/seg/solo2_zoom4_seg.csv',b2); SF=load('/tmp/re/seg/fancam_seg.csv',bf)
M=['평균 속도(몸통/초)','최고 속도(몸통/초)','왼쪽 팔꿈치 평균 각도(°)','오른쪽 팔꿈치 평균 각도(°)','왼쪽 무릎 평균 각도(°)','오른쪽 무릎 평균 각도(°)']
rows=[]
for tag,S in [('기존 solo2(윈저)',S2),('직캠 solo2(웨스트웰)',SF)]:
    for scope in ['판정','전체']:
        a=S1 if scope=='전체' else S1[S1['판정']=='판정']; b=S if scope=='전체' else S[S['판정']=='판정']
        for m in M:
            x,y=a[m].dropna(),b[m].dropna(); t=stats.ttest_ind(x,y,equal_var=False); u=stats.mannwhitneyu(x,y,alternative='two-sided')
            rows.append({'solo2 자료':tag,'세그먼트':scope,'지표':m,'solo1 n':len(x),'solo1 M':x.mean(),'solo1 SD':x.std(),'solo2 n':len(y),'solo2 M':y.mean(),'solo2 SD':y.std(),'Welch t':t.statistic,'t p':t.pvalue,'U':u.statistic,'U p':u.pvalue})
T=pd.DataFrame(rows)
cnt={'solo1':S1,'기존 solo2(윈저)':S2,'직캠 solo2(웨스트웰)':SF}
summ=pd.DataFrame({k:{'음악 안 세그먼트':len(v),'판정':int((v['판정']=='판정').sum()),'보류':int((v['판정']=='보류').sum()),'보류 비율':round((v['판정']=='보류').mean(),3),'세그먼트 있는 마디 수':v['마디'].nunique(),'판정 세그먼트 총 길이(초)':round(v.loc[v['판정']=='판정','길이(초)'].sum(),2)} for k,v in cnt.items()})
lab=pd.concat({k:v[v['판정']=='판정']['동작 후보'].value_counts() for k,v in cnt.items()},axis=1).fillna(0).astype(int)
pd.to_pickle((T,summ,lab,S1,S2,SF),'/tmp/re/seg.pkl')
pd.set_option('display.width',250)
print(summ.to_string()); print(lab.to_string())
print(T.round(3).to_string())
