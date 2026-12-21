from rigid import *
import shutil
cad=Path('CAD');export=Path('Exchange')
for f in ['Metal','Print','Tool','Samples','Interface']:(cad/f).mkdir(exist_ok=True,parents=True)
export.mkdir(exist_ok=True)
def row(i,n,c,g,a):
 return [i,n,c,g,*a[:3,:3].T.flatten(),*a[:3,3]*.001,1,0,0,0]
def table(path,rows):
 with open(path,'w',newline='',encoding='utf8') as f:csv.writer(f).writerows(rows)
sets=[[] for _ in range(7)]
written=set()
base=allitems(79)
def part(n,o):
 if n in written:return
 assert o.isValid() and len(o.Solids())==1,n
 written.add(n);o.exportStep(str(export/('V6_'+n+'.step')))
 if n.startswith(('S2_0','A01','A03','Retainer','Spacer','B9_Adapter','Washer4')):
  shutil.copyfile(export/('V6_'+n+'.step'),cad/'Metal'/(n+'.step'))
 if n in ['B9_P00','B9_P04','B9_Jaw62','B9_Nail','B9_RackR','B9_GripPad','P03_Bridge']:
  o.exportStep(str(cad/'Print'/(n+'.step')))
  if n in ['B9_Jaw62','B9_RackR']:o=o.rotate((0,0,0),(0,1,0),-90)
  stl(o,cad/'Print'/(n+'.stl'))
for i,n,v,a,c in base:
 if n.startswith('CM2'):continue
 part(n,v)
 if i<6:sets[i].append(row(i,'V6_'+n,c,'fixed',a))
for i in range(6):
 name='SDR_'+['60-39','60-39','45-36','45-10','45-10','45-10'][i]
 for idx,suffix in [(i,'_Case'),(i+1,'_Out')]:
  sets[idx].append(row(idx,name+suffix,'263949','fixed',instances[i][3]))
for i in range(6):table('L%d.csv'%i,sets[i])
table('links.csv',[row(i,'R6_L'+str(i),'263949','frame',a) for i,a in enumerate(fk(home))])
for gap in [79,24]:
 wrist=cq.Assembly(name='Tool_'+str(gap));rr=sets[6].copy()
 for k,(n,v,c,a,g) in enumerate(pieces(gap)):
  rr.append(row(6,'V6_'+n,c,g,a));addmodel(wrist,k,n,move(v,a),c)
 table('L6_%d.csv'%gap,rr)
 print('placed',gap,len(rr),flush=True)
 wrist.save(str(cad/'Tool'/('RB9_'+str(gap)+'.step')))
arm=cq.Assembly(name='Six_axis_RB9');ts=fk(home)
for k,(i,n,v,a,c) in enumerate(base):addmodel(arm,k,n,move(v,ts[i]@a),c)
arm.save(str(cad/'Arm_RB9.step'))
table('BOM_CAD.csv',[['part','quantity','link']]+[[n,num,i] for (i,n),num in Counter((i,n) for i,n,v,a,c in base).items()])
print(len(base),len(written))
