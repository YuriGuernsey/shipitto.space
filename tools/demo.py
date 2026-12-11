import numpy as np, json, os
os.makedirs('../media/demo',exist_ok=True)
from scipy import ndimage
from PIL import Image
d=np.load('land.npz'); g={k:d[k] for k in d.files}
tc=np.asarray(Image.open('tc.png')).astype(np.float32)
X0,Y0,WW,HH=100,240,1600,914   # window in landscape px
OW,OH=1400,800                   # output
sl=(slice(Y0,Y0+HH),slice(X0,X0+WW))
pid=g['pid'][sl]; land=g['land'][sl]; forest=g['forest'][sl]; town=g['town'][sl]; road=g['road'][sl]
res=g['res'][sl]; river=g['river'][sl]; site=g['site'][sl]; hedge=g['hedge'][sl]; dl=g['dist_land'][sl]
ptype=g['ptype']; vig=g['vig']; stressed=g['stressed']
base=tc[sl]; lum=base.mean(-1); detail=(lum/ (ndimage.gaussian_filter(lum,6)+1))[...,None]  # texture
rng=np.random.default_rng(5)
M=12; MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
CROP=['Winter wheat','Spring barley','Maize','Grass','Oilseed rape']
def curve(t,m,v,s):
    j=(v-0.5)*0.08
    if t==0: c=[.35,.4,.55,.72,.82,.8,.5,.22,.18,.25,.3,.33][m]
    elif t==1: c=[.18,.17,.18,.25,.5,.76,.8,.45,.2,.18,.18,.18][m]
    elif t==2: c=[.12,.12,.12,.12,.15,.35,.7,.82,.7,.3,.15,.13][m]
    elif t==3: c=[.55,.55,.6,.7,.78,.72,.6,.55,.62,.66,.6,.56][m]
    else: c=[.5,.52,.62,.68,.7,.65,.35,.2,.4,.48,.5,.5][m]
    if s and ((t==0 and 3<=m<=5) or (t==1 and 5<=m<=6)): c*=0.58
    return float(np.clip(c+j,0,1))
# parcels in window, only land, exclude town/forest dominated
ids=np.unique(pid[land&~town&~forest&~res&~site])
cnt=ndimage.sum(np.ones_like(pid),pid,ids)
keep=ids[cnt>600]
area_px=5*5/10000  # 5 m px -> ha
fields=[]
pnd=np.zeros((pid.max()+1,M),np.float32)
for i in range(pid.max()+1):
    t=int(ptype[i]); pnd[i]=[curve(t,m,vig[i],stressed[i]) for m in range(M)]
fmask=np.isin(pid,keep)&land&~town&~forest&~res&~river&~site&~road
cy=ndimage.center_of_mass(fmask,pid,keep)
for k,i in enumerate(keep):
    a=float(ndimage.sum(fmask,pid,i))*area_px
    if a<2: continue
    fields.append(dict(id=int(i),name=f'Field {len(fields)+1:03d}',crop=CROP[int(ptype[i])],ha=round(a,1),x=round(cy[k][1]/WW,4),y=round(cy[k][0]/HH,4),ndvi=[round(float(v),2) for v in pnd[i]],stress=[bool(stressed[i] and ((ptype[i]==0 and 3<=m<=5) or (ptype[i]==1 and 5<=m<=6))) for m in range(M)]))
fid_by_pid={f['id']:n for n,f in enumerate(fields)}
# id map (field index+1, 0 = not a field) at output res
idx=np.zeros(pid.shape,np.int32)
lut=np.zeros(pid.max()+1,np.int32)
for p,n in fid_by_pid.items(): lut[p]=n+1
idx=np.where(fmask,lut[pid],0)
small=Image.fromarray(idx.astype(np.int32)).resize((OW,OH),Image.NEAREST); sa=np.asarray(small)
rgb=np.stack([sa%256,sa//256,np.zeros_like(sa)],-1).astype(np.uint8)
Image.fromarray(rgb).save('../media/demo/ids.png',optimize=True)
# forest seasonal, grass texture
fb=ndimage.gaussian_filter(rng.random(pid.shape),3); fb=(fb-fb.mean())/fb.std()
CLOUD=[38,31,22,14,9,6,8,11,17,26,34,41]
def fb2(seed):
    r=np.random.default_rng(seed);o=np.zeros((HH,WW));a=1;t=0
    for k,(gy,gx) in enumerate([(6,10),(12,20),(24,40),(48,80),(96,160)]):
        g=r.random((gy+2,gx+2));o+=a*ndimage.zoom(g,(HH/gy,WW/gx),order=3)[:HH,:WW];t+=a;a*=0.55
    return o/t
cn=[fb2(100+m) for m in range(M)]
R=np.array([[165,0,38],[244,109,67],[254,224,139],[166,217,106],[26,152,80],[0,104,55]],float)
def rampc(v):
    f=np.clip((v+0.05)/0.95,0,1)*(len(R)-1); k=np.minimum(f.astype(int),len(R)-2); t=(f-k)[...,None]; return R[k]*(1-t)+R[k+1]*t
stats=[]; ND=[]; RW=[]
for m in range(M):
    nd=pnd[:,m][pid]+fb*0.025
    nd[forest]=(0.45+0.4*np.sin(max(0,(m-2))/9*np.pi))+fb[forest]*0.05
    nd[hedge&land&~town]=np.maximum(nd[hedge&land&~town],0.55)
    gr=ndimage.gaussian_filter(base[...,1]-base[...,0],3)
    nd[town]=np.clip(0.16+gr[town]/70,0.06,0.42); nd[road]=0.06
    nd[site]=0.62 if m<4 else (0.25 if m<5 else 0.05)
    # reservoir shrinks in summer
    shrink=[0,0,0,1,3,6,9,11,9,5,2,0][m]
    rw=ndimage.binary_erosion(res,iterations=shrink) if shrink else res
    wet=(~land)|rw|river
    nd[res&~rw]=0.1
    nd[wet]=-0.3
    ND.append(nd.astype(np.float32)); RW.append(rw)
waterm=[]
for m in range(M):
    nd=ND[m]; rw=RW[m]; wet=(~land)|rw|river
    if False:
     nd=pnd[:,m][pid]+fb*0.025
    nd[forest]=(0.45+0.4*np.sin(max(0,(m-2))/9*np.pi))+fb[forest]*0.05
    nd[hedge&land&~town]=np.maximum(nd[hedge&land&~town],0.55)
    gr=ndimage.gaussian_filter(base[...,1]-base[...,0],3)
    nd[town]=np.clip(0.16+gr[town]/70,0.06,0.42); nd[road]=0.06
    nd[site]=0.62 if m<4 else (0.25 if m<5 else 0.05)
    # reservoir shrinks in summer
    shrink=[0,0,0,1,3,6,9,11,9,5,2,0][m]
    rw=ndimage.binary_erosion(res,iterations=shrink) if shrink else res
    wet=(~land)|rw|river
    nd[res&~rw]=0.1
    nd[wet]=-0.3
    # true colour
    v=np.clip(nd,0,1)[...,None]
    bare=np.array([140,116,88.]); grn=np.array([62,104,52.])
    col=bare*(1-np.clip(v/0.8,0,1))+grn*np.clip(v/0.8,0,1)
    t=ptype[pid]
    if m in (6,7): col[(t==0)&land]=np.array([200,176,112.])  # ripe wheat
    if m in (3,4): col[(t==4)&land]=col[(t==4)&land]*0.3+np.array([224,204,62.])*0.7
    if m in (7,8): col[(t==1)&land&(m==7)]=np.array([196,178,128.])
    col=col*detail
    col[forest]=np.array([40,62,40.])*(0.75+0.5*np.clip(nd[forest],0,1))[...,None] if False else (np.array([34,58,38.])+np.array([24,26,12.])*np.clip(nd[forest],0,1)[...,None]+fb[forest][...,None]*6)
    col[town]=base[town]; col[road]=base[road]
    col[res&~rw]=np.array([150,136,104.])*detail[res&~rw]
    col[site]=(np.array([96,130,70.]) if m<4 else np.array([176,154,128.]))*detail[site]
    col[wet]=base[wet]
    if m in (11,0,1): col[land]=col[land]*0.9+np.array([150,150,140.])*0.1
    # clouds
    cmask=cn[m]>np.quantile(cn[m],1-CLOUD[m]/100*0.6)
    ca=ndimage.gaussian_filter(cmask.astype(float),5)
    tcm=col*(1-ca[...,None]*0.85)+np.array([238,240,244.])*ca[...,None]*0.85
    Image.fromarray(np.clip(tcm,0,255).astype(np.uint8)).resize((OW,OH),Image.LANCZOS).save(f'../media/demo/tc-{m:02d}.webp',quality=72)
    # ndvi with cloud mask hatched
    nv=rampc(nd); nv[wet]=[16,26,44]
    hatch=((np.add.outer(np.arange(HH),np.arange(WW))//6)%2==0)
    cm=ca>0.35
    nv[cm]=np.where(hatch[cm][...,None],[70,74,84],[54,58,66])
    Image.fromarray(nv.astype(np.uint8)).resize((OW,OH),Image.LANCZOS).save(f'../media/demo/nd-{m:02d}.webp',quality=74)
    # water
    gray=base.mean(-1,keepdims=True)
    wa=np.array([18,22,30.])+gray*0.16; wa[wet]=np.array([40,150,210.]); wa[res&~rw]=np.array([120,90,50.])
    Image.fromarray(np.clip(wa,0,255).astype(np.uint8)).resize((OW,OH),Image.LANCZOS).save(f'../media/demo/wa-{m:02d}.webp',quality=74)
    # change vs Jan
    dd=nd-ND[(m-1)%M]; gch=gray*0.45
    a=np.clip(np.abs(dd)/0.45,0,1)[...,None]
    ch=np.where((dd<0)[...,None],gch*(1-a)+np.array([226,83,26.])*a,gch*(1-a)+np.array([63,185,122.])*a)
    ch[wet&~(res&~rw)]=gch[wet&~(res&~rw)]*0.6
    Image.fromarray(np.clip(ch,0,255).astype(np.uint8)).resize((OW,OH),Image.LANCZOS).save(f'../media/demo/ch-{m:02d}.webp',quality=74)
    # stats over fields
    fv=np.array([f['ndvi'][m] for f in fields]); fa=np.array([f['ha'] for f in fields])
    stats.append(dict(mean=round(float((fv*fa).sum()/fa.sum()),3),healthy=round(float(fa[fv>=0.5].sum()/fa.sum()),3),stressed_ha=round(float(sum(f['ha'] for f in fields if f['stress'][m])),1),
      water_ha=round(float(wet[land|res].sum()*area_px+0),1) if False else round(float((rw|river).sum()*area_px),1),
      changed_ha=round(float((np.abs(dd)>0.25)[land].sum()*area_px),0),cloud=CLOUD[m]))
    print(m,stats[-1])
farm=round(sum(f['ha'] for f in fields),0)
json.dump(dict(months=MON,fields=fields,stats=stats,farm_ha=farm,w=OW,h=OH),open('../media/demo/data.json','w'),separators=(',',':'))
print(len(fields),farm)
