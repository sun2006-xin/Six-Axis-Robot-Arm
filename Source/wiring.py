"""Editable topology, no pin assignment or cable ratings."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pathlib import Path
import csv
pdfmetrics.registerFont(TTFont('cn','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
navy='#102E48';teal='#007661';orange='#BC5023';blue='#1D62A3';violet='#75428F';gray='#526978'
c=Canvas('Drawings/Wiring.pdf',pagesize=(1200,788));c.setTitle('六轴机械臂 · 供电与控制拓扑')
def box(x,y,w,h,b,r=9):
 c.setFillColor(HexColor(b));c.roundRect(x,788-y-h,w,h,r,stroke=0,fill=1)
def t(x,y,s,z=14,col=navy,mc=False):
 c.setFillColor(HexColor(col));c.setFont('cn',z);(c.drawCentredString if mc else c.drawString)(x,788-y,s)
def wire(coords,col,w=3):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.setLineJoin(1)
 for (x,y),(a,b) in zip(coords,coords[1:]):c.line(x,788-y,a,788-b)
def node(x,y,col):
 c.setFillColor(HexColor(col));c.circle(x,788-y,4,stroke=0,fill=1)
box(0,0,1200,788,'#F4F7FA',0);box(0,0,1200,92,navy,0)
t(32,43,'六轴机械臂    /    供电与控制',25,'#FFFFFF')
t(34,72,'每个电压组内并联取电，六个关节共用一对 CAN 信号线。',15,'#BDE7E0')
t(895,53,'R06.1     ·     系统拓扑     /     非针脚图',15,'#FFFFFF')
box(26,115,1148,360,'#FFFFFF')
t(49,149,'01    底座配电与六轴通信',18); t(755,149,'每条电源色线都代表正极和回路，分支保护略去。',14,gray)
box(48,174,185,112,navy);t(140,207,'底座配电箱',18,'#FFFFFF',True);t(140,235,'各路独立保护',14,'#DBEDF8',True);t(140,259,'处理制动回馈',14,'#DBEDF8',True)
wire([(233,192),(564,192)],orange);t(247,183,'48 V   /   到 J2 为止',13,orange)
wire([(233,257),(322,257),(322,215),(1084,215)],blue);t(663,204,'24 V   /   延伸至腕部',13,blue)
xs=[434,564,694,824,954,1084]
nodes=[]
for i,x in enumerate(xs):
 col=orange if i<2 else blue;start=192 if i<2 else 215
 if start==192:
  box(x-6,209,12,12,'#FFFFFF',0)
 wire([(x,start),(x,251)],col);node(x,start,col)
 box(x-55,251,110,93,'#FDEFE9' if i<2 else '#EAF3FB')
 t(x,277,'J%d    '%(i+1)+['底座','肩部','肘部','回转','俯仰','腕转'][i],15,col,True)
 motor=['AK60-39','AK60-39','AK45-36','AK45-10','AK45-10','AK45-10'][i]
 t(x,303,motor,14,navy,True);t(x,327,'ID  %02d'%(i+1),13,gray,True)
 wire([(x,344),(x,382)],teal)
 nodes.append(['J%d'%(i+1),motor,48 if i<2 else 24,'CAN',i+1])
box(48,354,117,57,navy);t(106,389,'上位机',16,'#FFFFFF',True)
wire([(165,382),(230,382)],gray,2);t(197,373,'USB',12,gray,True)
box(230,354,141,57,'#DBF3ED');t(300,389,'隔离 USB-CAN',14,teal,True)
wire([(371,382),(1126,382)],teal,4)
for x in xs:node(x,382,teal)
for x in (384,1126):
 box(x-4,370,8,24,teal,1);t(x,414,'120 Ω',12,teal,True)
t(751,406,'CAN-H 与 CAN-L 双绞主干    /    短分支    /    双向反馈',14,teal,True)
t(50,452,'编号为规划示例，需逐轴配置。主干仅在物理两端终端匹配，先查内置电阻。不同电压的关节共线前须核对总线参考电位与隔离。',13,gray)
box(26,493,1148,209,'#FFFFFF');t(49,528,'02    夹爪与相机各走自己的接口',18)
box(49,550,145,127,navy);t(121,603,'上位机',17,'#FFFFFF',True);t(121,631,'同一台电脑',13,'#BDE7E0',True)
wire([(194,579),(409,579)],violet);t(297,569,'USB 串口',13,violet,True)
box(409,552,222,54,'#F3ECF7');t(520,585,'Bus Servo Adapter (A)',14,violet,True)
wire([(631,579),(910,579)],violet);t(770,569,'12 V   /   GND   /   TTL',13,violet,True)
box(910,552,229,54,'#F3ECF7');t(1024,585,'ST-3215-C018 夹爪',15,violet,True)
wire([(194,654),(910,654)],blue);t(630,644,'独立 USB 数据线',14,blue,True)
box(910,627,229,54,'#EAF3FB');t(1024,661,'腕部 UVC 相机',15,blue,True)
wire([(520,552),(520,522),(580,522)],orange);t(592,527,'独立 12 V 供电，USB 不给舵机供动力',14,orange)
t(40,739,'加入开发板时，可将 USB-CAN 换成带 CAN 控制器和收发器的控制板。电脑负责视觉和轨迹，开发板负责定时通信与故障监测。',14)
t(40,765,'图中不含市电、急停、防坠和接插件针序。禁止将 48 V、24 V、12 V 输出直接并接。',14,orange)
c.showPage();c.save()
with open('Drawings/Nodes.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['节点','器件','供电V','接口','ID示例']);w.writerows(nodes);w.writerows([['夹爪','ST-3215-C018',12,'TTL','单独总线'],['摄像头','UVC','按板卡','USB','']])
