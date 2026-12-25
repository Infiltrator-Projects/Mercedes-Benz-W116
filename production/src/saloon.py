"""Surface construction, wheel housings, interior, glazing and trim."""
from shape import *
def assemble(p,far):
 init(p,far)
 L,T,B,C,A,Z,r=p.L,p.W/2,p.B,p.C,p.A,p.Z,p.rad
 vintage=p.f in (114,115,116,123);modern=not vintage
 longtop=p.wagon or p.amb;g=ute=False
 f=.152;e=L-.146
 floor0=.198
 def h(s):
  return interp(s,[f,f+.11,A,B,Z,e-.27,e-.09,e],[p.nose,p.nose+.024,p.cowl-.027,p.cowl,p.deck+.016,p.deck+.005,p.deck-.014,p.deck-.049])
 def width(s,y):
  taper=max(0,1-min(s-f,e-s)/(.499 if vintage else .713))
  lip=.016
  flare=lip*max(0,1-(min(abs(s-A),abs(s-Z))/.59)**2)
  return T-.096*taper*taper+flare-.05*taper*max(0,(.449-y)/.26)+interp(y,[floor0,.29,.37,.56,.62,.68,.805,.878,.917,.96],[-.132,-.086,-.054,-.018,-.008,-.014,-.019,-.029,-.048,-.076])
 def crown(s,t):
  bead=.006*math.exp(-((abs(t)-.747)/.031)**2)-.013*math.exp(-((abs(t)-.855)/.067)**2)
  return h(s)+(.052 if s<=B else .037)*(1-t**4)-bead+.008*math.exp(-((abs(t)-.91)/.048)**2)
 def uvside(d,s,y):return (s/L if d==1 else 1-s/L,1-min(.985,y/(1.045*p.roof)))
 span=1.158*r
 def bottom(s):
  q=min(abs(s-A),abs(s-Z))/span
  return floor0+(2*r+.041-floor0)*max(0,1-q**2.25)**.418
 arcs=[[a-span*cos(t) for t in seq(22,11,0,pi)] for a in [A,Z]]
 ss=sorted(set([f,f+.03,f+.11,f+.225,B,p.M,C,e-.27,e-.09,e-.038,e]+arcs[0]+arcs[1]+list(lin(B,C,6))))
 for d,n in [(1,'left'),(-1,'right')]:
  def side(s,t):
   y=bottom(s)*(1-t)+h(s)*t
   tuck=.082*max(0,(.372-y)/.174)**2*(max(0,1-(s-f)/.348)-max(0,1-(e-s)/.348))
   return d*width(s,y),y,s+tuck
  patch(n,ss,[0,.57,.91,1] if far else [0,.04,.123,.22,.347,.43,.58,.7,.82,.96,1],side,(d,0,0),lambda s,t:uvside(d,s,side(s,t)[1]))
  for a,arc in zip([A,Z],arcs):
   patch('well',arc,S,lambda s,t:(d*(width(s,bottom(s))*(1-t)+.507*t),bottom(s),s),lambda q:([0,r,a]-q)*[0,1,1],lambda s,t:((s-a)/span*.5+.5,t))
   patch('well',arc,S,lambda s,t:(d*.507,floor0*(1-t)+bottom(s)*t,s),(d,0,0),lambda s,t:((s-a)/span*.5+.5,t))
   if not far:
    def flare(s,t):
     q=s+(s-a)*.075*t
     y=bottom(s)+(bottom(s)-floor0)*.074*t
     return (d*(width(q,y)+.003+.012*(1-t)**.5),y,q)
    patch(n,arc,[0,.34,.87,1],flare,(d,0,0),lambda s,t:uvside(d,flare(s,t)[2],flare(s,t)[1]))
    pipe('black',[flare(s,0)for s in arc],.0045,(d,0,0),5)
  if not far:
   for u,v in [(f+.148,A-span*.865),(A+span*.865,Z-span*.865),(Z+span*.865,e-.074)]:
    for y,nm,th,distance in [(.571,'black',.013,.011),(.584,'chrome',.006,.017),(.562,'chrome',.0025,.018)]:
     pipe(nm,[(d*(width(s,y)+distance),y,s) for s in lin(u,v,14)],th,(0,1,0),6,th)
   patch('sill',lin(A+span,Z-span,17),S,lambda s,t:(d*(width(s,.21+.082*t)+.005),.21+.082*t,s),(d,0,0),lambda s,t:((s-A)/L,1-t))
   pipe('chrome',[(d*(width(s,.299)+.007),.299,s) for s in lin(A+span,Z-span,11)],.008,(0,1,0),5)
   for s in [B-.022,p.M,p.E]:
    yy=lin(.298 if s!=p.E else .568,.929,18)
    def seam(y):
     return s if s==p.M else s+.14*max(0,.798-y)**2 if s<p.M else s-.024+.118*((.907-y)/.334)**2
    path=[(d*(width(seam(y),y)+.004),y,seam(y)) for y in yy if y>bottom(seam(y))]
    pipe('black',path,.0032,(1,0,0),5)
 box('underside',(0,floor0+.035,(f+e)/2),(1.03,.061,e-f-.16))
 for u,v in [(f+.078,A-span),(A+span,Z-span),(Z+span,e-.078)]:
  patch('underside',[u,v],S,lambda s,t:((2*t-1)*width(s,floor0),floor0,s),(0,-1,0),lambda s,t:((s-u)/(v-u),t))
 for nm,u,v in [('bonnet',f,B),('boot',C,e)]:
  pts=sorted(set([u,v]+[s for s in ss if u<s<v]+([] if far else list(lin(u,v,8)))))
  def surf(s,t):return t*width(s,h(s)),crown(s,t),s
  patch(nm,pts,[-1,-.73,0,.73,1] if far else [-1,-.976,-.925,-.862,-.8,-.747,-.708,-.52,-.3,0,.3,.52,.708,.747,.8,.862,.925,.976,1],surf,(0,1,0),lambda s,t:((s-u)/(v-u),.5+.498*t))
  # The front and rear leading edges share the same tessellation as the end panels.
  if not far:
   for d in [-1,1]:
    pipe('black',[np.array(surf(s,d*.747))+[0,.0017,0] for s in pts],.0022)

    # keep the shoulder under the hood and fender continuous
    patch('left' if d==1 else 'right',pts,S,lambda s,t:(d*(width(s,h(s))-.025*t),h(s)-.045+.046*t,s),(d,0,0),lambda s,t:(.25+.34*(s-u)/(v-u),.5+.066*t))
 for d,s,n in [(1,f,'nose'),(-1,e,'tail')]:
  def endpanel(t,v):
   y=floor0+(crown(s,t)-floor0)*v
   return t*width(s,y*(1-v**12)+h(s)*v**12),y,s+d*.082*max(0,(.372-y)/.174)**2
  patch(n,[-1,-.73,0,.73,1] if far else [-1,-.976,-.925,-.862,-.8,-.747,-.708,-.52,-.3,0,.3,.52,.708,.747,.8,.862,.925,.976,1],seq(12,5),endpanel,(0,0,-d),lambda t,v:(.5+.497*d*t,1-v))
 group('glass')
 rake=p.rake;rake2=p.fall;roofheight=p.roof-.074
 def border(v):return T-.088-p.tuck*v+.025*sin(pi*v)
 def end(v,d):return B+rake*v+.058*v**6 if d==1 else C-rake2*v-.049*v**7
 def fy(s,v):return h(s)*(1-v)+roofheight*v+.012*sin(pi*v)
 def screen(d,u,v):
  s=end(v,d);return border(v)*u,fy(s,v)+(.052-.017*v)*(1-u**4),s-d*(1-u*u)*((.018 if g else .12)-(.004 if g else .065)*v)
 for d,face in [(1,'wind'),(-1,'rear')]:
  if p.opened and d<0:continue
  patch(face,seq(17,7,-1,1),seq(13,5),lambda u,v:screen(d,u,v),(0,.39,-d),lambda u,v:(.5+.499*d*u,1-v))
  if p.opened:
   patch(face,seq(17,7,-1,1),seq(13,5),lambda u,v:np.array(screen(d,u,v))+[0,0,.004],(0,-.39,d),lambda u,v:(.5-.499*u,1-v))
  if not far:
   for v in S:pipe('black'if modern or g else'chrome',[screen(d,u,v)for u in lin(-1,1,12)],.01)
   if d==1:
    for j in [-.429,.419]:
     pipe('black',[np.array(screen(1,j+u,.083+.021*u))+[0,.009,-.016]for u in lin(-.405,.405,13)],.0065)
     pipe('black',[np.array(screen(1,j+.31*t,.076-.053*t))+[0,.013,-.012]for t in lin(0,1,7)],.006)
     tube('chrome',screen(1,j+.31,.023),np.array(screen(1,j+.31,.023))+[0,.021,-.012],.011,8,'black')
  if d==1 or not longtop:
   def cowl(u,t):
    x,y,z=screen(d,u,0);s=B if d==1 else C
    return x,crown(s,x/T)*(1-t)+y*t,s-d*.136*(1-t)+(z-s)*t
   patch('cowl' if d==1 else 'boot',seq(10,5,-1,1),S,cowl,(0,1,0),lambda u,t:((u+1)/2,t))
 if not p.opened:
  def roof(u,v):
   x,y,z=(1-v)*np.array(screen(1,u,1))+v*np.array(screen(-1,u,1))
   return (x-.023*u*sin(pi*v),y+((.017+.018*u*u) if g else (.038+.010*u*u))*sin(pi*v),z)
  patch('roof',seq(17,7,-1,1),seq(13,6),roof,(0,1,0),lambda u,t:(t,.5+.498*u))
 else:
  for sign,face in [(1,'left'),(-1,'right')]:
   patch('extraR',seq(9,4,B,C),S,lambda s,t:(sign*(border(0)-.014*t),h(s)*(1-t)+.57*t,s),(-sign,0,0),lambda s,t:((s-B)/(C-B),t))
  box('black',(0,.573,(C+B)/2),(1.39,.044,C-B))
  for s in ([p.M-.18] if p.coupe and C-B<1.56 else [p.M-.18,C-.24]):
   for d in (-1,1):
    box('extraR',(d*.344,.735,s-.16),(.607,.18,.426))
    box('extraR',(d*.344,.922,s),(.605,.485,.115))
    if not far:box('extraR',(d*.344,1.17,s+.023),(.295,.13,.11))
  box('extraR',(0,1.055,C-.036),(1.444,.144,.28))
  if not far:
   box('extraL',(0,.893,B+.093),(1.44,.186,.168))
   pipe('black',[(.35+.178*cos(t),1.012+.148*sin(t),B+.333+.066*sin(t))for t in lin(0,2*pi,23)],.012,(0,0,1))
   tube('chrome',(.35,.844,B),(.35,1.012,B+.333),.027)
 for d,n in [(1,'left'),(-1,'right')]:
  def edge(s,t):return d*(border(0)*(1-t)+t*width(s,h(s))),h(s)+.01*sin(pi*t),s
  patch(n,seq(10,4,B,C),S,edge,(0,1,0),lambda s,t:uvside(d,s,h(s)+.048*t))
  def frame(u,v):
   s=end(v,1)*(1-u)+end(v,-1)*u
   # The glass is slightly convex across each door.
   inset=(.012*math.sin(pi*v)*math.sin(pi*u))
   return d*(border(v)+inset),fy(s,v),s
  a=.028;b=.859
  def glassframe(u,v):
   left=end(v,1);right=end(v,-1)
   s0=left+.064+.078*v**6
   s1=C-.317-(.327+.033*p.stretch)*v-.097*v**7
   s=s0+u*(s1-s0)
   return frame((s-left)/(right-left),v)
  def pillar(u,v,back):
   left=end(v,1);right=end(v,-1)
   inner=glassframe(1 if back else 0,v)[2]
   return frame((inner-left+u*(right-inner))/(right-left) if back else u*(inner-left)/(right-left),v)
  for x,y in [(0,a),(b,1)]:
   if p.opened and x!=0:continue
   patch(n,seq(5,2),seq(13,5),lambda u,v:pillar(u,v,x!=0),(d,0,0),lambda u,v:uvside(d,pillar(u,v,x!=0)[2],pillar(u,v,x!=0)[1]))
  if not p.opened:
   if p.amb:
    patch('sideL' if d==1 else 'sideR',seq(6,3),seq(6,3),lambda u,v:frame(a+(.359-a)*u,v),(d,0,0),lambda u,v:(u if d==1 else 1-u,1-v))
    patch('extraL' if d==1 else 'extraR',seq(9,4),seq(6,3),lambda u,v:frame(.359+(b-.359)*u,v),(d,0,0),lambda u,v:(u if d==1 else 1-u,1-v))
   else:patch('sideL'if d==1 else 'sideR',seq(15,7),seq(13,5),glassframe,(d,0,0),lambda u,v:(u if d==1 else 1-u,1-v))
   patch('roof',seq(13,6),S,lambda t,v:(d*(border(1)-.023*v*sin(t*pi)),roofheight+(.035 if g else .048)*v*sin(t*pi),end(1,1)*(1-t)+t*end(1,-1)),(d,0,0),lambda t,v:(t,.5+d*(.497-.024*v)))
   for s0,w in [(p.M,.064),(p.E-.464,.022)]:
    def post(v):
     start=end(v,1);u=(s0-(-.008 if w>.03 else .01)*v-start)/(end(v,-1)-start)
     return np.array(frame(u,v))+[d*.009,0,0]
    patch('black',S,seq(9,5),lambda t,v:post(v)+[0,0,(t-.5)*w],(d,0,0))
    if not far:
     for sign in [-1,1]:
      pipe('chrome',[post(v)+[d*.007,0,sign*w*.46]for v in lin(0,1,10)],.006,(1,0,0),5)
   if not far:
    for u in S:
     pipe('chrome',[glassframe(u,v)for v in lin(0,1,13)],.011,(1,0,0),6)
     pipe('black',[np.array(glassframe(u,v))+[d*.004,0,.016*(1-2*u)]for v in lin(0,1,13)],.006,(1,0,0),5)
     pipe('chrome',[frame(u,v)for v in lin(0,1,13)],.008,(1,0,0),6)
    for v in S:
     pipe('chrome',[np.array(frame(u,v))+[d*.006,0,0] for u in lin(0,1,15)],.012,(1,0,0),6)
     pipe('black',[np.array(glassframe(u,.034+.932*v))+[d*.004,0,0] for u in lin(0,1,15)],.006,(1,0,0),5)
  if not far:
   for s in [p.M-.235,p.E-.256]:
    y=h(s)-.137
    box('black',(d*(width(s,y)+.007),y+.016,s+.079),(.014,.032,.176))
    patch('handle',lin(0,1,9),S,lambda u,v:(d*(width(s,y)+.013+.024*sin(pi*u)),y+.031*v,s+.158*u),(d,0,0))
    box('chrome',(d*(width(s,y)+.017),y+.014,s+.177),(.026,.028,.026))
    tube('black',(d*(width(s,y)+.031),y+.014,s+.177),(d*(width(s,y)+.035),y+.014,s+.177),.007,10,'chrome')
    pipe('chrome',[(d*(width(s,y)+.016+.027*sin(pi*u)),y+.030,s+.158*u)for u in lin(0,1,9)],.004,(1,0,0),6)
   # Vent in the sail panel, with a chrome rain gutter.
   for j in range(5):
    pipe('sill',[np.array(pillar(u,.158+j*.027,True))+[d*.003,0,0] for u in lin(.39,.71,6)],.002,(1,0,0),4)
   pipe('chrome',[np.array(frame(u,1))+[d*.004,.013,0] for u in lin(0,1,17)],.005,(1,0,0),6)
   x=T+.039;y=h(B)+.084;s=B+.273
   tube('black',(d*(T-.132),y-.08,s-.089),(d*x,y,s),.021,6)
   def mirror(u,v):return d*(x+.178*(u-.5)*(1-.09*(2*v-1)**4)),y+.113*(v-.5)*(1-.143*(2*u-1)**6),s-.048*u
   for sign in S:
    patch('chrome',lin(0,1,6),S,lambda u,t:np.array(mirror(u,sign))-[0,0,.016*t],(0,2*sign-1,0))
    patch('chrome',lin(0,1,6),S,lambda v,t:np.array(mirror(sign,v))-[0,0,.016*t],(d*(2*sign-1),0,0))
   patch('mirror',lin(0,1,6),lin(0,1,5),mirror,(0,0,1))
   patch('frontbar',lin(0,1,6),lin(0,1,5),lambda u,v:np.array(mirror(u,v))-[0,0,.011+.079*sin(pi*u)*sin(pi*v)],(0,0,-1))
   outline=[mirror(v,0)for v in lin(0,1,8)]+[mirror(1,v)for v in lin(0,1,8)[1:]]+[mirror(u,1)for u in lin(1,0,8)[1:]]+[mirror(0,v)for v in lin(1,0,8)[1:]]
   pipe('black',outline,.005,(0,0,1),6)

 group('body')
 trim(p,far,T,f,e,width)
 for axle,a in enumerate([A,Z]):
  for d in (1,-1):wheel(d,a,r,p.track[axle],p.tyre,'alloy' if p.sport or p.late and modern else 'hub',axle=axle)
 return export(None,None,L)
def trim(p,far,T,f,e,width):
 # A sloping chrome frame around the radiator and a recessed matrix behind it.
 gy=.689
 def grille(t,v):
  return (.363-.011*v-.018*(2*v-1)**10)*t,gy+.384*(.5-v),.026+.047*t*t+.037*(1-v)
 patch('grille',seq(21,9,-1,1),seq(13,5),grille,(0,0,-1),lambda t,v:((t+1)*.5,v))
 for d in [-1,1]:
  if not far:
   patch('chrome',lin(0,1,24),S,lambda v,q:np.array(grille(d,v))+[d*.021*q,0,-.002],(0,0,-1))
  patch('chrome',seq(11,4),S,lambda v,q:np.array(grille(d,v))+[d*.013*q,0,.108*q],(d,0,0))
  pipe('chrome',[grille(d,v)for v in seq(12,4)],.019,(1,0,0),6)
 for v in S:
  pipe('chrome',[grille(t,v)for t in seq(17,7,-1,1)],.016,(0,1,0),6)
 patch('chrome',seq(19,8,-1,1),S,lambda t,v:np.array(grille(t,0))+[0,.017*v,.094*v],(0,1,0),lambda t,v:((t+1)*.5,v))
 if not far:
  for d in [-1,1]:
   pipe('chrome',[np.array(grille(d*.965,v))-[0,0,.008] for v in lin(0,1,15)],.009,(1,0,0),6)
  for v in lin(.18,.83,4):
   pipe('chrome',[np.array(grille(t,v))-[0,0,.004] for t in lin(-1,1,17)],.0045,(0,1,0),5)
  pipe('chrome',[np.array(grille(0,v))-[0,0,.005] for v in S],.006,(1,0,0),6)
  tube('chrome',(0,.885,.092),(0,.909,.092),.008,8)
  for z,y,r in [(.092,.944,.038),(e+.007,.831,.044)]:
   pipe('chrome',[(r*cos(t),y+r*sin(t),z) for t in lin(0,2*pi,29)],.0033,(0,0,1),6)
   for a in lin(0,2*pi,4)[:3]:tube('chrome',(0,y,z),(.99*r*sin(a),y+.99*r*cos(a),z),.0034,6)
 # One fluted glass face per side, with a separate wraparound indicator.
 for d in [-1,1]:
  def housing(u,v):
   return d*(.373+.398*u),.805-.228*v+.006*u,.073+.041*u+.012*u*u+.007*(2*v-1)**2
  patch('lamps',seq(9,4),seq(7,3),housing,(0,0,-1))
  # Inset backing just behind the fog lens and upper blade
  box('black',(d*.552,.551,.157),(.387,.05,.056))
  # recessed lens under a sealed metal surround
  for v in S:
   patch('black',seq(8,4),S,lambda u,q:np.array(housing(u,v))+[0,.009*(1-2*v)*q,.092*q],(0,1-2*v,0))
   pipe('black',[housing(u,v) for u in seq(8,4)],.009,(0,1,0),5)
  if not far:
   for v in [.033,.966]:
    pipe('chrome',[np.array(housing(u,v))-[0,0,.002] for u in lin(.025,.978,9)],.004,(0,1,0),6)
   for u in [.338,.352]:
    pipe('chrome',[np.array(housing(u,v))-[0,0,.002] for v in lin(.032,.962,9)],.003,(1,0,0),5)
  def signal(u,v):
   return d*(.771+(.135-.012*(2*v-1)**2)*sin(u*pi*.5)),.811-.237*v,.126+.178*(1-cos(u*pi*.5))
  patch('guard',seq(13,5),seq(7,3),signal,(d,0,-1))
  for v in S:
   pipe('chrome' if v==0 else 'black',[signal(u,v) for u in seq(12,5)],.007,(0,1,0),5)
   patch('frontbar',seq(12,5),S,lambda u,q:np.array(signal(u,v))+[-d*.075*q,.017*(1-2*v)*q,.046*q],(0,1-2*v,0))
  for u in S:pipe('black',[signal(u,v) for v in seq(6,3)],.006,(1,0,0),5)
  pipe('black',[housing(0,v)for v in S],.009,(1,0,0))
  for v in S:
   s=.812 if v==0 else .574
   patch('nose',seq(9,3),S,lambda u,t:(d*(.365+.42*u),s+.028*(1-2*v)*t,.071+.053*u+.091*t),(0,.44*(1-2*v),-1),lambda u,t:(.5+d*(.207+.229*u),.07+.37*v+.07*t))
  patch('bonnet',seq(13,6),S,lambda u,t:(d*(.381+.392*u),.819+.003*u+(.062-.036*u)*t,.102+.039*u+.077*t),(0,.75,-1),lambda u,t:(.053+.12*t,.5+.42*d*u))
  patch('bonnet',seq(13,5),S,lambda u,t:np.array(signal(u,0))+[-d*(.082+.016*u)*t,.041*t,.048*t],(d,.8,-1),lambda u,t:(.101+.14*u,.5+.38*d-.114*t))
  def back(u,v):
   w=max(0,(u-.70)/.30)
   return (d*(.303+.528*min(u/.70,1)+.071*sin(pi*.5*w)),.743-.188*v,e+.072-.032*u-.19*(1-cos(pi*.5*w))+.004*cos(v*10*pi))
  patch('lampL' if d==1 else 'lampR',seq(16,9),seq(21,6),back,(d*.33,0,1))
  patch('boot',seq(12,6),S,lambda u,t:np.array(back(u,0))+[-d*.094*t,.014*t,-.098*t],(0,1,0))
  if not far:
   # Ribbed corner lens has separate end seals and an inboard closing panel.
   for u in S:
    pipe('black',[back(u,v) for v in lin(0,1,8)],.0065,(1,0,0),6)
    patch('black',lin(0,1,7),S,lambda v,t:np.array(back(u,v))+[-d*.047*u*t,0,-.078*t*(1-u)],(d*(2*u-1),0,-.3*u))
  for v in S:
   pipe('black',[back(u,v)for u in seq(16,9)],.006,(0,1,0),5)
   patch('black',seq(16,9),S,lambda u,q:np.array(back(u,v))+[-d*.076*q,0,-.093*q],(0,1-2*v,0))
  if not far:
   for v in lin(.19,.81,4):
    pipe('black',[back(u,v) for u in lin(0,1,21)],.0024,(0,1,0),4)
 # Split upper bumper blades leave room for the grille and the rear plate.
 for d in [1,-1]:
  z=.059 if d==1 else p.L-.056
  for sign in [-1,1]:
   turns=[(0,0),(.365,.008),(.72,.031),(.799,.046),(.857,.067),(.889,.103),(.907,.158),(.917,.276),(.927,.412),(.892,.431),(.821,.448)]
   upper=[(.386 if d==1 else .302,.025),(.728,.048),(.807,.066),(.863,.091),(.898,.131),(.922,.212),(.927,.315),(.923,.415),(.892,.439),(.817,.456)]
   def rail(n,y,points,a,b,dz=0):
    if points==turns and sign==-1:return
    path=[(sign*x,y,z+d*(v+dz)) for x,v in points]
    if points==turns:path=[(-x,h,s) for x,h,s in path[:0:-1]]+path
    if points==upper:
     path.insert(0,(path[0][0]+sign*.006,y,path[0][2]+d*.051))
    if path[0][0]>path[-1][0]:path.reverse()
    pipe(n,path,a,(0,1,0),6 if far else 10,b)
   rail('chrome',.397,turns,.045,.051)
   rail('black',.403,turns,.015,.019,-.043)
   rail('chrome',.515,upper,.033,.029)
   if not far:
    rail('black',.481,upper,.013,.009)
    rail('black',.34,turns,.018,.009,.015)
    box('black',(sign*.612,.46,z+d*.077),(.417,.047,.039))
  if not far:
   for sign in [-1,1]:
    box('black',(sign*.523,.393,z+d*.092),(.466,.093,.096))
  # Return the black impact strip around the rounded shoulders.
  if not far:
   for sign in [-1,1]:
    path=[(sign*x,.464,z+d*q)for x,q in [(.77,.085),(.847,.104),(.886,.136),(.908,.195),(.91,.292),(.893,.419)]]
    pipe('black',path,.027,(0,1,0),6,.017)
  box('black',(0,.407 if d==1 else .599,-.002 if d==1 else e+.043),(.515,.126,.012))
  if d==1:
   box('black',(0,.299,.169),(1.21,.077,.021))
   if not far:
    for x in lin(-.58,.58,19):box('sill',(x,.293,.152),(.01,.064,.017))
    for y in [.27,.303,.334]:box('black',(0,y,.144),(1.18,.007,.024))
  box('plate',(0,.407 if d==1 else .599,-.009 if d==1 else e+.052),(.494,.108,.009))
 if not far:
  # The raised side strips split on the wheel arches and end at the lamps.
  for d in [-1,1]:
   box('black',(d*.58,.461,e+.031),(.518,.063,.067))
   box('black',(d*.589,.461,.112),(.418,.059,.069))
   # Lower corners of the valances.
   for z in [.231,e-.086]:
    box('sill',(d*.532,.228,z),(.292,.027,.021))
 box('chrome',(0,.716,e+.051),(.59,.026,.077))
 box('black',(0,.693,e+.049),(.532,.019,.046))
 if not far:
  # Body-specific raised model lettering, built from strokes on the boot lid.
  from design import font
  code=p.k.split('_')[1].upper()
  for j,ch in enumerate(code):
   for m,row in enumerate(font[ch]):
    for k,bit in enumerate(row):
     if bit=='1':box('silver',(.637-(j*6+k)*.0067,.837-.005*m,e+.003),(.0069,.0052,.01))
  box('chrome',(.64-len(code)*.0201,.798,e+.005),(.043*len(code),.004,.009))

  x,y,z=p.exhaust
  for dx in [-.031,.031]:
   tube('silver',(x+dx,y,e-.30),(x+dx,y,p.L/2-z),.027,14,'black')
