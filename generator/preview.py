"""Rendu isométrique (vu depuis l'île du joueur) pour contrôler la ville."""
import json, pathlib, re
from PIL import Image, ImageDraw
from .voxel import parse

# couleur moyenne des vraies textures du jeu
C = json.loads((pathlib.Path(__file__).parent / 'couleurs.json').read_text())
_c = {}


def color(b):
    if b in _c:
        return _c[b]
    ns, n = parse(b)[0].split(':'); ns = 'create:' if ns == 'create' else ''; n = n.removeprefix('waxed_')
    base = re.sub('_(stairs|slab|wall|fence|pane|trapdoor|door|carpet|wood|banner|button)$', '', n).replace('smooth_quartz', 'quartz_block').replace('_wall', '')
    alt = {'water': 'water_still', 'grass_block': 'grass_block_top', 'snow_block': 'snow', 'glass': 'glass'}
    col = next((C[ns + k] for k in (alt.get(n, n), base, base + '_planks', base + '_log', base + 's', base + '_top', n + '_top', n + '_side', base + '_side', base + '_block', base + '_block_side', base + '_concrete', base + '_wool', base.removeprefix('smooth_') + '_top',
                n + '_stage7', n + '_moist', n + '_front', n + '_log', base.replace('stripped_', '') + '_log', n + '0', n + '_bottom') if ns + k in C), {'water': '3f76c4', 'campfire': 'e8842c', 'wall_torch': 'ffd84a'}.get(n))
    if col is None:
        print('couleur inconnue', n); col = '9a9a9a'
    c = tuple(int(col[i:i + 2], 16) for i in (0, 2, 4))
    _c[b] = (c, tuple(int(v * .62) for v in c), tuple(int(v * .82) for v in c))
    return _c[b]


def render(grid, path, s=5, top=80, sea=True, pad=30, bounds=None):
    """Caméra au sud-ouest : on voit le dessus, la face ouest et la face sud."""
    xs = [p[0] for p in grid]; zs = [p[2] for p in grid]
    x0, x1, z0, z1 = bounds or (min(xs) - 6, max(xs) + 6, min(zs) - 6, max(zs) + 6)
    W = int((x1 - x0 + z1 - z0) * s + 2 * pad); H = int((x1 - x0 + z1 - z0) * s / 2 + top * s * 1.1 + 2 * pad)
    im = Image.new('RGB', (W, H), '#bfe0f5'); dr = ImageDraw.Draw(im)
    X = lambda x, z: (x - x0 + z - z0) * s + pad
    Y = lambda x, y, z: (z - z0 + x1 - x) * s / 2 - y * s * 1.1 + top * s * 1.1 + pad
    poly = [(X(a, c), Y(a, -.9, c)) for a, c in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    if sea:
        dr.polygon(poly, fill='#3f76c4')
    solid = lambda p: p in grid and not re.search('glass|slab|stairs|fence|wall|rod|torch|lantern|carpet|campfire|path|chain|bars|wheat|poppy|dand|corn|pane', grid[p])
    for (x, y, z) in sorted((p for p in grid if p[1] >= -1), key=lambda p: (p[2] - p[0], p[1])):
        b = grid[x, y, z]
        t, w, so = (not solid((x, y + 1, z))), (not solid((x - 1, y, z))), (not solid((x, y, z + 1)))
        if not (t or w or so):
            continue
        ct, cw, cs = color(b)
        h, lo, m = 1, 0, 0
        if '_slab' in b: h, lo = (1, .5) if 'type=top' in b else (.5, 0)
        elif 'carpet' in b or 'lily' in b: h = .1
        elif re.search('fence|bars|chain|rod|torch|_wall|pane|poppy|dand|corn', b): m = .3
        a, a2, c, c2 = x + m, x + 1 - m, z + m, z + 1 - m
        if t: dr.polygon([(X(a, c), Y(a, y + h, c)), (X(a2, c), Y(a2, y + h, c)), (X(a2, c2), Y(a2, y + h, c2)), (X(a, c2), Y(a, y + h, c2))], fill=ct)
        if w: dr.polygon([(X(a, c), Y(a, y + h, c)), (X(a, c2), Y(a, y + h, c2)), (X(a, c2), Y(a, y + lo, c2)), (X(a, c), Y(a, y + lo, c))], fill=cs)
        if so: dr.polygon([(X(a, c2), Y(a, y + h, c2)), (X(a2, c2), Y(a2, y + h, c2)), (X(a2, c2), Y(a2, y + lo, c2)), (X(a, c2), Y(a, y + lo, c2))], fill=cw)
    im.save(path)
    return im
