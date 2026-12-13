#include "studio.hpp"
struct Dragon : Studio {
 using Studio::Studio;
 F fly,travel,climb,spread,beat,up,appear;
 void stage(){
  assemble=true;pivot=1.16f;stars=1550;
  ground=sm(7.93f,7.58f,t);
  fly=sm(7.62,8.73,t);
  travel=sm(8.45,12.45,t);
  climb=sm(7.65,10.75,t);
  spread=sm(5.18,6.96,t);
  beat=max(0.f,t-7.43f)*T*.99f;
  up=cosf(beat);
  appear=sm(2.1,4.58,t);
  F reveal=sm(3.95,6.89,t);
  cam=.14f+.32f*sm(0,3.96,t)+.61f*reveal-.64f*sm(7.19,10.53,t)-.28f*travel;
  ca=cosf(cam);sa=sinf(cam);
  F pitch=.244f-.134f*sm(0,4.4,t)-.07f*reveal-.235f*fly+.088f*travel;
  ce=cosf(pitch);se=sinf(pitch);
  scale=H*(.267f-.039f*sm(0,3.87,t)-.082f*reveal-.024f*fly-.034f*travel);
  base=H*(.74f+.082f*sm(1,4,t)-.04f*reveal-.215f*fly-.062f*travel+.037f*sm(8.3f,9.09f,t));
  off=W*(.50f+.035f*sm(.7,3,t)-.075f*reveal-.101f*fly+.317f*travel);
  tilt=.22f*fly-.09f*travel+.055f*sinf(beat)*fly;
  ty=fly*(.102f*cosf(beat-2.03f)+.06f)+.22f*ga((t-8.04f)/.34f);
  light=t*.56f;skyShift=climb;
  scale*=min(1.f,W*9.f/(16*H));
 }

 void body(){
  F inhale=sm(3.86,5.28,t),crouch=.235f*ga((t-7.49f)/.24f),breath=.035f*sinf(t*3.7f)-crouch;
  V shoulder{.61f,1.17f+breath,0},hip{-.8f,.98f+breath*.6f,0};
  V head{1.73f+.19f*(1-inhale)+.54f*fly,1.82f+.50f*inhale+breath*1.4f-.69f*fly+.10f*sinf(t*3.25f),.105f*sinf(t*2)};
  if(t>=4.52f&&t<5.85f){
   F focus=sm(4.52f,5.9f,t);
   scale=min(F(H),W*9.f/16)*(.573f-.105f*focus);
   cam=.237f+.214f*focus;ca=cosf(cam);sa=sinf(cam);
   V target=rot(head);
   base=H*(.48f-.011f*focus)+target.y*scale;
   off=W*(.595f+.024f*focus)-target.x*scale;
  }
  vector<V> spine;vector<F> sizes;
  F sw=sin(t*2.7f);
  for(int i=0;i<=50;i++){
   F u=i/50.f;
   V q=bez({-3.36f+.18f*sw,.41f+.24f*sw,.74f},{-2.78f,.02f,1.43f},{-2.0f,.3f,-.22f},hip,u);
   q.y+=fly*(1-u)*(.69f+.38f*sinf(u*8-t*4));q.z+=.42f*(1-u)*sinf(4*u+2*t);
   spine.push_back(q);sizes.push_back(.011f+.32f*powf(u,1.5f));
  }
  for(int i=1;i<=30;i++){
   F u=i/30.f;
   spine.push_back(mix(hip,shoulder,u)+Y*(.095f*sinf(u*PI)));
   sizes.push_back(.331f+.098f*u+.042f*sinf(u*PI*3));
  }
  for(int i=1;i<=30;i++){
   F u=i/30.f;
   spine.push_back(bez(shoulder,shoulder+V{.74f,.07f,.02f},head-V{.54f,.19f,.01f},head,u));
   sizes.push_back(.429f-.237f*sm(0,.83f,u)+.041f*sm(.77f,1,u));
  }
  tube(spine,sizes,0,42,1.08f,.014f);
  if(t>1.68f)scales(spine,sizes);
  for(int i=1;i<110;i+=2){
   V q=spine[i],along=(spine[i+1]-spine[i-1]).norm(),out=Z.cross(along).norm();F r=sizes[i];
   V tip=q+out*(r*.89f);
   F len=min(.285f,r*.82f)*(.78f+.28f*sq(sinf(i*2.f)))+.023f;
   horn(tip,tip+out*len-along*(len*.28f),tip+out*(len*1.12f)-along*(len*.85f),min(.077f,r*.36f),2);
   if(i>21&&i%4==1)for(int side:{-1,1}){
    V flank=q+Z*(r*.894f*side)+out*(r*.29f);
    horn(flank,flank+out*.022f-along*r*.25f+Z*(r*.09f*side),flank-along*(r*.5f)+Z*(r*.12f*side),r*.24f,2);
   }
  }
  for(auto p:spine)goals.push_back({p,forming(p)});
  V end=spine[0];horn(spine[4],end+V{-.01f,.09f,0},end+V{-.16f,.23f,-.09f},.061f);
  F lift=sm(4.17,5.45,t)-fly*.38f;
  F ang=.11f*lift-.17f+.14f*sinf(t*3.1f)+fly*.20f;
  V fw{cosf(ang),sinf(ang),0},hi{-fw.y,fw.x,0};
  auto skull=[&](F x,F y,F z=0){return head+fw*x+hi*y+Z*z;};
  gem(head,.309f,1.025f);
  ridge(skull(.17f,.16f),fw,hi,Z,.46f,.101f,.153f,2);
  ridge(skull(.437f,.013f),fw,hi,Z,.41f,.059f,.097f,5);
  for(int j=0;j<3;j++){
   F x=.31f+j*.095f;
   horn(skull(x,.01f),skull(x-.049f,.15f),skull(x-.114f,.16f),.039f,2);
  }
  tube({skull(-.16f,.01f),skull(.13f,0),skull(.30f,-.036f),skull(.61f,-.096f),skull(.692f,-.074f),skull(.72f,-.085f)},
     {.189f,.261f,.166f,.149f,.106f,.006f},0,20,.74f);
  F roar=.17f*ga((t-5.53f)/.49f)+.05f*fly+.027f;
  V chin=skull(.62f,-.207f-roar);
  tube({skull(-.055f,-.094f),skull(.14f,-.196f),chin,chin+fw*.066f},{.195f,.18f,.104f,.002f},0,22,.54f);
  V inside=skull(.11f,-.152f);
  if(grow(head)>.86f)tri({project(inside),normal(Z),.52f},{project(skull(.363f,-.135f)),normal(Z),.75f},{project(skull(.296f,-.174f-.51f*roar)),normal(Z),.71f},3);
  if(grow(head)>.90f)line(inside,chin+hi*.036f,.052f,.04f,3);

  for(int side:{-1,1}){
   F a=(F)side;
   F lid=1-.966f*ga((t-4.77f)/.067f);
   gem(skull(.141f,.075f,a*.263f),.076f,.633f*lid,3);
   horn(skull(.246f,.08f,.227f*a),skull(.119f,-.013f,.361f*a),skull(-.016f,.062f,.275f*a),.031f,2);
   horn(skull(.244f,.092f,.221f*a),skull(.078f,.212f,.361f*a),skull(-.061f,.18f,.294f*a),.056f,2);
   for(int r=0;r<6;r++){
    F v=r/5.f;
    ridge(skull(.084f-.28f*v,-.17f+.236f*v,(.276f+.032f*sinf(v*PI))*a),
          fw*.86f-hi*(.4f+.15f*v),Z*a,hi,.183f,.022f,.054f,5);
   }
   ridge(skull(.113f,.161f,a*.239f),fw+hi*(-.31f),hi*.79f+Z*(a*.61f),Z*(a*.86f)-hi*.53f,.447f,.059f,.107f,2);
   for(int k=0;k<4;k++){
    V cheek=skull(-.042f-.055f*k,-.082f+.046f*k,(.297f-.009f*k)*a);
    ridge(cheek,fw-hi*.4f,Z*a,hi,.314f,.047f,.092f,5);
    horn(cheek,cheek-fw*.18f+hi*.04f,cheek-fw*(.26f+.09f*k)+hi*(.079f+.063f*k),.049f,2);
   }
   for(int k=0;k<4;k++){
    F shift=k*.069f;
    ridge(skull(.307f+shift,-.071f,a*(.151f-.025f*shift)),fw,Z*a,hi,.095f,.022f,.084f,5);
   }
   gem(skull(.154f,.074f,a*.314f),.052f,.68f*lid,4);
   gem(skull(.167f,.075f,a*.361f),.009f,2.8f*lid,3);
   gem(skull(.628f,-.029f,.096f*a),.027f,.59f,3);
   horn(skull(.669f,-.034f,.109f*a),skull(.616f,.036f,.101f*a),skull(.544f,.025f,.08f*a),.016f,2);
   for(int k=0;k<8;k++){
     F x=.204f+.05f*k;
     F y=-(.182f+.024f*x+.93f*roar*x/.62f);
     horn(skull(x,y,.081f*a),skull(x+.013f,y+.037f,.085f*a),skull(x-.007f,y+.052f,.086f*a),.014f,2);
     ridge(skull(x,y-.05f,.09f*a),fw-hi*roar,Z*a,hi,.084f,.019f,.036f,5);
   }
   horn(skull(.28f,-.21f-roar*.34f,.078f*a),skull(.12f,-.363f,.126f*a),skull(-.02f,-.466f,.20f*a),.041f,2);
   horn(skull(.248f,.101f,.17f*a),skull(.057f,.182f,.25f*a),skull(-.26f,.216f,.268f*a),.069f,2);
   horn(skull(-.068f,.167f,.148f*a),skull(-.35f,.30f,.24f*a),skull(-.666f,.68f,.303f*a),.108f,2);
   horn(skull(-.062f,.021f,.204f*a),skull(-.43f,.11f,.397f*a),skull(-.63f,.28f,.52f*a),.098f);
   horn(skull(-.1f,-.136f,.167f*a),skull(-.32f,-.11f,.417f*a),skull(-.53f,-.032f,.419f*a),.089f);
   for(int j=0;j<6;j++){
    F xx=.32f+.052f*j;
    horn(skull(xx,-.145f,.09f*a),skull(xx,-.18f,.096f*a),skull(xx-.017f,-.208f-.041f*(j==4),.095f*a),.021f,2);
   }
   for(int j=0;j<3;j++)goals.push_back({skull(.15f*j,.07f,.17f*a),4.13f+.13f*j});
   for(int j=0;j<2;j++){
    F shift=a*.13f,fo=j==0?1.f:-1.f;
    V socket=(j?hip:shoulder)+Z*(a*.241f);
    V knee=socket+V{j?.295f:-.218f,-.41f,.16f*a};
    V ankle{(j?-1.074f:.69f)+shift,.252f,.455f*a};
    V foot{(j?-.94f:.781f)+shift,.096f,.462f*a};
    knee=mix(knee,socket+V{j?-.23f:-.314f,-.317f,.123f*a},fly);
    ankle=mix(ankle,knee+V{-.39f,-.12f,.056f*a},fly);
    foot=mix(foot,ankle+V{.095f,-.144f,0},fly);
    tube({socket,mix(socket,knee,.43f),knee,mix(knee,ankle,.41f),ankle,foot},
    {j?.251f:.16f,j?.279f:.168f,.149f,.125f,.085f,.093f},0,16);
    gem(knee,.158f);gem(ankle,.091f);for(int band=0;band<6;band++){V P=mix(knee,ankle,band/6.f);ridge(P+Z*(a*(.12f-.006f*band)),(ankle-knee).norm(),Z*a,(ankle-knee).cross(Z).norm(),.155f,.034f,.096f,5);}gem(foot,.141f,.638f);
    for(int d=-1;d<=1;d++){
     V knuckle=foot+V{.087f,.006f,.078f*d};
     gem(knuckle,.071f);
     horn(knuckle,knuckle+V{.119f,.007f,d*.032f},knuckle+V{.164f,-.089f,d*.054f},.049f,2);
    }
    horn(ankle,ankle+V{-.092f,.068f,0},ankle+V{-.216f,.091f,0},.055f,2);
    for(V p:{knee,ankle,foot})goals.push_back({p,forming(p)});
   }
   wing(a,shoulder,hip);
  }
 }

 void wing(F side,V shoulder,V hip){
  V root=shoulder+V{-.18f,.183f,side*.284f};
  F b=(1-up)*.5f;
  F f=spread;
  F alpha=.43f-.985f*b-.17f*fly;
  F late=sm(7.45,7.85,t)*sinf(beat);
  auto bend=[&](V p){
   F angle=alpha+.046f*side-.114f*late*(p.z*.4f);
   return root+V{p.x,p.y*cosf(angle)+p.z*sinf(angle),side*(p.z*cosf(angle)-p.y*sinf(angle))};
  };
  V elbow=mix(root+V{-.84f,.46f,side*.18f},bend({-.31f,.57f,1.37f}),f);
  V wrist=mix(root+V{-.19f,.89f,side*.49f},bend({.18f,1.46f,2.51f}),f);
  V tips[]={{-.47f,1.28f,4.91f},{-1.56f,.23f,4.33f},{-2.17f,-.455f,3.17f},{-2.515f,-.822f,1.827f},{-2.28f,-.56f,.685f}};
  V v[6];
  for(int i=0;i<5;i++){
   V tucked=root+V{-2.46f+i*.193f,-.326f+.18f*cosf(i*1.5f),side*(.23f+i*.059f)};
   v[i]=mix(tucked,bend(tips[i]+V{0,.16f*sinf(beat-i*.34f)*fly,.12f*late}),f);
  }
  v[5]=hip+V{-.01f,.04f,.254f*side};
  membrane(root,elbow,wrist,v,side,f,late);
  line(root,elbow,.145f,.101f);line(elbow,wrist,.103f,.082f,2);
  gem(wrist,.105f);gem(elbow,.116f);gem(root,.176f);
  horn(wrist,wrist+V{.119f,.21f,.048f*side},wrist+V{.23f,.36f,.02f*side},.063f,2);
  horn(elbow,elbow+V{-.054f,.142f,.045f*side},elbow+V{-.237f,.245f,.102f*side},.061f,2);
 }


 void background() override{
  F distant=sm(7.44f,11.9f,t);
  F horizon=.672f+.60f*climb+.24f*travel;
  F water=.739f+.087f*sm(.7,4,t)-.036f*sm(4,7,t)+.66f*climb;
  F sunX=.72f-.22f*cam-.17f*distant,sunY=.31f+.33f*climb-.11f*travel;
  F orb=.169f+.096f*climb;
  if(t>=4.52f&&t<5.85f){sunX=.258f;sunY=.594f;orb=.353f;water=1.43f;horizon=1.12f;}
  #pragma omp parallel for num_threads(3)
  for(int i=0;i<W;i++){
   F u=i/(F)W;
   F tops[4];
   for(int q=0;q<4;q++){
    F x=u+.015f*t+.24f*q+.44f*cam+(q+.5f)*.14f*travel;
    F r=0;
    for(int k=0;k<7;k++)r+=fabsf(noise(x*(4<<k)+q*19)-.5f)*(.26f/(1<<k));
    tops[q]=horizon-.015f+q*.039f-r*(1.07f+sq(u-.5f)*2.52f)+.038f*sinf(q*21+u*9);
   }
   for(int j=0;j<H;j++){
    F v=j/(F)H,du=(u-sunX)*W/H,dv=v-sunY;
    F r=sqrtf(du*du+dv*dv);
    F fog=ga((v-horizon+.12f)*3.9f);
    F halo=ga(r*2.98f);
    V c=V{3,8,16}+V{20,36,49}*fog+V{18,31,44}*ga((u-.107f)*2.7f)*ga((v-.32f)*2.3f);
    c=c+V{128,60,15}*halo+V{70,50,23}*ga((r-orb)*24);
    F clouds=noise2(u*5+cam*.72f+.022f*t,v*14-climb*5)+.45f*noise2(u*19+cam,v*44-climb*13);
    c=c*(.68f+.41f*clouds);
    F eclipse=sm(orb+.002f,orb-.001f,r);
    c=mix(c,V{16,14,18}+V{73,36,14}*sq(r/orb),eclipse);
    c=c+V{367,214,73}*ga((r-orb)*450)*(.67f+.36f*clouds);
    for(int q=0;q<4;q++)if(v>tops[q]){
     F d=v-tops[q];F k=(4-q)*.25f;
     c=(V{4,9,15}+V{44,56,68}*(k*k*.54f)+V{88,45,16}*(halo*k))*(.68f+.4f*clouds+.2f*ga(d*51));
     c=c+V{32,42,53}*(k*sm(.0f,.109f,d));
    }
    if(v>water-.116f){
     F d=(v-water),a=(u-.5f)*1.4f;
     F rip=noise2(19*u,261*d+1.3f*t)*.6f+noise2(65*u,740*d+t)*.39f;
     V pool=V{4,8,13}+V{12,29,39}*ga((u-.22f)*5)+V{63,34,10}*ga(du*7);
     pool=pool*(.35f+1.24f*rip)*(.43f+.76f*ga(d*9));
     F wave=sqrtf(a*a+sq(d*4.48f));
     F ring=(.56f*sm(.62f,1.56f,t)*sm(4,1.6f,t)+sm(7.4f,7.72f,t))*ga((wave-fmodf(t*.48f,1.5f))/.125f);
     pool=pool+V{81,52,12}*(ring*sq(sinf(wave*97-t*19))*rip);
     c=mix(c,pool,sm(-.112f,-.049f,d));
    }
    img[j*W+i]=c;
   }
  }
 }


 void compose(int count,int seed){
  stage();body();droplets(count,seed);
 }
};
MOTION_SCENE(Dragon)
