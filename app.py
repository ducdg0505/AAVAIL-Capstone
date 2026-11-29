import os,time,joblib
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from datetime import date
from model import predict
from logger import log
from monitoring import monitor
class Query(BaseModel):
    country:str='all'
    date:date

def create_app(model_path='models/models.joblib',log_path='logs/predictions.jsonl'):
    app=FastAPI(title='AAVAIL revenue forecasting')
    @app.get('/health')
    def health(): return {'status':'ok','model_available':os.path.exists(model_path)}
    @app.post('/predict')
    def forecast(q:Query):
        start=time.perf_counter(); fields={'country':q.country,'date':str(q.date),'model_version':'1.0','request_type':'predict'}
        try:
            value=predict(joblib.load(model_path),q.country,str(q.date)); log(log_path,**fields,status='ok',prediction=value,runtime_ms=(time.perf_counter()-start)*1000); return {'country':q.country,'date':str(q.date),'prediction':value}
        except (ValueError,FileNotFoundError) as e:
            log(log_path,**fields,status='error',runtime_ms=(time.perf_counter()-start)*1000); raise HTTPException(400,str(e))
    @app.get('/monitor')
    def monitoring(): return monitor(log_path)
    return app
app=create_app()
