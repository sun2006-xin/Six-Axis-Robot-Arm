"""Prototype acceptance limits, mm. Not vendor tolerance data."""
import csv
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
pdfmetrics.registerFont(TTFont('cn','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
D=Path('Drawings')
# Hole lower/upper, mating maximum diameter, total radial offset allowed (not diametral GD&T).
groups=[
 ('M8 穿台','A01',9,9.20,8,.30,'孔距 170 × 150，按底板配钻台面'),
 ('M6 固定座','S2_00',6.60,6.70,6,.16,'Ø5 底孔攻 M6，先核基准'),
 ('M4 输出','J1 / J2',4.46,4.54,4,.12,'孔深冲突未消除，禁止直接锁付'),
 ('M3 关节','J1–J3',3.46,3.54,3,.12,'孔群以旋转中心定位'),
 ('M2.5 关节','J4–J6',2.96,3.04,2.5,.12,'检查沉头端与线端方向'),
 ('M2 沉头杆部','J1 双盖',2.30,2.36,2,.08,'90° 大端 Ø4.44，头部不得高出'),
 ('M3 转接盘','B9_Adapter',3.50,3.58,3,.13,'沉孔 Ø6.20，深 3.50 ±0.05'),
 ('M3 托架','P04',3.20,3.30,3,.06,'四孔同检，必要时治具精修'),
 ('M2 相机','P04 / P05',2.20,2.28,2,.06,'板孔一并核对，必要时配修'),
 ('M3 线桥','P03_Bridge',3.40,3.55,3,.12,'螺钉夹持面应平整'),
 ('M4 内圈垫片','Washer4',4.24,4.30,4,.06,'外径 6.80 ±0.03，厚 0.50 ±0.02'),
 ('M3 隔套','Spacer_J2',3.30,3.36,3,.08,'外径 5.80 ±0.03，长 5.00 ±0.03'),
 ('M4 头部','S2_01 / 02',7.70,7.80,7,.12,'沉深分别为 12、3，均 ±0.05'),
 ('M2.5 头部','S2_06',5.40,5.50,4.5,.12,'深 3.00 ±0.05，头高不超 2.50'),
 ('M3 头部','B9_Adapter',6.20,6.30,5.5,.13,'头高不超 3.00，核平面贴合')]
rows=[]
for label,part,low,high,male,off,note in groups:
 margin=round((low-male)/2-off,4)
 assert margin>0 and high>=low
 rows.append([label,part,low,high,male,off,margin,note])
with (D/'Fits.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow('特征 零件 孔径下限 孔径上限 对件外径上限 合计允许径向偏差 单边余量 备注'.split());w.writerows(rows)
# The intervals below are for a selected mating component at ambient temperature.
pairs=[
 ('J1 轴颈','轴承内孔实测值 − 0.025 至 − 0.010','直径间隙 0.010–0.025','只用于冷态可拆试装。不可直接用于通电运转。'),
 ('J1 座孔','轴承外圈实测值 + 0.015 至 + 0.035','直径间隙 0.015–0.035','标称 Ø100。轴颈与座孔同轴偏差另查。'),
 ('J1 两挡面','各容纳宽度 10.10 ±0.02','装配后各留 0.05–0.15','量各圈实际宽度与肩面距离，不得用盖压密封。'),
 ('J1 盖孔','沉孔大端 4.44 ±0.04，90° ±0.5°','头径 ≤4，杆径 ≤2','实装须齐平或略低。装配前预置五颗外盖钉。'),
 ('J2 / J3 槽','宽 6.10 ±0.05，深 2.40 ±0.05','头径 ≤5.50，凸高 ≤2.10','合计径向偏差 ≤0.12，另查槽端与轴向偏移。'),
 ('J4–J6 槽','宽 5.10 ±0.05，深 1.90 ±0.05','头径 ≤4.50，凸高 ≤1.60','合计径向偏差 ≤0.12，不用撞挡件设零。'),
 ('J1 弧槽','宽 5.60 ±0.05，深 2.70 ±0.05','柱 Ø5 ±0.03，入槽 ≤2.40','合计径向偏差 ≤0.12，先确认柱进入弧槽。'),
 ('导杆与双指','两杆中心距 32.00 ±0.04','有效孔径比实杆大 0.14–0.24','以星孔内接量规为准。两杆穿入后无卡滞。'),
 ('MF106 柱','实测内孔 − 0.06 至 − 0.02','柱径名义 5.96，M4 底孔 3.30','修柱后仍需检查外圈自由转动与垫片避让。'),
 ('齿面 / 背托','齿面单侧正误差目标 ≤0.015','背面总侵入量目标 ≤0.030','普通 FDM 难以直接保证。试印精修，手推全程。'),
 ('齿条锁销','按配对槽试配，去除毛边','插到底后不突出、不自行滑出','局部近零间隙。无可靠数值公差，试配后定。'),
 ('UVC 板','孔矩 28 × 28，垫片 2.00 ±0.05','孔群总偏心 ≤0.06','以 P04、P05 和板卡三件叠合通规为准。'),
 ('工具转接盘','厚 10.00 ±0.05，双面平行 ≤0.05','孔矩 44 × 36，内圈 PCD 14','位置按配合页合计值。攻牙后以螺纹规复查。'),
 ('上臂 / 腕架','中心距 170.00 ±0.05','腕轴垂直度目标 0.05 / 50','以关节中心与端面建基准，禁止累计标注。')]
with (D/'Pairing.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['接口','试配要求','验收条件','备注']);w.writerows(pairs)
c=Canvas(str(D/'Fits.pdf'),pagesize=(960,665));c.setTitle('R06.1 · 试装公差与选配')
def t(x,y,s,z=11,col='#18354B'):
 c.setFillColor(HexColor(col));c.setFont('cn',z);c.drawString(x,y,str(s))
for pg in [1,2]:
 t(28,617,'六轴机械臂   /   '+('螺钉通孔与沉孔' if pg==1 else '配对件与装配验收'),22)
 t(775,618,'R06.1   /   mm   /   0%d'%pg,12)
 t(28,584,'冷态、去毛刺后的尺寸目标。所有数据为项目试配要求，须按实物筛选。配合页优先于零件图名义值。',13,'#006F66')
 table=[['特征','所在件','孔径下限','孔径上限','对件上限','总偏心','单边余量','补充要求'],*rows] if pg==1 else [['接口','冷态目标','验收条件','核对事项'],*pairs]
 xs=[34,147,253,322,391,462,520,594] if pg==1 else [34,148,425,646]
 for i,row in enumerate(table):
  y=544-28*i;c.setFillColor(HexColor('#E4F2F0' if i==0 else '#F0F5F8' if i%2 else '#FFFFFF'));c.rect(26,y-8,908,28,fill=1,stroke=0)
  for k,(x,v) in enumerate(zip(xs,row)):
   value=f'{v:.2f}' if type(v) in (int,float) else v
   size=min(11,(xs[k+1]-x-8 if k<len(xs)-1 else 925-x)/max(1,pdfmetrics.stringWidth(value,'cn',1)))
   t(x,y,value,size,'#006F66' if i==0 or (pg==1 and k==6) else '#18354B')
 notes=['单边余量 = (孔径下限 − 对件外径上限) / 2 − 总偏心。总偏心含双方孔位、基准偏差及偏斜投影，不能各用一遍。','未另分配时，双方各占总偏心的一半。通孔表不验证攻牙、沉头锥面、强度或盲孔底部。'] if pg==1 else ['配合值按实际对件选配。超差时局部精修或重做，不按整件比例缩放。导向轴、止口和齿面不能依赖切片自动补偿。','AK60 输出孔深、舵机自攻钉与止挡承载未定，禁止按此表批量下单。未列特征保持 STEP 名义值，未指定通用生产公差。']
 for j,s in enumerate(notes):t(28,65-j*23,s,11,'#934024' if j else '#18354B')
 c.showPage()
c.save()
