"""Render Fig1 from the accompanying plotting data."""
import sys
sys.dont_write_bytecode = True
from common import DATA, plt, np, series, table, finish


def figure1():
    fig = plt.figure(figsize=(10,10.7),layout='constrained')
    grid = fig.add_gridspec(2,2,height_ratios=[2.12,1])
    ax = fig.add_subplot(grid[0,:])
    ax.imshow(plt.imread(DATA/'Fig1a.png'))
    ax.axis('off')
    ax = fig.add_subplot(grid[1,0])
    series(ax,'Fig1b',['Rainfed','Global','Irrigated'],'Crop WUE (g C m$^{-2}$ mm$^{-1}$)')
    ax.set(ylim=(1.77,2.10),xlabel='Year')
    for start,end,c,label in [(2010,2012.5,'#0072B2','Double La Niña'),(2013.5,2016.5,'#d73027','Super El Niño')]:
        ax.axvspan(start,end,color=c,alpha=.09)
        ax.text((start+end)/2,1.785,label.replace(' ','\n',1),ha='center',color=c,fontsize=8)
    ax.legend([ax.lines[i] for i in [0,2,4]],['Rainfed (+0.0007/yr, p=0.114)','Global (+0.0011/yr, p=0.016)','Irrigated (+0.0037/yr, p<0.001)'],loc='upper left',frameon=False,fontsize=8)
    ax.set_title('b',loc='left',weight='bold')
    ax = fig.add_subplot(grid[1,1])
    d = table('Fig1c')
    base = np.zeros(2)
    for row,c in zip(d.itertuples(),['#154573','#df773c','#ccc','#8acfc4','#146558']):
        v = np.array([row.Irrigated,row.Rainfed])
        ax.bar([0,1],v,bottom=base,width=.43,color=c,label=row.category,edgecolor='k',linewidth=.6)
        for j,h in enumerate(v):
            if h < 5:
                ax.annotate(f'{h:.1f}%',(-.215,base[j]+h/2),(-.29,2 if h>3 else 6),ha='right',va='center',
                            arrowprops=dict(arrowstyle='-',lw=.6),fontsize=8)
                continue
            ax.text(j,base[j]+h/2,f'{h:.1f}%',ha='center',va='center',fontsize=7,
                    color='white' if c in ['#154573','#146558'] else 'black')
        base += v
        ax.plot([.215,.785],base,color='.75',lw=.5)
    ax.set(xlim=(-.49,1.35),xticks=[0,1],xticklabels=['Irrigated','Rainfed'],ylim=(0,100),ylabel='Area (%)')
    ax.legend(frameon=False,ncol=3,fontsize=7,loc='lower center',bbox_to_anchor=(.5,1))
    ax.set_title('c',loc='left',weight='bold')
    finish(fig,'Fig1')


if __name__ == "__main__":
    figure1()
