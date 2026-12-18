"""Render FigS6 from the accompanying plotting data."""
import sys
sys.dont_write_bytecode = True
from common import plt, table, finish


def figure_s6():
    z = table('FigS6')
    fig,axes = plt.subplots(1,3,figsize=(12,3.3),sharey=True,layout='constrained')
    for ax,n,c in zip(axes,z.columns[1:],['#b43130','#d97800','#248338']):
        ax.axhline(0,color='.6',ls='--',lw=.8)
        ax.axvline(2000,color='.5',ls=':',lw=1)
        ax.plot(z.year,z[n],color=c,lw=2)
        ax.set(title=n,xlabel='Year',ylim=(-.07,.07),xticks=[1982,1990,2000,2010,2020])
    axes[0].set_ylabel('Δ WUE (g C kg$^{-1}$ H$_2$O)')
    finish(fig,'FigS6')


if __name__ == "__main__":
    figure_s6()
