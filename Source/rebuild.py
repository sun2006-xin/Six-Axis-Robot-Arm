"""Standalone reconstruction in a new directory. No CAD server or hardware I/O."""
import argparse, csv, os, shutil, subprocess, sys
from pathlib import Path
def main():
    p=argparse.ArgumentParser()
    p.add_argument('destination',type=Path)
    p.add_argument('--simulation',action='store_true',help='also run full contact, motion and clearance scans')
    p.add_argument('--video',action='store_true',help='include simulation and VTK rendering')
    args=p.parse_args()
    src=Path(__file__).resolve().parent
    dest=args.destination.resolve()
    if src==dest or src in dest.parents:
        p.error('Destination must be outside Source')
    dest.mkdir(parents=True,exist_ok=False)
    shutil.copytree(src,dest/'Source',ignore=shutil.ignore_patterns('__pycache__'))
    (dest/'Analysis').mkdir()
    jobs='read9 fit9 fixcad build gearfit interface gauges routes9 views draw flats inspectplates printprep holemap fits access wiring verify review optimize sensitivity'.split()
    if args.simulation or args.video:
        jobs+='physics loads contactcheck wrist stopcheck space guard'.split()
    if args.video:
        jobs.append('render')
    for job in jobs:
        print(job,flush=True)
        with (dest/(job+'.log')).open('w',encoding='utf-8') as log:
            subprocess.run([sys.executable,'-u','Source/'+job+'.py']+(['sweep'] if job=='physics' else []),
                           env=dict(os.environ,PYTHONUTF8='1'),cwd=dest,stdout=log,stderr=subprocess.STDOUT,check=True)
    shutil.copyfile(dest/'BOM_CAD.csv',dest/'Analysis/components.csv')
    with (dest/'Analysis/models.csv').open() as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=60 or any(r['valid']!='True' for r in rows):
        raise RuntimeError('Check Analysis/models.csv')
    print('Rebuilt',len(rows),'models in',dest)
if __name__=='__main__':
    main()
