import librosa,numpy as np,json
sr=22050;hop=1024;F=hop/sr
A=[811.71,812.75,813.75,814.8,815.87,816.89,817.93,818.98,820.02,821.04,822.07,823.11,824.13,825.13,826.11,827.1,828.06,829.05,830.03,831.05,832.1,833.09,834.19,835.21,836.21,837.2,838.23,839.25,840.25,841.29,842.41,843.5,844.5,845.49,846.52,847.51,848.54,849.53,850.56,851.6,852.62,853.69,854.71,855.78,856.8,857.8,858.8,859.77,860.75,861.75,862.75,863.77,864.79,865.83,866.9,867.92,868.97,869.99,871.04,872.06,873.08,874.08,875.03,876.03,877.,878.,879.,879.98,880.95]
B=[882.06,882.94,883.82,884.68,885.56,886.42,887.26,888.12,889.,889.86,890.72,891.58,892.43,893.29,894.15,895.04,895.89,896.75,897.59,898.43,899.26,900.1,900.93,901.72,902.49,903.26,904.09,904.95,905.79,906.65,907.48,908.34,909.15]
beats=A[:68]+B[:32]   # 100 dotted-quarter beats = bars 1..50
def feat(f,o,d):
    y,_=librosa.load(f,sr=sr,offset=o,duration=d)
    c=librosa.feature.chroma_cqt(y=y,sr=sr,hop_length=hop)
    on=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop); on=on/ (on.max()+1e-9)
    n=min(c.shape[1],len(on)); return np.vstack([c[:,:n],0.5*on[None,:n]])
segs=[((811.2,881.6),(11.3,113.2)),((881.6,910.3),(113.2,145.0))]
out=[]
for (l0,l1),(s0,s1) in segs:
    X=feat('act2.wav',l0,l1-l0); Y=feat('solo1.wav',s0,s1-s0)
    D,wp=librosa.sequence.dtw(X=X,Y=Y,metric='cosine',step_sizes_sigma=np.array([[1,1],[1,2],[2,1]]),weights_add=np.zeros(3),weights_mul=np.ones(3))
    wp=wp[::-1]; lt=wp[:,0]*F+l0; st=wp[:,1]*F+s0
    _,u=np.unique(lt,return_index=True)
    for bt in beats:
        if l0<=bt<l1: out.append((bt,float(np.interp(bt,lt[u],st[u]))))
    print('seg cost',D[-1,-1]/len(wp))
json.dump(out,open('beatmap.json','w'))
o=np.array(out); print(len(o)); 
for i in range(0,len(o),2): print(i//2+1, round(o[i,0],2), round(o[i,1],2), round(o[i+2,1]-o[i,1],2) if i+2<len(o) else '')
