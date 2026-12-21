"""Single solid fit samples. Metal stand-ins are never load bearing."""
import csv
from pathlib import Path
import cadquery as cq
import trimesh as tm
import numpy as np
D=Path('CAD')
out=D/'FitOnly'
out.mkdir(exist_ok=True)
axes=dict(X=(1,0,0),Y=(0,1,0),Z=(0,0,1))
orient={'A01_Bench':'X90','S2_00_BearingBase':'X90','S2_01_Turntable':'X90',
 'B9_Adapter':'Y-90','S2_06_DrivePlate':'Y-90','S2_02_Upper170':'Z45',
 'S2_03_Forearm':'X0','Retainer_inner':'X180','S2_04_RollFork':'Y-90','S2_05_PitchFork':'Y90',
 'B9_P05':'X-30','B9_Jaw62':'Y-90','B9_Nail':'Y-90','B9_GripPad':'Y-90'}
rows=[]
for p in sorted([*D.glob('Metal/*.step'),*D.glob('Print/*.step')]):
 n=p.stem
 obj=cq.importers.importStep(str(p)).val()
 assert len(obj.Solids())==1 and obj.isValid()
 rot=orient.get(n,'Z0')
 s=obj.rotate((0,0,0),axes[rot[0]],int(rot[1:]))
 bb=s.BoundingBox()
 stl=p.with_suffix('.stl') if p.parent.name=='Print' else out/(n+'.stl')
 s.translate((-bb.xmin,-bb.ymin,-bb.zmin)).exportStl(str(stl),.015,.075)
 m=tm.load_mesh(stl)
 err=abs(m.volume/obj.Volume()-1)
 extent=np.max(abs(m.extents-[bb.xlen,bb.ylen,bb.zlen]))
 assert m.is_volume and m.body_count==1 and err<.005 and extent<.05 and abs(m.bounds[0]).max()<.05,(n,m.is_volume,m.body_count,err,extent)
 base=m.area_faces[(m.vertices[m.faces][:,:,2]<.02).all(1)].sum()
 rows.append([n,stl.parent.name,rot,*np.round(m.extents,3),round(base,2),round(extent,5),round(100*err,5)])
 print(n,rows[-1][3:],flush=True)
assert len(rows)==23
with open('Analysis/printprep.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('part group rotation x y z bed_contact_est_mm2 bbox_error_mm volume_error_pct'.split());w.writerows(rows)
