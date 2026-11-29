import numpy as np, pandas as pd
from pathlib import Path

def generate(folder):
    rng=np.random.default_rng(42); rows=[]
    for country,base in [('United Kingdom',1200),('Singapore',420),('USA',800)]:
        for i,date in enumerate(pd.date_range('2020-01-01',periods=550)):
            v=max(0,base*(1+.22*np.sin(i*2*np.pi/7)+.18*(date.month in [11,12]))+i*.4+rng.normal(0,base*.07))
            rows.append({'country':country,'date':str(date.date()),'revenue':round(v,2)})
    Path(folder).mkdir(parents=True,exist_ok=True); pd.DataFrame(rows).to_json(Path(folder)/'synthetic.json',orient='records',indent=1)
if __name__=='__main__': generate('data/demo')
