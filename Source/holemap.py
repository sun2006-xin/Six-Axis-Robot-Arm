"""Compare manufactured faces to design data, independently of generator. mm, right handed."""
from pathlib import Path
import csv,math
import numpy as np
import cadquery as cq
from functools import lru_cache
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
pdfmetrics.registerFont(TTFont('cn','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
c=Canvas('Drawings/Interfaces.pdf',pagesize=(842,595))
c.setTitle('六轴机械臂 R06.1    接口与公差')
navy='#132F48';teal='#007666';rust='#AA4523';muted='#53687A';linecol='#D6E0E5'
def text(x,y,s,size=11,col=navy,mid=False):
 c.setFont('cn',size);c.setFillColor(HexColor(col))
 (c.drawCentredString if mid else c.drawString)(x,y,str(s))
def line(x,y,a,b,color=linecol):
 c.setStrokeColor(HexColor(color));c.setLineWidth(.65);c.line(x,y,a,b)
def circle(x,y,r,col,fill=False):
 c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col));c.circle(x,y,r,stroke=1,fill=int(fill))
def ring(n,r,a=0):
 return [(r*math.cos(math.radians(t)),r*math.sin(math.radians(t))) for t in (a+360*k/n for k in range(n))]
def rect(x,y):return [(x,y),(-x,y),(-x,-y),(x,-y)]
@lru_cache(None)
def model(part):
 return cq.importers.importStep(str(next(Path('CAD').glob('*/'+part+'.step')))).val()
@lru_cache(None)
def cylinders(part,plane):
 s=model(part)
 if plane=='CAM':s=s.rotate((0,0,0),(1,0,0),-30)
 a,b={'XY':(0,1),'CAM':(0,1),'XZ':(0,2),'YZ':(1,2)}[plane];k=3-a-b
 rows=[]
 for f in s.Faces():
  if f.geomType()!='CYLINDER':continue
  cy=f._geomAdaptor().Cylinder()
  if abs(cy.Axis().Direction().Coord()[k])<.999999:continue
  u,v,h,i=f.uvBounds();normal,pt=f.normalAt((u+v)*.5,(h+i)*.5)
  p=cy.Location().Coord()
  if normal.dot(pt-cq.Vector(*p))>=0:continue
  bb=f.BoundingBox();ax='xyz'[k]
  rows.append([p[a],p[b],2*cy.Radius(),getattr(bb,ax+'min'),getattr(bb,ax+'max')])
 return rows
pages=[];records=[]
def page(title,n,plane,origin,pts,d,op,note,*,cb=0,depth=0,allow=.0001):
 group=len(pages)+1;rows=[]
 for idx,(x,y) in enumerate(pts,1):
  u,v=x+origin[0],y+origin[1]
  def match(dia):
   hits=[r for r in cylinders(n,plane) if abs(r[2]-dia)<.0001 and math.hypot(r[0]-u,r[1]-v)<allow]
   assert hits,(n,dia,u,v)
   return min(t[3] for t in hits),max(t[4] for t in hits),min(math.hypot(t[0]-u,t[1]-v) for t in hits)
  lo,hi,err=match(d)
  if cb:
   cl,ch,ce=match(cb)
   assert abs(ch-cl-depth)<.0001 and min(abs(ch-lo),abs(cl-hi))<.0001,(n,x,y,cl,ch)
  elif depth:assert abs(hi-lo-depth)<.0001,(n,hi-lo,depth)
  rows.append([idx,x,y,lo,hi])
  records.append([group,n,plane,idx,*np.round([*origin,x,y,u,v,d,lo,hi,cb,depth,err],7)])
 pages.append((title,n,plane,origin,d,op,note,rows))
a,b,u,f,r,p,t=['S2_'+s for s in ['00_BearingBase','01_Turntable','02_Upper170','03_Forearm','04_RollFork','05_PitchFork','06_DrivePlate']]
o=(0,0)
page('底板 · 固定工作台','A01_Bench','XZ',o,rect(85,75),9,'4 × Ø9 通孔  /  170 × 150','配 M8 穿台件。板厚 12，底面贴台。',depth=12)
page('底板 · 固定轴承座','A01_Bench','XZ',o,ring(6,63),5,'6 × M6 贯穿  /  PCD 126','Ø5 是攻牙底孔。螺钉从上侧穿过座体。',depth=12)
page('轴承座 · 底板侧',a,'XZ',o,ring(6,63),6.6,'6 × Ø6.6 通孔  /  PCD 126','M6×40，夹厚 31.5，名义旋入 8.5。',depth=31.5)
page('J1 · 固定端',a,'XZ',o,ring(8,34,-34.88),3.46,'8 × M3×10  /  PCD 68','图面由 −Y 看，首孔 −34.88°。',depth=8)
page('J1 · 输出端',b,'XZ',o,ring(3,15,-57.9),4.46,'3 × M4×8  /  PCD 30  /  沉 Ø7.7 深 12','沉孔朝 +Y。旋入 3 与厂商 STEP 孔深冲突。',cb=7.7,depth=12)
page('J2 · 固定端',b,'XY',o,ring(8,34,34.88),3.46,'8 × M3×10  /  PCD 68','首孔 +34.88°，J1 的 XZ 图不可直接描摹。',depth=8)
page('J2 · 输出端',u,'XY',o,ring(3,15,57.9),4.46,'3 × M4×8  /  PCD 30  /  沉 Ø7.7 深 3','沉孔朝 +Z。先核实有效牙深，禁止盲拧。',cb=7.7,depth=3)
page('J3 · 固定端',u,'XY',(170,0),ring(4,23.5,45),3.46,'4 × M3×12  /  PCD 47','相对 J2 轴心沿 +X 平移 170。',depth=8)
page('J3 · 输出端',f,'XY',(170,0),ring(6,13.5,-30),3.46,'6 × M3×10  /  PCD 27','与三处让销孔交错。',depth=7)
page('J3 · 定位销让位',f,'XY',(170,0),ring(3,12,-60),4.24,'3 × Ø4.24 深 2.60  /  PCD 24','孔口 Z = −29.5。让位孔不承担精定位。',depth=2.6)
for j,part,out,plane,origin in [(4,f,r,'YZ',o),(5,r,p,'XY',(320,0)),(6,p,t,'YZ',o)]:
 page('J%d · 固定端'%j,part,plane,origin,ring(4,23.5,45),2.96,'4 × M2.5×10  /  PCD 47','与上一级输出座成直角，按轴向坐标辨面。',depth=6)
 page('J%d · 输出端'%j,out,plane,origin,ring(3,13.5,-45),2.96,'3 × M2.5×10  /  PCD 27','Ø5.4 沉孔朝 +X，深 3。' if j==6 else '夹持厚度 6，名义旋入 4。',cb=5.4 if j==6 else 0,depth=3 if j==6 else 6)
cap=[(54*math.cos(math.radians(i)),54*math.sin(math.radians(i))) for i in [65,125,180,235,295]]
page('J1 · 外压盖','Retainer_outer','XY',o,cap,2.3,'5 × 90° 沉孔  /  大端 Ø4.44','挡柱朝 +X。按 65、125、180、235、295° 布孔。')
page('J1 · 外压盖配孔',a,'XZ',o,[(x,-y) for x,y in cap],1.6,'5 × M2  /  底孔深 5.2','轴承座与盖的图面上下相反。禁止五等分。',depth=5.2)
page('J1 · 内挡板','Retainer_inner','XY',o,ring(6,37.4),2.3,'6 × 90° 沉孔  /  大端 Ø4.44','从局部 −Z 侧装入 M2×6。')
page('J1 · 内挡板配孔',b,'XZ',o,ring(6,37.4),1.6,'6 × M2  /  底孔深 5.2','名义旋入 4。需另核有效全牙深度。',depth=5.2)
page('J6 · 工具面',t,'YZ',o,rect(22,18),2.5,'4 × M3 贯穿  /  44 × 36','先锁紧三颗电机输出螺钉，再盖上转接盘。',depth=9)
page('转接盘 · 驱动侧','B9_Adapter','YZ',o,rect(22,18),3.5,'4 × M3×12  /  沉 Ø6.2 深 3.5','沉孔朝 +X。核对夹厚 6.5。',cb=6.2,depth=3.5)
page('转接盘 · 托架侧','B9_Adapter','YZ',o,rect(7/2**.5,7/2**.5),2.5,'4 × M3 贯穿  /  PCD 14','Ø2.5 是攻牙底孔，首孔 45°。',depth=10)
page('相机托架 · 末端连接','B9_P04','XY',o,rect(7/2**.5,7/2**.5),3.2,'4 × M3×8  /  PCD 14','局部原点与孔群中心相差约 0.003。参见配合表。',depth=3,allow=.004)
for part in ('B9_P04','B9_P05'):
 page('相机板 · '+('托架' if part.endswith('4') else '垫片'),part,'CAM',(-.00208,45.0988),rect(14,14),2.2,'4 × M2×8 配螺母  /  28 × 28','绕 X 轴转 −30° 后由 +Z 看。勿误选外圈孔。',depth=2.4 if part.endswith('4') else 2,allow=.0002)
page('RB9 · 背托柱','B9_P00','XY',o,[(0,-18),(0,18)],3.3,'2 × M4 底孔  /  轴距 36','另查柱外径、滚轮与压片。不能扩大整件。',depth=7.03)
page('上臂 · 线桥','P03_Bridge','XY',o,[o],3.4,'中心 Ø3.4  /  M3×16','上臂 X = 52、105 各装一组。',depth=4)
page('上臂 · 线桥背板','A03_Clamp','XY',o,[o],2.5,'中心攻 M3 贯穿','厚 4，检查螺钉尾端和线束。',depth=4)
print(len(records),len(pages))

with open('Drawings/HoleMap.csv','w',newline='') as output:
 writer=csv.writer(output);writer.writerow('page part plane id origin_u origin_v du dv target_u target_v diameter start end counter_d check_depth center_error'.split());writer.writerows(records)
for j,(title,n,plane,origin,dia,op,note,rows) in enumerate(pages,1):
 text(30,550,title,22);text(383,553,n,14,teal);text(702,554,'R06.1   /   %02d   ·   mm'%j,10)
 line(30,533,812,533,navy)
 labels='XY' if plane=='CAM' else plane
 text(32,504,op,13,teal)
 text(454,504,'孔位编号与相对坐标',13)
 length=max(math.hypot(x,y) for _,x,y,*_ in rows)
 scale=143/max(length,2*dia)
 cx,cy=218,313
 line(cx-175,cy,cx+175,cy);line(cx,cy-163,cx,cy+163)
 text(cx+178,cy-4,'+'+labels[0],10,muted);text(cx+5,cy+158,'+'+labels[1],10,muted)
 if length:
  c.setDash([3,3]);circle(cx,cy,length*scale,linecol);c.setDash([])
 for idx,x,y,lo,hi in rows:
  a=cx+x*scale;b=cy+y*scale
  circle(a,b,dia/2*scale,teal)
  line(a-3,b,a+3,b,teal);line(a,b-3,a,b+3,teal)
  fac=1-25/(scale*length) if length else 1
  text(cx+x*scale*fac,cy+y*scale*fac-4+(0 if length else 18),str(idx),11,rust,True)
 for k,h in enumerate(['序号','Δ'+labels[0],'Δ'+labels[1],'圆柱起点','终点']):
  text([470,533,606,692,767][k],467,h,11,muted,True)
 for k,row in enumerate(rows):
  y=438-26*k;line(455,y+17,803,y+17)
  for x,v in zip([470,533,606,692,767],[row[0]]+['%.4f'%(q if abs(q)>.00005 else 0) for q in row[1:]]):
   text(x,y,v,11,navy,True)
 text(452,219,'图面 '+plane+'     孔组原点  (%.5g, %.5g)'%origin,11,teal)
 text(452,194,'坐标 = 孔组原点 + 相对值。圆柱起止沿 '+({'XY':'Z','XZ':'Y','YZ':'X','CAM':'转后 Z'}[plane])+' 轴。',11)
 text(452,169,'只标本组 Ø%g 圆柱段，非螺纹有效长度。'%dia,11)
 text(34,115,note,13,rust)
 line(32,91,810,91)
 text(32,65,'按 STEP 局部坐标读图。XY 从 +Z 看，XZ 从 −Y 看，YZ 从 +X 看。CAM 见图注。',11)
 text(32,41,'孔群示意仅用于核对位置。请结合 R06.pdf、HoleMap.csv、Fits.csv 和实体读图。禁止量图下料。',10,muted)
 c.showPage()
c.save()
# Check access using a conservative straight cylindrical head, then a slim hex key.
turn=model('S2_01_Turntable')
with open('Analysis/J1_access.csv','w',newline='') as fout:
 writer=csv.writer(fout);writer.writerow('angle_deg probe_radius_mm gap_mm common_mm3'.split())
 for angle,(x,y) in zip([65,125,180,235,295],cap):
  for radius in (2,1.5/math.sqrt(3)):
   probe=cq.Solid.makeCylinder(radius,135,(x,-85.9,-y),(0,1,0))
   gap=turn.distance(probe);vol=turn.intersect(probe).Volume()
   assert (vol>1 if radius==2 else gap>.13 and vol<1e-6)
   writer.writerow([angle,round(radius,6),round(gap,5),round(vol,5)])
# With the screws already seated, the cap approaches the shaft from below.
# Check its entire bore, five head envelopes and the key pin swept towards their home position.
cap_body=cq.Solid.makeCylinder(57.9,42,(0,-127.9,0),(0,1,0)).cut(cq.Solid.makeCylinder(47.6,44,(0,-128.9,0),(0,1,0)))
pin=cq.Solid.makeCylinder(2.5,45.2,(54,-127.9,0),(0,1,0))
for tool in [cap_body,pin]:
 assert turn.intersect(tool).Volume()<1e-6
print('J1 pre-seat path verified against turntable')
