#include "studio.hpp"

// Лепестки, кольца и сердцевина используют один материал сцены.
struct Lotus : Studio {
 using Studio::Studio;
 F forming(V p) override {
  return 2.55f+.88f*p.y+.27f*p.x+.21f*p.z;
 }
 void petal(int layer,int j,int count,int seed){
  F a=T*(j+.5f*layer)/count;
  V radial{cosf(a),0,sinf(a)},across{-sinf(a),0,cosf(a)};
  F delay=.55f*layer+.16f*cosf(a*3);
  F open=sm(3.96f+delay,7.68f+delay,t);
  F pulse=sm(7.3f,9.7f,t)*sinf(t*2.2f+.32f*layer+a)*.041f;
  F angle=.185f+open*(.45f+.35f*layer)+pulse;
  F h=1.50f+.28f*layer+.105f*hsh(seed+j+23*layer);
  F start=.94f-.045f*layer;
  F f=sm(.8f+delay,4.23f+delay,t);
  auto point=[&](F u,F v){
   F w=v*2-1;
   F arc=sinf(PI*u);
   F bulge=powf(max(0.f,arc),.76f);
   F width=(.38f+.128f*layer)*bulge+.008f;
   F dist=.125f*layer+.053f+f*(sinf(angle)*u*h+(.22f-.05f*open)*arc);
   F bend=(.204f*sq(w)+.026f*cosf(w*12+u*3)+.009f*cosf(w*49))*arc*f;
   F height=start+f*(cosf(angle)*u*h+.19f*sq(u)*open);
   return radial*(dist-bend*cosf(angle))+Y*(height+bend*sinf(angle))+across*(width*w*f);
  };
  for(int n=0;n<7;n++){
   V p=point((n+.37f)/7,.5f);
   goals.push_back({p,1.38f+delay+n*.37f});
  }
  if(f<.007f)return;
  mesh(point,32,25,1);
  for(F v:{0.f,.5f,1.f}){
   vector<V> pts;vector<F> rs;
   for(int n=0;n<=24;n++){
    pts.push_back(point(n/24.f,v));
    rs.push_back(f*(.006f+.012f*(1-n/26.f))*(v==.5f?.65f:1.f));
   }
   tube(pts,rs,2,7);
  }
 }
 void compose(int count,int seed){
  ground=1;stars=340;pivot=0;
  F reveal=sm(2,9,t);
  F open = sm(6.1f,9.3f,t);
  camera(.12f*t+.38f*reveal,.16f+.47f*reveal,.231f-.021f*open,.5f,.835f-.145f*open);
  light=t*.76f;
  F scaleUp=sm(.4f,3.32f,t);
  if(scaleUp>.001f){
   tube({{0,.0f,0},{0,.25f,0},{0,.69f,0},{0,.86f,0}},
        {.26f*scaleUp,.126f*scaleUp,.095f*scaleUp,.226f*scaleUp},0,28);
  }
  for(int layer=0;layer<4;layer++)for(int j=0;j<7+layer*2;j++)petal(layer,j,7+layer*2,seed);
  F rise=sm(6.62f,9.23f,t);
  V core=Y*(1.17f+rise*(1.52f+.135f*sinf(t*3)));
  ball(core,(.239f+.1f*rise)*scaleUp,2);
  for(int j=0;j<28;j++){
   F a=j*T/28;
   V n{cosf(a),0,sinf(a)};
   V tip=n*(.4f+.037f*cosf(6*a))+Y*(1.53f+.126f*cosf(3*a));
   F amount=sm(2.65f,4.92f,t);
   if(amount>0){
    V end=mix(Y*.96f,tip,amount);
    line(Y*.96f,end,.017f,.008f,2);
    ball(end,.034f*amount,2);
   }
  }
  cloudRadius=1.01f;cloudEnd=5.38f;
  droplets(count,seed);
 }
};
MOTION_SCENE(Lotus)
