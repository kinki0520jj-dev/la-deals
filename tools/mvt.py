import gzip,json,math,os,sys,urllib.request,concurrent.futures as cf,collections
H={'User-Agent':'la-deals-checker/0.1'};D=os.path.dirname(os.path.abspath(__file__))+'/mvt/'
def vi(b,i):
    r=s=0
    while 1:
        c=b[i];i+=1;r|=(c&127)<<s;s+=7
        if c<128:return r,i
def fields(b):
    i=0;n=len(b)
    while i<n:
        k,i=vi(b,i);w=k&7
        if w==0:v,i=vi(b,i)
        elif w==2:l,i=vi(b,i);v=b[i:i+l];i+=l
        elif w==5:v=b[i:i+4];i+=4
        else:v=b[i:i+8];i+=8
        yield k>>3,v
def packed(b):
    i=0;o=[]
    while i<len(b):v,i=vi(b,i);o.append(v)
    return o
def layer(b,name):
    for f,v in fields(b):
        if f!=3:continue
        L=list(fields(v))
        if next(x for k,x in L if k==1).decode()!=name:continue
        keys=[x.decode() for k,x in L if k==3];vals=[next(((y.decode() if k==1 else y) for k,y in fields(x)),None) for k,x in L if k==4];ext=next((x for k,x in L if k==5),4096)
        for k,x in L:
            if k!=2:continue
            t=g=b'';gt=0
            for a,y in fields(x):
                if a==2:t=y
                elif a==3:gt=y
                elif a==4:g=y
            t=packed(t);p={keys[t[i]]:vals[t[i+1]] for i in range(0,len(t),2)}
            G=packed(g);i=X=Y=0;out=[];cur=[]
            while i<len(G):
                c=G[i];i+=1;op=c&7
                if op==7:
                    if cur:cur.append(cur[0])
                    continue
                for _ in range(c>>3):
                    dx,dy=G[i],G[i+1];i+=2;X+=(dx>>1)^-(dx&1);Y+=(dy>>1)^-(dy&1)
                    if op==1:cur=[];out.append(cur)
                    cur.append((X/ext,Y/ext))
            yield p,gt,out
def tile(z,x,y,url=[None]):
    fn=f'{D}{z}_{x}_{y}.pbf'
    if not os.path.exists(fn):
        if not url[0]:url[0]=json.loads(urllib.request.urlopen(urllib.request.Request('https://tiles.openfreemap.org/planet',headers=H),timeout=40).read())['tiles'][0]
        b=urllib.request.urlopen(urllib.request.Request(url[0].format(z=z,x=x,y=y),headers=H),timeout=60).read()
        open(fn,'wb').write(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
    return open(fn,'rb').read()
def at(lon,lat,z):
    n=2**z;return (lon+180)/360*n,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n
if __name__=='__main__':
    for z in(10,11,12,13):
        x,y=map(int,at(-118.30,34.03,z));b=tile(z,x,y);print(z,len(b),collections.Counter(p.get('class') for p,_,_ in layer(b,'transportation')))
