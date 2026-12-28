"""La ville voisine : 8 âges × 5 étapes (4 quartiers + centre)."""
import math, random
import numpy as np
from .voxel import Grid

AGES = ['Préhistoire', 'Âge du bronze', 'Antiquité', 'Moyen Âge', 'Renaissance',
        'Révolution industrielle', 'Époque moderne', 'Âge futuriste']
R = random.Random


# --- petits éléments -------------------------------------------------------
def tree(g, x, z, rng, kind='oak', h=None, y=1):
    h = h or rng.randint(4, 6)
    leaf = f'{kind}_leaves[persistent=true]'
    for dy, r in ((-2, 2.2), (-1, 2.4), (0, 1.7), (1, 1)):
        g.disc(x, y + h + dy, z, r, leaf)
    g.box(x, y, z, x, y + h - 1, z, f'{kind}_log[axis=y]')
    g.put(x, y - 1, z, 'dirt')


def door(g, x, z, kind='oak', y=1):
    for i, h in enumerate(('lower', 'upper')):
        g.put(x, y + i, z, f'{kind}_door[facing=north,half={h},hinge=left,open=false]')


def lamp(g, x, z, post='oak_fence', head='lantern[hanging=false]', h=3, y=1):
    g.box(x, y, z, x, y + h - 1, z, post)
    g.put(x, y + h, z, head)


def floor(g, w, d, b):
    g.box(0, 0, 0, w - 1, 0, d - 1, b)


def flowers(g, x0, z0, x1, z1, rng, p=.35):
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            g.put(x, 0, z, 'grass_block')
            if rng.random() < p:
                g.put(x, 1, z, rng.choice(['poppy', 'dandelion', 'cornflower']))


# --- 1. Préhistoire --------------------------------------------------------
def hut(w, d, r):
    g = Grid(); c, e = w // 2, d // 2; m = r.choice(['brown_wool', 'brown_terracotta', 'hay_block[axis=y]'])
    g.disc(c, 0, e, 4, 'coarse_dirt')
    for y, q in enumerate((4, 4, 3, 3, 2, 1), 1):
        g.disc(c, y, e, q, m, q - 1)
    for a, b in ((1, 0), (-1, 0), (0, -1)):
        for y, q in enumerate((4, 4, 3, 3, 2, 1, 0), 1):
            g.put(c + a * q, y, e + b * q, 'stripped_spruce_log[axis=y]')
    g.put(c, 7, e, 'spruce_fence')
    g.box(c, 1, e + 3, c, 2, e + 4, None)
    g.put(c, 1, e, 'campfire[lit=true]')
    return g


def tipi(w, d, r):
    g = Grid(); a, m = 2, r.choice(['white_wool', 'orange_terracotta', 'brown_wool'])
    for k in range(4):
        for z in range(2, d - 4):
            g.put(w // 2 - 3 + k, 1 + k, z, m); g.put(w // 2 + 3 - k, 1 + k, z, m)
    for z in (2, d - 5):
        g.put(w // 2, 5, z, 'spruce_fence'); g.put(w // 2, 4, z, 'stripped_spruce_log[axis=z]')
    g.box(w // 2 - 1, 0, d - 3, w // 2 + 1, 0, d - 1, 'coarse_dirt')
    g.put(w // 2, 1, d - 2, 'campfire[lit=true]')
    return g


def bones(w, d, r):
    g = Grid(); c = w // 2
    g.box(c, 1, 1, c, 1, d - 3, 'bone_block[axis=z]')
    for z in range(2, d - 4, 2):
        for s in (-1, 1):
            g.put(c + s, 1, z, 'bone_block[axis=x]'); g.box(c + 2 * s, 1, z, c + 2 * s, 3, z, 'bone_block[axis=y]')
            g.put(c + s, 4, z, 'bone_block[axis=x]')
    g.box(c - 1, 1, d - 3, c + 1, 3, d - 2, 'bone_block[axis=y]')
    return g


def grove(kind='oak', under=None):
    def f(w, d, r):
        g = Grid()
        for x, z in ((2, 2), (w - 3, 4), (3, d - 4), (w - 3, d - 3)):
            if r.random() < .8:
                tree(g, x, z, r, kind)
        for _ in range(8):
            x, z = r.randrange(w), r.randrange(d)
            if (x, 1, z) not in g:
                g.put(x, 1, z, under or r.choice(['poppy', 'dandelion', 'cornflower']))
        return g
    return f


# --- 2. Bronze -------------------------------------------------------------
def mudhouse(w, d, r):
    g = Grid(); h = r.randint(4, 5); a = 1; m = r.choice(['mud_bricks', 'packed_mud'])
    floor(g, w, d, 'packed_mud')
    x0, z0, x1, z1 = 1, 1, w - 2, d - 4
    g.walls(x0, 1, z0, x1, h, z1, m); g.box(x0, h, z0, x1, h, z1, 'packed_mud')
    g.walls(x0, h + 1, z0, x1, h + 1, z1, 'mud_brick_wall')
    for x in range(x0 + 1, x1, 2):
        g.put(x, h - 1, z1 + 1, 'stripped_oak_log[axis=z]')
    if r.random() < .65 and w > 8:
        g.walls(x0, h + 1, z0, x0 + 5, h + 4, z0 + 5, m); g.box(x0, h + 4, z0, x0 + 5, h + 4, z0 + 5, 'packed_mud')
        g.put(x0 + 3, h + 2, z0 + 5, None); g.put(x0 + 3, h + 1, z0 + 5, None)
    door(g, w // 2, z1); g.put(w // 2 - 2, 3, z1, None); g.put(w // 2 + 2, 3, z1, None)
    g.put(w // 2, 1, 3, 'lantern[hanging=false]')
    for x in range(1, w - 1, 3):
        g.put(x, 1, d - 2, r.choice(['barrel[facing=up]', 'hay_block[axis=y]', 'decorated_pot']))
    return g


def granary(w, d, r):
    g = Grid(); floor(g, w, d, 'packed_mud'); c, e = w // 2, d // 2
    g.tube(c, 1, 5, e, 4, 'mud_bricks'); g.dome(c, 6, e, 4, 'packed_mud', 3); g.put(c, 10, e, 'hay_block[axis=y]')
    g.box(c, 1, e + 4, c, 2, e + 4, None); g.put(c, 1, e, 'hay_block[axis=y]'); g.put(c, 2, e, 'lantern[hanging=false]')
    return g


def farm(w, d, r):
    g = Grid()
    for x in range(1, w - 1):
        for z in range(1, d - 1):
            if x % 5 == 2:
                g.put(x, 0, z, 'water')
            else:
                g.put(x, 0, z, 'farmland[moisture=7]'); g.put(x, 1, z, 'wheat[age=7]')
    return g


def market(cols, post='oak_fence', ground='packed_mud'):
    def f(w, d, r):
        g = Grid(); floor(g, w, d, ground)
        for x in range(1, w - 3, 5):
            for z in range(1, d - 3, 5):
                c = r.choice(cols)
                for a, b in ((0, 0), (3, 0), (0, 2), (3, 2)):
                    g.box(x + a, 1, z + b, x + a, 2, z + b, post)
                for a in range(4):
                    g.box(x + a, 3, z, x + a, 3, z + 2, f'{c}_wool' if a % 2 else 'white_wool')
                g.put(x + 1, 1, z + 1, 'barrel[facing=up]'); g.put(x + 2, 1, z + 1, 'lantern[hanging=false]')
        return g
    return f


# --- 3. Antiquité ----------------------------------------------------------
def villa(w, d, r):
    g = Grid(); floor(g, w, d, 'smooth_sandstone'); h = r.randint(4, 6); m = r.choice(['smooth_sandstone', 'calcite', 'white_terracotta'])
    x1, z1 = w - 1, d - 4
    g.walls(1, 1, 1, x1 - 1, h, z1, m)
    g.walls(1, 1, 1, x1 - 1, 1, z1, 'red_terracotta')
    for x in range(1, w - 1, 2):
        g.box(x, 1, d - 2, x, h, d - 2, 'quartz_pillar[axis=y]')
    g.box(1, h + 1, 1, x1 - 1, h + 1, d - 2, 'smooth_quartz'); g.gable(1, h + 2, 1, x1 - 1, d - 2, 'brick', m)
    door(g, w // 2, z1, 'birch')
    for x in range(3, w - 3, 3):
        g.put(x, 3, 1, 'glass')
    g.put(w // 2, 1, 4, 'lantern[hanging=false]')
    return g


def temple(w, d, r):
    g = Grid(); g.box(0, 0, 0, w - 1, 1, d - 1, 'smooth_quartz'); h = 7
    for x in range(0, w):
        for z in range(0, d):
            if (x in (0, w - 1) and z % 2 == 0) or (z in (0, d - 1) and x % 2 == 0):
                g.box(x, 2, z, x, h, z, 'quartz_pillar[axis=y]')
    g.walls(2, 2, 2, w - 3, h, d - 3, 'calcite'); g.box(w // 2, 2, d - 3, w // 2, 4, d - 3, None)
    g.put(w // 2, 2, 4, 'gold_block'); g.put(w // 2, 3, 4, 'lantern[hanging=false]')
    g.box(0, h + 1, 0, w - 1, h + 1, d - 1, 'chiseled_quartz_block')
    t = Grid(); t.gable(0, h + 2, 0, d - 1, w - 1, 'quartz', 'smooth_quartz'); g.stamp(t, 0, 0, d, w, 1)
    g.box(w // 2 - 1, 1, d - 1, w // 2 + 1, 1, d - 1, 'quartz_stairs[facing=north,half=bottom]')
    return g


def baths(w, d, r):
    g = Grid(); floor(g, w, d, 'smooth_quartz'); g.box(2, 0, 2, w - 3, 0, d - 3, 'water')
    for x in (0, w - 1):
        for z in range(0, d, 3):
            g.box(x, 1, z, x, 4, z, 'quartz_pillar[axis=y]')
        g.box(x, 5, 0, x, 5, d - 1, 'smooth_quartz')
    for x in range(0, w, 4):
        g.box(x, 1, 0, x, 4, 0, 'quartz_pillar[axis=y]')
    g.box(0, 5, 0, w - 1, 5, 0, 'smooth_quartz'); g.put(w // 2, 0, d // 2, 'sea_lantern')
    return g


# --- 4. Moyen Âge ----------------------------------------------------------
def timber(w, d, r):
    g = Grid(); floor(g, w, d, 'cobblestone'); wall = r.choice(['white_terracotta', 'calcite', 'mushroom_stem', 'yellow_terracotta'])
    log = r.choice(['dark_oak', 'spruce']); x0, x1, z0, z1, h = 1, w - 2, 2, d - 4, r.choice([6, 6, 9])
    g.walls(x0, 1, z0, x1, 3, z1, 'cobblestone')
    g.walls(x0, 4, z0, x1, h, z1, wall)
    for y in range(4, h + 1, 3):
        g.walls(x0, y, z0, x1, y, z1, f'stripped_{log}_log[axis=x]')
        g.box(x0, y, z0 + 1, x0, y, z1 - 1, f'stripped_{log}_log[axis=z]'); g.box(x1, y, z0 + 1, x1, y, z1 - 1, f'stripped_{log}_log[axis=z]')
        g.box(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, f'{log}_planks')
        for x in range(x0 + 2, x1 - 1, 3):
            g.put(x, y + 2, z0, 'glass_pane'); g.put(x, y + 2, z1, 'glass_pane')
    for x in {x0, x1, w // 2 if h > 6 else x0}:
        for z in (z0, z1):
            g.box(x, 1, z, x, h, z, f'stripped_{log}_log[axis=y]')
    top = g.gable(x0, h + 1, z0, x1, z1, r.choice(['dark_oak', 'spruce', 'mangrove']), wall, 1)
    door(g, w // 2 + 1 if h > 6 else w // 2, z1, 'spruce'); g.put(x0 + 2, 1, z0 + 2, 'lantern[hanging=false]')
    g.box(x1 - 1, 1, z0 + 1, x1 - 1, top, z0 + 1, 'bricks'); g.put(x1 - 1, top + 1, z0 + 1, 'campfire[lit=true]')
    lamp(g, 0, d - 1, 'spruce_fence')
    return g


def church(w, d, r):
    g = Grid(); floor(g, w, d, 'stone_bricks'); x0, x1 = 1, w - 2; h = 7
    n = Grid(); n.walls(0, 1, 0, d - 5, h, x1 - x0, 'stone_bricks')
    for x in range(2, d - 6, 3):
        for z in (0, x1 - x0):
            n.box(x, 3, z, x, 6, z, r.choice(['blue', 'red', 'yellow']) + '_stained_glass')
    n.gable(0, h + 1, 0, d - 5, x1 - x0, 'dark_oak', 'stone_bricks'); g.stamp(n, x0, 0, d - 4, x1 - x0 + 1, 1)
    c = w // 2
    g.walls(c - 2, 1, d - 6, c + 2, 16, d - 2, 'stone_bricks'); g.box(c - 1, 13, d - 6, c + 1, 15, d - 2, None)
    g.box(c - 2, 12, d - 6, c + 2, 12, d - 2, 'stone_bricks'); g.put(c, 13, d - 4, 'gold_block')
    top = g.hip(c - 2, 17, d - 6, c + 2, d - 2, 'dark_oak'); g.box(c, 19, d - 4, c, 21, d - 4, 'cobblestone_wall')
    door(g, c, d - 2, 'dark_oak'); g.box(c, 1, d - 6, c, 3, d - 6, None); g.put(c, 1, 3, 'gold_block'); g.put(c, 2, 3, 'lantern[hanging=false]')
    return g


def windmill(w, d, r):
    g = Grid(); c, e = w // 2, d // 2 - 1
    g.tube(c, 1, 5, e, 3, 'cobblestone'); g.tube(c, 6, 10, e, 3, 'white_terracotta')
    for y, q in ((11, 3), (12, 2), (13, 1), (14, 0)):
        g.disc(c, y, e, q, 'spruce_planks')
    z = e + 4
    g.put(c, 9, z, 'stripped_spruce_log[axis=z]')
    for k in range(1, 6):
        for s, t in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            if 0 <= c + s * k < w:
                g.put(c + s * k, 9 + t * k, z, 'spruce_fence' if k % 2 else 'white_wool')
    door(g, c, e + 3, 'spruce'); g.put(c, 1, e, 'lantern[hanging=false]')
    return g


def watchtower(w, d, r):
    g = Grid(); c, e = w // 2, d // 2
    floor(g, w, d, 'cobblestone'); g.walls(c - 3, 1, e - 3, c + 3, 13, e + 3, 'stone_bricks')
    g.box(c - 4, 13, e - 4, c + 4, 13, e + 4, 'cobblestone')
    for x in range(-4, 5):
        for z in range(-4, 5):
            if max(abs(x), abs(z)) == 4 and (x + z) % 2 == 0:
                g.put(c + x, 14, e + z, 'cobblestone')
    for k in (4, 8):
        g.box(c, k, e + 3, c, k + 1, e + 3, 'iron_bars')
    door(g, c, e + 3, 'spruce'); g.put(c, 14, e, 'campfire[lit=true]'); g.put(c, 1, e, 'lantern[hanging=false]')
    return g


# --- 5. Renaissance --------------------------------------------------------
def townhouse(w, d, r):
    g = Grid(); floor(g, w, d, 'polished_andesite'); wall = r.choice(['orange_terracotta', 'yellow_terracotta', 'white_terracotta', 'pink_terracotta', 'bricks'])
    n = r.choice([2, 3, 3]); x0, x1, z0, z1 = 0, w - 1, 1, d - 3; h = n * 4 + 1
    g.walls(x0, 1, z0, x1, h, z1, wall)
    for y in [1] + list(range(5, h + 1, 4)):
        g.walls(x0, y, z0, x1, y, z1, 'smooth_quartz')
        if y > 1: g.box(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'oak_planks')
    for x in (x0, x1):
        for z in (z0, z1):
            g.box(x, 1, z, x, h, z, 'quartz_bricks')
    for k in range(n):
        for x in range(x0 + 2, x1 - 1, 2):
            for z in (z0, z1):
                g.box(x, 3 + 4 * k, z, x, 4 + 4 * k, z, 'glass_pane' if (x // 2) % 2 or w < 10 else wall)
        for z in range(z0 + 2, z1 - 1, 3):
            for x in (x0, x1):
                g.box(x, 3 + 4 * k, z, x, 4 + 4 * k, z, 'glass_pane')
        g.put(3, 1 + 4 * k + (k > 0), z0 + 2, 'lantern[hanging=false]')
    y = g.hip(x0, h + 1, z0, x1, z1, r.choice(['deepslate_tile', 'brick', 'deepslate_tile']), 3)
    g.box(x1 - 2, h, z0 + 2, x1 - 2, y + 1, z0 + 2, 'bricks')
    door(g, w // 2, z1, 'dark_oak'); lamp(g, 0, d - 1, 'stone_brick_wall')
    return g


def domed(w, d, r):
    g = Grid(); floor(g, w, d, 'smooth_quartz'); c, e = w // 2, d // 2; q = min(w, d) // 2 - 1
    g.walls(c - q, 1, e - q, c + q, 7, e + q, 'quartz_bricks'); g.box(c - q, 8, e - q, c + q, 8, e + q, 'smooth_quartz')
    for k in range(-q + 1, q, 2):
        for z in (e - q, e + q):
            g.box(c + k, 3, z, c + k, 5, z, 'light_blue_stained_glass')
    g.tube(c, 9, 11, e, q - 1, 'calcite'); g.dome(c, 12, e, q - 1, 'waxed_oxidized_copper')
    g.box(c, 12 + q, e, c, 13 + q, e, 'gold_block'); g.put(c, 14 + q, e, 'lightning_rod[facing=up]')
    g.box(c, 1, e + q, c, 3, e + q, None); g.put(c, 1, e, 'sea_lantern')
    return g


def garden(w, d, r):
    g = Grid(); flowers(g, 0, 0, w - 1, d - 1, r, .3); c, e = w // 2, d // 2
    for x in range(w):
        g.put(x, 0, e, 'polished_andesite'); g.put(x, 1, e, None)
    for z in range(d):
        g.put(c, 0, z, 'polished_andesite'); g.put(c, 1, z, None)
    g.disc(c, 0, e, 3, 'smooth_quartz')
    for a in range(-3, 4):
        for b in range(-3, 4): g.put(c + a, 1, e + b, None)
    g.disc(c, 1, e, 2, 'smooth_quartz_slab[type=bottom]', 1); g.disc(c, 0, e, 1, 'water')
    g.box(c, 0, e, c, 3, e, 'quartz_pillar[axis=y]'); g.put(c, 4, e, 'sea_lantern')
    for x, z in ((1, 1), (w - 2, 1), (1, d - 2), (w - 2, d - 2)):
        g.box(x, 1, z, x, 4, z, 'spruce_leaves[persistent=true]')
    return g


# --- 6. Industrie ----------------------------------------------------------
def factory(w, d, r):
    g = Grid(); floor(g, w, d, 'smooth_stone'); x1, z1, h = w - 1, d - 2, 7
    m = r.choice(['bricks', 'bricks', 'granite'])
    g.walls(0, 1, 0, x1, h, z1, m); g.box(0, h + 1, 0, x1, h + 1, z1, 'create:industrial_iron_block')
    for z in range(0, z1 + 1, 4):
        for x in (0, x1): g.box(x, 1, z, x, h, z, 'create:andesite_casing')
    for x in range(2, w - 2, 3):
        for z in (0, z1): g.box(x, 3, z, x + 1, 5, z, 'glass_pane')
    for z in range(1, z1 - 2, 4):       # toit en dents de scie
        for k in range(3):
            g.box(0, h + 2 + k, z + k, x1, h + 2 + k, z + k, 'deepslate_tile_stairs[facing=south,half=bottom]')
            for x in (0, x1): g.box(x, h + 2, z + k, x, h + 1 + k, z + k, m)
        g.box(1, h + 2, z + 3, x1 - 1, h + 4, z + 3, 'glass'); g.box(0, h + 2, z + 3, 0, h + 4, z + 3, m); g.box(x1, h + 2, z + 3, x1, h + 4, z + 3, m)
    cx = x1 - 2; H = r.randint(17, 23)
    g.walls(cx - 1, 1, 1, cx + 1, H, 3, 'bricks'); g.walls(cx - 1, H - 1, 1, cx + 1, H - 1, 3, 'create:copper_casing')
    g.put(cx, H - 1, 2, 'hay_block[axis=y]'); g.put(cx, H, 2, 'campfire[lit=true,signal_fire=true]')
    g.box(w // 2 - 1, 1, z1, w // 2 + 1, 3, z1, None); g.put(2, 1, 2, 'redstone_lamp'); g.put(1, 1, 5, 'lantern[hanging=false]')
    return g


def tenement(w, d, r):
    g = Grid(); floor(g, w, d, 'stone_bricks'); n = r.randint(3, 4); h = n * 4; z1 = d - 3
    m, t = r.choice([('bricks', 'stone_bricks'), ('red_terracotta', 'andesite'), ('mud_bricks', 'cut_copper')])
    g.walls(0, 1, 1, w - 1, h, z1, m)
    for k in range(1, n + 1):
        y = 4 * k
        g.box(0, y, 1, w - 1, y, z1, t)
        for x in range(1, w - 1, 2):
            for z in (1, z1): g.box(x, y - 2, z, x, y - 1, z, 'glass_pane')
        for z in range(3, z1 - 1, 2):
            for x in (0, w - 1): g.box(x, y - 2, z, x, y - 1, z, 'glass_pane')
        g.put(2, y - 3, 3, 'lantern[hanging=false]')
        if k > 1: g.box(1, y - 4, z1 + 1, w - 2, y - 4, z1 + 1, 'iron_bars')
    g.walls(0, h + 1, 1, w - 1, h + 1, z1, 'stone_brick_wall')
    for x in (2, w - 3): g.box(x, h + 1, 3, x, h + 3, 3, 'bricks'); g.put(x, h + 4, 3, 'campfire[lit=true]')
    door(g, w // 2 if (w // 2) % 2 == 0 else w // 2 + 1, z1, 'dark_oak'); lamp(g, 0, d - 1, 'iron_bars')
    return g


def gasometer(w, d, r):
    g = Grid(); floor(g, w, d, 'gravel'); c, e = w // 2, d // 2; q = min(w, d) // 2
    g.disc(c, 1, e, q - 1, 'create:industrial_iron_block'); g.tube(c, 2, 9, e, q - 1, 'create:industrial_iron_block')
    g.dome(c, 10, e, q - 1, 'waxed_cut_copper', 2)
    for k in range(8):
        x, z = round(c + q * math.cos(k * math.pi / 4)), round(e + q * math.sin(k * math.pi / 4)); g.box(x, 1, z, x, 12, z, 'iron_bars')
    for y in (6, 12): g.disc(c, y, e, q, 'create:brass_casing', q - 1)
    return g


# --- 7. Moderne ------------------------------------------------------------
def tower(w, d, r, h=None):
    g = Grid(); floor(g, w, d, 'smooth_stone'); h = h or r.randint(20, 36)
    fr, gl = r.choice([('white_concrete', 'light_blue_stained_glass'), ('gray_concrete', 'blue_stained_glass'), ('light_gray_concrete', 'cyan_stained_glass'), ('black_concrete', 'gray_stained_glass')])
    x0, x1, z0, z1 = 1, w - 2, 1, d - 2
    g.walls(x0, 1, z0, x1, h, z1, gl)
    for y in range(4, h + 1, 4):
        g.walls(x0, y, z0, x1, y, z1, fr); g.box(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'smooth_stone')
        g.put(w // 2, y, d // 2, 'sea_lantern')
    for x in range(x0, x1 + 1, max(2, (x1 - x0) // 3)):
        for z in (z0, z1): g.box(x, 1, z, x, h, z, fr)
    for z in range(z0, z1 + 1, max(2, (z1 - z0) // 3)):
        for x in (x0, x1): g.box(x, 1, z, x, h, z, fr)
    g.box(x0, h + 1, z0, x1, h + 1, z1, fr); g.walls(x0, h + 2, z0, x1, h + 2, z1, fr)
    g.box(x0 + 2, h + 2, z0 + 2, x0 + 4, h + 3, z0 + 4, 'light_gray_concrete')
    if r.random() < .5: g.box(x1 - 2, h + 2, z1 - 2, x1 - 2, h + 8, z1 - 2, 'iron_bars'); g.put(x1 - 2, h + 9, z1 - 2, 'redstone_block')
    g.box(w // 2 - 1, 1, z1, w // 2 + 1, 3, z1, None); g.box(w // 2 - 2, 4, z1 + 1, w // 2 + 2, 4, z1 + 1, fr)
    return g


def flats(w, d, r):
    g = Grid(); floor(g, w, d, 'smooth_stone'); n = r.randint(4, 6); z1 = d - 4; c = r.choice(['orange', 'lime', 'light_blue', 'red', 'yellow'])
    for k in range(n):
        y = 1 + 4 * k
        g.walls(0, y, 1, w - 1, y + 2, z1, 'white_concrete'); g.box(0, y + 3, 1, w - 1, y + 3, z1 + 1, 'light_gray_concrete')
        for x in range(1, w - 1):
            if x % 4: g.box(x, y + (0 if k else 1), z1, x, y + 1, z1, 'glass_pane'); g.put(x, y + 1, 1, 'glass_pane')
        g.box(0, y, z1 - 2, 0, y + 2, z1 - 2, f'{c}_concrete'); g.box(w - 1, y, z1 - 2, w - 1, y + 2, z1 - 2, f'{c}_concrete')
        if k: g.box(0, y, z1 + 1, w - 1, y, z1 + 1, 'iron_bars')
        g.put(2, y, 3, 'sea_lantern')
    y = 4 * n + 1
    g.walls(0, y, 1, w - 1, y, z1, f'{c}_concrete')
    for x in range(2, w - 2): g.box(x, y, 3, x, y, 5, 'daylight_detector')
    g.box(w // 2, 1, z1, w // 2, 2, z1, None)
    return g


def park(w, d, r):
    g = Grid(); flowers(g, 0, 0, w - 1, d - 1, r, .1); g.box(0, 0, d // 2, w - 1, 0, d // 2, 'smooth_stone')
    for x in range(w): g.put(x, 1, d // 2, None)
    for x, z in ((2, 2), (w - 3, 3), (3, d - 3), (w - 3, d - 3)): tree(g, x, z, r, 'birch' if x < 4 else 'oak')
    lamp(g, w // 2, d // 2 + 1, 'iron_bars', 'sea_lantern'); return g


def stadium(w, d, r):
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'lime_concrete')
    for k in range(3):
        g.walls(k, 1, k, w - 1 - k, 4 - k, d - 1 - k, ['white_concrete', 'blue_concrete', 'red_concrete'][k])
    g.box(w // 2 - 1, 1, d - 3, w // 2 + 1, 4, d - 1, None); g.box(w // 2, 0, 3, w // 2, 0, d - 4, 'white_concrete')
    for x in (0, w - 1):
        for z in (0, d - 1): g.box(x, 5, z, x, 10, z, 'iron_bars'); g.put(x, 11, z, 'sea_lantern')
    return g


# --- 8. Futur --------------------------------------------------------------
NEON = ['cyan', 'magenta', 'light_blue', 'purple', 'lime']


def spire(w, d, r, h=None):
    g = Grid(); floor(g, w, d, 'white_concrete'); c, e = w // 2, d // 2; q0 = min(w, d) / 2 - 1; h = h or r.randint(34, 50); n = r.choice(NEON)
    tw = r.choice([0, .12, .18]); prev = None
    for y in range(1, h + 1):
        t = y / h; q = q0 * (1 - .75 * t ** 1.6)
        for x in range(w):
            for z in range(d):
                a, b = x - c, z - e; dd = math.hypot(a, b)
                if q - 1 < dd <= q + .3:
                    k = (math.atan2(b, a) + tw * y) / (math.pi / 2) % 1
                    g.put(x, y, z, 'smooth_quartz' if k < .3 else (f'{n}_stained_glass' if y % 5 else 'white_concrete'))
        if y % 5 == 0:
            g.disc(c, y, e, q - 1, 'white_concrete'); g.put(c, y, e, 'sea_lantern')
        if y % 10 == 0 and y < h * .8:
            g.disc(c, y, e, q + 1, 'sea_lantern', q)
    g.box(c, h + 1, e, c, h + 5, e, 'end_rod[facing=up]')
    g.box(c, 1, 0, c, 3, d - 1, None); return g


def biodome(w, d, r):
    g = Grid(); c, e = w // 2, d // 2; q = min(w, d) // 2; floor(g, w, d, 'white_concrete'); g.disc(c, 0, e, q - 1, 'grass_block')
    tree(g, c, e, r, 'cherry', 4)
    for x, z in ((c - 2, e + 1), (c + 2, e - 2), (c + 1, e + 2)): g.put(x, 1, z, 'cornflower')
    g.dome(c, 1, e, q, 'light_blue_stained_glass', q + 1); g.disc(c, 1, e, q, 'smooth_quartz', q - 1)
    g.box(c, 1, e + q - 1, c, 2, e + q, None); g.disc(c, 2 + q, e, 0, 'sea_lantern'); return g


def pods(w, d, r):
    g = Grid(); floor(g, w, d, 'white_concrete'); c, e = w // 2, d // 2; n = r.choice(NEON); k = r.randint(4, 6)
    g.box(c - 1, 1, e - 1, c + 1, 6 * k + 2, e + 1, 'light_gray_concrete')
    for i in range(k):
        y = 3 + 6 * i; ox = [2, -2, 0, 0][i % 4] * (w > 10); oz = [0, 0, 2, -2][i % 4]; q = 4 if w > 10 else 3
        for dy, rr in ((0, q - 1), (1, q), (2, q), (3, q - 1)):
            g.disc(c + ox, y + dy, e + oz, rr, 'smooth_quartz' if dy in (0, 3) else f'{n}_stained_glass', None if dy in (0, 3) else rr - 1)
        g.put(c + ox, y + 1, e + oz, 'sea_lantern')
    g.box(c, 6 * k + 3, e, c, 6 * k + 6, e, 'end_rod[facing=up]'); return g


def hoverpad(w, d, r):
    g = Grid(); floor(g, w, d, 'white_concrete'); c, e = w // 2, d // 2; n = r.choice(NEON); q = min(w, d) // 2
    g.box(c, 1, e, c, 13, e, 'sea_lantern'); y = 14
    g.disc(c, y, e, q, 'smooth_quartz'); g.disc(c, y, e, q - 1, f'{n}_concrete', q - 2); g.disc(c, y - 1, e, q - 2, 'gray_concrete')
    # navette stationnée
    g.box(c - 1, y + 2, e - 3, c + 1, y + 2, e + 3, 'white_concrete'); g.box(c, y + 3, e - 1, c, y + 3, e + 2, f'{n}_stained_glass')
    g.box(c - 2, y + 2, e - 3, c + 2, y + 2, e - 2, 'smooth_quartz'); g.put(c - 1, y + 2, e - 4, 'shroomlight'); g.put(c + 1, y + 2, e - 4, 'shroomlight')
    g.put(c - 1, y + 1, e, 'end_rod[facing=up]'); g.put(c + 1, y + 1, e, 'end_rod[facing=up]')
    return g


# (grands terrains 13×13, petits terrains 9×13) par âge
STYLES = [
    ([hut, tipi, hut, bones, grove()], [tipi, hut, grove(), hut]),
    ([mudhouse, mudhouse, farm, granary, mudhouse], [mudhouse, farm, market(['orange', 'red']), mudhouse]),
    ([villa, temple, villa, baths, villa], [villa, villa, market(['red', 'purple'], 'birch_fence', 'smooth_sandstone'), grove('birch')]),
    ([timber, church, timber, windmill, timber, watchtower], [timber, timber, market(['red', 'blue', 'green'], 'spruce_fence', 'cobblestone'), timber]),
    ([townhouse, domed, townhouse, garden, townhouse], [townhouse, townhouse, garden, townhouse]),
    ([factory, tenement, gasometer, factory, tenement], [tenement, tenement, factory, tenement]),
    ([tower, flats, tower, park, tower, stadium], [flats, tower, park, flats]),
    ([spire, biodome, pods, spire, hoverpad], [pods, spire, biodome, pods]),
]
ROADS = [('coarse_dirt', 'dirt_path', None), ('packed_mud', 'gravel', None), ('smooth_sandstone', 'sandstone', None),
         ('cobblestone', 'mossy_cobblestone', None), ('polished_andesite', 'stone_bricks', None), ('stone_bricks', 'smooth_stone', None),
         ('gray_concrete', 'black_concrete', 'white_concrete'), ('white_concrete', 'light_gray_concrete', 'sea_lantern')]
LAMPS = [None, ('mud_brick_wall', 'campfire[lit=true]'), ('sandstone_wall', 'lantern[hanging=false]'), ('spruce_fence', 'lantern[hanging=false]'),
         ('stone_brick_wall', 'lantern[hanging=false]'), ('create:brass_casing', 'lantern[hanging=false]'), ('iron_bars', 'sea_lantern'), ('end_rod[facing=up]', 'sea_lantern')]


# --- monuments (25×25, centre 12,12) --------------------------------------
def monument(a, r):
    g = Grid(); c = 12
    main, alt, _ = ROADS[a]; g.box(0, 0, 0, 24, 0, 24, main); g.walls(0, 0, 0, 24, 0, 24, alt)
    if a == 0:
        for k in range(12):
            x, z = round(c + 8 * math.cos(k * math.pi / 6)), round(c + 8 * math.sin(k * math.pi / 6)); g.box(x, 1, z, x, 5, z, 'stone')
        for k in range(48):
            if k % 8 < 6: g.put(round(c + 8 * math.cos(k * math.pi / 24)), 6, round(c + 8 * math.sin(k * math.pi / 24)), 'mossy_cobblestone')
        g.disc(c, 0, c, 3, 'cobblestone'); g.disc(c, 1, c, 1, 'campfire[lit=true]')
    elif a == 1:
        for k in range(5):
            g.box(2 + 2 * k, 1 + 3 * k, 2 + 2 * k, 22 - 2 * k, 3 + 3 * k, 22 - 2 * k, 'mud_bricks' if k % 2 == 0 else 'packed_mud')
            g.walls(2 + 2 * k, 3 + 3 * k, 2 + 2 * k, 22 - 2 * k, 3 + 3 * k, 22 - 2 * k, 'orange_terracotta')
        for y in range(1, 16):
            z = 23 - round((y - 1) * 10 / 15); g.box(11, 1, z, 13, y, z, 'mud_bricks'); g.box(11, y, z, 13, y, z, 'mud_brick_stairs[facing=north,half=bottom]')
        g.walls(10, 16, 10, 14, 18, 14, 'cut_copper'); g.box(10, 19, 10, 14, 19, 14, 'gold_block'); g.box(12, 16, 14, 12, 17, 14, None); g.put(12, 20, 12, 'campfire[lit=true]')
    elif a == 2:
        for k in range(3): g.box(1 + k, 1 + k, 1 + k, 23 - k, 1 + k, 23 - k, 'smooth_quartz')
        t = temple(19, 19, r)
        for (x, y, z), b in t.items(): g.put(x + 3, y + 3, z + 3, b)
        for x in range(10, 15): g.put(x, 1, 23, 'quartz_stairs[facing=north,half=bottom]'); g.put(x, 2, 22, 'quartz_stairs[facing=north,half=bottom]'); g.put(x, 3, 21, 'quartz_stairs[facing=north,half=bottom]')
    elif a == 3:
        m = 'stone_bricks'
        def tw(x, z, q, h):
            g.walls(x - q, 1, z - q, x + q, h, z + q, m); g.box(x - q, h, z - q, x + q, h, z + q, m)
            for i in range(-q, q + 1):
                for j in range(-q, q + 1):
                    if max(abs(i), abs(j)) == q and (i + j) % 2 == 0: g.put(x + i, h + 1, z + j, m)
        g.walls(3, 1, 3, 21, 8, 21, m); g.walls(3, 9, 3, 21, 9, 21, 'stone_brick_wall')
        tw(12, 11, 5, 19)
        for x in (3, 21):
            for z in (3, 21): tw(x, z, 2, 13); g.hip(x - 2, 14, z - 2, x + 2, z + 2, 'dark_oak'); g.box(x, 16, z, x, 18, z, 'spruce_fence')
        g.box(11, 1, 21, 13, 4, 21, None); g.box(11, 4, 21, 13, 4, 21, 'iron_bars'); g.box(12, 1, 16, 12, 3, 16, None)
        g.box(12, 20, 11, 12, 26, 11, 'spruce_fence')
        for k in range(1, 5): g.box(12 + k, 24, 11, 12 + k, 26, 11, 'red_wool')
        for y in (6, 11, 15):
            for x in (9, 12, 15): g.box(x, y, 16, x, y + 1, 16, 'yellow_stained_glass')
        for p in ((8, 1, 8), (12, 1, 12), (5, 1, 18), (19, 1, 18)): g.put(*p, 'lantern[hanging=false]')
    elif a == 4:
        q = 'quartz_bricks'
        g.walls(2, 1, 6, 22, 9, 18, q); g.walls(6, 1, 2, 18, 9, 22, q); g.box(7, 1, 7, 17, 9, 17, None)
        for x0, z0, x1, z1 in ((2, 6, 22, 18), (6, 2, 18, 22)): g.box(x0, 10, z0, x1, 10, z1, 'smooth_quartz')
        for x in range(4, 22, 2):
            for z in (6, 18, 2, 22):
                if g.get((x, 4, z)) == q: g.box(x, 3, z, x, 7, z, 'light_blue_stained_glass'); 
        g.tube(c, 11, 15, c, 8, 'calcite'); g.disc(c, 16, c, 8, 'smooth_quartz', 6); g.dome(c, 16, c, 7, 'bricks', 9)
        for k in range(8):
            for dy in range(10):
                rr = 7 * max(0, 1 - (dy / 9.4) ** 2) ** .5; g.put(round(c + rr * math.cos(k * math.pi / 4)), 16 + dy, round(c + rr * math.sin(k * math.pi / 4)), 'smooth_quartz')
        g.tube(c, 25, 28, c, 2, 'quartz_pillar[axis=y]'); g.dome(c, 29, c, 2, 'waxed_oxidized_copper'); g.put(c, 32, c, 'gold_block'); g.put(c, 33, c, 'lightning_rod[facing=up]')
        g.box(11, 1, 22, 13, 4, 22, None); g.put(c, 1, c, 'sea_lantern')
        for x in (3, 21): g.walls(x - 1, 1, 21, x + 1, 17, 23, 'calcite'); g.hip(x - 1, 18, 21, x + 1, 23, 'waxed_oxidized_cut_copper')
    elif a == 5:       # tour de fer + horloge
        m = 'create:industrial_iron_block'
        for y in range(1, 47):
            q = max(1, round(11 * (1 - y / 46) ** 1.9 + .6)); th = 2 if y < 14 else 1
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for i in range(th):
                        for j in range(th): g.put(c + sx * (q - i), y, c + sz * (q - j), m if (y + i + j) % 3 else 'iron_block')
            if y % 3 == 0 and y > 12:
                for k in range(-q, q + 1):
                    for p in ((c + k, y, c - q), (c + k, y, c + q), (c - q, y, c + k), (c + q, y, c + k)): g.setdefault(p, 'iron_bars')
        for y, q in ((10, 7), (22, 5)):
            g.box(c - q, y, c - q, c + q, y, c + q, 'create:brass_casing'); g.walls(c - q, y + 1, c - q, c + q, y + 1, c + q, 'iron_bars')
        for s in (-6, 6):   # horloges
            for x in range(-2, 3):
                for y in range(-2, 3):
                    if x * x + y * y < 7: g.put(c + x, 14 + y + 1, c + s, 'smooth_quartz' if (x, y) not in ((0, 0), (0, 1), (1, 0)) else 'black_concrete')
        g.box(c, 47, c, c, 51, c, 'lightning_rod[facing=up]'); g.disc(c, 46, c, 1, 'create:brass_casing')
        for x in (6, 18): lamp(g, x, 12, 'iron_bars'); 
    elif a == 6:
        t = tower(17, 17, R(5), 40)
        for (x, y, z), b in t.items(): g.put(x + 4, y, z + 4, b)
        t = tower(11, 11, R(5), 14)
        for (x, y, z), b in t.items():
            if y > 0: g.put(x + 7, y + 41, z + 7, b)
        g.box(12, 58, 12, 12, 68, 12, 'iron_bars'); g.put(12, 69, 12, 'redstone_block')
        for x, z in ((1, 1), (23, 1), (1, 23), (23, 23)): tree(g, x, z, r, 'oak', 4)
    else:
        for y in range(1, 71):
            q = 2.2 + 5.5 * (1 - y / 70) ** 3 + (1.6 if 50 < y < 58 else 0)
            for x in range(-9, 10):
                for z in range(-9, 10):
                    dd = math.hypot(x, z)
                    if q - 1 < dd <= q + .3:
                        k = (math.atan2(z, x) + y * .11) / (math.pi * 2 / 3) % 1
                        g.put(c + x, y, c + z, 'sea_lantern' if k < .14 else 'smooth_quartz' if k < .6 else 'cyan_stained_glass')
            if y % 6 == 0: g.disc(c, y, c, q - 1, 'white_concrete')
        for y, q in ((24, 10), (38, 8), (54, 11)):
            g.disc(c, y, c, q, 'smooth_quartz', q - 2); g.disc(c, y + 1, c, q, 'light_blue_stained_glass', q - 1); g.disc(c, y - 1, c, q - 1, 'sea_lantern', q - 2)
            for k in range(4):
                for t in range(3, q): g.put(round(c + t * math.cos(k * math.pi / 2 + y)), y, round(c + t * math.sin(k * math.pi / 2 + y)), 'white_concrete')
        g.box(c, 71, c, c, 76, c, 'end_rod[facing=up]'); g.box(c, 1, c + 5, c, 3, c + 9, None)
        g.disc(c, 0, c, 11, 'sea_lantern', 10)
    return g


# --- terrain & assemblage --------------------------------------------------


# --- géographie : un anneau de terre naturel autour de l'île du joueur -----
N = 216                                   # demi-côté de la carte
RM = 144                                  # rayon moyen de l'anneau
SPAN = [20, 43, 67, 91, 115, 139, 163, 200]   # demi-ouverture (degrés) de la ville à chaque âge ; 200 = cercle fermé
STEPS = 20                                # étapes de chantier par âge (4 par quête)
XX, ZZ = np.meshgrid(np.arange(-N, N + 1), np.arange(-N, N + 1), indexing='ij')
RR = np.hypot(XX, ZZ); ANG = np.degrees(np.arctan2(ZZ, XX))


def noise(scale, seed, octaves=3):
    """Bruit fractal lissé, environ dans [-1, 1]."""
    rng = np.random.default_rng(seed); out = np.zeros(XX.shape); amp = tot = 1.0; tot = 0
    for _ in range(octaves):
        n = int(2 * N / scale) + 3; g = rng.uniform(-1, 1, (n, n)); u, v = (XX + N) / scale, (ZZ + N) / scale
        i, j = u.astype(int), v.astype(int); fu, fv = u - i, v - j; fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
        out += amp * ((g[i, j] * (1 - fu) + g[i + 1, j] * fu) * (1 - fv) + (g[i, j + 1] * (1 - fu) + g[i + 1, j + 1] * fu) * fv)
        tot += amp; amp *= .5; scale /= 2
    return out / tot * 1.6


class Map:
    """Tout ce qui ne dépend pas de l'âge : côtes, relief, parcelles, rues."""
    def __init__(self, seed=7):
        r = R(seed); rough = noise(46, seed) * 11 + noise(12, seed + 1, 2) * 2.5
        thick = 43 + 5 * np.sin(np.radians(ANG * 3 + 40)) + 4 * np.sin(np.radians(ANG * 5 + 200))
        v = RR - RM - 7 * np.sin(np.radians(ANG * 2 + 70)) - 5 * np.sin(np.radians(ANG * 5)); self.v = v
        self.D = []
        for span in SPAN:                                # distance au rivage : capsule arquée, bouts arrondis
            over = np.maximum(0, np.radians(np.abs(ANG) - span + np.degrees(20 / RM)) * RM) if span < 180 else 0
            self.D.append(np.minimum(thick - np.hypot(v, over) + rough, RR - 84 + noise(20, seed + 5) * 3))
        for k in range(1, 8): self.D[k] = np.maximum(self.D[k], self.D[k - 1])
        F = self.D[-1]; big = self.big = RM + 9 * np.sin(np.radians(ANG * 3 + 15)) + 5 * np.sin(np.radians(ANG * 7 + 80))
        big[:] = big * np.clip(np.abs(ANG) / 12, 0, 1) + RM * (1 - np.clip(np.abs(ANG) / 12, 0, 1))
        self.boul = np.abs(RR - big) <= 3.2; self.boul |= (np.abs(ZZ) <= 2) & (XX > 60) & (XX < RM)
        # parcelles : (x0, z0, w, d, rot, genre) ; le monument, les places, puis des semis aléatoires
        self.lots = [(RM - 12, -12, 25, 25, 3, 'monument')]; free = (F >= 5) & ~self.boul
        for a in (31, 55, 79, 103, 127, 151, 180):
            for sg in ((1, -1) if a < 180 else (1,)):
                t = math.radians(a * sg); i = int(np.argmin(np.abs(ANG - a * sg) * 5 + np.abs(RR - big))); x, z = int(XX.flat[i]), int(ZZ.flat[i])
                self.lots.append((x - 9, z - 9, 19, 19, 0, 'place'))
        occupy = lambda l, m: free.__setitem__((slice(l[0] + N - m, l[0] + l[2] + N + m), slice(l[1] + N - m, l[1] + l[3] + N + m)), False)
        for l in self.lots: occupy(l, 4)
        for tries, sizes in ((14000, [(13, 13), (15, 13), (13, 13), (13, 11)]), (90000, [(13, 9), (13, 9), (11, 9)])):
            for _ in range(tries):
                w, d = r.choice(sizes); t, q = r.uniform(-math.pi, math.pi), r.uniform(82, 208); x, z = round(q * math.cos(t)) - w // 2, round(q * math.sin(t)) - d // 2
                rot = r.randrange(4)
                # façade tournée vers le boulevard
                cx, cz = x + w // 2 + N, z + d // 2 + N
                if not (20 < cx < 2 * N - 20 and 20 < cz < 2 * N - 20) or not free[cx, cz]: continue
                s = 1 if RR[cx, cz] < big[cx, cz] else -1; dx, dz = s * math.cos(t), s * math.sin(t)
                rot = (3 if dx > 0 else 1) if abs(dx) > abs(dz) else (0 if dz > 0 else 2)
                if rot % 2: w, d = d, w; x, z = cx - N - w // 2, cz - N - d // 2
                if free[x + N:x + w + N, z + N:z + d + N].all():
                    l = (x, z, w, d, rot, 'grand' if min(w, d) > 10 else 'petit'); self.lots.append(l); occupy(l, 2)
        # Voronoï des façades : les ruelles passent à égale distance des bâtiments
        d1 = np.full(XX.shape, 999.); d2 = d1.copy(); own = self.owner = np.full(XX.shape, -1)
        for i, (x, z, w, d, *_) in enumerate(self.lots):
            sl = (slice(max(0, x + N - 60), x + w + N + 60), slice(max(0, z + N - 60), z + d + N + 60)); X, Z = XX[sl], ZZ[sl]
            q = np.hypot(np.maximum(0, np.maximum(x - X, X - x - w + 1)), np.maximum(0, np.maximum(z - Z, Z - z - d + 1)))
            a, b = d1[sl], d2[sl]; near = q < a
            d2[sl] = np.where(near, a, np.minimum(b, q)); own[sl] = np.where(near, i, own[sl]); d1[sl] = np.where(near, q, a)
        self.gap = d1; plaza = (own == 0) & (d1 <= 4); plaza |= np.isin(own, [i for i, l in enumerate(self.lots) if l[5] == 'place']) & (d1 <= 2)
        self.street = ((d2 - d1 <= 1.6) & (d2 < 16) & (F >= 4)) | plaza
        self.street &= d1 > 0; self.boul &= d1 > 0
        # relief : petites collines, aplanies sous les bâtiments
        H = np.clip((noise(70, seed + 9, 2) + .15) * 6, 0, 6) * np.clip((F - 3) / 14, 0, 1) * np.clip((np.hypot(XX - RM, ZZ) - 22) / 30, 0, 1) * np.clip((np.abs(ZZ) + np.maximum(0, XX - RM) - 6) / 20, 0, 1)
        L = np.array([H[x + w // 2 + N, z + d // 2 + N] for x, z, w, d, *_ in self.lots]).round()
        t = np.clip((d1 - 1) / 5, 0, 1); self.h = np.where(own >= 0, L[own] * (1 - t) + H * t, H).round().astype(int)
        self.cells = [[] for _ in self.lots]
        for i, j in zip(*np.nonzero((F >= 0) & (own >= 0))): self.cells[own[i, j]].append((int(i) - N, int(j) - N))

    def at(self, arr, x, z): return arr[x + N, z + N].item()


class World(dict):
    """État absolu {(x,y,z): bloc} qui note l'ancienne valeur de tout ce qui change."""
    def __init__(self): self.old = {}
    def diff(self):
        d = {p: self.get(p) for p, o in self.old.items() if self.get(p) != o}; self.old = {}
        return d


class View(Grid):
    """Accès de type Grid au monde, avec suivi du sommet de chaque colonne."""
    def __init__(self, w): self.w, self.top = w, {}
    def __contains__(self, p): return p in self.w
    def __getitem__(self, p): return self.w[p]
    def get(self, p, d=None): return self.w.get(p, d)
    def __setitem__(self, p, b):
        self.w.old.setdefault(p, self.w.get(p)); self.w[p] = b; c = p[0], p[2]
        if p[1] > self.top.get(c, -1): self.top[c] = p[1]
    def pop(self, p, d=None):
        if p in self.w: self.w.old.setdefault(p, self.w[p]); return self.w.pop(p)
        return d
    def cut(self, x, z, h):
        for y in range(h + 1, self.top.get((x, z), h) + 1): self.pop((x, y, z))
        self.top[x, z] = h


DOCKS = [('oak_planks', 'oak_fence'), ('packed_mud', 'mud_brick_wall'), ('smooth_sandstone', 'sandstone_wall'), ('cobblestone', 'cobblestone_wall'),
         ('polished_andesite', 'stone_brick_wall'), ('stone_bricks', 'create:brass_casing'), ('gray_concrete', 'iron_bars'), ('smooth_quartz', 'quartz_pillar[axis=y]')]
TREES = ['oak', 'oak', 'birch', 'oak', 'birch', 'oak', 'oak', 'cherry']
WILD = [.35, .25, .16, .08, .05, .03, .03, .03]       # part de parcelles laissées à la nature


def dock(g, m, age):
    """Ponton de la ville, face à l'île du joueur (les tonneaux de livraison sont à son extrémité)."""
    plank, post = DOCKS[age]
    for x in range(78, 125):
        for z in range(-4, 5):
            if m.at(m.D[0], x, z) < 0 or x < 94: g[x, 0, z] = plank
    for x in (78, 82, 86):
        for z in (-4, 4): g.box(x, -6, z, x, -1, z, 'oak_log[axis=y]'); g[x, 1, z] = post; g[x, 2, z] = 'lantern[hanging=false]'


def surface(g, m, a, cells):
    """Sol naturel : colonnes de terre, herbe, sable au ras de l'eau."""
    D = m.D[a]
    for x, z in cells:
        h = m.at(m.h, x, z); g.cut(x, z, h)
        for y in range(h): g[x, y, z] = 'dirt' if y > h - 3 else 'stone'
        g[x, h, z] = 'sand' if m.at(D, x, z) < 3.2 and h <= 1 else 'grass_block'


def plant(g, m, a, cells, r, density, kind):
    """Arbres et fleurs dans les espaces libres."""
    ok = [(x, z) for x, z in cells if m.at(m.D[a], x, z) >= 4 and not m.at(m.boul, x, z) and not m.at(m.street, x, z)]
    r.shuffle(ok); put = []
    for x, z in ok:
        if len(put) >= len(cells) * density: break
        if all(abs(x - u) + abs(z - v) > 5 for u, v in put): put.append((x, z)); tree(g, x, z, r, kind, y=m.at(m.h, x, z) + 1)
    for x, z in ok:
        h = m.at(m.h, x, z)
        if r.random() < .05 and (x, h + 1, z) not in g and g.get((x, h, z)) == 'grass_block': g[x, h + 1, z] = r.choice(['poppy', 'dandelion', 'cornflower', 'short_grass', 'short_grass'])


def place(age, i, r):
    """Place secondaire 19×19 : un grand bâtiment de l'époque au milieu des pavés."""
    g = Grid(); main, alt, _ = ROADS[age]
    g.disc(9, 0, 9, 11, main); g.disc(9, 0, 9, 8.6, alt, 7.6)
    stars = [[bones, hut], [granary, mudhouse], [temple, baths], [church, watchtower, windmill], [domed, garden], [factory, gasometer], [tower, stadium], [spire, hoverpad, biodome]][age]
    f = stars[i % len(stars)]; g.stamp(f(13, 13, r), 3, 3, 13, 13, i % 4); return g


def develop(g, m, a, i):
    """Reconstruit la parcelle i (bâtiment, jardin et bouts de rues qui lui appartiennent) dans le style de l'âge a."""
    x, z, w, d, rot, kind = m.lots[i]; r = R(a * 4001 + i); D = m.D[a]; main, alt, line = ROADS[a]
    cells = [c for c in m.cells[i] if m.at(D, *c) >= 0]
    if not cells: return
    built = D[x + N:x + w + N, z + N:z + d + N].min() >= 3.5 and (kind in ('monument', 'place') or r.random() >= WILD[a])
    surface(g, m, a, cells)
    lamps = []
    for c in cells:
        bo, st = m.at(m.boul, *c), m.at(m.street, *c)
        if not (bo or st) or m.at(D, *c) < 2: continue
        h = m.at(m.h, *c); off = m.at(RR - m.big, *c); arc = m.at(ANG, *c) * 2.5
        g[c[0], h, c[1]] = (line if line and abs(off) < .55 and arc % 4 < 2 else alt if abs(off) > 2.3 else main) if bo else (alt if (c[0] * 7 + c[1] * 13) % 5 == 0 and a < 6 else main)
        if LAMPS[a] and (c[0] + 2 * c[1]) % 5 == 0 and (abs(off) > 2.3 if bo else m.at(m.gap, *c) >= 2) and all(abs(c[0] - u) + abs(c[1] - v) > 10 for u, v in lamps): lamps.append(c)
    if built:
        big, small = STYLES[a]; f = None; lw, ld = (w, d) if rot % 2 == 0 else (d, w); h = m.at(m.h, x + w // 2, z + d // 2)
        if kind == 'monument': b = monument(a, R(a + 900))
        elif kind == 'place': b = place(a, i, r)
        else:
            f = r.choice(big if kind == 'grand' else small); near = min(math.hypot(x - u, z - v) for u, v, *_, k in m.lots[:14])
            b = f(lw, ld, r, h=int((44 if f is spire else 34) - min(near, 60) * .4 + r.randint(-4, 8))) if f in (tower, spire) else f(lw, ld, r)
        b = Grid({(p[0], p[1] + h, p[2]): v for p, v in b.items() if (kind == 'place' or 0 <= p[0] < lw and 0 <= p[2] < ld) and p[1] >= 0})
        g.stamp(b, x, z, lw, ld, rot)
    outside = [c for c in cells if not (x - 3 <= c[0] < x + w + 3 and z - 3 <= c[1] < z + d + 3)] if built else cells
    plant(g, m, a, outside, r, .006 if built else .025, TREES[a])
    if built:
        for u, v in lamps: lamp(g, u, v, *LAMPS[a], y=m.at(m.h, u, v) + 1)


def steps():
    """Produit (monde, diff, terres à remblayer, point de repère) pour l'île vierge puis chacune des 160 étapes."""
    m = Map(); w = World(); g = View(w); r = R(3)
    land = lambda a, sg=0: [(int(i) - N, int(j) - N) for i, j in zip(*np.nonzero((m.D[a] >= 0) & ((m.D[a - 1] < 3.2) if a else True) & ((ZZ * sg >= 0) if sg else True)))]
    c0 = land(0); surface(g, m, 0, c0); plant(g, m, 0, c0, r, .012, 'oak'); dock(g, m, 0); yield m, w, w.diff(), [(0, 0)], (110, 0, 0)
    order = sorted(range(1, len(m.lots)), key=lambda i: abs(m.at(ANG, m.lots[i][0] + m.lots[i][2] // 2, m.lots[i][1] + m.lots[i][3] // 2)) + r.uniform(-7, 7))
    for a in range(8):
        jobs = []; todo = [1, -1] if a else []
        for i in order:
            c = m.cells[i]
            if not any(m.at(m.D[a], *p) >= 0 for p in c): continue
            if todo and any(m.at(m.D[a - 1], *p) < 0 <= m.at(m.D[a], *p) for p in c): jobs += [(6, 'land', sg) for sg in todo]; todo = []
            jobs.append((3 if m.lots[i][5] == 'place' else 1, 'lot', i))
        jobs += [(6, 'land', sg) for sg in todo]
        total = sum(j[0] for j in jobs) + .001; groups = [[] for _ in range(STEPS)]; acc = 0
        n = 0
        for k in range(STEPS):                           # parts égales, jamais d'étape vide
            while n < len(jobs) and (not groups[k] or acc < total * (k + 1) / STEPS and len(jobs) - n > STEPS - k - 1):
                groups[k].append(jobs[n]); acc += jobs[n][0]; n += 1
        groups[-1] += jobs[n:]
        groups[-1].append((0, 'lot', 0))
        for grp in groups:
            fills, at = [], (110, 0, 0)
            for _, kind, n in grp:
                if kind == 'land':
                    c = land(a, n); surface(g, m, a, c); plant(g, m, a, c, R(a * 9 + n), .012, TREES[a]); fills.append((a, n))
                else:
                    develop(g, m, a, n); l = m.lots[n]; at = next(((u, m.at(m.h, u, v), v) for u, v in m.cells[n] if m.at(m.street, u, v) and m.at(m.D[a], u, v) > 4), at)
            if grp and grp[-1][2] == 0 and grp[-1][1] == 'lot': dock(g, m, a)
            yield m, w, w.diff(), fills, at
