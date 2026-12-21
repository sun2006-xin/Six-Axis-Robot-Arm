from rigid import *
def test():
 basic=allitems(38)
 rows=[]
 for i,(az,r,lo,hi,rad,h,d) in enumerate(spec,1):
  fixed=['Retainer_outer','S2_M3X10_G5','Limit_M3x3','Limit_M2p5x4','Limit_M2p5x4','Limit_M2p5x4'][i-1]
  stop=next(move(v,a) for l,n,v,a,c in basic if l==i-1 and n==fixed)
  rotor=next(move(v,a) for l,n,v,a,c in basic if l==i and n.startswith('S2_0'))
  tr=A[i]
  for angle in [lo-2,lo,(lo+hi)/2,hi,hi+2]:
   pair=move(rotor,tf(tr[:3,3],tr[:3,2],math.radians(angle)))
   vol=pair.intersect(stop).Volume();dist=pair.distance(stop)
   rows.append([i,angle,dist,vol]);print(i,angle,round(dist,3),round(vol,3),flush=True)
 with open('Analysis/stop.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(['joint','angle','min_mm','overlap_mm3']);w.writerows(rows)
if __name__=='__main__':
 assert all(v.isValid() for i,n,v,a,c in allitems(38))
 test()
 screen()
