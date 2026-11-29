import pandas as pd
from pathlib import Path
import json

def ingest(folder):
    rows=[]
    for p in sorted(Path(folder).glob('*.json')):
        obj=json.loads(p.read_text()); rows.extend(obj if isinstance(obj,list) else [obj])
    if not rows: raise ValueError('No JSON records')
    d=pd.DataFrame(rows).rename(columns={'price':'revenue'})
    if 'date' not in d: d['date']=pd.to_datetime(dict(year=d.year,month=d.month,day=d.day),errors='coerce')
    d['date']=pd.to_datetime(d.date,errors='coerce').dt.normalize(); d['revenue']=pd.to_numeric(d.revenue,errors='coerce')
    d=d.dropna(subset=['date','country','revenue']); d=d[d.revenue>=0]
    if d.empty: raise ValueError('No valid rows')
    return d.groupby(['country','date'],as_index=False).revenue.sum()
