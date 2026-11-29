import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ingestion import ingest
from model import train

def run(folder,models='models',reports='reports'):
    d=ingest(folder); out=Path(reports); out.mkdir(parents=True,exist_ok=True)
    d.groupby(['date','country']).revenue.sum().unstack().plot(figsize=(10,4),title='Daily revenue by market'); plt.ylabel('Revenue (dataset units)'); plt.tight_layout(); plt.savefig(out/'eda_revenue.png'); plt.close()
    m=train(d,models); m.to_csv(out/'metrics.csv',index=False)
    m.pivot(index='country',columns='model',values='rmse').plot.bar(figsize=(10,5),title='Chronological holdout: one-step RMSE vs baseline'); plt.ylabel('RMSE (lower is better)'); plt.xticks(rotation=0); plt.tight_layout(); plt.savefig(out/'baseline_comparison.png'); plt.close(); print(m.to_string(index=False))
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--data',default='data/demo'); a=p.parse_args(); run(a.data)
