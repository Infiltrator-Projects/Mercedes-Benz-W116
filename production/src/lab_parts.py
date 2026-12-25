"""Bind Automotive-Lab hardware to the editable 280 SE mesh in game coordinates."""
import numpy as np, json, shape, photo_wheels, photo_hardware
from pathlib import Path
from functools import lru_cache
import fast_simplification as fs
pattern=json.loads(Path(__file__).with_name("wheel_detail.json").read_text())
def record(v,f,tag,coords=None,smooth=False):
 q=v[f];n=shape.unit(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]))
 if smooth:
  g=np.zeros_like(v)
  for k in range(3):np.add.at(g,f[:,k],n)
  m=shape.unit(g)[f]
  N=np.where((m*n[:,None]).sum(2,keepdims=True)>.62,m,n[:,None])
 else:N=np.broadcast_to(n[:,None],q.shape)
 if coords is None:
  coords=np.tile([[.36,.48],[.58,.48],[.54,.71]],(len(q),1,1))
 a,b,w,h=shape.R[tag]
 uv=(np.array([a,b])+np.array([w,h])*coords)/1024
 shape.blocks[shape.obj].append((q,uv,N,tag))
@lru_cache(None)
def skin(axle,r,width):
 # Four tread grooves are a design choice. The two hub patterns and their phases come from the image.
 R=r*1000;T=width*1000;n=64;t=np.arange(n)*2*np.pi/n
 shaft=np.c_[.19*R*np.cos(t),np.full(n,-.50*T),R-.19*R*np.sin(t)]
 pat=dict(pattern,grooves=4,tread_pitch_mm=2*np.pi*R/54)
 v,f=photo_wheels.wheel_skin(n,np.arange(n),0,1,0.,0.,1,R,T,pat,pattern["observations"][axle])
 v=np.vstack((shaft,v,[[0.,-.5*T,R]]))
 f=np.vstack((f,np.c_[np.arange(n),np.full(n,len(v)-1),np.roll(np.arange(n),-1)]))
 import trimesh
 m=trimesh.Trimesh(v,f,process=False)
 assert m.is_watertight and m.is_winding_consistent
 if m.volume<0:f=f[:,::-1].copy()
 v,f=fs.simplify(v,f,target_count=13400,agg=5)
 m=trimesh.Trimesh(v,f,process=False)
 assert m.is_volume and m.euler_number==2 and m.body_count==1
 print('Wheel',axle,len(f),m.bounds,flush=True)
 return v/1000,f
def rolling(d,a,r,track,width,axle):
 shape.group('tire3Shape' if axle else 'tire1Shape' if d==1 else 'tire2Shape')
 p,f=skin(axle,r,width)
 v=np.column_stack((d*(track+p[:,1]),p[:,2],a+p[:,0]))
 if d<0:f=f[:,::-1]
 q=p[f];mid=q.mean(1);rad=np.hypot(mid[:,0],mid[:,2]-r)/r
 hub=(mid[:,1]>.02)&(rad<.966)
 uv=np.stack((.5+d*.493*q[:,:,0]/r,.5-.493*(q[:,:,2]-r)/r),axis=-1)
 record(v,f[hub],'hub',uv[hub],True)
 # Continuous tread coordinates share vertices along the circumference.
 # Only the wrap seam needs a second set of texture coordinates.
 tread=(~hub)&(rad>=.966)
 angle=np.arctan2(q[:,:,0],q[:,:,2]-r)/(2*np.pi)+.5
 angle+=((np.ptp(angle,axis=1)>.50)[:,None] & (angle<.5))
 width_uv=.50+q[:,:,1]/width*.81
 tyre_uv=np.stack((width_uv,.03+.91*angle),axis=-1)
 inner=np.stack((.5+.466*q[:,:,0]/r,.5-.466*(q[:,:,2]-r)/r),axis=-1)
 for m,n,coords in [(tread,'tread',tyre_uv),((~hub)&(~tread),'well',inner)]:
  u=coords[m]
  a,b=(u[:,1:]-u[:,:1]).transpose(1,0,2)
  u[np.abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1.e-7]=[[.36,.48],[.58,.48],[.54,.71]]
  record(v,f[m],n,u,True)
 shape.group('body')
def hardware(x,y,L,lid):
 for dx in [-.031,.031]:
  ob=next(photo_hardware.outlets([dict(y_mm=(x+dx)*1000,z_mm=y*1000,diameter_mm=46,inset_mm=136)], [L*1000,1865,1425]))
  m=ob.to_mesh();p=np.array(m.vert_properties[:,[1,2,0]],float)/1000;f=np.asarray(m.tri_verts)
  c=p[f].mean(1);inner=(np.hypot(c[:,0]-x-dx,c[:,1]-y)<.0217)&(c[:,2]>L-.462)
  record(p,f[inner],'well');record(p,f[~inner],'silver')
 # Conform the lettering to the sloping boot.
 m=photo_hardware.text_shape("280 SE",285,43).extrude(5).to_mesh()
 u,v,h=np.asarray(m.vert_properties[:,:3]).T
 x=.532-u/1000;y=.827+v/1000;z=np.array([lid(a,b) for a,b in zip(x,y)])+(h-2.8)/1000
 record(np.column_stack((x,y,z)),np.array(m.tri_verts)[:,::-1],'chrome')
