import librosa, numpy as np, pandas as pd
sr=22050;hop=512;F=hop/sr
y2,_=librosa.load('/tmp/fc/s2.wav',sr=sr); yf,_=librosa.load('/tmp/fc/fan.wav',sr=sr)
def feat(y,o,d):
    yy=y[int(o*sr):int((o+d)*sr)]
    c=librosa.feature.chroma_cqt(y=yy,sr=sr,hop_length=hop)
    on=librosa.onset.onset_strength(y=yy,sr=sr,hop_length=hop); on=on/(on.max()+1e-9)
    n=min(c.shape[1],len(on)); return np.vstack([c[:,:n],0.5*on[None,:n]])
bars=pd.read_csv('/mnt/project-files/music-score-sync/solo2_score_sync_landmarks_movement_candidates_av_aligned_bar_table.csv')
Yf=feat(yf,0,len(yf)/sr)
T2=[];TF=[]
for c0,c1 in [(0.0,82.5),(82.5,len(y2)/sr)]:
    X=feat(y2,c0,c1-c0)
    Dm,wp=librosa.sequence.dtw(X=X,Y=Yf,metric='cosine',subseq=True,step_sizes_sigma=np.array([[1,1],[1,2],[2,1]]),weights_add=np.zeros(3),weights_mul=np.ones(3))
    wp=wp[::-1]; t2=wp[:,0]*F+c0; tf=wp[:,1]*F
    print('seg',c0,c1,'-> fan',tf.min().round(2),tf.max().round(2),'cost/len',round(Dm[-1].min()/len(wp),4))
    T2.append(t2);TF.append(tf)
t2=np.concatenate(T2);tf=np.concatenate(TF);o=np.argsort(t2,kind='stable');t2=t2[o];tf=tf[o];_,u=np.unique(t2,return_index=True)
s=bars['시작(초)'].values; e=bars['끝(초)'].values
bars['직캠 시작(초)']=np.where(s>=0,np.interp(s,t2[u],tf[u]),np.nan); bars['직캠 끝(초)']=np.interp(e,t2[u],tf[u])
bars['직캠 길이/solo2 길이']=(bars['직캠 끝(초)']-bars['직캠 시작(초)'])/bars['마디 길이(초)']
bars.to_csv('/tmp/fc/fan_bars.csv',index=False); np.savez('/tmp/fc/path.npz',t2=t2[u],tf=tf[u])
# random-offset control: cost of matching solo2 seg A against shuffled region
