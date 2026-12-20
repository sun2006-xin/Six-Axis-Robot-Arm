from cell import *
import vtk, imageio_ffmpeg as ff
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image,ImageFont,ImageDraw
W,H=1280,720;ren=vtk.vtkRenderer();win=vtk.vtkRenderWindow()
win.SetOffScreenRendering(1);win.SetSize(W,H);win.SetMultiSamples(2);win.AddRenderer(ren)
ren.SetBackground(.89,.92,.93);ren.SetBackground2(.98,.985,.99);ren.GradientBackgroundOn()
pieces=[]
def actor(source,col):
 m=vtk.vtkPolyDataMapper();m.SetInputConnection(source.GetOutputPort());m.ScalarVisibilityOff()
 obj=vtk.vtkActor();obj.SetMapper(m);pr=obj.GetProperty()
 pr.SetColor(*[int(col[k:k+2],16)/255 for k in (0,2,4)]);pr.SetAmbient(.26);pr.SetDiffuse(.82);pr.SetSpecular(.18);pr.SetSpecularPower(27);pr.SetInterpolationToPhong()
 ren.AddActor(obj);return obj
for file in sorted(Path('meshes').glob('*.stl')):
 tag,col=file.stem.rsplit('_',1)
 i=int(tag[1]) if tag[0]=='L' else {'jaw_A':7,'jaw_B':8,'station':9}[tag]
 source=vtk.vtkSTLReader();source.SetFileName(str(file))
 normal=vtk.vtkPolyDataNormals();normal.SetInputConnection(source.GetOutputPort());normal.SetFeatureAngle(41);normal.ConsistencyOn()
 pieces.append((i,actor(normal,col)))
block=vtk.vtkCubeSource();block.SetXLength(30);block.SetYLength(40);block.SetZLength(24)
pieces.append((10,actor(block,'D44232')))
def line(width,n,col):
 p=vtk.vtkPoints();p.SetNumberOfPoints(n);cell=vtk.vtkCellArray();cell.InsertNextCell(n)
 for i in range(n):cell.InsertCellPoint(i)
 pd=vtk.vtkPolyData();pd.SetPoints(p);pd.SetLines(cell)
 tube=vtk.vtkTubeFilter();tube.SetInputData(pd);tube.SetRadius(width);tube.SetNumberOfSides(12);tube.CappingOn()
 return p,actor(tube,col)
wires=[line(r,len(a),'E78223' if k<9 else '318DA1')[0] for k,(a,r) in enumerate(zip(paths(pose(0)),radii))]
for i in range(-10,11):
 for h in range(2):
  src=vtk.vtkLineSource();a=[i*60,-175.3,-600];b=[i*60,-175.3,600];src.SetPoint1(*(a[::-1] if h else a));src.SetPoint2(*(b[::-1] if h else b));ob=actor(src,'A6B9BF');ob.GetProperty().SetOpacity(.38)
for q in (m.start,m.end):
 points,ringobj=line(1.5,65,'288E8E')
 for j in range(65):points.SetPoint(j,q[0]+32*cos(j*pi/32),-174.95,q[2]+32*sin(j*pi/32))
 points.Modified()
ren.SetViewport(0,0,.69,1)
cam=ren.GetActiveCamera();cam.SetPosition(550,459,1250);cam.SetFocalPoint(93,97,-54);cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();cam.SetParallelScale(451);cam.SetClippingRange(5,3000)
detail=vtk.vtkRenderer();win.AddRenderer(detail);detail.SetViewport(.69,.52,1,1)
detail.SetBackground(.83,.88,.91)
for ob in ren.GetActors():detail.AddActor(ob)
lens=detail.GetActiveCamera();lens.ParallelProjectionOn();lens.SetParallelScale(109);lens.SetViewUp(0,1,0);lens.SetClippingRange(5,2500)
screen=vtk.vtkWindowToImageFilter();screen.SetInput(win);screen.SetInputBufferTypeToRGB();screen.ReadFrontBufferOff();screen.ShouldRerenderOff()
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
title,body,small,num=font(31,1),font(20,1),font(16),font(23)
def mat4(t):
 u=vtk.vtkMatrix4x4();u.DeepCopy(t.flatten());return u
def draw(k):
 t=k/24;ts=pose(t);q,g=m.state(t)
 for i,o in pieces:o.SetUserMatrix(mat4(ts[i]))
 for wire,v in zip(wires,paths(ts)):
  for j,p in enumerate(v):wire.SetPoint(j,*p)
  wire.Modified()
 tcp=(ts[6]@[498.2,0,0,1])[:3]
 aim=tcp+np.array([0,22,0])
 lens.SetPosition(*(aim+[590,85,268]));lens.SetFocalPoint(*aim)
 win.Render();screen.Modified();screen.Update()
 buf=vtk_to_numpy(screen.GetOutput().GetPointData().GetScalars()).reshape(H,W,3)[::-1]
 im=Image.fromarray(buf);a=ImageDraw.Draw(im);dark='#143544';blue='#1C6F7E';muted='#AFD0D1'
 a.text((30,22),'六轴机械臂',font=title,fill=dark)
 a.text((31,70),'R03   /   离线抓放仿真',font=body,fill=blue)
 a.rectangle((883,346,1279,720),fill=dark)
 a.rounded_rectangle((896,12,1020,44),radius=6,fill=dark);a.text((906,17),'夹爪跟随视图',font=small,fill='white')
 a.text((907,366),next(s for t1,s in [(2,'定位与接近'),(4,'下降'),(5,'闭合夹爪'),(7,'提起'),(9,'转移'),(11,'放置'),(12,'松开夹爪'),(14,'撤离'),(17,'返回初始姿态')] if t<t1),font=body,fill='white')
 a.text((1252,365),f'{t:05.2f} s',font=num,fill='#FFBA6A',anchor='ra')
 for j in range(6):
  x=909+174*(j%2);y=417+39*(j//2)
  a.text((x,y),f'J{j+1}',font=small,fill=muted);a.text((x+47,y-5),f'{q[j]:+.1f}°',font=num,fill='white')
 a.line((907,538,1251,538),fill='#4A6A78')
 a.text((907,552),'指间距',font=small,fill=muted);a.text((1251,548),f'{g:.1f} mm',font=num,fill='#FFBC70',anchor='ra')
 a.text((907,589),'工具点  XYZ   /   基座坐标 mm',font=small,fill=muted)
 a.text((907,618),'     '.join(f'{d:.1f}' for d in (tcp[0],-tcp[2],tcp[1]+175)),font=num,fill='white')
 a.text((907,669),'运动学附着模型   ·   未模拟摩擦夹持',font=small,fill=muted)
 a.rectangle((0,671,883,720),fill='#F4F8FA')
 a.text((29,684),'橙色   关节与工具线束       蓝色   相机线缆',font=small,fill=dark)
 a.line((452,695,849,695),fill='#BFCED5',width=5);a.line((452,695,452+397*t/16,695),fill=blue,width=5)
 return im
if 'render' in sys.argv:
 video=ff.write_frames('Arm_R03.mp4',(W,H),fps=24,codec='libx264',quality=8,output_params=['-movflags','+faststart','-threads','4']);video.send(None)
 for k in range(384):video.send(draw(k).tobytes())
 video.close()
else:
 for k in [0,120,192]:draw(k).save(f'frame{k}.png')

