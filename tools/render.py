# Draws the poster-style street tiles from OpenStreetMap data, and packs the watercolor tiles.
import os,sys,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mvt
from dl import rng,W,SO,E,N
from PIL import Image,ImageDraw,ImageFilter
OUT=sys.argv[1]
MAJ={'motorway','trunk','primary','secondary','tertiary','minor','rail'}
roads=[];water=[];rivers=[];green=[]
for t in rng(12):
    b=mvt.tile(*t);_,tx,ty=t
    f=lambda g:[[((x+tx),(y+ty)) for x,y in r] for r in g]
    for p,gt,g in mvt.layer(b,'transportation'):
        if p.get('class') in MAJ and gt==2: roads.append((p['class'],p.get('ramp'),f(g)))
    for p,gt,g in mvt.layer(b,'water'): water.append((f(g)))
    for p,gt,g in mvt.layer(b,'waterway'):
        if p.get('class')=='river':rivers.append(f(g))
    for p,gt,g in mvt.layer(b,'landcover'):
        if p.get('class')=='wood':green.append(f(g))
print(len(roads),len(water),len(rivers),len(green))
PAPER=(247,247,245);INK=(30,32,34);WATER=(205,225,234)
def area(r): return sum(r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1] for i in range(len(r)-1))/2
def mosaic(z,px):
    """whole region at tile zoom z, px pixels per tile, drawn at 2x"""
    T=rng(z);x0=min(t[1] for t in T);x1=max(t[1] for t in T)+1;y0=min(t[2] for t in T);y1=max(t[2] for t in T)+1
    k=2**(z-12);S=px*2;im=Image.new('RGB',((x1-x0)*S,(y1-y0)*S),PAPER);d=ImageDraw.Draw(im)
    P=lambda r:[((x*k-x0)*S,(y*k-y0)*S) for x,y in r]
    for g in water:
        for r in g:
            if len(r)>2: d.polygon(P(r),fill=WATER if area(r)>0 else PAPER)
    u=2*px/256  # one css pixel
    for g in rivers:
        for r in g:d.line(P(r),fill=WATER,width=round(1.6*u),joint='curve')
    wd={9:(.28,.35,.5,.8,1.7),10:(.35,.45,.7,1.05,2.2),11:(.5,.65,.95,1.4,3)}[z]
    for cls,w,c in(('minor',wd[0],(120,123,126)),('tertiary',wd[1],(95,98,101)),('rail',wd[1],(150,152,155)),('secondary',wd[2],(60,63,66)),('primary',wd[3],INK),('trunk',wd[4],INK),('motorway',wd[4],INK)):
        for k2,ramp,g in roads:
            if k2==cls:
                for r in g:d.line(P(r),fill=c,width=max(1,round((w*.4 if ramp and cls!='minor' else w)*u)),joint='curve')
    im=im.resize((im.width//2,im.height//2),Image.LANCZOS)
    return im,x0,y0,x1,y1
def feather(im,z,x0,y0,x1,y1,px):
    ax,ay=mvt.at(W,N,z);bx,by=mvt.at(E,SO,z);m=Image.new('L',(im.width//4,im.height//4),0)
    e=.12*2**(z-9)
    box=[(ax-x0+e)*px/4,(ay-y0+e)*px/4,(bx-x0-e)*px/4,(by-y0-e)*px/4]
    ImageDraw.Draw(m).rounded_rectangle(box,radius=e*px/4,fill=255)
    m=m.filter(ImageFilter.GaussianBlur(e*px/4*.4)).resize(im.size,Image.BICUBIC)
    return Image.composite(im,Image.new('RGB',im.size,PAPER),m)
def cut(im,name,z,x0,y0,px,q):
    for i in range(im.width//px):
        for j in range(im.height//px):
            p=f'{OUT}/{name}/{z}/{x0+i}';os.makedirs(p,exist_ok=True)
            im.crop((i*px,j*px,(i+1)*px,(j+1)*px)).save(f'{p}/{y0+j}.webp',quality=q,method=6)
for z in(9,10,11):
    im,x0,y0,x1,y1=mosaic(z,512);im=feather(im,z,x0,y0,x1,y1,512);cut(im,'ink',z,x0,y0,512,62)
    if z==10: im.save('ink10.png')
for z in(9,10,11,12):
    T=rng(z);x0=min(t[1] for t in T);x1=max(t[1] for t in T)+1;y0=min(t[2] for t in T);y1=max(t[2] for t in T)+1
    im=Image.new('RGB',((x1-x0)*256,(y1-y0)*256))
    for _,x,y in T: im.paste(Image.open(f'wc/{z}_{x}_{y}.jpg').convert('RGB'),((x-x0)*256,(y-y0)*256))
    im=feather(im,z,x0,y0,x1,y1,256);cut(im,'wash',z,x0,y0,256,70)
    if z==10: im.save('wash10.png')
    if z==10: print('z10',x0,y0,x1,y1)
