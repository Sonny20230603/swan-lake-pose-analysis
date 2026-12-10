"""YOLO 추적 결과에서 백조를 골라 따라가고, 백조 주변을 잘라 MediaPipe 33관절을 뽑는다."""
import json, cv2, numpy as np, mediapipe as mp
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
Y=json.load(open('/tmp/fc/yolo_track.json')); N=len(Y)
def hip(p): k=np.array(p['kp']); return k[[11,12],:2].mean(0) if k[[11,12],2].min()>.3 else np.array([(p['box'][0]+p['box'][2])/2,(p['box'][1]+p['box'][3])/2])
def iou(a,b):
    x0,y0=max(a[0],b[0]),max(a[1],b[1]); x1,y1=min(a[2],b[2]),min(a[3],b[3]); I=max(0,x1-x0)*max(0,y1-y0)
    return I/((a[2]-a[0])*(a[3]-a[1])+(b[2]-b[0])*(b[3]-b[1])-I+1e-9)
# 백조 트랙: YOLO 추적 id를 시간대별로 확인해 고름(15→22→34→41→45→46). 왕자 트랙 17,23,31,72,75,78,83 제외
SWAN={15,22,34,41,45,46}; start=0
sw={}
for i in range(N):
    ps=[p for p in Y[str(i)] if p['id'] in SWAN]
    if not ps: continue
    p=max(ps,key=lambda q:q['conf']); others=[q for q in Y[str(i)] if q is not p]
    ov=max([iou(p['box'],q['box']) for q in others],default=0)
    sw[i]={'box':p['box'],'id':p['id'],'overlap':round(ov,3),'n_people':len(Y[str(i)])}
print('start',start,'swan frames',len(sw),'/',N, 'ids',sorted(set(v['id'] for v in sw.values())))
det=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path='/mnt/user-data/uploads/PycharmProjects/dana_new/models/pose_landmarker_heavy.task'),num_poses=2,min_pose_detection_confidence=0.2,min_pose_presence_confidence=0.2))
cap=cv2.VideoCapture('/mnt/project-files/솔로2_20분04초_박수직전.mp4'); W,H=cap.get(3),cap.get(4)
lm={}
for i in range(N):
    ok,fr=cap.read()
    if not ok: break
    if i not in sw: lm[str(i)]=[]; continue
    b=sw[i]['box']; c=((b[0]+b[2])/2,(b[1]+b[3])/2); side=int(min(max((b[2]-b[0]),(b[3]-b[1]))*1.5+40,H))
    x0=int(np.clip(c[0]-side/2,0,W-side)); y0=int(np.clip(c[1]-side/2,0,H-side))
    crop=cv2.resize(fr[y0:y0+side,x0:x0+side],(512,512),interpolation=cv2.INTER_CUBIC)
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB))))
    best=None
    for pl in r.pose_landmarks:
        P=np.array([[x0+a.x*side,y0+a.y*side] for a in pl]); h=P[[23,24]].mean(0)
        inside=b[0]-10<=h[0]<=b[2]+10 and b[1]-10<=h[1]<=b[3]+10
        dd=np.linalg.norm(h-np.array(c))
        if inside and (best is None or dd<best[0]): best=(dd,pl)
    lm[str(i)]=[[round((x0+a.x*side)/W,5),round((y0+a.y*side)/H,5),round(a.visibility,3)] for a in best[1]] if best else []
json.dump(lm,open('/tmp/fc/fancam_swan_lm.json','w')); json.dump({str(k):v for k,v in sw.items()},open('/tmp/fc/fancam_swan_track.json','w'))
print('mediapipe ok',sum(1 for v in lm.values() if v))
