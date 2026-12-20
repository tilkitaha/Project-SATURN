"""Research replay only. Never use as a flight or manoeuvre recommendation."""
import hashlib, urllib.request, os
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
from sklearn.metrics import average_precision_score
from scipy.stats import binomtest

def load():
    for line in Path('hashes').read_text().splitlines():
        digest,name=line.split()
        path=Path(os.environ.get('ESA_DIR','.'))/name
        if not path.exists():
            urllib.request.urlretrieve('https://kelvins.esa.int/media/public/competitions/collision-avoidance-challenge/'+name,path)
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
        yield pd.read_csv(path)

def features(d,h):
    early=d[d.time_to_tca>=h].sort_values('time_to_tca',kind='stable')
    g=early.groupby('event_id')
    a=early.drop_duplicates('event_id').set_index('event_id').sort_index()
    cols='time_to_tca risk max_risk_estimate max_risk_scaling miss_distance relative_speed mahalanobis_distance c_obs_used c_time_lastob_end c_weighted_rms c_sigma_r c_sigma_t c_sigma_n t_sigma_r t_sigma_t t_sigma_n c_span t_span c_position_covariance_det t_position_covariance_det c_cd_area_over_mass c_h_per t_h_per'.split()
    x=a[cols].copy()
    for col in cols:
        if col.endswith("_det"):
            x[col]=np.log1p(x[col].abs())
    x['headroom']=a.max_risk_estimate-a.risk
    x['messages']=g.size()
    for c in ['risk','max_risk_estimate','miss_distance','mahalanobis_distance']:
        x[c+'_peak']=g[c].max()
        x[c+'_change']=a[c]-g[c].median()
    assert x.time_to_tca.min()>=h
    return x

def fit(x,y,z):
    return ExtraTreesClassifier(n_estimators=400,min_samples_leaf=4,max_features=.65,
            random_state=73,n_jobs=4).fit(x.fillna(-999),y).predict_proba(z.fillna(-999))[:,1]

def select(r,score,k):
    fixed=r>=-6
    extra=score[~fixed].sort_values(ascending=False,kind='stable').index[:k]
    return fixed | r.index.isin(extra)

def replay(d,h):
    x=features(d,h)
    f=d[d.time_to_tca>=0].sort_values('time_to_tca').drop_duplicates('event_id').set_index('event_id')
    f=f[(f.time_to_tca<1)&f.index.isin(x.index)].sort_index()
    x=x.loc[f.index]
    y=f.risk>=-6
    out=pd.DataFrame(dict(mission=f.mission_id,lead_days=x.time_to_tca,latest=x.risk,peak=x.risk_peak,
                          scaled=x.max_risk_estimate,final=f.risk,high=y,base=x.risk>=-6))
    for j,(i,t) in enumerate(GroupKFold(5).split(x,y,f.mission_id)):
        assert set(f.mission_id.iloc[i]).isdisjoint(f.mission_id.iloc[t])
        z=x.iloc[t]
        out.loc[z.index,'fold']=j
        out.loc[z.index,'trees']=fit(x.iloc[i],y.iloc[i],z)
        for pct in [1,2,5]:
            for c in ['latest','peak','scaled','trees']:
                out.loc[z.index,c+str(pct)]=select(z.risk,out.loc[z.index,c],len(z)*pct//100)
    assert out.trees.notna().all()
    out.to_csv('replay%d.csv'%(h*24))
    print('hours, events, positives, base flags, base hits',h*24,len(y),y.sum(),out.base.sum(),sum(y&out.base))
    for c in ['latest','peak','scaled','trees']:
        print(c,'AP',round(average_precision_score(y,out[c]),4))
        for pct in [1,2,5]:
            flag=out[c+str(pct)].astype(bool)
            assert flag[out.base].all()
            print(pct,flag.sum(),sum(flag&y))
    a,b=out.trees2.astype(bool),out.latest2.astype(bool)
    wins,losses=sum(a&~b&y),sum(b&~a&y)
    print('paired discordant positives',wins,losses,binomtest(wins,wins+losses).pvalue if wins+losses else 1)
    return x,y

if __name__=='__main__':
    d,test=load()
    assert not d.duplicated(['event_id','time_to_tca']).any()
    x,y=replay(d,2)
    z=features(test,2)
    s=pd.Series(fit(x,y,z),index=z.index)
    pd.DataFrame(dict(lead_days=z.time_to_tca,latest=z.risk,score=s,review=select(z.risk,s,len(z)*2//100))).to_csv('blind.csv')
    print('blind',len(z))
    replay(d,3)
