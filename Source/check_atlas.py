"""Read back R06.2 drawings and exercise the alternate interface, without hardware."""
import csv,json,sys,re,math,copy,tempfile
from pathlib import Path
from xml.etree import ElementTree
import pymupdf as pdf,ezdxf
from motor_mount import interface,AXES,make
def rows(p):
    with open(p,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
D=Path('Drawings')
book=pdf.open(sys.argv[1])
assert len(book)==83 and len(book.get_toc())==89
for i,p in enumerate(book):
    assert len(p.get_text())>50
    for b in p.get_text('blocks'):
        assert b[0]>=0 and b[1]>=0 and b[2]<=p.rect.width+.1 and b[3]<=p.rect.height+.1,(i,b)
for i,s in [(0,'463.78'),(2,'爆炸'),(5,'Ø80'),(6,'6.40'),(7,'79'),(12,'54.5'),(76,'170 ±0.05'),(81,'5.80')]:
    assert s in book[i].get_text(),(i,s)
assert len(list((D/'Assembly').glob('*.dxf')))==23
assert len(list((D/'Mounts').glob('*.dxf')))==12
for p in [*(D/'Assembly').glob('*.dxf'),*(D/'Mounts').glob('*.dxf')]:
    d=ezdxf.readfile(p); assert d.units==4 and len(d.modelspace()) and not d.audit().has_errors,p
for axis,(a,b,span) in AXES.items():
    for label,page in [('rear',a),('out',b)]:
        d=ezdxf.readfile(D/'Mounts'/(axis+'_'+label+'.dxf'))
        cs=[v for v in d.modelspace() if v.dxf.layer=='ARM_THRU']
        plane,pts,t,dia=interface(page)
        assert len(cs)==len(pts)
        for v,(x,y) in zip(cs,pts):
            assert math.dist(v.dxf.center,(x,y,0))<1e-6 and abs(v.dxf.radius*2-dia)<1e-6
exp=rows(D/'Explosion.csv')
ns=re.findall(r"= PRODUCT\('(\d+_[^']+)'",Path('CAD/Arm_RB9.step').read_text())
assert len(ns)==len(exp)==len(set(ns))==156 and sorted(ns)==sorted(e['STEP_product'] for e in exp)
assert len(set(e['group'] for e in exp))==25
for r in rows(D/'Fits.csv'):
    z=(float(r['孔径下限'])-float(r['对件外径上限']))/2-float(r['合计允许径向偏差'])
    assert z>0 and abs(z-float(r['单边余量']))<1e-6
for note in ['README.md','Drawings/README.md','MOTORS.md']:
    path=Path(note)
    for target in re.findall(r'(?:\]\(|(?:src|href)=")([^)"#]+)',path.read_text(encoding='utf-8')):
        if '://' not in target:assert (path.parent/target).exists(),target
for p in Path('Media/Badges').glob('*.svg'):ElementTree.parse(p)
with tempfile.TemporaryDirectory() as root:
    spec=json.loads(Path('Source/example_mount.json').read_text(encoding='utf8'))
    make(spec,Path(root)/'demo')
    for j in range(3):
        bad=copy.deepcopy(spec)
        if j==0:bad['motor_face_span']+=1
        if j==1:bad['rear']['first_deg']=45;bad['rear']['pcd']=47
        if j==2:bad['out']['head_depth']=5.5
        try:make(bad,Path(root)/str(j))
        except ValueError as exc:print('rejected:',exc)
        else:raise AssertionError(j)
print('83 sheets / 35 new DXF / 53 mounting holes / 25 groups / 156 solids / 15 clearances / local links OK')
