"""W116 nose loft. s in metres from front bumper, x from centreline."""
from shape import *
import shape

def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def rim(s,B,width,h,belt):
 t=(s-.296)/(B-.296)
 q=smooth((s-.296)/.29)
 x=width(s,belt(s)+.09086)
 return (x*q+(1-q)*(.885+.006*t) if s>=.296 else min(.876,x+.018), (.766+.142*t-.04814*t*t) if s>=.296 else .755)
def stations(rows,B,far):
 if not far:rows=sorted(set(rows+list(lin(.296,.48,18))+[.297,.299,.304,.309]+[.296+v*(B-.296) for v in [.86,.885,.902,.918,.936,.953,.971,.985]]))
 return rows
def build(B,ss,screen,width,h,top,belt,far):
 # Spine, flanks of radiator pressing, shut line, wing and lamp return.
 rows=[s for s in ss if .296<=s<=B]

 ts=(np.array(rows)-.296)/(B-.296)
 # Use a common parameter along the perimeter. Separate the two radii of
 # the headlight brow and the raised centre where they meet the grille.
 xs=np.array([0,.012,.043,.10,.20,.29,.33,.355,.37,.379,.385,.390,.395,.401,.407,.415,.425,.44,.47,.52,.58,.64,.70,.735,.769])
 if far:xs=xs[[0,4,6,8,9,12,14,17,19,22,24]]
 theta=lin(0,pi/2,6 if far else 15)[1:]
 xx=np.r_[xs,.769+.116*np.sin(theta)]
 k=(xs-.407)/.362
 zz=np.r_[np.where(xs<.385,.058+.042*(xs/.379)**2,.104+.027*np.maximum(k,0)+.008*np.maximum(k,0)**2),.139+.157*(1-np.cos(theta))]
 lip=np.r_[.761+.005*np.maximum(0,k),.766+0*theta]
 mask=np.array([1-smooth((x-.379)/.028) for x in xx])
 lip+=mask*(.076-.017*(np.minimum(xx,.379)/.379)**4)
 edge=width(B,h(B))
 cut=np.where(xx==.70)[0][0]
 def section(s,t):
  # Longitudinal radii at the leading edge, changing gradually to the flatter
  # rear portion at the curved windscreen rubber.
  y0=lip

  u=xx.copy()
  v=xx/.70
  stripe=.393+.027*t
  crown=.051*(1-t)**1.35*(1-np.tanh((u-stripe)/(.028+.043*t)))*.5
  wing=.824+.147*t-.024*t*t
  main=wing+.014*(1-(u/.70)**2)+crown
  main+=.002*(1-t)*np.exp(-(u/.008)**2)
  y=main-(.838-.014*v*v+.051*(1-np.tanh((u-.393)/.028))*.5+.002*np.exp(-(u/.008)**2)-y0)*np.exp(-((t/.026)**.71))
  # Wing meets the shoulder line along the exact same vertices as the side.
  xr,yr=top(s)
  ar=np.r_[np.zeros(len(xs)),theta/(pi/2)]
  roll=(.006*ar+.037*ar**2+.029*ar**5)
  roll*= (1-np.exp(-t/.038))
  y-=roll
  y+=(yr-y[-1])*ar**3
  w=smooth((t-.58)/.42)
  x=xx+.053*t*np.minimum(v,1)
  # Reparameterise the wing roll so its outer tangent points downwards.
  x+=((xr-x[-1])*(1-np.cos(ar*pi/2)))
  x+=(xr-x[len(xs)-1])*(ar-np.sin(ar*pi/2))*smooth(t/.13)*.29
  # Match glass base and then continue onto the small lead-in beside the A post.
  b=np.empty_like(x)
  # Follow the actual pillar return and the two upper side strips.
  a=np.r_[0,theta/(pi/2)]
  rr=np.array([0,1,2,3,4,4.5,5])/5 if far else np.array([0,2,4,6,8,11,14])/14
  mid=belt(B)+.81*(h(B)-belt(B))
  b[len(xs)-1:]=np.interp(a,rr,[*lin(.786,edge,5),width(B,mid),top(B)[0]])
  b[:len(xs)-1]=xs[:-1]/.7*.754
  b[cut:len(xs)]=np.interp(xs[cut:],[.70,.769],[.754,.786])
  x+=(b-(xx+.053*np.minimum(v,1)+(top(B)[0]-.938)*(1-np.cos(ar*pi/2))+(top(B)[0]-.822)*(ar-np.sin(ar*pi/2))*.29))*w
  cy=np.array([screen(1,min(1,z/.786),0)[1] for z in b])
  cy[len(xs)-1:]=np.interp(a,rr,[*(h(B)+(.0 if far else .01)*np.sin(lin(0,pi,5))),mid,top(B)[1]])
  y+=(cy-(.947+.014*(1-v*v)-(.006*ar+.037*ar**2+.029*ar**5)+ (top(B)[1]-(.947+.014*(1-(.885/.70)**2)-.072))*ar**3))*w
  z=zz+(B-zz)*t-.12*(1-np.minimum(b/.786,1)**2)*t*t
  y[-1]=yr;x[-1]=xr
  return np.stack([x,y,z],1)
 grid=np.stack([section(s,t) for s,t in zip(rows,ts)])
 for d in (-1,1):
  q=grid*[d,1,1]
  patch('bonnet',range(len(xx)),range(len(ts)),lambda i,j:q[j,i],(.6*d,1,-.6),lambda i,j:(.003+.994*ts[j],.5+.498*d*i/(len(xx)-1)))
  a,_,norm,_=shape.blocks[shape.obj][-1]
  norm[:,:,0][abs(a[:,:,0])<1e-8]=0;norm[:]=unit(norm)
  if not far:
   pipe('black',q[:np.searchsorted(ts,.899)+1,cut]+[0,.00025,-.0001],.0021,(1,0,0),6)
   pipe('black',q[np.searchsorted(ts,.899),:cut+1]+[0,.00035,0],.0019,(0,0,1),6)

   # Stainless scuttle intake strips follow the curved shut line.
   # Interpolate on the actual triangular panel to avoid floating trim.
   def loc(v,t):
    i=min(len(xs)-2,np.searchsorted(xs,v)-1)
    j=np.searchsorted(ts,t)-1
    a=(v-xs[i])/(xs[i+1]-xs[i]);b=(t-ts[j])/(ts[j+1]-ts[j])
    return q[j,i]*(1-max(a,b))+q[j+1,i+1]*min(a,b)+q[j,i+1]*max(0,a-b)+q[j+1,i]*max(0,b-a)
   def vent(v,t):
    x=.034+v*.536
    return loc(x,.922+t*.046)+[0,.0016,0]
   patch('black',lin(0,1,53),lin(0,1,4),vent,(0,1,0))
   for j in [0,1]:
    pipe('chrome',[vent(v,j) for v in lin(0,1,42)],.0025,(0,0,1),6)
   for v in lin(.004,.996,47):
    pipe('chrome',[vent(v,t)+[0,.0017,0] for t in (0,.33,.66,1)],.002,(1,0,0),5)
