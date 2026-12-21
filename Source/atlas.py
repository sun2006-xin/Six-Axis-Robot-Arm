"""R06.2 drawing supplement. Python Source/atlas.py CACHE OUTPUT_DIR."""
from atlas_geometry import *
import pymupdf as pdf,ezdxf
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as H
from math import atan2,degrees,pi
cache,out=map(Path,sys.argv[1:3])
D=Path('Drawings')
E=D/'Assembly'
E.mkdir(exist_ok=True)
def read(k):return json.loads((cache/(k+'.json')).read_text())
info=read('info')
assert info['sha']==hashlib.sha256(src.read_bytes()).hexdigest()
fm.registerFont(TTFont('cn','C:/Windows/Fonts/msyh.ttc'))
fm.registerFont(TTFont('bold','C:/Windows/Fonts/msyhbd.ttc'))
c=Canvas(str(D/'Assembly.pdf'),pagesize=(1190.55,841.89),invariant=1)
c.setTitle('六轴机械臂 | R06.2 总装、剖面与检验')
N='#12334E';T='#007975';G='#597389';W='#FFFFFF';L='#C4D3DA';P='#EFF5F7';R='#AA5124'
toc=[]
def t(x,y,msg,size=12,col=N,align=0,b=False):
    f='bold' if b else 'cn'
    c.setFont(f,size);c.setFillColor(H(col))
    fn=[c.drawString,c.drawCentredString,c.drawRightString][align]
    fn(x,y,str(msg))
def path(pts,col=N,w=.75,dash=False):
    p=c.beginPath();p.moveTo(*pts[0])
    for a in pts[1:]:p.lineTo(*a)
    c.setLineWidth(w);c.setStrokeColor(H(col));c.setDash([7,3,1,3] if dash else []);c.drawPath(p);c.setDash([])
def line(x,y,X,Y,col=L,w=.65,dash=False):path([(x,y),(X,Y)],col,w,dash)
def box(x,y,w,h,col=P):
    c.setFillColor(H(col));c.rect(x,y,w,h,stroke=0,fill=1)
def start(code,title,desc,scale='NTS'):
    toc.append([1,code+'  '+title,len(toc)+1])
    box(32,766,74,41,N);t(69,779,code,15,W,1,True)
    t(126,777,title,24,N,b=True);t(1155,781,desc,13,G,2)
    line(32,751,1157,751,N,1.5);line(32,77,1157,77,N,1.3)
    for x,a,h in [(34,'六轴机械臂    /    RB9','R06.2   ·   机械工程图'),(285,'数字试装    /    待实物复核','装配基线    R06.1'),(583,'单位   mm     /     A3','比例   '+scale+'    ·    以标注为准'),(865,'SA6  –  '+code,'图号    /    第 %02d 张'%len(toc))]:
        t(x,51,a,13,N,b=True);t(x,31,h,11,G)
        if x>35:line(x-15,24,x-15,76)
    t(1150,43,'R 06.2',18,T,2,True)
def panel(x,y,title,lines,w=322):
    box(x,y-8,w,26);t(x+8,y,title,12.6,T,b=True)
    for k,z in enumerate(lines):t(x+7,y-33-21*k,z,11.7,R if z.startswith('※') else N)
def dim(a,b,offset,label,vertical=False):
    x,y=a;X,Y=b
    if vertical:
        line(x,y,offset,y,T);line(X,Y,offset,Y,T)
        c.saveState();c.translate(offset,0);c.rotate(90)
        dim((y,0),(Y,0),0,label);c.restoreState();return
    line(x,y,x,offset,T);line(X,Y,X,offset,T);line(x,offset,X,offset,T)
    for q,sg in [(x,1),(X,-1)]:
        for d in (-2,2):line(q,offset,q+sg*6,offset+d,T,.85)
    t((x+X)/2,offset+5,label,12,T,1,True)
def mark(x,y,s,col=T,r=12):
    c.setFillColor(H(col));c.circle(x,y,r,stroke=0,fill=1);t(x,y-4,s,10,W,1,True)
def plot(k,x,y,w,h,col=N,pen=.72,save=False):
    v=read(k);m=np.vstack(v);lo=m.min(0);hi=m.max(0)
    sc=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))
    def f(pt):return (np.array(pt)-(lo+hi)/2)*sc+[x,y]
    if save:
        d=ezdxf.new('R2010');d.units=4;ms=d.modelspace();d.layers.add('VISIBLE',color=7)
    for pts in v:
        path(f(pts),col,pen)
        if save:ms.add_lwpolyline(pts,dxfattribs={'layer':'VISIBLE'})
    if save:d.saveas(E/(k+'.dxf'))
    return f
def cross(f,p,r=11):
    x,y=f(p);line(x-r,y,x+r,y,T,.7,True);line(x,y-r,x,y+r,T,.7,True)
def section(k,rect,area,save=True):
    x,y,w,h=rect;u,v,U,V=area
    sc=min(w/(U-u),h/(V-v))
    def f(a):return (np.array(a)-[(u+U)/2,(v+V)/2])*sc+[x+w/2,y+h/2]
    c.saveState();frame=c.beginPath();frame.rect(*rect);c.clipPath(frame,stroke=0)
    if save:
        d=ezdxf.new('R2010');d.units=4;ms=d.modelspace()
    for i,loops in read(k):
        q=c.beginPath()
        for lp in loops:
            a=f(lp);q.moveTo(*a[0])
            for pt in a[1:]:q.lineTo(*pt)
            q.close()
            if save:
                lay='CUT_%03d'%i
                if lay not in d.layers:d.layers.add(lay,color=1+i%6)
                ms.add_lwpolyline(lp,close=True,dxfattribs={'layer':lay})
        c.saveState();c.setLineWidth(.9);c.setStrokeColor(H(N));c.setFillColor(H(['#DBE7F0','#C5E6DF','#F8E6CB','#E5E9F8'][i%4]))
        c.drawPath(q,fill=1,stroke=1,fillMode=0);c.clipPath(q,stroke=0,fillMode=0)
        sg=1 if i%2 else -1
        loops2=[f(lp) for lp in loops]
        for l in range(-int(h),int(w+h),7+i%4):
            hits=[]
            for poly in loops2:
                vals=poly[:,0]-x-sg*(poly[:,1]-y)-l
                for idx in np.where((vals[:-1]>0)!=(vals[1:]>0))[0]:
                    hits.append(float(poly[idx,1]+(poly[idx+1,1]-poly[idx,1])*vals[idx]/(vals[idx]-vals[idx+1])))
            hits.sort()
            for j in range(0,len(hits)-1,2):
                y0=max(y,hits[j]);y1=min(y+h,hits[j+1])
                if y1>y0:line(x+l+sg*(y0-y),y0,x+l+sg*(y1-y),y1,G,.42)
        c.restoreState()
    if save:d.saveas(E/(k+'.dxf'))
    c.restoreState()
    return f
def table(head,rows,widths,y=685,dy=34,fs=12):
    assert sum(widths)<=1126
    for i,row in enumerate([head]+rows):
        yy=y-dy*i
        box(32,yy-dy*.33,sum(widths),dy,N if not i else P if i%2 else W)
        x=32
        for j,(s,w) in enumerate(zip(row,widths)):
            size=min(fs,(w-18)*fs/max(1,fm.stringWidth(str(s),'cn',fs)))
            assert size>8,(row,s,w,size)
            t(x+9,yy,str(s),size,W if not i else T if not j else N,b=not i);x+=w
    return yy
def end():c.showPage()
x0,x1,y0,y1,z0,z1=info['bounds']
start('A01','整机外形与关节中心','主视   XY    /    观察方向 −Z    ·    公开 STEP 的装配姿态')
f=plot('front',407,412,632,511,save=True)
dim(f((x0,-187)),f((x1,38)),110,'%.2f  REF'%(x1-x0))
dim(f((x0,y0)),f((64,y1)),51,'%.2f  REF'%(y1-y0),True)
dim(f((100,-187)),f((0,0)),773,'187',True)
for j,p,d in [('J2',(0,0),(-58,19)),('J3',J3[:2],(-62,38)),('J5',J5[:2],(67,30))]:
    cross(f,p,17);a=f(p);line(*a,*(a+d),T);mark(*(a+d),j)
line(*f((0,0)),*f(J3[:2]),T,.8,True);line(*f(J3[:2]),*f(J5[:2]),T,.8,True)
for a,b,s,ang in [(np.zeros(2),J3[:2],'170 ±0.05',68),(J3[:2],J5[:2],'150  REF',-20)]:
    c.saveState();c.translate(*f((a+b)/2));c.rotate(ang);t(0,53,s,13,T,1,True);c.restoreState()
panel(817,711,'01    基准与包络',['台面 Y = −187，肩轴为原点。','X 向右，Y 向上，Z 指向读者。','X   −100.00 … +363.78','Y   −187.00 … +187.62','Z     −90.00 …   +90.00'])
panel(817,527,'02    当前姿态   /   °',['J1   0       J2   +68       J3   +88','J4   0       J5   −31       J6     0','指垫净开口 79，手腕相机随动。','转轴中心距按轴线交点测量。'])
panel(817,368,'03    图纸边界',['156 个实体，电机为简化包络。','外形不含线束、台下紧固件与工件。','REF 均为参考，禁止推算最大臂展。','※ 动态扫掠和插头净空须单独检查。'])
t(820,150,'463.78 × 374.62 × 180',21,N,b=True);t(820,118,'当前姿态    /    X × Y × Z',12,G)
end()
start('A02','俯视、侧视与安装基准','第三角方向标识    /    投影各自缩放    ·    A–A 见 S01')
f=plot('top',384,552,570,245,save=True)
t(42,710,'01    俯视     X / −Z',14,T,b=True)
dim(f((-100,-90)),f((100,-90)),400,'200')
dim(f((-100,-90)),f((-100,90)),69,'180',True)
for a in [-85,85]:
    for b in [-75,75]:cross(f,(a,b))
dim(f((-85,75)),f((85,75)),686,'170')
dim(f((-85,-75)),f((-85,75)),96,'150',True)
line(*f((-130,0)),*f((130,0)),R,1,True)
for a in (-112,125):t(*f((a,20)),'A',14,R,1,True)
panel(749,696,'02    底板与工作台',['板厚 12；底板中心与 J1 轴对齐。'.replace('；','，'),'4 × Ø9 通孔，X = ±85，Z = ±75。','6 × M6 贯穿，分布圆 Ø126。','穿台 M8 长度依据台厚及背板另定。','底板平面贴合后再紧固，避开台架横梁。'],402)
line(35,378,1150,378)
f=plot('side',245,225,260,226,save=True);t(43,346,'03    右视    −Z / Y',13,T,b=True)
dim(f((-90,-187)),f((90,-187)),92,'180')
plot('iso',789,224,490,272,save=True);t(539,346,'04    轴测',13,T,b=True)
end()
groups=selections()
with open(D/'Explosion.csv','w',newline='',encoding='utf-8-sig') as file:
    wr=csv.writer(file);wr.writerow(['group','description','STEP_product'])
    for j,(n,ids) in enumerate(groups,1):
        for i in ids:wr.writerow(['E%02d'%j,n,info['names'][i]])
start('E01','整机爆炸装配图','25 组    /    156 个实体    ·    引线圆号与 E02、E03 及 Explosion.csv 一致')
f=plot('explode',506,418,848,600,pen=.85,save=True)
tags=f(read('tags'))
offsets=[(-117,-16),(-112,-12),(97,-4),(-82,8),(93,-5),(104,0),(-80,-8),(-80,60),(-62,44),(33,54),(0,56),(64,6),(70,-5),(-65,-5),(-64,0),(-62,0),(-50,-15),(-66,0),(57,23),(88,-8),None,None,None,(61,-14),(-63,-12)]
for j,(p,d) in enumerate(zip(tags,offsets),1):
    if d:
        line(*p,*(p+d),T,.8);mark(*(p+d),'%02d'%j)
for j,(n,ids) in enumerate(groups,1):
    a=724-24.4*(j-1)
    t(941,a,'%02d'%j,11,T,b=True);t(980,a,n,12);t(1138,a,str(len(ids)),11,G,2)
line(918,105,918,731)
t(46,102,'按轴向分离，局部偏移避让。20–23 为夹爪核心，拆分见 E03。位移不代表可行插入路径。',11,G)
end()
parts=['A01_Bench','S2_00  ·  M6×40 / M3×10','AK60-39','5 × M2×6  预置','61816 + 内挡板','S2_01','AK60-39 + 限位','S2_02 + 线桥','AK45-36','S2_03','AK45-10','S2_04','AK45-10','S2_05','AK45-10','S2_06','B9_Adapter','B9_P04','P05 + UVC','P00 + MF106','Ø6 × 125  两件','ST-3215-C018 等','B9_P03  18T','夹指 / 齿条 / 销 / 垫','夹指 / 齿条 / 销 / 垫']
for a,b,cols,rows,code,title in [(0,15,5,3,'E02','分组索引   /   底座至手腕'),(15,25,5,2,'E03','分组索引   /   法兰至指端')]:
    start(code,title,'每格独立缩放    ·    同一编号内保留配套紧固件    /    数量见 BOM.csv')
    for j in range(a,b):
        xx=37+(j-a)%cols*224;yy=716-(j-a)//cols*(208 if a==0 else 238)
        mark(xx+14,yy,'%02d'%(j+1));t(xx+38,yy-5,groups[j][0],13,N,b=True)
        line(xx,yy-22,xx+208,yy-22)
        plot('e%02d'%j,xx+104,yy-95,186,129,pen=.68)
        t(xx+103,yy-181,parts[j],11,G,1)
    if a:
        panel(38,225,'固定侧',['16 → 17 用 M3×12，18 用 M3×8。','相机板由四角 M2 固定，检查尾插。'])
        panel(408,225,'传动侧',['舵机与中心齿轮同轴，先检验舵盘。','两齿条相差 180°，分别卡入夹指。'])
        panel(780,225,'导向侧',['两杆同时穿指，锁销到位后检查全程。','夹爪开口按指垫内表面间距计。'])
    end()
start('S01','A–A   /   底座与回转支承','Z = 0    ·    沿 −Z 观察    /    切面轮廓取自装配实体，外部未切边省略')
f=section('base',(55,155,687,501),(-102,-190,102,-55))
dim(f((-100,-187)),f((100,-187)),121,'200')
dim(f((-72,-175)),f((72,-175)),148,'Ø144')
dim(f((-50,-88)),f((50,-88)),685,'Ø100   座孔')
dim(f((-40,-88)),f((40,-88)),639,'Ø80   轴颈')
line(*f((0,-189)),*f((0,-55)),T,.9,True)
dim(f((72,-175)),f((58,-87.9)),731,'87.10',True)
t(43,716,'01   中心截面  /  旋转轴 Y',13,T,b=True)
t(793,716,'02   局部放大  /  +X 侧',13,T,b=True)
section('base',(789,474,338,205),(32,-103,61,-81),False)
panel(787,424,'03    从内到外',['回转台 → Ø80 内圈 → 密封包络','→ Ø100 外圈 → 轴承座。','两圈名义宽 10，容纳宽各 10.10。','两处轴向间隙分别检验，不合并。'],365)
panel(787,242,'04    装配检查',['贴合基准为底板下表面。','外盖五钉预置，内挡板六钉均布。','※ 轴承为包络，未表达滚道与滚珠。','冷态选配见 T01 与配对公差页。'],365)
end()
start('S02','B–B   /   工具法兰螺钉与沉孔','腕部局部坐标    ·    Y′ = +22    /    沿 −Y′ 观察，图中竖向为 Z′')
f=section('screw',(151,174,424,493),(401,-29,440,29))
dim(f((411.2,25)),f((420.2,25)),702,'9')
dim(f((420.2,25)),f((430.2,25)),702,'10 ±0.05')
dim(f((420.2,-22)),f((426.7,-22)),146,'6.5')
dim(f((426.7,-22)),f((430.2,-22)),110,'3.50');t(400,109,'±0.05',10,T)
dim(f((430.2,-18)),f((430.2,18)),580,'36',True)
for z in [-18,18]:line(*f((405,z)),*f((436,z)),T,.7,True)
panel(676,706,'01    剖切位置    /    S2_06 → B9_Adapter',['两盘外径 Ø68。X′ 指向指端，原点沿用直臂坐标。','贴合面 X′ = 420.20。上下螺钉中心 Z′ = ±18。','另两孔位于 Y′ = −22。四孔矩 44 × 36。'],465)
panel(676,544,'02    外圈     4 × M3×12',['从转接盘外侧装入。Ø3.50–3.58 贯通。','沉孔 Ø6.20–6.30，头高 ≤3.00。','末端盘 M3 贯穿，名义旋入 5.50。','板厚与沉深取极限后夹厚 6.40–6.60。','螺钉实际长度为 L 时，旋入为 L−6.60 至 L−6.40。'],465)
panel(676,331,'03    内圈     4 × M3×8',['孔圆 Ø14，首孔 45°，与本剖切面错开。','P04 名义夹厚 3，转接盘 M3，名义旋入 5。','先固定外圈，再安装 P04。复核刀具及舵机包络。','※ 不与 Optional_68 叠装。有效牙长须扣除倒角。'],465)
end()
start('S03','C–C 与 D–D   /   夹指导向与开口',' X′ 沿工具轴    ·    Z′ 沿导杆    /    端垫计入净开口')
f=section('jaw',(57,154,360,523),(470,-65,565,65))
g=section('guides',(471,154,320,523),(470,-65,565,65))
dim(f((552.2,-39.5)),f((552.2,39.5)),433,'79  REF',True)
dim(g((493.2,-62.5)),g((493.2,62.5)),457,'125',True)
line(*g((493.2,-65)),*g((493.2,65)),T,.8,True)
t(55,705,'C–C    Y′ = 0    /    指垫中心面',13,T,b=True);t(472,705,'D–D    Y′ = +16    /    上导杆',13,T,b=True)
panel(811,686,'01    两根导杆',['Ø6 × 125，中心 Y′ = ±16。','中心距 32.00 ±0.04。','实际有效孔径比实杆大 0.14–0.24。','两指同时穿杆检验，不以单孔代替。'])
panel(811,497,'02    对中与行程',['对称中心为 Z′ = 0。','指垫 14 × 12，含胶厚 1.5。','开口从 79 至 24，各指走 27.5。','齿轮节径参考 Ø14.4，齿数 18。'])
panel(811,307,'03    检验顺序',['先试滑动，再装齿条、锁销和齿轮。','检查全程无顶齿、掉销和夹指歪斜。','※ 仅显示切到的导向和指端相关件。','自由开合不能证明带载夹持力。'])
end()
def rows(file):
    with open(file,encoding='utf-8-sig') as f:return list(csv.DictReader(f))
start('T01','基准、形位与表面要求','试制检验建议    /    冷态无载    ·    孔径与偏心优先按 Fits，选配优先按 Pairing')
table(['零件 / 组','A   首基准','B   中心 / 次基准','C   定向基准','试制控制与量测方法'],[
['底板 A01','台面接触面','J1 孔组拟合轴','+X 固定孔','A 平面度 0.10，座面相对 A 平行 0.08，平板扫表'],
['轴承座','底部安装面','Ø100 座孔轴','+X 底部孔','轴线对 A 垂直 Ø0.03 / 10，挡肩相对 B 端跳 0.02'],
['回转台','J1 输出贴合面','Ø80 轴颈轴','首个 M4 孔','挡肩相对 B 端跳 0.02，轴颈圆柱度 0.005'],
['内挡板 / 外盖','套圈侧平面','内圆轴','首个沉孔','两面平行 0.02，装后螺钉头不突出，复查轴向间隙'],
['上臂','J2 贴合面','J2 中心孔轴','指向 J3 中心','两端中心距 170 ±0.05，贴合面平行 0.05'],
['前臂、两腕架','近端贴合面','近端孔组轴','远端轴向','用检棒与方尺量两轴垂直度 0.05 / 50'],
['末端盘、转接盘','近端法兰面','外圆轴线','+Y +Z 角孔','两面平行 0.05，孔矩按 I21–I23，平板扫表'],
['隔套、内圈垫片','支承面','通孔轴','旋转对称','厚度见通孔表，平行 0.01，外径不蹭对件'],
['线桥背板','夹持面','M3 轴','长边','夹面平面度 0.10，直角边去毛刺，实配两块线桥'],
['夹爪主体与指组','装配面','导杆基准轴','另一根杆','双杆同穿，中心距与有效孔径按配对表，滑动全程'],
['P04 / P05','相机贴合面','四孔拟合中心','板边正向','面贴合后四孔同检，定位偏心预算三件共享']
],[166,147,164,147,500],700,36,12)
panel(35,229,'金属件未注项    /    试制目标',['非配合线性 ≤30 取 ±0.10，>30 至 120 取 ±0.15。','>120 至 250 取 ±0.20。未注非功能角 ±0.5°。','轴承面 Ra 0.8，贴合面 Ra 1.6，其他铣面 Ra 3.2 μm。','不含螺纹、齿面、限位、定位、轴向间隙和配合。'],531)
panel(615,229,'判读与检验    /    不允许重复叠加',['所有公差为成品目标，功能面遮蔽，去毛刺后测量。','孔中心以各图局部坐标复核，A、B、C 按行独立定义。','毛坯材料与光洁度需加工方确认，打印件不套金属公差。','※ 选配并复测，目标不代表已测值或带载验收。'],535)
end()
start('T02','紧固件与极限尺寸链','螺钉头下长度 L    ·    夹厚 g    ·    旋入 e = L − g    /    取实际有效牙深验证')
data=[]
for j,r in enumerate(rows('Analysis/motor_holes.csv')):
    l=[10,8,12,10,10,10][j];e=float(r['engagement']);dep=float(r['drawing_depth'])
    data.append([['J1 / J2 背','J1 / J2 出','J3 背','J3 出','J4–6 背','J4–6 出'][j],r['qty']+' × M'+r['thread']+'×'+str(l),'%.2f'%(l-e),'%.2f'%e,'%.2f'%dep,'%.2f'%(dep-e),['端面内缩 18.5','待确认，见下','板厚 8','板厚 7','板厚 6','J6 另有沉深 3'][j]])
table(['接口 / 每轴','数量与规格','名义 g','名义 e','图示深','名义余深','检查'],data,[180,200,123,120,123,142,236],696,37,13)
panel(33,400,'01    最差条件    /    全部以实测长度复核',['e 最小 = L 最小 − g 最大，e 最大 = L 最大 − g 最小。','实际全牙深须扣除孔口不完整牙、底部退刀与碎屑。','有效旋入下限按母材与预紧另定，不能用孔深代替。','※ AK60 输出 STEP 约 1.5，图示 4，名义旋入 3。','按较浅孔将超深约 1.5，确认前禁止锁付。'],535)
panel(605,400,'02    轴承配合    /    各挡面独立核验',['B 为实测套圈宽，W 为肩面至盖面的实际容纳宽。','W = 10.10 ±0.02，要求 0.05 ≤ W − B ≤ 0.15。','要使 W 全区间均满足，B 须在 9.97 至 10.03 内。','内孔 d 实测后，轴颈做成 d−0.025 至 d−0.010。','外圈 D 实测后，座孔做成 D+0.015 至 D+0.035。'],545)
panel(33,193,'03    偏心与支承',['装上电机后扫表复查旋转中心与座孔轴。偏心、跳动与倾斜投影总和必须小于实测可用单边间隙。','两处支承不得硬拉对中。无预紧试转若卡滞或蹭盖立即停装。当前间隙只用于静态试配，不用于确定运转配合。'],1117)
end()
start('T03','限位弧槽与方向基准','局部角度为从 +u 向 +v    /    角度按度，深度沿输出正轴    ·    非软件运行限位')
data=[]
for j,(a,r,lo,hi,wide,deep,head,cap) in enumerate([(0,54,-38,38,5.6,2.7,5.03,2.4),(123.75,34,36,106,6.1,2.4,5.5,2.1),(-90,24,52,136,6.1,2.4,5.5,2.1),(135,23.75,-42,42,5.1,1.9,4.5,1.6),(135,23.75,-77,8,5.1,1.9,4.5,1.6),(-105,23.75,-29,29,5.1,1.9,4.5,1.6)],1):
    gap=(wide-.05-head)/2-.12;assert gap>0 and deep-.05-cap>0
    data.append(['J'+str(j),['X / −Z','X / Y','X / −Y','Y / Z','X / Y','Y / Z'][j-1],r,a,'%g … %g'%(a-hi,a-lo),'%.2f × %.2f'%(wide,deep),'%.3f'%gap,'%.2f'%(deep-.05-cap)])
table(['轴','u / v','槽半径','挡件角','槽中心起止角','槽宽 × 深','径向余量','深度余量'],data,[76,126,116,132,185,175,154,160],690,39,13)
panel(35,389,'01    尺寸链    /    试装判据',['槽宽、槽深各 ±0.05，挡件与槽的合计径向偏差 ≤0.12。','径向余量 = (最小槽宽 − 最大头径) / 2 − 0.12。','J1 柱 Ø5 ±0.03，J2 / J3 头径 ≤5.50，腕部 ≤4.50。','最大入槽量依次为 2.40、2.10、1.60。','深度余量为最小槽深减最大入槽量。此处不含槽端角误差。'],535)
panel(607,389,'02    相位与切槽',['端部半圆半径等于槽宽的一半。槽起止值为端圆中心。','J1 在输出面沿轴向 +10 处开始，其余槽从输出面起。','各轴中心与基向量取自未弯折臂架，与整机姿态图区分。','J3 的 v 取 −Y，引用 XY 孔位时须换符号。','※ 挡件位置取决于具体电机，替代件需要重新定相。'],544)
t(45,151,'合装前复核端部余隙、工具通道及线束。机械挡柱不能承担急停和归零碰撞。',13,R)
end()
holes=rows(D/'HoleMap.csv')
for j,(model,axes,pages,span,neck) in enumerate([('AK60-39','J1  /  J2',[6,7],48.5,18.5),('AK45-36','J3',[8,9],54.5,0),('AK45-10','J4  /  J5  /  J6',[11,12],45.2,0)],1):
    start('M0'+str(j),model+'   /   '+axes,'固定端与输出端    ·    两端沿同一方向投影    /    孔坐标来自连接件')
    for side,page in enumerate(pages):
        rr=[r for r in holes if int(r['page'])==page]
        r=rr[0]; pts=np.array([[float(q['du']),float(q['dv'])] for q in rr])
        rad=np.linalg.norm(pts[0]); angle=degrees(atan2(pts[0,1],pts[0,0]))
        dia=float(r['diameter']);x=243+side*405;y=499;sc=128/rad
        t(x,703,['01     固定端','02     输出端'][side],15,T,1,True)
        c.setDash([6,3]);c.setStrokeColor(H(G));c.setLineWidth(.65);c.circle(x,y,128);c.setDash([])
        line(x-163,y,x+165,y,G,.6,True);line(x,y-162,x,y+162,G,.6,True)
        t(x+171,y-3,'u',12,G);t(x-3,y+168,'v',12,G)
        for idx,(a,b) in enumerate(pts):
            c.setStrokeColor(H(T if idx==0 else N));c.setLineWidth(1.6);c.circle(x+a*sc,y+b*sc,dia*sc/2)
            if not idx:line(x,y,x+a*sc,y+b*sc,T,.95)
        if page==9:
            for q in holes:
                if q['page']=='10':
                    c.setStrokeColor(H(R));c.circle(x+float(q['du'])*sc,y+float(q['dv'])*sc,2.12*sc)
        t(x,290,'%d × Ø%g    /    PCD %g    /    首孔 %g°'%(len(rr),dia,round(rad*2,3),round(angle,3)),13,N,1,True)
        t(x,262,'I%02d    ·    (%+.3f, %+.3f)'%(page,*pts[0]),12,T,1)
    panel(855,699,'03    对向面距离',['输出面至固定面 %g'%span,'固定面后净空参考 %g'%neck,'以上取自本版简化模型。','实物需复核止口与尾插。'],291)
    panel(855,520,'04    正方向',['角度自 +u 向 +v。','图示为制件通孔，不是牙径。',['J2 为 XY，J1 转 X / −Z。','XY 投影，橙圈为销让孔。','J4、J6 用 YZ，J5 用 XY。'][j-1],'换观察侧时须镜像换算。'],291)
    panel(855,344,'05    电机螺纹',['背 / 出  '+['M3 / M4','M3 / M3','M2.5 / M2.5'][j-1],'深度、余量查 T02。','弧槽和挡件另查 T03。'],291)
    panel(37,185,'适配边界',['本页只表示孔中心与制件通孔。端面距取装配基准，不等于商品总长。候选电机两端须共用一套相位基准。','※ '+['AK60 输出孔深冲突仍待确认。J1、J2 后侧需给机身留出通道。','三处 Ø4.24 避让深 2.6，PCD 24。销高、外壳总长另核。','腕部限位半径 23.75 与固定端孔圆半径 23.5 不可混用。'][j-1]],1115)
    end()
c.save()
doc=pdf.open(D/'Assembly.pdf')
for i,p in enumerate(doc):
    p.get_pixmap(matrix=pdf.Matrix(.69,.69)).save(cache/('p%d.png'%i))
    for b in p.get_text('blocks'):
        assert min(b[0:2])>=0 and b[2]<=1191 and b[3]<=842,(i,b)
print(len(doc),'sheets')
c=Canvas(str(D/'Metal.pdf'),pagesize=(1190.55,841.89),invariant=1)
c.setTitle('六轴机械臂 | R06.2 金属件剖面与加工检验')
specs="""底板|I01–02|4 × Ø9，孔矩 170 × 150|PCD 126，6 × M6×1 贯穿|底孔 Ø5，严禁将其当作光孔|台面贴合，底板安装方向见 A02
线桥背板|I29|外形 18 × 34，厚 4|中心 M3×0.5 贯穿，底孔 Ø2.5|与 P03 夹在长槽两侧，配 M3×16|四边去锐，避免夹伤护套
转接盘|I22–23|外圆 Ø68，中心 Ø6.2|4 × Ø3.5，沉 Ø6.2 深 3.5|4 × M3×0.5 贯穿，PCD 14|两面平行 0.05，沉孔朝夹爪
内挡板|I19|外圆 Ø84.8，内圆 Ø70|6 × Ø2.3，PCD 74.8|大端 Ø4.44 ±0.04，90° ±0.5°|沉孔从 −Z 侧进入，头部齐平
外压盖|I17|外圆 Ø115.8，内圆 Ø95.2，厚 2|5 × Ø2.3，不等分，沉孔从 +Z 进入|大端 Ø4.44 ±0.04，90° ±0.5°|一体挡柱 Ø5 ±0.03，高 3.2，X = 54
轴承座|I03–04、18|法兰 Ø144，内腔 Ø108 / Ø60 / Ø82|轴承座孔 Ø100，深 10.10 ±0.02|5 × M2×0.4，底孔 Ø1.6 深 5.2|座孔选配见 T02，避开负 Z 走线窗
回转台|I05–06、20|轴颈 Ø80 按 T02，肩台 Ø85|6 × M2×0.4，底孔 Ø1.6 深 5.2|3 × Ø4.46，沉 Ø7.7 深 12 ±0.05|J2 侧 Ø60，8 × Ø3.46，弧槽见 T03
上臂|I07–08|中心距 170 ±0.05，中心 Ø12 / Ø16|减重槽 R10，端圆中心 X = 39、116|3 × Ø4.46，沉 Ø7.7 深 3 ±0.05|J3 侧 4 × Ø3.46，槽面朝向见 T03
前臂|I09–11|J3 法兰厚 7，中心 Ø10|3 × Ø4.24 避销深 2.60，PCD 24|J4 背面厚 6，中心 Ø14|两面 X = 230.8 / 236.8，检棒核垂直
回转腕架|I12–13|J4 输出板厚 6，X = 282 至 288|J5 固定板厚 6，Z = −29 至 −23|两端中心通孔 Ø10 / Ø12|两轴垂直 0.05 / 50，挡件见 T03
俯仰腕架|I14–15|J5 输出板厚 6，Z = 22.2 至 28.2|J6 固定板厚 6，X = 360 至 366|两端中心通孔 Ø10 / Ø12|两轴垂直 0.05 / 50，挡件见 T03
末端盘|I16、21|外圆 Ø68，中心 Ø10|3 × Ø2.96，沉 Ø5.4 深 3 ±0.05|4 × M3×0.5 贯穿，44 × 36|沉孔朝 +X，限位槽朝 −X，见 S02
限位隔套|T03|外圆 Ø5.80 ±0.03|内孔 Ø3.30 至 Ø3.36|M3×10，夹厚 5，核母件螺纹|两端面平行 0.01，检查端面支承
轴承内圈垫片|S03|外圆 Ø6.80 ±0.03|内孔 Ø4.24 至 Ø4.30|MF106 内圈用，配低头 M4×8|两面平行 0.01，不可刮蹭外圈""".splitlines()
for i,p in enumerate(sorted(Path('CAD/Metal').glob('*.step')),1):
    key='d%02d'%i;title,ref,*lines=specs[i-1].split('|')
    start(key.upper(),title+'   /   '+p.stem,'金属件剖面   ·   '+ref+'   /   详见同号 STEP 与零件三视图')
    point=np.vstack([v for _,lp in read(key) for v in lp])
    u,v=point.min(0);U,V=point.max(0)
    flat=i in [1,2,4,5,8,14]
    if flat:
        plan=plot('plan%02d'%i,402,540,547,218)
        if i==8:
            dim(plan((0,0)),plan((170,0)),409,'170 ±0.05')
            cross(plan,(0,0));cross(plan,(170,0))
        if i in (4,5):cross(plan,(0,0))
        t(65,565,'端面',12,G)
    f=section(key,(113,243,589,134) if flat else (113,247,589,366),(u,v,U,V))
    coord='XY   /   Z = 0' if i in (1,6,7) else 'XZ   /   Y = '+{3:'22',12:'9.54594'}.get(i,'0')
    t(43,700,'01    局部剖面    '+coord,15,T,b=True)
    labelX={1:'200',3:'10 ±0.05',12:'9',13:'Ø5.80 ±0.03',14:'Ø6.80 ±0.03'}
    labelY={1:'12',2:'4',4:'2',6:'87.10',8:'8',13:'5 ±0.03',14:'0.50 ±0.02'}
    dim(f((u,v)),f((U,v)),205,labelX.get(i,'%g'%round(U-u,3)+('  REF' if i in (7,9,10,11) else '')))
    dim(f((u,v)),f((u,V)),75,labelY.get(i,'%g  REF'%round(V-v,3)),True)
    t(47,127,'剖切坐标沿用零件 STEP。REF 表示截面参考跨度，不能当作毛坯尺寸。',11.5,G)
    line(750,112,750,723)
    plot('m%02d'%i,949,603,299,204)
    panel(784,446,'02    结构与方向',lines,361)
    panel(784,273,'03    试制检验',[('不锈钢候选' if i>=13 else '6061-T6 候选')+'    /    每台 %d 件'%(2 if i in [2,14] else 1),'成品基准和表面要求见 T01。','通孔查 Fits，配合尺寸查 Pairing。','未给有效牙深及刀具退让处需复核。','※ 试装图，未完成工艺签核。'],361)
    end()
c.save()
book=pdf.open(); chapters=[]
for name,title,num in [('Assembly','总装 · 剖视 · 检验 · 电机',14),('R06','零件三视图',23),('Interfaces','接口与孔位',29),('Fits','试配公差',2),('Wiring','电气拓扑',1),('Metal','金属件剖切与检验',14)]:
    inp=pdf.open(D/(name+'.pdf'));assert len(inp)==num
    first=len(book)+1;chapters.append([1,title,first])
    for k,page in enumerate(inp):
        lines=page.get_text().splitlines()
        item={'Metal':lambda:toc[k+14][1],'Assembly':lambda:toc[k][1],'R06':lambda:lines[1]+'  /  '+lines[2],'Interfaces':lambda:'I%02d   '%(k+1)+lines[0],'Fits':lambda:['螺钉与沉孔','配对件'][k],'Wiring':lambda:'供电与通信'}[name]()
        chapters.append([2,item,first+k])
    book.insert_pdf(inp)
book.set_toc(chapters);book.set_metadata({'title':'六轴机械臂 R06.2  |  机械工程图册'})
book.save(out/'R06.2_Drawings.pdf',garbage=4,deflate=True)
for i,key in [(0,'Overall'),(2,'Exploded'),(5,'Bearing'),(12,'Mounts')]:
    doc[i].get_pixmap(matrix=pdf.Matrix(1.55,1.55)).save(Path('Media')/(key+'.png'))
met=pdf.open(D/'Metal.pdf')
met[5].get_pixmap(matrix=pdf.Matrix(1.5,1.5)).save(Path('Media/Metal.png'))
print('combined',len(book))
