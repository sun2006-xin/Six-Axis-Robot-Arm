"""Build reproducible views from the public, posed STEP. Run from repository root."""
from pathlib import Path
import json, re, sys, hashlib
import cadquery as cq
from views import projection, np
from math import sin,cos,radians
import csv
src=Path('CAD/Arm_RB9.step')
def zrot(t):
    t=radians(t)
    return np.array([[cos(t),-sin(t),0],[sin(t),cos(t),0],[0,0,1]])
J3=zrot(68)@np.array([170,0,0])
J5=J3+zrot(-20)@np.array([150,0,0])
def local(s):
    return s.translate(tuple(-J5)).rotate((0,0,0),(0,0,1),51).translate((320,0,0))
def selections():
    # Disjoint expansion stages. No screws or gripper internals dropped.
    return [
      ('底板',[90]),('固定座',[14,*range(6,14),*range(84,90)]),('J1',[0]),
      ('外压盖',[77,*range(71,76)]),('支承',[15,16,17,76,*range(65,71)]),
      ('回转台',[29,*range(18,29)]),('J2',[1,78,79]),
      ('上臂',[37,*range(30,37),*range(91,97)]),('J3',[2,80]),
      ('前臂',[48,*range(38,48)]),('J4',[3,81]),('回转腕架',[56,*range(49,56)]),
      ('J5',[4,82]),('俯仰腕架',[64,*range(57,64)]),('J6',[5,83]),
      ('末端盘',[100,97,98,99]),('转接盘',list(range(101,106))),
      ('相机托架',[116,*range(106,110)]),('视觉组件',[117,130,131,132,133,*range(140,148)]),
      ('夹爪框体',[114,110,111,112,113,134,136]),('导杆',[118,135]),
      ('舵机组',[*range(119,130),137,138,139]),('齿轮',[115]),
      ('左指组',[148,149,150,151]),('右指组',[152,153,154,155])]
def cutset(ss,ids,plane,delta):
    result=[]
    for i in ids:
        w=cq.Workplane(plane).newObject([ss[i]]).section(-delta if plane=='XZ' else delta).val()
        for f in w.Faces():
            assert abs(f.Center().toTuple()[2 if plane=='XY' else 1]-delta)<1e-5
            loops=[]
            for loop in [f.outerWire()]+f.innerWires():
                pts=loop.sample(.003)[0]
                vs=[list(p.toTuple()) for p in pts]
                if not vs:continue
                vs.append(vs[0])
                loops.append(np.array(vs)[:,[0,1] if plane=='XY' else [0,2]].round(5).tolist())
            if loops:result.append([i,loops])
    assert result
    return result
def main(dest,mode):
    dest.mkdir(exist_ok=True,parents=True)
    ns=re.findall(r"= PRODUCT\('(\d+_[^']+)'",src.read_text())
    ss=cq.importers.importStep(str(src)).val().Solids()
    groups=selections()
    assert sorted(i for _,ids in groups for i in ids)==list(range(len(ns)))==list(range(len(ss)))
    assert all(n.startswith(str(i)+'_') for i,n in enumerate(ns))
    def save(k,x):
        (dest/(k+'.json')).write_text(json.dumps(x))
        print(k,len(x),flush=True)
    if mode=='explode':
        # Preserve the joint axes while pulling the subassemblies apart.
        steps=[(0,0,0),(0,62,0),(0,92,0),(0,246,0),(0,198,0),(0,302,0),
               (0,302,115),(0,302,196),(0,302,104),(0,302,32)]
        dx,dy,dz=steps[-1]
        for j in range(10,25):
            if j in (10,11): dx+=74*cos(radians(20));dy-=74*sin(radians(20))
            if j in (12,13): dz+=100
            if 14<=j<=17: dx+=72*cos(radians(51));dy-=72*sin(radians(51))
            if j==18: dx+=30;dy+=38
            if j==19: dx+=26;dy-=100
            if j==23: dz-=115
            if j==24: dz+=230
            steps.append((dx,dy,dz))
        # Perspective-free axonometric for a numbered overview.
        u=np.array([1.,0.,-.54]);u/=np.linalg.norm(u)
        n=np.array([.54,.44,1]);n/=np.linalg.norm(n)
        vt=np.cross(n,u)
        shapes=[];tags=[]
        for j,(_,ids) in enumerate(groups):
            d=steps[j]
            z=[ss[i].translate(d) for i in ids]
            shapes+=z
            p=np.array(z[0].Center().toTuple())
            tags.append([p@u,p@vt])
        save('tags',tags)
        save('explode',[v for vis,v in projection(cq.Compound.makeCompound(shapes),tuple(n),tuple(u)) if vis])
    elif mode=='guides':
        distal=[local(s) if i>=97 else s for i,s in enumerate(ss)]
        save('guides',cutset(distal,[114,118,135,148,152],'XZ',16))
    elif mode=='details':
        b=cq.Compound.makeCompound(ss).BoundingBox()
        save('info',dict(bounds=[b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax],names=ns,sha=hashlib.sha256(src.read_bytes()).hexdigest()))
        distal=[local(s) if i>=97 or i in (5,83) else s for i,s in enumerate(ss)]
        for i in [100,101,114,115,116,117,118,135,148,152]:
            a=distal[i].BoundingBox()
            print(i,[round(x,4) for x in (a.xmin,a.xmax,a.ymin,a.ymax,a.zmin,a.zmax)],flush=True)
        save('base',cutset(ss,[0,14,15,16,17,29,76,77,84,87,90],'XY',0))
        save('tool',cutset(distal,[5,100,101,116,114,115,119,120,121,122,123],'XZ',0))
        save('screw',cutset(distal,[100,101,102,103,104,105],'XZ',22))
        save('jaw',cutset(distal,[114,115,118,134,135,136,148,149,150,151,152,153,154,155],'XZ',0))
        for k,(name,ids) in enumerate(groups):
            obj=cq.Compound.makeCompound([distal[i] for i in ids])
            save('e%02d'%k,[v for vis,v in projection(obj,(.72,.57,1),(1,0,-.72)) if vis])
    else:
        normal,u={'front':((0,0,1),(1,0,0)),'top':((0,1,0),(1,0,0)),'side':((1,0,0),(0,0,-1)),'iso':((.65,.54,1),(1,0,-.65))}[mode]
        save(mode,[v for vis,v in projection(cq.Compound.makeCompound(ss),normal,u) if vis])
def metal(dest):
    dest.mkdir(exist_ok=True,parents=True)
    for i,p in enumerate(sorted(Path('CAD/Metal').glob('*.step')),1):
        s=cq.importers.importStep(str(p)).val()
        plane='XY' if i in [1,6,7] else 'XZ'
        level={3:22,12:9.5459415}.get(i,0)
        (dest/('d%02d.json'%i)).write_text(json.dumps(cutset([s],[0],plane,level)))
        (dest/('plan%02d.json'%i)).write_text(json.dumps([v for vis,v in projection(s,*(((0,-1,0),(1,0,0)) if i==1 else ((0,0,1),(1,0,0)))) if vis]))
        (dest/('m%02d.json'%i)).write_text(json.dumps([v for vis,v in projection(s,(1,.6,1),(1,0,-1)) if vis]))
        print(i,p.stem,plane,level,flush=True)
if __name__=='__main__':
    if sys.argv[2]=='metal':metal(Path(sys.argv[1]))
    else:main(Path(sys.argv[1]),sys.argv[2])
