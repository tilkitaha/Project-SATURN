"""Offline demonstration. One database per source and replay window."""
import sqlite3
from decimal import Decimal
class Latch:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY, event TEXT, lead TEXT, risk TEXT);
        CREATE TABLE IF NOT EXISTS alerts(event TEXT PRIMARY KEY, triggering_id TEXT);
        """)
    def add(self,mid,event,lead,risk):
        t,p=Decimal(str(lead)),Decimal(str(risk))
        if not (mid and event and t.is_finite() and p.is_finite() and 0<t<=3 and p<=0):
            raise ValueError('invalid input or outside window')
        item=(str(mid),str(event),str(t),str(p))
        with self.db:
            row=self.db.execute('INSERT OR IGNORE INTO messages VALUES(?,?,?,?)',item)
            if not row.rowcount:
                if self.db.execute('SELECT * FROM messages WHERE id=?',(item[0],)).fetchone()!=item:
                    raise ValueError('conflicting message ID')
                return False
            if p>=-6:
                return bool(self.db.execute('INSERT OR IGNORE INTO alerts VALUES(?,?)',(item[1],item[0])).rowcount)
        return False
    def events(self):
        return {x[0] for x in self.db.execute('SELECT event FROM alerts')}
if __name__=='__main__':
    import tempfile,os
    import pandas as pd
    from pathlib import Path
    d=pd.read_csv(Path(os.environ.get('ESA_DIR','.'))/'train_data.zip',usecols=['event_id','risk','time_to_tca'])
    d=d[(d.time_to_tca>0)&(d.time_to_tca<=3)].sort_values('time_to_tca',ascending=False)
    ref=set(pd.read_csv('alerts.csv').event_id.astype(str))
    with tempfile.TemporaryDirectory() as tmp:
        for j,frame in enumerate([d,d.sample(frac=1,random_state=83)]):
            path=tmp+f'/{j}.db'
            l=Latch(path)
            count=0
            for n,row in enumerate(frame.itertuples()):
                count+=l.add(str(row.Index),str(row.event_id),row.time_to_tca,row.risk)
                if n==37000:
                    l.db.close()
                    l=Latch(path)
                if n%10==0: assert not l.add(str(row.Index),str(row.event_id),row.time_to_tca,row.risk)
            assert l.events()==ref and len(ref)==count
            l.db.close()
            print(j,len(frame),count,'restart and duplicates passed')
