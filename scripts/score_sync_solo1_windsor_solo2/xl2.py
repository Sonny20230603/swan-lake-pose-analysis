import json,numpy as np,math
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
o=np.array(json.load(open('beatmap2.json')))
CLIP0=2996.0
pages=[(1,7,'283','1단'),(8,14,'284','위 단'),(15,20,'284','아래 단'),(21,27,'285','위 단'),(28,34,'285','아래 단'),(35,38,'286','위 단'),(39,42,'286','아래 단'),(43,50,'287','')]
def page(m):
    for a,b,p,s in pages:
        if a<=m<=b: return p,s
def sect(m):
    if m<=34: return 'A  Moderato assai (p) 주제·반복'
    if m<=42: return 'B  Molto più mosso (p)'
    return 'C  Molto più mosso (ff) 종결'
def hms(t): h=int(t//3600); m=int(t%3600//60); s=t%60; return f'{h}:{m:02d}:{s:05.2f}'
def ms(t): return f'{int(t//60)}:{t%60:05.2f}'
def overlay(t):
    i=int(t*29.97//16) if t>=0 else -1
    if i<0: return '-'
    return f'{i//8+1}-{i%8+1}'
END=108.0
wb=Workbook(); ws=wb.active; ws.title='마디 대응표'
hdr=['마디','음악 구간','악보 쪽(BB판)','악보 단','악보영상 클립 시간(초)','전막 악보영상 시간','solo2 시작(초)','solo2 시작(분:초)','solo2 둘째 박(초)','마디 길이(초)','음악 8카운트 (4마디=1에이트)','기존 8카운트 오버레이 표시(solo2_8count_anal)','10초 구간 번호']
ws.append(hdr)
rows=[]
for m in range(1,51):
    lt,st=o[2*(m-1)]; st2=o[2*(m-1)+1][1]
    nxt=o[2*m][1] if m<50 else END
    eight=(m-1)//4+1; cnt=((m-1)%4)*2+1
    r=[m,sect(m),*page(m),round(lt,2),hms(lt+CLIP0),round(st,2),ms(st) if st>=0 else '영상 시작 전',round(st2,2),round(nxt-st,2),f'{eight}-{cnt}, {eight}-{cnt+1}',overlay(st),int(st//10)+1 if st>=0 else '-']
    ws.append(r); rows.append((m,st,nxt))
hf=Font(bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='305496')
for c in ws[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical='center')
cols={'A':'B5D3F0','B':'F8CBAD','C':'C6E0B4'}
for row in ws.iter_rows(min_row=2):
    row[1].fill=PatternFill('solid',fgColor=cols[row[1].value[0]])
    if (row[0].value-1)%4==0:
        for c in row: c.font=Font(bold=True)
for i,w in enumerate([6,30,12,8,14,16,12,12,13,10,20,16,10]): ws.column_dimensions[chr(65+i)].width=w
ws.freeze_panes='B2'
# sheet2 10s boundaries
w2=wb.create_sheet('10초 경계와 음악')
w2.append(['10초 구간 경계(초)','들어 있는 마디','마디 안 위치(0=마디 시작)','가장 가까운 4마디 묶음 시작','그 시작과 차이(초)','가장 가까운 구간(A/B/C) 경계와 차이(초)'])
starts=[st for m,st,n in rows]
phr=[(m,st) for m,st,n in rows if (m-1)%4==0]
secb=[(1,starts[0]),(35,starts[34]),(43,starts[42])]
for b in range(10,150,10):
    if b>END: break
    k=[m for m,st,n in rows if st<=b<n]
    if k: m=k[0]; st,n=rows[m-1][1],rows[m-1][2]; pos=round((b-st)/(n-st),2)
    else: m='(음악 전)'; pos=''
    pm,pt=min(phr,key=lambda x:abs(x[1]-b)); sm,stt=min(secb,key=lambda x:abs(x[1]-b))
    w2.append([b,m,pos,f'{pm}마디 ({pt:.2f}초)',round(b-pt,2),f'{sm}마디 ({stt:.2f}초): {b-stt:+.2f}'])
for c in w2[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True)
for i,w in enumerate([14,12,18,22,14,28]): w2.column_dimensions[chr(65+i)].width=w
# sheet3 sections
w3=wb.create_sheet('구간 요약')
w3.append(['음악 구간','마디','악보 쪽','solo2 시간(초)','길이(초)','평균 마디 길이(초)','악보영상(LSO) 길이(초)','solo2/LSO 속도비'])
for name,a,b,p in [('A  Moderato assai (p)',1,34,'283~285'),('B  Molto più mosso (p)',35,42,'286'),('C  Molto più mosso (ff)',43,50,'287')]:
    s=rows[a-1][1]; e=rows[b-1][2]; ls=o[2*(a-1)][0]; le=o[2*b][0] if b<50 else 909.6
    w3.append([name,f'{a}~{b}',p,f'{s:.2f} ~ {e:.2f}',round(e-s,2),round((e-s)/(b-a+1),2),round(le-ls,2),round((e-s)/(le-ls),2)])
for c in w3[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True)
for i,w in enumerate([26,10,10,18,10,14,16,14]): w3.column_dimensions[chr(65+i)].width=w
# sheet4 method
w4=wb.create_sheet('방법과 주의')
notes=['곡: solo1과 같은 곡. 차이콥스키 「백조의 호수」 Op.20, 2막 №13 백조들의 춤 II. Moderato assai(오데트 솔로), 6/8박자, E장조, 50마디, 총보(B.B. 59판) 283~287쪽.',
'악보 영상: 유튜브 Qlz8GXj6sn4 (런던 심포니) 토니가 자른 클립 swan_lake_score_clip_2996_4910. 이 곡은 클립 811.7~909.6초.',
'solo2 음원: solo2.mp4 (29.97fps, 108초). 영상은 2마디 중간(선율이 들어오기 직전)에서 시작하므로 1마디와 2마디 앞부분은 영상에 없음. 1~2마디 시작 시각은 음수(영상 시작 전)로 표시.',
'정렬: solo2 음원 전체를 2막 클립 전체와 크로마 부분 DTW로 비교 → 클립 816~909초와 일치(비용 0.026, 다른 곳 중앙값 0.153). op.20a 모음곡 영상에는 없음(0.130). 마디 시각은 solo1과 같은 LSO 박 추적(100박=50마디)을 DTW 경로로 옮김. 앞부분(0~12초)은 일정 속도 맞춤(LSO보다 1.30배 느림, 유사도 0.94)으로 보정.',
'검증: 35마디 앞 쉼(solo2 약 82초)과 35마디 82.9초, ff(약 95.8초)와 43마디 95.5초가 맞음. 마디 경계 오차 약 ±0.3초.',
'음악 8카운트: 1마디=2카운트, 1마디부터 4마디=1에이트(solo1과 같은 기준이라 두 영상을 같은 번호로 비교 가능).',
'기존 8카운트 오버레이(solo2_8count_anal.mp4)는 add_8count_overlay.py가 BPM 112로 영상 첫 프레임부터 16프레임마다 세는 고정 격자로, 마디와 맞춰져 있지 않음.',
'10초 구간: 원본 영상 0초 기준으로 가정. 10초 경계는 마디·4마디 묶음 경계와 맞지 않음(시트 "10초 경계와 음악").',
'악보 쪽 이미지: solo1_악보 폴더 score_page_283~287.png (solo1과 같음).']
for n in notes: w4.append([n])
w4.column_dimensions['A'].width=130
for r in w4.iter_rows():
    r[0].alignment=Alignment(wrap_text=True,vertical='top')
import os
os.makedirs('/mnt/project-files/music-score-sync',exist_ok=True)
wb.save('/mnt/project-files/music-score-sync/solo2_music_score_bar_map.xlsx')
print('ok')
