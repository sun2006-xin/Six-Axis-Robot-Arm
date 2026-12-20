import cadquery as c, math,sys
from pathlib import Path
d=Path(sys.argv[1])/'Sources'
for n in ('60-39','45-10','45-36'):
 m=c.importers.importStep(str(d/('CM2_AK'+n+'.STEP'))).val()
 if n.startswith('45'):m=m.rotate((0,0,0),(1,0,0),90)
 # Round-trip to retain the topology order used during component separation.
 m.exportBrep(n+'.brep')
 m=c.Shape.importBrep(n+'.brep')
 if n=='60-39':
  l=m.Solids();t=l.pop(3)
  for ang in (57.92914,177.92914,-62.07086):
   a=math.radians(ang);t=t.cut(c.Solid.makeCylinder(1.65,4.1,(15*math.cos(a),15*math.sin(a),34)))
  assert t.isValid()
  r=t.Solids()[0]; stat=c.Compound.makeCompound(l)
 else:
  l=m.Shells();ids=[1,4,5,6] if n=='45-36' else [3]
  r=c.Compound.makeCompound([l[i] for i in ids]).rotate((0,0,0),(1,0,0),-90)
  stat=c.Compound.makeCompound([x for i,x in enumerate(l) if i not in ids]).rotate((0,0,0),(1,0,0),-90)
 for k,s in (('Out',r),('Case',stat)):
  name='SDR_'+n+'_'+k
  s.exportStep(str(d/(name+'.STEP')))
  s.exportBrep(name+'.brep')
  print(name,len(s.Faces()),s.isValid())
