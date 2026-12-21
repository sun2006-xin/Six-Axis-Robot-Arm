"""Run from project root. No in-place CAD edits. Dimensions in mm, angles in degrees."""
from pathlib import Path
import json, csv, math, itertools, sys
import cadquery as cq, ezdxf
AXES={'J1':(4,5,48.5),'J2':(6,7,48.5),'J3':(8,9,54.5),
      'J4':(11,12,45.2),'J5':(13,14,45.2),'J6':(15,16,45.2)}
TAPS={2.5:2.05,3:2.5,4:3.3}
def require(test,message):
    if not test:raise ValueError(message)
def interface(page):
    with open('Drawings/HoleMap.csv',encoding='utf-8-sig') as f:
        g=[r for r in csv.DictReader(f) if int(r['page'])==page]
    with open('Analysis/motor_holes.csv',encoding='utf-8-sig') as f:
        master=list(csv.DictReader(f))[{4:0,5:1,6:0,7:1,8:2,9:3,11:4,12:5,13:4,14:5,15:4,16:5}[page]]
    pts=[(float(r['du']),float(r['dv'])) for r in g]
    require(len(g)==int(master['qty']) and all(abs(2*math.hypot(*p)-float(master['PCD']))<.001 for p in pts),'PCD/count')
    require(all(abs(float(r['diameter'])-float(master['coupon_hole']))<.001 for r in g),'bore discrepancy')
    return g[0]['plane'],pts,float(master['thread']),float(master['coupon_hole'])
def draw(path,items):
    d=ezdxf.new('R2010');d.units=4;ms=d.modelspace()
    for layer,color in [('OUTLINE',7),('ARM_TAP_PILOT',4),('MOTOR_THRU',3),('HEAD_POCKET',1),('ARM_THRU',5),('PIN_RELIEF',6)]:
        d.layers.add(layer,color=color)
    for x,y,dia,lay in items:ms.add_circle((x,y),dia/2,dxfattribs={'layer':lay})
    d.saveas(path)
def charts(dest):
    allrows=[]
    for j,(a,b,span) in AXES.items():
        for label,num in [('rear',a),('out',b)]:
            plane,pts,t,d=interface(num)
            rings=[(x,y,d,'ARM_THRU') for x,y in pts]
            for idx,(x,y) in enumerate(pts,1):allrows.append([j,label,num,plane,span,idx,x,y,d,t])
            if num==9:
                with open('Drawings/HoleMap.csv',encoding='utf-8-sig') as f:
                    rings.extend((float(r['du']),float(r['dv']),4.24,'PIN_RELIEF') for r in csv.DictReader(f) if r['page']=='10')
            draw(dest/(j+'_'+label+'.dxf'),rings)
    with open(dest/'Mounts.csv','w',newline='') as f:
        w=csv.writer(f);w.writerow(['axis','face','interface_page','plane','face_span','hole','u','v','through_d','motor_thread_M']);w.writerows(allrows)
    require(len(allrows)==53,'joint mapping')
def plate(num,p):
    plane,arm,t,_=interface(num)
    od,bore,h=p['outside'],p['center'],p['plate']
    n,pcd,phi=p['count'],p['pcd'],p['first_deg']
    thru,hd,depth=p['through'],p['head'],p['head_depth']
    require(all(math.isfinite(x) for x in (od,bore,h,pcd,phi,thru,hd,depth)),'nonfinite')
    require(isinstance(n,int) and 2<=n<=24 and pcd>0 and od>bore>0 and h>depth>0 and hd>thru>0,'dimensions')
    require(h-depth>=1.5,'insufficient floor')
    pts=[(pcd/2*math.cos(math.radians(phi+360*j/n)),pcd/2*math.sin(math.radians(phi+360*j/n))) for j in range(n)]
    voids=[(x,y,t/2) for x,y in arm]+[(x,y,hd/2) for x,y in pts]
    webs=[math.dist(a[:2],b[:2])-a[2]-b[2] for a,b in itertools.combinations(voids,2)]
    for x,y,r in voids:webs.extend([od/2-math.hypot(x,y)-r,math.hypot(x,y)-r-bore/2])
    require(min(webs)>=1.25,'nominal web < 1.25 mm or colliding holes')
    s=cq.Workplane('XY').circle(od/2).circle(bore/2).extrude(h).val()
    rings=[(0,0,od,'OUTLINE'),(0,0,bore,'OUTLINE')]
    def drill(x,y,d,z,lay):
        rings.append((x,y,d,lay))
        return s.cut(cq.Solid.makeCylinder(d/2,h-z+1,(x,y,z)))
    for x,y in arm:s=drill(x,y,TAPS[t],-1,'ARM_TAP_PILOT')
    for x,y in pts:
        s=drill(x,y,thru,-1,'MOTOR_THRU')
        s=drill(x,y,hd,h-depth,'HEAD_POCKET')
    expected=math.pi/4*((od**2-bore**2-len(arm)*TAPS[t]**2-n*thru**2)*h-n*(hd**2-thru**2)*depth)
    require(s.isValid() and len(s.Solids())==1 and abs(s.Volume()-expected)<1e-5,'solid or drilled volume')
    return s,rings,dict(axis_plane=plane,arm_tap=t,minimum_nominal_web=round(min(webs),4),floor=h-depth)
def make(spec,dest):
    a,b,span=AXES[spec['axis']]
    require(spec['motor_face_span']>0 and abs(spec['motor_face_span']+spec['rear']['plate']+spec['out']['plate']-span)<1e-6,'axial stack mismatch')
    plates={k:plate(pg,spec[k]) for k,pg in [('rear',a),('out',b)]}
    dest.mkdir(parents=True,exist_ok=False)
    for label,(s,rings,report) in plates.items():
        draw(dest/(label+'.dxf'),rings)
        path=dest/(label+'.step');s.exportStep(str(path))
        chk=cq.importers.importStep(str(path)).val()
        require(chk.isValid() and abs(chk.Volume()-s.Volume())<1e-4,'STEP read-back')
        print(label,report)
    (dest/'report.json').write_text(json.dumps(dict(status='LAYOUT_ONLY',spec=spec,checks={k:v[2] for k,v in plates.items()}),indent=2))
if __name__=='__main__':
    if sys.argv[1]=='charts':
        dest=Path('Drawings/Mounts');dest.mkdir(exist_ok=True);charts(dest)
    else:make(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')),Path(sys.argv[2]))
