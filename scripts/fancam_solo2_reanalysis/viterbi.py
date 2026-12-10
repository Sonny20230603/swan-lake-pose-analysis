"""95초 이후(왕자와 함께 움직이는 구간)는 추적 id가 자주 바뀌므로, 몸통 색(LAB a: 맨살인 백조가 더 붉음)과 위치 연속성으로 Viterbi 선택."""
import json,cv2,numpy as np
Y=json.load(open('/tmp/fc/yolo_track.json')); tr=json.load(open('/tmp/fc/fancam_swan_track.json'))
cap=cv2.VideoCapture('/mnt/project-files/솔로2_20분04초_박수직전.mp4')
S=int(95*29.97); N=len(Y); cap.set(1,S)
def info(fr,p):
    k=np.array(p['kp']); b=p['box']; h=max(b[3]-b[1],50)
    hip=k[[11,12],:2].mean(0) if k[[11,12],2].min()>.3 else np.array([(b[0]+b[2])/2,(b[1]+b[3])/2])
    a=None
    if k[[5,6,11,12],2].min()>=.3:
        q=k[[5,6,11,12],:2]; x0,y0=q.min(0).astype(int); x1,y1=q.max(0).astype(int)
        if x1-x0>=4 and y1-y0>=6: a=cv2.cvtColor(fr[y0:y1,x0:x1],cv2.COLOR_BGR2LAB)[:,:,1].mean()-128
    return hip,h,a
St=[]
for i in range(S,N):
    ok,fr=cap.read(); St.append([(p,)+info(fr,p) for p in Y[str(i)]]+[None])  # None = 백조 안 보임
INF=1e9; cost=[];back=[]
prev=None
for t,states in enumerate(St):
    un=[]
    for s in states:
        if s is None: un.append(2.0)
        else: un.append(0.8 if s[3] is None else float(np.clip(-(s[3]-10)/4,-2,2)))
    c=np.zeros(len(states)); bk=np.zeros(len(states),int)
    for j,s in enumerate(states):
        if prev is None: c[j]=un[j]; continue
        best=INF;arg=0
        for k,ps in enumerate(St[t-1]):
            if s is None or ps is None: pw=0.5 if (s is None)!=(ps is None) else 0
            else: pw=3*np.linalg.norm(s[1]-ps[1])/max(ps[2],s[2])
            v=cost[-1][k]+pw
            if v<best: best,arg=v,k
        c[j]=best+un[j]; bk[j]=arg
    cost.append(c); back.append(bk); prev=1
j=int(np.argmin(cost[-1])); path=[0]*len(St)
for t in range(len(St)-1,-1,-1): path[t]=j; j=back[t][j]
new={k:v for k,v in tr.items() if int(k)<S}
for t,j in enumerate(path):
    s=St[t][j]
    if s is None: continue
    p=s[0]; others=[q for q in Y[str(S+t)] if q is not p]
    def iou(a,b):
        x0,y0=max(a[0],b[0]),max(a[1],b[1]); x1,y1=min(a[2],b[2]),min(a[3],b[3]); I=max(0,x1-x0)*max(0,y1-y0)
        return I/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-I+1e-9)
    new[str(S+t)]={'box':p['box'],'id':p['id'],'overlap':round(max([iou(p['box'],q['box']) for q in others],default=0),3),'n_people':len(Y[str(S+t)]),'sel':'viterbi'}
json.dump(new,open('/tmp/fc/fancam_swan_track.json','w'))
print('frames after 95s chosen',sum(1 for t,j in enumerate(path) if St[t][j] is not None),'/',len(St))
