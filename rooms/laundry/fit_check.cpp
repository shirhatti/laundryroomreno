// Can the counter panel or back strip leave the closet as one stiff piece?
// Searches for a path that hits nothing. "NOT FOUND" means only that the search found none.
// Inches. x from the left wall, Y from the back wall. Bare panel, no steel arms, machines in place.
// The room sizes below repeat rooms/laundry/model/main.asm.txt by hand: update both once the closet is measured.
//   clang++ -O3 -o /tmp/fit rooms/laundry/fit_check.cpp
//   /tmp/fit c 1 th 32 show 1                        main panel, 1" to spare after the first tilt
//   /tmp/fit strip 1 L 71.5 D 5.75 c 0.5             back strip
//   /tmp/fit L 37 t 1.75 c 2                            half panel
// Also: W, RD closet width and depth; OW, OH opening; hall, sw 0 (no switch), mach 0, doors 0.
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <array>
#include <random>
#include <string>
#include <map>
#include <algorithm>
#include <chrono>
using namespace std; typedef array<double,3> V; typedef array<double,6> Q;
struct Box{V c,h;}; vector<Box> obs; V H; double clear_=0;
void add(double x0,double x1,double y0,double y1,double z0,double z1){obs.push_back({{(x0+x1)/2,(y0+y1)/2,(z0+z1)/2},{(x1-x0)/2,(y1-y0)/2,(z1-z0)/2}});}
void rot(const Q&q,double R[3][3]){double a=q[3],b=q[4],c=q[5];double ca=cos(a),sa=sin(a),cb=cos(b),sb=sin(b),cc=cos(c),sc=sin(c);
 // Rz(a) Ry(b) Rx(c)
 double r[3][3]={{ca*cb,ca*sb*sc-sa*cc,ca*sb*cc+sa*sc},{sa*cb,sa*sb*sc+ca*cc,sa*sb*cc-ca*sc},{-sb,cb*sc,cb*cc}};for(int i=0;i<3;i++)for(int j=0;j<3;j++)R[i][j]=r[i][j];}
bool hit(const Q&q){double R[3][3],A[3][3];rot(q,R);V h={H[0]+clear_,H[1]+clear_,H[2]+clear_};
 for(int i=0;i<3;i++)for(int j=0;j<3;j++)A[i][j]=fabs(R[i][j])+1e-9;
 for(auto&o:obs){double t[3]={q[0]-o.c[0],q[1]-o.c[1],q[2]-o.c[2]};bool sep=false;
  for(int i=0;i<3&&!sep;i++)if(fabs(t[i])>=o.h[i]+h[0]*A[i][0]+h[1]*A[i][1]+h[2]*A[i][2])sep=true;
  for(int j=0;j<3&&!sep;j++)if(fabs(t[0]*R[0][j]+t[1]*R[1][j]+t[2]*R[2][j])>=h[j]+o.h[0]*A[0][j]+o.h[1]*A[1][j]+o.h[2]*A[2][j])sep=true;
  for(int i=0;i<3&&!sep;i++)for(int j=0;j<3&&!sep;j++){int i1=(i+1)%3,i2=(i+2)%3,j1=(j+1)%3,j2=(j+2)%3;
   if(fabs(t[i2]*R[i1][j]-t[i1]*R[i2][j])>=o.h[i1]*A[i2][j]+o.h[i2]*A[i1][j]+h[j1]*A[i][j2]+h[j2]*A[i][j1])sep=true;}
  if(!sep)return true;}
 return false;}
double rad(){return sqrt(H[0]*H[0]+H[1]*H[1]+H[2]*H[2]);}
double dist(const Q&a,const Q&b){double s=0,r=0;for(int i=0;i<3;i++)s+=(a[i]-b[i])*(a[i]-b[i]);for(int i=3;i<6;i++)r+=fabs(a[i]-b[i]);return sqrt(s)+r*rad();}// bounds any point's travel
Q lerp(const Q&a,const Q&b,double t){Q q;for(int i=0;i<6;i++)q[i]=a[i]+(b[i]-a[i])*t;return q;}
bool freeEdge(const Q&a,const Q&b,double step){int n=max(1,(int)ceil(dist(a,b)/step));for(int k=1;k<=n;k++)if(hit(lerp(a,b,(double)k/n)))return false;return true;}
struct T{vector<Q>q;vector<int>p;};
int main(int c,char**v){map<string,double>o;for(int i=1;i+1<c;i+=2)o[v[i]]=atof(v[i+1]);auto g=[&](const char*k,double d){return o.count(k)?o[k]:d;};
 double L=g("L",71.875),D=g("D",28),t=g("t",2),W=g("W",72),OW=g("OW",60),OH=g("OH",80),HALL=g("hall",42),RD=g("RD",64);clear_=g("c",.25);bool strip=g("strip",0),doors=g("doors",1),mach=g("mach",1),upper=g("upper",1),wire=g("wire",1);double sec=g("sec",40);int seed=g("seed",1);
 const double B=200;double x1=W,j0=(W-OW)/2,j1=W-j0,f0=RD,f1=RD+4;H={L/2,D/2,t/2};
 add(-B,0,-B,f1,-B,B);add(x1,x1+B,-B,f1,-B,B);add(-B,B+x1,-B,0,-B,B);add(-B,B+x1,-B,B*2,-B,0);add(-B,B+x1,-B,B*2,96,B);
 add(-B,j0,f0,f1,0,96);add(j1,x1+B,f0,f1,0,96);add(-B,x1+B,f0,f1,OH,96);add(-B,x1+B,f1+HALL,f1+HALL+B,-B,B);
 if(doors){double a=1.26,b=16;for(int s=0;s<2;s++){double p=j0+.53,q=j0+3.41,k=j0+4.4;if(s){p=j1-3.41;q=j1-.53;k=j1-4.4;}add(p,q,f0+a,f0+b,.5,OH-1);if(s)add(k,p,f0+13.1,f0+14.3,35.4,36.6);else add(q,k,f0+13.1,f0+14.3,35.4,36.6);}}
 if(mach){add(5,32,4,35,0,38.75);add(x1-34,x1-7,4,35,0,39);}
 add(0,1.5,0,33,40,41.5);add(x1-1.5,x1,0,33,40,41.5);
 if(upper){add(0,16.2,0,12.9,61,91);add(x1-18.1,x1,0,12.9,61,91);add(16,x1-18,8.5,9.5,79.5,80.5);}
 if(wire){add(x1-1,x1,19,33.5,45.75,69.25);add(x1-3.5,x1,18.3,29.6,70.75,85.25);}
 if(g("sw",1)){add(0,.4,RD-5.5,RD-2.5,41.7,46.3);add(0,1,RD-5.5,RD-2.5,53.7,58.3);}if(!strip){add(42,48,0,1,39.5,45);add(60.75,66.75,0,1,39.5,45);}
 double c0=clear_;Q s;double z0=41.5,y0=6+D/2;
 // scripted first moves, checked with only a hair of clearance
 clear_=0.01;auto chk=[&](const Q&a,const Q&b,const char*n){if(!freeEdge(a,b,.02)){printf("BLOCKED first move: %s\n",n);exit(0);}};
 if(strip){Q a={W/2,.125+D/2,41.5+t/2+.02,0,0,0};if(1){add(.06,W-.06,6,34,41.5,41.5+t);}
  Q b=a;b[2]=41.55+t+t/2;chk(a,b,"lift");z0=41.55+t;y0=b[1];}
 {Q a={W/2,y0,z0+t/2+.02,0,0,0};double y=strip?13.0+c0+D/2:min(13.0+c0+D/2,max(13.0+D/2,(g("sw",1)?RD-5.6:RD)-c0-D/2));Q b=a;b[1]=y;chk(a,b,"slide forward");Q p=b;double th1=g("th",20)*M_PI/180;
  if(L>W-4){for(int k=1;k<=400;k++){double th=th1*k/400;Q n=b;n[4]=th;double wx=L*cos(th)+t*sin(th),wz=L*sin(th)+t*cos(th);n[0]=strip?.05+wx/2:W-.05-wx/2;n[2]=z0+.02+wz/2;if(wx<W-6)n[0]=max(W/2,n[0]-0);if(!freeEdge(p,n,.02)){printf("BLOCKED tilting at %.1f deg\n",th*57.3);return 0;}p=n;}
   s=p;s[0]=(W-1)/2;s[2]+=.1+c0;chk(p,s,"shift");Q u=s;u[1]=13.0+c0+D/2;chk(s,u,"forward again");s=u;}
  else{s=b;s[2]+=.2+c0;chk(b,s,"lift");}}
 clear_=c0;if(hit(s)){printf("c=%.2f start blocked\n",c0);return 0;}
 mt19937 r(seed);uniform_real_distribution<double>U(0,1);
 Q lo={-20,2,2,-M_PI,-M_PI/2,-M_PI},hi={W+20,f1+HALL-1,94,M_PI,M_PI/2,M_PI};
 T A,Bt;A.q={s};A.p={-1};
 // goals: any pose wholly in the hall
 for(int k=0;k<4000000&&Bt.q.size()<60;k++){Q q;for(int i=0;i<6;i++)q[i]=lo[i]+(hi[i]-lo[i])*U(r);if(U(r)<.6){q[3]=0;q[4]=0;q[5]=M_PI/2+.2*(U(r)-.5);}
  double R[3][3];rot(q,R);double e=H[0]*fabs(R[1][0])+H[1]*fabs(R[1][1])+H[2]*fabs(R[1][2]);if(q[1]-e<f1+.1)continue;if(!hit(q)){Bt.q.push_back(q);Bt.p.push_back(-1);}}
 if(Bt.q.empty()){printf("c=%.2f no room to stand in the hall\n",c0);return 0;}
 auto T0=chrono::steady_clock::now();double ext=6,step=min(c0,.5);bool sw=false;long it=0;
 auto near=[&](T&t,const Q&q){int b=0;double d=1e18;for(size_t i=0;i<t.q.size();i++){double e=dist(t.q[i],q);if(e<d){d=e;b=i;}}return b;};
 while(1){it++;if((it&63)==0&&chrono::duration<double>(chrono::steady_clock::now()-T0).count()>sec){printf("c=%.2f NOT FOUND (%ld tries)\n",c0,it);return 0;}
  T&a=sw?Bt:A,&b=sw?A:Bt;Q q;for(int i=0;i<6;i++)q[i]=lo[i]+(hi[i]-lo[i])*U(r);
  int n=near(a,q);double d=dist(a.q[n],q);Q m=d>ext*3?lerp(a.q[n],q,ext*3/d):q;
  if(freeEdge(a.q[n],m,step)){a.q.push_back(m);a.p.push_back(n);int e=near(b,m);while(1){double d2=dist(b.q[e],m);Q w=d2>ext*3?lerp(b.q[e],m,ext*3/d2):m;if(!freeEdge(b.q[e],w,step))break;b.q.push_back(w);b.p.push_back(e);e=b.q.size()-1;
     if(d2<=ext*3){vector<Q>P;int i=A.q.size()-1,k=Bt.q.size()-1;if(sw){i=e;k=a.q.size()-1;}else{i=a.q.size()-1;k=e;}
      for(int z=i;z>=0;z=A.p[z])P.push_back(A.q[z]);reverse(P.begin(),P.end());for(int z=k;z>=0;z=Bt.p[z])P.push_back(Bt.q[z]);
      for(int z=0;z<3000;z++){int x=r()%P.size(),y=r()%P.size();if(x>y)swap(x,y);if(y-x<2)continue;if(freeEdge(P[x],P[y],step))P.erase(P.begin()+x+1,P.begin()+y);}
      printf("c=%.2f FOUND, %zu moves",c0,P.size()-1);if(g("show",0))for(auto&z:P)printf("\n   x%.1f y%.1f z%.1f yaw%.0f tilt%.0f roll%.0f",z[0],z[1],z[2],z[3]*57.3,z[4]*57.3,z[5]*57.3);printf("\n");return 0;}}}
  if(A.q.size()>60000||Bt.q.size()>60000){printf("c=%.2f NOT FOUND (full)\n",c0);return 0;}
  sw=!sw;}
}
