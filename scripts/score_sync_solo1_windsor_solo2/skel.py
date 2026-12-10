import sys,json,subprocess,numpy as np
from PIL import Image,ImageDraw
lab=sys.argv[1]
src={'solo1':'/home/user/mkvid.py','solo2':'/home/user/mkvid2.py'}[lab]
code=open(src).read()
pre,loop=code.split("p=subprocess.Popen(cmd,stdin=subprocess.PIPE)")
exec(pre)   # defines base, where, sect, fonts, W,H,N,fps, bar_t etc, cmd
vid={'solo1':'/mnt/project-files/solo1_1080 2.mp4','solo2':'/mnt/project-files/solo2.mp4'}[lab]
VW=W
LM=json.load(open(f'/mnt/user-data/uploads/PycharmProjects/dana_new/data/score_imslp/{lab}_zoom_lm.json'))
LS=[(11,13),(13,15),(11,23),(23,25),(25,27),(27,29),(29,31),(27,31),(15,17),(15,19),(15,21)]
RS=[(a+1 if a not in (0,) else a,b+1) for a,b in LS]
CS=[(11,12),(23,24)]
dec=subprocess.Popen(['ffmpeg','-v','error','-i',vid,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
out=f'/home/user/w/{lab}_skel.mp4'
enc=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{2*H}','-r','30000/1001','-i','-','-i',vid,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','29','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-shortest',out]
p=subprocess.Popen(enc,stdin=subprocess.PIPE)
fsz=W*H*3
loop=loop.replace("p.stdin.write(im.tobytes())","""raw=dec.stdout.read(fsz)
    if len(raw)<fsz: break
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
            x,y,v=PP[k]
            if v>0.3: dt.ellipse([x-6,y-6,x+6,y+6],fill=(255,60,60),outline=(255,255,255))
    else:
        dt.text((20,H-50),'관절점 없음 (분석 제외 프레임)',font=fS,fill=(255,255,0))
    fr=Image.new('RGB',(W,2*H)); fr.paste(top,(0,0)); fr.paste(im,(0,H))
    p.stdin.write(fr.tobytes())""")
loop=loop.replace("p.stdin.close(); p.wait(); print('done',p.returncode)","")
exec(loop)
p.stdin.close(); p.wait(); dec.kill(); print('done',p.returncode)
