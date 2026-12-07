import os, sqlite3, secrets, hashlib, json, time, hmac
from datetime import datetime, timezone
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from core import Lead, LIMITS, priority
DB=os.getenv('DB','app.db')
def db():
    c=sqlite3.connect(DB,timeout=30); c.row_factory=sqlite3.Row; return c
def init():
    with db() as c: c.executescript('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE,password TEXT,plan TEXT); CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,uid INTEGER,expires REAL); CREATE TABLE IF NOT EXISTS predictions(id INTEGER PRIMARY KEY,uid INTEGER,ts TEXT,input TEXT,output TEXT,version TEXT,actual INTEGER);')
@asynccontextmanager
async def lifespan(app):
    import mlflow, mlflow.sklearn
    init(); v=mlflow.MlflowClient().get_model_version_by_alias('CleanLead','champion'); app.state.version=v.version; app.state.model=mlflow.sklearn.load_model(f'models:/CleanLead/{v.version}'); yield
app=FastAPI(lifespan=lifespan)
class Credentials(BaseModel):
    email:str=Field(min_length=3,max_length=200)
    password:str=Field(min_length=8,max_length=200)
    plan:str='Starter'
def digest(p,s): return hashlib.scrypt(p.encode(),salt=bytes.fromhex(s),n=16384,r=8,p=1).hex()
@app.post('/register')
def register(x:Credentials):
    if x.plan not in LIMITS: raise HTTPException(400,'Invalid plan')
    s=secrets.token_hex(16)
    try:
        with db() as c: c.execute('INSERT INTO users(email,password,plan) VALUES(?,?,?)',(x.email.lower(),s+':'+digest(x.password,s),x.plan))
    except sqlite3.IntegrityError: raise HTTPException(409,'Account exists')
    return {'ok':True}
@app.post('/login')
def login(x:Credentials):
    with db() as c:
        u=c.execute('SELECT * FROM users WHERE email=?',(x.email.lower(),)).fetchone()
        if not u: raise HTTPException(401,'Invalid credentials')
        s,p=u['password'].split(':')
        if not hmac.compare_digest(p,digest(x.password,s)): raise HTTPException(401,'Invalid credentials')
        t=secrets.token_urlsafe(32); c.execute('INSERT INTO sessions VALUES(?,?,?)',(t,u['id'],time.time()+86400))
    return {'token':t}
def user(authorization:str=Header(default='')):
    with db() as c: u=c.execute('SELECT users.* FROM users JOIN sessions ON users.id=sessions.uid WHERE token=? AND expires>?',(authorization.removeprefix('Bearer '),time.time())).fetchone()
    if not u: raise HTTPException(401,'Unauthorized')
    return u
@app.post('/predict')
def predict(x:Lead,u=Depends(user)):
    ts=datetime.now(timezone.utc).isoformat(); p=float(app.state.model.predict_proba([x.vector()])[0][1]); out={'probability':p,'priority':priority(p)}
    with db() as c:
        c.execute('BEGIN IMMEDIATE'); count=c.execute('SELECT count(*) FROM predictions WHERE uid=? AND substr(ts,1,7)=?',(u['id'],ts[:7])).fetchone()[0]
        if count>=LIMITS[u['plan']]: raise HTTPException(429,'Monthly limit reached')
        c.execute('INSERT INTO predictions(uid,ts,input,output,version) VALUES(?,?,?,?,?)',(u['id'],ts,json.dumps(x.model_dump()),json.dumps(out),app.state.version))
    return out
@app.get('/history')
def history(u=Depends(user)):
    with db() as c: return [dict(r) for r in c.execute('SELECT id,ts,input,output,version,actual FROM predictions WHERE uid=? ORDER BY id DESC',(u['id'],))]
@app.post('/outcome/{id}/{actual}')
def outcome(id:int,actual:int,u=Depends(user)):
    if actual not in (0,1): raise HTTPException(400,'Invalid outcome')
    with db() as c:
        if not c.execute('UPDATE predictions SET actual=? WHERE id=? AND uid=?',(actual,id,u['id'])).rowcount: raise HTTPException(404,'Not found')
    return {'ok':True}
@app.get('/monitor')
def monitor(u=Depends(user)):
    rows=history(u); groups={}
    for r in rows: groups.setdefault(r['ts'][:10],[]).append(r)
    result=[]
    for day,rs in sorted(groups.items()):
        # Compare quote distribution to synthetic training uniform 80..500 via PSI.
        bins=[0,164,248,332,416,5001]; counts=[0]*5
        for r in rs:
            q=json.loads(r['input'])['quote_usd']; counts[next(i for i in range(5) if bins[i]<=q<bins[i+1])]+=1
        import math
        psi=sum((max(n/len(rs),.001)-.2)*math.log(max(n/len(rs),.001)/.2) for n in counts)
        labeled=[r for r in rs if r['actual'] is not None]; acc=sum((json.loads(r['output'])['probability']>=.5)==r['actual'] for r in labeled)/len(labeled) if labeled else None
        result.append({'day':day,'count':len(rs),'quote_psi':psi,'accuracy':acc,'labeled':len(labeled)})
    return result
@app.get('/',response_class=HTMLResponse)
def home(): return open('ui.html').read()
