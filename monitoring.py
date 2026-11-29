from logger import read
import numpy as np

def monitor(path):
    rows=read(path); times=[x['runtime_ms'] for x in rows if 'runtime_ms' in x]; errors=[x for x in rows if x.get('status')!='ok']; pairs=[x for x in rows if x.get('actual') is not None and x.get('prediction') is not None]
    return {'requests':len(rows),'errors':len(errors),'p95_runtime_ms':float(np.percentile(times,95)) if times else None,'observed_mae':float(np.mean([abs(x['actual']-x['prediction']) for x in pairs])) if pairs else None,'matched_actuals':len(pairs),'latency_alert':bool(times and np.percentile(times,95)>1000)}
