"""Independent Python/NumPy check of exact FAB04 JavaScript outputs.
Analytic SI and least-squares comparisons; no measured process validation.
"""
import json,math,subprocess,pathlib,cmath
import numpy as np
root=pathlib.Path(__file__).resolve().parents[1]
code=r"""
import * as m from './src/models.mjs';
let d={osc:[],mech:[],gap:[],comb:[],bridge:[],piezo:[],hp:[],cal:[]};
for(let mass of [.01,.1,1,10])for(let k of [.05,.5,2,10])for(let q of [.3,.5,2,10]){
  let o=m.oscillator(mass,k,q);d.osc.push({mass,k,q,o});
  for(let a of [0,.1,1,5])for(let r of [0,.1,.5,1,2,10])d.mech.push({mass,k,q,a,r,f:r*o.f0Hz,static:m.staticDeflection(a,mass,k),v:m.baseResponse(r*o.f0Hz,a,mass,k,q)});
}
for(let area of [10,100,1000])for(let gap of [.5,1,5])for(let er of [1,3.9])for(let t of [-.8,-.1,0,.1,.8])d.gap.push({area,gap,er,t,v:m.differentialGap(t*gap,gap,area,er)});
for(let overlap of [2,10,20])for(let gap of [.5,1,3])for(let th of [2,10])for(let pairs of [1,10,50])for(let t of [-.8,-.1,0,.1,.8])d.comb.push({overlap,gap,th,pairs,t,v:m.combOverlap(t*overlap,overlap,gap,th,pairs)});
for(let gf of [-40,2,100])for(let strain of [-1000,-100,0,100,1000])for(let r of [100,1000])d.bridge.push({gf,strain,r,v:m.piezoresistive(gf,strain,r,2.5)});
for(let q of [-20,2,300])for(let f of [-50,0,100])for(let c of [2,10,100])for(let R of [.5,1,10])for(let t of [0,.001,.05,1])d.piezo.push({q,f,c,R,t,v:m.piezoCharge(q,f,c,R,t)});
for(let c of [2,10,100])for(let R of [.5,1,10])for(let f of [0,.01,1,100,10000])d.hp.push({c,R,f,v:m.piezoHighpass(f,R,c)});
for(let gain of [.85,1,1.12])for(let offset of [-.2,0,.05])for(let cross of [-.1,0,.1])for(let noise of [0,.02])d.cal.push({gain,offset,cross,noise,...m.calibrationGrid(gain,offset,cross,noise)});
console.log(JSON.stringify(d));
"""
data=json.loads(subprocess.run(['node','--input-type=module','-e',code],cwd=root,capture_output=True,text=True,check=True).stdout)
n=0
def near(a,b,label,rtol=1e-9,atol=1e-12):
 global n
 if not math.isclose(a,b,rel_tol=rtol,abs_tol=atol):raise AssertionError((label,a,b))
 n+=1
g=9.80665;eps=8.8541878128e-12;pi=math.pi
for d in data['osc']:
 m=d['mass']*1e-9;w=math.sqrt(d['k']/m);c=math.sqrt(m*d['k'])/d['q'];v=d['o']
 near(v['massKg'],m,'mass');near(v['omega0'],w,'w0');near(v['f0Hz'],w/(2*pi),'f0');near(v['cNsPerM'],c,'c');near(v['zeta'],c/(2*math.sqrt(m*d['k'])),'zeta')
for d in data['mech']:
 m=d['mass']*1e-9;k=d['k'];omega=2*pi*d['f'];c=math.sqrt(m*k)/d['q'];a=d['a']*g;v=d['v'];H=1/complex(k-m*omega**2,c*omega)
 near(d['static'],-m*a/k*1e6,'static x');near(v['amplitudeUm'],abs(H)*m*a*1e6,'complex response amplitude');near(v['phaseDeg'],math.degrees(cmath.phase(H)),'complex response phase')
 phase=math.radians(v['phaseToAccelerationDeg']);reference=-H/abs(H);near(math.cos(phase),reference.real,'phase rel acceleration real');near(math.sin(phase),reference.imag,'phase imag')
for d in data['gap']:
 x=d['t']*d['gap']*1e-6;g0=d['gap']*1e-6;A=d['area']*1e-12;v=d['v'];ep=eps*d['er'];cp=ep*A/(g0-x)*1e15;cm=ep*A/(g0+x)*1e15
 near(v['cPlusFf'],cp,'gap+');near(v['cMinusFf'],cm,'gap-');near(v['deltaFf'],cp-cm,'gap delta');near(v['sensitivityFfPerUm'],ep*A*((g0-x)**-2+(g0+x)**-2)*1e9,'gap derivative SI');near(v['normalized'],x/g0,'gap norm')
for d in data['comb']:
 x=d['t']*d['overlap'];N=d['pairs'];w=d['th']*1e-6;gap=d['gap']*1e-6;cp=eps*N*w*(d['overlap']+x)*1e-6/gap*1e15;cm=eps*N*w*(d['overlap']-x)*1e-6/gap*1e15;v=d['v']
 near(v['cPlusFf'],cp,'comb+');near(v['cMinusFf'],cm,'comb-');near(v['deltaFf'],cp-cm,'comb delta');near(v['totalFf'],cp+cm,'comb total')
for d in data['bridge']:
 delta=d['gf']*d['strain']*1e-6;R=d['r'];expected=2.5*R/(2*R)-2.5*R/(R+R*(1+delta));v=d['v'];near(v['bridgeV'],expected,'exact divider');near(v['deltaROhm'],R*delta,'resistance')
for d in data['piezo']:
 charge=d['q']*1e-12*d['f']*1e-6;C=d['c']*1e-12;R=d['R']*1e9;tau=R*C;v=d['v'];near(v['chargePc'],charge*1e12,'piezo charge');near(v['initialV'],charge/C,'piezo initial');near(v['tauS'],tau,'leakage time');near(v['decayedV'],charge/C*math.exp(-d['t']/tau),'piezo decay')
for d in data['hp']:
 tau=d['R']*1e9*d['c']*1e-12;j=1j*2*pi*d['f']*tau;H=j/(1+j);v=d['v'];near(v['gain'],abs(H),'complex highpass gain');near(v['cornerHz'],1/(2*pi*tau),'corner')
 if d['f']>0:near(v['phaseDeg'],math.degrees(cmath.phase(H)),'complex highpass phase')
for d in data['cal']:
 X=np.array([[r['inputG'],1,r['otherG']] for r in d['samples']]);y=np.array([r['outputG'] for r in d['samples']]);a,_,rank,_=np.linalg.lstsq(X,y,rcond=None);assert rank==3;v=d['fit'];near(v['gain'],a[0],'lstsq gain');near(v['offsetG'],a[1],'offset');near(v['cross'],a[2],'cross');near(v['rmsG'],np.sqrt(np.mean((X@a-y)**2)),'lstsq residual')
print(json.dumps({'checks':n,'errors':0,'scope':'Independent complex transfer-function, SI dimensional and NumPy least-squares comparison against exact JS educational models'}))
