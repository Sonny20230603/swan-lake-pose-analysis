import cv2, numpy as np, mediapipe as mp, sys
from mediapipe.tasks import python as mpp
from mediapipe.tasks.python import vision
det=vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(base_options=mpp.BaseOptions(model_asset_path='/mnt/user-data/uploads/PycharmProjects/dana_new/models/pose_landmarker_heavy.task'),num_poses=3,min_pose_detection_confidence=0.2,min_pose_presence_confidence=0.2))
cap=cv2.VideoCapture('/mnt/project-files/솔로2_20분04초_박수직전.mp4')
for t in [5,20,40,60,66,80,103,112,116,121]:
    cap.set(0,t*1000); ok,fr=cap.read(); H,W=fr.shape[:2]
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB))))
    out=[]
    for pl in r.pose_landmarks:
        P=np.array([[a.x*W,a.y*H] for a in pl]); out.append((int(P[23:25,0].mean()),int(P[23:25,1].mean()),int(np.ptp(P[:,1]))))
    print(t,out)
