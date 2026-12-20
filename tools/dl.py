import sys,os,urllib.request,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mvt
W,SO,E,N=-119.05,33.60,-117.45,34.40
def rng(z):
    x0,y0=mvt.at(W,N,z);x1,y1=mvt.at(E,SO,z);return [(z,x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)]
os.makedirs('wc',exist_ok=True)
def wc(t):
    f='wc/%d_%d_%d.jpg'%t
    if not os.path.exists(f):
        b=urllib.request.urlopen(urllib.request.Request('https://watercolormaps.collection.cooperhewitt.org/tile/watercolor/%d/%d/%d.jpg'%t,headers=mvt.H),timeout=60).read()
        assert b[:2]==b'\xff\xd8';open(f,'wb').write(b)
def run(f,L):
    bad=0
    with cf.ThreadPoolExecutor(4) as ex:
        for t,r in [(t,ex.submit(f,*a)) for t,a in L]:
            try:r.result()
            except Exception as e:bad+=1;print(t,e) if bad<4 else 0
    print(f.__name__,len(L),'bad',bad)
if __name__=='__main__':
    mvt.tile(*rng(12)[0])
    run(mvt.tile,[(t,t) for t in rng(12)])
    run(wc,[(t,(t,)) for z in(9,10,11,12) for t in rng(z)])
