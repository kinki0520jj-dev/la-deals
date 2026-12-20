# Downloads the OpenStreetMap street data used by render.py (line map) and paint.py (hand-painted map).
import sys,os,concurrent.futures as cf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mvt
W,SO,E,N=-119.05,33.60,-117.45,34.40      # line map
WIDE=(-119.6,33.32,-117.1,34.62)          # painted map: also fills very wide screens
def rng(z,box=(W,SO,E,N)):
    x0,y0=mvt.at(box[0],box[3],z);x1,y1=mvt.at(box[2],box[1],z);return [(z,x,y) for x in range(int(x0),int(x1)+1) for y in range(int(y0),int(y1)+1)]
if __name__=='__main__':
    os.makedirs(mvt.D,exist_ok=True);T=rng(12,WIDE);mvt.tile(*T[0]);bad=0
    with cf.ThreadPoolExecutor(4) as ex:
        for t,r in [(t,ex.submit(mvt.tile,*t)) for t in T]:
            try:r.result()
            except Exception as e:bad+=1;print(t,e)
    print(len(T),'tiles, missing',bad)
