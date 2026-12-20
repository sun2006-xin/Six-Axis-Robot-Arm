from cell import *
cache()
# First contact of the two stationary stops with moving lug, by solid intersections.
def limit(sign):
 a,b=0,55
 lug=load('tmp_S01_Lug')
 stop=load('tmp_S02_Stop_'+str(int(sign>0)))
 for _ in range(16):
  theta=(a+b)/2
  if lug.rotate((0,0,0),(0,1,0),sign*theta).intersect(stop).Volume()>1e-6:b=theta
  else:a=theta
 return sign*b
print('stops',limit(-1),limit(1))
# Non-powered vertical-axis loss-of-holding study. Constant torque and lumped inertia.
base=json.loads(Path('power.json').read_text())
records=[]
for i,I in [(2,.12),(3,.045),(5,.004)]:
 tau=abs(base['flat_Nm'][i-1])
 for ms in [10,30,60,100]:
  for ratio in [1.,1.5,2.,3.]:
   lag=ms*.001;v=tau*lag/I;drop=.5*v*lag
   delta=v*v*I/(2*tau*(ratio-1)) if ratio>1 else float('inf')
   records.append([i,I,tau,ms,ratio*tau,np.degrees(drop),np.degrees(drop+delta)])
with open('braking.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('axis I_kgm2 holding_Nm delay_ms brake_Nm free_deg total_deg'.split());w.writerows(records)
print([r for r in records if r[3]==30 and abs(r[4]-2*r[2])<1e-6])
# Enumerate the simultaneous drive-power and regeneration hypotheses separately for each rail.
with open('supply.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('V axes speed_rad_s sum_output_W assumed_efficiency aux_W concurrence reserve_factor input_W input_A'.split())
 for v,c,aux in [(48,[24,24],10),(24,[8,2.5,2.5,2.5],42)]:
  for speed in [.5,1.,2.]:
   p=sum(c)*speed
   for fraction in [.5,1.]:
    watts=(p*fraction/.65+aux)*1.3
    w.writerow([v,len(c),speed,p,.65,aux,fraction,1.3,watts,watts/v])
# All added rigid components versus adjacent surfaces in the same group.
rows=[]
for a,(i,n,c,s,r) in enumerate(objects()):
 for j,b,_,t,_ in objects()[:a]:
  if a<len(parts) or i!=j:continue
  aa,bb=s.BoundingBox(),t.BoundingBox()
  if any(getattr(aa,k+'max')-getattr(bb,k+'min')<.00001 or getattr(bb,k+'max')-getattr(aa,k+'min')<.00001 for k in 'xyz'):continue
  overlap=s.intersect(t).Volume()
  if overlap>.00001:rows.append([n,b,overlap])
print('within group',rows)
with open('fixed.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['part1','part2','mm3']);w.writerows(rows)

