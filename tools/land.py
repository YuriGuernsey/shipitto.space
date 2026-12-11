import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFilter
rng=np.random.default_rng(42)
W,H=2800,1600
def fbm(w,h,oct=6,base=4,seed=0):
    r=np.random.default_rng(seed);out=np.zeros((h,w));amp=1;tot=0
    for o in range(oct):
        n=base*2**o; g=r.random((n*h//w+3,n+3))
        z=ndimage.zoom(g,(h/(g.shape[0]-2),w/(g.shape[1]-2)),order=3)[:h,:w]
        out+=amp*z;tot+=amp;amp*=0.5
    return out/tot
yy,xx=np.mgrid[0:H,0:W]
# land mask: coast running diagonally, sea bottom-right
el=fbm(W,H,7,3,1)
grad=(xx/W*0.9+yy/H*0.7)
fld=el*1.1-grad*0.75
land=fld>np.quantile(fld,0.42)
land=ndimage.binary_opening(land,iterations=3); land=ndimage.binary_fill_holes(land)
lab,n=ndimage.label(land); sizes=ndimage.sum(land,lab,range(1,n+1)); land=lab==(np.argmax(sizes)+1)
dist_sea=ndimage.distance_transform_edt(land); dist_land=ndimage.distance_transform_edt(~land)
# parcels: farm blocks (large voronoi) each with its own rotated field grid
bp=np.column_stack([rng.random(70)*W,rng.random(70)*H])
_,bid=cKDTree(bp).query(np.column_stack([xx.ravel(),yy.ravel()]),k=1,workers=2); bid=bid.reshape(H,W)
bang=rng.normal(0,0.35,70)+rng.choice([0,np.pi/2],70)
ca,sa=np.cos(bang)[bid],np.sin(bang)[bid]
u=xx*ca+yy*sa; v=-xx*sa+yy*ca
su=rng.uniform(60,140,70)[bid]; sv=rng.uniform(40,90,70)[bid]
iu=np.floor(u/su).astype(np.int64); iv=np.floor(v/sv).astype(np.int64)
# merge some cells by random jitter of grid lines per row
pid_raw=(bid.astype(np.int64)*1000003+iu*7919+iv*104729)
uq,pid=np.unique(pid_raw,return_inverse=True); pid=pid.reshape(H,W)
npar=len(uq); print('parcels',npar)
ptype=rng.choice(5,npar,p=[.27,.27,.16,.24,.06])
ang=np.zeros(npar); ang[pid.ravel()]=bang[bid].ravel()
vig=rng.random(npar)
stressed=(rng.random(npar)<0.07)&((ptype==1)|(ptype==0))
edges=(np.diff(pid,axis=0,prepend=pid[:1])!=0)|(np.diff(pid,axis=1,prepend=pid[:,:1])!=0)
hedge=edges|ndimage.binary_dilation(edges&(rng.random((H,W))<0.0)  ,iterations=1)
fr=fbm(W,H,6,5,7);forest=(fr>np.quantile(fr,0.86))&land&(dist_sea>40)
# town
tcx,tcy=int(W*0.52),int(H*0.40)
# move town to near coast: find land pixel near coast in middle
cand=np.argwhere(land&(dist_sea>30)&(dist_sea<90))
d=np.hypot(cand[:,1]-W*0.55,cand[:,0]-H*0.45); tcy,tcx=cand[np.argmin(d)]
town=(np.hypot(xx-tcx,yy-tcy)<220+fbm(W,H,4,6,9)*120-60)&land
# reservoir
rc=np.argwhere(land&(dist_sea>260)); ry,rx=rc[len(rc)//3]
res=(np.hypot((xx-rx)/1.5,yy-ry)<52+(fbm(W,H,5,14,11)-0.5)*70)&land&~town
# construction site (change)
cs=np.argwhere(land&~town&(dist_sea>120)&(np.hypot(xx-tcx,yy-tcy)>260)&(np.hypot(xx-tcx,yy-tcy)<380)); sy,sx=cs[0]
site=(np.abs(xx-sx)<70)&(np.abs(yy-sy)<45)&land
# river & roads mask
rr=Image.new('L',(W,H),0); dr=ImageDraw.Draw(rr)
p=[(int(rx),int(ry))]; x,y=rx,ry; a=0.6
for i in range(400):
    a+=rng.normal(0,0.18); x+=np.cos(a)*9+3; y+=np.sin(a)*9+2.2; p.append((int(x),int(y)))
    if 0<=int(y)<H and 0<=int(x)<W and not land[int(y),int(x)]: break
dr.line(p,fill=255,width=7,joint='curve'); river=np.array(rr)>0
rd=Image.new('L',(W,H),0); dd=ImageDraw.Draw(rd)
for k in range(7):
    a=rng.random()*np.pi*2; x,y=tcx,tcy; q=[(x,y)]
    for i in range(160):
        a+=rng.normal(0,0.07); x+=np.cos(a)*14; y+=np.sin(a)*14; q.append((int(x),int(y)))
    dd.line(q,fill=255,width=4)
road=(np.array(rd)>0)&land
# town blocks
tb=fbm(W,H,3,40,13); blocks=(np.sin(xx*0.21+yy*0.05)*np.sin(yy*0.19-xx*0.04)>-0.2)
np.savez_compressed('land.npz',land=land,dist_sea=dist_sea,dist_land=dist_land,pid=pid,ptype=ptype,ang=ang,vig=vig,stressed=stressed,hedge=hedge,forest=forest,town=town,res=res,site=site,river=river,road=road)
print('ok',npar,tcx,tcy,rx,ry,sx,sy)
