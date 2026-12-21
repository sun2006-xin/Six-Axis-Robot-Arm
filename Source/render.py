from rigid import *
import vtk,imageio_ffmpeg as ff
from vtk.util.numpy_support import vtk_to_numpy
from PIL import Image,ImageDraw,ImageFont
from optimize import ik
Path('Media').mkdir(exist_ok=True)
W,H=1440,816
win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(W,H);win.SetMultiSamples(4)
def stage(port,pos,at,scale):
 ren=vtk.vtkRenderer();win.AddRenderer(ren);ren.SetViewport(*port)
 ren.SetBackground(.83,.89,.92);ren.SetBackground2(.99,1,1);ren.GradientBackgroundOn()
 cam=ren.GetActiveCamera();cam.SetPosition(*pos);cam.SetFocalPoint(*at);cam.SetViewUp(0,1,0);cam.ParallelProjectionOn();cam.SetParallelScale(scale);cam.SetClippingRange(1,2500)
 return ren
frame=vtk.vtkWindowToImageFilter();frame.SetInput(win);frame.SetInputBufferTypeToRGB();frame.ReadFrontBufferOff();frame.ShouldRerenderOff()
def font(n,b=0):return ImageFont.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),n)
def actor(ren,s,col):
 v,f=s.tessellate(.075,.18)
 src=vtk.vtkPolyData();pts=vtk.vtkPoints();tr=vtk.vtkCellArray()
 for p in v:pts.InsertNextPoint(*p.toTuple())
 for t in f:tr.InsertNextCell(3,t)
 src.SetPoints(pts);src.SetPolys(tr)
 normals=vtk.vtkPolyDataNormals();normals.SetInputData(src);normals.SetFeatureAngle(32);normals.ConsistencyOn()
 m=vtk.vtkPolyDataMapper();m.SetInputConnection(normals.GetOutputPort())
 ob=vtk.vtkActor();ob.SetMapper(m);pr=ob.GetProperty();pr.SetColor(*[int(col[i:i+2],16)/255 for i in [0,2,4]]);pr.SetAmbient(.27);pr.SetDiffuse(.79);pr.SetSpecular(.19);pr.SetSpecularPower(23)
 ren.AddActor(ob);return ob
def relocate(ob,m):
 a=vtk.vtkMatrix4x4();a.DeepCopy(m.flatten());ob.SetUserMatrix(a)
def snap():
 win.Render();frame.Modified();frame.Update()
 return Image.fromarray(vtk_to_numpy(frame.GetOutput().GetPointData().GetScalars()).reshape(H,W,3)[::-1])
def text(p,x,y,t,size,col,b=0,anchor='la'):p.text((x,y),t,font=font(size,b),fill=col,anchor=anchor)
navy='#0D2C3F';yellow='#FFB65A';teal='#56E4C8';cool='#B7D3DE'
def grab():
 sets=[]
 for j,tag in enumerate(['Lift','Slip']):
  ren=stage((j*.5,.16,.5+j*.5,.89),(580,66,480),(245,-66,0),161)
  data=np.genfromtxt('Analysis/'+tag+'.csv',delimiter=',',skip_header=1)
  geo=pieces(38)
  obs=[actor(ren,v,c) for n,v,c,a,g in geo]
  obj=actor(ren,C(12,64,-32*Z,Z),'ED8A23')
  actor(ren,B(-100,560,-195,-187,-400,400),'9EBAC7')
  for z in [89.61,-89.61]:actor(ren,ring(24,22,.2,np.array([246.2,-187,z]),Y),'147766')
  sets.append((data,obs,obj))
 v=ff.write_frames('Media/Contact.mp4',(W,H),fps=25,codec='libx264',quality=8,output_params=['-movflags','+faststart','-threads','4']);v.send(None)
 a,e,w=ik(170,150,262,-146,-74)
 for k in range(140):
  states=[]
  for data,obs,obj in sets:
   row=data[min(len(data)-1,8*k)]
   t,x,y,z,u,vv,h,g,F1,F2,*_=row
   yaw=math.degrees(math.atan2(y,x))
   lift=math.degrees(math.asin((z-187)/math.hypot(262,146))+math.atan2(146,262))
   ts=fk([yaw,a+lift,e,0,w,0])
   for ob,(_,_,_,pose,_) in zip(obs,pieces(g)):relocate(ob,ts[6]@pose)
   m=T(np.array([u,h-187,-vv]));m[:3,:3]=np.array([[1,0,0],[0,0,1],[0,-1,0]])@row[-9:].reshape(3,3)
   relocate(obj,m);states.append((h,F1,F2,g))
  im=snap();p=ImageDraw.Draw(im);p.rectangle((0,0,W,90),fill=navy);p.rectangle((0,685,W,H),fill=navy);p.line((719,90,719,798),fill='#73969F',width=2)
  text(p,30,21,'六轴机械臂   /   夹持对照试验',32,'white',1)
  text(p,1406,31,f'RB9    ·    MuJoCo    /    100 g    /    Ø24 × 64 mm     /     {t:04.2f} s',22,cool,0,'ra')
  for j,(h,f1,f2,g) in enumerate(states):
   x=j*720+32;color=teal if j==0 else yellow
   text(p,x,108,['A    接触摩擦系数  0.35','B    接触摩擦系数  0.06'][j],23,navy,1)
   text(p,x,700,'工件中心高度',18,cool)
   text(p,x,731,f'{h:.1f} mm',33,color,1)
   text(p,x+245,700,'两指法向力',18,cool)
   text(p,x+245,734,f'{f1:.1f} / {f2:.1f} N',28,'white',1)
   text(p,x+516,700,'开口',18,cool);text(p,x+516,734,f'{g:.1f} mm',26,'white')
  text(p,30,782,'自由刚体   ·   腕部轨迹给定   ·   接触面为等效摩擦片   ·   无实物标定',16,cool)
  if k==77:im.save('Media/Contact.png')
  v.send(im.tobytes())
 v.close()
if __name__=='__main__':grab()
