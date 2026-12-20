import os
import pandas as pd
from pathlib import Path
from scipy.stats import beta
d=pd.read_csv(Path(os.environ.get('ESA_DIR','.'))/'train_data.zip',usecols=['event_id','risk','time_to_tca'])
for h in (48,72):
    a=pd.read_csv(f'replay{h}.csv').merge(pd.read_csv(f'geometry{h}.csv'),validate='1:1')
    post=d[(d.time_to_tca>=0)&(d.time_to_tca<h/24)]
    a['max_later']=a.event_id.map(post.groupby('event_id').risk.max())
    a['later']=a.max_later>=-6
    print(h,len(a),sum(a.later))
    for k in ['k3','k6','k9']:
        m=a[k]==1
        print(k,sum(m),sum(a.later&m),sum(a.high&m))
    print('one-sided 95% independent zero-count upper bounds, conditional on separated and high respectively',*[beta.ppf(.95,1,n) for n in (sum(a.k6),sum(a.high))])
    a[(a.k6==1)&a.later].to_csv(f'spikes{h}.csv',index=False)
    print(a.loc[(a.k6==1)&a.later,['event_id','latest','max_later','final']].head())
