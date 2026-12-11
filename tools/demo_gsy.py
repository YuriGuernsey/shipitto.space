"""Monthly demo imagery and field data for the Guernsey crop-health dashboard (project 017).
Needs land.npz and tc.png from gsy.py. Writes ../site/media/demo/*."""
import numpy as np, json, os
from scipy import ndimage
from PIL import Image

OUTD = os.environ.get('DEMO_DIR', '../site/media/demo/'); os.makedirs(OUTD, exist_ok=True)
d = np.load('land.npz'); g = {k: d[k] for k in d.files}
MPP = float(g['mpp']); LON0, LAT0, LON1, LAT1 = g['bounds']
tc = np.asarray(Image.open('tc.png')).astype(np.float32)
H0, W0 = g['land'].shape
X0, Y0, WW, HH = 150, 235, 1750, 1000     # window over Guernsey
OW, OH = 1400, 800
sl = (slice(Y0, Y0 + HH), slice(X0, X0 + WW))
L = {k: g[k][sl] for k in ['pid', 'land', 'forest', 'town', 'road', 'res', 'site', 'hedge', 'glass', 'derelict', 'houses', 'runway', 'airfield', 'apron', 'common', 'cliffheath', 'beach', 'reef', 'fields']}
pid = L['pid']; ptype = g['ptype']; vig = g['vig']; stressed = g['stressed']
base = tc[sl]; lum = base.mean(-1); detail = (lum / (ndimage.gaussian_filter(lum, 6) + 1))[..., None]
rng = np.random.default_rng(5)
M = 12; MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
CROP = ['Grass (dairy)', 'Maize', 'Winter cereal', 'Hay meadow', 'Vegetables']
CURVE = {0: [.62, .62, .66, .74, .8, .76, .64, .6, .68, .72, .68, .64],
         1: [.15, .14, .15, .18, .22, .42, .72, .84, .8, .4, .18, .16],
         2: [.4, .44, .58, .72, .82, .78, .5, .22, .2, .28, .34, .38],
         3: [.55, .56, .64, .76, .84, .4, .5, .62, .66, .64, .6, .56],
         4: [.3, .28, .3, .38, .55, .7, .74, .6, .45, .4, .35, .32]}
STRESS = {0: (6, 7), 1: (6, 7), 2: (4, 5)}   # months (0-based) where drought stress shows, per crop


def curve(t, m, v, s):
    c = CURVE[t][m] + (v - .5) * .08
    if s and t in STRESS and STRESS[t][0] <= m <= STRESS[t][1]: c *= .6
    return float(np.clip(c, 0, 1))


pnd = np.array([[curve(int(ptype[i]), m, vig[i], stressed[i]) for m in range(M)] for i in range(pid.max() + 1)], np.float32)
fmask = L['fields']
ids, cnt = np.unique(pid[fmask], return_counts=True)
keep = ids[cnt >= 55]
area_px = MPP * MPP / 1e4
PARISH = [('St Peter Port', 49.4565, -2.5395), ('St Sampson', 49.4805, -2.518), ('Vale', 49.495, -2.535), ('Castel', 49.465, -2.585), ('St Saviour', 49.448, -2.622),
          ('St Pierre du Bois', 49.437, -2.655), ('Torteval', 49.425, -2.668), ('Forest', 49.43, -2.6), ('St Andrew', 49.446, -2.565), ('St Martin', 49.431, -2.553)]
lonp = lambda x: LON0 + (x + X0) / W0 * (LON1 - LON0)
latp = lambda y: LAT1 - (y + Y0) / H0 * (LAT1 - LAT0)
com = ndimage.center_of_mass(fmask, pid, keep)
areas = ndimage.sum(fmask, pid, keep)
fields = []
for k, i in enumerate(keep):
    a = float(areas[k]) * area_px
    if a < .5: continue
    cy, cx = com[k]; lo, la = lonp(cx), latp(cy)
    if lo > -2.49: continue   # Guernsey only
    par = min(PARISH, key=lambda p: (p[1] - la) ** 2 + ((p[2] - lo) * .65) ** 2)[0]
    t = int(ptype[i])
    fields.append(dict(id=int(i), name=f'Field {len(fields) + 1:03d}', parish=par, crop=CROP[t], ha=round(a, 1),
                       ndvi=[round(float(v), 2) for v in pnd[i]], stress=[bool(stressed[i] and t in STRESS and STRESS[t][0] <= m <= STRESS[t][1]) for m in range(M)]))
lut = np.zeros(pid.max() + 1, np.int32)
for n, f in enumerate(fields): lut[f['id']] = n + 1
idx = np.where(fmask, lut[pid], 0)
sa = np.asarray(Image.fromarray(idx.astype(np.int32)).resize((OW, OH), Image.NEAREST))
Image.fromarray(np.stack([sa % 256, sa // 256, np.zeros_like(sa)], -1).astype(np.uint8)).save(OUTD + 'ids.png')

fb = ndimage.gaussian_filter(rng.random(pid.shape), 3); fb = (fb - fb.mean()) / fb.std()
CLOUD = [38, 31, 22, 14, 9, 6, 8, 11, 17, 26, 34, 41]


def fb2(seed):
    r = np.random.default_rng(seed); o = np.zeros((HH, WW)); a = 1; t = 0
    for gy, gx in [(6, 10), (12, 20), (24, 40), (48, 80), (96, 160)]:
        gg = r.random((gy + 2, gx + 2)); o += a * ndimage.zoom(gg, (HH / gy, WW / gx), order=3)[:HH, :WW]; t += a; a *= .55
    return o / t


cn = [fb2(100 + m) for m in range(M)]
R = np.array([[165, 0, 38], [244, 109, 67], [254, 224, 139], [166, 217, 106], [26, 152, 80], [0, 104, 55]], float)


def rampc(v):
    f = np.clip((v + .05) / .95, 0, 1) * (len(R) - 1); k = np.minimum(f.astype(int), len(R) - 2); t = (f - k)[..., None]
    return R[k] * (1 - t) + R[k + 1] * t


land = L['land']; res = L['res']; site = L['site']
GRASSY = L['common'] | L['airfield'] | (L['hedge'] & land & ~L['town'])
SEAS = [.82, .82, .88, .97, 1.03, 1.0, .9, .86, .9, .94, .9, .84]   # grass greenness through the year
ND, RW = [], []
for m in range(M):
    nd = pnd[:, m][pid] + fb * .025
    nd[L['forest']] = (.42 + .42 * np.sin(max(0, m - 2) / 9 * np.pi)) + fb[L['forest']] * .05
    nd[GRASSY] = .66 * SEAS[m] + fb[GRASSY] * .03
    nd[L['cliffheath']] = .46 * SEAS[m] + fb[L['cliffheath']] * .06
    nd[L['town']] = np.clip(.16 + fb[L['town']] * .05, .06, .35); nd[L['houses']] = .22; nd[L['road']] = .07
    nd[L['glass']] = .05; nd[L['derelict']] = .22 * SEAS[m]; nd[L['runway'] | L['apron']] = .03; nd[L['beach']] = .02
    nd[site] = .66 if m < 4 else (.25 if m < 5 else .05)
    shrink = [0, 0, 0, 1, 2, 4, 6, 7, 6, 4, 2, 0][m]
    rw = ndimage.binary_erosion(res, iterations=shrink) if shrink else res
    wet = (~land) | rw
    nd[res & ~rw] = .1; nd[wet] = -.3
    ND.append(nd.astype(np.float32)); RW.append(rw)

stats = []
hatch = ((np.add.outer(np.arange(HH), np.arange(WW)) // 6) % 2 == 0)
for m in range(M):
    nd = ND[m]; rw = RW[m]; wet = (~land) | rw
    v = np.clip(nd, 0, 1)[..., None]
    bare = np.array([140, 118, 90.]); grn = np.array([66, 104, 54.])
    col = bare * (1 - np.clip(v / .8, 0, 1)) + grn * np.clip(v / .8, 0, 1)
    t = ptype[pid]; F = L['fields']
    if m in (6,): col[(t == 2) & F] = [200, 178, 112]
    if m in (5,): col[(t == 3) & F] = col[(t == 3) & F] * .5 + np.array([176, 170, 110.]) * .5
    col = col * detail
    keepbase = ~F & ~L['forest'] & ~GRASSY & ~L['cliffheath'] & ~site
    col[keepbase] = base[keepbase]
    sea_tint = np.clip(v, 0, 1)
    col[L['forest']] = np.array([34, 56, 36.]) + np.array([26, 30, 14.]) * np.clip(nd[L['forest']], 0, 1)[..., None] + fb[L['forest']][..., None] * 6
    col[GRASSY] = base[GRASSY] * (.82 + .2 * SEAS[m])
    col[L['cliffheath']] = base[L['cliffheath']] * (.85 + .18 * SEAS[m])
    col[res & ~rw] = np.array([150, 136, 104.]) * detail[res & ~rw]
    col[site] = (np.array([96, 130, 70.]) if m < 4 else np.array([176, 154, 128.])) * detail[site]
    if m in (11, 0, 1): col[land] = col[land] * .9 + np.array([150, 150, 140.]) * .1
    cmask = cn[m] > np.quantile(cn[m], 1 - CLOUD[m] / 100 * .6)
    ca = ndimage.gaussian_filter(cmask.astype(float), 5)
    tcm = col * (1 - ca[..., None] * .85) + np.array([238, 240, 244.]) * ca[..., None] * .85
    Image.fromarray(np.clip(tcm, 0, 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS).save(OUTD + f'tc-{m:02d}.webp', quality=74)
    nv = rampc(nd); nv[wet] = [16, 26, 44]; cm = ca > .35
    nv[cm] = np.where(hatch[cm][..., None], [70, 74, 84], [54, 58, 66])
    Image.fromarray(nv.astype(np.uint8)).resize((OW, OH), Image.LANCZOS).save(OUTD + f'nd-{m:02d}.webp', quality=76)
    gray = base.mean(-1, keepdims=True)
    wa = np.array([18, 22, 30.]) + gray * .16; wa[wet] = [40, 150, 210]; wa[res & ~rw] = [120, 90, 50]
    Image.fromarray(np.clip(wa, 0, 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS).save(OUTD + f'wa-{m:02d}.webp', quality=76)
    dd = nd - ND[(m - 1) % M]; gch = gray * .45; a = np.clip(np.abs(dd) / .45, 0, 1)[..., None]
    ch = np.where((dd < 0)[..., None], gch * (1 - a) + np.array([226, 83, 26.]) * a, gch * (1 - a) + np.array([63, 185, 122.]) * a)
    ch[wet] = gch[wet] * .6
    Image.fromarray(np.clip(ch, 0, 255).astype(np.uint8)).resize((OW, OH), Image.LANCZOS).save(OUTD + f'ch-{m:02d}.webp', quality=76)
    fv = np.array([f['ndvi'][m] for f in fields]); fa = np.array([f['ha'] for f in fields])
    stats.append(dict(mean=round(float((fv * fa).sum() / fa.sum()), 3), healthy=round(float(fa[fv >= .5].sum() / fa.sum()), 3),
                      stressed_ha=round(float(sum(f['ha'] for f in fields if f['stress'][m])), 1), water_ha=round(float(rw.sum() * area_px), 1),
                      changed_ha=round(float((np.abs(dd) > .25)[land].sum() * area_px), 0), cloud=CLOUD[m]))
    print(m, stats[-1])
farm = round(sum(f['ha'] for f in fields), 0)
PAR = sorted({f['parish'] for f in fields}); CR = CROP
compact = [[f['name'][6:], PAR.index(f['parish']), CR.index(f['crop']), f['ha'], [int(round(v * 100)) for v in f['ndvi']], ''.join('1' if b else '0' for b in f['stress'])] for f in fields]
json.dump(dict(months=MON, parishes=PAR, crops=CR, f=compact, stats=stats, farm_ha=farm, site_ha=round(float(site.sum() * area_px), 1), w=OW, h=OH,
               px_m=round(MPP * WW / OW, 1)), open(OUTD + 'data.json', 'w'), separators=(',', ':'))
print(len(fields), 'fields', farm, 'ha', 'site', round(float(site.sum() * area_px), 1), 'ha')
