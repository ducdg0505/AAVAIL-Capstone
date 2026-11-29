from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error

def features(s):
    f=pd.DataFrame({'y':s,'lag1':s.shift(1),'lag7':s.shift(7),'mean7':s.shift(1).rolling(7).mean(),'dow':s.index.dayofweek,'month':s.index.month})
    return f.dropna()

def train(d, output):
    root=Path(output); root.mkdir(parents=True,exist_ok=True); metrics=[]; bundle={}
    series={k:g.set_index('date').revenue.sort_index().asfreq('D',fill_value=0) for k,g in d.groupby('country')}
    series['all']=d.groupby('date').revenue.sum().sort_index().asfreq('D',fill_value=0)
    for k,s in series.items():
        f=features(s); cut=int(len(f)*.8); a,b=f.iloc[:cut],f.iloc[cut:]; x=a.drop(columns='y'); z=b.drop(columns='y')
        if len(a)<15 or len(b)<2: raise ValueError('Insufficient history')
        candidates={'Ridge':Ridge(),'RandomForest':RandomForestRegressor(n_estimators=40,random_state=42,n_jobs=1),'GradientBoosting':GradientBoostingRegressor(random_state=42)}
        scores={}
        for name,m in [('Baseline',None),*candidates.items()]:
            pred=z.lag7 if m is None else m.fit(x,a.y).predict(z)
            rmse=float(np.sqrt(mean_squared_error(b.y,pred))); scores[name]=rmse
            metrics.append({'country':k,'model':name,'rmse':rmse,'mae':float(mean_absolute_error(b.y,pred))})
        winner=min(candidates,key=lambda n:scores[n]); m=candidates[winner].fit(f.drop(columns='y'),f.y)
        bundle[k]={'model':m,'name':winner,'history':s,'validation_rmse':scores[winner]}
    joblib.dump(bundle,root/'models.joblib'); return pd.DataFrame(metrics)

def predict(bundle,country,date):
    if country not in bundle: raise ValueError('Unknown country')
    date=pd.Timestamp(date); item=bundle[country]; s=item['history'].copy(); last=s.index[-1]
    if not last<date<=last+pd.Timedelta(days=90): raise ValueError('Date must be within 90 days after history')
    for day in pd.date_range(last+pd.Timedelta(days=1),date):
        x=pd.DataFrame([[s.iloc[-1],s.iloc[-7],s.iloc[-7:].mean(),day.dayofweek,day.month]],columns=['lag1','lag7','mean7','dow','month']); s.loc[day]=max(0,float(item['model'].predict(x)[0]))
    return float(s.loc[date])
