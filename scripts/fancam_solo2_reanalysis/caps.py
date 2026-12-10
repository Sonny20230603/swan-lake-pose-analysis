import json,cv2,numpy as np,pandas as pd
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',22)
tr=json.load(open('/tmp/fc/fancam_swan_track.json')); Y=json.load(open('/tmp/fc/yolo_track.json')); lm=json.load(open('/tmp/fc/fancam_swan_lm.json'))
T=pd.read_csv('/tmp/fc/out/bars.csv'); fps=30000/1001
E_=[(11,12),(11,13),(13,15),(12,14),(14,16),(11,23),(12,24),(23,24),(23,25),(25,27),(24,26),(26,28)]
cap=cv2.VideoCapture('/mnt/project-files/솔로2_20분04초_박수직전.mp4'); W,H=1920,1080
def tile(i):
    cap.set(1,i); ok,fr=cap.read(); s=tr.get(str(i))
    for p in Y[str(i)]:
        b=list(map(int,p['box'])); sel=s and p['box']==s['box']
        cv2.rectangle(fr,(b[0],b[1]),(b[2],b[3]),(0,0,255) if sel else (0,200,0),3)
    if lm.get(str(i)):
        P=[(int(q[0]*W),int(q[1]*H)) for q in lm[str(i)]]
        for a,b in E_: cv2.line(fr,P[a],P[b],(0,255,255),2)
    if s: b=s['box']; c=((b[0]+b[2])/2,(b[1]+b[3])/2); side=max(3*(b[3]-b[1]),520)
    else:
        bs=[p['box'] for p in Y[str(i)]]
        c=(np.mean([(b[0]+b[2])/2 for b in bs]),np.mean([(b[1]+b[3])/2 for b in bs])) if bs else (W/2,H*0.6); side=700
    side=int(min(side,H)); x0=int(np.clip(c[0]-side/2,0,W-side)); y0=int(np.clip(c[1]-side/2,0,H-side))
    return cv2.resize(fr[y0:y0+side,x0:x0+side],(300,300))
groups={'21':[21],'35-37':[35,36,37],'42-45':[42,43,44,45],'47-48':[47,48]}
for g,bars in groups.items():
    rows=[]
    for m in bars:
        r=T[T['마디']==m].iloc[0]; f0,f1=r['직캠 시작(초)']*fps,r['직캠 끝(초)']*fps
        fr=[int(f0+(f1-f0)*k/5.0) for k in [0.2,1,2,3,4,4.8]]
        row=np.hstack([tile(i) for i in fr])
        hdr=np.full((40,row.shape[1],3),255,np.uint8)
        im=Image.fromarray(hdr); d=ImageDraw.Draw(im)
        d.text((8,8),f"마디 {m}  (직캠 {r['직캠 시작(초)']:.1f}~{r['직캠 끝(초)']:.1f}초)   자동 후보: {r['직캠 추정 동작(최다)']} / {r['2순위'] if isinstance(r['2순위'],str) else ''}   관절 검출 {r['직캠 백조 관절 검출률']:.0%}",fill=(0,0,0),font=font)
        rows+= [cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR) if False else np.array(im)[:,:,::-1], row]
    top=Image.fromarray(np.full((44,1800,3),255,np.uint8)); d=ImageDraw.Draw(top)
    d.text((8,10),"다른 공연(2019 뉴 윔블던, 백조 맥스 웨스트웰) 관객 직캠 · 추정 동작 참고용 · 수치 아님 · 빨간 상자=백조로 고른 사람",fill=(200,0,0),font=font)
    img=np.vstack([np.array(top)[:,:,::-1]]+rows); cv2.imwrite(f'/tmp/fc/out/직캠_결측마디_{g}_캡처.jpg',img,[cv2.IMWRITE_JPEG_QUALITY,88])
print('ok')
