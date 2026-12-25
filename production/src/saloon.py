"""Surface construction, wheel housings, interior, glazing and trim."""
from shape import *
import lab_parts
def assemble(p,far):
 init(p,far)
 L,T,B,C,A,Z,r=p.L,p.W/2,p.B,p.C,p.A,p.Z,p.rad
 vintage=p.f in (114,115,116,123);modern=not vintage
 longtop=p.wagon or p.amb;g=ute=False
 f=.152;e=L-.111
 floor0=.269
 def h(s):
  # Shoulder datum, eased into the lamp surrounds at the front and back.
  return interp(s,[f,f+.072,f+.215,A,B,p.M,Z,C,e-.182,e-.105,e],[p.nose-.031,p.nose+.039,p.nose+.057,p.cowl-.027,p.cowl,.944,p.deck+.016,p.deck+.012,p.deck-.016,p.deck-.028,p.deck-.162])
 def belt(s):
  return h(s)-.154+.006*min(1,max(0,(s-A)/(Z-A)))
 def width(s,y):
  taper=max(0,1-min(s-f,e-s)/.352)
  flare=.012*max(0,1-(min(abs(s-A),abs(s-Z))/.548)**2)**2
  dy=y-belt(s)
  # A crease flows from wing to quarter. A shallow concavity sits above the moulding.
  roll=interp(dy,[-.67,-.57,-.50,-.412,-.29,-.20,-.08,-.024,-.005,0,.009,.086,.109,.138,.162],[-.171,-.132,-.092,-.053,-.026,-.017,-.008,-.005,-.003,-.004,-.009,-.032,-.044,-.064,-.087])
  return T-.019-.046*max(0,1-(s-f)/.121)**2*min(1,max(0,(y-.43)/.093))-(.098 if s<B else .101)*taper**2+flare+roll-.043*taper*max(0,(.446-y)/.24)
 def crown(s,t):
  v=abs(t)
  seam=(.768-.089*max(0,1-(s-f)/(B-f))) if s<B else .766
  height=.063 if s<B else .046
  return h(s)+height*(1-.32*v*v-.68*v**6)-(.004 if s<B else .002)*math.exp(-((v-seam)/.065)**2)
 def uvside(d,s,y):return (s/L if d==1 else 1-s/L,1-min(.985,y/(1.045*p.roof)))
 span=1.272*r
 def bottom(s):
  a=A if s<(A+Z)*.5 else Z
  x=(s-a)/span
  skirt=floor0+.083*max(0,min(1,(s-Z-span)/.61))**1.12+.026*max(0,min(1,(A-s-span)/.43))**1.6
  # Offset the spring line of the arch and give the trailing edge a longer run.
  u=min(1,abs(x))
  curve=(1-u**2.60)**.58 if x<0 else (1-u**2.73)**.88
  return skirt+(2*r+(.024 if a==A else .012)-skirt)*curve
 arcs=[[a-span*cos(t) for t in seq(37,15,0,pi)] for a in [A,Z]]
 ss=sorted(set([f,f+.03,f+.072,f+.11,f+.128,f+.215,B,p.M,C,e-.27,e-.182,e-.105,e-.036,e]+arcs[0]+arcs[1]+list(lin(B,C,13))+list(lin(f,A-span,6))+list(lin(Z+span,e,7))))
 import hood
 ss=sorted(set(ss+[.296,.302,.315,.33,.355,.39,.435,.481]))
 ss=hood.stations(ss,B,far)
 def top(s):
  return hood.rim(s,B,width,h,belt)
 for d,n in [(1,'left'),(-1,'right')]:
  def side(s,t):
   h0=bottom(s);line=belt(s)
   y=h0+(line-h0)*min(1,t) if t<=1 else line+(h(s)-line)*(t-1)
   tuck=.082*max(0,(.372-y)/.174)**2*(max(0,1-(s-f)/.348)-max(0,1-(e-s)/.348))
   x=width(s,y)
   if s<=B and t<=1.59:
    tx,ty=top(s)
    if t==1.59:return d*tx,ty,s
    k=max(0,(t-1)/.59)
    y+=k*(ty-belt(s)-.09086)
    x+=(tx-width(s,belt(s)+.09086))*k
   return d*x,y,s+tuck
  fn=lambda s,t:uvside(d,s,side(s,t)[1])
  patch(n,ss,[0,.41,.81,1,1.59] if far else [0,.083,.185,.382,.47,.65,.78,.9,.966,.995,1,1.088,1.33,1.59],side,(d,0,0),fn)
  patch(n,[s for s in ss if s>=B],[1.59,1.81,2],side,(d,0,0),fn)
  for a,arc in zip([A,Z],arcs):
   patch('well',arc,S,lambda s,t:(d*(width(s,bottom(s))*(1-t)+.507*t),bottom(s),s),lambda q:([0,r,a]-q)*[0,1,1],lambda s,t:((s-a)/span*.5+.5,t))
   patch('well',arc,S,lambda s,t:(d*.507,floor0*(1-t)+bottom(s)*t,s),(d,0,0),lambda s,t:((s-a)/span*.5+.5,t))
   if not far:
    def flare(s,t):
     q=s+(s-a)*.093*t
     y=bottom(s)+(bottom(s)-floor0)*.133*t
     return (d*(width(q,y)+.001+.031*(1-t)**.92),y,q)
    patch(n,arc,[0,.11,.67,.9,1],flare,(d,0,0),lambda s,t:uvside(d,flare(s,t)[2],flare(s,t)[1]))
    pipe('black',[flare(s,0)for s in arc],.0045,(d,0,0),5)
  if not far:
   for u,v in [(f+.148,A-span*.861),(A+span*.787,Z-span*.889),(Z+span*.787,e-.074)]:
    for y,nm,th,distance in [(.567,'black',.009,.006),(.577,'chrome',.004,.011),(.560,'chrome',.002,.011)]:
     pipe(nm,[(d*(width(s,y+.047*(s/L-.5))+distance+.003),y+.047*(s/L-.5),s) for s in lin(u,v,14)],th,(0,1,0),6,th)
   patch('sill',lin(A+span,Z-span,17),S,lambda s,t:(d*(width(s,.25+.078*t)+.005),.25+.078*t,s),(d,0,0),lambda s,t:((s-A)/L,1-t))
   pipe('chrome',[(d*(width(s,.330)+.007),.330,s) for s in lin(A+span,Z-span,11)],.008,(0,1,0),5)
   for s in [B-.022,p.M,p.E]:
    yy=lin(.298 if s!=p.E else .568,.929,18)
    def seam(y):
     return s if s==p.M else s+.14*max(0,.798-y)**2 if s<p.M else s+.019-.184*((.857-y)/.334)**2
    path=[(d*(width(seam(y),y)+.006),y,seam(y)) for y in yy if y>bottom(seam(y))]
    pipe('black',path,.0032,(1,0,0),5)
 box('underside',(0,floor0+.035,(f+e)/2),(1.03,.061,e-f-1.51))
 # The lower return follows the exact sill stations and front and rear valances.
 for u,v in [(f,A-span),(A+span,Z-span),(Z+span,e)]:
  stations=sorted(set([u,v]+[s for s in ss if u<s<v]))
  def floor(s,t):
   y=bottom(s)
   tuck=.082*max(0,(.372-y)/.174)**2*(max(0,1-(s-f)/.348)-max(0,1-(e-s)/.348))
   return (2*t-1)*width(s,y),y,s+tuck
  patch('underside',stations,S,floor,(0,-1,0),lambda s,t:((s-u)/(v-u),t))
 for a0 in [A,Z]:
  box('underside',(0,.299,a0),(1.022,.064,span*2+.01))
 for nm,u,v in [('boot',C,e-.105)]:
  pts=sorted(set([u,v]+[s for s in ss if u<s<v]+([] if far else list(lin(u,v,8)))))
  def surf(s,t):return t*width(s,h(s)),crown(s,t),s
  patch(nm,pts,[-1,-.73,0,.73,1] if far else [-1,-.976,-.925,-.862,-.8,-.747,-.708,-.52,-.3,0,.3,.52,.708,.747,.8,.862,.925,.976,1],surf,(0,1,0),lambda s,t:((s-u)/(v-u),.5+.498*t))
  # The front and rear leading edges share the same tessellation as the end panels.
  if not far:
   for d in [-1,1]:
    pipe('black',[np.array(surf(s,d*(.768-.089*max(0,1-(s-f)/(B-f)) if s<B else .766)))+[0,.0017,0] for s in pts],.0022)

    # keep the shoulder under the hood and fender continuous
    patch('left' if d==1 else 'right',pts,S,lambda s,t:(d*(width(s,h(s))-.025*t),h(s)-.045+.046*t,s),(d,0,0),lambda s,t:(.25+.34*(s-u)/(v-u),.5+.066*t))
 for d,s,n in [(1,f,'nose'),(-1,e,'tail')]:
  def endpanel(t,v):
   y=bottom(s)+((.749 if d==1 else crown(s,t))-bottom(s))*v
   return t*width(s,y*(1-v**12)+h(s)*v**12),y,s+d*.082*max(0,(.372-y)/.174)**2
  patch(n,[-1,-.73,0,.73,1] if far else [-1,-.976,-.925,-.862,-.8,-.747,-.708,-.52,-.3,0,.3,.52,.708,.747,.8,.862,.925,.976,1],seq(12,5),endpanel,(0,0,-d),lambda t,v:(.5+.497*d*t,1-v))
 group('glass')
 rake=p.rake;rake2=p.fall;roofheight=p.roof-.058
 def border(v):return T-.149-(p.tuck+.098)*v+.036*sin(pi*v)
 def end(v,d):return B+rake*v+.084*v**6 if d==1 else C-rake2*v-.081*v**6
 def fy(s,v):return h(s)*(1-v)+roofheight*v+.012*sin(pi*v)
 def screen(d,u,v):
  s=end(v,d);return border(v)*u,fy(s,v)+(.055-.021*v)*(1-.45*u*u-.55*u**6),s-d*(1-u*u)*((.018 if g else .12)-(.004 if g else .065)*v)
 for d,face in [(1,'wind'),(-1,'rear')]:
  if p.opened and d<0:continue
  # Inset glass and painted returns curve onto the two rear pillars.
  def pane(u,v):
   margin=(.038 if d==1 else .117)+.047*(2*v-1)**8
   r=.024+.926*v
   return np.array(screen(d,u*(1-margin),r))
  patch(face,seq(25,9,-1,1),seq(19,7),pane,(0,.39,-d),lambda u,v:(.5+.498*d*u,1-v))
  for t in (-1,1):
   patch('bonnet' if d>0 else 'boot',seq(6,3),seq(19,7),lambda u,v:pane(t,v)*(1-u)+np.array(screen(d,t,.024+.926*v))*u+[t*.005*sin(u*pi),.004*sin(u*pi),-d*.006*sin(u*pi)],(t*.68,.44,-d),lambda u,v:(.28+.28*u,.2+.4*v))
   if not far:
    pipe('black',[pane(t,v)for v in lin(0,1,23)],.014,(1,0,0),6)
    pipe('chrome',[pane(t,v)+[t*.007,.005,-d*.008]for v in lin(0,1,23)],.008,(1,0,0),6)
  for j,x in enumerate([.024,.95]):
   patch('roof' if j else 'boot',seq(21,7,-1,1),S,lambda u,v:screen(d,u,x*(1-v)+j*v),(0,1,-d),lambda u,v:(.5+.47*u,.45+.17*v))
   if not far:pipe('chrome',[pane(u,j)for u in lin(-1,1,26)],.012,(0,1,0),7)
  if p.opened:
   patch(face,seq(17,7,-1,1),seq(13,5),lambda u,v:np.array(screen(d,u,v))+[0,0,.004],(0,-.39,d),lambda u,v:(.5-.499*u,1-v))
  if not far:
   pass
   if d==1:
    for j in [-.429,.419]:
     pipe('black',[np.array(screen(1,j+u,.083+.021*u))+[0,.009,-.016]for u in lin(-.405,.405,13)],.0065)
     pipe('black',[np.array(screen(1,j+.31*t,.076-.053*t))+[0,.013,-.012]for t in lin(0,1,7)],.006)
     tube('chrome',screen(1,j+.31,.023),np.array(screen(1,j+.31,.023))+[0,.021,-.012],.011,8,'black')
  if d==-1 and not longtop:
   def cowl(u,t):
    x,y,z=screen(d,u,0);s=B if d==1 else C
    return x,crown(s,x/T)*(1-t)+y*t,s-d*.136*(1-t)+(z-s)*t
   patch('cowl' if d==1 else 'boot',seq(10,5,-1,1),S,cowl,(0,1,0),lambda u,t:((u+1)/2,t))
 if not p.opened:
  def roof(u,v):
   x,y,z=(1-v)*np.array(screen(1,u,1))+v*np.array(screen(-1,u,1))
   return (x+.019*u*sin(pi*v),y+((.017+.018*u*u) if g else (.023+.001*u*u))*sin(pi*v),z)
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
  patch(n,seq(19,7,B,C),seq(5,2),edge,(0,1,0),lambda s,t:uvside(d,s,h(s)+.048*t))
  def frame(u,v):
   s=end(v,1)*(1-u)+end(v,-1)*u
   # The glass is slightly convex across each door.
   inset=(.016*math.sin(pi*v)*math.sin(pi*u))
   return d*(border(v)+inset),fy(s,v),s
  a=.028;b=.859
  def glassframe(u,v):
   left=end(v,1);right=end(v,-1)
   s0=left+.076+.035*v**5+.042*max(0,1-v*7)**2
   s1=C-.342-(.351+.033*p.stretch)*v-.079*v**7-.044*max(0,1-v*9)**2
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
   patch('roof',seq(13,6),S,lambda t,v:(d*(border(1)+.008*v*sin(t*pi)),roofheight+(.035 if g else .024)*v*sin(t*pi),end(1,1)*(1-t)+t*end(1,-1)),(d,0,0),lambda t,v:(t,.5+d*(.497-.024*v)))
   for s0,w in [(p.M,.076),(p.E-.273,.026)]:
    def post(v):
     start=end(v,1);u=(s0-(-.008 if w>.03 else .01)*v-start)/(end(v,-1)-start)
     return np.array(frame(u,v))+[d*.009,0,0]
    patch('black',S,seq(9,5),lambda t,v:post(v)+[0,0,(t-.5)*w],(d,0,0))
    if not far:
     for sign in [-1,1]:
      pipe('chrome',[post(v)+[d*.007,0,sign*w*.46]for v in lin(0,1,10)],.006,(1,0,0),5)
   # Rolled header above the door glass, with a rubber rebate.
   for a0,b0 in [(0,.041),(.914,1)]:
    def surround(u,t):
     v=a0+(b0-a0)*t
     return np.array(glassframe(u,v))+[d*(.003+.003*sin(pi*t)),0,0]
    patch('roof',seq(21,7),seq(4,2),surround,(d,0,0),lambda u,t:(u,.27+t*.29))
   if not far:
    for vv in [.055,.901]:
     pipe('black',[np.array(glassframe(u,vv))+[d*.008,0,0] for u in lin(0,1,19)],.007,(1,0,0),6)
    for u in S:
     pipe('chrome',[glassframe(u,v)for v in lin(0,1,13)],.011,(1,0,0),6)
     pipe('black',[np.array(glassframe(u,v))+[d*.004,0,.016*(1-2*u)]for v in lin(0,1,13)],.006,(1,0,0),5)
     pipe('chrome',[frame(u,v)for v in lin(0,1,13)],.008,(1,0,0),6)
    for v in S:
     pipe('chrome',[np.array(frame(u,v))+[d*.006,0,0] for u in lin(0,1,15)],.012,(1,0,0),6)
     pipe('black',[np.array(glassframe(u,.044+.871*v))+[d*.004,0,0] for u in lin(0,1,15)],.006,(1,0,0),5)
  if not far:
   for s in [p.M-.224,p.E-.246]:
    y=h(s)-.129
    box('black',(d*(width(s,y)+.007),y+.016,s+.079),(.014,.032,.176))
    patch('handle',lin(0,1,9),S,lambda u,v:(d*(width(s,y)+.013+.024*sin(pi*u)),y+.031*v,s+.158*u),(d,0,0))
    box('chrome',(d*(width(s,y)+.017),y+.014,s+.177),(.026,.028,.026))
    tube('black',(d*(width(s,y)+.031),y+.014,s+.177),(d*(width(s,y)+.035),y+.014,s+.177),.007,10,'chrome')
    pipe('chrome',[(d*(width(s,y)+.016+.027*sin(pi*u)),y+.030,s+.158*u)for u in lin(0,1,9)],.004,(1,0,0),6)
   # Vent in the sail panel, with a chrome rain gutter.
   for j in range(6):
    pipe('sill',[np.array(pillar(u,.155+j*.029,True))+[d*.003,0,0] for u in lin(.39,.71,6)],.002,(1,0,0),4)
   pipe('chrome',[np.array(frame(u,1))+[d*.004,.009,0] for u in lin(0,1,17)],.005,(1,0,0),6)
   x=T-.009;y=h(B)+.076;s=B+.30
   tube('black',(d*(T-.175),y-.08,s-.089),(d*(x-.066),y-.024,s-.023),.018,10)
   def mirror(u,v):return d*(x+.182*(u-.5)*(1-.09*(2*v-1)**4)),y+.123*(v-.5)*(1-.143*(2*u-1)**6),s-.051*u
   for sign in S:
    patch('chrome',lin(0,1,6),S,lambda u,t:np.array(mirror(u,sign))-[0,0,.016*t],(0,2*sign-1,0))
    patch('chrome',lin(0,1,6),S,lambda v,t:np.array(mirror(sign,v))-[0,0,.016*t],(d*(2*sign-1),0,0))
   patch('mirror',lin(0,1,6),lin(0,1,5),mirror,(0,0,1))
   patch('frontbar',lin(0,1,6),lin(0,1,5),lambda u,v:np.array(mirror(u,v))-[0,0,.016+.040*(1-(2*u-1)**4)*(1-(2*v-1)**4)],(0,0,-1))
   outline=[mirror(v,0)for v in lin(0,1,8)]+[mirror(1,v)for v in lin(0,1,8)[1:]]+[mirror(u,1)for u in lin(1,0,8)[1:]]+[mirror(0,v)for v in lin(1,0,8)[1:]]
   pipe('black',outline,.005,(0,0,1),6)

 group('body')
 hood.build(B,ss,screen,width,h,top,belt,far)
 trim(p,far,T,f,e,width,h,crown)
 for axle,a in enumerate([A,Z]):
  for d in (1,-1):
   if not far and p.k=='w116_280se_1972':
    lab_parts.rolling(d,a,r,p.track[axle],p.tyre,axle)
    continue
   wheel(d,a,r,p.track[axle],p.tyre,'alloy' if p.sport or p.late and modern else 'hub',axle=axle)
 parts=export(None,None,L)
 return parts
def trim(p,far,T,f,e,width,h,crown):
 # A sloping chrome frame around the radiator and a recessed matrix behind it.
 gy=.660
 def grille(t,v):
  return (.405-.009*v-.026*(2*v-1)**10)*t,gy+.338*(.5-v)-.017*t**4*(1-v),.025+.042*t*t+.033*(1-v)
 patch('grille',seq(21,9,-1,1),seq(13,5),grille,(0,0,-1),lambda t,v:((t+1)*.5,v))
 for d in [-1,1]:
  if not far:
   patch('chrome',lin(0,1,24),S,lambda v,q:np.array(grille(d,v))+[d*.021*q,0,-.002],(0,0,-1))
  patch('chrome',seq(11,4),S,lambda v,q:np.array(grille(d,v))+[d*.013*q,0,.108*q],(d,0,0))
 # Sweep the rim around each corner, with a single closed section.
 path=[]
 for side in (1,-1):
  path.extend([grille(side*t,(1-side)/2) for t in seq(39,11,-.94,.94)])
  for v,t in [(0,1),(1,-1)]:
   sign=side
   a=np.array(grille(sign*.94,(1-side*t)/2))
   b=np.array(grille(sign,(1-side*t)/2))+[sign*.013,t*side*.002,0]
   c=np.array(grille(sign,.5-.40*side*t))
   turn=[a*(1-u)**2+b*2*u*(1-u)+c*u*u for u in seq(10,5)]
   if t==1:
    path+=turn[1:]
    path.extend([grille(side,.5+side*(v-.5)) for v in seq(19,7,.1,.9)[1:-1]])
   else:path+=turn[::-1][:-1]
 pipe('chrome',path+[path[0]],.018,(0,0,1),12 if not far else 6,.021)
 if not far:
  for d in [-1,1]:
   pipe('chrome',[np.array(grille(d*.965,v))-[0,0,.008] for v in lin(0,1,15)],.009,(1,0,0),6)
  for t in lin(-.92,.92,33):
   pipe('sill',[np.array(grille(t,v))-[0,0,.002]for v in lin(.03,.97,7)],.0017,(1,0,0),4)
  for v in lin(.08,.92,13):
   pipe('chrome',[np.array(grille(t,v))-[0,0,.004] for t in lin(-1,1,17)],.0045,(0,1,0),5)
  pipe('chrome',[np.array(grille(0,v))-[0,0,.005] for v in S],.006,(1,0,0),6)
  tube('chrome',(0,.847,.095),(0,.868,.095),.022,24,'chrome')
  tube('chrome',(0,.868,.095),(0,.884,.095),.008,12)
  for z,y,r in [(.095,.920,.038)]:
   pipe('chrome',[(r*cos(t),y+r*sin(t),z) for t in lin(0,2*pi,29)],.0033,(0,0,1),6)
   for a in lin(0,2*pi,4)[:3]:tube('chrome',(0,y,z),(.99*r*sin(a),y+.99*r*cos(a),z),.0034,6)
 # European headlight. A single ribbed cover encloses both reflectors.
 # u=0 is always at the radiator, including on the mirrored side.
 for d in [-1,1]:
  def housing(u,v):
   s=.104+.027*u+.008*u*u
   offset=.009*v-.014*sin(pi*v)*(.63+.37*sin(pi*u))
   return d*(.407+.362*u),.761-.190*v+.005*u,s+offset
  patch('lamps',seq(25,7),seq(12,4),housing,(0,0,-1))
  for v in S:
   patch('black',seq(13,5),S,lambda u,q:np.array(housing(u,v))+[0,.006*(1-2*v)*q,.054*q],(0,1-2*v,0))
   pipe('black',[housing(u,v) for u in seq(13,5)],.006,(0,1,0),6)
  if not far:
   # The upper stainless strip follows the bonnet, free of vertical dividers.
   for v in [.014,.982]:
    pipe('chrome',[np.array(housing(u,v))-[0,0,.004] for u in lin(.0,1,18)],.0035,(0,1,0),6)
   pipe('chrome',[np.array(housing(0,v))-[0,0,.003] for v in lin(.01,.98,13)],.004,(1,0,0),6)
  def signal(u,v):
   a=u*pi/2
   r=.116+.008*sin(pi*v)
   return d*(.769+r*sin(a)),.766-.190*v,.139+(.157-.026*v)*(1-cos(a))+(.009*v-.00882*sin(pi*v))*cos(a)
  patch('guard',seq(19,7),seq(11,4),signal,(d,0,-1))
  for v in S:
   pipe('chrome' if v==0 else 'black',[signal(u,v) for u in seq(19,7)],.005,(0,1,0),6)
   patch('black',seq(19,7),S,lambda u,q:np.array(signal(u,v))+[-d*.060*q,.008*(1-2*v)*q,.046*q],(0,1-2*v,0))
  for u in S:pipe('black',[signal(u,v) for v in seq(11,4)],.004,(1,0,0),6)
  pipe('black',[housing(0,v)for v in seq(9,4)],.006,(1,0,0))
  patch('nose',seq(11,5),S,lambda v,t:np.array(signal(1,v))+[-d*.085*t,.0,.055*t],(d,0,-.5))
  # Painted apron between the lenses and the separate upper bumper blade.
  def under(u,t):
   p=np.array(housing(u,1) if u<=1 else signal(u-1,1))
   a=max(0,u-1)*pi/2
   return p+[d*(.004*sin(pi*t)-.003*t)*sin(a),.001-.082*t,(.012*t-.005*sin(pi*t))*cos(a)+.052*t*sin(a)]
  patch('nose',seq(33,13,0,2),seq(7,3),under,(d*.6,0,-1),lambda u,v:(.5+d*(.23+.126*u),.32+.27*v))
  if not far:pipe('black',[under(1,t) for t in lin(.03,.85,7)],.0018,(1,0,0),5)
  # Ribbed wraparound rear lamp. The top edge follows the descending boot corner.
  def back(u,v):
   w=max(0,(u-.72)/.28)
   x=.303+.453*min(u/.72,1)+.141*sin(pi*.5*w)
   y=.736-.206*v+.006*u
   return (d*x,y,e+.067-.019*u-.174*(1-cos(pi*.5*w))+.005*cos(v*12*pi)-.012*v)
  patch('lampL' if d==1 else 'lampR',seq(33,13),seq(31,7),back,(d*.33,0,1))
  # A single full width pressed lip rolls into the centre recess and both wing returns.
  def rearcap(u,t):
   r=e-.105
   x=.303*u/.285 if u<=.285 else .303+.453*min((u-.285)/.493,1)+.141*sin(pi*.5*max(0,(u-.778)/.222))
   v=x/.897
   k=max(0,(u-.778)/.222)
   start=e+.073-.019*max(0,(u-.285)/.715)-.174*(1-cos(pi*.5*k))
   sn=r-.073*k**2
   y0=.748+.006*v
   y1=crown(sn,v)
   y=y0+(y1-y0)*(1.10*t-.10*t**5)
   return (d*(x+(width(sn,h(sn))*v-x)*t*t),y,start+(sn-start)*(.57*t+.43*t**4))
  stations=sorted([*seq(10,5,0,.285),*seq(23,9,.285,.778)[1:],*seq(15,6,.778,1)[1:]])
  patch('boot',stations,seq(13,6),rearcap,(d*.69,1,1),lambda u,t:(.99-.251*t,.5+.497*d*u))
  patch('boot',seq(12,6),seq(8,4),lambda t,j:np.array(rearcap(1,t))+[-d*.133*j,-.018*j,-.023*j],(d,1,0))
  patch('tail',stations,S,lambda u,v:np.array(rearcap(u,0))+[0,-.028*v,-.009*v],(d*.36,0,1))
  patch('tail',seq(33,13),S,lambda u,t:np.array(back(u,1))+[-d*.067*t,-.061*t,-.128*t],(d*.4,-.75,1))
  patch('tail',seq(13,5),S,lambda v,t:np.array(back(1,v))+[-d*.048*t,0,-.082*t],(d,0,-1))
  if not far:
   for v in [.12,.30,.51,.74,.94]:
    pipe('guard',[signal(u,v)for u in lin(0,1,19)],.0017,(0,1,0),5)
  if not far:
   # Ribbed corner lens has separate end seals and an inboard closing panel.
   for u in S:
    pipe('black',[back(u,v) for v in lin(0,1,8)],.0065,(1,0,0),6)
    patch('black',lin(0,1,7),S,lambda v,t:np.array(back(u,v))+[-d*.047*u*t,0,-.078*t*(1-u)],(d*(2*u-1),0,-.3*u))
  for v in S:
   pipe('black',[back(u,v)for u in seq(16,9)],.006,(0,1,0),5)
   patch('black',seq(16,9),S,lambda u,q:np.array(back(u,v))+[-d*.076*q,0,-.093*q],(0,1-2*v,0))
  if not far:
   for v in lin(.125,.875,6):
    pipe('black',[back(u,v) for u in lin(0,1,21)],.0038,(0,1,0),4)
  if not far:
   # Narrow shut lines that run over the ends of the bonnet and boot.
   pipe('black',[np.array(rearcap(.705,t))+[0,.0018,.0016] for t in lin(.02,1,19)],.0021,(1,0,0),5)
 # Formed bars with turned lips. The rubber insert follows the corner radius.
 for d in [1,-1]:
  z=0 if d==1 else p.L
  for sign in [-1,1]:
   def blade(upper):
    b=.398 if d==1 else .298
    depth=.025 if upper else .009
    tip=.537 if d==1 else .604
    # Each path station carries its own normal and a return to the inner valance.
    path=[(b if upper else 0,depth+.009*upper),(.566,depth+.016),(.734,depth+.036),(.801,depth+.052),(.849,depth+.072),(.884,depth+.099),(.905,depth+.132),(.917,depth+.175),(.925,depth+.234),(.930,.337),(.929,tip-.053),(.918,tip-.019),(.902,tip),(.842,tip+.009)]
    y=(.488 if upper else .408)+(.012 if d<0 else 0)
    size=.030 if upper else .041
    X=np.array(path);dirs=unit(np.gradient(X,axis=0));norm=np.c_[dirs[:,1],-dirs[:,0]]
    norm[0]=[0,-1]
    def surf(i,r,h):
     x,w=X[i]+norm[i]*r
     return sign*x,y+size*h,z+d*w
    def band(n,prof,up=0):
     patch(n,range(len(path)),range(len(prof)),lambda i,j:surf(i,*prof[j]),(sign*.33,up,-d) if abs(up)>.1 else lambda q:np.stack([sign*np.clip((abs(q[:,0])-.78)*7,0,1),np.full(len(q),up),-d*np.clip(1-(abs(q[:,2]-z)-.094)*5.5,0,1)],axis=1),lambda i,j:(i/(len(path)-1),j/(len(prof)-1)))
    band('chrome',[(-.012,-1),(-.004,-.88),(0,-.62),(.001,.58),(-.004,.86),(-.012,1)])
    band('chrome',[(-.012,1),(-.038,1.03),(-.069,.93)],1)
    band('chrome',[(-.012,-1),(-.061,-.93)],-1)
    band('black',[(-.056,-.98),(-.062,1.03),(-.079,1.29)])
    if upper:
     band('black',[(-.018,-2.17),(-.019,-.96)])
     patch('chrome',S,S,lambda u,v:surf(0,-.063*u,2*v-1),(-sign,0,0))
    else:
     band('black',[(-.001,-.48),(.006,-.39),(.008,.32),(.006,.43),(-.002,.52)])
     band('black',[(-.04,-1.26),(-.024,-1.14),(-.02,-.98)])
   blade(False);blade(True)
  yp=.409 if d==1 else .616
  zp=-.003 if d==1 else e+.045
  box('black',(0,yp,zp),(.518,.124,.022))
  box('plate',(0,yp,zp-d*.011),(.493,.107,.006))
  if d==1:
   box('black',(0,.314,.163),(1.16,.062,.027))
   if not far:
    for x in lin(-.55,.55,19):box('sill',(x,.313,.144),(.009,.055,.017))
    for y in [.294,.312,.331]:box('black',(0,y,.132),(1.16,.005,.024))
  else:
   # Recess the rear number panel into the bridge connecting the two lamp banks.
   patch('tail',seq(19,7,-1,1),seq(17,6),lambda u,v:(.308*u,.479+.258*v,e+.022+.04*u**8),(0,0,1),lambda u,v:(.5+.16*u,.8-.57*v))
 if not far:
  # Pressed frame rails and axle housings
  for d in [-1,1]:
   box('sill',(d*.396,.289,p.L*.5),(.11,.049,p.L-1.61))
   tube('well',(-.75,p.rad,p.A if d<0 else p.Z),(.75,p.rad,p.A if d<0 else p.Z),.04,12)
  # Pressed centre tunnel, final drive housing, links, crossmembers and exhaust run.
  for a in [p.A,p.Z]:
   box('sill',(0,.263,a),(.997,.074,.161))
   for hand in [-1,1]:
    for v in [-1,1]:
     tube('sill',(hand*.361,.247,a+v*.25),(hand*.718,.299,a),.028,9,'sill')
  tube('sill',(0,.289,p.A),(0,.289,p.Z),.055,18,'sill')
  tube('well',(-.094,.304,p.Z),(.094,.304,p.Z),.072,16,'sill')
  box('sill',(0,.272,p.A+.24),(.421,.051,.466))
  for x in [.187,.241]:
   pipe('sill',[(x,.259,p.A),(x,.259,p.Z-.42),(.36,.315,p.Z),(.433,.301,e-.28)],.022,(0,1,0),8)
  # Sump, transmission casing, cradle and pressed floor pans.
  for a in [p.A,p.Z]:
   for j in [-1,1]:
    tube('sill',(j*.514,.297,a),(j*.694,.312,a),.064,12,'black')
    tube('sill',(j*.534,.294,a-.176),(j*.66,.296,a+.134),.034,10,'sill')
   box('well',(0,.254,a),(.75,.047,.118))
  box('well',(0,.246,p.A+.056),(.405,.032,.446))
  box('sill',(0,.257,p.A+.019),(.37,.063,.29))
  for i in [-1,1]:
   box('sill',(i*.556,.259,(p.A+p.Z)/2),(.069,.039,p.Z-p.A-.43))
   for node in [p.A+.79,p.Z-.62]:
    for r0 in lin(.305,.453,4):
     pipe('sill',[(i*r0,.263,node-.226),(i*r0,.248,node-.174),(i*r0,.248,node+.176),(i*r0,.263,node+.226)],.013,(0,1,0),6)
  for j in lin(-.139,.139,7):
   box('sill',(j,.224,p.A+.018),(.014,.009,.251))
  tube('sill',(0,.291,p.A+.194),(0,.291,p.A+.626),.055,14,'sill')
  tube('well',(.216,.296,p.A+.826),(.216,.296,p.A+1.35),.051,16,'sill')
  box('sill',(0,.293,e-.4),(.549,.082,.398))
  # Steel bumper supports
  for a in [-1,1]:
   for z in [.136,p.L-.129]:
    box('well',(a*.395,.399,z),(.075,.072,.183))
 box('chrome',(0,.716,e+.052),(.59,.026,.077))
 box('black',(0,.693,e+.052),(.532,.019,.046))
 if not far:
  # Place the trim on the actual sloping skin, including on long-wheelbase cars.
  def lid(x,y):
   u=abs(x)/.303*.285 if abs(x)<.303 else .285+.493*(abs(x)-.303)/.453
   t=.42
   for _ in range(5):
    a,b,j=rearcap(u,t)
    t+=(y-b)/.217
    u+=(abs(x)-abs(a))*.98
   return rearcap(u,t)[2]+.0019
  def badge(ang,rad):
   x=rad*sin(ang);y=.817+rad*cos(ang)
   return (x,y,lid(x,y))
  pipe('chrome',[badge(a,.041) for a in lin(0,2*pi,37)],.0034,(0,0,1),6)
  for a in lin(0,2*pi,4)[:-1]:tube('silver',badge(0,0),badge(a,.041),.0038,7)
  # Body-specific raised model lettering, built from strokes on the boot lid.
  if p.k!='w116_280se_1972':
   from design import font
   code=p.k.split('_')[1].upper()
   for j,ch in enumerate(code):
    for m,row in enumerate(font[ch]):
     for k,bit in enumerate(row):
      if bit=='1':
       xx=.636-(j*6+k)*.0074;yy=.839-.0056*m
       box('silver',(xx,yy,lid(xx,yy)),(.00745,.00561,.008))
   pipe('chrome',[(x,.798,lid(x,.798)) for x in lin(.643-len(code)*.044,.643,11)],.0022,(0,1,0),6)
 
  x,y,z=p.exhaust
  y=.301
  tube("sill",(x,y+.074,e-.39),(x,y+.027,e-.212),.075,14,"sill")
  tube("sill",(x,y+.12,e-.31),(x,y,e-.31),.056,10,"sill")
  if p.k=='w116_280se_1972':
   lab_parts.hardware(x,y,p.L,lid)
   return
  for dx in [-.031,.031]:
   tube('silver',(x+dx,y,e-.30),(x+dx,y,p.L-.136),.023,14,'black')
