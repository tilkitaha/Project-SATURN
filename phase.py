import pandas as pd
import numpy as np
from pathlib import Path
import os
d=pd.read_csv(Path(os.environ.get('ESA_DIR','.'))/'train_data.zip',usecols=['event_id','risk','time_to_tca'])
d=d[(d.time_to_tca>0)&(d.time_to_tca<=3)].sort_values('time_to_tca',ascending=False)
d=d[d.event_id.isin(d.loc[d.risk>=-6,'event_id'])]
groups=[(-g.time_to_tca.values*24,g.risk.values) for _,g in d.groupby('event_id')]
rows=[]
for step in (1,3,6,12):
    for offset in range(0,step*60,5):
        ticks=np.arange(-72+offset/60,0,step)
        hits=last=0
        for t,r in groups:
            j=t.searchsorted(ticks,side='right')-1
            if (r[j[j>=0]]>=-6).any(): hits+=1
            elif t[r>=-6][0]>ticks[-1]: last+=1
        rows.append([step,offset,len(groups)-hits,last,len(groups)-hits-last])
a=pd.DataFrame(rows,columns=['hours','offset_minutes','missed','after_last_poll','other'])
a.to_csv('phase.csv',index=False)
print(a.groupby('hours').missed.agg(['min','median','max']))
print(a[a.offset_minutes==0])
