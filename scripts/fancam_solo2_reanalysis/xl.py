import pandas as pd,numpy as np
from openpyxl import load_workbook
from openpyxl.styles import Font,Alignment,PatternFill
stat,bt,s1,s2,sf=pd.read_pickle('/tmp/re/bars.pkl'); T,summ,lab,S1,S2,SF=pd.read_pickle('/tmp/re/seg.pkl')
bf=pd.read_csv('/tmp/re/fancam_bars.csv')
r=lambda k:stat.loc[k]
summary=pd.DataFrame([
 ['분석 대상','매튜 본 「백조의 호수」 2막 백조 솔로, 리처드 윈저, 2011 새들러스 웰스 실황(공식 영상)','같은 안무, 맥스 웨스트웰, 2019-04-20 뉴 윔블던 극장 관객 직캠(유튜브 J10I_w7u01I 20:04~)'],
 ['화면','방송용 카메라, 무용수 크게 잡힘, 컷 전환 있음','객석 고정 위치 손떨림 촬영, 무대 전체, 무용수 몸통 중앙값 약 66px(1080p), 움직임 흐림 큼'],
 ['관절점 프레임',int(r('관절점 프레임 수')['기존 solo2(윈저 2011, zoom4)']),int(r('관절점 프레임 수')['직캠 solo2(웨스트웰 2019)'])],
 ['유효 마디(프레임쌍 10개 이상, solo1과 짝)',int(r('유효 마디 수')['기존 solo2(윈저 2011, zoom4)']),int(r('유효 마디 수')['직캠 solo2(웨스트웰 2019)'])],
 ['결측 마디','1, 21, 35~37, 42~45, 47~48 (11개)','없음'],
 ['solo2 상지 M±SD(×100)',f"{r('solo2 상지 평균(×100)').iloc[0]:.2f}±{r('solo2 상지 SD(×100)').iloc[0]:.2f}",f"{r('solo2 상지 평균(×100)').iloc[1]:.2f}±{r('solo2 상지 SD(×100)').iloc[1]:.2f}"],
 ['solo2 하지 M±SD(×100)',f"{r('solo2 하지 평균(×100)').iloc[0]:.2f}±{r('solo2 하지 SD(×100)').iloc[0]:.2f}",f"{r('solo2 하지 평균(×100)').iloc[1]:.2f}±{r('solo2 하지 SD(×100)').iloc[1]:.2f}"],
 ['상지>하지 (마디 수, 대응 t)',f"{int(r('solo2 상지>하지 마디 수').iloc[0])}/{int(r('유효 마디 수').iloc[0])}, t({int(r('df').iloc[0])})={r('solo2 상지 vs 하지 t').iloc[0]:.2f}, p={r('solo2 상지 vs 하지 p').iloc[0]:.3g}",f"{int(r('solo2 상지>하지 마디 수').iloc[1])}/{int(r('유효 마디 수').iloc[1])}, t({int(r('df').iloc[1])})={r('solo2 상지 vs 하지 t').iloc[1]:.2f}, p={r('solo2 상지 vs 하지 p').iloc[1]:.3g}"],
 ['같은 마디 solo2/solo1 상지',f"{r('상지 비율 solo2/solo1').iloc[0]:.2f}배, t={r('상지 t(solo1-solo2)').iloc[0]:.2f}",f"{r('상지 비율 solo2/solo1').iloc[1]:.2f}배, t={r('상지 t(solo1-solo2)').iloc[1]:.2f}"],
 ['같은 마디 solo2/solo1 하지',f"{r('하지 비율 solo2/solo1').iloc[0]:.2f}배, t={r('하지 t(solo1-solo2)').iloc[0]:.2f}",f"{r('하지 비율 solo2/solo1').iloc[1]:.2f}배, t={r('하지 t(solo1-solo2)').iloc[1]:.2f}"],
 ['solo1과 마디 상관(상지/하지)',f"r={r('상지 마디 상관 r').iloc[0]:.2f}(p={r('상지 상관 p').iloc[0]:.2f}) / r={r('하지 마디 상관 r').iloc[0]:.2f}(p={r('하지 상관 p').iloc[0]:.2f})",f"r={r('상지 마디 상관 r').iloc[1]:.2f}(p={r('상지 상관 p').iloc[1]:.3f}) / r={r('하지 마디 상관 r').iloc[1]:.2f}(p={r('하지 상관 p').iloc[1]:.3f})"],
 ['동작 세그먼트(음악 안)',f"{summ.loc['음악 안 세그먼트','기존 solo2(윈저)']:.0f}개, 판정 {summ.loc['판정','기존 solo2(윈저)']:.0f}, 보류 {summ.loc['보류 비율','기존 solo2(윈저)']:.1%}",f"{summ.loc['음악 안 세그먼트','직캠 solo2(웨스트웰)']:.0f}개, 판정 {summ.loc['판정','직캠 solo2(웨스트웰)']:.0f}, 보류 {summ.loc['보류 비율','직캠 solo2(웨스트웰)']:.1%}"],
 ['윈저와 직캠의 마디 프로필 상관','-','두 영상 모두 있는 39마디: 상지 r=.36(p=.023), 하지 r=.36(p=.026)'],
],columns=['항목','기존 solo2 (윈저 2011)','직캠 solo2 (웨스트웰 2019)'])
meth=pd.DataFrame({'방법과 주의':[
 '목적: 기존 solo2 결측 마디를 줄이려고 같은 안무의 다른 공연(관객 직캠)으로 같은 파이프라인을 다시 돌림. 논문 hwpx는 바꾸지 않음.',
 '음악 마디: 직캠 소리와 solo2 영상 소리를 크로마+온셋 DTW로 맞추고(solo2 82.5초 쉼에서 두 구간), 기존 solo2 마디 시각(마디단위 지표 xlsx)을 직캠 시각으로 옮김. solo2 0~12초에 해당하는 1~6마디는 DTW 경로의 직선 맞춤(기울기 0.984, r=.998)으로 보정.',
 '관절점: YOLO11m-pose로 사람 추적 → 95초까지는 추적 id로 백조 선택, 그 뒤(왕자와 함께 움직이는 구간)는 몸통 색(맨살)과 위치 연속성으로 선택 → 백조 상자 주변을 잘라 MediaPipe Pose heavy 33관절. 다른 사람과 상자가 10% 넘게 겹친 프레임은 제외(기존처럼 겹친 프레임 삭제).',
 '마디 지표: rescue_solo2_strict.py와 같은 식(연속 프레임쌍, 좌우 뒤바뀜 보정, 상지 11~16·하지 23~28 평균 이동거리/프레임 간격/몸통 길이, 뒤 프레임 시각으로 마디 배정, 프레임쌍 10개 이상 마디만). 이 코드로 기존 zoom4 수치(39마디, 33.74, 27.04, t=5.46)를 그대로 재현함.',
 '동작 세그먼트: annchor_studio/index.html의 movementCycles를 그대로 떼어 node로 실행(웹앱 기본값 1.1/0.65/0.15/0.20/0.20/0.60/0.40). 동작 후보는 reference.npz 최근접(labels.py 규칙). 세 영상 모두 같은 json→세그먼트 방식이라 서로 비교 가능. 뉴분석 세그먼트 csv(웹앱에서 영상 직접 분석, solo1 155개)와는 입력이 달라 개수가 다름.',
 '주의 1 (화질): 직캠은 무용수가 작고(몸통 약 66px) 흐림·손떨림이 커서 관절점 떨림이 이동량에 더해짐. solo2 평균이 기존보다 커지고 SD도 거의 두 배. 상지·하지 차이(t)가 작아진 것도 떨림이 둘 다에 더해진 영향일 수 있음.',
 '주의 2 (카메라): 직캠은 패닝·줌이 잦고 보정하지 않음(기존 분석도 카메라 이동 보정 없음).',
 '주의 3 (백조 구분): 107~118초(39~46마디)는 왕자와 엇갈려 일부 프레임에서 왕자가 잡혔을 수 있음. 42~48마디 이동량이 크게 튀는 것은 이 영향일 가능성. 이 구간을 뺀 결과도 "마디 통계 비교" 시트 셋째 열에 넣음.',
 '주의 4 (대상): 직캠으로 바꾸면 분석 대상 공연·무용수·연도·출처(공식 영상 → 관객 촬영 유튜브)가 바뀜. 저작권·출처 표기와 연구 대상 선정 기준 서술을 새로 써야 함.']})
f='/tmp/re/out/solo2_fancam_reanalysis_comparison.xlsx'
with pd.ExcelWriter(f) as w:
    summary.to_excel(w,sheet_name='요약 비교',index=False)
    stat.reset_index().rename(columns={'index':'지표'}).to_excel(w,sheet_name='마디 통계 비교',index=False)
    bt.to_excel(w,sheet_name='마디별',index=False)
    summ.reset_index().rename(columns={'index':'항목'}).to_excel(w,sheet_name='세그먼트 요약',index=False)
    T.to_excel(w,sheet_name='세그먼트 통계(solo1 대비)',index=False)
    lab.reset_index().to_excel(w,sheet_name='판정 세그먼트 동작 분포',index=False)
    bf.to_excel(w,sheet_name='직캠 마디 대응표',index=False)
    meth.to_excel(w,sheet_name='방법·주의',index=False)
wb=load_workbook(f)
for ws in wb:
    for c in ws[1]: c.font=Font(bold=True,color='FFFFFF'); c.fill=PatternFill('solid',fgColor='305496'); c.alignment=Alignment(wrap_text=True,vertical='center')
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=15
    for row in ws.iter_rows(min_row=2):
        for c in row:
            if isinstance(c.value,float): c.number_format='0.000'
ws=wb['요약 비교']; ws.column_dimensions['A'].width=34; ws.column_dimensions['B'].width=48; ws.column_dimensions['C'].width=62
ws=wb['방법·주의']; ws.column_dimensions['A'].width=150
for r_ in ws.iter_rows(min_row=2): r_[0].alignment=Alignment(wrap_text=True,vertical='top')
wb['마디 통계 비교'].column_dimensions['A'].width=26
wb.save(f); print('ok')
