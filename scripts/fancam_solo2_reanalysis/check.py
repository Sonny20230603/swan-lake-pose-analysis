import json,cv2,numpy as np
tr=json.load(open('/tmp/fc/fancam_swan_track.json'))
cap=cv2.VideoCapture('/mnt/project-files/솔로2_20분04초_박수직전.mp4'); tiles=[]
for t in np.arange(2,126,3.5):
    i=int(t*29.97); cap.set(1,i); ok,fr=cap.read()
    s=tr.get(str(i))
    if s:
        b=list(map(int,s['box'])); cv2.rectangle(fr,(b[0],b[1]),(b[2],b[3]),(0,0,255),6)
    fr=cv2.resize(fr,(480,270)); cv2.putText(fr,f"{t:.1f}s",(5,25),0,0.8,(0,255,255),2); tiles.append(fr)
while len(tiles)%6: tiles.append(np.zeros_like(tiles[0]))
g=np.vstack([np.hstack(tiles[k:k+6]) for k in range(0,len(tiles),6)]); cv2.imwrite('/tmp/fc/check.jpg',g)
