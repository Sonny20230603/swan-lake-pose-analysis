import pandas as pd,numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.drawing.image import Image as XImg
res,CMP,S,M=pd.read_pickle('res.pkl')
wb=Workbook(); hf=Font(bold=True,color='FFFFFF'); fill=PatternFill('solid',fgColor='305496')
def sheet(name,df,widths=None,first=False):
    ws=wb.active if first else wb.create_sheet(name); ws.title=name
    ws.append(list(df.columns))
    for r in df.itertuples(index=False): ws.append([None if (isinstance(v,float) and np.isnan(v)) else (round(v,4) if isinstance(v,float) else v) for v in r])
    for c in ws[1]: c.font=hf; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical='center')
    for i,w in enumerate(widths or [12]*len(df.columns)): ws.column_dimensions[ws.cell(1,i+1).column_letter].width=w
    ws.freeze_panes='B2'; return ws
wf=['워크플로 (원본 영상 → 악보 싱크 → 관절점 → 마디 단위 지표 → 동작 후보)',
'1. 원본 영상(solo1_1080.mp4, solo2.mp4)에서 음원을 뽑는다.',
'2. 음원을 전막 총보 영상(유튜브 Qlz8GXj6sn4, 2막 클립)의 음원과 크로마 DTW로 정렬해, 두 솔로 모두 2막 №13-II Moderato assai(6/8, 50마디)임을 확인하고 마디 시각을 얻는다. (solo1/solo2_음악_악보_마디대응표.xlsx)',
'3. MediaPipe 관절 좌표는 논문 수치와 같은 json_coords_zoom을 그대로 쓴다(몸통 30px 이상 또는 확대 재검출 성공 프레임, 좌우 뒤바뀜 보정). 기존 10초 구간 결과를 이 방식으로 소수점까지 재현해 확인함.',
'4. 프레임마다 마디 번호를 붙여 상지·하지 이동량(관절 6개 평균 이동거리 ÷ 프레임 간격 ÷ 몸통 길이)을 마디별, 4마디(=음악 8카운트 1에이트)별로 평균한다.',
'5. 동작 후보: annchor_studio(analysis.py)와 같은 방식으로 관절 12개를 엉덩이 중심·몸통 길이로 정규화하고 15프레임 창 descriptor를 AnnChor 공식 예제 11개(reference.npz)와 최근접 비교(거리 0.34 미만만 라벨). 창 지연 0.25초 보정 후 마디마다 가장 많이 나온 후보를 적음.',
'6. 같은 마디끼리 solo1과 solo2를 짝지어 비교(두 영상 모두 마디 안 프레임쌍 10개 이상인 마디만).',
'',
'주의',
'- 동작 후보는 예제 11개 중 가장 비슷한 것일 뿐 실제 동작 판정이 아님. 오데트 솔로에 없는 동작(Échappés, Tour en l’air 등)이 많이 나오는 것도 이 한계 때문이므로, 논문에는 "참고용 후보"로만 쓰고 실제 동작명은 영상을 보고 확인해야 함.',
'- solo2는 화면 밖·군무와 섞인 프레임이 많아 관절점이 있는 프레임이 71%(solo1 93%)이고, 1마디와 2마디 앞부분은 영상에 없음. 35~37마디, 42~45마디, 47~48마디 등은 solo2 데이터가 부족해 비교에서 빠짐.',
'- 마디 경계 오차 약 ±0.3초. 4마디 묶음은 1마디부터 센 것(선율은 3마디에서 시작).',
'- 결과 그림: fig_bar_compare.png (같은 폴더)']
ws=wb.active; ws.title='워크플로·방법'
for t in wf: ws.append([t])
ws.column_dimensions['A'].width=140; ws['A1'].font=Font(bold=True,size=13)
for r in ws.iter_rows(): r[0].alignment=Alignment(wrap_text=True)
cols={'bar':'마디','group':'에이트(4마디)','start':'시작(초)','end':'끝(초)','dur':'마디 길이(초)','frames_in_video':'영상 프레임','pairs':'프레임쌍','coverage':'관절 데이터 비율','upper':'상지 이동량','lower':'하지 이동량','total':'전체(평균)','motion':'동작 후보(최다)','motion_share':'후보 비율','motion2':'둘째 후보'}
sec=lambda m:'A' if m<=34 else 'B' if m<=42 else 'C'
side=pd.DataFrame({'마디':M.bar,'구간':M.bar.map(sec),
 'solo1 시작(초)':M.start_1,'solo2 시작(초)':M.start_2.where(M.start_2>=0),
 'solo1 상지':M.upper_1.where(M.pairs_1>=10),'solo2 상지':M.upper_2.where(M.pairs_2>=10),
 'solo1 하지':M.lower_1.where(M.pairs_1>=10),'solo2 하지':M.lower_2.where(M.pairs_2>=10),
 'solo2/solo1 전체':(M.total_2/M.total_1).where((M.pairs_1>=10)&(M.pairs_2>=10)),
 'solo1 동작 후보':M.motion_1,'solo2 동작 후보':M.motion_2,'solo1 데이터 비율':M.coverage_1,'solo2 데이터 비율':M.coverage_2})
sheet('같은 마디 비교',side,[6,6,11,11,10,10,10,10,12,20,20,10,10])
G1,G2=res['solo1'][1],res['solo2'][1]
G=G1.merge(G2,on=['group','bars'],how='left',suffixes=('_1','_2'))
G=pd.DataFrame({'에이트(4마디)':G.group,'마디':G.bars,'solo1 시간(초)':G.apply(lambda r:f'{r.start_1:.1f}~{r.end_1:.1f}',axis=1),'solo2 시간(초)':G.apply(lambda r:'' if pd.isna(r.start_2) else f'{max(r.start_2,0):.1f}~{r.end_2:.1f}',axis=1),
 'solo1 상지':G.upper_1,'solo2 상지':G.upper_2,'solo1 하지':G.lower_1,'solo2 하지':G.lower_2,'solo1 프레임쌍':G.pairs_1,'solo2 프레임쌍':G.pairs_2,'solo1 동작 후보(프레임 수)':G.motions_1,'solo2 동작 후보(프레임 수)':G.motions_2})
sheet('4마디(8카운트) 비교',G,[10,8,13,13,10,10,10,10,10,10,45,45])
sheet('통계(마디 짝비교)',CMP.round(6),[8,10,10,10,14,9,12,8,12,12,8,10])
Sx=S.reset_index().rename(columns={'sec':'구간','upper_1':'solo1 상지','lower_1':'solo1 하지','upper_2':'solo2 상지','lower_2':'solo2 하지'})
sheet('구간별 평균',Sx,[12,12,12,12,12])
for lab in ['solo1','solo2']:
    B=res[lab][0].copy(); B['start']=B.start.round(2); B=B.rename(columns=cols)
    sheet(f'{lab} 마디별',B,[6,8,9,9,9,9,8,10,10,10,10,20,9,20])
w=wb.create_sheet('그림'); w.add_image(XImg('fig_bar_compare.png'),'A1')
wb.save('/mnt/project-files/music-score-sync/solo1_solo2_per_bar_metrics_movement_candidates.xlsx'); print('ok')
