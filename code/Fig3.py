"""Render Fig3 from the accompanying plotting data."""
import sys
sys.dont_write_bytecode = True
from common import plt, np, pe, DATA, Rectangle, Polygon, table, finish


def figure3():
    fig,ax = plt.subplots(figsize=(16,8.9))
    ax.imshow(plt.imread(DATA/'Fig3_map.png'),extent=(0,1368,700,0))
    halo = [pe.withStroke(linewidth=2.4,foreground='white')]
    for country,z in table('Fig3').groupby('country'):
        left = z[z.scenario=='conservative']
        right = z[z.scenario=='upper']
        for l,r in zip(left.itertuples(),right.itertuples()):
            ax.add_patch(Polygon([(l.x+13.77,l.base_y),(r.x,r.base_y),
                                  (r.x,r.base_y-r.height),(l.x+13.77,l.base_y-l.height)],
                                 color=l.color,alpha=.48,lw=0))
        for v in z.itertuples():
            ax.add_patch(Rectangle((v.x,v.base_y),13.77,-v.height,facecolor=v.color,edgecolor='black',lw=.35))
        y = (right.base_y-right.height).min()
        x = right.x.iloc[0]+6.885
        err = right.error.iloc[0]
        ax.errorbar(x,y,yerr=err,color='k',capsize=2,lw=.65)
        dx,dy = {'EGY':(37,15),'PAK':(13,1),'IDN':(12,-1),'TUR':(-36,0)}.get(country,(0,0))
        ax.text(x+dx,y-err-5+dy,f'+{int(v.gain_pct)}%',ha='center',va='bottom',weight='bold',fontsize=9,path_effects=halo)
        ax.text(z.x.min()+19.125+{'TUR':-14,'IRN':-9}.get(country,0),z.base_y.max()+4,country,ha='center',va='top',weight='bold',fontsize=10,path_effects=halo)
    ax.imshow(np.linspace(.98,.12,256)[None,:],extent=(236,546,726,714),cmap='gray',vmin=0,vmax=1,aspect='auto')
    for j in range(6):
        ax.text(236+55*j,741,f'{j*.5:.1f}',ha='center',fontsize=8)
    ax.text(390,758,'Baseline WUE (2020)',ha='center')
    ax.text(598,733,'Current state   →   Optimized potential   →   Attainable realization',color='#125278',weight='bold',fontsize=8)
    ax.text(1220,733,'Yield equivalent\n+12.5% (≈320 Mt)',ha='center',weight='bold')
    ax.set(xlim=(0,1368),ylim=(770,-4),aspect='equal')
    ax.axis('off')
    finish(fig,'Fig3')


if __name__ == "__main__":
    figure3()
