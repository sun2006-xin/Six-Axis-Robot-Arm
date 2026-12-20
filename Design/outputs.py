import csv,sys,json,math
import cadquery as cq
from pathlib import Path
D=Path(sys.argv[1]);N=D/'Neutral';S=D/'Simulation'
def write(p,rows):
 with open(p,'w',encoding='utf-8-sig',newline='') as f:csv.writer(f).writerows(rows)
a=[['类别','名称','型号或图号','数量','使用位置','说明']]
for n,k,j,t in [('60-39',2,'J1、J2','48 V，24 N·m，750 g'),('45-36',1,'J3','24 V，8 N·m，349 g'),('45-10',3,'J4、J5、J6','24 V，2.5 N·m，262 g')]:
 a.append(['选型','一体化伺服关节','CubeMars AK'+n+' V3.0',k,j,t+'，须确认具体订货版本和接口'])
a.append(['选型','深沟球轴承','61816-2RS1',1,'J1','80×100×10 mm，CAD 三件代表一套外形，需验证支承方案'])
for line in [('M3×10',16,'J1、J2 壳体','夹持 8，名义旋入 2，复核牙长'),('M4×8',6,'J1、J2 输出','夹持 5，名义旋入 3，见输出盘模型差异'),('M3×12',4,'J3 壳体','夹持 8，名义旋入 4'),('M3×10',6,'J3 输出','夹持 7，名义旋入 3'),('M2.5×10',21,'J4 至 J6','每轴四颗后装、三颗输出，夹持 6，名义旋入 4')]:
 a.append(['紧固件','内六角圆柱头螺钉',*line])
for i,name in enumerate(['底座与轴承座','转台与肩部支架','上臂板','前臂支架','回转转接架','俯仰转接架','工具盘']):
 p=next(x for x in N.glob('S2_0%d_*.step'%i) if 'Plinth' not in x.name)
 b=cq.Shape.importBrep(p.stem+'.brep');bb=b.BoundingBox()
 a.append(['机加候选',name,p.stem,1,'L'+str(i),'铝合金估算 %.1f g，包围盒 %.1f × %.1f × %.1f mm'%(b.Volume()*.0027,bb.xlen,bb.ylen,bb.zlen)])
a.append(['空间预留','主线束及六支路','R02 Routing',1,'整机','未选线径、端子和护套，不可直接下料'])
write(D/'R02_BOM.csv',a)
data=list(csv.reader(open('items.csv')))
write(S/'index.csv',[['id','group','model','kind','g']]+[[i,r[0],r[1],r[3],r[-4]] for i,r in enumerate(data)])
# profiles at the plane inside the plate, 1 mm from motor. X-Y for link, Y-Z for tool.
for name,pos,normal,xdir in [('S2_02_Upper160',(0,0,26),(0,0,1),(1,0,0)),('S2_06_Tool38',(412.2,0,0),(1,0,0),(0,1,0))]:
 b=cq.Shape.importBrep(name+'.brep');plane=cq.Plane(pos,xdir,normal)
 wp=cq.Workplane(plane).newObject([b]).section()
 print(name,'section wires',wp.wires().size())
 cq.exporters.export(wp,str(N/(name+'_section.dxf')))
write(S/'keyframes.csv',[['time_s','J1','J2','J3','J4','J5','J6','resolved','group_interferences']]+[[2*k,*list(csv.reader(open(S/'path.csv')))[1+48*k][1:7],75,len(list(csv.reader(open(S/('group_%d.csv'%k)))))-1] for k in range(9)])
print('count',len(a)-1)

