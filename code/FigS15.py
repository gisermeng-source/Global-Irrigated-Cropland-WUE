"""Render FigS15 from the accompanying plotting data."""
import sys
sys.dont_write_bytecode = True
from common import plt, pd, np, DATA, Rectangle, finish


def figure_s15():
    z = pd.read_csv(DATA/'FigS15.csv',index_col=0)
    fig,ax = plt.subplots(figsize=(8,7))
    im = ax.imshow(z,cmap='RdBu_r',vmin=-.1,vmax=.1)
    ax.set(xticks=range(len(z)),yticks=range(len(z)),yticklabels=z.index)
    ax.set_xticklabels(z.columns,rotation=45,ha='right')
    for i,j in zip(*np.tril_indices(len(z))):
        v = z.iloc[i,j]
        ax.text(j,i,f'{v:.2f}',ha='center',va='center',color='white' if abs(v)>=.05 else 'black')
        if abs(v)>=.05:
            ax.add_patch(Rectangle((j-.5,i-.5),1,1,fill=False,lw=2))
    fig.colorbar(im,ax=ax,label='Difference in Spearman correlation')
    finish(fig,'FigS15')


if __name__ == "__main__":
    figure_s15()
