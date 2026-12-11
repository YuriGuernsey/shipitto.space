"""Modelled satellite-style imagery of Guernsey, Herm, Jethou, Lihou, Sark and Brecqhou.
Coastline: geo-maps countries-coastline-10m (OpenStreetMap-derived). Land cover is modelled, not real imagery.
Writes land.npz (layers), tc.png, ndvi.png, water.png, change.png, cloud.png for video.py / demo.py / crops.py."""
import json, numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw

W, H = 2800, 1600
LON0, LON1 = -2.74, -2.32
LAT1 = 49.533
LAT0 = LAT1 - (LON1 - LON0) * np.cos(np.radians(49.455)) * H / W   # keep pixels square
MPP = (LON1 - LON0) * 111320 * np.cos(np.radians(49.455)) / W       # metres per pixel (~10.9)
X = lambda lon: (lon - LON0) / (LON1 - LON0) * W
Y = lambda lat: (LAT1 - lat) / (LAT1 - LAT0) * H
rng = np.random.default_rng(11)
yy, xx = np.mgrid[0:H, 0:W]


def fbm(oct=6, base=4, seed=0, w=W, h=H):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct):
        n = base * 2 ** o; g = r.random((n * h // w + 3, n + 3))
        out += amp * ndimage.zoom(g, (h / (g.shape[0] - 2), w / (g.shape[1] - 2)), order=3)[:h, :w]; tot += amp; amp *= .5
    return out / tot


def blob(lat, lon, rx_m, ry_m, rough=.35, seed=0, rot=0):
    cx, cy = X(lon), Y(lat); a = np.radians(rot)
    u = (xx - cx) * np.cos(a) + (yy - cy) * np.sin(a); v = -(xx - cx) * np.sin(a) + (yy - cy) * np.cos(a)
    d = np.hypot(u / (rx_m / MPP), v / (ry_m / MPP))
    return d < 1 + (fbm(4, 10, seed) - .5) * 2 * rough


# ---- coastline ----
polys = json.load(open('geo/gsy.json'))
im = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(im)
for _, p in polys:
    dr.polygon([(X(c[0]), Y(c[1])) for c in p[0]], fill=255)
raw = np.array(im) > 0
sm = ndimage.gaussian_filter(raw.astype(float), 9) > .5          # round off the coarse polygon corners
sm |= raw & (ndimage.binary_erosion(raw, iterations=3) == False) & (ndimage.label(raw)[0] > 0) & (ndimage.gaussian_filter(raw.astype(float), 9) > .35)
sd = ndimage.distance_transform_edt(sm) - ndimage.distance_transform_edt(~sm)
rough = (fbm(4, 10, 3) - .5) * 2 * 16 + (fbm(5, 60, 4) - .5) * 2 * 6 + (fbm(3, 260, 5) - .5) * 2 * 2.5
land = (sd + rough) > 0
land = ndimage.binary_opening(land, iterations=1)
dist_sea = ndimage.distance_transform_edt(land) * MPP      # metres inland
dist_land = ndimage.distance_transform_edt(~land) * MPP    # metres offshore
gsy = land & (xx < X(-2.49))
herm = land & (xx > X(-2.47)) & (xx < X(-2.43))
sark = land & (xx > X(-2.40))

# ---- fields: small rotated grids (Guernsey fields are small and hedged) ----
nb = 260
bp = np.column_stack([rng.random(nb) * W, rng.random(nb) * H])
from scipy.spatial import cKDTree
_, bid = cKDTree(bp).query(np.column_stack([xx.ravel(), yy.ravel()]), k=1, workers=2); bid = bid.reshape(H, W)
bang = rng.normal(0, .5, nb) + rng.choice([0, np.pi / 2], nb)
ca, sa = np.cos(bang)[bid], np.sin(bang)[bid]
u = xx * ca + yy * sa; v = -xx * sa + yy * ca
su = rng.uniform(9, 17, nb)[bid]; sv = rng.uniform(6, 12, nb)[bid]
pid_raw = bid.astype(np.int64) * 1000003 + np.floor(u / su).astype(np.int64) * 7919 + np.floor(v / sv).astype(np.int64) * 104729
_, pid = np.unique(pid_raw, return_inverse=True); pid = pid.reshape(H, W); npar = pid.max() + 1
# 0 grass (dairy) 1 maize 2 winter cereal 3 hay meadow 4 vegetables
ptype = rng.choice(5, npar, p=[.5, .15, .1, .15, .1])
ang = np.zeros(npar); ang[pid.ravel()] = bang[bid].ravel()
vig = rng.random(npar)
stressed = (rng.random(npar) < .08) & np.isin(ptype, [0, 1, 2])
edges = (np.diff(pid, axis=0, prepend=pid[:1]) != 0) | (np.diff(pid, axis=1, prepend=pid[:, :1]) != 0)
hedge = edges & land

# ---- named places (approximate) ----
spp = blob(49.4565, -2.5395, 900, 1500, .3, 21) & gsy                          # St Peter Port
ssam = blob(49.4805, -2.5180, 700, 650, .35, 22) & gsy                         # St Sampson
bridge = blob(49.4700, -2.5260, 380, 900, .3, 23, rot=-25) & gsy              # coast between them
town = spp | ssam | bridge
res = blob(49.4462, -2.6190, 560, 190, .25, 24, rot=-35) & gsy                 # St Saviour's Reservoir
common = blob(49.5025, -2.5300, 1100, 420, .3, 25) & gsy                      # L'Ancresse Common
# airport: runway ~1.46 km x 45 m, close to east-west
ax, ay = X(-2.6020), Y(49.4346); rl, rw = 1463 / MPP / 2, 45 / MPP / 2; t = np.radians(-1.5)
ru = (xx - ax) * np.cos(t) + (yy - ay) * np.sin(t); rv = -(xx - ax) * np.sin(t) + (yy - ay) * np.cos(t)
runway = (np.abs(ru) < rl) & (np.abs(rv) < rw)
airfield = (np.abs(ru) < rl + 90 / MPP) & (np.abs(rv) < 190 / MPP) & ~runway
apron = (ru > 60 / MPP) & (ru < 420 / MPP) & (rv < -rw - 25 / MPP) & (rv > -rw - 150 / MPP)
# woodland: south cliffs and valleys, plus scattered trees
fr = fbm(6, 7, 7)
forest = land & ~town & ~airfield & ~apron & (((yy > Y(49.432)) & (dist_sea < 420) & (fr > .42)) | (fr > np.quantile(fr, .9)))
forest |= blob(49.4545, -2.4545, 500, 450, .3, 26) & land   # Jethou
cliffheath = land & (yy > Y(49.428)) & (dist_sea < 160) & ~forest & (xx < X(-2.49)) | (sark & (dist_sea < 110))
# glasshouses: north and centre-west of Guernsey
gp = np.exp(-(((xx - X(-2.565)) / (3900 / MPP)) ** 2 + ((yy - Y(49.478)) / (2300 / MPP)) ** 2))
gim = Image.new('L', (W, H), 0); gd = ImageDraw.Draw(gim)
for _ in range(3200):
    x, y = rng.random() * W, rng.random() * H
    xi, yi = int(x), int(y)
    if not (0 <= xi < W and 0 <= yi < H) or not gsy[yi, xi] or town[yi, xi] or common[yi, xi] or rng.random() > gp[yi, xi] * 1.6: continue
    L, Wd = rng.uniform(70, 260) / MPP, rng.uniform(25, 70) / MPP; a = ang[pid[yi, xi]]
    c, s = np.cos(a), np.sin(a)
    pts = [(x + c * dx - s * dy, y + s * dx + c * dy) for dx, dy in [(-L / 2, -Wd / 2), (L / 2, -Wd / 2), (L / 2, Wd / 2), (-L / 2, Wd / 2)]]
    gd.polygon(pts, fill=255 if rng.random() > .35 else 150)   # 150 = derelict
gl = np.array(gim)
glass = (gl > 0) & land & ~town & ~res & ~airfield & ~runway
derelict = glass & (gl < 200)
# houses scattered along lanes, denser in the east
hp = .02 + .2 * np.exp(-((xx - X(-2.54)) / (2600 / MPP)) ** 2) + .06 * (gsy & (dist_sea < 500))
houses = land & (fbm(3, 260, 31) > .62) & (rng.random((H, W)) < hp) & ~res & ~airfield & ~runway & ~common & ~glass
houses = ndimage.binary_dilation(houses, iterations=1) & land
# roads: coast road plus lanes
coastroad = gsy & (np.abs(dist_sea - 70) < 7) & ((xx < X(-2.555)) | (yy < Y(49.49)))
rd = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(rd)
hubs = [(-2.5395, 49.4565), (-2.518, 49.4805), (-2.602, 49.436), (-2.585, 49.465), (-2.62, 49.448), (-2.655, 49.435), (-2.55, 49.43), (-2.53, 49.495)]
for i in range(len(hubs)):
    for j in range(i + 1, len(hubs)):
        if rng.random() < .55:
            (x0, y0), (x1, y1) = (X(hubs[i][0]), Y(hubs[i][1])), (X(hubs[j][0]), Y(hubs[j][1]))
            n = 40; pts = [(x0 + (x1 - x0) * k / n + rng.normal(0, 6), y0 + (y1 - y0) * k / n + rng.normal(0, 6)) for k in range(n + 1)]
            dd.line(pts, fill=255, width=2)
road = ((np.array(rd) > 0) | coastroad) & land & ~res
# construction site (for the change layer)
sx_, sy_ = X(-2.5880), Y(49.4700); st = ang[pid[int(sy_), int(sx_)]]
su_ = (xx - sx_) * np.cos(st) + (yy - sy_) * np.sin(st); sv_ = -(xx - sx_) * np.sin(st) + (yy - sy_) * np.cos(st)
site = (np.abs(su_) < 150 / MPP) & (np.abs(sv_) < 95 / MPP) & gsy & ~town
# beaches along west and north bays
bays = [(49.468, -2.620), (49.474, -2.603), (49.460, -2.640), (49.452, -2.664), (49.440, -2.669), (49.506, -2.532), (49.495, -2.556), (49.4855, -2.4465)]
bayz = np.zeros((H, W), bool)
for la, lo in bays: bayz |= np.hypot(xx - X(lo), yy - Y(la)) < 480 / MPP
beach = (land & (dist_sea < 22) & bayz) | (~land & (dist_land < 30) & bayz)
# reefs off the west coast and around Herm
reefp = (~land) & (dist_land < 1500) & ((xx < X(-2.60)) | ((xx > X(-2.50)) & (xx < X(-2.43)) & (dist_land < 900)))
reef = reefp & ((fbm(5, 40, 41) + (fbm(3, 300, 42) - .5) * .25) > .63) & (rng.random((H, W)) < .75)
river = np.zeros((H, W), bool)
fields = land & ~town & ~forest & ~res & ~airfield & ~runway & ~apron & ~common & ~glass & ~houses & ~road & ~site & ~cliffheath

np.savez_compressed('land.npz', land=land, dist_sea=dist_sea, dist_land=dist_land, pid=pid, ptype=ptype, ang=ang, vig=vig, stressed=stressed,
                    hedge=hedge, forest=forest, town=town, res=res, site=site, river=river, road=road, glass=glass, derelict=derelict, houses=houses,
                    runway=runway, airfield=airfield, apron=apron, common=common, cliffheath=cliffheath, beach=beach, reef=reef, fields=fields, mpp=MPP,
                    bounds=np.array([LON0, LAT0, LON1, LAT1]))

# ---- render layers (a typical early-summer pass) ----
fine = ndimage.gaussian_filter(rng.normal(0, 1, (H, W)), .7); mid = fbm(5, 24, 21) - .5
a = ang[pid]; stripe = np.sin((xx * np.cos(a) + yy * np.sin(a)) * 1.1)
P = np.array([[92, 122, 66], [112, 128, 74], [170, 158, 104], [128, 140, 80], [118, 104, 82]], float)
col = P[ptype][pid] * (.88 + .22 * vig[pid][..., None]) + stripe[..., None] * 3 + mid[..., None] * 28 + fine[..., None] * 5
col[hedge] = col[hedge] * .45 + np.array([46, 64, 40.]) * .55
cn = ndimage.gaussian_filter(rng.random((H, W)), 1.4); cn = (cn - cn.mean()) / cn.std()
col[forest] = (np.array([36, 58, 38.]) + cn[..., None] * 8 + mid[..., None] * 20)[forest]
col[cliffheath] = (np.array([112, 110, 72.]) + mid[..., None] * 30 + fine[..., None] * 6)[cliffheath]
col[common] = (np.array([108, 132, 78.]) + mid[..., None] * 24 + fine[..., None] * 4)[common]
col[airfield] = (np.array([118, 140, 84.]) + np.sin(xx * .9)[..., None] * 4)[airfield]
col[apron] = [168, 168, 164]; col[runway] = [96, 98, 102]
rb = ndimage.zoom(rng.random((H // 3 + 2, W // 3 + 2)), 3, order=0)[:H, :W]
roof = np.where((rb > .55)[..., None], np.array([150, 108, 94.]), np.where((rb > .25)[..., None], np.array([150, 148, 144.]), np.array([90, 112, 74.])))
col[town] = (roof + fine[..., None] * 8)[town]; col[houses] = (roof + fine[..., None] * 6)[houses]
col[glass & ~derelict] = (np.array([206, 214, 222.]) + fine[..., None] * 6)[glass & ~derelict]
col[derelict] = (np.array([150, 152, 140.]) + fine[..., None] * 10)[derelict]
col[road] = [170, 166, 158]
col[site] = (np.array([96, 128, 70.]))
col[res] = (np.array([28, 52, 66.]) + mid[..., None] * 8)[res]
dl = np.clip(dist_land / 700, 0, 1)[..., None] ** .55
sea = np.array([52, 102, 112]) * (1 - dl) + np.array([14, 40, 60]) * dl + mid[..., None] * 10 + fine[..., None] * 2
reefc = np.array([70, 74, 58.]) + fine[..., None] * 10
sea = np.where(reef[..., None], sea * .35 + reefc * .65, sea)
col[~land] = sea[~land]
col[beach] = (np.array([212, 200, 166.]) + fine[..., None] * 4)[beach]
from PIL import ImageFilter
tc = np.asarray(Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6))).astype(float)
tc = np.clip(tc * .95 + np.array([214, 222, 232]) * .05, 0, 255).astype(np.uint8)
Image.fromarray(tc).save('tc.png')
nd = np.array([.74, .62, .58, .68, .45])[ptype][pid] * (.88 + .22 * vig[pid]) + stripe * .015 + mid * .1
nd[stressed[pid]] *= .62
nd[forest] = .84 + mid[forest] * .1; nd[cliffheath] = .5 + mid[cliffheath] * .2; nd[common] = .62 + mid[common] * .1; nd[airfield] = .6
nd[hedge & land] = np.maximum(nd[hedge & land], .68)
nd[town] = .16 + mid[town] * .2; nd[houses] = .2; nd[road] = .08; nd[glass] = .05; nd[derelict] = .25; nd[runway | apron] = .03; nd[site] = .64
nd[beach] = .02; wet = (~land) | res; nd[wet] = -.3
R = np.array([[165, 0, 38], [244, 109, 67], [254, 224, 139], [166, 217, 106], [26, 152, 80], [0, 104, 55]], float)
f = np.clip((nd + .05) / .95, 0, 1) * (len(R) - 1); k = np.minimum(f.astype(int), len(R) - 2); tt = (f - k)[..., None]
nv = R[k] * (1 - tt) + R[k + 1] * tt; nv[wet] = [16, 26, 44]
Image.fromarray(nv.astype(np.uint8)).save('ndvi.png')
g = tc.mean(-1)[..., None]; wa = np.array([20, 24, 32]) + g * .18; wa[wet] = (np.array([40, 150, 210]) * (.7 + .3 * (1 - dl)))[wet]
Image.fromarray(np.clip(wa, 0, 255).astype(np.uint8)).save('water.png')
ch = g * .55 + tc * .15; loss = site | (stressed[pid] & fields); gain = (ptype[pid] == 1) & (vig[pid] > .7) & fields
ch[loss] = ch[loss] * .3 + np.array([226, 83, 26]) * .7; ch[gain] = ch[gain] * .35 + np.array([63, 185, 122]) * .65
Image.fromarray(np.clip(ch, 0, 255).astype(np.uint8)).save('change.png')
cl = fbm(6, 3, 77); cl = np.clip((cl - .56) * 4, 0, 1) ** 1.3
Image.fromarray((cl * 255).astype(np.uint8)).save('cloud.png')
Image.fromarray(tc).resize((1400, 800)).save('prev_tc.jpg', quality=85)
Image.fromarray(nv.astype(np.uint8)).resize((1400, 800)).save('prev_nd.jpg', quality=85)
print('ok', round(MPP, 2), 'm/px', npar, 'parcels', int(glass.sum() * MPP * MPP / 1e4), 'ha glass')
