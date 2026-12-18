"""Render Fig2 from the accompanying plotting data."""
import sys
sys.dont_write_bytecode = True
from common import plt, np, colors, groups, table, series, finish


def figure2():
    fig = plt.figure(figsize=(11,12.6),layout='constrained')
    grid = fig.add_gridspec(3,2)
    a,c,d,f = [fig.add_subplot(grid[i,j]) for i,j in [(0,0),(1,0),(1,1),(2,1)]]
    b = grid[0,1].subgridspec(2,1).subplots()
    e = grid[2,0].subgridspec(1,2).subplots(sharey=True)
    for ax,letter in zip([a,b[0],c,d,e[0],f],'abcdef'):
        ax.text(-.13,1.055,letter,weight='bold',fontsize=13,transform=ax.transAxes)
    density = table('Fig2a')
    importance = table('Fig2c')
    effects = table('Fig2d')
    paths = table('Fig2e')
    for j,n in enumerate(groups):
        col = colors[n]
        z = density[density.system==n].sort_values('sensitivity')
        a.plot(z.sensitivity,z.density,color=col,label=n)
        a.fill_between(z.sensitivity.to_numpy(),z.density.to_numpy(),color=col,alpha=.15)
        c.scatter(importance[n],importance.driver,s=24,color=col,label=n)
        z = effects[effects.system==n]
        d.errorbar(z.beta,np.arange(4)-.15*j,xerr=z.high-z.beta,fmt='o',color=col,label=n,ms=5,capsize=3)
        for k,path in enumerate(['Structure','Physiology']):
            z = paths[(paths.system==n)&(paths.path==path)]
            bars = e[j].bar(np.arange(3)+.35*k,z.beta,width=.35,yerr=z.error,capsize=2,
                            color=['#ccc','#56B4E9'][k],label=path)
            e[j].bar_label(bars,fmt='%.2f',padding=3,fontsize=7)
        e[j].set(xticks=np.arange(3)+.175,xticklabels=['N','Mach','SM'],title=n,ylim=(-.22,.88))
        e[j].axhline(0,color='.4',lw=.6)
    a.set(xlim=(-1,1),ylim=(0,1.06),xlabel='GPP sensitivity to VPD',ylabel='Probability density')
    a.legend(frameon=False,loc='upper left')
    for x,n in zip([-.301,-.039],groups):
        a.vlines(x,0,.83,colors[n],linestyles=':')
    a.annotate('',(-.039,.47),(-.301,.47),arrowprops=dict(arrowstyle='<->'))
    a.text(-.17,.5,'0.26 shift',ha='center',fontsize=8)

    series(b[0],'Fig2b_ET',groups,'ET anomaly (mm)')
    series(b[1],'Fig2b_TET',groups,'T/ET')
    for axis,labels in zip(b,[['+0.31/yr','+0.47/yr'],['-0.003/decade','+0.006/decade']]):
        axis.legend([axis.lines[0],axis.lines[2]],[n+' '+v for n,v in zip(groups,labels)],frameon=False,fontsize=8,loc='upper left')
    b[1].set_ylim(.54,.675)
    b[1].set_xlabel('Year')
    c.hlines(np.arange(13),importance.Rainfed,importance.Irrigated,color='.7',zorder=0)
    c.set_xlabel('Relative importance (WUE)')
    c.legend(frameon=False,fontsize=8,loc='lower right')
    d.axvline(0,ls='--',color='.5',lw=1)
    d.set(yticks=np.arange(4)-.075,yticklabels=['N','Mach','Pest','SM'],xlabel='Marginal effect on WUE (standardized β)')
    d.legend(frameon=False,loc='center right')
    e[0].legend(frameon=False,fontsize=8)
    e[0].set_ylabel('Standardized SEM coefficient')
    z = table('Fig2f')
    x = z.SM.to_numpy()
    f.plot(x,z.effect,color=colors['Irrigated'])
    f.fill_between(x,z.low.to_numpy(),z.high.to_numpy(),color=colors['Irrigated'],alpha=.15)
    f.fill_between(x,-.095,z.density_y.to_numpy(),color='.88')
    f.axhline(0,color='.5',ls='--',lw=1)
    f.text(.05,.84,'Interaction β = 0.069**',transform=f.transAxes,color=colors['Irrigated'],weight='bold')
    f.set(xlabel='Soil moisture (standardized)',ylabel='N efficiency (∂WUE/∂N)')
    finish(fig,'Fig2')


if __name__ == "__main__":
    figure2()
