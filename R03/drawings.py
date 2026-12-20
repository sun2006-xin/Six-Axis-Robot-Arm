"""R03 engineering review sheets, units mm. Orthographic all-edge projections."""
from cell import *
import pymupdf as pdf
cache()
doc=pdf.open()
ink=(.08,.19,.26);teal=(.03,.39,.44);faint=(.84,.89,.9);grey=(.34,.44,.49);amber=(.77,.34,.08)
def line(a,b,c=grey,w=.7):page.draw_line(a,b,color=c,width=w)
def text(x,y,t,size=11,c=ink):
 page.insert_text((x,y),t,fontsize=size,fontname='china-s' if any(ord(z)>127 for z in t) else 'helv',color=c)
def rect(a,b,c,d,col):page.draw_rect((a,b,c,d),color=None,fill=col)
def fmt(k):return ('%.3f'%k).rstrip('0').rstrip('.')
def dims(a,b,x,y,off,dim):
 if dim==0:
  for X0 in [x-a/2,x+a/2]:
   line((X0,y+b/2+3),(X0,y+b/2+19),teal)
   line((X0-3,y+b/2+18),(X0+3,y+b/2+12),teal)
  line((x-a/2,y+b/2+15),(x+a/2,y+b/2+15),teal)
  text(x-11,y+b/2+28,fmt(off),10,teal)
 else:
  right=x+a/2+13
  for yy in [y-b/2,y+b/2]:
   line((right-11,yy),(right+5,yy),teal)
   line((right-3,yy+3),(right+3,yy-3),teal)
  line((right,y-b/2),(right,y+b/2),teal);text(right+5,y+4,fmt(off),10,teal)
def silhouette(s,axis):
 tri=mesh(s).triangles
 normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 look=np.eye(3)[3-sum(axis)] if axis else np.array([1.,1.,1.])
 tri=tri[normal@look>1e-8]
 edges=np.concatenate([tri[:,[j,(j+1)%3],:] for j in range(3)])
 ids=np.unique(edges.reshape(-1,3).round(4),axis=0,return_inverse=True)[1].reshape(-1,2)
 _,indices,count=np.unique(np.sort(ids,axis=1),axis=0,return_index=True,return_counts=True)
 return list(edges[indices[count==1]])
def sketch(lines,x,y,axis,title):
 lines=lines+silhouette(s,axis)
 text(x-147,y-113,title,11,teal)
 if axis:arr=[np.array([p[:,axis[0]],-p[:,axis[1]]]).T for p in lines]
 else:arr=[p@np.array([[.866,.5],[0,-1],[-.866,.5]]) for p in lines]
 a=np.concatenate(arr);lo=a.min(0);hi=a.max(0);d=hi-lo
 scale=min(230/d[0],166/d[1]);mid=(lo+hi)/2
 shape=page.new_shape()
 for p in arr:
  v=(p-mid)*scale+[x,y]
  if np.ptp(v,axis=0).max()>.01:shape.draw_polyline(v.tolist())
 shape.finish(color=ink if axis else teal,width=.72,closePath=False);shape.commit()
 if axis:
  for j in range(2):dims(*(d*scale),x,y,d[j],j)
notes={
'00':'底座孔 6 × 直径6.6 / PCD126|外圈座 直径100，深 10|后装 M3 孔 8 × PCD68',
'01':'内圈轴颈 直径80|肩座厚 8，中心孔 直径60|输出 3 × PCD30',
'02':'两轴中心距 160，板厚 8|肩端 3 × PCD30|肘端 4 × PCD47',
'03':'输出端 6 × PCD27|销孔 3 × 直径4.24 / PCD24|腕侧安装 PCD47',
'04':'输出 3 × PCD27|后装 4 × PCD47|两端板厚 6',
'05':'输出 3 × PCD27|后装 4 × PCD47|正交面需复核垂直度',
'06':'厚 6，外径 直径46|4 × M3 底孔 2.5 / PCD38|中孔 直径10',
'G01':'厚 8，端缘 R1.5|4 × 直径3.6 / PCD38|背面 3 × 直径5.4 深3',
'G02':'端块厚 8，R1|导杆孔 2 × 直径5.3，距 20|丝杠避让 直径6.6',
'G03':'导孔 直径5.4，中心距 20|丝杠避让 直径6.7|须增加螺母座或驱动螺纹',
'G04':'厚 2，边缘 R0.65|接触面 22 × 18|预留粘接或防脱界面',
'G05':'壁厚 2，外圆角 R0.75|与端块接触面待补固定',
'P01':'卡口净宽 8.8，内径 12.2|匹配上臂 8 厚板边|须验证弹性开合与保持力',
'P02':'电机包络 直径53，箍内径53.7|线槽内径 13.3|装配压紧量待设计',
'C01':'厚 8，4 × 直径6.8|孔距 78 × 56|柱脚连接另行设计',
'C05':'厚 6，4 × 直径3.6|孔距 66 × 20|按相机实际孔位修订',
'C08':'底厚 8，2 × 直径5.4|孔距 54|相机背部固定待定',
'S01':'限位凸块，根部半径 53|厚 7.5，需补固定与强度验算',
'S02':'固定挡块，内半径 55|按安装角导出，外形见投影|未验证冲击或制动能力',
'E05':'孔径 12，长度 7|外径 22，压紧方式待定',
'E06':'孔径 10，长度 6|外径 20，压紧方式待定',
'E07':'孔径 10，长度 6|外径 20，压紧方式待定',
'Rod':'导杆 直径5，长 80|需补轴向固定和耐磨设计',
'Screw':'外包络 直径6，长 80|左右旋分界、导程与端部未定'}
data=[(n.rsplit('_',1)[0],s,'base') for i,n,r,s in parts if r=='frame']
data+=[('R3_'+n,s,t) for i,n,c,s,t in extra if t in ('print','flex','extrusion','shaft') or n.startswith(('E01','E02','E03','E04'))]
for k,(n,s,role) in enumerate(data):
 key=n.split('_')[1]
 page=doc.new_page(width=1120,height=790)
 rect(0,0,1120,82,ink);text(33,35,'六轴机械臂   /   零件评审图',19,(1,1,1));text(34,62,'R03    /    GEOMETRY REVIEW                                        mm   /   NTS',11,(.7,.88,.92))
 text(783,49,n,18,(1,1,1));rect(766,99,1094,719,(.95,.97,.975))
 lines=[]
 for e in s.Edges():
  if e.Length()<1e-5:continue
  points=e.positions(np.linspace(0,1,2 if e.geomType()=='LINE' else 57).tolist())
  lines.append(np.array([p.toTuple() for p in points]))
 for x,y,axis,title in [(201,242,(0,1),'01    X Y'),(563,242,(2,1),'02    Z Y'),(201,553,(0,2),'03    X Z'),(563,553,None,'04    AXONOMETRIC')]:sketch(lines,x,y,axis,title)
 line((383,118),(383,694),faint);line((34,394),(733,394),faint)
 text(790,140,'几何与接口',17,teal);b=tuple(np.ptp(np.concatenate(lines),axis=0))
 for j,v in enumerate(b):
  text(791,174+25*j,'XYZ'[j]+'      '+fmt(v)+' mm',13)
 for j,t in enumerate(notes.get(key,'以配套 STEP 为几何依据|连接界面待定').split('|')):text(790,275+24*j,t,12)
 text(790,386,'材料与工艺候选',16,teal)
 material={'base':'6061-T6 铝 / 阳极氧化，配合面遮蔽','flex':'TPU / 弹性试样','print':'PETG / 仅用于试装','extrusion':'型材或线槽 / 按包络选型','shaft':'钢制标准件 / 规格待定'}.get(role,'机柜结构示意 / 定制件待定')
 text(790,417,material,12)
 text(790,462,'尺寸评审原则',15,teal)
 for j,v in enumerate(['外形尺寸取自 CAD 包围盒。','各视图独立缩放，显示全部棱线。','孔位、公差与装配基准须单独复核。','不得按页面比例量取加工尺寸。']):text(790,490+j*22,v,12)
 text(790,638,'状态    仅限数字评审',15,amber);text(790,666,'未经制造、公差或实物验收。',12)
 line((33,732),(1092,732),teal,1)
 text(33,761,'六轴机械臂    /    结构设计研究',12);text(990,761,'%02d   /   %02d'%(k+1,len(data)),13,teal)
 if role=='base':b=s.BoundingBox();s.translate((-b.xmin,-b.ymin,-b.zmin)).exportStl('Print/'+n+'.stl',.05,.15)
doc.save('Review_R03.pdf',deflate=True,garbage=4)
print('pages',len(doc))


