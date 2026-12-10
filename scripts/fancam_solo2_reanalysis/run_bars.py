import sys; sys.path.insert(0,'/tmp/re/s'); from bar_metrics import *
X='/mnt/project-files/music-score-sync/solo1_solo2_per_bar_metrics_movement_candidates.xlsx'; U='/mnt/user-data/uploads/PycharmProjects/dana_new/data/score_imslp/'
b1=pd.read_excel(X,sheet_name='solo1 마디별'); b2=pd.read_excel(X,sheet_name='solo2 마디별'); bf=pd.read_csv('/tmp/re/fancam_bars.csv')
P1,n1=pairs(json.load(open(U+'solo1_zoom_lm.json')),960,552); s1=per_bar(P1,b1)
P2,n2=pairs(json.load(open(U+'solo2_zoom4_lm.json')),960,540); s2=per_bar(P2,b2)
lm=json.load(open('/tmp/fc/fancam_swan_lm.json')); tr=json.load(open('/tmp/fc/fancam_swan_track.json'))
keep={int(k) for k,v in lm.items() if v and tr.get(k,{}).get('overlap',0)<=0.1}
PF,nf=pairs(lm,1920,1080,keep); sf=per_bar(PF,bf)
keep2={k for k in keep if not (107<=k/FPS<=118)}
PF2,nf2=pairs(lm,1920,1080,keep2); sf2=per_bar(PF2,bf)
R={}
for tag,s,P,n in [('기존 solo2(윈저 2011, zoom4)',s2,P2,n2),('직캠 solo2(웨스트웰 2019)',sf,PF,nf),('직캠, 107~118초 제외(왕자와 엇갈림)',sf2,PF2,nf2)]:
    r,ok=compare(s1,s); R[tag]={'관절점 프레임 수':n,'프레임쌍 수':len(P),**r}
stat=pd.DataFrame(R)
MISS={21,35,36,37,42,43,44,45,47,48}
bt=pd.DataFrame({'마디':b1['마디'],'solo1 프레임쌍':s1.n,'solo1 상지':s1.upper,'solo1 하지':s1.lower,
  '윈저 프레임쌍':s2.n,'윈저 상지':s2.upper,'윈저 하지':s2.lower,'윈저 결측(쌍<10)':np.where(s2.n<10,'결측',''),
  '직캠 시작(초)':bf['시작(초)'],'직캠 끝(초)':bf['끝(초)'],'직캠 프레임쌍':sf.n,'직캠 상지':sf.upper,'직캠 하지':sf.lower,'직캠 결측(쌍<10)':np.where(sf.n<10,'결측',''),
  '직캠 상지>하지':np.where(sf.n>=10,np.where(sf.upper>sf.lower,'예','아니오'),'')})
pd.to_pickle((stat,bt,s1,s2,sf),'/tmp/re/bars.pkl')
pd.set_option('display.width',250); print(stat.round(3).to_string()); print(bt[bt['마디'].isin(MISS)][['마디','윈저 프레임쌍','직캠 프레임쌍','직캠 상지','직캠 하지']].round(3).to_string())
print('직캠 결측 마디:',bt.loc[bt['직캠 결측(쌍<10)']=='결측','마디'].tolist(),' 윈저 결측:',bt.loc[bt['윈저 결측(쌍<10)']=='결측','마디'].tolist())
