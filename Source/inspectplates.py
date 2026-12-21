from pathlib import Path
import cadquery as cq,ezdxf,csv
def verify(face,part,wp,z0,t):
 orig=cq.importers.importStep('CAD/'+part+'.step').val()
 origin={'YZ':(z0,0,0),'XZ':(0,z0,0)}[wp]
 def build(e):
  depth=t if e.dxf.layer!='POCKET_D3p5' else 3.5
  p=cq.Workplane(wp,origin=origin).workplane(offset=t-depth)
  flip=face=='G5_03_Guard_ZY'
  if e.dxftype()=='CIRCLE':
   x,y,_=e.dxf.center
   if flip:x,y=y,x
   p=p.center(x,y).circle(e.dxf.radius)
  else:
   pts=[(y,x) if flip else (x,y) for x,y in e.get_points('xy')]
   p=p.polyline(pts).close()
  return p.extrude(depth).val()
 ms=ezdxf.readfile('Drawings/Profiles/'+face+'.dxf').modelspace()
 s=build(next(e for e in ms if e.dxf.layer=='PROFILE'))
 for e in ms:
  if e.dxf.layer!='PROFILE':s=s.cut(build(e))
 v=s.cut(orig).Volume()+orig.cut(s).Volume()
 print(face,v,orig.Volume(),s.Volume(),flush=True)
 return [face,len(ms),orig.Volume(),s.Volume(),v]
rows=[verify('A01_XZ','Metal/A01_Bench','XZ',-175,12),verify('B9_Adapter_YZ','Metal/B9_Adapter','YZ',420.2,10)]
with open('Analysis/plates.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['name','entities','STEP_mm3','DXF_mm3','symmetric_difference_mm3']);w.writerows(rows)
assert all(x[-1]<1e-4 for x in rows)
