// Recovered FAB04 educational numerical kernels. Explicit SI units; no device specification,
// process qualification, manufacturing recipe or vehicle activation threshold.
export const G0=9.80665,EPS0=8.8541878128e-12;
export const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const valid=(...x)=>x.every(Number.isFinite),pos=(...x)=>valid(...x)&&x.every(v=>v>0),nn=(...x)=>valid(...x)&&x.every(v=>v>=0);
export const gravity=g=>valid(g)?g*G0:NaN;
export const phaseWrap=x=>((x+180)%360+360)%360-180;
/** mass in µg, k in N/m (not kN/m), Q=1/(2ζ), viscous model. */
export function oscillator(massUg,kNPerM,quality=5){
 if(!pos(massUg,kNPerM,quality))return{massKg:NaN,omega0:NaN,f0Hz:NaN,zeta:NaN,cNsPerM:NaN};
 let massKg=massUg*1e-9,omega0=Math.sqrt(kNPerM/massKg),zeta=1/(2*quality);
 return{massKg,omega0,f0Hz:omega0/(2*Math.PI),zeta,cNsPerM:2*zeta*massKg*omega0};
}
/** Relative proof-mass displacement µm; m x''+c x'+kx = -m a_base. */
export function staticDeflection(accelG,massUg,kNPerM){return valid(accelG)&&pos(massUg,kNPerM)?-massUg*1e-9*gravity(accelG)/kNPerM*1e6:NaN;}
/** Steady-state amplitude for nonnegative sinusoidal base acceleration. Phase relative to -a,
 * exp(+jωt). Phase to +a wrapped [-180,180); zero input transfer phase not observable. */
export function baseResponse(freqHz,accelG,massUg,kNPerM,quality=5){
 let o=oscillator(massUg,kNPerM,quality);
 if(!nn(freqHz,accelG)||!pos(o.f0Hz))return{amplitudeUm:NaN,phaseDeg:NaN,phaseToAccelerationDeg:NaN,frequencyRatio:NaN,f0Hz:NaN,zeta:NaN};
 let frequencyRatio=freqHz/o.f0Hz,r=frequencyRatio,re=1-r*r,im=2*o.zeta*r,den=Math.hypot(re,im);
 let amplitudeUm=Math.abs(staticDeflection(accelG,massUg,kNPerM))/den,phaseDeg=-Math.atan2(im,re)*180/Math.PI;
 return{amplitudeUm,phaseDeg,phaseToAccelerationDeg:phaseWrap(phaseDeg+180),frequencyRatio,f0Hz:o.f0Hz,zeta:o.zeta};
}
export function normalizedResponse(frequencyRatio,quality=5){if(!nn(frequencyRatio)||!pos(quality))return{gain:NaN,phaseDeg:NaN};let r=frequencyRatio,re=1-r*r,im=r/quality;return{gain:1/Math.hypot(re,im),phaseDeg:-Math.atan2(im,re)*180/Math.PI};}
/** Ideal parallel plates: area µm², gap µm, fF output. No fringes or back-action. */
export const parallelPlate=(areaUm2,gapUm,epsR=1)=>pos(areaUm2,gapUm,epsR)?EPS0*epsR*areaUm2*1e-12/(gapUm*1e-6)*1e15:NaN;
const badDiff=()=>({cPlusFf:NaN,cMinusFf:NaN,deltaFf:NaN,totalFf:NaN,sensitivityFfPerUm:NaN,smallSignalSensitivityFfPerUm:NaN,normalized:NaN});
/** Differential gap-closing: positive x closes plus gap; |x|<gap. No contact/pull-in prediction. */
export function differentialGap(xUm,gapUm,areaUm2,epsR=1){
 if(!valid(xUm)||!pos(gapUm,areaUm2,epsR)||Math.abs(xUm)>=gapUm)return badDiff();
 let cPlusFf=parallelPlate(areaUm2,gapUm-xUm,epsR),cMinusFf=parallelPlate(areaUm2,gapUm+xUm,epsR),deltaFf=cPlusFf-cMinusFf,totalFf=cPlusFf+cMinusFf;
 return{cPlusFf,cMinusFf,deltaFf,totalFf,sensitivityFfPerUm:cPlusFf/(gapUm-xUm)+cMinusFf/(gapUm+xUm),smallSignalSensitivityFfPerUm:2*parallelPlate(areaUm2,gapUm,epsR)/gapUm,normalized:deltaFf/totalFf};
}
/** Differential sidewall overlap, fixed lateral gap; pairs=active faces per bank,
 * one face per pair; |x|<overlap. No fringe, stop or lateral instability model. */
export function combOverlap(xUm,overlapUm,gapUm,thicknessUm,pairs=10,epsR=1){
 if(!valid(xUm)||!pos(overlapUm,gapUm,thicknessUm,pairs,epsR)||!Number.isInteger(pairs)||Math.abs(xUm)>=overlapUm)return badDiff();
 let A=thicknessUm*pairs,cPlusFf=parallelPlate(A*(overlapUm+xUm),gapUm,epsR),cMinusFf=parallelPlate(A*(overlapUm-xUm),gapUm,epsR),deltaFf=cPlusFf-cMinusFf,totalFf=cPlusFf+cMinusFf,sensitivityFfPerUm=2*parallelPlate(A,gapUm,epsR);
 return{cPlusFf,cMinusFf,deltaFf,totalFf,sensitivityFfPerUm,smallSignalSensitivityFfPerUm:sensitivityFfPerUm,normalized:deltaFf/totalFf};
}
/** Active upper arm R(1+δ), output reference midpoint minus active midpoint:
 * Vexc δ/[2(2+δ)], approximate Vexc δ/4; strain in microstrain. */
export function piezoresistive(gaugeFactor,strainMicro,resistanceOhm=1000,excitationV=1){
 let deltaRRatio=gaugeFactor*strainMicro*1e-6;
 if(!valid(gaugeFactor,strainMicro,excitationV)||!pos(resistanceOhm)||deltaRRatio<=-1)return{deltaRRatio:NaN,deltaROhm:NaN,bridgeV:NaN,approxBridgeV:NaN};
 return{deltaRRatio,deltaROhm:resistanceOhm*deltaRRatio,bridgeV:excitationV*deltaRRatio/(2*(2+deltaRRatio)),approxBridgeV:excitationV*deltaRRatio/4};
}
/** Ideal charge-step response Q=dF, d pC/N, F µN, C pF, R GΩ, τ=RC×1e−3 s. */
export function piezoCharge(dPcPerN,forceMicroN,capPf=10,resistanceGOhm=1,timeS=0){
 if(!valid(dPcPerN,forceMicroN)||!pos(capPf,resistanceGOhm)||!nn(timeS))return{chargePc:NaN,initialV:NaN,decayedV:NaN,tauS:NaN};
 let chargePc=dPcPerN*forceMicroN*1e-6,initialV=chargePc/capPf,tauS=resistanceGOhm*capPf*1e-3;
 return{chargePc,initialV,decayedV:initialV*Math.exp(-timeS/tauS),tauS};
}
/** H(jω)=jωτ/(1+jωτ). At DC voltage gain zero; phase=90° as limit only. */
export function piezoHighpass(freqHz,resistanceGOhm,capPf){
 if(!nn(freqHz)||!pos(resistanceGOhm,capPf))return{gain:NaN,phaseDeg:NaN,tauS:NaN,cornerHz:NaN};
 let tauS=resistanceGOhm*capPf*1e-3,x=2*Math.PI*freqHz*tauS;
 return{gain:x/Math.hypot(1,x),phaseDeg:Math.atan2(1,x)*180/Math.PI,tauS,cornerHz:1/(2*Math.PI*tauS)};
}
/** Synthetic affine calibration y=gain*x+offset+cross*other, acceleration in standard g. */
export function calibrationSample(inputG,gain=1,offsetG=0,cross=0,otherG=0){return valid(inputG,gain,offsetG,cross,otherG)?gain*inputG+offsetG+cross*otherG:NaN;}
/** Centered least squares; rank-deficient input returns NaN. */
export function fitCalibration(samples){
 const bad={gain:NaN,offsetG:NaN,cross:NaN,rmsG:NaN};
 if(!Array.isArray(samples)||samples.length<3||!samples.every(s=>valid(s.inputG,s.otherG,s.outputG)))return bad;
 let n=samples.length,mean=k=>samples.reduce((a,q)=>a+q[k],0)/n,mx=mean('inputG'),mz=mean('otherG'),my=mean('outputG');
 let sxx=0,szz=0,sxz=0,sxy=0,szy=0;
 for(let q of samples){let x=q.inputG-mx,z=q.otherG-mz,y=q.outputG-my;sxx+=x*x;szz+=z*z;sxz+=x*z;sxy+=x*y;szy+=z*y;}
 let det=sxx*szz-sxz*sxz;if(!pos(sxx,szz,det)||det<=1e-12*sxx*szz)return bad;
 let gain=(sxy*szz-szy*sxz)/det,cross=(szy*sxx-sxy*sxz)/det,offsetG=my-gain*mx-cross*mz,rmsG=Math.sqrt(samples.reduce((a,q)=>a+(q.outputG-calibrationSample(q.inputG,gain,offsetG,cross,q.otherG))**2,0)/n);
 return{gain,offsetG,cross,rmsG};
}
/** Repeatable synthetic noise, not a physical device noise model. */
export function calibrationGrid(gain=1,offsetG=0,cross=0,noiseG=0,limitG=2){
 if(!valid(gain,offsetG,cross)||!nn(noiseG)||!pos(limitG))return{samples:[],fit:fitCalibration([])};
 let samples=[];for(let x of [-limitG,-limitG/2,0,limitG/2,limitG])for(let z of [-1,0,1]){let i=samples.length,outputG=calibrationSample(x,gain,offsetG,cross,z)+noiseG*Math.sin(i*2.399963229728653);samples.push({inputG:x,otherG:z,outputG});}
 return{samples,fit:fitCalibration(samples)};
}
