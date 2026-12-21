# Local z is the positive joint axis. q in degrees.
from math import sin,cos,radians
def limiters(ns):
 global cq,C,T,move,Z,X,Y,P1,A,parts,instances,put,ring,fuse,bolt,O,np
 globals().update({k:v for k,v in ns.items() if not k.startswith('_')})
 def loc(s,j):return move(s,A[j])
 def arc(r,angle):
  a=radians(angle);return np.array([r*cos(a),r*sin(a),0.])
 def band(lo,hi,r0,r1,h,t):
  def p(r,a):return tuple(arc(r,a)[:2])
  mid=(lo+hi)/2
  return cq.Workplane('XY',origin=(0,0,h)).moveTo(*p(r1,lo)).threePointArc(p(r1,mid),p(r1,hi)).lineTo(*p(r0,hi)).threePointArc(p(r0,mid),p(r0,lo)).close().extrude(t).val()
 # New J1 bearing sits at -3..7. 0.1 nominal axial clearance per retainer.
 def countersunk(comp,q,sign,i):
  u=sign*Z
  comp=comp.cut(C(1.15,2.4,q-.2*u,u)).cut(cq.Solid.makeCone(2.22,1.12,1.1,tuple(q),tuple(u)))
  pin=fuse(cq.Solid.makeCone(2,1,1,tuple(q+.08*u),tuple(u)),C(1,.92,q+1.08*u,u),C(.78,4,q+2*u,u))
  pin=pin.cut(cq.Workplane('XY',origin=tuple(q)).polygon(6,1.5).extrude(.7*sign).val())
  put(i,'CSK_M2x6',fuse(cq.Solid.makeCone(2,1,1,(0,0,.08)),C(1,.92,1.08*Z),C(.78,4,2*Z)).cut(cq.Workplane('XY').polygon(6,1.5).extrude(.7).val()),'546174',A[1]@T(q,u,X),'screw',7.85)
  return comp
 key=list(sorted(n for n in parts if n.startswith('S2_0')))
 base=parts[key[0]];rot=parts[key[1]]
 under=ring(42.4,35,2,-5.1*Z,Z)
 top=ring(57.9,47.6,2,7.1*Z,Z).fuse(C(2.5,3.2,54*X+9.1*Z)).clean()
 for a in [0,60,120,180,240,300]:
  p=arc(37.4,a)-5.1*Z
  under=countersunk(under,p,1,1)
  rot=rot.cut(loc(C(.8,6.2,p+1*Z),1))
 for a in [65,125,180,235,295]:
  p=arc(54,a)+9.1*Z
  top=countersunk(top,p,-1,0)
  base=base.cut(loc(C(.8,6.2,p-Z,-Z),1))
 put(1,'Retainer_inner',under,'CBD5DD',A[1])
 put(0,'Retainer_outer',top,'D5A63A',A[1])
 parts[key[0]]=base;parts[key[1]]=rot
 # motor stator hole, axis radius, allowed stop-center range, head radius, intrusion, thickness
 spec=[(0,54,-38,38,2.5,2.3,6),(123.75,34,36,106,2.75,2,5),(-90,24,52,136,2.75,2,5),(135,23.75,-42,42,2.25,1.5,4.5),(135,23.75,-77,8,2.25,1.5,4.5),(-105,23.75,-29,29,2.25,1.5,5)]
 for j,(ang,r,low,high,rad,height,h) in enumerate(spec,1):
  lo=ang-high;hi=ang-low
  start=10 if j==1 else 0
  p=arc(r,ang)
  if j>1:
   seat= -1 if j!=2 else -1
   if j==2:put(1,'Spacer_J2',ring(2.9,1.65,5,O,Z),'ABBACB',A[2]@T(p-6*Z))
   d=3 if j<4 else 2.5
   length=3 if j==3 else 4
   if j==2:bolt(1,3,10,(A[j]@np.r_[p+seat*Z,1])[:3],A[j][:3,2],5)
   else:
    screw=fuse(C(rad,d),C(1.2 if d==3 else .98,length,-length*Z)).cut(cq.Workplane('XY',origin=(0,0,d/2)).polygon(6,(2.5 if d==3 else 2)/.8660254).extrude(d).val())
    put(j-1,'Limit_M3x3' if j==3 else 'Limit_M2p5x4',screw,'B8662E',A[j]@T(p+seat*Z),'screw',7.85)
  comp=parts[key[j]]
  feature=band(lo-13,hi+13,[0,43,21,18,17,17,17][j],r+rad+2.2,start,h)
  gap=rad+.30
  slot=band(lo,hi,r-gap,r+gap,start-.2,height+.6)
  for a in [lo,hi]:slot=slot.fuse(C(gap,height+.6,arc(r,a)+(start-.2)*Z))
  if j!=6:comp=comp.fuse(loc(feature,j))
  comp=comp.cut(loc(slot,j)).clean()
  assert comp.isValid() and len(comp.Solids())==1,j
  parts[key[j]]=comp
 for k,(i,n,c,t,g,m,u) in enumerate(instances):
  if n in key:
   s=parts[n];instances[k]=(i,n,c,t,g,s.Volume()*.0027,np.array(s.Center().toTuple()))
 return spec
