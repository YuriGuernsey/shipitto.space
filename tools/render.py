import numpy as np
from scipy import ndimage
from PIL import Image
d=np.load('land.npz'); globals().update({k:d[k] for k in d.files})
H,W=land.shape; yy,xx=np.mgrid[0:H,0:W]; rng=np.random.default_rng(3)
def fbm(w,h,oct=6,base=4,seed=0):
    r=np.random.default_rng(seed);out=np.zeros((h,w));amp=1;tot=0
    for o in range(oct):
        n=base*2**o; g=r.random((n*h//w+3,n+3))
        z=ndimage.zoom(g,(h/(g.shape[0]-2),w/(g.shape[1]-2)),order=3)[:h,:w]
        out+=amp*z;tot+=amp;amp*=0.5
    return out/tot
fine=rng.normal(0,1,(H,W)); fine=ndimage.gaussian_filter(fine,0.7)
mid=fbm(W,H,5,24,21)-0.5
a=ang[pid]; stripe=np.sin((xx*np.cos(a)+yy*np.sin(a))*0.9)
# palette per type (true colour)
P=np.array([[176,160,112],[84,112,62],[132,112,88],[110,128,80],[196,180,90]],float)
col=P[ptype][pid]
v=vig[pid][...,None]
col=col*(0.86+0.24*v)
col+= (stripe[...,None]*4) + (mid[...,None]*34) + fine[...,None]*5
st=stressed[pid]
col[st]=col[st]*0.6+np.array([170,150,92])*0.4
# hedges
hc=np.array([52,66,42.]); col[hedge]=col[hedge]*0.45+hc*0.55
# forest
fn=fbm(W,H,4,60,31); cn=ndimage.gaussian_filter(rng.random((H,W)),1.6); cn=(cn-cn.mean())/cn.std()
ft=np.stack([34+fn*26+cn*9,56+fn*30+cn*11,36+fn*18+cn*7],-1)
fm=ndimage.gaussian_filter(forest.astype(float),2.5)>0.5
col[fm]=ft[fm]
# town
bk=ndimage.zoom(rng.random((H//6+2,W//6+2)),6,order=0)[:H,:W]
roof=np.where((bk>0.62)[...,None],np.array([150,104,90.]),np.where((bk>0.3)[...,None],np.array([142,140,136.]),np.array([96,110,78.])))+fine[...,None]*8+mid[...,None]*20
col[town]=roof[town]
# grid streets in town
streets=town&((xx%36<2)|(yy%30<2)); col[streets]=[178,176,170]
col[road]=[168,164,156]
# construction site
col[site]=np.array([170,150,128])+fine[site][:,None]*8
# reservoir & river
col[res]=np.array([24,48,62.])+mid[res][:,None]*10; col[river]=[34,58,66]
# sea
dl=np.clip(dist_land/90,0,1)[...,None]**0.7
sea=np.array([70,128,130])*(1-dl)+np.array([14,38,58])*dl + mid[...,None]*12+fine[...,None]*2
sea[(dist_land<3)&~land]=[200,192,160]
m=~land; col[m]=sea[m]
# beach on land edge
beach=land&(dist_sea<4)&~town; col[beach]=[206,196,164]
im=Image.fromarray(np.clip(col,0,255).astype(np.uint8)).filter(__import__('PIL.ImageFilter',fromlist=['x']).GaussianBlur(0.7))
tc=np.asarray(im).astype(float); tc=tc*0.94+np.array([214,222,232])*0.06; tc=np.clip(tc,0,255).astype(np.uint8)
Image.fromarray(tc).save('tc.png')
# NDVI
nd=np.array([0.42,0.78,0.12,0.62,0.55])[ptype][pid]*(0.85+0.25*vig[pid])+stripe*0.02+mid*0.12
nd[st]*=0.55; nd[forest]=0.82+mid[forest]*0.1; nd[hedge&land]=np.maximum(nd[hedge&land],0.7)
nd[town]=0.12+mid[town]*0.1; nd[road]=0.05; nd[site]=0.03; nd[res|river|~land]=-0.3
R=np.array([[165,0,38],[244,109,67],[254,224,139],[166,217,106],[26,152,80],[0,104,55]],float)
f=np.clip((nd+0.05)/0.95,0,1)*(len(R)-1); k=np.minimum(f.astype(int),len(R)-2); t=(f-k)[...,None]
nv=R[k]*(1-t)+R[k+1]*t; nv[~land|res|river]=[16,26,44]
Image.fromarray(nv.astype(np.uint8)).save('ndvi.png')
# water
wa=np.zeros((H,W,3))+np.array([22,26,34]); gray=tc.mean(-1)[...,None]
wa=np.array([20,24,32])+gray*0.18
wmask=~land|res|river; wa[wmask]=np.array([40,150,210])*(0.7+0.3*(1-dl[wmask]))
Image.fromarray(np.clip(wa,0,255).astype(np.uint8)).save('water.png')
# change: desaturated base + loss/gain
g=tc.mean(-1,keepdims=True); ch=g*0.55+tc*0.15
loss=site|(st&land); gain=(ptype[pid]==2)&(vig[pid]>0.75)&land&~forest&~town
ch[loss]=ch[loss]*0.3+np.array([226,83,26])*0.7; ch[gain]=ch[gain]*0.35+np.array([63,185,122])*0.65
Image.fromarray(np.clip(ch,0,255).astype(np.uint8)).save('change.png')
# clouds (tileable-ish large)
cl=fbm(W,H,6,3,77); cl=np.clip((cl-0.55)*4,0,1)**1.3
Image.fromarray((cl*255).astype(np.uint8)).save('cloud.png')
Image.fromarray(tc).resize((1400,800)).save('prev_tc.jpg',quality=85)
Image.fromarray(nv.astype(np.uint8)).resize((1400,800)).save('prev_nd.jpg',quality=85)
print('done')
