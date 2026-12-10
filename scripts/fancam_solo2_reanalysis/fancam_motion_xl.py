import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font,Alignment,PatternFill
T=pd.read_csv('out/bars.csv')
T['백조 구분 주의']=T['마디'].apply(lambda m:'왕자와 엇갈림, 일부 프레임 왕자로 잡혔을 수 있음(캡처 확인)' if 39<=m<=46 else '')
cols=['마디','solo2 결측','직캠 시작(초)','직캠 끝(초)','solo2 동작 후보(최다, 측정)','직캠 추정 동작(최다)','2순위','최다 비율','직캠 백조 관절 검출률','다른 사람과 겹친 프레임 비율','백조 구분 주의','출처']
T=T[cols].rename(columns={'직캠 추정 동작(최다)':'직캠 추정 동작(최다, 다른 공연)','2순위':'직캠 2순위','solo2 동작 후보(최다, 측정)':'solo2 동작 후보(최다)'})
miss=T[T['solo2 결측']=='결측']
note=pd.DataFrame({'항목':['자료','성격','쓰면 안 되는 것','마디 맞추기','백조 고르기','동작 후보 방식','신뢰도 점검','캡처'],
 '내용':['관객 직캠 youtu.be/J10I_w7u01I 20:04~ (2019-04-20 뉴 윔블던 극장, 백조 맥스 웨스트웰, 왕자 리엄 모어). 논문 solo2는 2011 새들러스 웰스, 리처드 윈저.',
 '다른 공연·다른 무용수의 같은 안무에서 가져온 "추정 동작". 윈저를 측정한 값이 아님.',
 '속도·이동거리·관절 각도 같은 수치는 채우지 않음. 논문 통계에 넣지 않음.',
 'solo2 영상 소리와 직캠 소리를 크로마+온셋 DTW로 맞춤(solo2 82.5초 쉼 기준 두 구간). 마디 길이 비율 대부분 0.9~1.1.',
 'YOLO11m-pose 추적 → 95초까지는 추적 id로, 그 뒤는 몸통 색(맨살)과 위치 연속성으로 백조 선택 → 백조 주변을 잘라 MediaPipe heavy 33관절.',
 'solo2와 같은 AnnChor 참조 예제(reference.npz) 최근접 비교, labels.py와 같은 규칙.',
 '두 영상 모두 동작 후보가 있는 38마디에서 직캠 1순위가 solo2 1순위와 같은 마디 11개(29%), 1·2순위 안 19개(50%). 자동 후보만으로는 약하니 캡처를 눈으로 보고 정하는 걸 권함.',
 '직캠_결측마디_*_캡처.jpg: 마디마다 6장, 빨간 상자=백조로 고른 사람, 노란 선=관절점.']})
f='out/fancam_missing_bars_estimated_movements.xlsx'
with pd.ExcelWriter(f) as w:
    miss.to_excel(w,sheet_name='결측마디_추정동작',index=False); T.to_excel(w,sheet_name='전체마디_대조',index=False); note.to_excel(w,sheet_name='설명',index=False)
wb=load_workbook(f)
for ws in wb:
    for c in ws[1]: c.font=Font(bold=True); c.fill=PatternFill('solid',fgColor='DDEBF7'); c.alignment=Alignment(wrap_text=True,vertical='center')
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=16
    if ws.title=='설명': ws.column_dimensions['B'].width=110
    ws.insert_rows(1); ws['A1']='※ 다른 공연(2019, 맥스 웨스트웰) 관객 직캠에서 가져온 추정 동작. 측정값 아님, 수치 없음.'; ws['A1'].font=Font(bold=True,color='C00000')
wb.save(f)
print(miss[['마디','직캠 추정 동작(최다, 다른 공연)','직캠 2순위','직캠 백조 관절 검출률']].to_string(index=False))
