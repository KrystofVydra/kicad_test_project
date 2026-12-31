"""Optional plot using Matplotlib. Reads the two archived charge profiles."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
def read(path):
    with open(path) as f:return list(csv.DictReader(f))
old=[r for r in read(here.parent/'round3/traces.csv') if r['case']=='typ' and r['VDD_V']=='3.6' and float(r['J0_V_or_0_for_J1'])==0]
new=read(here/'trace.csv')
navy='#18334c'
teal='#00786e'
amber='#ac542a'
fig,axs=plt.subplots(2,1,figsize=(10,8.5))
fig.subplots_adjust(left=.095,right=.95,top=.81,bottom=.18,hspace=.43)
fig.text(.065,.946,'REVIZE 05     /     VÝPOČET PRO J1     /     3,6 V',color=teal,fontsize=11)
fig.text(.065,.89,'Nabíjení zásobníku 410 µF',color=navy,fontsize=23)
fig.text(.065,.851,'Čas od sepnutí Q5 po 99 % ustáleného napětí. Logika 5 mA, LED a bzučák vypnuté.',color=navy,fontsize=11)
for ax,k,title in zip(axs,['TP3_V','J1_mA'],['Napětí TP3 (V)','Odběr z článku (mA)']):
    ax.set_title(title,loc='left',color=navy,pad=8,fontsize=12)
    ax.set_xlim(0,17)
    ax.set_xticks(range(0,17,2))
    ax.set_ylim((0,26) if k=='TP3_V' else (0,34))
    ax.grid(color='#e1e6e9')
    ax.tick_params(length=0,pad=7,colors=navy)
    ax.spines[:].set_visible(False)
    for data,c,label in [(old,amber,'Před'),(new,teal,'Po')]:
        t=[float(r['time_s']) for r in data]
        v=[float(r.get(k,r.get('source_mA'))) for r in data]
        ax.plot(t,v,color=c,lw=2.3,label=label)
        ax.scatter(t[-1],v[-1],s=28,c=c,zorder=3)
    if k=='J1_mA':
        ax.axhline(20,color=navy,ls='--',linewidth=1)
        ax.text(12.8,21,'Cíl při nabíjení 20 mA',color=navy,fontsize=10)
        ax.set_xlabel('Čas od sepnutí Q5 (s)',color=navy)
    else: ax.legend(loc='lower right',frameon=False,ncol=2)
fig.text(.065,.071,'Udržování po nabití klesá z 13,12 na 8,53 mA. Na jedno nabití vychází 55,3 µAh místo 35,8 µAh.',fontsize=11,color=navy)
fig.text(.065,.038,'Model bez nárazového proudu, startu napájení a přípravy K2. Odběr je průměrovaný za spínací periodu.',color=navy,fontsize=9)
fig.savefig(here/'prubehy.pdf')
fig.savefig(here/'prubehy.png',dpi=125)
