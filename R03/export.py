from cell import *
import xml.etree.ElementTree as ET
cache()
out=Path('Parts')
tool.exportStep('Parts/S2_06_Tool38_R3.step')
frames=pose(0)
# STEP, STL and robot descriptions share a zero pose
def camera_wire(path):
 ends=[]
 for ind,L in enumerate([path[:33],path[44:]]):
  p=np.vstack([L,[[226,-125,-260],[226,-114,-260]]]) if ind==0 else np.vstack([[[226,431,-260],[226,440,-260]],L])
  tangent=lambda v:cq.Vector(*(v/np.linalg.norm(v)))
  e=cq.Edge.makeSpline([cq.Vector(*v) for v in p],tangents=(tangent(p[1]-p[0]),tangent(p[-1]-p[-2])))
  ends.append(cq.Solid.sweep(cq.Wire.makeCircle(3,tuple(p[0]),e.tangentAt(0)),[],e,True,False))
 return ends[0].fuse(C(3,545,[226,-114,-260],Y)).fuse(ends[1]).clean()

def cable_solid(k,p,r):
 if k<9:return tube3(p,r)
 if k==9:return camera_wire(p)
 e=cq.Edge.makeSpline([cq.Vector(*v) for v in p])
 return cq.Solid.sweep(cq.Wire.makeCircle(r,tuple(p[0]),e.tangentAt(0)),[],e,True,False)
wires=[(11,'Harness_'+n,'E37B24' if k<9 else '228FB0',cable_solid(k,p,r),'wire') for k,(n,p,r) in enumerate(zip(names,paths(frames),radii))]
frames.append(np.eye(4))
allitems=objects()+wires
asm=cq.Assembly(name='Six_Axis_R03')
grip=cq.Assembly(name='Gripper_R03')
def color(c):return cq.Color(*[int(c[j:j+2],16)/255 for j in (0,2,4)])
def sw_row(i,n,c,a):
 return [i,'R3_'+n,c,'r3',*a[:3,:3].T.flatten(),*a[:3,3]*.001,1,0,0,0]
def grounded(s):
 b=s.BoundingBox()
 return s.translate((-b.xmin,-b.ymin,-b.zmin))
manifest=[];cad=[];vis=defaultdict(list)
for k,(i,n,c,s,r) in enumerate(allitems):
 a=frames[i]
 assert s.isValid(),n
 name='R3_'+n
 if k>=len(parts):
  pp=out/(name+'.step')
  s.exportStep(str(pp))
  if r in ['print','flex']:grounded(s).exportStl('Print/'+name+'.stl',.05,.15)
  b=s.BoundingBox()
  manifest.append([name,i,r,*[round(x,3) for x in [b.xlen,b.ylen,b.zlen]],weights.get(n,'') if i<=8 or i==10 else ''])
  cad.append(sw_row(min(i,6) if i<=8 else 9,n,c,(np.linalg.inv(frames[6])@a if i in (7,8) else a if i>=9 else np.eye(4))))
  if i in [6,7,8]:grip.add(move(s,T(-417.2*X)@np.linalg.inv(frames[6])@a),name=name,color=color(c))
 if i<=10:vis[i,c].append(mesh(s))
 asm.add(move(s,a),name=name,color=color(c))
print('export',len(allitems),flush=True)
with open('parts.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('part link role X_mm Y_mm Z_mm mass_est_g'.split());w.writerows(manifest)
with open('sw.csv','w',newline='') as f:csv.writer(f).writerows(cad)
grip.save('Gripper_R03.step')
asm.save('Arm_R03.step')
Q=np.array([[1.,0,0],[0,0,-1],[0,1,0]])
def val(a):return ' '.join(f'{x:.10g}' for x in a)
tree=ET.parse('../Robot/Arm_R02.urdf');root=tree.getroot();root.set('name','six_axis_arm')
root.find("./joint[@name='J1']/limit").attrib.update(lower=str(radians(-37)),upper=str(radians(37)))
root.find("./joint[@name='tool_offset']/origin").set('xyz','0.087 0 0')
pivots=np.vstack([[0,-175,0],axes[:,:3,3],[417.2,0,0],[417.2,0,0],[0,-175,0]])
for i,ln in enumerate(['L'+str(j) for j in range(7)]+['jaw_A','jaw_B','station']):
 if i<7:
  link=root.find("./link[@name='"+ln+"']")
  for k in list(link):
   if k.tag in ('visual','collision','inertial'):link.remove(k)
 else:
  link=ET.SubElement(root,'link',name=ln)
  j=ET.SubElement(root,'joint',name='slide_'+ln if i<9 else 'frame',type='prismatic' if i<9 else 'fixed')
  ET.SubElement(j,'parent',link='L6' if i<9 else 'L0');ET.SubElement(j,'child',link=ln)
  ET.SubElement(j,'origin',xyz='0.006 0 0' if i<9 else '0 0 0')
  if i<9:
   ET.SubElement(j,'axis',xyz='0 1 0' if i==7 else '0 -1 0')
   ET.SubElement(j,'limit',lower='0.004',upper='0.020',velocity='0.025',effort='10')
   if i==8:ET.SubElement(j,'mimic',joint='slide_jaw_A',multiplier='1',offset='0')
 for (g,c),lst in vis.items():
  if i!=g:continue
  path='meshes/'+ln+'_'+c+'.stl';tm.util.concatenate(lst).export(path)
  for typ in ['visual','collision']:
   el=ET.SubElement(link,typ)
   ET.SubElement(el,'origin',xyz=val(Q@(-pivots[i])/1000),rpy='1.57079632679 0 0')
   ET.SubElement(ET.SubElement(el,'geometry'),'mesh',filename=path,scale='0.001 0.001 0.001')
   if typ=='visual':ET.SubElement(ET.SubElement(el,'material',name=ln+c),'color',rgba=val([int(c[k:k+2],16)/255 for k in (0,2,4)]+[1]))
for n,parent,p,rpy in [('overhead_optical','station',[.205,0,.598],'3.14159265359 0 0'),('side_optical','station',[.498,0,.05],'-1.57079632679 0 1.57079632679')]:
 ET.SubElement(root,'link',name=n)
 j=ET.SubElement(root,'joint',name=n+'_mount',type='fixed')
 ET.SubElement(j,'parent',link=parent);ET.SubElement(j,'child',link=n);ET.SubElement(j,'origin',xyz=val(p),rpy=rpy)
ET.indent(tree);tree.write('Arm_R03.urdf',encoding='utf-8',xml_declaration=True)
print('grip mass',sum(weights[n] for i,n,*_ in extra if i in [6,7,8]))



