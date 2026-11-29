import unittest,tempfile
from pathlib import Path
from fastapi.testclient import TestClient
import joblib
from generate_demo import generate
from ingestion import ingest
from model import train,predict
from app import create_app
from logger import log,read
from monitoring import monitor
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(); cls.root=Path(cls.tmp.name); generate(cls.root/'data'); cls.data=ingest(cls.root/'data'); cls.metrics=train(cls.data,cls.root/'models'); cls.path=cls.root/'models/models.joblib'; cls.logs=cls.root/'logs/test.jsonl'; cls.client=TestClient(create_app(str(cls.path),str(cls.logs)))
    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()
    def test_ingestion(self): self.assertEqual(len(self.data),1650)
    def test_model(self): self.assertGreaterEqual(predict(joblib.load(self.path),'Singapore','2021-07-04'),0)
    def test_comparison(self): self.assertEqual(len(self.metrics),16)
    def test_country_api(self): self.assertEqual(self.client.post('/predict',json={'country':'Singapore','date':'2021-07-04'}).status_code,200)
    def test_all_api(self): self.assertEqual(self.client.post('/predict',json={'country':'all','date':'2021-07-04'}).status_code,200)
    def test_invalid_country(self): self.assertEqual(self.client.post('/predict',json={'country':'unknown','date':'2021-07-04'}).status_code,400)
    def test_invalid_date(self): self.assertEqual(self.client.post('/predict',json={'date':'bad'}).status_code,422)
    def test_logging(self):
        p=self.root/'isolated.jsonl'; log(p,status='ok',runtime_ms=4,prediction=10,actual=12); self.assertIn('timestamp',read(p)[0]); self.assertEqual(monitor(p)['observed_mae'],2)
    def test_monitor_api(self): self.assertIn('requests',self.client.get('/monitor').json())
