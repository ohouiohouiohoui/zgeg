"""Rendu isométrique (vu depuis l'île du joueur) pour contrôler la ville."""
import re
from PIL import Image, ImageDraw
from .voxel import parse

C = dict(grass_block='6fa046', dirt='866043', coarse_dirt='775539', dirt_path='947a41', sand='dbcfa3', water='3f76c4',
 stone='7d7d7d', cobblestone='7a7a7a', mossy_cobblestone='6b7a58', stone_bricks='7a7a79', gravel='837f7e', andesite='888889',
 polished_andesite='848786', smooth_stone='9e9e9e', packed_mud='8e6b50', mud_bricks='89684f', bone_block='e5e2cf', hay_block='a68b0c',
 oak='a2834f', spruce='725430', dark_oak='432b14', birch='c0af79', acacia='a85a32', mangrove='753630', cherry='e2b2ac', jungle='a07350',
 leaves='4f7f2c', cherry_leaves='e5add0', short_grass='6fa046', wheat='b9a339', farmland='51331a', quartz='ebe5de', calcite='dfe0dc', sandstone='d8cb9b',
 terracotta='985e43', bricks='966153', brick='966153', copper='c06b4f', oxidized='52a284', iron_block='dcdcdc', iron_bars='888a88',
 deepslate='505052', blackstone='2a2329', glass='b5d9e6', sea_lantern='c4e0d6', glowstone='d6a95c', lantern='f0b050', campfire='e8842c',
 torch='ffd84a', prismarine='63a99b', dark_prismarine='335b4b', gold_block='f6d03d', purpur='a97da9', end_rod='f5efe0', amethyst_block='8561bf',
 beacon='76ddd8', diorite='bcbcbc', granite='956755', tuff='6c6d66', brass_casing='c9a04e', copper_casing='b8704f', andesite_casing='9a937c',
 railway_casing='3f4148', industrial_iron_block='5a5f63', framed_glass='a9d3dc', weathered='6c987e', chain='3a3f4b', barrel='866439',
 redstone_lamp='e0a860', bookshelf='8a6b3f', lily_pad='3a7a2a', poppy='d03020', dandelion='f0d030', cornflower='4668d0', mushroom='b02020',
 bedrock='333333', clay='a1a6b3', sugar_cane='90c060', shroomlight='f09a48', mushroom_stem='cbc4b9', decorated_pot='8f4a35', lightning_rod='c06b4f', daylight_detector='30405c', redstone_block='b01808')
DYE = dict(white='d8dde0', light_gray='8a8a84', gray='404448', black='15161b', brown='6b4327', red='9a2622', orange='e06400', yellow='f0b017',
 lime='63ab1a', green='4a5b25', cyan='167a8a', light_blue='2b8dc9', blue='2e3090', purple='68219e', magenta='ab30a0', pink='d8688f')
_c = {}


def color(b):
    if b in _c:
        return _c[b]
    n = parse(b)[0].split(':')[1]
    col = None
    m = re.match('(' + '|'.join(sorted(DYE, key=len, reverse=True)) + ')_(wool|concrete|terracotta|stained_glass|carpet|stained_glass_pane|banner)', n)
    if m:
        col = DYE[m[1]]
        if m[2] == 'terracotta':
            t = C['terracotta']; f = {'white': 'd1b1a1', 'orange': 'a15325', 'yellow': 'ba8523', 'brown': '4d3323', 'red': '8f3d2e'}
            col = f.get(m[1], t)
    elif 'leaves' in n:
        col = C['cherry_leaves'] if 'cherry' in n else C['leaves']
    elif n in C:
        col = C[n]
    else:
        for k in sorted(C, key=len, reverse=True):
            if k in n:
                col = C[k]; break
    if col is None:
        print('couleur inconnue', n); col = 'ff00ff'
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
