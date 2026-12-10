import json,subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont
o=np.array(json.load(open('/home/user/w/beatmap.json'))); st=o[:,1]  # 100 beats
END=144.3
bar_t=list(st[::2])+[END]   # 51 boundaries
W,H=1878,1080; X0=499; CX=520
P={'283':('p815.png',[(1,7,90,1030,[760,841,909,999,1066,1161,1245,1344])]),
   '284':('p840.png',[(8,14,50,505,[640,731,829,924,1030,1137,1245,1343]),(15,20,550,1045,[620,744,855,970,1081,1216,1343])]),
   '285':('p870.png',[(21,27,40,505,[630,767,882,966,1057,1150,1247,1349]),(28,34,530,1040,[630,758,869,972,1068,1155,1249,1347])]),
   '286':('p890.png',[(35,38,45,395,[620,806,979,1160,1339]),(39,42,430,1040,[620,806,979,1160,1339])]),
   '287':('p905.png',[(43,50,30,1030,[560,701,793,877,961,1053,1143,1225,1309])])}
fB=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothicBold.ttf',40)
fM=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothic.ttf',30)
fS=ImageFont.truetype('/usr/share/fonts/truetype/nanum/NanumGothic.ttf',24)
base={}
for pg,(fn,_) in P.items():
    im=Image.open('/home/user/w/'+fn).convert('RGB').crop((CX,0,CX+880,1080))
    c=Image.new('RGB',(W,H),(250,248,242)); c.paste(im,(X0,0)); base[pg]=c
def where(m):
    for pg,(fn,ss) in P.items():
        for a,b,y0,y1,xs in ss:
            if a<=m<=b: return pg,y0,y1,xs[m-a],xs[m-a+1]
def sect(m):
    return ('A  Moderato assai (p)' if m<=34 else 'B  Molto più mosso (p)' if m<=42 else 'C  Molto più mosso (ff)')
fps=30000/1001; N=4436
cmd=['ffmpeg','-v','error','-y','-i','/mnt/project-files/solo1_1080 2.mp4','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30000/1001','-i','-',
 '-filter_complex','[0:v][1:v]vstack=inputs=2[v]','-map','[v]','-map','0:a','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest','/home/user/w/out.mp4']
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for i in range(N):
    t=i/fps
    if t<bar_t[0]: m=None
    elif t>=bar_t[50]: m=51
    else: m=int(np.searchsorted(bar_t,t,side='right'))
    if m is None: pg='283'
    elif m==51: pg='287'
    else: pg=where(m)[0]
    im=base[pg].copy(); d=ImageDraw.Draw(im,'RGBA')
    if m and m<=50:
        _,y0,y1,xa,xb=where(m)
        fr=(t-bar_t[m-1])/(bar_t[m]-bar_t[m-1])
        d.rectangle([X0+xa-CX,y0,X0+xb-CX,y1],fill=(255,200,0,70),outline=(230,120,0,255),width=3)
        x=X0+xa-CX+fr*(xb-xa); d.line([x,y0,x,y1],fill=(220,30,30,255),width=4)
        cnt=f'{(m-1)//4+1}-{((m-1)%4)*2+1+(1 if fr>=0.5 else 0)}'
        lines=[(f'{m}마디 / 50',fB),(sect(m),fM),(f'총보 {pg}쪽',fM),(f'음악 8카운트  {cnt}',fB)]
    elif m==51: lines=[('끝 (페르마타)',fB),('C  Molto più mosso (ff)',fM),('총보 287쪽',fM)]
    else: lines=[('음악 시작 전',fB),('1마디 = 12.23초',fM)]
    y=60
    d.text((40,20),'№13-II Moderato assai',font=fM,fill=(40,40,40))
    d.text((40,58),'(2막 오데트 솔로, 6/8)',font=fS,fill=(90,90,90)); y=140
    for s,f in lines: d.text((40,y),s,font=f,fill=(20,20,20)); y+=f.size+26
    d.text((40,H-110),f'solo1 {int(t//60)}:{t%60:05.2f}',font=fM,fill=(60,60,60))
    d.text((40,H-65),'1마디=2카운트, 4마디=1에이트',font=fS,fill=(110,110,110))
    d.text((X0+900,H-65),'악보: Tchaikovsky Op.20 총보 (B.B. 59판)',font=fS,fill=(110,110,110))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait(); print('done',p.returncode)
