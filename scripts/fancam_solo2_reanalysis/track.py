import json, sys
from ultralytics import YOLO
m=YOLO('/tmp/yolo/yolo11m-pose.pt')
out={}
for i,r in enumerate(m.track('/mnt/project-files/솔로2_20분04초_박수직전.mp4',stream=True,imgsz=960,conf=0.2,classes=[0],tracker='bytetrack.yaml',persist=True,verbose=False)):
    b=r.boxes; ids=b.id.int().tolist() if b.id is not None else [-1]*len(b)
    out[i]=[{'id':k,'box':[round(v,1) for v in bb],'conf':round(c,3),'kp':[[round(x,1),round(y,1),round(s,2)] for (x,y),s in zip(kp,ks)]} for k,bb,c,kp,ks in zip(ids,b.xyxy.tolist(),b.conf.tolist(),r.keypoints.xy.tolist(),r.keypoints.conf.tolist())]
    if i%300==0: print(i,flush=True)
json.dump(out,open('/tmp/fc/yolo_track.json','w'))
print('done',len(out))
