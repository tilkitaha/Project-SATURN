"""Offline synthetic LEO experiment. SI units, Earth-centred inertial axes.
Never use these toy force and uncertainty models to command a vehicle.
"""
import json
import numpy as np
from scipy.integrate import solve_ivp

MU, R, J2, OMEGA = 3.986004418e14, 6378137., 1.08263e-3, 7.292115e-5
END = 10800.
GRID = (0., .01, -.01, .02, -.02, .04, -.04, .08, -.08, .16, -.16)
LIMIT = 150.  # illustrative total separation threshold, metres


def rhs(t, state, density=1., j2=J2, area_cd_mass=.02):
    x,y,z,u,v,w = state
    r2 = x*x+y*y+z*z
    r = np.sqrt(r2)
    a = -MU/(r2*r)
    b = 1.5*j2*(R/r)**2
    q = 5*z*z/r2
    # Air co-rotates with Earth. Illustrative density at 400 km and scale height.
    rho = density*4e-12*np.exp(-(r-R-400000.)/60000.)
    U,V = u+OMEGA*y, v-OMEGA*x
    drag = -.5*area_cd_mass*rho*np.sqrt(U*U+V*V+w*w)
    return (u,v,w,a*x*(1+b*(1-q))+drag*U,
            a*y*(1+b*(1-q))+drag*V,a*z*(1+b*(3-q))+drag*w)


def orbit(state, duration=END, density=1., j2=J2, step=120., area_cd_mass=.02):
    if not np.isfinite(state).all() or duration==0 or density<0 or not np.isfinite(area_cd_mass) or area_cd_mass<0:
        raise ValueError('invalid simulation input')
    sol=solve_ivp(rhs,(0.,duration),state,args=(density,j2,area_cd_mass),method='DOP853',
                  max_step=step,rtol=2e-12,atol=1e-8,dense_output=True)
    if not sol.success or np.min(np.linalg.norm(sol.y[:3],axis=0)) < R+200000:
        raise ValueError('integration failed or below model altitude')
    return sol.sol


def closest(a,b,end=END,step=60.,tol=.1):
    """Bracket minimum range using chord error A*h²/8 for assumed relative
    acceleration <=30 m/s². Numerical propagation error is separate."""
    if step<=0 or tol<=0 or end<=0:
        raise ValueError('invalid search')
    def rel(t):
        return a(t)[:3]-b(t)[:3]
    t=np.linspace(0,end,int(np.ceil(end/step))+1)
    p=rel(t)
    ranges=np.linalg.norm(p,axis=0)
    j=ranges.argmin()
    best,when=float(ranges[j]),float(t[j])
    lo,hi=t[:-1],t[1:]
    x,y=p[:,:-1],p[:,1:]
    for _ in range(40):
        d=y-x
        s=np.clip(-(x*d).sum(axis=0)/np.maximum((d*d).sum(axis=0),1e-30),0,1)
        lower=np.linalg.norm(x+d*s,axis=0)-30*(hi-lo)**2/8
        keep=lower<best-tol
        if not keep.any():
            return max(0.,best-tol),best,when
        lo,hi,x,y=lo[keep],hi[keep],x[:,keep],y[:,keep]
        mid=(lo+hi)/2
        m=rel(mid)
        r=np.linalg.norm(m,axis=0)
        j=r.argmin()
        if r[j]<best:
            best,when=float(r[j]),float(mid[j])
        lo,hi=np.r_[lo,mid],np.r_[mid,hi]
        x,y=np.c_[x,m],np.c_[m,y]
    raise ArithmeticError('range refinement did not converge')


def fuel(dv,mass=500.,isp=220.):
    if mass<=0 or isp<=0:
        raise ValueError('invalid propulsion parameters')
    return float(-mass*np.expm1(-abs(dv)/(9.80665*isp)))


def burn(state,dv):
    y=np.array(state,dtype=float)
    y[3:]+=dv*y[3:]/np.linalg.norm(y[3:])
    return y


def crossing(path,t,angle):
    y=path(t).copy()
    v=y[3:].copy()
    normal=np.cross(y[:3],v)
    y[3:]=v*np.cos(angle)+normal*(np.linalg.norm(v)*np.sin(angle)/np.linalg.norm(normal))
    return orbit(y,-t)(-t)


def fixture():
    r=R+400000
    y=np.array([r,0.,0.,0.,np.sqrt(MU/r),0.])
    primary=crossing(orbit(y),4703.23,1.25)
    secondary=crossing(orbit(burn(y,.02)),8537.87,1.1)
    return y,{'primary':primary,'secondary':secondary}


def evaluate(y,objects,density=1.,grid=GRID,step=120.,spacing=60.,tol=.1,*,duration=END,j2=J2):
    if not objects or not all(np.isfinite(grid)):
        raise ValueError('missing objects or invalid candidates')
    if not np.isfinite([duration,j2,density]).all() or duration<=0:
        raise ValueError('invalid model or time horizon')
    model=dict(duration=duration,density=density,step=step,j2=j2)
    tracks={name:orbit(z,**model) for name,z in objects.items()}
    rows=[]
    for dv in grid:
        path=orbit(burn(y,dv),**model)
        checks={name:closest(path,tr,end=duration,step=spacing,tol=tol) for name,tr in tracks.items()}
        rows.append(dict(dv=dv,fuel_g=1000*fuel(dv),checks=checks,
                         passed=all(v[0]>=LIMIT for v in checks.values())))
    return rows


def choose(rows):
    return min((r for r in rows if r['passed']),key=lambda r:r['fuel_g'],default=None)


def experiment():
    y,obj=fixture()
    scenarios=[evaluate(y,obj,d) for d in (.5,1.,2.)]
    robust=[dict(group[1],worst_m=min(c[0] for r in group for c in r['checks'].values()),
                 passed=all(r['passed'] for r in group)) for group in zip(*scenarios)]
    result=dict(initial=y.tolist(),objects={k:v.tolist() for k,v in obj.items()},
                density_factors=[.5,1.,2.],runs=scenarios,robust=robust,selected=choose(robust))
    return result


def execution_sweep(y, objects, grid=GRID, scales=(.98, 1., 1.02), **options):
    """Rank nominal fuel costs subject to every sampled execution factor."""
    grid, scales = tuple(grid), tuple(scales)
    if not grid or not scales or not np.isfinite(scales).all() or min(scales) <= 0:
        raise ValueError("empty grid or invalid execution factors")
    trials = [evaluate(y, objects, grid=[dv*s for dv in grid], **options) for s in scales]
    return [dict(dv=dv, fuel_g=1000*fuel(dv),
                 passed=all(row["passed"] for row in group),
                 lower_m=[min(v[0] for v in row["checks"].values()) for row in group])
            for dv, group in zip(grid, zip(*trials))]


if __name__=='__main__':
    print(json.dumps(experiment(),indent=2,allow_nan=False))
