#pragma once
#include <cmath>
#include <vector>
#include <algorithm>
#include <cstdint>
#include <cstring>
using namespace std;
using F=float;
using B=unsigned char;
const F PI=3.14159265f,T=2*PI;
F sq(F a){return a*a;}
F sat(F x){return max(0.f,min(1.f,x));}
F sm(F a,F b,F x){F r=sat((x-a)/(b-a));return r*r*(3-2*r);}
F ga(F x){return expf(-x*x);}
F mix(F a,F b,F f){return a+(b-a)*f;}
F hsh(unsigned x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return (x&0xffffff)/16777216.f;}
F noise(F x){int n=(int)floorf(x);return mix(hsh(n),hsh(n+1),sm(0,1,x-n));}
F noise2(F x,F y){
 int n=(int)floorf(x),k=(int)floorf(y);unsigned a=n+32531*k;
 F u=sm(0,1,x-n),v=sm(0,1,y-k);
 return mix(mix(hsh(a),hsh(a+1),u),mix(hsh(a+32531),hsh(a+32532),u),v);
}
struct V{
 F x=0,y=0,z=0;
 V operator+(V a)const{return {x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return {x-a.x,y-a.y,z-a.z};}
 V operator*(F a)const{return {x*a,y*a,z*a};}
 V operator*(V a)const{return {x*a.x,y*a.y,z*a.z};}
 V operator/(F a)const{return (*this)*(1/a);}
 F dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 V cross(V a)const{return {y*a.z-z*a.y,z*a.x-x*a.z,x*a.y-y*a.x};}
 F len()const{return sqrtf(dot(*this));}
 V norm()const{return *this/max(.000001f,len());}
};
V X{1,0,0},Y{0,1,0},Z{0,0,1};
V mix(V a,V b,F u){return a+(b-a)*u;}
V bez(V a,V b,V c,V d,F u){F v=1-u;return a*(v*v*v)+b*(3*v*v*u)+c*(3*v*u*u)+d*(u*u*u);}
struct Pixel{F z=-5000;V n;F mat=0,o=1;};
struct Vertex{V p,n;F o;};
struct Goal{V p;F at;};

struct Studio {
 int W,H;
 F t, cam=0,ca=1,sa=0,ce=1,se=0,scale=1,base=0,off=0;
 F tilt=0,ty=0,pivot=0,light=0,ground=0,bloomPower=.127f,roughness=.16f,exposure=1;
 F cloudStart=.18f,cloudEnd=4.85f,cloudRadius=1,cloudSize=1;
 bool assemble=false;
 int metal;
 vector<Pixel> z;
 vector<Goal> goals;
 vector<V> img;

 Studio(int w,int h,F time,int material):W(w),H(h),t(time),metal(material),z(w*h),img(w*h){
  camera(0,0,.25f,.5f,.5f);
 }
 void camera(F yaw,F pitch,F zoom,F left,F height){
  cam=yaw;ca=cosf(yaw);sa=sinf(yaw);ce=cosf(pitch);se=sinf(pitch);
  scale=min(F(H),W*9.f/16)*zoom;base=H*height;off=W*left;
 }
 V rot(V v)const{
  F u=v.x*sa+v.z*ca;
  return {v.x*ca-v.z*sa,v.y*ce-u*se,v.y*se+u*ce};
 }
 V project(V v)const{
  F a=cosf(tilt),b=sinf(tilt);
  V p=rot({a*v.x-b*(v.y-pivot),b*v.x+a*(v.y-pivot)+pivot+ty,v.z});
  return {off+p.x*scale,base-p.y*scale,p.z*scale};
 }
 V normal(V n)const{return rot({cosf(tilt)*n.x-sinf(tilt)*n.y,cosf(tilt)*n.y+sinf(tilt)*n.x,n.z});}
 void tri(Vertex a,Vertex b,Vertex c,F mat){
  V u=b.p-a.p,v=c.p-a.p;
  F det=u.x*v.y-u.y*v.x;if(fabsf(det)<.0002f)return;
  F di=1/det;
  int x0=max(0,(int)floorf(min({a.p.x,b.p.x,c.p.x}))),x1=min(W-1,(int)ceilf(max({a.p.x,b.p.x,c.p.x})));
  int y0=max(0,(int)floorf(min({a.p.y,b.p.y,c.p.y}))),y1=min(H-1,(int)ceilf(max({a.p.y,b.p.y,c.p.y})));
  for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){
   F dx=i-a.p.x,dy=j-a.p.y;
   F e=(dx*v.y-dy*v.x)*di,f=(dy*u.x-dx*u.y)*di;
   if(e<-.0001f||f<-.0001f||e+f>1.0001f)continue;
   F zz=a.p.z+e*u.z+f*v.z;Pixel &px=z[j*W+i];
   if(zz>px.z){
    V n=(a.n*(1-e-f)+b.n*e+c.n*f).norm();
    if(n.z<0)n=n*(-1);
    px={zz,n,mat,a.o*(1-e-f)+b.o*e+c.o*f};
   }
  }
 }

 void ball(V c,F r,F mat=0,F ratio=1,F ao=1,F stretch=1){
  V p=project(c);F rx=r*scale,ry=rx*ratio;
  if(rx<.38f)return;
  for(int j=max(0,int(p.y-ry));j<=min(H-1,int(p.y+ry));j++)for(int i=max(0,int(p.x-rx));i<=min(W-1,int(p.x+rx));i++){
   F dx=(i-p.x)/rx,dy=(p.y-j)/ry,zz=1-dx*dx-dy*dy;
   if(zz<=0)continue;
   F nz=sqrtf(zz),depth=p.z+nz*rx*stretch;
   Pixel& px=z[j*W+i];
   if(depth>px.z)px={depth,V{dx,dy/ratio,nz/stretch}.norm(),mat,ao};
  }
 }
 virtual F forming(V p){
  return 2.33f+.49f*fabsf(p.x)+.44f*fabsf(p.z)+.49f*fabsf(p.y-1.05f)+.087f*sinf(p.x*5+p.y*4);
 }
 F grow(V p){return assemble?sm(-.58f,.27f,t-forming(p)):1;}
 void tube(vector<V> pts,vector<F> rad,F mat=0,int K=14,F ratio=1,F rib=0){
  int M=int(pts.size()); if(M<2||pts.size()!=rad.size()||K<3)return;
  vector<Vertex> prev(K),cur(K);
  V side=Z;
  for(int i=0;i<M;i++){
   V c=pts[i],a=pts[max(i-1,0)],b=pts[min(i+1,M-1)];
   V tangent=(b-a).norm();if(fabsf(tangent.dot(side))>.97f)side=Y;
   V axis=side.cross(tangent).norm();side=tangent.cross(axis).norm();
   F f=grow(c),r=rad[i]*f;
   F dr=(rad[min(i+1,M-1)]-rad[max(i-1,0)])/max(.0001f,(b-a).len());
   for(int j=0;j<K;j++){
    F phi=T*j/K,co=cosf(phi),si=sinf(phi);
    V dir=axis*co+side*si;
    F pattern=rib*(.5f+.5f*cosf(phi*7+i*PI*.7f));
    V q=c+(axis*(co*ratio)+side*si)*(r*(1+pattern));
    V n=(axis*(co/ratio)+side*si-tangent*(dr+pattern*1.45f)).norm();
    cur[j]={project(q),normal(n),.95f+pattern*.48f};
   }
   if(i&&r>.00005f||i&&rad[i-1]*grow(a)>.00005f)for(int j=0;j<K;j++){
    int l=(j+1)%K;tri(prev[j],prev[l],cur[j],mat);tri(prev[l],cur[l],cur[j],mat);
   }
   swap(prev,cur);
  }
 }
 void horn(V a,V b,V c,F r,F mat=0){
  vector<V> ps;vector<F> rs;
  for(int i=0;i<=8;i++){
   F u=i/8.f;ps.push_back(mix(mix(a,b,u),mix(b,c,u),u));rs.push_back(r*(1-u)*(1+.07f*sinf(u*30)));
  }
  tube(ps,rs,mat,9);
 }
 void line(V a,V b,F r1,F r2,F mat=0){
  tube({a,mix(a,b,.32f),mix(a,b,.76f),b},{r1,r1*.78f+r2*.22f,r2*.8f+r1*.2f,r2},mat,12);
 }
 void gem(V p,F r,F ratio=1,F mat=0,F ao=1){
  ball(p,r*grow(p),mat,ratio,ao);
 }

 void scales(const vector<V>& path,const vector<F>& sizes){
  // Накладки повторяют изгибы позвоночника. Соседние ряды смещены на полшага.
  if(path.size()!=sizes.size())return;
  for(int row=12;row+3<(int)path.size();row+=2){
   int K=row<31?10:(row<48?16:22);
   for(int j=0;j<K;j++){
    F phi=T*(j+.5f*((row/2)%2))/K;
    F sx=sinf(phi),sy=cosf(phi);
    if(sy>.96f)continue;
    int id=row*K+j;
    F tone=.75f+.22f*hsh(id*59);
    Vertex old[7],now[7];
    for(int k=0;k<6;k++){
     F u=k*.2f;
     F ip=row+1.27f-3.23f*u;
     int i=int(ip);
     V P=mix(path[i],path[i+1],ip-i);
     F radius=mix(sizes[i],sizes[i+1],ip-i)*grow(P);
     if(radius<.009f)break;
     V tang=(path[i+1]-path[i-1]).norm(),vertical=Z.cross(tang).norm(),side=tang.cross(vertical);
     F width=1.08f*(.74f+.26f*sinf(PI*u))*(1-.948f*sm(.58f,1,u));
     V baseN=(vertical*sy+side*sx).norm();
     V right=(side*sy-vertical*sx);
     if(normal(baseN).z<-.47f)break;
     for(int w=0;w<7;w++){
      F v=(w-3)/3.f;
      F theta=phi+v*width*PI/K;
      V out=vertical*(cosf(theta)*1.08f)+side*sinf(theta);
      F raise=.002f+.035f*u+.057f*sm(0,.24f,u)*(1-fabsf(v)*.87f)-.027f*sq(v);
      V pos=P+out*radius*(1+raise);
      V n=(out+right*(v*.134f+.11f*tanhf(9*v))+tang*(.19f-.51f*sm(.66f,1,u))).norm();
      F oc=(.57f+.43f*sm(.0f,.28f,u))*(1-.37f*sq(sq(v)))*tone;
      now[w]={project(pos),normal(n),oc};
      if(k&&w){
       tri(old[w-1],now[w-1],now[w],5);
       tri(old[w-1],now[w],old[w],5);
      }
     }
     memcpy(old,now,sizeof(now));
    }
   }
  }
 }
 void ridge(V c,V forward,V top,V side,F L,F fat,F width,int m){
  // Заострённая лицевая пластина с ребром и затемнённой кромкой.
  Vertex old[8],now[8];
  for(int i=0;i<10;i++){
   F u=i/9.f;
   for(int k=0;k<8;k++){
    F v=(k-3.5f)/3.5f;
    F r=(.36f+.64f*sm(0,.45f,u))*(1-sm(.5f,1,u)*.966f);
    F y=(1-.46f*fabsf(v)-.26f*sq(v))*sinf(PI*u);
    V p=c+forward*((u-.53f)*L)+side*(width*v*r)+top*(fat*y);
    V n=(top+side*(v*.69f)-forward*(.39f*cosf(PI*u))).norm();
    now[k]={project(p),normal(n),.97f-.4f*sq(sq(v))};
    if(i&&k&&grow(c)>.89f){
     tri(old[k-1],now[k-1],now[k],m);tri(old[k-1],now[k],old[k],m);
    }
   }
   memcpy(old,now,sizeof(now));
  }
 }

 // Сетка любой параметрической поверхности: перепонка, ткань, лепесток.
 template<class Surface> void mesh(Surface point,int rows,int cols,F mat,F baseAO=1){
  if(rows<1||cols<1)return;
  vector<Vertex> prev(cols+1),cur(cols+1);
  for(int i=0;i<=rows;i++){
   F u=i/(F)rows;
   for(int j=0;j<=cols;j++){
    F v=j/(F)cols;
    V p=point(u,v);
    V n=(point(sat(u+.001f),v)-point(sat(u-.001f),v)).cross(
        point(u,sat(v+.001f))-point(u,sat(v-.001f))).norm();
    cur[j]={project(p),normal(n),baseAO*(.76f+.24f*sinf(v*PI))};
    if(i&&j){
     tri(prev[j-1],cur[j-1],cur[j],mat);
     tri(prev[j-1],cur[j],prev[j],mat);
    }
   }
   swap(prev,cur);
  }
 }
 int stars=620;
 F skyShift=0;
 bool fadeEdges=true;
 virtual void background(){
  #pragma omp parallel for num_threads(3)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   F u=i/(F)W,v=j/(F)H;
   F d=ga((u-.5f)*2.8f)*ga((v-.55f)*2.72f);
   F spot=ga((u-.78f)*3.6f)*ga((v-.37f)*3.72f);
   V col=V{3,6,17}+V{10,34,49}*d+V{59,20,17}*spot;
   F y=(j-base)/H;
   if(ground>0)col=mix(col,V{4,8,11}+V{28,43,53}*
      (ga(y*10)*ga((u-.4f)*3)*(.33f+.68f*noise2(u*18,v*450+t))),sm(-.14f,.008f,y)*ground);
   img[j*W+i]=col;
  }
 }
 // Подвижная перепонка для крыла, веера или плавника между пятью лучами.
 void membrane(V root,V elbow,V wrist,const V (&v)[6],F side,F f,F late,bool emit=true){
  auto rib=[&](int j,F u){
   return mix(wrist,v[j],u)+V{.155f*(1-j*.32f),.144f+f*.15f,.098f*side}*sinf(PI*u);
  };
  for(int j=0;j<5;j++){
   auto skin=[&](F r,F u){
    V p=mix(rib(j,r),rib(j+1,r),u);
    F arc=sinf(u*PI),puff=sinf(r*PI)*arc;
    p=p+(wrist-p)*(.197f*arc*r*r);
    p.y+=puff*(.084f+.118f*f+.079f*late)-.025f*arc*sinf(r*15+j*4);
    F lines=u*PI*10+2.4f*r+.25f*sinf(u*35+r*8);
    F wrinkle=sinf(lines)+.30f*sinf(lines*2.7f+u*6)+.17f*sinf(r*51+u*31);
    p.z+=puff*side*(.078f+.013f*wrinkle);
    p.y+=r*arc*(.016f*wrinkle+.024f*sinf(17*r+.4f*u));
    return p;
   };
   Vertex prev[53],cur[53];
   for(int k=0;k<=48;k++){
    F r=(k+.002f)/48.f;
    for(int d=0;d<=52;d++){
     F u=d/52.f;
     V p=skin(r,u);
     V n=(skin(r+.003f,u)-skin(r-.003f,u)).cross(skin(r,u+.003f)-skin(r,u-.003f)).norm();
     cur[d]={project(p),normal(n),.58f+.317f*sinf(u*PI)+.06f*cosf(35*u+sin(9*r))+.095f*noise2(r*34,u*31)};
     if(k&&d&&grow(p)>.41f){
      tri(prev[d-1],cur[d-1],cur[d],1);tri(prev[d-1],cur[d],prev[d],1);
     }
     if(k==48&&d)line(skin(r,(d-1)/52.f),p,.010f,.009f,2);
    }
    memcpy(prev,cur,sizeof(cur));
   }
   vector<V> ps;vector<F> rs;
   for(int k=0;k<=15;k++){
    F r=k/15.f;
    ps.push_back(rib(j,r));rs.push_back((j==0?.087f:.048f)*(1-r)+.008f);
    if(emit&&k%3==0&&t<cloudEnd+.33f)goals.push_back({ps.back(),forming(ps.back())});
   }
   tube(ps,rs,2,9);
   horn(v[j],v[j]+(v[j]-wrist)*.046f,v[j]+(v[j]-wrist)*.079f+Y*.043f,.023f,2);
  }
  {
   if(grow(elbow)>.46f){
    for(V apex:{elbow,v[5]}){
     auto sail=[&](F u,F v0){
      F b=sinf(u*PI)*sinf(v0*PI);
      V P=mix(mix(root,wrist,u),apex,v0);
      P.z+=side*b*(.108f+.023f*sinf(v0*23+u*4)); P.y+=.046f*b*sinf(u*19+v0*7);
      return P;
     };
     Vertex prev[31],cur[31];
     for(int k=0;k<=26;k++){
      F u=k/26.f;
      for(int j=0;j<=30;j++){
       F v0=j/30.f;
       V n=(sail(u+.001f,v0)-sail(u-.001f,v0)).cross(sail(u,v0+.001f)-sail(u,v0-.001f)).norm();
       cur[j]={project(sail(u,v0)),normal(n),.61f+.28f*sinf(v0*PI)};
       if(k&&j){tri(prev[j-1],cur[j-1],cur[j],1);tri(prev[j-1],cur[j],prev[j],1);}
      }
      memcpy(prev,cur,sizeof(cur));
     }
    }
    line(root,wrist,.054f,.032f,2);
   }

  }

 }
 void droplets(int count,int seed){
  if(goals.empty()||t>cloudEnd+.4f)return;
  for(int i=0;i<count;i++){
   unsigned v=unsigned(seed)+unsigned(i)*43u;
   F h=hsh(v+1),q=hsh(v+2),k=hsh(v+3),a=T*hsh(v+4);
   Goal g=goals[(i)%goals.size()];
   F end=max(cloudStart+.03f,min(cloudEnd,g.at+.67f*(k-.46f))),start=cloudStart+h*min(1.47f,.81f*(end-cloudStart));
   F u=sm(start,end,t);
   if(u>=1)continue;
   F r=cloudRadius*(.56f+sqrtf(q)*2.45f);
   F ang=a+mix(.06f*t,.4f+.98f*q,sm(.3f,1.6f,t))+u*(1.4f+k*2.5f);
   F rad=cloudSize*(.009f+.056f*h*h+.038f*powf(k,12.f));
   V p{r*cosf(ang)*1.24f,rad+(1.3f+.56f*q)*sm(.04f+q*.89f,1.72f+.37f*k,t)*(.13f+k),r*sinf(ang)};
   p=mix(p,g.p,u);
   p.y+=sinf(PI*u)*(.21f+.77f*k);
   p.z+=sinf(PI*u)*.24f*cosf(a);
   F sc=1-sm(.86f,1,u);
   ball(p,rad*sc,0,1+(1.1f*ga((t-start-.48f)/.32f)+.1f)*sinf(PI*u),1,1);
  }
 }
 V shade(Pixel px,int i,int j){
  V n=px.n;F mat=px.mat;
  if(mat==4){
   F rad=sqrtf(sq(n.x)+sq(n.y*.6f)),st=sin(43*atan2f(n.x,n.y*.6f));
   F power=sm(1,.47f,rad)*(.79f+.12f*st+.27f*n.y);
   return V{86,24,2}+V{595,239,17}*power+V{724,699,480}*ga((n.x+.29f)*10)*ga((n.y-.5f)*10);
  }
  if(mat==3)return V{6,2,1}+V{46,22,4}*sq(1-n.z)+V{235,163,68}*ga((n.x+.39f)*12)*ga((n.y-.44f)*9);
  V R=n*(2*n.z)-Z;
  F rim=sq(1-n.z);
  F skyV=sat(.45f+R.y*.76f);
  F A=.21f*light;
  F bar=R.x*cosf(A)+R.z*sinf(A);
  F soft=ga((R.y-.46f+.17f*R.x)*5.8f)*(.74f+.26f*R.z);
  F band=ga((R.y+.54f-.23f*bar)*10);
  F spec=ga((bar+.63f)*13)*sm(-.46f,.5f,R.y);
  F edge=sm(.49f,.96f,bar)*(.75f+.47f*R.y);
  F glare=ga((R.y-.065f)*19)*(.57f-.4f*R.z);
  F hatch=.5f+.5f*sinf(27*R.y+R.z*7+2*light);
  F ao=1;
  for(int k=0;k<6;k++){
   F a=k*2.39996f;
   int radius=2+k*3;
   int u=i+int(cosf(a)*radius),v=j+int(sinf(a)*radius);
   if(u>=0&&v>=0&&u<W&&v<H){
    F d=z[v*W+u].z-px.z;
    ao-=.095f*sm(radius*.52f,radius*2.f,d)*sm(140,40,d);
   }
  }
  F gl=(soft*.76f+spec*.84f+edge*.74f+band*.52f+glare+.058f*hatch);
  gl=mix(gl,.4f+.26f*n.y,roughness);
  V c=V{52,21,6}+V{116,57,11}*(skyV*.85f+.34f*n.y)+V{69,34,11}*rim;
  if(mat==1){
   F len=fabsf(R.y);
   c=V{63,22,5}+V{115,57,8}*(.6f+.6f*n.y+.28f*len);
   gl=gl*.61f+.26f*sm(-.55f,.55f,n.x);
  }
  if(mat==2)c=c+V{34,19,6};
  c=c+V{232,153,53}*gl+V{267,238,165}*(sq(gl)*.55f);
  c=c+V{59,85,113}*(ga((bar+.89f)*8)*(1.1f-R.z));
  c=c+V{136,95,29}*rim;
  if(mat==5)c=c*V{1.07f,1.03f,.94f};
  if(mat!=1){
   F patina=noise2(i/15.f+R.y*3,j/16.f+R.x*4)*.055f+noise2(i/2.f,j/2.f)*.072f;
   c=c*(.923f+patina);
  }
  c=c*(px.o*ao*.91f);
  if(mat==1)c=c*(.79f+.33f*ga((R.y+.13f)*1.85f));
  F hi=sm(.52f,.93f,n.y)*ga((bar+.5f)*5);
  c=c+V{129,108,89}*(hi*px.o);

  if(metal==1)c=V{.82f,1.01f,1.19f}*(c.x*.72f+c.y*.25f+c.z*.08f);
  if(metal==2)c=c*V{1.08f,.64f,.57f};
  if(metal==3)c=V{c.y*.31f,c.x*.85f,c.x*.93f};
  return c;
 }
 void finish(B* out){
  background();
  for(int i=0;i<stars;i++){
   F x=hsh(i*7+714),y=hsh(i*7+72),a=hsh(i*7+614);
   F v=fmodf(y+t*.008f*(.1f+a)+.7f*skyShift,1.f),u=fmodf(x+.029f*cam+.012f*t*a,1.f);
   F size=.27f+1.03f*a;
   F twinkle=(.62f+.38f*cosf(3*t+73*x))*sm(.77f+.2f*skyShift,.22f,v);
   int ix=int(u*W),iy=int(v*H);
   for(int j=max(0,iy-2);j<=min(H-1,iy+2);j++)for(int k=max(0,ix-2);k<=min(W-1,ix+2);k++)
    img[j*W+k]=img[j*W+k]+V{137,108,74}*(twinkle*expf(-(sq(j-v*H)+sq(k-u*W))/sq(size))*a);
  }
  #pragma omp parallel for num_threads(3)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   int p=j*W+i;
   if(z[p].z>-4500)img[p]=shade(z[p],i,j);
  }
  if(ground>0){
   for(int j=H-1;j>=int(base-.03f*H);j--){
    F r=(j-base)/H;
    int jj=int(base-r*H*2.0f+.005f*H*sinf(j*3.775f+t*4));
    if(jj<0||jj>=H)continue;
    for(int i=0;i<W;i++){
     int ii=int(i+(1+41*fabsf(r))*(sin(j*7.26f+t*3+i*.045f)+.64f*cosf(.036f*i+j*2.56f+t*3)));
     if(ii<0||ii>=W||z[j*W+i].z>-4500||z[jj*W+ii].z<-4500)continue;
     img[j*W+i]=img[j*W+i]+img[jj*W+ii]*(.34f*ground*ga(r*6.65f)*(.71f+.29f*sinf(j*6.08f)));
    }
   }
  }
  int w=(W+3)/4,h=(H+3)/4;
  vector<V> bloom(w*h),buf(w*h);
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
    int p=j*W+i,k=(j/4)*w+i/4;V c=img[p];
    bloom[k]=bloom[k]+c*(sm(142,380,c.x)*.0625f);
  }
  for(int r:{2,3,6}){
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     V a;
     for(int k=max(0,i-r);k<=min(w-1,i+r);k++)a=a+bloom[j*w+k];
     buf[j*w+i]=a/(2*r+1.f);
    }
    for(int j=0;j<h;j++)for(int i=0;i<w;i++){
     V a;
     for(int k=max(0,j-r);k<=min(h-1,j+r);k++)a=a+buf[k*w+i];
     bloom[j*w+i]=a/(2*r+1.f);
    }
  }
  F fade=fadeEdges?sm(-.12f,.43f,t)*sm(12,11.49f,t):1;
  #pragma omp parallel for num_threads(3)
  for(int j=0;j<H;j++)for(int i=0;i<W;i++){
   int p=j*W+i;
   V c=img[p];
   if(j>0&&j<H-1&&i>0&&i<W-1)
      c=c*.88f+(img[p-1]+img[p+1]+img[p-W]+img[p+W])*.03f;
   c=c+bloom[(j/4)*w+i/4]*bloomPower;
   F vignette=sat(1.13f-.97f*sq(i/(F)W-.5f)-.96f*sq(j/(F)H-.5f));
   F grain=(hsh(p+3243*(int)(t*24))-.5f)*4.6f;
   auto tone=[&](F a)->B{
    a=max(0.f,a*vignette*exposure);
    return B(min(255.f,max(0.f,(a<157?a:157+98*(1-expf(-(a-157)/98.f)))+grain))*fade);
   };
   out[3*p]=tone(c.x);out[3*p+1]=tone(c.y);out[3*p+2]=tone(c.z);
  }
 }
};

#ifdef _WIN32
#define MOTION_API extern "C" __declspec(dllexport)
#else
#define MOTION_API extern "C" __attribute__((visibility("default")))
#endif

// Один вызов на кадр, состояние локально. Время приведено к отрезку 0–12.
template<class Scene>
int renderScene(B *output,int width,int height,F time,int count,int seed,int metal,F exposure,F roughness,F bloom){
 try{
  Scene world(width,height,time,metal);
  world.exposure=exposure;
  world.roughness=roughness;
  world.bloomPower=bloom;
  world.compose(count,seed);
  world.finish(output);
  return 0;
 }catch(...){return -1;}
}
#define MOTION_SCENE(Type) MOTION_API int paint(B *p,int w,int h,F t,int n,int seed,int m,F e,F r,F b){return renderScene<Type>(p,w,h,t,n,seed,m,e,r,b);}
