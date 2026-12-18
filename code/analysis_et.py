"""GLEAM v4.2a actual evaporation and transpiration fraction."""
import sys
sys.dont_write_bytecode=True
from analysis_common import *

def main():
    with np.load(DATA/'gleam42a_global_cropland.npz') as z:
        y,lat,c,e,t=[z[k] for k in ['year','lat','management','et','transpiration']]
    valid=(e>0)&(t>=0)&(t<=e)
    fraction=np.divide(t,e,out=np.full_like(t,np.nan),where=valid)
    for name,v in [('ET',np.where(e>0,e,np.nan)),('T_ET',fraction)]:
        annual=group_annual(y,lat,c,v)
        annual.to_csv(OUT/f'GLEAM42a_{name}_annual.csv',index=False)
        fit_annual(annual).to_csv(OUT/f'GLEAM42a_{name}_trends.csv',index=False)
    rows=[]
    for name,f in [('ET','annual_et_archive.csv'),('fraction','annual_fraction_archive.csv')]:
        a=pd.read_csv(DATA/f)
        for group,col in [('Irrigated','Irr_Mean'),('Rainfed','Rain_Mean')]:
            fit=linregress(a.Year,a[col])
            rows.append([name,group,fit.slope,fit.pvalue])
    pd.DataFrame(rows,columns=['variable','system','slope_per_year','p']).to_csv(OUT/'ET_archived_annual_trends.csv',index=False)
if __name__=='__main__':main()
