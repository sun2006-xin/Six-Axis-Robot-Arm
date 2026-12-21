from pathlib import Path
import math,ezdxf,csv
root=Path('Drawings/Profiles')
root.mkdir(exist_ok=True,parents=True)
holes=[]
def setup(n,t):
 global doc,m,name,thick
 name,thick=n,t
 doc=ezdxf.new('R2010');doc.units=4
 for layer,col in [('PROFILE',7),('CUT',3),('TAP_M3',1),('TAP_M6',1),('POCKET_D3p5',5)]:
  doc.layers.add(layer,color=col)
 m=doc.modelspace()
def rect(a,b,c,d,layer='PROFILE'):
 m.add_lwpolyline([(a,b),(c,b),(c,d),(a,d)],close=True,dxfattribs={'layer':layer})
def circle(x,y,d,l='CUT'):
 m.add_circle((x,y),d/2,dxfattribs={'layer':l})
 holes.append([name,thick,l,round(x,6),round(y,6),d,3.5 if l=='POCKET_D3p5' else thick])
def end():
 p=root/(name+'.dxf')
 doc.saveas(p);a=ezdxf.readfile(p);assert not a.audit().has_errors
 print(name,len(a.modelspace()))
setup('A01_XZ',12);rect(-100,-90,100,90)
for x in [-85,85]:
 for y in [-75,75]:circle(x,y,9)
for k in range(6):
 a=k*math.pi/3;circle(63*math.cos(a),63*math.sin(a),5,'TAP_M6')
end()
setup('B9_Adapter_YZ',10);circle(0,0,68,'PROFILE');circle(0,0,6.2)
for i in [-1,1]:
 for j in [-1,1]:
  circle(22*i,18*j,3.5);circle(22*i,18*j,6.2,'POCKET_D3p5')
  circle(7*i/2**.5,7*j/2**.5,2.5,'TAP_M3')
end()
with open(root/'coordinates_mm.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['face','thickness','layer','u','v','diameter','depth']);w.writerows(holes)
