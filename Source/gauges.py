from pack5 import *
# Each plane uses the angular datum of the corresponding CAD link.
data=[
 ('AK60_39_rear',39.5,30,8,34,34.88,3,3,2,0,'00_BearingBase',P1-48.5*Y,Y,X),
 ('AK60_39_output',20,6,3,15,57.9,4,4,3,0,'01_Turntable',P1,Y,X),
 ('AK45_36_rear',27.5,8,4,23.5,45,3,5,4,0,'02_Upper170',170*X+25*Z,Z,X),
 ('AK45_36_output',18.5,5,6,13.5,30,3,4.5,3,1,'03_Forearm',P3,-Z,X),
 ('AK45_10_rear',26.5,7,4,23.5,45,2.5,5,4,0,'03_Forearm',P4-45.2*X,X,Y),
 ('AK45_10_output',18.5,5,3,13.5,-45,2.5,6,4,0,'06_DrivePlate',P6,X,Y)]
rows=[]
for tag,rad,inner,n,r,a,d,depth,entry,pins,link,p,z,x in data:
 g=ring(rad,inner,3,O,Z)
 s=cq.importers.importStep('CAD/Metal/S2_'+link+'.step').val()
 points=[]
 for face in s.Faces():
  if face.geomType()!='CYLINDER':continue
  c=face._geomAdaptor().Cylinder()
  if abs(c.Radius()-d/2-.23)<1e-5 and abs(np.array(c.Axis().Direction().Coord())@z)>.99999:
   points.append(np.array(c.Location().Coord()))
 errs=[]
 for t,b in zip(fan(n,r,a,O,Z),fan(n,r,a,p,z,x)):
  g=g.cut(C(d/2+.23,5,t-Z))
  errs.append(min(np.linalg.norm(np.cross(k-b,z)) for k in points))
 if pins:
  for t in fan(3,12,60,O,Z):g=g.cut(C(2.12,5,t-Z))
 assert max(errs)<1e-5,(tag,errs)
 path=Path('CAD/Samples')/(tag+'.stl')
 stl(g,path)
 rows.append([tag,link,n,2*r,d,d+.46,depth,entry,depth-entry,max(errs)])
 print(tag,n,max(errs),flush=True)
with open('Analysis/motor_holes.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['face','reference_link','qty','PCD','thread','coupon_hole','drawing_depth','engagement','nominal_reserve','largest_radial_center_error_to_link_mm']);w.writerows(rows)
