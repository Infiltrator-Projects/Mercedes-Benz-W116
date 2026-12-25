#include<bits/stdc++.h>
using namespace std;
struct V{float x,y,z,u,v,n,m,k;};
int main(int argc,char**argv){
 ifstream f(argv[1],ios::binary|ios::ate);vector<V> vs(f.tellg()/sizeof(V));f.seekg(0);f.read((char*)vs.data(),vs.size()*sizeof(V));
 vector<unsigned char> rgb(1024*1024*3);
 int i=atoi(argv[2]);int W=atoi(argv[3]),H=W/2;float a[]={.728,0.,-.806},e[]={.197,.04,.165};
 float C=cos(a[i]),S=sin(a[i]),D=cos(e[i]),G=sin(e[i]);
 float X=1e6,Y=X,A=-X,B=-X;
 for(auto&t:vs){
  t.y-=.72;float x=S*t.x-C*t.z,y=C*G*t.x-D*t.y+S*G*t.z,z=C*D*t.x+G*t.y+S*D*t.z;
  float k=i==0?5.78f:25.f;z=1/(k-z);x*=z;y*=z;t.x=x;t.y=y;t.z=z;X=min(X,x);A=max(A,x);Y=min(Y,y);B=max(B,y);
 }
 float scale=.91*min(W/(A-X),H/(B-Y));
 for(auto&t:vs){t.x=(t.x-(X+A)*.5)*scale+W*.5;t.y=(t.y-(Y+B)*.5)*scale+H*.5;}
 vector<float> z(W*H,-1e8);vector<unsigned char> out(W*H*4);vector<int> pixel(W*H,-1);vector<float> light(W*H);
 for(int l=0;l<vs.size();l+=3){
  auto a=vs[l],b=vs[l+1],c=vs[l+2];float i=b.x-a.x,j=b.y-a.y,k=c.x-a.x,m=c.y-a.y,det=i*m-j*k;if(det>=-1e-7)continue;
  for(int y=int(min({a.y,b.y,c.y}));y<=max({a.y,b.y,c.y});y++)for(int x=int(min({a.x,b.x,c.x}));x<=max({a.x,b.x,c.x});x++){
   float p=((x+.5f-a.x)*m-(y+.5f-a.y)*k)/det,q=(i*(y+.5f-a.y)-j*(x+.5f-a.x))/det,r=1-p-q;
   if(min({p,q,r})<0)continue;
   int pos=y*W+x;float depth=r*a.z+p*b.z+q*c.z;if(z[pos]>=depth)continue;z[pos]=depth;r*=a.z/depth;p*=b.z/depth;q*=c.z/depth;
   int u=clamp(int(1024*(r*a.u+p*b.u+q*c.u)),0,1023),v=clamp(int(1024*(r*a.v+p*b.v+q*c.v)),0,1023);
   float nx=r*a.n+p*b.n+q*c.n,ny=r*a.m+p*b.m+q*c.m,nz=r*a.k+p*b.k+q*c.k;
   float shade=.745+.071*ny+.27*max(0.f,.53f*nx+.78f*ny+.30f*nz)+.08*abs(nx)+.095*abs(nz);
   pixel[pos]=3*(1024*v+u);light[pos]=shade;
  }
 }
 for(int j=4;j<argc;j++){if(!ifstream(argv[j],ios::binary).read((char*)rgb.data(),rgb.size()))return 2;
  for(int p=0;p<W*H;p++)if(pixel[p]>=0){
   for(int c=0;c<3;c++)out[4*p+c]=clamp(light[p]*rgb[pixel[p]+c],0.f,255.f);
   out[4*p+3]=255;
  }
  cout.write((char*)out.data(),out.size()); cout.flush();
 }
}
