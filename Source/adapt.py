"""Robonine 42b4e72f. Coordinates x = jaw motion, z = tool axis in source."""
from pack5 import *
from itertools import combinations

def source():
 src=next(Path('Source/rb9/models').glob('*.STEP'))
 return cq.importers.importStep(str(src)).val().Solids()
S=source()
assert len(S)==40 and abs(S[0].Volume()-30350)<2
orient=T(482.2*X,X,-Z)
# x wrist face -> printed/metal plate 10 mm. Screw holes on nominal diameter 14.
s=ring(34,3.1,10,U,X)
for p in outer:
 s=s.cut(C(1.75,12,p-X,X)).cut(C(3.1,4.5,p+6.5*X,X))
for i in [-1,1]:
 for j in [-1,1]:
  s=s.cut(C(1.25,12,U-X+7/2**.5*(i*Y+j*Z),X))
new=[('B9_Adapter',s,'E89C30',T(),'fixed')]
def screw(L,g):
 return fuse(C(2.75,3,O,X),C(1.5,g,-g*X,X),C(1.2,L-g,-L*X,X)).cut(cq.Workplane('YZ',origin=(1.4,0,0)).polygon(6,2.5*2/3**.5).extrude(2).val())
for p in outer:new.append(('B9_M3x12',screw(12,6.5),'455A69',T(p+6.5*X),'fixed'))
for i in [-1,1]:
 for j in [-1,1]:
  new.append(('B9_M3x8',screw(8,3),'374C56',T(U+13*X+7/2**.5*(i*Y+j*Z)),'fixed'))
def group(j):return 'right' if j in [1,2] else 'left' if j in [24,25] else 'pinion' if j in [3,10] else 'fixed'
def pose(j,gap):
 d=(gap-81)/2
 if group(j)=='pinion':return orient@tf(O,Z,d/7.2)
 return orient@T(X*d*{'right':1,'left':-1}.get(group(j),0))
def shade(j):
 return 'EBA534' if j==3 else '139183' if j in [1,24] else '2FA99F' if j in [2,25] else '2E4E64' if j in [0,4] else 'CED7DF' if j in [6,23,22,26] else '232E39' if j in [7,8,9,19] else '8A9AA7'
F={k:cq.Shape.importBrep('Trial/'+k+'.brep') for k in ('Jaw62','RackR','Nail')}
F['GripPad']=B(40.5002504,42.0002504,-6,6,63,77)
# Nominal tapped pilots, hardware shanks below thread major diameter in engagement.
S[4]=S[4].cut(B(1.15,8.2,16.7,26.5,-42.65,-41.75))
for sign in (-1,1):
 S[4]=S[4].cut(B(*sorted([sign*11.6,sign*13]),5,6,-38,-37.25))
 c=sign*18*Y
 # Redefine bearing post to 5.96 OD. 3.3 pilot to be tapped M4.
 S[0]=S[0].fuse(C(1.92,7.1,c-5.8*Z)).cut(C(1.65,7.5,c-5.9*Z)).cut(C(2.08,.55,c+1.23*Z)).cut(ring(3.06,2.98,2,c-.5*Z,Z)).clean()
 # inner-ring load washer. button screw with 2.2 mm height
 washer=ring(3.4,2.12,.5,O,Z)
 cap=C(3.8,2.2).cut(cq.Workplane('XY',origin=(0,0,.85)).polygon(6,2.5/.8660254).extrude(2).val())
 shank=fuse(cap,C(2,1.7,-1.7*Z),C(1.57,6.3,-8*Z))
 new.extend([('Washer4',washer,'B4BBC6',orient@T(c+2.5*Z),'fixed'),('Button4x8',shank,'486076',orient@T(c+3*Z),'fixed')])
# Camera M2 thread depiction at minor diameter inside mating nut.
for k in range(36,40):
 cyl=next(f._geomAdaptor().Cylinder() for f in S[k].Faces() if f.geomType()=='CYLINDER' and abs(f._geomAdaptor().Cylinder().Radius()-1)<.01)
 start=np.array(cyl.Location().Coord());ax=np.array(cyl.Axis().Direction().Coord())
 middle=np.array(S[k-4].Center().toTuple());c=start+ax*np.dot(middle-start,ax)
 S[k]=S[k].cut(ring(1.05,.76,4,c-2*ax,ax)).clean()
# Nail still locates along X. Leave small side clearance for sliding fit.
F['Nail']=F['Nail'].translate([0,-.0000248,0])
for x,y in [(-10.25,29),(10.25,8.3),(10.25,29)]:S[0]=S[0].cut(C(1.18,2.4,np.array([x,y,-7.2])))
def pieces(gap):
 out=[(t[1],parts[t[1]],t[2],t[3],'fixed') for t in instances if t[0]==6 and t[1] in ['S2_06_DrivePlate','S2_M2p5X10_G6']]
 ret=out+new+[('B9_P%02d'%j,v,shade(j),pose(j,gap),group(j)) for j,v in enumerate(S) if j not in (1,2,24,25,30,31)]
 for j,b in [(1,T()),(24,tf(O,Z,pi))]:
  for k,c in zip(F,['139183','2FA99F','E89C30','293447']):
   ret.append(('B9_'+k,F[k],c,pose(j,gap)@b,group(j)))
 return ret
