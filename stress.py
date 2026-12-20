from geometry import *
import pandas as pd
def summarize(h):
    x=pd.read_csv(f'replay{h}.csv').merge(pd.read_csv(f'geometry{h}.csv'),validate='1:1')
    assert len(x)==(8287 if h==48 else 7741)
    print('hours',h)
    for k in ['k3','k6','k9']:
        m=x[k].astype(bool)
        print(k,'separated',sum(m),'above early threshold',sum(m&x.base),'above final threshold',sum(m&x.high))
        if (m&x.high).any(): print(x.loc[m&x.high,'event_id'].tolist())
    print('missions',x.mission.nunique())
    x.groupby('mission').agg(events=('event_id','size'),high=('high','sum'),separated=('k6','sum')).to_csv(f'missions{h}.csv')
if __name__=='__main__':
    d=pd.read_csv('blind.csv')
    rows={}
    with open(Path(os.environ.get('ESA_DIR','.'))/'test_data.csv') as f:
        for r in csv.DictReader(f):
            i=r['event_id']
            if i not in rows or Q(r['time_to_tca'])<Q(rows[i]['time_to_tca']): rows[i]=r
    with open('geometry_blind.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['event_id','valid','k3','k6','k9'])
        for i,r in rows.items():
            try: flags=screen(r)
            except (ValueError,ZeroDivisionError):
                w.writerow([i,0,0,0,0]);continue
            w.writerow([i,1,*flags])
    x=d.merge(pd.read_csv('geometry_blind.csv'),validate='1:1')
    assert len(x)==2167
    print('blind valid',x.valid.sum(),'separated',x.k6.sum(),'early threshold overlap',sum((x.latest>=-6)&(x.k6==1)))
    for h in [48,72]: summarize(h)
