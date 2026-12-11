"""Cut the site's section images from the Guernsey layers (run after gsy.py)."""
import numpy as np, os
from PIL import Image
OUT = os.environ.get('MEDIA_DIR', '../site/media/')
d = np.load('land.npz'); LON0, LAT0, LON1, LAT1 = d['bounds']; H, W = d['land'].shape
X = lambda lon: int((lon - LON0) / (LON1 - LON0) * W); Y = lambda lat: int((LAT1 - lat) / (LAT1 - LAT0) * H)
L = {k: Image.open(k + '.png').convert('RGB') for k in ['tc', 'ndvi', 'water', 'change']}
def crop(layer, cx, cy, w, h, name, size):
    L[layer].crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)).resize(size, Image.LANCZOS).save(OUT + name, quality=82, optimize=True)
for k in L: crop(k, 1000, 735, 1500, 940, f'cmp-{k}.jpg', (1500, 940))
crop('change', X(-2.545), Y(49.478), 900, 600, 'svc-analysis.jpg', (1200, 800))
crop('ndvi', X(-2.625), Y(49.447), 900, 600, 'svc-dashboards.jpg', (1200, 800))
crop('water', X(-2.50), Y(49.462), 1200, 800, 'svc-apps.jpg', (1200, 800))
crop('tc', X(-2.592), Y(49.462), 700, 466, 'use-crops.jpg', (1200, 800))
crop('tc', X(-2.652), Y(49.458), 1050, 700, 'use-coast.jpg', (1200, 800))
crop('tc', X(-2.536), Y(49.462), 640, 426, 'use-urban.jpg', (1200, 800))
crop('change', X(-2.60), Y(49.442), 900, 600, 'use-risk.jpg', (1200, 800))
print('ok')
