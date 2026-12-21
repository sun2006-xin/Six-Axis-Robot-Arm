from pathlib import Path
import numpy as np,cadquery as cq,csv,math,json
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
from OCP.BRepLib import BRepLib
D=Path('Drawings');D.mkdir(exist_ok=True)
if __name__=='__main__':Path('views').mkdir(exist_ok=True)
def projection(s,normal,u):
 hlr=HLRBRep_Algo();hlr.Add(s.wrapped)
 hlr.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(),gp_Dir(*normal),gp_Dir(*u))))
 hlr.Update();hlr.Hide();h=HLRBRep_HLRToShape(hlr)
 lines=[]
 for k,x in enumerate([h.HCompound(),h.OutLineHCompound(),h.VCompound(),h.Rg1LineVCompound(),h.OutLineVCompound()]):
  if x.IsNull():continue
  BRepLib.BuildCurves3d_s(x,1e-6)
  for e in cq.Shape.cast(x).Edges():
   if e.Length()<.0001:continue
   pts=[e.startPoint(),e.endPoint()] if e.geomType()=='LINE' else e.sample(.0006)[0]
   if e.IsClosed():pts.append(pts[0])
   lines.append([int(k>1),np.array([v.toTuple()[:2] for v in pts]).round(5).tolist()])
 return lines
def cylinders(s):
 for f in s.Faces():
  if f.geomType()!='CYLINDER':continue
  c=f._geomAdaptor().Cylinder();n=np.array(c.Axis().Direction().Coord());i=np.argmax(abs(n))
  u0,u1,v0,v1=f.uvBounds()
  normal,point=f.normalAt((u0+u1)/2,(v0+v1)/2)
  if abs(n[i])<.999999 or normal.dot(point-cq.Vector(*c.Location().Coord()))>=0:continue
  q=list(c.Location().Coord());q.pop(i);b=f.BoundingBox();w='XYZ'[i]
  yield [w,''.join(z for z in 'XYZ' if z!=w),*q,2*c.Radius(),getattr(b,w.lower()+'min'),getattr(b,w.lower()+'max')]
if __name__=='__main__':
 for a in ['P03','P05']:
  src=Path('Exchange/V6_B9_'+a+'.step')
  if src.exists():
   import shutil
   shutil.copy2(src,'CAD/Print/B9_'+a+'.step')
   s=cq.importers.importStep(str(src)).val()
   if a=='P05':s=s.rotate((0,0,0),(1,0,0),-30)
   bb=s.BoundingBox()
   s.translate((-bb.xmin,-bb.ymin,-bb.zmin)).exportStl('CAD/Print/B9_'+a+'.stl',.02,.08)
 holes=[]
 for path in sorted(Path('CAD/Metal').glob('*.step'))+sorted(Path('CAD/Print').glob('*.step')):
  name=path.stem;print(name,flush=True);s=cq.importers.importStep(str(path)).val()
  b=s.BoundingBox()
  for a,z,*v in cylinders(s):holes.append((name,a,z,*np.round(v,5)))
  dest=Path('views')/(name+'.json')

  views=[projection(s,*x) for x in [((0,0,1),(1,0,0)),((0,-1,0),(1,0,0)),((1,0,0),(0,1,0)),((1,-1,1),(1,1,0))]]
  dest.write_text(json.dumps([[b.xlen,b.ylen,b.zlen],views]))
 with open(D/'Cylinders.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['part','axis','plane','u','v','diameter','from','to']);w.writerows(sorted(set(holes)))
