"""Global PML V2.2b analysis at the 0.25-degree consensus mask centres."""
import sys
sys.dont_write_bytecode=True
from analysis_common import *

def main():
    with np.load(DATA/'pml_global_cropland.npz') as z:
        years,lat,lon,c,g,e=[z[k] for k in ('year','lat','lon','management','gpp','et')]
    # Published Table S3 PML scaling parameters; use percentile endpoints.
    s=pd.read_csv(ROOT/'data'/'TableS3.csv')
    gpar=s[(s.Variable=='GPP')&(s.Product=='PML')].iloc[0]
    epar=s[(s.Variable=='ET')&(s.Product=='PML')].iloc[0]
    g=scale(g,*gpar[['P01','P99','O01','O99']])
    e=scale(e,*epar[['P01','P99','O01','O99']])
    w=ensemble_wue(g[...,None],e[...,None])
    annual=group_annual(years,lat,c,w)
    annual.to_csv(OUT/'PML_WUE_annual.csv',index=False)
    fit_annual(annual).to_csv(OUT/'PML_WUE_trend_summary.csv',index=False)
    stable=(c[0]>0)&(c==c[0]).all(axis=0)
    m=stable&np.isfinite(w).all(axis=0)
    ss,pp=trend_grid(years,w[:,m])
    grid=pd.DataFrame(dict(lat=lat[m],lon=lon[m],management=c[0,m],sen_per_year=ss,mk_p=pp))
    grid.to_csv(OUT/'PML_WUE_pixel_trends.csv.gz',index=False,compression='gzip')
    # Exact zero, no arbitrary tolerance, for the five class display.
    category=np.select([(ss<0)&(pp<.05),ss<0,(ss>0)&(pp<.05),ss>0],
                       ['Significant decrease','Decrease','Significant increase','Increase'],default='No change')
    grid['category']=category
    grid['weight']=np.cos(np.deg2rad(grid.lat))
    area=grid.groupby(['management','category']).weight.sum().reset_index()
    area['percent']=100*area.weight/area.groupby('management').weight.transform('sum')
    area.to_csv(OUT/'PML_WUE_area_fractions.csv',index=False)
    # Independently compute trends on the archived annual means.
    a=pd.read_csv(DATA/'annual_wue_archive.csv').rename(columns={'Category':'system','Year':'year','Mean':'mean'})
    fit_annual(a).to_csv(OUT/'WUE_archived_annual_trends.csv',index=False)
    print('PML: crop cells in complete stable series',len(grid),flush=True)
if __name__=='__main__':main()
