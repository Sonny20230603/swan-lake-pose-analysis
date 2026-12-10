import json,cv2,numpy as np
Y=json.load(open('/tmp/fc/yolo_track.json'))
cap=cv2.VideoCapture('/mnt/project-files/솔로2_20분04초_박수직전.mp4')
def feat(fr,p):
    k=np.array(p['kp'])
    if k[[5,6,11,12],2].min()<.3: return None
    q=k[[5,6,11,12],:2]; x0,y0=q.min(0).astype(int); x1,y1=q.max(0).astype(int)
    if x1-x0<4 or y1-y0<6: return None
    hsv=cv2.cvtColor(fr[y0:y1,x0:x1],cv2.COLOR_BGR2HSV).reshape(-1,3).astype(float)
    lab=cv2.cvtColor(fr[y0:y1,x0:x1],cv2.COLOR_BGR2LAB).reshape(-1,3).astype(float)
    return [hsv[:,1].mean(),lab[:,1].mean()-128,lab[:,2].mean()-128,hsv[:,2].mean()]
R={}
for i in range(0,3789,3):
    cap.set(1,i); ok,fr=cap.read()
    for p in Y[str(i)]:
        f=feat(fr,p)
        if f: R.setdefault(p['id'],[]).append((i,*f))
json.dump({str(k):v for k,v in R.items()},open('/tmp/fc/color.json','w'))
for k,v in R.items():
    a=np.array(v)
    if len(a)>5: print(k,len(a),'t%.0f-%.0f'%(a[0,0]/30,a[-1,0]/30),'S %.0f a %.1f b %.1f V %.0f'%tuple(a[:,1:].mean(0)))
