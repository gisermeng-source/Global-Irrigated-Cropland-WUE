"""Country-year WUE driver associations using measured archived inputs."""
import sys
sys.dont_write_bytecode=True
from analysis_common import *
import statsmodels.formula.api as smf
from sklearn.ensemble import RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.model_selection import GroupKFold
from sklearn.metrics import mean_squared_error
from xgboost import XGBRegressor, DMatrix

BASE=['VPD','T','Precip','NSR','WindSpeed','CO2','Nitrogen','Machinery','Pesticides','SM']
FEATURES=BASE+['SM_N','SM_CO2','VPD_T_CO2']

def main():
    raw=pd.read_csv(DATA/'country_year.csv')
    result=[];importance=[];scores=[];curves=[]
    corr={}
    for group,d in raw.groupby('Group'):
        d=d.copy()
        assert not d.duplicated(['Year','Country']).any()
        d['SM_N']=d.SM*d.Nitrogen
        d['SM_CO2']=d.SM*d.CO2
        d['VPD_T_CO2']=d.VPD*d['T']*d.CO2
        d=d.dropna(subset=FEATURES+['WUE'])
        corr[group]=d[['WUE','Nitrogen','Precip','VPD','Machinery','Pesticides','CO2','NSR','SM','T','WindSpeed']].corr(method='spearman')
        x=d[FEATURES];y=d.WUE
        # Held-out country folds. Native TreeSHAP contributions are returned by XGBoost.
        for fold,(tr,te) in enumerate(GroupKFold(n_splits=5).split(x,y,d.Country),1):
            xt,xv=x.iloc[tr],x.iloc[te];yt,yv=y.iloc[tr],y.iloc[te]
            rf=RandomForestRegressor(n_estimators=100,random_state=42,n_jobs=2).fit(xt,yt)
            mse=mean_squared_error(yv,rf.predict(xv))
            perm=permutation_importance(rf,xv,yv,scoring='neg_mean_squared_error',n_repeats=5,random_state=42,n_jobs=1)
            model=XGBRegressor(n_estimators=100,max_depth=5,learning_rate=.1,random_state=42,n_jobs=2).fit(xt,yt)
            shap=model.get_booster().predict(DMatrix(xv),pred_contribs=True)[:,:-1]
            abs_mean=np.abs(shap).mean(axis=0)
            scores.append([group,fold,len(te),mse,mean_squared_error(yv,model.predict(xv))])
            for j,var in enumerate(FEATURES):
                importance.append([group,fold,var,100*perm.importances_mean[j]/mse,abs_mean[j],len(te)])
        # Standardized coefficients with conventional and country-clustered intervals.
        for v in FEATURES+['WUE']:
            d[v]=(d[v]-d[v].mean())/d[v].std()
        specs=[('fixed_effects','WUE ~ Nitrogen + Machinery + Pesticides + SM + C(Country) + C(Year)',['Nitrogen','Machinery','Pesticides','SM']),
               ('interaction','WUE ~ Nitrogen * SM + VPD + T + Machinery',['Nitrogen','Nitrogen:SM'])]
        for name,formula,terms in specs:
            for cov in ['nonrobust','cluster']:
                fit=smf.ols(formula,d).fit() if cov=='nonrobust' else smf.ols(formula,d).fit(cov_type='cluster',cov_kwds={'groups':d.Country})
                for term in terms:
                    lo,hi=fit.conf_int().loc[term]
                    result.append([group,name,cov,term,fit.params[term],lo,hi,fit.pvalues[term],int(fit.nobs),d.Country.nunique()])
                if name=='interaction':
                    xx=np.linspace(d.SM.quantile(.01),d.SM.quantile(.99),101)
                    n=['Nitrogen','Nitrogen:SM']
                    X=np.column_stack([np.ones(len(xx)),xx])
                    beta=X@fit.params.loc[n].to_numpy()
                    se=np.sqrt(np.sum((X@fit.cov_params().loc[n,n].to_numpy())*X,axis=1))
                    for u,v,w in zip(xx,beta,se):curves.append([group,cov,u,v,v-1.96*w,v+1.96*w])
    imp=pd.DataFrame(importance,columns=['system','fold','driver','RF_permutation_MSE_increase_pct','mean_abs_SHAP','test_rows'])
    imp.to_csv(OUT/'driver_importance_folds.csv',index=False)
    rows=[]
    for (group,driver),d in imp.groupby(['system','driver']):
        rows.append([group,driver,np.average(d.RF_permutation_MSE_increase_pct,weights=d.test_rows),np.average(d.mean_abs_SHAP,weights=d.test_rows)])
    summary=pd.DataFrame(rows,columns=['system','driver','RF_permutation_MSE_increase_pct','mean_abs_SHAP'])
    summary['relative_SHAP']=summary.mean_abs_SHAP/summary.groupby('system').mean_abs_SHAP.transform('sum')
    summary.to_csv(OUT/'driver_importance.csv',index=False)
    pd.DataFrame(scores,columns=['system','fold','test_rows','RF_MSE','XGBoost_MSE']).to_csv(OUT/'driver_validation.csv',index=False)
    pd.DataFrame(result,columns=['system','model','covariance','term','beta','low','high','p','n','countries']).to_csv(OUT/'driver_regressions.csv',index=False)
    pd.DataFrame(curves,columns=['system','covariance','SM','effect','low','high']).to_csv(OUT/'nitrogen_SM_interaction.csv',index=False)
    (corr['Irrigation']-corr['Rainfed']).to_csv(OUT/'spearman_differences.csv')
    print('Driver analysis complete',flush=True)
if __name__=='__main__':main()
