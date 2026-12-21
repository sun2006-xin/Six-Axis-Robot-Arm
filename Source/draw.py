import numpy as np,json,csv,ezdxf,math
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fonts
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
fonts.registerFont(TTFont("CN","C:/Windows/Fonts/msyh.ttc",subfontIndex=0))
D=Path('Drawings');(D/'Views').mkdir(exist_ok=True)
c=Canvas(str(D/'R06.pdf'),pagesize=(1190,842))
c.setTitle('六轴机械臂  /  RB9   R06.1   试制评审图册')
spec="""A01_Bench 底板 机加工 4×Ø9通孔，170×150 6×M6贯穿，PCD126 底面为台面基准，厚12
A03_Clamp 线夹背板 机加工 中心Ø2.5攻M3贯穿 外形18×34×4 双面去毛刺
B9_Adapter 工具转接盘 机加工 4×Ø3.5，44×36，沉Ø6.2深3.5 PCD14均布4×M3，首孔45° 两端面平行度目标0.05
Retainer_inner 内圈挡板 机加工 内Ø70，外Ø84.8，厚2 PCD74.8均布6×Ø2.3 90°沉孔，大端Ø4.44
Retainer_outer 外圈压盖与挡柱 机加工 PCD108非均布5孔，详接口图17 Ø2.3沉Ø4.44，90°，预置螺钉 限位柱Ø5，高3.2，与盖一体
S2_00_BearingBase 轴承座 机加工 座孔Ø100深10.1，见配合表 压盖5×M2，底座6×Ø6.6 轴承面遮蔽，测量同轴度
S2_01_Turntable 回转台 机加工 轴颈Ø80，冷态按实测选配 内挡板PCD74.8，6×M2 J1槽R54，宽5.6，深2.7
S2_02_Upper170 上臂 机加工 中心距170±0.05，见接口图7–8 J2槽R34，宽6.1，深2.4 圆槽朝电机，核对装配方向
S2_03_Forearm 前臂 机加工 6×Ø3.46，PCD27，定位让孔Ø4.24 J3槽R24，宽6.1，深2.4 定位避让深2.6，核对销高
S2_04_RollFork 回转腕架 机加工 3×Ø2.96及4×Ø2.96 J4槽R23.75，宽5.1，深1.9 两轴垂直度目标0.05/50
S2_05_PitchFork 俯仰腕架 机加工 3×Ø2.96及4×Ø2.96 J5槽R23.75，宽5.1，深1.9 两轴垂直度目标0.05/50
S2_06_DrivePlate 末端盘 机加工 44×36，四处攻M3贯穿 PCD27，3×Ø2.96沉Ø5.4深3 J6槽R23.75，宽5.1，深1.9
Spacer_J2 肩部限位隔套 车削 Ø5.8，内孔Ø3.3，长5 M3×10从外侧安装 检查壳体端面贴合
Washer4 轴承内圈垫片 车削 Ø6.8，内孔Ø4.24，厚0.5 检查外圈自由旋转 两面去毛刺
B9_GripPad 指端摩擦片 弹性体 14×12，含胶厚1.5 平贴至夹指，中心轴向70 实测摩擦与剥离强度
B9_Jaw62 夹指 打印 Ø6杆配D6.2试孔 两根同时穿入，检查不卡滞 不得放大整件补偿
B9_Nail 齿条锁销 打印 从背面插入，检查保持力 近零间隙，优先试制 勿用胶堵住滑动面
B9_P00 夹爪框体 打印 轴承柱Ø5.96，实测后精修 M4底孔Ø3.3，检查有效牙深 先装内圈垫片再试转
B9_P03 中心齿轮 打印 18齿，节圆参考Ø14.4 保留四处舵盘连接位 先试啮合，再装舵机
B9_P04 腕部相机托架 打印 28×28相机孔组 线端避让已修订 编码器壳与托架勿挤压
B9_P05 镜头板垫片 打印 斜面展平38×38，四孔距28×28 厚2，核对电路板背面绝缘 留出镜头排线净空
B9_RackR 齿条 打印 修订背面及侧唇留空 轴承处名义净隙约0.05 按实际丝宽复核
P03_Bridge 线束桥 打印 中心孔Ø3.4，螺钉M3×16 扎带过两侧长孔 保护护套，不夹扁USB"""
items=[x.split() for x in spec.splitlines()]
counts={}
for r in csv.DictReader(open('BOM_CAD.csv')):counts[r['part']]=counts.get(r['part'],0)+int(r['quantity'])
navy='#122F42';teal='#007875';muted='#566B79';gray='#CAD5DA'
def txt(x,y,t,size=12,col=navy,mid=False):
 c.setFillColor(HexColor(col));c.setFont('CN',size)
 (c.drawCentredString if mid else c.drawString)(x,y,str(t))
def line(x,y,u,v,col=gray,w=.6):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,y,u,v)
def dim(x,y,u,v,val):
 line(x,y,u,v,teal);dx=3 if x==u else 0;dy=3 if y==v else 0
 for a,b in [(x,y),(u,v)]:line(a-dx,b-dy,a+dx,b+dy,teal)
 c.saveState();c.translate((x+u)/2,(y+v)/2)
 if x==u:c.rotate(90)
 txt(0,4,'%g'%round(val,3),10,teal,True);c.restoreState()
for page,(n,title,process,*notes) in enumerate(items,1):
 dims,views=json.loads(Path('views/'+n+'.json').read_text())
 doc=ezdxf.new('R2010');doc.units=4;ms=doc.modelspace()
 for lay,col in [('VISIBLE',7),('HIDDEN',8),('NOTES',4)]:doc.layers.add(lay,color=col)
 txt(35,792,'六轴机械臂    /    RB9',18);txt(300,790,title,25);txt(690,794,n,16,teal);txt(1030,793,'R06.1    %02d / 23'%page,15)
 line(35,772,1155,772,navy,1.5);line(859,772,859,85)
 for j,(cx,cy,label) in enumerate([(233,598,'XY   /   +Z'),(643,598,'XZ   /   −Y'),(233,262,'YZ   /   +X'),(643,262,'轴测   /   参考')]):
  segs=views[j];allp=np.vstack([vs for _,vs in segs]);mn=allp.min(0);mx=allp.max(0);center=(mn+mx)/2;dx,dy=mx-mn
  sc=min(342/dx,228/dy)
  txt(cx-175,cy+135,label,11,muted)
  for visible,points in segs:
   pp=np.array(points)-center
   if j<3:ms.add_lwpolyline(pp+[j*280,0],dxfattribs={'layer':'VISIBLE' if visible else 'HIDDEN'})
   if not visible and j==3:continue
   point=pp*sc+[cx,cy];p=c.beginPath();p.moveTo(*point[0])
   for xy in point[1:]:p.lineTo(*xy)
   c.setLineWidth(.74 if visible else .4);c.setStrokeColor(HexColor(navy if visible else '#95A7B2'));c.setDash([] if visible else [3,2]);c.drawPath(p)
  c.setDash([])
  if j<3:
   x=cx-dx*sc/2;y=cy-dy*sc/2
   dxn,dyn=[(dims[0],dims[1]),(dims[0],dims[2]),(dims[1],dims[2])][j];dim(x,y-15,2*cx-x,y-15,dxn);dim(x-14,y,x-14,2*cy-y,dyn)
   ms.add_text(['XY','XZ','YZ'][j]+'  '+n+'   mm',height=3,dxfattribs={'layer':'NOTES'}).set_placement((j*280-dx/2,-dy/2-9))
 for y,t in [(729,'01    制作要求'),(572,'02    关键特征'),(415,'03    出图基准'),(259,'04    评审状态')]:
  txt(882,y,t,14,teal);line(881,y-10,1144,y-10)
 material='6061-T6 候选' if process=='机加工' else '不锈钢候选' if process=='车削' else 'TPU 试片' if process=='弹性体' else '韧性尼龙试件'
 for y,lines in [(692,[process+'   /   '+material,'每台  '+str(counts[n])+' 件','包络  '+' × '.join('%g'%round(x,2) for x in dims)]),(535,notes),(379,['按 STEP 局部原点复核坐标。','曲面和槽形见同号实体模型。','孔位与公差见 Interfaces 和 Fits。']),(224,['数字试装稿，未经制造放行。','核对未注公差、圆角和刀路。','小孔与牙深按实物再确认。'])]:
  for k,t in enumerate(lines):txt(882,y-k*27,t,11.5)
 line(35,85,1155,85,navy,1.3);txt(35,51,'Six-Axis-Robot-Arm    /    R06.1     ·     mm     ·     各视图独立缩放，禁止量图加工',12)
 txt(780,51,'试制评审    /    需配合 STEP 及接口清单使用',12,teal)
 c.showPage();doc.saveas(D/'Views'/(n+'.dxf'))
c.save()
