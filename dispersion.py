"""Reproducible toy stress test. Same force law, separate RK4 integration."""
import json
import numpy as np
from planner import GRID, END, LIMIT, rhs, fuel, choose


def run(n=128, dt=2, seed=2026):
    if n<1 or dt<=0 or END%dt:
        raise ValueError('invalid ensemble size or step')
    with open('simulation.json') as f:
        case=json.load(f)
    rng=np.random.default_rng(seed)
    base=np.array([case['initial'],case['objects']['primary'],case['objects']['secondary']])
    states=base+rng.normal(size=(n+1,3,6))*[5,5,5,.002,.002,.002]
    states[0]=base
    density=rng.uniform(.5,2.,(n+1,1))
    density[0]=1.
    scale=rng.normal(1.,.02,(n+1,1))
    scale[0]=1.
    candidates=np.repeat(states[:,:1,:],len(GRID),axis=1)
    vel=candidates[:,:,3:]
    vel+=vel/np.linalg.norm(vel,axis=2,keepdims=True)*(scale*np.array(GRID))[:,:,None]
    x=np.concatenate([candidates,states[:,1:]],axis=1).transpose(2,0,1).copy()

    def f(z):
        return np.array(rhs(0,z,density))
    def rel(z):
        return z[:3,:,:-2,None]-z[:3,:,None,-2:]
    best=np.full((n+1,len(GRID),2),np.inf)
    for _ in range(int(END/dt)):
        k1=f(x)
        k2=f(x+dt*k1/2)
        k3=f(x+dt*k2/2)
        k4=f(x+dt*k3)
        y=x+dt*(k1+2*k2+2*k3+k4)/6
        p=rel(x)
        d=rel(y)-p
        fraction=np.clip(-(p*d).sum(axis=0)/np.maximum((d*d).sum(axis=0),1e-30),0.,1.)
        best=np.minimum(best,np.sum((p+fraction*d)**2,axis=0))
        x=y
    best=np.sqrt(best)
    margin=30*dt**2/8
    results=[]
    for i,dv in enumerate(GRID):
        lows=best[1:,i].min(axis=1)-margin
        nominal=case['runs'][1][i]
        assert nominal['dv']==dv
        discrepancy=max(abs(best[0,i,j]-nominal['checks'][name][1])
                        for j,name in enumerate(['primary','secondary']))
        assert discrepancy<=margin+.2
        results.append(dict(dv=dv,fuel_g=1000*fuel(dv),observed_under_limit=int(
            (best[1:,i].min(axis=1)<LIMIT).sum()),below_with_margin=int((lows<LIMIT).sum()),
            min_chord_m=float(lows.min()+margin),nominal_difference_m=float(discrepancy),
            passed=bool(lows.min()>=LIMIT and case['robust'][i]['passed'])))
    return dict(n=n,seed=seed,step_s=dt,margin_m=margin,results=results,selected=choose(results))


if __name__=='__main__':
    print(json.dumps(run(),indent=2,allow_nan=False))
