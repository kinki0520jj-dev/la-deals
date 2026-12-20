# Paints the gouache-style map (map/wash) from OpenStreetMap data: cream land, pink roads, green hills, blue sea.
# python paint.py ../map      needs opencv-python and Pillow
import os,sys,shutil,numpy as np,cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mvt
from dl import rng,WIDE
from PIL import Image
OUT=sys.argv[1];PX=512;cv2.setNumThreads(3)
LAND,SEA,HILL,SAND=(247,242,234),(70,129,180),(36,128,70),(246,222,172)
HWY,MAIN,SIDE=(245,170,184),(248,205,211),(243,226,221)
HI,MID,LO={'motorway','trunk'},{'primary'},{'secondary','tertiary'}
WD={9:(5.5,1.8,0),10:(8,2.8,1.2),11:(12,5,2.4)}   # road widths in tile pixels
C={}
for z in WD:
    T=rng(z,WIDE);x0=min(t[1] for t in T);y0=min(t[2] for t in T);w=(max(t[1] for t in T)+1-x0)*PX;h=(max(t[2] for t in T)+1-y0)*PX
    C[z]=dict(x0=x0,y0=y0,w=w,h=h,**{k:np.zeros((h,w),np.uint8) for k in('sea','hill','hwy','main','side')})
def pts(r,z,tx,ty):
    c=C[z];k=2.0**(z-12);a=np.asarray(r,np.float64);return np.round(((a+(tx,ty))*k-(c['x0'],c['y0']))*PX*16).astype(np.int32)
for _,tx,ty in rng(12,WIDE):
    b=mvt.tile(12,tx,ty)
    def fill(layer,name,want):
        for p,gt,g in mvt.layer(b,layer):
            if gt==3 and want(p):
                for z in C:cv2.fillPoly(C[z][name],[pts(r,z,tx,ty) for r in g if len(r)>2],255,cv2.LINE_AA,4)
    fill('water','sea',lambda p:p.get('class') in('ocean','lake','river'))
    fill('landcover','hill',lambda p:p.get('class') in('wood','grass'))
    for p,gt,g in mvt.layer(b,'waterway'):
        if p.get('class')=='river' and gt==2:
            for z in C:cv2.polylines(C[z]['sea'],[pts(r,z,tx,ty) for r in g],False,255,{9:2,10:3,11:5}[z],cv2.LINE_AA,4)
    for p,gt,g in mvt.layer(b,'transportation'):
        c=p.get('class')
        if gt!=2 or p.get('ramp') or c not in HI|MID|LO:continue
        for z,(a,m,s) in WD.items():
            k,w=('hwy',a) if c in HI else ('main',m) if c in MID else ('side',s)
            if w:cv2.polylines(C[z][k],[pts(r,z,tx,ty) for r in g],False,255,max(1,round(w)),cv2.LINE_AA,4)
rs=np.random.default_rng(7)
def noise(h,w,cell):  # smooth noise, about -1..1
    return cv2.resize(rs.standard_normal((h//cell+4,w//cell+4)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
def edge(m,s,lo=.35,hi=.65):  # rounds shapes off like a loaded brush; specks disappear
    t=np.clip((np.arange(256)/255-lo)/(hi-lo),0,1);return cv2.LUT(cv2.GaussianBlur(m,(0,0),s),(t*t*(3-2*t)*255).astype(np.uint8))
def strokes(h,w,n,size,kind):  # little painted marks: waves on the sea, grass on the hills
    m=np.zeros((h,w),np.uint8)
    for x,y in rs.random((n,2))*(w,h):
        s=size*rs.uniform(.7,1.25)
        if kind=='wave':
            t=np.linspace(0,1,15);q=np.stack([x+(t-.5)*s*4,y-np.abs(np.sin(t*np.pi*2))*s*.55],1);th=2
        else:
            q=np.concatenate([[[x-s*.5,y-s*.7]],[[x,y]],[[x+s*.45,y-s*.8]]]);th=2
        cv2.polylines(m,[np.round(q*16).astype(np.int32)],False,255,th,cv2.LINE_AA,4)
    return m
for z in sorted(C):
    c=C[z];h,w=c['h'],c['w'];dx,dy=noise(h,w,46)*2.2,noise(h,w,46)*2.2
    for k in('sea','hill','hwy','main','side'):
        out=np.empty_like(c[k])
        for y in range(0,h,512):
            e=min(h,y+512);gx,gy=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(y,e,dtype=np.float32))
            out[y:e]=cv2.remap(c[k],gx+dx[y:e],gy+dy[y:e],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        c[k]=out
    del dx,dy
    ocean=c['sea'];sea=edge(ocean,2.1)
    big=cv2.GaussianBlur(cv2.morphologyEx(ocean,cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),(0,0),6);sand=cv2.LUT(big,np.clip((np.arange(256)-18)*9,0,255).astype(np.uint8));del big
    hill=edge(c['hill'],{9:5,10:7,11:9}[z],.42,.56)
    wave=cv2.bitwise_and(strokes(h,w,w*h//52000,11,'wave'),cv2.erode(sea,np.ones((31,31),np.uint8)))
    tuft=cv2.bitwise_and(strokes(h,w,w*h//9000,9,'tuft'),cv2.erode(hill,np.ones((15,15),np.uint8)))
    mott=noise(h,w,90);stre=cv2.GaussianBlur(noise(h,w,7),(0,0),sigmaX=26,sigmaY=1.5)*2.2
    e=np.zeros((h//8,w//8),np.uint8);a=mvt.at(WIDE[0],WIDE[3],z);b=mvt.at(WIDE[2],WIDE[1],z);m=.12*2**(z-9)
    cv2.rectangle(e,(int((a[0]-c['x0']+m)*PX/8),int((a[1]-c['y0']+m)*PX/8)),(int((b[0]-c['x0']-m)*PX/8),int((b[1]-c['y0']-m)*PX/8)),255,-1)
    e=cv2.resize(cv2.GaussianBlur(e,(0,0),m*PX/8*.3),(w,h),interpolation=cv2.INTER_CUBIC)
    shutil.rmtree(f'{OUT}/wash/{z}',ignore_errors=True)
    keep=[]
    for y in range(0,h,PX):
        s=slice(y,y+PX);im=np.empty((PX,w,3),np.float32);im[:]=LAND;T=(mott[s]*.4+stre[s]*.55)[...,None]
        im+=T*2
        def lay(mask,col,grain=0,op=1.0):
            q=(mask[s].astype(np.float32)*(op/255))[...,None];im[:]=im*(1-q)+(np.float32(col)+T*grain)*q
        lay(hill,HILL,11);lay(tuft,(84,164,104),0,.75)
        lay(sand,SAND,3)
        lay(c['side'],SIDE,0,.95);lay(c['main'],MAIN,0);lay(c['hwy'],HWY,3)
        lay(sea,SEA,9);lay(wave,(150,192,222),0,.85)
        lay(255-e,LAND)
        im=np.clip(im,0,255).astype(np.uint8);keep.append(im[::4,::4])
        for i in range(w//PX):
            p=f'{OUT}/wash/{z}/{c["x0"]+i}';os.makedirs(p,exist_ok=True)
            Image.fromarray(im[:,i*PX:(i+1)*PX]).save(f'{p}/{c["y0"]+y//PX}.webp',quality=68,method=6)
    Image.fromarray(np.concatenate(keep)).save(f'wash{z}.png');C[z]=None;print(z,w,h,c['x0'],c['y0'],flush=True)
shutil.rmtree(f'{OUT}/wash/12',ignore_errors=True)
