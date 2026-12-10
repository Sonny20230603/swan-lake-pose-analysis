import pandas as pd,numpy as np,matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'); plt.rcParams.update({'font.family':'WenQuanYi Zen Hei','axes.unicode_minus':False})
stat,bt,s1,s2,sf=pd.read_pickle('/tmp/re/bars.pkl')
C={'solo1':'#257de0','w':'#f47230','f':'#00b894'}; x=bt['마디']
fig,axs=plt.subplots(2,1,figsize=(12,7),sharex=True)
for ax,k,nm in [(axs[0],'upper','상지'),(axs[1],'lower','하지')]:
    for m in bt.loc[bt['윈저 결측(쌍<10)']=='결측','마디']: ax.axvspan(m-.5,m+.5,color='#eeeeee',lw=0)
    for s,c,lb in [(s1,C['solo1'],'solo1 부르마이스터(자하로바)'),(s2,C['w'],'기존 solo2 매튜 본(윈저 2011)'),(sf,C['f'],'직캠 solo2 매튜 본(웨스트웰 2019)')]:
        y=np.where(s.n>=10,s[k]*100,np.nan); ax.plot(x,y,color=c,lw=2,marker='o',ms=4,label=lb)
    ax.set_ylabel(f'{nm} 이동량 (몸통길이/프레임 ×100)'); ax.grid(axis='y',color='#e5e5e5'); ax.spines[['top','right']].set_visible(False)
    ax.set_title(f'마디별 {nm} 평균 이동량',loc='left',fontsize=12)
axs[0].legend(frameon=False,ncol=3,loc='upper left',fontsize=9)
axs[1].set_xlabel('마디 (회색 칸 = 기존 solo2에서 관절점이 빠진 마디)'); axs[1].set_xticks(range(1,51,2))
plt.tight_layout(); plt.savefig('/tmp/re/out/per_bar_upper_lower_limb_motion_windsor_vs_fancam.png',dpi=150)
