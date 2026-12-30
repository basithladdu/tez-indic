# तेज़ as red liquid: drops fly in and join into the word. One mesh for every frame, all in one .glb file.
import numpy as np, json, struct, sys
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf, map_coordinates as mc, zoom
from skimage.measure import marching_cubes
FPS=60; N=150; H=float(sys.argv[1]) if len(sys.argv)>1 else .03; U=218.
im=np.asarray(Image.open('word.png').convert('L'))<128
im=im.copy(); dot=im[604:720].copy(); im[604:720]=False; im[628:744]|=dot  # the dot hangs free of the letter
sd=(edt(~im)-edt(im))/U; sd=gf(sd,11)-.012
X=np.arange(-4.4,4.4,H); Y=np.arange(-2.9,2.75,H); Z=np.arange(-.62,.62,H)
gx,gy=np.meshgrid(X,Y,indexing='ij')
s2=mc(sd,[388-gy*U,800+gx*U],order=1,mode='nearest')
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
g=np.random.default_rng(4)
# where the drops come from, where in the letters they land, when, how big
land=[(-1.55,.60),(-.55,.60),(.6,.60),(1.6,.60),(-1.45,-.35),(-.55,-.5),(.75,-.55),(1.52,-.5),(-1.1,1.25),(.45,-1.36)]
D=[]
for i,(x,y) in enumerate(land):
    a=g.uniform(.15,.85)*np.pi; D.append((x+4.6*np.cos(a),y+4.2*np.sin(a)+.6,x,y,-.30+.075*i+g.uniform(0,.05),.32+.12*g.random()))
def field(t):
    # the word swells out of the places the drops hit
    grow=np.full(gx.shape,9.)
    for x0,y0,x,y,at,r in D:
        a=t-at-.42
        if a>0:
            # hides everything further from the hit than the wave has reached
            grow=np.minimum(grow,np.hypot(gx-x,gy-y)-3.4*a**.8)
    wob=.045*np.exp(-3.2*max(t-1.0,0))*np.sin(7*gx+19*t)*np.sin(5*gy-14*t)*ease((t-.4)/.3)
    d=-smin(-s2,-grow,.35)+wob
    r=.27; q0=d+r; z=np.abs(Z)[None,None,:]-.27+r
    qx=q0[:,:,None]; f=np.minimum(np.maximum(qx,z),0)+np.hypot(np.maximum(qx,0),np.maximum(z,0))-r
    if t<.44: f=np.maximum(f,.05)
    def ball(f,x,y,zz,r,sx,sy,k,ang=0):
        c,s=np.cos(ang),np.sin(ang); px=gx-x; py=gy-y; u=(px*c+py*s)/sx; v=(-px*s+py*c)/sy
        b=(np.sqrt((u*u+v*v)[:,:,None]+(Z-zz)[None,None,:]**2)-r)*min(sx,sy); return smin(f,b,k)
    for x0,y0,x,y,at,r in D:
        u=(t-at)/.45
        if u<0 or u>1.7: continue
        p=min(u,1)**1.6; sz=r*(1-ease((u-1)/.7)*.999)
        if sz<.03: continue
        st=1+.45*np.clip(1-abs(u-.7)/.7,0,1) if u<1 else 1
        f=ball(f,x0+(x-x0)*p,y0+(y-y0)*p,0,sz,st,1/np.sqrt(st),.28,np.arctan2(y-y0,x-x0))
    # after it settles, it drips from the feet of the letters
    for x,y,at,full in((-.60,-.92,1.0,1.15),(1.60,-.92,1.35,.62)):
        a=t-at
        if a<=0: continue
        L=full*ease(a/1.5); 
        for k in range(9): f=ball(f,x,y-L*k/8,0,.085-.03*k/8 if k<8 else .10,1,1,.14)
    return f
def one(i):
    f=field(i/FPS); f=np.pad(f,1,constant_values=1.)
    if f.min()>=0: f[2,2,2]=-1e-3
    v,fa,n,_=marching_cubes(f,0,spacing=(H,H,H)); 
    gr=np.stack(np.gradient(gf(f,.8),H),-1); p=(v/H).T
    n=np.stack([mc(gr[...,k],p,order=1) for k in range(3)],-1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6)
    v=v+np.array([X[0]-H,Y[0]-H,Z[0]-H]); 
    # make every triangle face outwards
    e=np.cross(v[fa[:,1]]-v[fa[:,0]],v[fa[:,2]]-v[fa[:,0]]); 
    if (e*n[fa[:,0]]).sum()<0: fa=fa[:,::-1]
    return v.astype('<f4'),n.astype('<f4'),fa.astype('<u4')
if __name__=='__main__':
    ids=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(N)
    with Pool(4) as p: M=p.map(one,ids,chunksize=4)
    b=bytearray(); bv=[]; ac=[]; me=[]; no=[]
    for k,(v,n,f) in enumerate(M):
        for arr,ty,ct,tg in((v,'VEC3',5126,34962),(n,'VEC3',5126,34962),(f.ravel(),'SCALAR',5125,34963)):
            bv.append(dict(buffer=0,byteOffset=len(b),byteLength=arr.nbytes,target=tg)); a=dict(bufferView=len(bv)-1,componentType=ct,count=len(arr),type=ty)
            if arr is v: a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
            ac.append(a); b+=arr.tobytes()
        me.append(dict(primitives=[dict(attributes=dict(POSITION=3*k,NORMAL=3*k+1),indices=3*k+2)])); no.append(dict(mesh=k))
    j=json.dumps(dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(no))))],nodes=no,meshes=me,accessors=ac,bufferViews=bv,buffers=[dict(byteLength=len(b))])).encode(); j+=b' '*(-len(j)%4)
    open('tez.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
    print(len(M),'meshes',len(b)>>20,'MB; triangles',max(len(m[2]) for m in M))
