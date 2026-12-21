from pathlib import Path
import csv,math,cadquery as cq,numpy as np,trimesh as tm,itertools,shutil
path=Path('CAD/Interface');path.mkdir(exist_ok=True,parents=True)
sample=Path('CAD/Samples')
def write(s,p):
 b=s.BoundingBox();s.translate((-b.xmin,-b.ymin,-b.zmin)).exportStl(str(p),.025,.1)
 assert tm.load_mesh(p).is_volume
for n in ['B9_GripPad','B9_RackR']:
 p=Path('CAD/Print')/n;v=cq.importers.importStep(str(p.with_suffix('.step'))).val()
 if n=='B9_GripPad':v=v.rotate((0,0,0),(0,1,0),-90)
 write(v,p.with_suffix('.stl'))
shutil.copy2(next(Path('Source/rb9/models/parts').glob('Gripper test*')),sample/'Rod_check_6.0-6.3.stl')
s=cq.Workplane('XY').circle(34).extrude(10).val()
def cut(s,x,y,d,depth):
 return s.cut(cq.Solid.makeCylinder(d/2,depth+1,(x,y,10-depth)))
rows=[['axis',0,0,6.2,'clearance']]
for i,j in itertools.product([-1,1],repeat=2):
 rows.extend([['J6',22*i,18*j,6.2,'3.5 through, 6.2 counterbore depth 3.5'],['RB9',7*i/2**.5,7*j/2**.5,2.5,'M3'],['G5/PGE-pattern',10*i,10*j,2.5,'M3']])
for x,y in [(20,0),(-20,0),(0,20),(0,-20)]:rows.append(['D40',x,y,3.3,'M4'])
for n,x,y,d,note in rows:
 if n=='J6':s=cut(s,x,y,3.5,10)
 s=cut(s,x,y,d,3.5 if n=='J6' else 10)
web=min(math.hypot(x[1]-y[1],x[2]-y[2])-(x[3]+y[3])/2 for x,y in itertools.combinations(rows,2))
assert s.isValid() and web>1.5
s.exportStep(str(path/'Optional_68.step'));write(s,sample/'Optional_68_CHECK.stl')
with open(path/'Optional_68.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['group','x','y','largest_diameter','note']);w.writerows(rows)
print('web',web)
# Tool and bearing fit ladder for printed pilot/boss trials.
a=cq.Workplane('XY').box(70,32,4,centered=(False,False,False)).val()
for j in range(5):
 x=9+j*13
 a=a.fuse(cq.Solid.makeCylinder((5.88+.04*j)/2,4,(x,9,4)))
 for y,d in [(9,3.1+j*.1),(23,3.2+j*.1)]:
  a=a.cut(cq.Solid.makeCylinder(d/2,10,(x,y,-1)))
a=a.cut(cq.Workplane('XY',origin=(0,0,-1)).polyline([(65,32),(70,27),(70,32)]).close().extrude(6).val())
write(a,sample/'Roller_fit.stl')
with open('Analysis/print_margin.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['hole_loss_d','rod_plus_d','guide_radial','boss_plus_d','bearing_radial','tooth_error_each','gear_gap','base_face_error','backing_gap'])
 tooth=min(float(x['clearance']) for x in csv.DictReader(open('Analysis/gear.csv')))
 for a,b,d,h in itertools.product([0,.05,.1,.15,.2],[0,.02],[0,.04,.08,.12],[0,.02,.04,.06]):
  w.writerow(np.round([a,b,.09102-(a+b)/2,d,(.04-d)/2,h,tooth-2*h,h,.05018-h],6))
