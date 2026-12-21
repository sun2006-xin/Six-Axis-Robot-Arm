"""Transfer drawing strokes and text at sheet scale to a local DXF import directory."""
from pathlib import Path
import sys,math
import ezdxf,pymupdf as pdf
dest=Path(sys.argv[2]);dest.mkdir(parents=True,exist_ok=True)
book=pdf.open(sys.argv[1])
for num,page in enumerate(book,1):
    doc=ezdxf.new('R2010');doc.units=4
    doc.styles.add('CN',font='msyh.ttc')
    ms=doc.modelspace();doc.layers.get('0').dxf.color=7
    for label,color in [('AXES',4),('DASH',8),('NOTES',7),('OBJECTS',7)]:doc.layers.add(label,color=color)
    W,H=page.rect.width,page.rect.height
    k=min(414/W,291/H)
    def pos(p):return (210+k*(p[0]-W/2),148.5-k*(p[1]-H/2))
    ms.add_lwpolyline([(2,2),(418,2),(418,295),(2,295)],close=True)
    rect=None
    for s in page.get_drawings(extended=True):
        if s['type']=='clip':
            if s['level']==0:rect=s['scissor']
            continue
        if s['level']==0:rect=None
        color=s['color']
        if not color and not (len(s['items'])==4 and s['items'][0][0]=='c' or num==69):continue
        color=color or (.15,.3,.4)
        lay='DASH' if s['dashes'] and s['dashes'].replace(' ','')!='[]0' else 'AXES' if color[0]<.04 else 'OBJECTS'
        pts=[]
        def flush():
            if len(pts)>1:ms.add_lwpolyline(pts,dxfattribs={'layer':lay})
            pts.clear()
        for obj in s['items']:
            if obj[0]=='re':
                r=obj[1];v=[r.tl,r.tr,r.br,r.bl,r.tl]
            elif obj[0]=='l':v=obj[1:]
            elif obj[0]=='c':
                a,b,c,d=obj[1:];v=[a*(1-f)**3+b*(3*f*(1-f)**2)+c*(3*f*f*(1-f))+d*f**3 for f in (i/12 for i in range(13))]
            else:continue
            if pts and math.dist(pts[-1],pos(v[0]))>.001:flush()
            if rect and len(v)==2:
                p0,p1=v
                r0,r1=0.,1.
                for axis in (0,1):
                    a,b=p0[axis],p1[axis]
                    l,h=rect[axis],rect[axis+2]
                    if abs(b-a)<1e-7:
                        if not l<=a<=h:r1=-1
                    else:
                        lo,hi=sorted([(l-a)/(b-a),(h-a)/(b-a)])
                        r0=max(lo,r0);r1=min(hi,r1)
                if r1<=r0:flush();continue
                v=[p0+(p1-p0)*t for t in (r0,r1)]
                if pts and math.dist(pts[-1],pos(v[0]))>.001:flush()
            for p in v:
                q=pos(p)
                if not pts or math.dist(pts[-1],q)>.001:pts.append(q)
        flush()
    for block in page.get_text('dict')['blocks']:
        for line in block.get('lines',[]):
            dx,dy=line['dir']
            for s in line['spans']:
                txt=s['text'].strip()
                if not txt:continue
                pt=pos(s['origin'])
                obj=ms.add_text(txt,height=s['size']*k*.68,dxfattribs={'style':'CN','insert':pt,'rotation':math.degrees(math.atan2(-dy,dx)),'layer':'NOTES'})
                obj.dxf.align_point=pt
    doc.layers.get('DASH').dxf.color=8
    doc.saveas(dest/('SA6-%02d.dxf'%num))
    print(num,len(ms),flush=True)
