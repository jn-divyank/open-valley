// Samples the warped valley as seen from the island, then adds real rock shape and colour. mesh S px py eye L w h el0 el1
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}v3; static float*Z,*Zo;static unsigned char*C;static int W=7500,H=9500;
static v3 V(float x,float y,float z){v3 a={x,y,z};return a;} static v3 add(v3 a,v3 b,float s){return V(a.x+b.x*s,a.y+b.y*s,a.z+b.z*s);} static v3 norm(v3 a){float l=1/sqrtf(a.x*a.x+a.y*a.y+a.z*a.z+1e-12f);return V(a.x*l,a.y*l,a.z*l);} static v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} static v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static float ss(float a,float b,float t){t=(t-a)/(b-a);t=t<0?0:t>1?1:t;return t*t*(3-2*t);} static float cl(float a){return a<0?0:a>1?1:a;} static float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline float hz(float*Z,float x,float y){int i=x,j=y;if(i<0||j<0||i>=W-1||j>=H-1)return -1e9;float a=x-i,b=y-j;float*p=Z+(size_t)j*W+i;return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[W]*(1-a)+p[W+1]*a)*b;}
static uint32_t hs(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u*3u+z*1274126177u;h=(h^(h>>13))*1274126177u;return h^(h>>16);} static float r1(int x,int y,int z){return (hs(x,y,z)&0xffffff)/16777215.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;float u=x*x*x*(x*(x*6-15)+10),v=y*y*y*(y*(y*6-15)+10),w=z*z*z*(z*(z*6-15)+10);
#define R(a,b,c) r1(i+a,j+b,k+c)
 return mixf(mixf(mixf(R(0,0,0),R(1,0,0),u),mixf(R(0,1,0),R(1,1,0),u),v),mixf(mixf(R(0,0,1),R(1,0,1),u),mixf(R(0,1,1),R(1,1,1),u),v),w)*2-1;}
static float fbm(float x,float y,float z,int o){float s=0,a=.5;for(int i=0;i<o;i++){s+=a*vn(x,y,z);x=x*2.03+17.1;y=y*2.01-9.7;z=z*2.02+5.3;a*=.5;}return s;}
typedef struct{float*m[11];int n;}Tex; static Tex load(const char*S,const char*a){char p[600];sprintf(p,"%s/assets/t2/%s.raw",S,a);Tex t;t.n=1024;t.m[0]=malloc(1024*1024*16);FILE*f=fopen(p,"rb");fread(t.m[0],16,1024*1024,f);fclose(f);for(int i=0;i<1024*1024;i++)for(int k=0;k<3;k++){float c=t.m[0][i*4+k];t.m[0][i*4+k]=powf(c,2.2);}
 for(int l=1;l<11;l++){int n=1024>>l;t.m[l]=malloc(n*n*16);for(int y=0;y<n;y++)for(int x=0;x<n;x++)for(int k=0;k<4;k++){float*q=t.m[l-1];int N=n*2;t.m[l][(y*n+x)*4+k]=.25f*(q[((y*2)*N+x*2)*4+k]+q[((y*2)*N+x*2+1)*4+k]+q[((y*2+1)*N+x*2)*4+k]+q[((y*2+1)*N+x*2+1)*4+k]);}}return t;}
static void smp1(Tex*t,float u,float v,int l,float*o){int n=1024>>l;u=(u-floorf(u))*n-.5f;v=(v-floorf(v))*n-.5f;int i=floorf(u),j=floorf(v);float a=u-i,b=v-j;int m=n-1;float*q=t->m[l];float*p0=q+((j&m)*n+(i&m))*4,*p1=q+((j&m)*n+((i+1)&m))*4,*p2=q+(((j+1)&m)*n+(i&m))*4,*p3=q+(((j+1)&m)*n+((i+1)&m))*4;for(int k=0;k<4;k++)o[k]=(p0[k]*(1-a)+p1[k]*a)*(1-b)+(p2[k]*(1-a)+p3[k]*a)*b;}
static void tri(Tex*t,v3 p,v3 n,float tile,float fp,float*o){float l=log2f(fp*1024/tile*.8f);int L=l<0?0:l>9?9:(int)l;float wx=powf(fabsf(n.x),5),wz=powf(fabsf(n.z),5),wy=powf(fabsf(n.y),5),s=1/(wx+wy+wz+1e-9f),a[4];for(int k=0;k<4;k++)o[k]=0;float u=1/tile;
 // break up repeats: shift the picture between big patches
 float q=vn(p.x/tile*.31f,p.y/tile*.27f,p.z/tile*.31f)*2.2f; int qi=floorf(q);float qf=ss(.35f,.65f,q-qi);for(int e=0;e<2;e++){float we=e?qf:1-qf;if(we<.01f)continue;float ox=r1(qi+e,3,7),oy=r1(qi+e,11,5);
 if(wx*s>.02f){smp1(t,p.z*u+ox,-p.y*u+oy,L,a);for(int k=0;k<4;k++)o[k]+=a[k]*wx*s*we;}if(wz*s>.02f){smp1(t,p.x*u+ox,-p.y*u+oy,L,a);for(int k=0;k<4;k++)o[k]+=a[k]*wz*s*we;}if(wy*s>.02f){smp1(t,p.x*u+ox,p.z*u+oy,L,a);for(int k=0;k<4;k++)o[k]+=a[k]*wy*s*we;}}}
static Tex ta,tb,tc,tg;
static v3 shape(v3 q,v3 nn,float rk,float fp){float dsp=0;v3 dn=norm(V(nn.x,nn.y*.35f,nn.z));float o[4];float k1=ss(1,3,24/fp),k2=ss(1,3,8/fp);
    float wx=q.x+7*fbm(q.x/40,q.y/40,q.z/40,3),wz=q.z+7*fbm(q.x/40+9,q.y/40,q.z/40,3);dsp+=17*fbm(wx/105,q.y/300,wz/105,3); float cm=ss(-.1f,.45f,vn(q.x/75+4,q.y/110,q.z/75)); float cr=1-fabsf(vn(wx/31+3,q.y/210,wz/31));dsp-=4.2f*powf(cr,9)*k1*(.25f+cm); float cr2=1-fabsf(vn(wx/11,q.y/70+9,wz/11));dsp-=1.1f*powf(cr2,8)*k2*cm;
    float hh=q.y+9*fbm(q.x/110,q.y/110,q.z/110,3),st=hh/13.f;int id=floorf(st);float ft=st-id;float a0=r1(id,1,2),a1=r1(id+1,1,2);dsp+=(mixf(a0,a1,ss(.86f,1.f,ft))-.5f)*2.6f*(.1f+1.1f*cl(.4f+1.2f*vn(q.x/70,id*.7f,q.z/70)))*k1; st=hh/3.7f;id=floorf(st);ft=st-id;a0=r1(id,5,2);a1=r1(id+1,5,2);dsp+=(mixf(a0,a1,ss(.8f,1.f,ft))-.5f)*.6f*k2*cl(.3f+1.2f*vn(q.x/50+9,q.y/30,q.z/50));
    tri(&tc,q,nn,64,fp,o);float pm=.35f+.65f*ss(-.25f,.4f,vn(q.x/60+70,q.y/45,q.z/60));dsp+=(o[3]-.5f)*4.2f*pm;tri(&tb,q,nn,27,fp,o);dsp+=(o[3]-.5f)*3.0f*pm;tri(&ta,q,nn,9,fp,o);dsp+=(o[3]-.5f)*.9f*pm; return add(q,dn,dsp*rk);}
static void rockcol(v3 q,v3 nn,float fp,float b0,float b1,float b2,float*R){float o1[4],o2[4],o3[4];tri(&ta,q,nn,9,fp,o1);tri(&ta,V(q.x+31,q.y+7,q.z),nn,38,fp,o2);tri(&tb,q,nn,27,fp,o3);float m=(o1[0]+o1[1]+o1[2])/3/.30f*.55f+(o2[0]+o2[1]+o2[2])/3/.30f*.45f;m*=mixf(1,(o3[0]+o3[1]+o3[2])/3/.36f,.3f);m=powf(m,1.35f);R[0]=.285f*m;R[1]=.275f*m;R[2]=.255f*m;
  float hh=q.y+9*fbm(q.x/110,q.y/110,q.z/110,3);int sid=floorf(hh/13.f);float tone=.93f+.14f*r1(sid,8,8);tone*=1+.35f*fbm(q.x/140,q.y/90,q.z/140,3);float stn=ss(.12f,.75f,.75f*vn(q.x/11,q.y/170,q.z/11)+.35f*vn(q.x/3.2f,q.y/90,q.z/3.2f)*ss(1,3,3.2f/fp)+1.0f*vn(q.x/85,q.y/140,q.z/85)-.1f);tone*=mixf(1,.5f,stn*ss(.55f,.2f,fabsf(nn.y)));
  float oc=ss(.25f,.6f,vn(q.x/28+50,q.y/45,q.z/28)+.4f*vn(q.x/7,q.y/50,q.z/7));for(int k=0;k<3;k++){float t=cl(((k==0?b0:k==1?b1:b2)-.7f)/.6f);R[k]*=tone*mixf(1,k==0?1.16f:k==1?1.0f:.80f,oc*.35f)*mixf(1,.8f+.4f*t,.6f);} 
}

// floating islands: a grassy cap over hanging rock. writes far/isl.bin
static void islands(const char*S,int argc,char**v){char p[600];sprintf(p,"%s/far/isl.bin",S);FILE*f=fopen(p,"wb");int cnt=0;fwrite(&cnt,4,1,f);
 for(int a=0;a+4<argc;a+=5){float az=atof(v[a])*M_PI/180,dist=atof(v[a+1]),alt=atof(v[a+2]),R=atof(v[a+3]);int sd=atoi(v[a+4]);v3 c=V(sinf(az)*dist,alt,-cosf(az)*dist);float fp=dist*.022f*M_PI/180*1.2f;int nu=2*M_PI*R/fp/1.6f,nv=R*4.6f/fp/1.5f;if(nu>1800)nu=1800;if(nv>1100)nv=1100;v3*Q=malloc((size_t)nu*nv*12);unsigned char*col=malloc((size_t)nu*nv*4);float o=sd*131.7f;
  #pragma omp parallel for
  for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){float th=i*2*M_PI/nu,t=(j+.0f)/(nv-1),cx=cosf(th),cz=sinf(th);float ed=1+.42f*fbm(cx*1.1f+o,1.5f,cz*1.1f,4),dep=R*(1.15f+.9f*fbm(cx*1.3f,o,cz*1.3f+4,3));float r,y;const float T=.3f;
   if(t<T){float k=t/T;r=R*ed*k;y=R*.17f*(1-powf(k,2.6f))+R*.16f*fbm(cx*r/R*1.7f+o,3,cz*r/R*1.7f,4)*(1-powf(k,5));}
   else{float x=(t-T)/(1-T),rho=cosf(x*M_PI/2),sn=sinf(x*M_PI/2);float px=rho*cx,pz=rho*cz;float bulge=1+.10f*sinf(x*3.14f);r=R*ed*rho*bulge*(1+.20f*fbm(cx*2.6f+o,x*2.4f,cz*2.6f,4)*sn);
    float d=.42f*powf(sn,.75f)+.30f*fbm(px*2.3f+o,1,pz*2.3f,4)*sn;for(int e=0;e<11;e++){float a1=r1(e,sd,1)*6.283f,q1=sqrtf(r1(e,sd,2))*.62f,wd=.085f+.17f*r1(e,sd,3)*r1(e,sd,5),ln=(.22f+.75f*r1(e,sd,4))*(1.05f-q1);if(!e){q1*=.4f;wd=.24f;ln=.85f;}float ux=px-q1*cosf(a1),uz=pz-q1*sinf(a1);d+=ln*expf(-powf((ux*ux+uz*uz)/(wd*wd),.75f))*ss(0,.3f,sn);}y=-R*d*(1.f);}
   Q[(size_t)j*nu+i]=add(c,V(cx*r,y,cz*r),1);}
  v3*N=malloc((size_t)nu*nv*12),*Q2=malloc((size_t)nu*nv*12);
  for(int pass=0;pass<2;pass++){v3*A=pass?Q2:Q;
   #pragma omp parallel for
   for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){int st=pass?1:4;int ju=j-st<0?0:j-st,jd=j+st>=nv?nv-1:j+st;v3 n=cross(sub(A[(size_t)jd*nu+i],A[(size_t)ju*nu+i]),sub(A[(size_t)j*nu+(i+st)%nu],A[(size_t)j*nu+(i+nu-st)%nu]));n=norm(n);if(j<2)n=V(0,1,0);if(j>=nv-2)n=V(0,-1,0);N[(size_t)j*nu+i]=n;}
   if(!pass){v3 q0=Q[nu*3];/* outward check */ v3 n0=N[(size_t)(nv*.6f)*nu],e=sub(Q[(size_t)(nv*.6f)*nu],c);float sg=(n0.x*e.x+n0.z*e.z)<0?-1:1;(void)q0;
    #pragma omp parallel for
    for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){size_t k=(size_t)j*nu+i;v3 n=N[k];n=V(n.x*sg,n.y*sg,n.z*sg);if(j<2)n=V(0,1,0);float rk=ss(.72f,.45f,n.y);v3 q=Q[k];float am=cl(R/45)*.62f;v3 w=add(V(q.x+o,q.y,q.z),V(0,0,0),0);v3 s2=shape(w,n,rk*am,fp);Q2[k]=V(s2.x-o,s2.y,s2.z);}}
   else{float sg=1;{v3 n0=N[(size_t)(nv*.6f)*nu],e=sub(A[(size_t)(nv*.6f)*nu],c);sg=(n0.x*e.x+n0.z*e.z)<0?-1:1;}
    #pragma omp parallel for
    for(int j=0;j<nv;j++)for(int i=0;i<nu;i++){size_t k=(size_t)j*nu+i;v3 n=N[k];if(j>=2&&j<nv-2)n=V(n.x*sg,n.y*sg,n.z*sg);v3 q=V(A[k].x+o,A[k].y,A[k].z);float R3[3];rockcol(q,n,fp,1.08f,1,.9f,R3);float led=ss(.35f,.68f,n.y+.2f*vn(q.x/3,q.y/3,q.z/3));float hang=ss(.36f,.29f,(float)j/nv+.05f*vn(q.x/5,q.y/5,q.z/5))*ss(-.3f,.2f,n.y);led=fmaxf(led,hang);float gv=.7f+.7f*cl(.5f+.5f*vn(q.x/3,q.y/3,q.z/3));float mo=ss(.1f,.6f,vn(q.x/14,q.y/20,q.z/14)+.2f)*.45f;float G[3]={.085f,.125f,.030f},M[3]={.06f,.085f,.03f};
     for(int z=0;z<3;z++){float x=mixf(R3[z],M[z],mo);x=mixf(x,G[z]*gv,led);x=powf(cl(x),1/2.2f)*255+.5f;col[k*4+z]=x>255?255:x;}col[k*4+3]=255;}}}
  int hd[2]={nu,nv};fwrite(hd,4,2,f);float ce[5]={c.x,c.y,c.z,R,(float)sd};fwrite(ce,4,5,f);fwrite(Q2,12,(size_t)nu*nv,f);fwrite(col,4,(size_t)nu*nv,f);fwrite(N,12,(size_t)nu*nv,f);cnt++;free(Q);free(Q2);free(N);free(col);printf("island %d: %d x %d\n",cnt,nu,nv);}
 fseek(f,0,SEEK_SET);fwrite(&cnt,4,1,f);fclose(f);}
int main(int n,char**v){const char*S=v[1];if(!strcmp(v[2],"isl")){ta=load(S,"marble_cliff_05");tb=load(S,"marble_cliff_01");tc=load(S,"cliff_side");tg=ta;islands(S,n-3,v+3);return 0;}char p[600];size_t N=(size_t)W*H;Z=malloc(N*4);Zo=malloc(N*4);C=malloc(N*3);FILE*f;sprintf(p,"%s/geo/H.raw",S);f=fopen(p,"rb");fread(Z,4,N,f);fclose(f);sprintf(p,"%s/geo/Ho.raw",S);f=fopen(p,"rb");fread(Zo,4,N,f);fclose(f);sprintf(p,"%s/geo/C.raw",S);f=fopen(p,"rb");fread(C,3,N,f);fclose(f);
 double px=atof(v[2]),py=atof(v[3]);float eye=atof(v[4]),L=atof(v[5]);int w=atoi(v[6]),h=atoi(v[7]);float e0=atof(v[8])*M_PI/180,e1=atof(v[9])*M_PI/180;
 ta=load(S,"marble_cliff_05"),tb=load(S,"marble_cliff_01"),tc=load(S,"cliff_side"),tg=load(S,"aerial_grass_rock");
 v3*P=malloc((size_t)w*h*12),*Q=malloc((size_t)w*h*12),*Nn=malloc((size_t)w*h*12);float*D=malloc((size_t)w*h*4),*Rk=malloc((size_t)w*h*4);unsigned char*col=calloc((size_t)w*h,4);
 for(size_t i=0;i<(size_t)w*h;i++)D[i]=-1;
 #pragma omp parallel for schedule(dynamic,16)
 for(int c=0;c<w;c++){double a=(c+.5)/w*2*M_PI,dx=sin(a),dy=-cos(a);float pd=0,pe=-1.5,me=-2,md=0;int r=0;double d=70;while(d<17000&&r<h){float z=hz(Z,px+dx*d/2,py+dy*d/2);if(z<-1e8)break;float yy=z-L;float el=atan2f(yy-eye,d);if(el>me){me=el;md=d;}
   while(r<h){float er=e0+(e1-e0)*(r+.5f)/h;if(er>el)break;float t=pd>0&&el>pe?(er-pe)/(el-pe):1;t=t<0?0:t;float dd=pd>0?pd+(d-pd)*t:d;D[(size_t)r*w+c]=dd;P[(size_t)r*w+c]=V(dx*dd,eye+dd*tanf(er),dy*dd);r++;}
   pd=d;pe=el;d+=d<900?.5:d/1800;}if(r>0&&r<h&&md>0){D[(size_t)r*w+c]=md;P[(size_t)r*w+c]=V(dx*md,eye+md*tanf(me),dy*md);}}
 float da=2*M_PI/w;
 #pragma omp parallel for schedule(dynamic,8)
 for(int r=0;r<h;r++)for(int c=0;c<w;c++){size_t i=(size_t)r*w+c;if(D[i]<0)continue;v3 q=P[i];float gx=px+q.x/2,gy=py+q.z/2,d=D[i],fp=d*da;float s=d<1500?1.5:2.5;float hx=(hz(Z,gx+s,gy)-hz(Z,gx-s,gy))/(4*s),hy=(hz(Z,gx,gy+s)-hz(Z,gx,gy-s))/(4*s);v3 nn=norm(V(-hx,1,-hy));float sl=sqrtf(hx*hx+hy*hy);float rk=ss(1.0f,1.75f,sl+.25f*vn(q.x/18,q.y/18,q.z/18));Rk[i]=rk;
  float dsp=0;if(rk>.01f){q=shape(q,nn,rk,fp);}
  else dsp=0; if(rk<.99f){q.y+=(1-rk)*(.8f*fbm(q.x/9,3,q.z/9,3)*ss(1,3,9/fp));} Q[i]=q;}
 #pragma omp parallel for schedule(dynamic,8)
 for(int r=0;r<h;r++)for(int c=0;c<w;c++){size_t i=(size_t)r*w+c;if(D[i]<0)continue;int cr=(c+1)%w,cll=(c+w-1)%w;size_t iu=r+1<h&&D[i+w]>0?i+w:i,id=r>0&&D[i-w]>0?i-w:i,ir=(size_t)r*w+cr,il=(size_t)r*w+cll;if(D[ir]<0)ir=i;if(D[il]<0)il=i;v3 q=Q[i];float d=D[i],fp=d*da;float lim=d*.03f+3;if(fabsf(D[iu]-d)>lim)iu=i;if(fabsf(D[id]-d)>lim)id=i;if(fabsf(D[ir]-d)>lim)ir=i;if(fabsf(D[il]-d)>lim)il=i;v3 nn=norm(cross(sub(Q[iu],Q[id]),sub(Q[ir],Q[il])));if(iu==id||ir==il)nn=V(0,1,0);if(nn.x*q.x+nn.y*(q.y-eye)+nn.z*q.z>0)nn=V(-nn.x,-nn.y,-nn.z);Nn[i]=nn;
  float gx=px+P[i].x/2,gy=py+P[i].z/2;int X=gx,Y=gy;float O[3]={0,0,0},B[3]={0,0,0};int nb=0;for(int k=0;k<3;k++){float a=gx-X,b=gy-Y;unsigned char*z=C+((size_t)Y*W+X)*3+k;O[k]=powf(((z[0]*(1-a)+z[3]*a)*(1-b)+(z[W*3]*(1-a)+z[W*3+3]*a)*b)/255,2.2);}
  for(int j=-8;j<=8;j+=4)for(int e=-8;e<=8;e+=4){int xx=X+e,y2=Y+j;if(xx<0||y2<0||xx>=W||y2>=H)continue;unsigned char*z=C+((size_t)y2*W+xx)*3;for(int k=0;k<3;k++)B[k]+=powf(z[k]/255.f,2.2);nb++;}for(int k=0;k<3;k++)B[k]/=nb;
  float lo=(O[0]+O[1]+O[2])/3+1e-3f,lb=(B[0]+B[1]+B[2])/3+1e-3f,rk=Rk[i],alt=hz(Zo,gx,gy); float g[3];
  // soft ground: keep the photo's hue, even out its baked shadows
  float gr=ss(1.0f,1.18f,O[1]/(.5f*(O[0]+O[2])+1e-3f)); float tl=powf(lo/.10f,.55f)*.10f; for(int k=0;k<3;k++)g[k]=O[k]/lo*tl; {float o[4];tri(&tg,q,V(0,1,0),14,fp,o);float m=(o[0]+o[1]+o[2])/3/.125f;tri(&tg,V(q.x+5,0,q.z+3),V(0,1,0),4.3f,fp,o);m*=mixf(1,(o[0]+o[1]+o[2])/3/.125f,.8f);m*=1+.7f*vn(q.x/2.6f,1,q.z/2.6f)*ss(1,3,2.6f/fp)+.5f*vn(q.x/8,2,q.z/8);for(int k=0;k<3;k++)g[k]*=m;} g[0]*=mixf(1,.92f,gr);g[1]*=mixf(1,1.12f,gr);g[2]*=mixf(1,.72f,gr);
  // rock
  float R[3];rockcol(q,nn,fp,B[0]/lb,B[1]/lb,B[2]/lb,R);
  // plants on ledges
  float led=ss(.30f,.62f,nn.y+.24f*vn(q.x/4,q.y/4,q.z/4))*ss(2100,1500,alt)*ss(-.55f,.05f,vn(q.x/45,q.y/45,q.z/45)+.25f);float G[3]={.062f,.095f,.022f};float gv=.7f+.8f*cl(.5f+.5f*vn(q.x/3,q.y/3,q.z/3));
  float rgb[3];for(int k=0;k<3;k++){rgb[k]=mixf(g[k],R[k],rk);rgb[k]=mixf(rgb[k],G[k]*gv,led*rk);}
  // snow on the high peaks
  float sn=ss(1850,2350,alt+260*fbm(q.x/420,1,q.z/420,4))*ss(.16f,.46f,nn.y+.14f*vn(q.x/30,q.y/30,q.z/30));if(alt>2300&&lo>.42f)sn=fmaxf(sn,.9f);float sw[3]={.80f,.83f,.88f};for(int k=0;k<3;k++)rgb[k]=mixf(rgb[k],sw[k],sn);
  // wet dark band at the waterline
  float wet=ss(2.2f,.3f,q.y+.8f*vn(q.x/6,0,q.z/6));for(int k=0;k<3;k++)rgb[k]*=mixf(1,.38f,wet);
  for(int k=0;k<3;k++){float t=powf(cl(rgb[k]),1/2.2f)*255+.5f;col[i*4+k]=t>255?255:t;}col[i*4+3]=255;}
 sprintf(p,"%s/far/grid.bin",S);f=fopen(p,"wb");int hd[2]={w,h};fwrite(hd,4,2,f);fwrite(Q,12,(size_t)w*h,f);fwrite(D,4,(size_t)w*h,f);fwrite(col,4,(size_t)w*h,f);fwrite(Nn,12,(size_t)w*h,f);fclose(f);long k=0;float mx=0;for(size_t i=0;i<(size_t)w*h;i++)if(D[i]>0){k++;float e=((i/w)+.5f)/h;if(e>mx)mx=e;}printf("%ld points, top at %.1f deg\n",k,(e0+(e1-e0)*mx)*180/M_PI);return 0;}
