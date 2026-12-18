"""Shared plotting configuration and functions."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon
import matplotlib.patheffects as pe
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
OUT = ROOT / 'result'
OUT.mkdir(exist_ok=True)
plt.rcParams.update({'font.size':9, 'pdf.fonttype':42, 'axes.linewidth':.75})
colors = {'Rainfed':'#D55E00', 'Irrigated':'#0072B2', 'Global':'#272727'}
groups = ['Rainfed','Irrigated']


def table(name):
    return pd.read_csv(DATA / (name+'.csv'))


def finish(fig, name):
    fig.savefig(OUT / (name+'.pdf'), bbox_inches='tight', pad_inches=.1)
    plt.close(fig)


def series(ax, name, systems, ylabel):
    d = table(name)
    x = d.year.to_numpy()
    for n in systems:
        c = colors[n]
        ax.fill_between(x, d[n+'_low'].to_numpy(), d[n+'_high'].to_numpy(), color=c, alpha=.1)
        ax.plot(x,d[n],color=c,lw=1.4, label=n, marker='o' if name!='Fig1b' else None, ms=2.5)
        ax.plot(x,d[n+'_fit'],color=c,ls='--',lw=1)
    ax.set(xlim=(2001,2020),xticks=[2002,2006,2010,2014,2018,2020], ylabel=ylabel)


