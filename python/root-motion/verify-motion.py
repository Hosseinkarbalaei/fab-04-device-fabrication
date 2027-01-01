"""Independent numerical audit for the two original educational MEMS films.
Numbers are assumptions, not sensor measurements. The JS clips use analytic solutions;
this independent Python solves the differential equation using RK4 and compares complex
frequency response and direct capacitance against closed forms. No fabrication parameters.
"""
import math,json,numpy as np
from pathlib import Path
G=9.80665;f0=1000.;om=2*math.pi*f0;ss=-G/om**2;eps0=8.8541878128e-12;A=2000e-12;gap=2e-6;c0=eps0*A/gap
# independent RK4 in SI, analytic film solution computed separately.
def exact(t,z):
    wd=om*math.sqrt(1-z*z)
    return ss*(1-np.exp(-z*om*t)*(np.cos(wd*t)+z*om/wd*np.sin(wd*t)))
def solve(z,dt=1e-7,end=.005):
    n=round(end/dt);out=np.empty((n+1,2));out[0]=0
    def fun(v):return np.array([v[1],-2*z*om*v[1]-om**2*v[0]-G])
    for i in range(n):
        q=out[i];k1=fun(q);k2=fun(q+dt*k1/2);k3=fun(q+dt*k2/2);k4=fun(q+dt*k3);out[i+1]=q+dt*(k1+2*k2+2*k3+k4)/6
    return np.linspace(0,end,n+1),out[:,0]
checks=[];maxerrs={}
for z in [.2,.35,.7]:
    t,y=solve(z);err=float(np.max(np.abs(y-exact(t,z))));maxerrs[str(z)]=err;assert err<2e-14,(z,err)
    checks.append({'quantity':'response','zeta':z,'samples':len(t),'max_abs_m':err})
rs=np.linspace(0,3,30001)
for z in [.2,.7]:
    H=-1/(om**2-(rs*om)**2+1j*2*z*om*(rs*om));mag=np.abs(H)*om**2;expected=1/np.sqrt((1-rs**2)**2+(2*z*rs)**2);err=float(np.max(np.abs(mag-expected)));assert err<1e-12;checks.append({'quantity':'frequency','zeta':z,'samples':len(rs),'max_abs':err})
xs=np.linspace(-.6e-6,.6e-6,20001);p=eps0*A/(gap-xs);n=eps0*A/(gap+xs);ratio=(p-n)/(p+n);err=float(np.max(np.abs(ratio-xs/gap)));assert err<1e-12
assert abs(c0*1e15-8.8541878128)<1e-10;assert np.all(np.diff(p)>0) and np.all(np.diff(n)<0);assert abs(float((p[len(xs)//2]-n[len(xs)//2])))<1e-28
checks.append({'quantity':'gap capacitance ratio','samples':len(xs),'max_abs':err,'C0_fF':c0*1e15,'Cplus_at_0.6um_fF':float(p[-1]*1e15),'Cminus_at_0.6um_fF':float(n[-1]*1e15)})
result={'assumed':{'f0_Hz':f0,'a_m_s2':G,'A_um2':2000,'gap_um':2,'x_steady_um':ss*1e6},'checks':checks,'total_samples':sum(x['samples'] for x in checks),'note':'Generic educational small-signal ideal geometry. Motion geometry and timeline exaggerated. No measured data or industrial recipe.'}
print(json.dumps(result,indent=2));Path(__file__).with_name('verification.json').write_text(json.dumps(result,indent=2))
