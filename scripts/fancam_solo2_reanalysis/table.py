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
fps=30000/1001
lm=json.load(open('/tmp/fc/fancam_swan_lm.json')); tr=json.load(open('/tmp/fc/fancam_swan_track.json'))
df=run(lm,1920,1080); df.to_csv('/tmp/fc/out/fancam_per_frame_movement_candidates.csv',index=False,encoding='utf-8-sig')
bars=pd.read_csv('/tmp/fc/fan_bars.csv')
MISS={21,35,36,37,42,43,44,45,47,48}
rows=[]
for _,b in bars.iterrows():
    m=int(b['마디']); s=b['직캠 시작(초)'] if not np.isnan(b['직캠 시작(초)']) else b['직캠 끝(초)']-b['마디 길이(초)']
    f0,f1=int(round(s*fps)),int(round(b['직캠 끝(초)']*fps)); seg=df[(df.frame>=f0)&(df.frame<f1)]
    real=seg[~seg.label.isin(['자세 미검출','관찰 중','유사 예제 없음'])]
    cnt=Counter(real.label); top=cnt.most_common(2)
    ov=[tr[str(i)]['overlap'] for i in range(f0,f1) if str(i) in tr]
    det=sum(1 for i in range(f0,f1) if lm.get(str(i)))/max(f1-f0,1)
    rows.append({'마디':m,'solo2 결측':'결측' if m in MISS else '','직캠 시작(초)':round(s,2),'직캠 끝(초)':round(b['직캠 끝(초)'],2),
        'solo2 동작 후보(최다, 측정)':b['동작 후보(최다)'],
        '직캠 추정 동작(최다)':top[0][0] if top else '-','2순위':top[1][0] if len(top)>1 else '',
        '최다 비율':round(top[0][1]/len(real),2) if top else None,
        '직캠 백조 관절 검출률':round(det,2),'다른 사람과 겹친 프레임 비율':round(np.mean([o>.2 for o in ov]),2) if ov else None,
        '출처':'다른 공연(2019 뉴 윔블던, 맥스 웨스트웰) 추정 동작 · 수치 없음'})
T=pd.DataFrame(rows); T.to_csv('/tmp/fc/out/bars.csv',index=False,encoding='utf-8-sig')
both=T[(T['solo2 결측']=='')&(T['solo2 동작 후보(최다, 측정)']!='-')&(T['직캠 추정 동작(최다)']!='-')]
agree=(both['solo2 동작 후보(최다, 측정)']==both['직캠 추정 동작(최다)'])
agree2=agree|(both['solo2 동작 후보(최다, 측정)']==both['2순위'])
print('겹치는 마디',len(both),'1순위 일치',agree.sum(),'1·2순위 안 일치',agree2.sum())
print(T.drop(columns=['출처']).to_string())
