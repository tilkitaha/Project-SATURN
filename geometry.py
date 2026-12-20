"""Exact decimal comparisons for a straight-line, fixed-velocity screening experiment."""
from fractions import Fraction as Q
import csv,zipfile,io,math,sys,os
from pathlib import Path
from scipy.stats import chi2

def ceiling_root(x):
    assert x>=0
    a=math.isqrt(x.numerator//x.denominator)
    return a+int(a*a<x)

def radius(row,p):
    sig=[Q(row[p+'_sigma_'+i]) for i in 'rtn']
    if min(sig)<0: raise ValueError
    a,b,c=(v*v for v in sig)
    u,v,w=[Q(row[p+'_'+k])*sig[i]*sig[j] for k,i,j in [('ct_r',0,1),('cn_r',0,2),('cn_t',1,2)]]
    def det(x,y,z,t):
        return x*y*z+2*t*u*v*w-x*w*w-y*v*v-z*u*u
    if min(a*b-u*u,a*c-v*v,b*c-w*w,det(a,b,c,1))<0: raise ValueError
    lo,hi=0,ceiling_root(a+b+c)
    while lo<hi:
        m=(lo+hi)//2
        x,y,z=m*m-a,m*m-b,m*m-c
        if min(x,y,z,x*y-u*u,x*z-v*v,y*z-w*w,det(x,y,z,-1))>=0: hi=m
        else: lo=m+1
    return hi

def screen(r):
    def vec(k): return [Q(r['relative_'+k+'_'+i]) for i in 'rtn']
    x,v=vec('position'),vec('velocity')
    def dot(x,y): return sum(a*b for a,b in zip(x,y))
    d2=dot(x,x)-dot(x,v)**2/dot(v,v)
    R=Q(r['t_span'])+Q(r['c_span'])
    if R<=0: raise ValueError
    s=radius(r,'t')+radius(r,'c')
    return [int(d2>(R+k*s)**2) for k in (3,6,9)]

def run(h=2):
    with zipfile.ZipFile(Path(os.environ.get('ESA_DIR','.'))/'train_data.zip') as f:
        rows={}
        for r in csv.DictReader(io.TextIOWrapper(f.open('train_data.csv'))):
            i=r['event_id']
            if Q(r['time_to_tca'])>=h and (i not in rows or Q(r['time_to_tca'])<Q(rows[i]['time_to_tca'])): rows[i]=r
    with open(f'geometry{24*h}.csv','w') as f:
        w=csv.writer(f)
        w.writerow(['event_id','valid','k3','k6','k9'])
        for a in csv.DictReader(open(f'replay{24*h}.csv')):
            i=a['event_id']
            try: flags=screen(rows[i])
            except (ValueError,ZeroDivisionError):
                w.writerow([i,0,0,0,0]);continue
            assert flags==sorted(flags,reverse=True)
            w.writerow([i,1,*flags])
    print('conditional union bound at k=6',2*chi2.sf(36,3))
    import pandas as pd
    t=pd.read_csv(f'geometry{24*h}.csv').merge(pd.read_csv(f'replay{24*h}.csv'),validate='1:1')
    print(t.groupby(['valid','k3','k6','k9'])[['base','high']].agg(['size','sum']))
if __name__=='__main__': run(int(sys.argv[1]) if len(sys.argv)>1 else 2)
