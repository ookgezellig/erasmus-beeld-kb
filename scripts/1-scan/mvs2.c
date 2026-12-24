#include <math.h>
#include <stdlib.h>
#include <string.h>
#define MS 8
typedef float f;
#define NP 36
static inline f rnd(unsigned*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return (*s&0xffffff)/(f)0x1000000;}
typedef struct{int n,W,H;const f*img;f fx,cx,cy;const f*si[MS];int sw[MS],sh[MS];f A[MS][9],b[MS][3];int step,topk;}J;
static f cost(const J*j,int x,int y,const f*h,const f*wt,f m1,f v1,const f*p1,const int*ox,const int*oy,f*per){
  // h: d, nx,ny,nz ; plane n.X = dp
  f rx=(x-j->cx)/j->fx,ry=(y-j->cy)/j->fx; f nr=h[1]*rx+h[2]*ry+h[3]; if(nr>-0.12f) return 2;
  f dp=h[0]*nr; f c[MS];
  for(int s=0;s<j->n;s++){
    // x2 ~ A*r*(1/(..)) : X = r * dp/(n.r) -> x2 ~ A r + b (n.r)/dp
    f H[9]; for(int a=0;a<3;a++)for(int q=0;q<3;q++)H[a*3+q]=j->A[s][a*3+q]+j->b[s][a]*h[1+q]/dp;
    f px=H[0]*rx+H[1]*ry+H[2],py=H[3]*rx+H[4]*ry+H[5],pz=H[6]*rx+H[7]*ry+H[8]; f i=1/j->fx;
    f dx0=H[0]*i,dx1=H[3]*i,dx2=H[6]*i,dy0=H[1]*i,dy1=H[4]*i,dy2=H[7]*i; const f*im=j->si[s];int W=j->sw[s],Hh=j->sh[s];
    f a1=0,a2=0,a12=0;int bad=0; f val[NP];
    #pragma GCC ivdep
    for(int k=0;k<NP;k++){f z=pz+ox[k]*dx2+oy[k]*dy2; f u=(px+ox[k]*dx0+oy[k]*dy0)/z,v=(py+ox[k]*dx1+oy[k]*dy1)/z;
      int ok=(z>0)&(u>=0)&(v>=0)&(u<W-2)&(v<Hh-2); bad+=!ok; u=ok?u:0;v=ok?v:0; int iu=(int)u,iv=(int)v; f fu=u-iu,fv=v-iv; const f*q=im+(long)iv*W+iu;
      val[k]=(1-fv)*((1-fu)*q[0]+fu*q[1])+fv*((1-fu)*q[W]+fu*q[W+1]);}
    if(bad){c[s]=2;continue;}
    for(int k=0;k<NP;k++){a1+=wt[k]*val[k];}
    for(int k=0;k<NP;k++){f e=val[k]-a1;a2+=wt[k]*e*e;a12+=wt[k]*e*p1[k];}
    f cc=1-a12/sqrtf(a2*v1+1e-3f*1); if(a2<1.0f)cc=1; c[s]=cc<0?0:cc>2?2:cc;
  }
  if(per)memcpy(per,c,sizeof(f)*j->n);
  // mean of best k
  int K=j->topk<j->n?j->topk:j->n; f sum=0; for(int a=0;a<K;a++){int m=a;for(int q=a+1;q<j->n;q++)if(c[q]<c[m])m=q; f t=c[a];c[a]=c[m];c[m]=t;sum+=c[a];}
  return sum/K;
}
void run(int W,int H,const f*img,f fx,f cx,f cy,int n,const f**si,const int*sw,const int*sh,const f*A,const f*b,const unsigned char*mask,const f*dinit,f*out/*W*H*4*/,f*cst,int iters,int seed,int step,int topk,f prior){
  J j;j.n=n;j.W=W;j.H=H;j.img=img;j.fx=fx;j.cx=cx;j.cy=cy;j.topk=topk; for(int s=0;s<n;s++){j.si[s]=si[s];j.sw[s]=sw[s];j.sh[s]=sh[s];memcpy(j.A[s],A+9*s,36);memcpy(j.b[s],b+3*s,12);}
  int ox[NP],oy[NP];for(int k=0;k<NP;k++){ox[k]=(k%6)*step*2-5*step;oy[k]=(k/6)*step*2-5*step;}
  int m=5*step+1; unsigned sd=seed*7919+13;
  #define P(o) f wt[NP],p1[NP],ws=0,m1=0,v1=0;{f ic=img[o];for(int k=0;k<NP;k++){f q=img[(o)+oy[k]*W+ox[k]];p1[k]=q;f e=(q-ic);wt[k]=expf(-e*e/(2*28*28)-(ox[k]*ox[k]+oy[k]*oy[k])/(2.f*16*step*step));ws+=wt[k];}for(int k=0;k<NP;k++){wt[k]/=ws;m1+=wt[k]*p1[k];}for(int k=0;k<NP;k++){p1[k]-=m1;v1+=wt[k]*p1[k]*p1[k];}}
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){long o=(long)y*W+x;cst[o]=3; if(x<m||y<m||x>=W-m||y>=H-m||!mask[o])continue; f*h=out+4*o;
    if(iters>0&&h[0]<=0){h[0]=dinit[o]*(1+.012f*(rnd(&sd)*2-1));f a=(rnd(&sd)*2-1)*.8f,b2=(rnd(&sd)*2-1)*.8f;f rx=(x-cx)/fx,ry=(y-cy)/fx;f q=1/sqrtf((a-rx)*(a-rx)+(b2-ry)*(b2-ry)+1);h[1]=(a-rx)*q;h[2]=(b2-ry)*q;h[3]=-q;}
    P(o); cst[o]=cost(&j,x,y,h,wt,m1,v1,p1,ox,oy,0);}
  static const int NX[8]={-1,1,0,0,-5,5,0,0},NY[8]={0,0,-1,1,0,0,-5,5};
  for(int it=0;it<iters;it++)for(int col=0;col<2;col++)for(int y=m;y<H-m;y++)for(int x=m+((y+col+m)&1);x<W-m;x+=2){long o=(long)y*W+x;if(!mask[o])continue;
    f*h=out+4*o;P(o); f rx=(x-cx)/fx,ry=(y-cy)/fx; f best=cst[o];
    for(int q=0;q<8;q++){int xx=x+NX[q],yy=y+NY[q];if(xx<m||yy<m||xx>=W-m||yy>=H-m)continue;long o2=(long)yy*W+xx;if(!mask[o2]||cst[o2]>1.2f)continue;f*g=out+4*o2;
      f num=g[0]*(g[1]*(xx-cx)/fx+g[2]*(yy-cy)/fx+g[3]),den=g[1]*rx+g[2]*ry+g[3];if(den>-.05f)continue;f t[4]={num/den,g[1],g[2],g[3]};if(t[0]<.05f)continue;
      f c=cost(&j,x,y,t,wt,m1,v1,p1,ox,oy,0);if(c<best){best=c;memcpy(h,t,16);}}
    f ds=.015f/(1<<it),as=.6f/(1<<it);
    for(int q=0;q<4;q++){f t[4];t[0]=h[0]*(1+((q==1)?0:ds*(rnd(&sd)*2-1)));if(q==3){t[0]=dinit[o]*(1+.02f*(rnd(&sd)*2-1));}
      t[1]=h[1];t[2]=h[2];t[3]=h[3];if(q!=2){t[1]+=as*(rnd(&sd)*2-1);t[2]+=as*(rnd(&sd)*2-1);t[3]+=as*(rnd(&sd)*2-1);f l=1/sqrtf(t[1]*t[1]+t[2]*t[2]+t[3]*t[3]);t[1]*=l;t[2]*=l;t[3]*=l;}
      f c=cost(&j,x,y,t,wt,m1,v1,p1,ox,oy,0);if(c<best){best=c;memcpy(h,t,16);}}
    cst[o]=best;}
}
