import hashlib, tempfile, os
import numpy as np, pandas as pd, mlflow, mlflow.sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, accuracy_score
rng=np.random.default_rng(42); n=3000
x=pd.DataFrame({'quote_usd':rng.uniform(80,500,n),'hours_since_quote':rng.uniform(0,168,n),'followups':rng.integers(0,5,n),'recurring':rng.integers(0,2,n)})
z=1.5-.004*x.quote_usd-.018*x.hours_since_quote+.35*x.followups+.8*x.recurring
x['converted']=rng.binomial(1,1/(1+np.exp(-z)))
raw=x.to_csv(index=False).encode(); a,b,c,d=train_test_split(x.iloc[:,:4].values,x.converted,test_size=.25,random_state=42,stratify=x.converted)
mlflow.set_experiment('cleanlead-synthetic')
with mlflow.start_run():
    model=LogisticRegression(max_iter=1000).fit(a,c)
    mlflow.log_params({'seed':42,'rows':n,'max_iter':1000,'dataset_sha256':hashlib.sha256(raw).hexdigest(),'source':'synthetic'})
    mlflow.log_metrics({'auc':roc_auc_score(d,model.predict_proba(b)[:,1]),'accuracy':accuracy_score(d,model.predict(b))})
    with tempfile.TemporaryDirectory() as t:
        path=os.path.join(t,'dataset.csv'); open(path,'wb').write(raw); mlflow.log_artifact(path)
    info=mlflow.sklearn.log_model(model,'model',registered_model_name='CleanLead')
    client=mlflow.MlflowClient(); versions=client.search_model_versions("name='CleanLead'"); version=max(versions,key=lambda v:int(v.version)); client.set_registered_model_alias('CleanLead','champion',version.version)
