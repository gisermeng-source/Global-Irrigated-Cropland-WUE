"""Flux-tower matched-product quantiles and independent PML-pair WUE comparison."""
import sys
sys.dont_write_bytecode=True
from analysis_common import *

def main():
    g=pd.read_csv(DATA/'validation_gpp.csv')
    e=pd.read_csv(DATA/'validation_et.csv')
    rows=[]
    for df,v in [(g,'GPP'),(e,'ET')]:
        obs='Observed_'+v
        for p in df.columns[5:]:
            a=df[[obs,p]].dropna()
            q=a.quantile([.01,.99])
            rows.append([v,p,len(a),q.loc[.01,p],q.loc[.99,p],q.loc[.01,obs],q.loc[.99,obs]])
    pd.DataFrame(rows,columns=['variable','archive_product','pairs','P01','P99','O01','O99']).to_csv(OUT/'flux_validation_quantiles.csv',index=False)
    k=['SITE_ID','Year'];cols_g=k+['Observed_GPP','PML_GPP'];cols_e=k+['Observed_ET','PML_ET']
    assert not g.duplicated(k).any() and not e.duplicated(k).any()
    d=g[cols_g].merge(e[cols_e],on=k,validate='one_to_one').dropna()
    d=d[(d.Observed_GPP>=10)&(d.Observed_ET>=20)&(d.PML_GPP>=10)&(d.PML_ET>=20)].copy()
    d['observed_wue']=d.Observed_GPP/d.Observed_ET
    d['pml_wue']=d.PML_GPP/d.PML_ET
    d.to_csv(OUT/'PML_flux_tower_WUE.csv',index=False)
    y,x=d.observed_wue,d.pml_wue
    pd.DataFrame([dict(pairs=len(d),sites=d.SITE_ID.nunique(),r=x.corr(y),rmse=np.sqrt(np.mean((x-y)**2)),bias=np.mean(x-y))]).to_csv(OUT/'PML_flux_tower_metrics.csv',index=False)
if __name__=='__main__':main()
