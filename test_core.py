import pytest
from core import Lead,priority
from fastapi.testclient import TestClient
import app as a
@pytest.mark.parametrize('p,w',[(0,'Low'),(.39,'Low'),(.4,'Medium'),(.69,'Medium'),(.7,'High'),(1,'High')])
def test_priority(p,w): assert priority(p)==w
@pytest.mark.parametrize('field,value',[('quote_usd',0),('hours_since_quote',-1),('followups',21),('recurring',2),('quote_usd',float('nan'))])
def test_invalid(field,value):
    x=dict(quote_usd=100,hours_since_quote=1,followups=0,recurring=1); x[field]=value
    with pytest.raises(ValueError): Lead(**x)
def test_isolation_and_limit(tmp_path,monkeypatch):
    monkeypatch.setattr(a,'DB',str(tmp_path/'test.db')); a.init()
    class Model:
        def predict_proba(self,x): return [[.2,.8]]
    a.app.state.model=Model(); a.app.state.version='test'; monkeypatch.setitem(a.LIMITS,'Starter',1)
    c=TestClient(a.app)
    def account(email):
        x={'email':email,'password':'password123'}; assert c.post('/register',json=x).status_code==200; return {'Authorization':'Bearer '+c.post('/login',json=x).json()['token']}
    one=account('a@test.com'); two=account('b@test.com'); x=dict(quote_usd=100,hours_since_quote=1,followups=0,recurring=1)
    assert c.post('/predict',json=x,headers=one).status_code==200
    assert c.post('/predict',json=x,headers=one).status_code==429
    assert c.get('/history',headers=two).json()==[]
    id=c.get('/history',headers=one).json()[0]['id']; assert c.post(f'/outcome/{id}/1',headers=two).status_code==404
    assert c.post('/predict',json=x,headers=two).status_code==200
