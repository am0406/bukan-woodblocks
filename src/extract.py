"""ZIP -> cropped main page, grayscale, half resolution (~10.7 px/mm). No dates used."""
import zipfile,sys,cv2,numpy as np,os
import multiprocessing as mp; Pool=mp.get_context("fork").Pool
R=os.environ.get('BUKAN_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W=3560
def crop(buf):
    im=cv2.imdecode(np.frombuffer(buf,np.uint8),1); s=cv2.resize(im,None,fx=.125,fy=.125,interpolation=cv2.INTER_AREA)
    lab=cv2.cvtColor(s,cv2.COLOR_BGR2LAB).astype(int)
    m=cv2.morphologyEx(((lab[...,0]>165)&(lab[...,2]>130)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((15,15)))
    n,_,st,_=cv2.connectedComponentsWithStats(m)
    if n<2: return None
    x,y,w,h,a=[int(v) for v in st[1+st[1:,4].argmax()]]
    if h<120 or w<300: return None
    if x<=2 and x+w<690: x1=(x+w)*8; x0=x1-W; side='R'
    elif x+w>=698 and x>10: x0=x*8; x1=x0+W; side='L'
    else: x0=x*8; x1=min(x0+W,im.shape[1]); side='?'
    g=im[max(0,y*8-24):(y+h)*8+24,max(0,x0):x1]
    return cv2.resize(cv2.cvtColor(g,cv2.COLOR_BGR2GRAY),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),side
def job(a):
    b,n=a
    with zipfile.ZipFile(f'{R}/zips/{b}.zip') as z: r=crop(z.read(n))
    f=os.path.basename(n)[-9:-4]
    if r is None: return b,f,None
    cv2.imwrite(f'{R}/data/{b}/{f}.png',r[0]); return b,f,r[1]
if __name__=='__main__':
    cv2.setNumThreads(1); J=[]
    for b in sys.argv[1:]:
        os.makedirs(f'{R}/data/{b}',exist_ok=True)
        with zipfile.ZipFile(f'{R}/zips/{b}.zip') as z: J+=[(b,n) for n in sorted(z.namelist()) if n.lower().endswith('.jpg')]
    with Pool(6) as p: out=p.map(job,J,chunksize=4)
    import collections
    for b in sys.argv[1:]: print(b,collections.Counter(s for q,_,s in out if q==b),'uncropped:',[f for q,f,s in out if q==b and s is None],'odd:',[f for q,f,s in out if q==b and s=='?'])
