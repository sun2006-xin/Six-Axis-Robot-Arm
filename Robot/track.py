"""Skydive R02 • Offline kinematic example. No hardware transport.
Run with Python 3.11 and numpy. Positions in m, angles in radians.
The simulated camera is an ideal pinhole. A target disk is synthetic.
"""
import math, csv
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np

root = Path(__file__).resolve().parent
model = ET.parse(root/'Skydive_R02.urdf').getroot()
chain = model.findall("joint")
def vec(element, key="xyz"):
    return np.fromstring(element.attrib[key],sep=' ')
lo,hi = np.array([[float(j.find("limit").attrib[k]) for k in ("lower","upper")] for j in chain[:6]]).T
def skew(v):
    x,y,z=v
    return np.array([[0,-z,y],[z,0,-x],[-y,x,0.]])
def fk(q):
    p=np.zeros(3); R=np.eye(3); origins=[]; axes=[]
    for k,j in enumerate(chain):
        p+=R@vec(j.find('origin'))
        if j.attrib['type']=='fixed':continue
        a=vec(j.find('axis')); origins.append(p.copy()); axes.append(R@a)
        K=skew(a)
        R=R@(np.eye(3)+np.sin(q[k])*K+(1-np.cos(q[k]))*(K@K))
    jac=np.vstack((np.cross(axes,p-np.asarray(origins)).T,np.asarray(axes).T))
    return p,R,jac

def observe(mark):
    # Synthetic overhead RGB-D camera at [0.30,0,0.90] m, image right +X, image down -Y
    depth=0.90-mark[2]
    u=320+600*(mark[0]-.30)/depth
    v=240-600*mark[1]/depth
    y,x=np.ogrid[:480,:640]
    mask=(x-u)**2+(y-v)**2<9**2
    rgb=np.zeros((480,640,3),np.uint8);rgb[mask]=[245,47,28]
    depth_map=np.zeros((480,640));depth_map[mask]=depth
    rows,cols=np.nonzero((rgb[:,:,0]>210)&(rgb[:,:,1]<80)&(depth_map>0))
    if len(rows)<60:raise RuntimeError("target missing")
    d=np.median(depth_map[rows,cols])
    return np.array([.30+(cols.mean()-320)*d/600,(240-rows.mean())*d/600,.9-d])

def follow(q,goal,rotation):
    # Damped least squares with per-iteration bounds. This loop only updates a virtual joint vector.
    for _ in range(15):
        p,R,J=fk(q)
        w=sum(np.cross(a,b) for a,b in zip(R.T,rotation.T))/2
        e=np.r_[goal-p,.12*w]
        if np.linalg.norm(e)<.00005:break
        J[3:]*=.12
        dq=J.T@np.linalg.solve(J@J.T+np.eye(6)*.00002,e)
        q=np.clip(q+np.clip(dq,-.01,.01),lo,hi)
    return q
if __name__=='__main__':
    q=np.loadtxt(root/'home_rad.csv',delimiter=',',skiprows=1)
    p0,R0,_=fk(q);rows=[]
    for k,t in enumerate(np.linspace(0,2*math.pi,121)):
        mark=p0+.001*np.array([12*np.sin(t),14*np.sin(2*t),7*(1-np.cos(t))])
        sensed=observe(mark)
        R=R0@(np.eye(3)+np.sin(.21*np.sin(t))*skew([1,0,0])+(1-np.cos(.21*np.sin(t)))*skew([1,0,0])@skew([1,0,0]))
        q=follow(q,sensed,R);p,rot,_=fk(q)
        rows.append([k,*mark,*p,*q,1000*np.linalg.norm(p-mark),np.rad2deg(np.arccos(np.clip((np.trace(R.T@rot)-1)/2,-1,1)))])
    with open(root/'tracking.csv','w',newline='') as f:
        out=csv.writer(f);out.writerow("frame targetX targetY targetZ tcpX tcpY tcpZ q1 q2 q3 q4 q5 q6 error_mm error_deg".split());out.writerows(rows)
    print("max residuals (mm, deg)",np.max(rows,axis=0)[-2:])
    print("joint spans deg",np.degrees(np.ptp(np.asarray(rows)[:,7:13],axis=0)))
    path=root.parent/'Simulation'/'path.csv'
    if path.exists():
        residual=[]
        for r in list(csv.reader(open(path)))[1:]:
            a=np.deg2rad(np.array(r[1:7],float));x,y,z=np.array(r[7:10],float)
            pos=fk(a)[0]
            residual.append(np.linalg.norm(pos*1000-[x,-z,y+175]))
        print("CAD to URDF max position delta (mm)",max(residual))

