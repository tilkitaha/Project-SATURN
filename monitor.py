"""Replay in reported time-to-approach order. No real-time transport implied."""
import os
from pathlib import Path
import pandas as pd
def replay(rows,step):
    alerts=[]
    for i,group in rows.groupby('event_id'):
        t=group.time_to_tca.tolist()
        r=group.risk.tolist()
        first=next((x for x,v in zip(t,r) if v>=-6),None)
        if first is None: continue
        j=0
        detected=None
        for tick in range(72,0,-step):
            while j<len(t) and t[j]>=tick/24: j+=1
            if j and r[j-1]>=-6:
                detected=tick
                break
        alerts.append((i,first*24,detected))
    return pd.DataFrame(alerts,columns=['event_id','first_hours','poll_hours'])
if __name__=='__main__':
    d=pd.read_csv(Path(os.environ.get('ESA_DIR','.'))/'train_data.zip',usecols=['event_id','risk','time_to_tca'])
    d=d[(d.time_to_tca>0)&(d.time_to_tca<=3)].sort_values('time_to_tca',ascending=False)
    print('events messages',d.event_id.nunique(),len(d))
    spikes=pd.read_csv('spikes72.csv')
    for s in (1,3,6,12):
        a=replay(d,s)
        ref=d[d.risk>=-6].groupby('event_id').time_to_tca.max()*24
        assert ref.equals(a.set_index('event_id').first_hours.rename('time_to_tca'))
        a['delay_hours']=a.first_hours-a.poll_hours
        assert not (a.delay_hours<0).any()
        print('step, crossings, polled hits, misses, median delay among hits',s,len(a),a.poll_hours.count(),a.poll_hours.isna().sum(),a.delay_hours.median())
        if s==6:
            a.to_csv('alerts.csv',index=False)
            print(a[a.event_id.isin(spikes.event_id)])
