"""Grid-cell GPP anomaly sensitivity to VPD on a stable common cropland mask."""
import sys
sys.dont_write_bytecode=True
from analysis_common import *

def main():
    d=pd.read_csv(DATA/'gpp_vpd_cropland.csv.gz').dropna(subset=['VPD','GPP_Anomaly'])
    assert not d.duplicated(['lat','lon','Year']).any()
    d['xy']=d.VPD*d.GPP_Anomaly
    d['xx']=d.VPD**2
    s=d.groupby(['lat','lon','management'],as_index=False).agg(n=('Year','count'),sx=('VPD','sum'),sy=('GPP_Anomaly','sum'),sxy=('xy','sum'),sxx=('xx','sum'))
    den=s.n*s.sxx-s.sx**2
    s=s.assign(sensitivity=np.divide(s.n*s.sxy-s.sx*s.sy,den,out=np.full(len(s),np.nan),where=den>1e-12))
    s=s[(s.n>10)&np.isfinite(s.sensitivity)]
    s.to_csv(OUT/'GPP_VPD_sensitivity.csv',index=False)
    rows=[]
    for label,a in [('all',s),('range_-2_to_2',s[s.sensitivity.between(-2,2)])]:
        for code,b in a.groupby('management'):
            rows.append([label,GROUPS[code],len(b),b.sensitivity.mean(),b.sensitivity.median()])
    pd.DataFrame(rows,columns=['sample','system','cells','mean','median']).to_csv(OUT/'GPP_VPD_sensitivity_summary.csv',index=False)
    print('VPD cells',len(s),flush=True)
if __name__=='__main__':main()
