#include <cmath>
#include <cassert>
#include <iostream>
#include <algorithm>
#include <complex>
int main(){constexpr double g=9.80665,eps0=8.8541878128e-12;const double pi=std::acos(-1.);int count=0;
auto near=[&](double a,double b,double e=1e-10){assert(std::abs(a-b)<=e*std::max(1.,std::max(std::abs(a),std::abs(b))));++count;};
for(double mU:{.1,1.,10.})for(double k:{.5,2.,10.})for(double Q:{.5,2.,10.}){double m=mU*1e-9,w0=std::sqrt(k/m),c=std::sqrt(k*m)/Q;for(double r:{0.,.5,1.,2.,10.}){double w=r*w0;auto h=-m*g/std::complex<double>(k-m*w*w,c*w);near(std::abs(h)*1e6,m*g/k*1e6/std::hypot(1-r*r,r/Q));if(r==0)near(std::real(h),-m*g/k);if(r==1)near(std::abs(h),Q*m*g/k);}}
for(double a:{10.,100.,1000.})for(double d:{.5,2.,5.})for(double z:{-.8,-.2,0.,.2,.8}){double x=z*d,Cp=eps0*a*1e-12/((d-x)*1e-6)*1e15,Cm=eps0*a*1e-12/((d+x)*1e-6)*1e15;near((Cp-Cm)/(Cp+Cm),x/d);double c1=eps0*10*10*(20+x)*1e-12/(d*1e-6)*1e15,c2=eps0*10*10*(20-x)*1e-12/(d*1e-6)*1e15;near((c1-c2)/(c1+c2),x/20);}
for(double delta:{-.2,-.01,0.,.01,.2})near(2.5/2.-2.5/(2.+delta),2.5*delta/(2.*(2.+delta)));
for(double tau:{.01,.1,1.,10.}){auto H=std::complex<double>(0.,1.)/std::complex<double>(1.,1.);near(std::abs(H),1/std::sqrt(2.));near(std::arg(H)*180/pi,45.);near(std::exp(-tau/tau),1/std::exp(1.));}
std::cout<<"PASS "<<count<<" C++ independent analytic checks; educational scope only\n";}
