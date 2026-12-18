"""GRACE trend and conservation-only screen on the 2020 cropland footprint."""
import sys
sys.dont_write_bytecode=True
from analysis_common import *

def main():
    with np.load(DATA/'grace_cropland_annual.npz') as z:
        y,lat,lon,m,t=[z[k] for k in ['year','lat','lon','management','tws']]
    # Median of pairwise slopes over finite annual values, allowing gaps.
    a,b=np.triu_indices(len(y),1)
    slopes=np.full(len(lat),np.nan)
    for idx in np.array_split(np.arange(len(lat)),64):
        v=t[:,idx].astype(float)
        enough=np.isfinite(v).sum(axis=0)>=2
        slopes[idx[enough]]=np.nanmedian((v[b][:,enough]-v[a][:,enough])/(y[b]-y[a])[:,None],axis=0)
    v=pd.DataFrame(dict(lat=lat,lon=lon,management=m,cm_per_year=slopes))
    q=v.cm_per_year.quantile(.05)
    v['restricted_additional_water_demand']=v.cm_per_year<q
    v.to_csv(OUT/'GRACE_storage_constraint.csv.gz',index=False,compression='gzip')
    pd.DataFrame([dict(first_year=y.min(),last_year=y.max(),valid_cells=v.cm_per_year.notna().sum(),p05_cm_per_year=q,restricted_cells=v.restricted_additional_water_demand.sum())]).to_csv(OUT/'GRACE_storage_summary.csv',index=False)
    print('GRACE threshold',q,flush=True)
if __name__=='__main__':main()
