"""Optional plot using Matplotlib. Reads the two archived charge profiles."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt
here=Path(__file__).resolve().parent
def read(path):
    with open(path) as f:return list(csv.DictReader(f))
old=read(here/'curve_slow_0.csv')
new=read(here/'curve_typ_0.csv')
ext=read(here/'curve_typ_5.csv')
navy='#18334c'
teal='#00786e'
amber='#ac542a'
fig,axs=plt.subplots(2,1,figsize=(10,8.5))
fig.subplots_adjust(left=.095,right=.95,top=.81,bottom=.18,hspace=.43)
fig.text(.065,.946,'REVIZE 06     /     ROZHODNUTÍ PO 10 s',color=teal,fontsize=11)
fig.text(.065,.89,'Nabíjení zásobníku 410 µF',color=navy,fontsize=23)
fig.text(.065,.851,'Čas od sepnutí Q5 po 99 % ustáleného napětí. Logika 5 mA, LED a bzučák vypnuté.',color=navy,fontsize=11)
for ax,k,title in zip(axs,['TP3_V','source_mA'],['Napětí TP3 (V)','Odběr ze zdroje (mA)']):
    ax.set_title(title,loc='left',color=navy,pad=8,fontsize=12)
    ax.set_xlim(0,34)
    ax.set_xticks(range(0,34,3))
    ax.set_ylim((0,26) if k=='TP3_V' else (0,24))
    ax.grid(color='#e1e6e9')
    ax.tick_params(length=0,pad=7,colors=navy)
    ax.spines[:].set_visible(False)
    ax.axvline(10,ls="--",color=navy,lw=1)
    for data,c,label in [(old,amber,'J1 pomalý'),(new,teal,'J1 typ.'),(ext,'#5571b6','J0 5 V typ.')]:
        t=[float(r['time_s']) for r in data]
        v=[float(r.get(k,r.get('source_mA'))) for r in data]
        ax.plot(t,v,color=c,lw=2.3,label=label)
        ax.scatter(t[-1],v[-1],s=28,c=c,zorder=3)
    if k=='source_mA':
        ax.axhline(20,color=navy,ls='--',linewidth=1)
        ax.text(12.8,21,'Cíl pro J1 při nabíjení 20 mA',color=navy,fontsize=10)
        ax.set_xlabel('Čas od sepnutí Q5 (s)',color=navy)
    else: ax.legend(loc='lower right',frameon=False,ncol=3)
fig.text(.065,.071,'TP3 po 10 s     /     J1 při 3,6 V   20,67 V      •      J1 pomalý   13,76 V      •      J0 při 5 V   19,90 V',fontsize=11,color=navy)
fig.text(.065,.038,'Model bez nárazového proudu a startu napájení. Odběr je průměrovaný za spínací periodu.',color=navy,fontsize=9)
fig.savefig(here/'prubehy.pdf')
fig.savefig('/tmp/r6/plot.png',dpi=85)
