"""Cut the marketing images (services, industries, comparison slider) from the rendered layers.
Run after render.py, from the tools folder."""
from PIL import Image

L = {k: Image.open(k + '.png').convert('RGB') for k in ['tc', 'ndvi', 'water', 'change']}
OUT = '../media/'


def crop(layer, cx, cy, w, h, name, size):
    im = L[layer].crop((cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2)).resize(size, Image.LANCZOS)
    im.save(OUT + name, quality=80, optimize=True)


# comparison slider: the same window in all four layers
for k, name in [('tc', 'tc'), ('ndvi', 'ndvi'), ('water', 'water'), ('change', 'change')]:
    crop(k, 1150, 760, 1500, 940, f'cmp-{name}.jpg', (1500, 940))

crop('change', 1364, 360, 900, 600, 'svc-analysis.jpg', (1200, 800))
crop('ndvi', 760, 620, 900, 600, 'svc-dashboards.jpg', (1200, 800))
L['water'].crop((1050, 500, 1950, 1100)).resize((1200, 800), Image.LANCZOS).save(OUT + 'svc-apps.jpg', quality=80, optimize=True)
crop('tc', 700, 700, 900, 600, 'use-crops.jpg', (1200, 800))
crop('tc', 1700, 1150, 1050, 700, 'use-coast.jpg', (1200, 800))
crop('tc', 1411, 688, 700, 466, 'use-urban.jpg', (1200, 800))
crop('change', 900, 1000, 900, 600, 'use-risk.jpg', (1200, 800))
print('ok')
