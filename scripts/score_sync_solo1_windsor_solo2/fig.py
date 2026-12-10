import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/nanum/NanumGothic.ttf'); plt.rcParams['font.family']='NanumGothic'
res,CMP,S,M=pd.read_pickle('res.pkl')
B1,B2=res['solo1'][0],res['solo2'][0]
c1,c2='#257de0','#f47230'
fig,axs=plt.subplots(2,1,figsize=(12,7),sharex=True)
for ax,part,title in zip(axs,['upper','lower'],['상지 이동량 (몸통 길이 정규화, 프레임당)','하지 이동량 (몸통 길이 정규화, 프레임당)']):
    for a,b,col in [(1,34.999,'#f4f4f4'),(35,42.999,'#e9e9e9'),(43,50.999,'#dedede')]: ax.axvspan(a-.5,b+.5,color=col,lw=0)
    for B,col,name in [(B1,c1,'solo1 부르마이스터'),(B2,c2,'solo2 매튜 본')]:
        y=B[part].where(B.pairs>=10); ax.plot(B.bar,y,color=col,lw=2,marker='o',ms=4,label=name)
    ax.set_title(title,loc='left',fontsize=12,color='#191919'); ax.grid(axis='y',color='#e6e6e6',lw=.8); ax.set_axisbelow(True)
    for s in ['top','right']: ax.spines[s].set_visible(False)
    ax.spines['left'].set_color('#999'); ax.spines['bottom'].set_color('#999'); ax.tick_params(colors='#666')
    ax.set_ylim(0,None)
axs[0].legend(frameon=False,loc='lower right',bbox_to_anchor=(1,1.0),ncol=2)
yt=axs[0].get_ylim()[1]
for x,t in [(17.5,'A  Moderato assai (1~34마디)'),(39,'B  Molto più mosso'),(47,'C  ff 종결')]: axs[0].text(x,yt*0.97,t,ha='center',va='top',fontsize=10,color='#666')
axs[1].set_xlabel('마디 (2막 №13-II, 6/8)'); axs[1].set_xticks(range(1,51,4)); axs[1].set_xlim(0.5,50.5)
fig.text(0.01,0.005,'마디 안 프레임쌍 10개 미만은 빈칸. 마디 시각은 악보-음원 정렬(±0.3초).',fontsize=9,color='#666')
plt.tight_layout(rect=(0,0.02,1,1)); plt.savefig('fig_bar_compare.png',dpi=160)
