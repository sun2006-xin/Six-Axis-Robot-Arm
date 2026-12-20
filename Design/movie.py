import cadquery as cq, numpy as np, csv,sys, itertools,math
from pathlib import Path
D=Path(sys.argv[1]);S=D/'Simulation'
items=list(csv.reader(open("items.csv")))
axes=np.load('axes.npy')
def move(s,a):return s.moved(cq.Plane(tuple(a[:3,3]),tuple(a[:3,0]),tuple(a[:3,2])).location)
def load(n):return cq.Shape.importBrep(n+'.brep')
parts=[]
for k,(i,n,col,role,*data) in enumerate(items):
 i=int(i);a=np.eye(4);a[:3]=np.array(data[:12],float).reshape(3,4)
 if role=='actuator':s=load('M'+str(i+1))
 else:s=move(load(n),a)
 parts.append((i,n+'_'+str(k),role,s))
def tf(p,z,q):
 x,y,w=z;h=np.array([[0,-w,y],[w,0,-x],[-y,x,0]])
 r=np.eye(3)+math.sin(q)*h+(1-math.cos(q))*(h@h)
 a=np.eye(4);a[:3,:3]=r;a[:3,3]=p-r@p;return a
def fk(q):
 tr=[np.eye(4)]
 for a,v in zip(axes,q):tr.append(tr[-1]@tf(a[:3,3],a[:3,2],math.radians(v)))
 return tr
home=[0,72,88,0,-31,0]
keys=np.array([home,[28,51,76,24,-37,45],[-22,74,107,-32,-39,-60],[-12,87,80,18,7,35],home],float)
def trajectory(t):
 k=min(3,int(t/4));x=t/4-k
 return keys[k]+(keys[k+1]-keys[k])*(x**3*(10-15*x+6*x*x))
nodes=[(0,0,-164,-46),(0,0,-164,-90),(0,0,-95,-90),(1,0,-65,-65),(1,0,0,-57),(2,0,57,-58),(2,0,58,44),(2,43,15,45),(2,117,15,45),(2,160,0,49),(3,160,46,50),(3,192,41,15),(3,244,39,15),(3,266,41,12),(4,294,44,6),(4,320,46,-7),(4,320,39,-45),(5,320,0,-51),(5,343,0,-48),(5,374,18,-36),(5,385,22,-29)]
def route(ts,steps=3):
 p=np.array([(ts[j]@[x,y,z,1])[:3] for j,x,y,z in nodes])
 for _ in range(steps):
  p=np.vstack([p[0],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],axis=1).reshape(-1,3),p[-1]])
 return p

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
for file in sorted((D/'Robot'/'meshes').glob('L*.stl')):
 i=int(file.name[1]);source=vtk.vtkSTLReader();source.SetFileName(str(file))
 normal=vtk.vtkPolyDataNormals();normal.SetInputConnection(source.GetOutputPort());normal.SetFeatureAngle(41);normal.ConsistencyOn()
 pieces.append((i,actor(normal,file.stem[3:])))
def line(width,n,col):
 p=vtk.vtkPoints();p.SetNumberOfPoints(n);cell=vtk.vtkCellArray();cell.InsertNextCell(n)
 for i in range(n):cell.InsertCellPoint(i)
 pd=vtk.vtkPolyData();pd.SetPoints(p);pd.SetLines(cell)
 tube=vtk.vtkTubeFilter();tube.SetInputData(pd);tube.SetRadius(width);tube.SetNumberOfSides(12);tube.CappingOn()
 return p,actor(tube,col)
wire,_=line(3,len(route(fk(home))),'FF8233')
for i in range(-5,6):
 for h in range(2):
  src=vtk.vtkLineSource();a=[i*80,-175.3,-400];b=[i*80,-175.3,400];src.SetPoint1(*(a[::-1] if h else a));src.SetPoint2(*(b[::-1] if h else b));ob=actor(src,'A6B9BF');ob.GetProperty().SetOpacity(.42)
cam=ren.GetActiveCamera();cam.SetPosition(550,235,1090);cam.SetFocalPoint(204,14,0);cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();cam.SetParallelScale(253)
ren.ResetCameraClippingRange();cam.SetClippingRange(5,2800)
screen=vtk.vtkWindowToImageFilter();screen.SetInput(win);screen.SetInputBufferTypeToRGB();screen.ReadFrontBufferOff();screen.ShouldRerenderOff()
def font(n,b=False):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
title,body,small,num=font(32,1),font(20,1),font(15),font(22)
def draw(t):
 q=trajectory(t);ts=fk(q)
 for i,o in pieces:o.SetUserMatrix(mat4(ts[i]))
 for j,p in enumerate(route(ts)):wire.SetPoint(j,*p)
 wire.Modified();win.Render();screen.Modified();screen.Update()
 buf=vtk_to_numpy(screen.GetOutput().GetPointData().GetScalars()).reshape(H,W,3)[::-1]
 im=Image.fromarray(buf);a=ImageDraw.Draw(im);dark='#17313D';blue='#236278'
 a.rectangle((976,0,W,H),fill=dark)
 a.text((45,28),'SKYDIVE    /    R02',font=title,fill=dark);a.text((46,78),'六轴机械臂    ·    运动学仿真',font=body,fill=blue)
 a.text((1006,35),'关节角度',font=body,fill='white');a.text((1247,40),f'{t:05.2f} s',font=small,fill='#A9CBD2',anchor='ra')
 for i,b in enumerate(q):
  y=104+i*76
  a.text((1006,y),'J'+str(i+1)+'   '+['底座','肩部','肘部','前臂','腕部','工具'][i],font=small,fill='#D6E8EC')
  a.text((1248,y-4),f'{b:+.1f}°',font=num,fill='white',anchor='ra')
  a.line((1006,y+37,1248,y+37),fill='#44616E',width=3)
  dx=int(np.clip(b,-125,125)*.93);a.line((1127,y+37,1127+dx,y+37),fill='#FDAB64',width=4)
  a.ellipse((1123+dx,y+33,1131+dx,y+41),fill='#FFAC66')
 tcp=(ts[6]@[477.2,0,0,1])[:3]
 a.text((1006,574),'虚拟工具点   /   mm',font=body,fill='white')
 for j,x in enumerate(tcp):a.text((1006+85*j,620),'XYZ'[j]+f' {x:.0f}',font=small,fill='#A9CBD2')
 a.rectangle((0,662,975,719),fill='#F6F9FA');a.text((42,680),'橙色曲线为线束路径示意    ·    未接入实物',font=small,fill=dark)
 a.line((530,691,926,691),fill='#C9D6DB',width=4);a.line((530,691,530+396*t/16,691),fill=blue,width=4)
 return im
def mat4(t):
 m=vtk.vtkMatrix4x4();m.DeepCopy(t.flatten());return m
if len(sys.argv)<3:
 for k in (0,4,8,12):draw(k).save('anim%d.png'%k)
else:
 video=ff.write_frames(str(S/'Skydive_R02.mp4'),(W,H),fps=24,codec='libx264',quality=8,output_params=['-movflags','+faststart','-threads','4']);video.send(None)
 for k in range(384):
  video.send(draw(k/24).tobytes())
  if k%48==0:print(k,flush=True)
 video.close()

