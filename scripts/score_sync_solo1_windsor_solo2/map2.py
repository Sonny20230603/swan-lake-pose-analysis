import librosa,numpy as np,json
sr=22050;hop=1024;F=hop/sr
exec(open('/home/user/map.py').read().split('def feat')[0].split('beats=')[0])  # A,B lists
beats=A[:68]+B[:32]
def feat(f,o,d):
    y,_=librosa.load(f,sr=sr,offset=o,duration=d)
    c=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=hop)
    on=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop); on=on/(on.max()+1e-9)
    n=min(c.shape[1],len(on)); return np.vstack([c[:,:n],0.5*on[None,:n]])
ss=np.array([[1,1],[1,2],[2,1]])
out=[]
for (l0,l1),(s0,s1),sub in [((805,881.6),(0,82.6),True),((881.6,910.3),(82.6,108.0),False)]:
    Y=feat('act2.wav',l0,l1-l0); X=feat('solo2.wav',s0,s1-s0)
    D,wp=librosa.sequence.dtw(X=X,Y=Y,metric='cosine',subseq=sub,step_sizes_sigma=ss,weights_add=np.zeros(3),weights_mul=np.ones(3))
    if sub:
        e=np.argmin(D[-1]); 
        D,wp=librosa.sequence.dtw(X=X,Y=Y,metric='cosine',subseq=True,step_sizes_sigma=ss,weights_add=np.zeros(3),weights_mul=np.ones(3))
    wp=wp[::-1]; st=wp[:,0]*F+s0; lt=wp[:,1]*F+l0
    C=librosa.sequence.dtw(X=X,Y=Y,metric='cosine',subseq=sub,step_sizes_sigma=ss,weights_add=np.zeros(3),weights_mul=np.ones(3),backtrack=False)
    print('seg',l0,'path lso %.1f-%.1f solo2 %.1f-%.1f'%(lt[0],lt[-1],st[0],st[-1]))
    # local cost
    from scipy.spatial.distance import cdist
    lc=np.array([1-np.dot(X[:,i],Y[:,j])/(np.linalg.norm(X[:,i])*np.linalg.norm(Y[:,j])+1e-9) for i,j in wp])
    for k in range(0,len(wp),len(wp)//15): print('  solo2 %.1f lso %.1f localcost(avg5s) %.3f'%(st[k],lt[k],lc[k:k+int(5/F)].mean()))
    _,u=np.unique(lt,return_index=True)
    for bt in beats:
        if lt[0]<=bt<=lt[-1]: out.append((bt,float(np.interp(bt,lt[u],st[u]))))
json.dump(out,open('beatmap2.json','w'))
o=np.array(out)
idx={b:i for i,b in enumerate(beats)}
for b,s in out[::2]: print(idx[b]//2+1 if idx[b]%2==0 else '-', b, round(s,2))
