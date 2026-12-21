"""PrusaSlicer CLI validation. Scratch output only, never send to hardware."""
from pathlib import Path
import subprocess,sys,csv,re,tempfile
import trimesh as tm
exe=Path(sys.argv[1]).resolve()
version=subprocess.check_output([exe,'--help'],encoding='utf8',errors='replace').splitlines()[0]
rows=[]
with tempfile.TemporaryDirectory() as td:
 for p in sorted(Path('CAD').rglob('*.stl')):
  m=tm.load_mesh(p)
  assert m.is_volume and max(m.extents[:2])<206
  g=Path(td)/'trial.gcode'
  if g.exists():g.unlink()
  supports=p.stem in ('S2_00_BearingBase','S2_01_Turntable','S2_03_Forearm','S2_04_RollFork','S2_05_PitchFork','B9_P04','B9_P00','B9_Jaw62')
  args=[exe,'--datadir',td,'--export-gcode','--no-binary-gcode','--threads','4','--bed-shape','0x0,220x0,220x220,0x220','--center','110,110','--nozzle-diameter','0.4','--filament-diameter','1.75','--layer-height','0.16','--first-layer-height','0.20','--perimeters','4','--fill-density','20%','--skirts','0','--output',g]
  brim=4 if p.stem in ('B9_Nail','B9_RackR','Spacer_J2','B9_Jaw62') else 0
  args+=['--brim-width',str(brim)]
  if supports:args+=['--support-material','--support-material-threshold','45']
  result=subprocess.run([*args,p],capture_output=True,text=True,errors='replace')
  if result.returncode:raise RuntimeError(result.stdout+result.stderr)
  text=g.read_text(encoding='utf8',errors='replace')
  warnings=[l for l in (result.stdout+result.stderr).splitlines() if re.search('warning|repaired|error|empty layer|floating',l,re.I)]
  height=float(re.findall(r'^;Z:([0-9.]+)',text,re.M)[-1])
  layers=text.split(';LAYER_CHANGE')[1:]
  filament=float(re.search(r'; filament used \[mm\] = ([0-9.]+)',text)[1])
  empty=sum(not re.search(r'^G1 .*?[XY].*? E[0-9]',v,re.M) for v in layers)
  assert layers and filament>0 and abs(height-m.extents[2])<.18 and empty==0,(p,height,empty)
  print(p,len(layers),height,warnings,flush=True)
  rows.append([p.as_posix(),version.split()[0],supports,brim,len(layers),height,filament,empty,' / '.join(warnings)])
assert len(rows)==32
with open('Analysis/slicing.csv','w',newline='',encoding='utf8') as f:
 w=csv.writer(f);w.writerow('file engine auto_support brim_mm layers top_mm filament_mm empty_layers notifications'.split());w.writerows(rows)
