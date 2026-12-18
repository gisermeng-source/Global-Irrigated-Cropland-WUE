"""Shared functions for analyses of archived and matched flux data."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import norm, theilslopes, linregress

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'analysis'
OUT = ROOT / 'result' / 'analysis'
OUT.mkdir(parents=True, exist_ok=True)
GROUPS = {1: 'Rainfed', 2: 'Irrigated'}

def scale(v, p01, p99, o01, o99):
    return (v-p01)/(p99-p01)*(o99-o01)+o01

def ensemble_wue(gpp, et):
    """Mean of all valid GPP/ET pairs; last axis indexes products."""
    gpp=np.where(gpp>=10,gpp,np.nan)
    et=np.where(et>=20,et,np.nan)
    ratio=gpp[..., :, None]/et[..., None, :]
    count=np.isfinite(ratio).sum(axis=(-1,-2))
    return np.nansum(ratio,axis=(-1,-2))/np.where(count,count,np.nan)

def trend_grid(years, matrix):
    """Sen slopes and two-sided tie-corrected MK p for complete series."""
    years=np.asarray(years,dtype=float)
    matrix=np.asarray(matrix,dtype=float)
    if matrix.ndim==1: matrix=matrix[:,None]
    assert len(years)==matrix.shape[0] and np.all(np.diff(years)>0)
    slope=np.full(matrix.shape[1],np.nan)
    p=slope.copy()
    a,b=np.triu_indices(len(years),1)
    n=len(years)
    for inds in np.array_split(np.flatnonzero(np.isfinite(matrix).all(axis=0)),max(1,matrix.shape[1]//1000+1)):
        if not len(inds): continue
        v=matrix[:,inds]
        delta=v[b]-v[a]
        slope[inds]=np.median(delta/(years[b]-years[a])[:,None],axis=0)
        score=np.sign(delta).sum(axis=0)
        ordered=np.sort(v,axis=0)
        run=np.ones(len(inds),dtype=int)
        ties=np.zeros(len(inds),dtype=float)
        for i in range(1,n):
            end=ordered[i]!=ordered[i-1]
            ties[end]+=run[end]*(run[end]-1)*(2*run[end]+5)
            run=np.where(end,1,run+1)
        ties+=run*(run-1)*(2*run+5)
        var=(n*(n-1)*(2*n+5)-ties)/18
        z=np.divide(score-np.sign(score),np.sqrt(var),out=np.zeros_like(score,dtype=float),where=var>0)
        p[inds]=2*norm.sf(abs(z))
    return slope,p

def group_annual(year, lat, management, values):
    """Area-weighted means on the 0.25-degree cell footprint, not cropland fractions."""
    area=np.cos(np.deg2rad(lat))
    rows=[]
    for i,y in enumerate(year):
        for code,name in [(0,'Global'),*GROUPS.items()]:
            m=((management[i]>0) if code==0 else (management[i]==code))&np.isfinite(values[i])
            rows.append([y,name,int(m.sum()),np.average(values[i,m],weights=area[m]) if m.any() else np.nan])
    return pd.DataFrame(rows,columns=['year','system','cells','mean'])

def fit_annual(df):
    rows=[]
    for system,z in df.groupby('system'):
        z=z.dropna(subset=['mean']).sort_values('year')
        s,p=trend_grid(z.year,z['mean'].to_numpy())
        ols=linregress(z.year,z['mean'])
        rows.append([system,len(z),s[0],p[0],ols.slope,ols.pvalue])
    return pd.DataFrame(rows,columns=['system','years','sen_per_year','mk_p','ols_per_year','ols_p'])
