from pathlib import Path
import json,datetime

def log(path,**fields):
    p=Path(path); p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('a') as f: f.write(json.dumps({'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),**fields})+'\n')

def read(path):
    p=Path(path); return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []
