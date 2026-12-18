"""Render TableS2 from the accompanying plotting data."""
import sys
sys.dont_write_bytecode = True
from common import plt, pd, DATA, finish


def table_s2():
    name = 'TableS2'
    z = pd.read_csv(DATA/(name+'.csv'),dtype=str)
    fig,ax = plt.subplots(figsize=(11,len(z)*.32+1.1))
    ax.axis('off')
    ax.set_title({'TableS2':'Table S2. FLUXNET cropland sites','TableS3':'Table S3. Ensemble scaling parameters'}[name],loc='left',weight='bold',pad=15)
    t = ax.table(cellText=z.values,colLabels=z.columns,cellLoc='center',bbox=[0,0,1,1])
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    for (r,c),cell in t.get_celld().items():
        cell.set_edgecolor('white')
        cell.set_facecolor('#164c60' if r==0 else ('#e8f2f4' if r%2 else '#f7fafb'))
        if r==0:
            cell.set_text_props(color='white',weight='bold')
    finish(fig,name)


if __name__ == "__main__":
    table_s2()
