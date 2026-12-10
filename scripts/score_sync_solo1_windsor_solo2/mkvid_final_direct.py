import sys,json,subprocess,numpy as np,pandas as pd
from PIL import Image,ImageDraw,ImageFont
from collections import Counter
lab=sys.argv[1]; out=sys.argv[2]; NMAX=int(sys.argv[3]) if len(sys.argv)>3 else 10**9
PF='/mnt/project-files/'; D='/mnt/user-data/uploads/종심작업/뉴분석/'
if lab=='solo1':
    m=pd.read_excel(D+'solo1_music_score_bar_map.xlsx'); st=m['solo1 시작(초)'].astype(float).values; s2=m['solo1 둘째 박(초)'].astype(float).values
    END=144.30; vid=PF+'solo1_1080 2.mp4'; W,H=1878,1080; X0=499; N=4436; note='마디 정렬: solo1 영상 소리 기준'
else:
    d=pd.read_csv('/tmp/au/direct_bars.csv'); m=pd.read_excel(D+'solo2_music_score_bar_map.xlsx')
    st=d['solo2 시작(직접 DTW)'].values.copy(); st[:2]=d['solo2 시작(LSO 경유)'].values[:2]
    s2=np.load('/tmp/au/solo2_second_direct.npy'); s2[:2]=m['solo2 둘째 박(초)'].astype(float).values[:2]
    END=st[49]+(108.00-d['solo2 시작(LSO 경유)'].values[49]); vid=PF+'solo2.mp4'; W,H=1920,1080; X0=520; N=3237; note='마디 정렬: solo1 영상 소리에 직접 DTW'
CX=520; bar_t=list(st)+[END]
P={'283':(283,[(1,7,90,1030,[760,841,909,999,1066,1161,1245,1344])]),
   '284':(284,[(8,14,50,505,[640,731,829,924,1030,1137,1245,1343]),(15,20,550,1045,[620,744,855,970,1081,1216,1343])]),
   '285':(285,[(21,27,40,505,[630,767,882,966,1057,1150,1247,1349]),(28,34,530,1040,[630,758,869,972,1068,1155,1249,1347])]),
   '286':(286,[(35,38,45,395,[620,806,979,1160,1339]),(39,42,430,1040,[620,806,979,1160,1339])]),
   '287':(287,[(43,50,30,1030,[560,701,793,877,961,1053,1143,1225,1309])])}
FT='/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'
fB=ImageFont.truetype(FT,40); fM=ImageFont.truetype(FT,30); fS=ImageFont.truetype(FT,24); fL=ImageFont.truetype(FT,44)
base={}
for pg,(n,_) in P.items():
    im=Image.open(f'{PF}music-score-sync/score_page_{n}.png').convert('RGB').crop((CX,0,CX+880,1080))
    c=Image.new('RGB',(W,H),(250,248,242)); c.paste(im,(X0,0)); base[pg]=c
def where(mm):
    for pg,(n,ss) in P.items():
        for a,b,y0,y1,xs in ss:
            if a<=mm<=b: return pg,y0,y1,xs[mm-a],xs[mm-a+1]
def sect(mm): return 'A  Moderato assai (p)' if mm<=34 else 'B  Molto più mosso (p)' if mm<=42 else 'C  Molto più mosso (ff)'
fps=30000/1001
LM=json.load(open(f'/mnt/user-data/uploads/PycharmProjects/dana_new/data/score_imslp/{lab}_zoom_lm.json'))
LS=[(11,13),(13,15),(11,23),(23,25),(25,27),(27,29),(29,31),(27,31),(15,17),(15,19),(15,21)]
RS=[(a+1,b+1) for a,b in LS]; CS=[(11,12),(23,24)]
LB=pd.read_csv(f'{PF}music-score-sync/{lab}_per_frame_movement_candidates.csv').label.tolist()
SK={'관찰 중','자세 미검출','유사 예제 없음'}
SM=[]
for ii in range(len(LB)):
    j=ii+7; win=[x for x in LB[max(0,j-7):j+8] if x not in SK]
    SM.append(Counter(win).most_common(1)[0][0] if win else '')
# bar-most-common with 0.25 s window-lag correction, using the new bar times
BMc={}
for i,l in enumerate(LB):
    if l in SK: continue
    t=i/fps-0.25
    if bar_t[0]<=t<bar_t[50]:
        BMc.setdefault(int(np.searchsorted(bar_t,t,side='right')),Counter())[l]+=1
BM={k:v.most_common(1)[0][0] for k,v in BMc.items()}
pd.DataFrame({'마디':range(1,51),'시작(초)':np.round(st,3),'끝(초)':np.round(bar_t[1:],3),'마디 길이(초)':np.round(np.diff(bar_t),3),'동작 후보(최다)':[BM.get(k,'-') for k in range(1,51)]}).to_csv(out.replace('.mp4','_bar_table.csv'),index=False,encoding='utf-8-sig')
dec=subprocess.Popen(['ffmpeg','-v','error','-i',vid,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{2*H}','-r','30000/1001','-i','-','-i',vid,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-b:v','1150k','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',out]
p=subprocess.Popen(enc,stdin=subprocess.PIPE); fsz=W*H*3
for i in range(min(N,NMAX)):
    raw=dec.stdout.read(fsz)
    if len(raw)<fsz: break
    t=i/fps
    if t<bar_t[0]: mm=None
    elif t>=bar_t[50]: mm=51
    else: mm=int(np.searchsorted(bar_t,t,side='right'))
    pg='283' if mm is None else '287' if mm==51 else where(mm)[0]
    im=base[pg].copy(); d=ImageDraw.Draw(im,'RGBA')
    if mm and mm<=50:
        _,y0,y1,xa,xb=where(mm); fr=(t-bar_t[mm-1])/(bar_t[mm]-bar_t[mm-1])
        d.rectangle([X0+xa-CX,y0,X0+xb-CX,y1],fill=(255,200,0,70),outline=(230,120,0,255),width=3)
        x=X0+xa-CX+fr*(xb-xa); d.line([x,y0,x,y1],fill=(220,30,30,255),width=4)
        half=1 if t>=s2[mm-1] else 0
        cnt=f'{(mm-1)//4+1}-{((mm-1)%4)*2+1+half}'
        lines=[(f'{mm}마디 / 50',fB),(sect(mm),fM),(f'총보 {pg}쪽',fM),(f'음악 8카운트  {cnt}',fB)]
    elif mm==51: lines=[('끝 (페르마타)',fB),('C  Molto più mosso (ff)',fM),('총보 287쪽',fM)]
    else: lines=[('음악 시작 전',fB),(f'1마디 = {bar_t[0]:.2f}초',fM)]
    d.text((40,20),'№13-II Moderato assai',font=fM,fill=(40,40,40)); d.text((40,58),'(2막 오데트 솔로, 6/8)',font=fS,fill=(90,90,90)); y=140
    for s,f in lines: d.text((40,y),s,font=f,fill=(20,20,20)); y+=f.size+26
    if mm and mm<=50: d.text((40,H-200),'이 마디 최다 후보:',font=fS,fill=(90,90,90)); d.text((40,H-168),str(BM.get(mm,'-')),font=fM,fill=(20,20,20))
    d.text((40,H-110),f'{lab} {int(t//60)}:{t%60:05.2f}',font=fM,fill=(60,60,60))
    d.text((40,H-65),'1마디=2카운트, 4마디=1에이트',font=fS,fill=(110,110,110))
    d.text((X0+900,H-95),note,font=fS,fill=(110,110,110))
    d.text((X0+900,H-65),'악보: Tchaikovsky Op.20 총보 (B.B. 59판)',font=fS,fill=(110,110,110))
    top=Image.frombytes('RGB',(W,H),raw); dt=ImageDraw.Draw(top)
    lm=LM.get(str(i)) or []
    if lm:
        PP=[(x*W,y*H,v) for x,y,v in lm]
        def seg(a,b,col):
            if PP[a][2]>0.3 and PP[b][2]>0.3: dt.line([PP[a][:2],PP[b][:2]],fill=col,width=5)
        for a,b in CS: seg(a,b,(255,255,255))
        for a,b in LS: seg(a,b,(255,140,0))
        for a,b in RS: seg(a,b,(0,200,255))
        for k in [0]+list(range(11,33)):
            x,yv,v=PP[k]
            if v>0.3: dt.ellipse([x-6,yv-6,x+6,yv+6],fill=(255,60,60),outline=(255,255,255))
    else: dt.text((20,H-50),'관절점 없음 (분석 제외 프레임)',font=fS,fill=(255,255,0))
    mv=SM[i] if i<len(SM) else ''
    txt='동작 후보: '+(mv if mv else '-')
    tw=dt.textlength(txt,font=fL); dt.rectangle([20,20,40+tw,90],fill=(0,0,0)); dt.text((30,28),txt,font=fL,fill=(255,230,80))
    frm=Image.new('RGB',(W,2*H)); frm.paste(top,(0,0)); frm.paste(im,(0,H)); p.stdin.write(frm.tobytes())
p.stdin.close(); p.wait(); dec.kill(); print('done',p.returncode)
