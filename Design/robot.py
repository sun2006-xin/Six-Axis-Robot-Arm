import cadquery as cq, numpy as np, csv,sys, itertools,math
from pathlib import Path
D=Path(sys.argv[1]);S=D/'Simulation'
items=list(csv.reader(open("items.csv")))
axes=np.load('axes.npy')
def move(s,a):return s.moved(cq.Plane(tuple(a[:3,3]),tuple(a[:3,0]),tuple(a[:3,2])).location)
def load(n):return cq.Shape.importBrep(n+'.brep')
parts=[]
for k,(i,n,col,role,*data) in enumerate(items):
 i=int(i);a=np.eye(4);a[:3]=np.array(data[:12],float).reshape(3,4)
 if role=='actuator':s=load('M'+str(i+1))
 else:s=move(load(n),a)
 parts.append((i,n+'_'+str(k),role,s))
def tf(p,z,q):
 x,y,w=z;h=np.array([[0,-w,y],[w,0,-x],[-y,x,0]])
 r=np.eye(3)+math.sin(q)*h+(1-math.cos(q))*(h@h)
 a=np.eye(4);a[:3,:3]=r;a[:3,3]=p-r@p;return a
def fk(q):
 tr=[np.eye(4)]
 for a,v in zip(axes,q):tr.append(tr[-1]@tf(a[:3,3],a[:3,2],math.radians(v)))
 return tr
home=[0,72,88,0,-31,0]
keys=np.array([home,[28,51,76,24,-37,45],[-22,74,107,-32,-39,-60],[-12,87,80,18,7,35],home],float)
def trajectory(t):
 k=min(3,int(t/4));x=t/4-k
 return keys[k]+(keys[k+1]-keys[k])*(x**3*(10-15*x+6*x*x))
nodes=[(0,0,-164,-46),(0,0,-164,-90),(0,0,-95,-90),(1,0,-65,-65),(1,0,0,-57),(2,0,57,-58),(2,0,58,44),(2,43,15,45),(2,117,15,45),(2,160,0,49),(3,160,46,50),(3,192,41,15),(3,244,39,15),(3,266,41,12),(4,294,44,6),(4,320,46,-7),(4,320,39,-45),(5,320,0,-51),(5,343,0,-48),(5,374,18,-36),(5,385,22,-29)]
def route(ts,steps=3):
 p=np.array([(ts[j]@[x,y,z,1])[:3] for j,x,y,z in nodes])
 for _ in range(steps):
  p=np.vstack([p[0],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],axis=1).reshape(-1,3),p[-1]])
 return p

g=9.80665
# Estimate using vendor mass, 85/15 split for case/rotor; placeholder centers at catalog midpoints
from collections import defaultdict
def props():
 pts=[];groups=[];masses=[]
 for row in csv.reader(open('release.csv')):
  i,n,col,role,*data=row
  mass=float(row[-4])/1000;pt=np.array(row[-3:],float)
  if role in ('rotor','stator'):
   j=int(i)+(role=='stator');a=axes[j-1];end=a[:3,3];z=a[:3,2]
   mid=pt.copy();rot=end-z*4
   pt=(mid-.15*rot)/.85 if role=='stator' else rot
  pts.append(pt);masses.append(mass);groups.append(int(i))
 return np.array(pts),np.array(masses),np.array(groups)
pos,ms,ids=props()
print('dry kg',ms.sum(),'by link',np.bincount(ids,weights=ms))
def mass_case(payload):
 # 90 g distributed harness allowance
 p=np.vstack([pos,[477.2,0,0],[[0,0,0],[80,0,30],[207,0,-25],[305,0,0],[360,0,0]]])
 mass=np.r_[ms,payload,[.018]*5];groups=np.r_[ids,6,1,2,3,4,5]
 rr=[];qs=[];mom=[]
 for k in range(386):
  q=trajectory(k/24) if k<385 else np.zeros(6)
  ts=fk(q);qs.append(q)
  pts=np.array([(ts[j]@np.r_[v,1])[:3]*.001 for j,v in zip(groups,p)])
  rr.append(pts);arms=[]
  for j in range(1,7):
   a=ts[j-1]@axes[j-1];axis=a[:3,2];origin=a[:3,3]*.001
   arms.append(np.cross(axis,pts-origin)*(groups>=j)[:,None])
  mom.append(arms)
 ac=np.gradient(np.gradient(rr[:-1],axis=0),axis=0)*24**2
 torque=np.einsum('tjic,tic,i->tj',np.array(mom)[:-1],ac+[0,g,0],mass)
 stat=np.einsum('tjic,c,i->tj',mom,[0,g,0],mass)
 peak=np.max(np.abs(torque),axis=0)
 print(payload,'trajectory',np.round(peak,3),'extended',np.round(abs(stat[-1]),3),'peak speeds',np.round(np.abs(np.gradient(qs[:-1],axis=0)*24).max(axis=0),1))
 return torque,stat,peak
rated=[24,24,8,2.5,2.5,2.5]
bounds=np.array([[-42,42],[48,95],[65,109],[-45,45],[-46,20],[-85,85]])
import xml.etree.ElementTree as E
Q=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
folder=D/'Robot'
def v(a):return ' '.join(f'{x:.10g}' for x in a)
robot=E.Element('robot',name='skydive_r02')
pivots=np.vstack([[0,-175,0],axes[:,:3,3]])
def origin(parent,p,orient=False):
 E.SubElement(parent,'origin',xyz=v(Q@p/1000),rpy='1.57079632679 0 0' if orient else '0 0 0')
for i in range(7):
 link=E.SubElement(robot,'link',name=f'L{i}')
 for f in sorted((folder/'meshes').glob(f'L{i}_*.stl')):
  vis=E.SubElement(link,'visual');origin(vis,-pivots[i],True)
  E.SubElement(E.SubElement(vis,'geometry'),'mesh',filename='meshes/'+f.name,scale='0.001 0.001 0.001')
  color=f.stem[3:];E.SubElement(E.SubElement(vis,'material',name=f'L{i}_'+color),'color',rgba=v([int(color[k:k+2],16)/255 for k in (0,2,4)]+[1]))
  co=E.SubElement(link,'collision');origin(co,-pivots[i],True);E.SubElement(E.SubElement(co,'geometry'),'mesh',filename='meshes/'+f.name,scale='0.001 0.001 0.001')
 ix=ids==i;mass=ms[ix];rr=pos[ix];com=np.average(rr,axis=0,weights=mass)
 J=np.zeros((3,3))
 for pt,m in zip(rr,mass):
  a=Q@(pt-com)*.001
  J+=m*((a@a+.0003)*np.eye(3)-np.outer(a,a))
 inert=E.SubElement(link,'inertial');origin(inert,com-pivots[i])
 E.SubElement(inert,'mass',value=str(sum(mass)));E.SubElement(inert,'inertia',**{'i'+'xyz'[a]+'xyz'[b]:str(J[a,b]) for a in range(3) for b in range(a,3)})
 if i:
  j=E.SubElement(robot,'joint',name=f'J{i}',type='revolute')
  E.SubElement(j,'parent',link=f'L{i-1}');E.SubElement(j,'child',link=f'L{i}')
  origin(j,pivots[i]-pivots[i-1]);E.SubElement(j,'axis',xyz=v(Q@axes[i-1,:3,2]))
  E.SubElement(j,'limit',lower=str(np.deg2rad(bounds[i-1,0])),upper=str(np.deg2rad(bounds[i-1,1])),velocity='1',effort=str(rated[i-1]))
E.SubElement(robot,'link',name='tcp')
j=E.SubElement(robot,'joint',name='tool_offset',type='fixed');E.SubElement(j,'parent',link='L6');E.SubElement(j,'child',link='tcp');origin(j,[66,0,0])
E.indent(robot);E.ElementTree(robot).write(folder/'Skydive_R02.urdf',encoding='utf-8',xml_declaration=True)
np.savetxt(folder/'home_rad.csv',[np.radians(home)],delimiter=',',header='J1,J2,J3,J4,J5,J6',comments='')

