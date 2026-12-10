import librosa, numpy as np, pandas as pd, json
sr=22050;hop=512;F=hop/sr
D='/mnt/user-data/uploads/종심작업/뉴분석/'
m1=pd.read_excel(D+'solo1_music_score_bar_map.xlsx'); m2=pd.read_excel(D+'solo2_music_score_bar_map.xlsx')
b1=m1['solo1 시작(초)'].astype(float).values; b1s=m1['solo1 둘째 박(초)'].astype(float).values
b2=m2['solo2 시작(초)'].astype(float).values; b2s=m2['solo2 둘째 박(초)'].astype(float).values
y1,_=librosa.load('/tmp/au/solo1.wav',sr=sr); y2,_=librosa.load('/tmp/au/solo2.wav',sr=sr)
def feat(y,o,d):
    yy=y[int(o*sr):int((o+d)*sr)]
    c=librosa.feature.chroma_cqt(y=yy,sr=sr,hop_length=hop)
    on=librosa.onset.onset_strength(y=yy,sr=sr,hop_length=hop); on=on/(on.max()+1e-9)
    n=min(c.shape[1],len(on)); return np.vstack([c[:,:n],0.5*on[None,:n]])
# segments: solo1 time range -> solo2 time range (A part / B·C part), split at pause before bar 35
segs=[((11.3,113.2),(0.0,82.5)),((113.2,145.5),(82.5,len(y2)/sr))]
mp=[]
for (a0,a1),(c0,c1) in segs:
    X=feat(y1,a0,a1-a0); Y=feat(y2,c0,c1-c0)
    # subsequence for first seg since solo2 starts mid bar 2: allow open begin on X side -> use subseq with Y as query
    if a0<12:
        Dm,wp=librosa.sequence.dtw(X=Y,Y=X,metric='cosine',subseq=True,step_sizes_sigma=np.array([[1,1],[1,2],[2,1]]),weights_add=np.zeros(3),weights_mul=np.ones(3))
        wp=wp[::-1]; t2=wp[:,0]*F+c0; t1=wp[:,1]*F+a0
    else:
        Dm,wp=librosa.sequence.dtw(X=X,Y=Y,metric='cosine',step_sizes_sigma=np.array([[1,1],[1,2],[2,1]]),weights_add=np.zeros(3),weights_mul=np.ones(3))
        wp=wp[::-1]; t1=wp[:,0]*F+a0; t2=wp[:,1]*F+c0
    print('seg',a0,'cost/len',round(Dm[-1].min()/len(wp) if a0<12 else Dm[-1,-1]/len(wp),4),'solo1 range',t1.min().round(2),t1.max().round(2))
    mp.append((t1,t2))
t1=np.concatenate([m[0] for m in mp]); t2=np.concatenate([m[1] for m in mp])
o=np.argsort(t1,kind='stable'); t1=t1[o]; t2=t2[o]; _,u=np.unique(t1,return_index=True)
pred=np.interp(b1,t1[u],t2[u]); preds=np.interp(b1s,t1[u],t2[u])
valid=b1>=t1.min()
df=pd.DataFrame({'마디':range(1,51),'solo1 시작':b1,'solo2 시작(LSO 경유)':b2,'solo2 시작(직접 DTW)':np.where(valid,pred,np.nan)})
df['차이(직접-LSO)']=df['solo2 시작(직접 DTW)']-df['solo2 시작(LSO 경유)']
# also beats (two per bar)
allb1=np.r_[b1,b1s]; allb2=np.r_[b2,b2s]; allp=np.r_[pred,preds]; ok=(allb2>0.3)&(allb1>=t1.min())
d=allp[ok]-allb2[ok]
print(df.round(2).to_string())
print('bars 3-50 diff: mean %.3f, MAE %.3f, max |%.3f|, within 0.3s: %d/%d'%(df['차이(직접-LSO)'][2:].mean(),df['차이(직접-LSO)'][2:].abs().mean(),df['차이(직접-LSO)'][2:].abs().max(),(df['차이(직접-LSO)'][2:].abs()<=0.3).sum(),48))
print('beats: MAE %.3f max %.3f n=%d'%(np.abs(d).mean(),np.abs(d).max(),len(d)))
df.to_csv('/tmp/au/direct_bars.csv',index=False)
