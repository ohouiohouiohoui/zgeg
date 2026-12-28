"""Préfabriqués de la ville. Repère d'un terrain : w×d, façade au sud (z = d-1), y=0 = sol, débord de 1 permis."""
import math, random, re
from .voxel import Grid

SIDES = {'s': ('south', 'north', 'west', 'east', 'x'), 'n': ('north', 'south', 'east', 'west', 'x'),
         'e': ('east', 'west', 'south', 'north', 'z'), 'w': ('west', 'east', 'north', 'south', 'z')}


class Face:
    """Une façade vue de l'extérieur : u vers la droite, y vers le haut, o vers l'extérieur (0 = mur).
    Dans les états : <o> dehors, <i> dedans, <l> gauche, <r> droite, <a> axe du mur."""
    def __init__(self, g, side, x0, z0, x1, z1):
        self.g, self.side, self.b = g, side, (x0, z0, x1, z1); self.n = (x1 - x0 if side in 'sn' else z1 - z0) + 1

    def at(self, u, o):
        x0, z0, x1, z1 = self.b
        return {'s': (x0 + u, z1 + o), 'n': (x1 - u, z0 - o), 'e': (x1 + o, z1 - u), 'w': (x0 - o, z0 + u)}[self.side]

    def put(self, u, y, o, b):
        x, z = self.at(u, o)
        if b:
            for k, v in zip(('<o>', '<i>', '<l>', '<r>', '<a>'), SIDES[self.side]): b = b.replace(k, v)
        self.g.put(x, y, z, b)

    def box(self, u0, y0, o0, u1, y1, o1, b):
        for u in range(min(u0, u1), max(u0, u1) + 1):
            for y in range(min(y0, y1), max(y0, y1) + 1):
                for o in range(min(o0, o1), max(o0, o1) + 1): self.put(u, y, o, b)

    def bays(self, step, m=2):
        """Positions régulières et symétriques, à m blocs au moins des angles."""
        n = self.n - 1 - 2 * m
        if n < 0: return []
        k = n // step
        while k and (n - k * step) % 2: k -= 1
        a = m + (n - k * step) // 2
        return [a + i * step for i in range(k + 1)] if (n - k * step) % 2 == 0 else [self.n // 2]


def faces(g, x0, z0, x1, z1, s='snew'): return [Face(g, k, x0, z0, x1, z1) for k in s]
def st(m, f='<i>', h='bottom'): return f'{m}_stairs[facing={f},half={h}]'
def sl(m, t='bottom'): return f'{m}_slab[type={t}]'
def trap(m, f='<o>', o='true', h='bottom'): return f'{m}_trapdoor[facing={f},half={h},open={o}]'
def log(m, a='y'): return f'{m}[axis={a}]'


def body(g, x0, y0, z0, x1, y1, z1, m): g.walls(x0, y0, z0, x1, y1, z1, m)


def corners(g, x0, y0, z0, x1, y1, z1, m):
    for x in (x0, x1):
        for z in (z0, z1): g.box(x, y0, z, x, y1, z, m)


def band(g, x0, y, z0, x1, z1, m):
    """Bandeau de poutres couchées dans le sens du mur."""
    g.box(x0, y, z0, x1, y, z0, log(m, 'x')); g.box(x0, y, z1, x1, y, z1, log(m, 'x'))
    g.box(x0, y, z0 + 1, x0, y, z1 - 1, log(m, 'z')); g.box(x1, y, z0 + 1, x1, y, z1 - 1, log(m, 'z'))


def cornice(g, x0, y, z0, x1, z1, m, h='top', o=1):
    """Moulure en escaliers retournés tout autour du volume."""
    for f in faces(g, x0, z0, x1, z1):
        for u in range(-o, f.n + o - (1 if f.side in 'ew' else 0) - (0 if f.side in 'sn' else o - 1)):
            if f.side in 'ew' and u < 0: continue
            f.put(u, y, o, st(m, '<i>', h))


def window(f, u, y, h=2, w=1, glass='glass_pane', sill=None, lintel=None, shut=None, box=None, r=None, back=0):
    f.box(u, y, 0, u + w - 1, y + h - 1, 0, None if back else glass)
    if back: f.box(u, y, -1, u + w - 1, y + h - 1, -1, glass)
    if sill: f.box(u, y - 1, 1, u + w - 1, y - 1, 1, st(sill, '<i>', 'top'))
    if lintel: f.box(u, y + h, 1, u + w - 1, y + h, 1, sl(lintel))
    if shut: f.box(u - 1, y, 1, u - 1, y + h - 1, 1, trap(shut)); f.box(u + w, y, 1, u + w, y + h - 1, 1, trap(shut))
    if box:
        f.box(u, y - 1, 1, u + w - 1, y - 1, 1, 'moss_block'); f.box(u, y - 1, 2, u + w - 1, y - 1, 2, trap(box)) if f.g is None else None
        for k in range(w): f.put(u + k, y, 1, (r or random).choice(['flowering_azalea', 'azalea', 'fern', 'poppy', 'cornflower']))


def doorway(f, u, y=1, kind='oak', steps=None, frame=None, hood=None, lamps=True):
    if frame: f.box(u - 1, y, 0, u + 1, y + 2, 0, frame)
    f.put(u, y, 0, f'{kind}_door[facing=<i>,half=lower,hinge=left,open=false]'); f.put(u, y + 1, 0, f'{kind}_door[facing=<i>,half=upper,hinge=left,open=false]')
    if steps: f.box(u - 1, y - 1, 1, u + 1, y - 1, 1, steps) if '_stairs' not in steps else f.box(u - 1, y, 1, u + 1, y, 1, steps)
    if hood:
        f.put(u - 1, y + 2, 1, st(hood, '<r>')); f.put(u + 1, y + 2, 1, st(hood, '<l>')); f.put(u, y + 3, 1, sl(hood))
    if lamps: f.put(u - 2, y + 1, 1, 'wall_torch[facing=<o>]') if lamps == 'torch' else (f.put(u + 2, y + 1, 1, 'lantern[hanging=false]'), f.put(u + 2, y, 1, 'barrel[facing=up]')) if lamps == 'barrel' else None


def roof(g, x0, y, z0, x1, z1, axis, mat, fill, trim=None, over=1, steep=False, ridge=None):
    """Toit à deux pans débordant, rives épaisses d'une autre matière, pignons remplis. Renvoie la hauteur du faîte."""
    trim = trim or mat; t = Grid(); sw = axis == 'z'
    if sw: x0, z0, x1, z1 = z0, x0, z1, x1
    F = {'+': 'east' if sw else 'south', '-': 'west' if sw else 'north'}
    a, b, k = z0 - over, z1 + over, y
    full = {'brick': 'bricks', 'quartz': 'smooth_quartz', 'mud_brick': 'mud_bricks', 'deepslate_tile': 'deepslate_tiles', 'stone_brick': 'stone_bricks'}
    solid = lambda m: full.get(m) or (m if any(q in m for q in ('copper', 'cobble', 'sandstone', 'blackstone', 'prismarine')) else f'{m}_planks')
    while a <= b:
        for x in range(x0 - over, x1 + over + 1):
            end = x in (x0 - over, x1 + over); m = trim if end else mat
            if a == b:
                t.put(x, k, a, solid(m) if steep else sl(m)); 
                if steep: t.put(x, k + 1, a, sl(ridge or m))
            else:
                for q, f in ((a, '+'), (b, '-')):
                    if steep: t.put(x, k, q, solid(m)); t.put(x, k + 1, q, st(m, F[f]))
                    else: t.put(x, k, q, st(m, F[f]))
                    if end and b - a > 3: t.put(x, k, q + (1 if f == '+' else -1), st(trim, F['-' if f == '+' else '+'], 'top'))
        if b - a > 1:
            for x in (x0, x1): t.box(x, k, a + 1, x, k + (1 if steep else 0), b - 1, fill)
        a += 1; b -= 1; k += 2 if steep else 1
    if b - a == -1 - 0 and not steep:                     # faîte double : on le coiffe
        for x in range(x0 - over, x1 + over + 1):
            pass
    for (x, yy, z), v in t.items(): g.put(*((z, yy, x) if sw else (x, yy, z)), v)
    return k - 1


def dormer(f, u, y, o, mat, wall, glass='glass_pane', depth=3):
    """Lucarne : fenêtre, joues et petit toit à deux pans, à o blocs en retrait du mur."""
    for k in range(depth):
        for s in (-1, 1): f.put(u + s, y, o - k, wall); f.put(u + s, y + 1, o - k, st(mat, '<r>' if s < 0 else '<l>'))
        f.put(u, y + 1, o - k, wall); f.put(u, y + 2, o - k, sl(mat))
    f.put(u, y, o, glass); f.put(u, y + 1, o, st(mat, '<o>', 'top'))


def chimney(g, x, z, y0, y1, m='bricks', cap='brick'):
    g.box(x, y0, z, x, y1, z, m); g.put(x, y1 + 1, z, 'campfire[lit=true]')
    for f in faces(g, x, z, x, z): f.put(0, y1, 1, f'{m[:-1] if m == "bricks" else cap}_wall') if False else None


def bush(g, x, z, r, y=1): g.put(x, y, z, r.choice(['azalea', 'flowering_azalea', 'oak_leaves[persistent=true]', 'fern']))


def garden(g, w, d, r, z0, path, door_u, fence=None, props=()):
    """Jardinet devant la façade : allée, clôture, massifs et accessoires."""
    for z in range(z0, d): g.box(door_u - 1, 0, z, door_u + 1, 0, z, path)
    for x in range(w):
        if abs(x - door_u) < 2: continue
        for z in range(z0, d):
            q = r.random()
            if z == d - 1 and fence: g.put(x, 1, z, fence)
            elif q < .30: g.put(x, 1, z, r.choice(['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'allium', 'fern', 'short_grass']))
            elif q < .38: bush(g, x, z, r)
            elif q < .46 and props: g.put(x, 1, z, r.choice(props))
    if fence:
        for s in (-2, 2): g.put(door_u + s, 1, d - 1, fence); g.put(door_u + s, 2, d - 1, 'lantern[hanging=false]')


def big_tree(g, x, z, r, kind='oak', h=None, y=1, q=3):
    """Arbre à houppier irrégulier, racines et branches."""
    h = h or r.randint(5, 8); leaf = f'{kind}_leaves[persistent=true]'; wood = f'{kind}_wood[axis=y]'
    blobs = [(0, h, 0, q)] + [(r.randint(-2, 2), h - r.randint(0, 2), r.randint(-2, 2), q - 1) for _ in range(4)]
    for bx, by, bz, br in blobs:
        for dx in range(-br, br + 1):
            for dy in range(-br, br + 1):
                for dz in range(-br, br + 1):
                    if dx * dx + dy * dy * 1.8 + dz * dz <= br * br + r.random() * 1.6 - .8 and by + dy > 2 and (x + bx + dx, y + by + dy, z + bz + dz) not in g: g.put(x + bx + dx, y + by + dy, z + bz + dz, leaf)
    for k in range(h): g.put(x, y + k, z, wood)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if r.random() < .4: g.put(x + a, y, z + b, wood)
    g.put(x, y - 1, z, 'dirt')


def boulder(g, x, z, r, y=1):
    for dx in range(-1, 2):
        for dz in range(-1, 2):
            for dy in range(2):
                if abs(dx) + abs(dz) + dy * 1.5 < 1.6 + r.random(): g.put(x + dx, y + dy, z + dz, r.choice(['stone', 'mossy_cobblestone', 'andesite', 'cobblestone']))


# --- dégradés (règles : docs/references) -----------------------------------
# Palettes du plus sombre au plus clair : pied et angles → sommet et abords des fenêtres.
STONE = ['cobbled_deepslate', 'tuff', 'cobblestone', 'stone_bricks', 'stone', 'andesite']
WALLS = {
    'stone_bricks': ['deepslate_bricks', 'tuff_bricks', 'cracked_stone_bricks', 'stone_bricks', 'stone_bricks', 'andesite', 'polished_andesite'],
    'cobblestone': ['cobbled_deepslate', 'tuff', 'mossy_cobblestone', 'cobblestone', 'cobblestone', 'andesite'],
    'polished_andesite': ['tuff_bricks', 'polished_tuff', 'andesite', 'polished_andesite', 'polished_andesite'],
    'mud_bricks': ['packed_mud', 'packed_mud', 'mud_bricks', 'mud_bricks', 'mud_bricks', 'packed_mud'],
    'packed_mud': ['mud_bricks', 'packed_mud', 'packed_mud', 'terracotta', 'packed_mud'],
    'bricks': ['brown_terracotta', 'mud_bricks', 'bricks', 'bricks', 'bricks', 'granite', 'polished_granite'],
    'granite': ['bricks', 'granite', 'granite', 'polished_granite', 'terracotta'],
    'red_terracotta': ['nether_bricks', 'red_terracotta', 'red_terracotta', 'terracotta', 'orange_terracotta'],
    'orange_terracotta': ['terracotta', 'orange_terracotta', 'orange_terracotta', 'orange_terracotta', 'smooth_red_sandstone'],
    'yellow_terracotta': ['orange_terracotta', 'yellow_terracotta', 'yellow_terracotta', 'yellow_terracotta', 'yellow_terracotta', 'sandstone'],
    'pink_terracotta': ['terracotta', 'pink_terracotta', 'pink_terracotta', 'white_terracotta'],
    'white_terracotta': ['white_terracotta', 'white_terracotta', 'mushroom_stem', 'mushroom_stem', 'calcite'],
    'light_gray_terracotta': ['brown_terracotta', 'light_gray_terracotta', 'light_gray_terracotta', 'packed_mud', 'white_terracotta'],
    'gray_terracotta': ['black_terracotta', 'gray_terracotta', 'gray_terracotta', 'tuff'],
    'mushroom_stem': ['white_terracotta', 'mushroom_stem', 'mushroom_stem', 'calcite'],
    'calcite': ['light_gray_concrete', 'diorite', 'calcite', 'calcite', 'smooth_quartz'],
    'smooth_sandstone': ['packed_mud', 'cut_sandstone', 'sandstone', 'smooth_sandstone', 'smooth_sandstone', 'birch_planks'],
    'white_concrete': ['light_gray_concrete', 'polished_diorite', 'white_concrete', 'white_concrete', 'smooth_quartz'],
    'light_gray_concrete': ['polished_tuff', 'andesite', 'polished_andesite', 'light_gray_concrete', 'light_gray_concrete', 'polished_diorite'],
    'gray_concrete': ['black_concrete', 'polished_deepslate', 'gray_concrete', 'gray_concrete', 'cyan_terracotta', 'polished_tuff'],
    'black_concrete': ['black_concrete', 'polished_blackstone', 'polished_deepslate', 'gray_concrete'],
    'polished_deepslate': ['blackstone', 'polished_blackstone_bricks', 'deepslate_bricks', 'polished_deepslate', 'polished_tuff', 'andesite'],
    'smooth_quartz': ['polished_diorite', 'calcite', 'smooth_quartz', 'smooth_quartz', 'smooth_quartz'],
    'deepslate_tiles': ['polished_blackstone_bricks', 'deepslate_tiles', 'deepslate_tiles', 'deepslate_bricks', 'tuff_bricks'],
    'brown_wool': ['brown_terracotta', 'brown_wool', 'packed_mud', 'terracotta'],
    'waxed_oxidized_copper': ['waxed_oxidized_copper', 'waxed_oxidized_copper', 'waxed_oxidized_cut_copper', 'waxed_weathered_copper', 'waxed_exposed_copper'],
    'waxed_oxidized_cut_copper': ['waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_exposed_cut_copper'],
}
# Matières de toit : mêmes principes, en conservant l'orientation des escaliers et des dalles.
ROOFS = {
    'dark_oak': ['dark_oak', 'dark_oak', 'spruce', 'spruce'], 'spruce': ['dark_oak', 'spruce', 'spruce', 'oak'],
    'mangrove': ['nether_brick', 'mangrove', 'mangrove', 'brick'], 'brick': ['nether_brick', 'mangrove', 'brick', 'brick', 'granite'],
    'deepslate_tile': ['polished_blackstone_brick', 'deepslate_tile', 'deepslate_tile', 'deepslate_brick', 'tuff_brick'],
    'waxed_oxidized_cut_copper': ['waxed_oxidized_cut_copper', 'waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_exposed_cut_copper'],
    'cut_copper': ['waxed_oxidized_cut_copper', 'waxed_weathered_cut_copper', 'waxed_exposed_cut_copper', 'waxed_cut_copper'],
}
GLASS = {
    'light_blue_stained_glass': ['cyan_stained_glass', 'light_blue_stained_glass', 'light_blue_stained_glass', 'light_blue_stained_glass'],
    'cyan_stained_glass': ['blue_stained_glass', 'cyan_stained_glass', 'cyan_stained_glass', 'light_blue_stained_glass'],
    'blue_stained_glass': ['black_stained_glass', 'blue_stained_glass', 'blue_stained_glass', 'cyan_stained_glass', 'light_blue_stained_glass'],
    'gray_stained_glass': ['black_stained_glass', 'gray_stained_glass', 'gray_stained_glass', 'light_gray_stained_glass'],
}


def degrade(g, r):
    """Dégradé continu : hauteur + bruit + relief, tramé entre deux crans voisins (ni sandwich, ni éclaboussure)."""
    ys = [p[1] for p, b in g.items() if b in WALLS and p[1] > 0]
    if not ys: return g
    top = max(8, max(ys)); s = [r.uniform(0, 99) for _ in range(6)]; out = {}
    glass = {p for p, b in g.items() if b and ('glass' in b or 'lantern' in b)}
    def noise(x, y, z, k): return (math.sin((x + z) * .55 + s[k]) + math.sin((x - z) * .38 + y * .5 + s[k + 1]) + math.sin(y * .8 - x * .3 + s[k + 2])) / 3
    for (x, y, z), b in g.items():
        if not b or y < 1: continue
        t = y / top; m = re.match(r'(\w+)_(stairs|slab)(\[.*)$', b)
        if b in WALLS: P = WALLS[b]; v = .08 + .8 * t
        elif b in GLASS: P = GLASS[b]; v = .1 + .85 * t
        elif m and m[1] in ROOFS: P = ROOFS[m[1]]; v = .15 + .7 * t
        else: continue
        v += .17 * noise(x, y, z, 0)
        if b in WALLS:
            n = [(x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1)]
            if any(q in glass for q in n + [(x, y + 1, z), (x, y - 1, z)]): v += .14
            if y < 3: v -= .1
            if (x, y + 1, z) not in g and (x, y - 1, z) in g: v += .05
        i = max(0, min(len(P) - 1, int(max(0, min(.999, v)) * len(P) + (r.uniform(-.28, .28) if b in WALLS else r.uniform(-.08, .08))))); q = P[i]
        out[x, y, z] = f'{q}_{m[2]}{m[3]}' if m else q
    for p, b in out.items(): g[p] = b
    return g


# --- 1. Préhistoire --------------------------------------------------------
def hut(w, d, r):
    """Maison ronde : soubassement de pierres, clayonnage, grand toit de chaume."""
    g = Grid(); c, e = w // 2, d // 2; q = min(w, d) // 2 - 1; hp = r.choice([1, 2])
    g.disc(c, 0, e, q, 'packed_mud'); g.box(c - 1, 0, e + q, c + 1, 0, d - 1, 'coarse_dirt')
    g.tube(c, 1, 1, e, q - 1, 'cobblestone'); g.tube(c, 2, 1 + hp, e, q - 1, r.choice(['mud_bricks', 'brown_wool', 'packed_mud']))
    for k in range(8):
        a = k * math.pi / 4 + .39; g.box(round(c + (q - 1) * math.cos(a)), 1, round(e + (q - 1) * math.sin(a)), round(c + (q - 1) * math.cos(a)), 2 + hp, round(e + (q - 1) * math.sin(a)), log('stripped_spruce_log'))
    y = 2 + hp; rr = q + .6
    while rr > .5:
        g.disc(c, y, e, rr, log('hay_block'), max(0, rr - 1.8)); y += 1; rr -= .8
    g.disc(c, y, e, 1, log('stripped_oak_log')); g.put(c, y + 1, e, 'campfire[lit=true]')
    for s in (-1, 1): g.box(c + s * 2, 1, e + q, c + s * 2, 3, e + q, log('stripped_spruce_log')); g.put(c + s * 2, 4, e + q, 'skeleton_skull[rotation=0]')
    g.box(c - 1, 1, e + q - 2, c + 1, 2, e + q + 1, None); g.box(c - 2, 3, e + q, c + 2, 3, e + q, log('stripped_spruce_log', 'x'))
    g.put(c, 1, e, 'campfire[lit=true]')
    g.put(w - 2, 1, d - 2, log('oak_log')); g.put(1, 1, d - 2, 'decorated_pot'); g.put(w - 2, 1, 1, log('hay_block', 'x'))
    return g


def tipi(w, d, r):
    """Campement : deux tipis peints, perches croisées, séchoir et foyer."""
    g = Grid(); m, t = r.choice([('white_wool', 'orange_terracotta'), ('white_terracotta', 'red_terracotta'), ('light_gray_wool', 'brown_terracotta')])
    def one(c, e, q):
        g.disc(c, 0, e, q, 'coarse_dirt')
        for y in range(1, 2 * q):
            rr = q * (1 - (y - 1) / (2 * q)); g.disc(c, y, e, rr, t if y in (2, 2 * q - 2) else m, rr - 1)
        for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)): g.put(c + a, 2 * q, e + b, 'spruce_fence'); g.put(c + a, 2 * q + 1, e + b, 'spruce_fence')
        g.box(c, 2 * q - 1, e, c, 2 * q, e, log('stripped_spruce_log')); g.box(c, 1, e + q - 2, c, 2, e + q, None); g.put(c, 1, e, 'lantern[hanging=false]')
        for s in (-1, 1): g.put(c + s, 1, e + q, trap('spruce', 'south'))
    one(3, 3, 3); one(w - 4, d // 2, 3)
    g.box(2, 0, d - 4, w - 3, 0, d - 1, 'coarse_dirt'); g.put(4, 1, d - 2, 'campfire[lit=true]')
    for x, z in ((3, d - 1), (5, d - 1), (2, d - 2), (6, d - 2)): g.put(x, 1, z, log('stripped_oak_log', r.choice('xz')))
    if w > 11:
        for x in (w - 5, w - 2): g.box(x, 1, d - 2, x, 2, d - 2, 'spruce_fence')
        for x in range(w - 5, w - 1): g.put(x, 3, d - 2, 'spruce_fence')
        g.put(w - 4, 2, d - 2, 'brown_carpet') if False else None
    return g


def bones(w, d, r):
    """Squelette de mammouth : échine arquée, côtes courbes, défenses."""
    g = Grid(); c = w // 2; B = 'bone_block'; g.disc(c, 0, d // 2, min(w, d) // 2 - 1, 'coarse_dirt')
    sp = lambda z: 5 + round(1.6 * math.sin((z - 1) / (d - 5) * math.pi))
    for z in range(1, d - 3): g.put(c, sp(z), z, log(B, 'z'))
    for z in range(2, d - 5, 2):
        for s in (-1, 1):
            y = sp(z); g.put(c + s, y, z, log(B, 'x')); g.put(c + 2 * s, y - 1, z, log(B, 'x')); g.box(c + 3 * s, 2, z, c + 3 * s, y - 2, z, log(B)); g.put(c + 2 * s, 1, z, log(B, 'x'))
    for z in (2, d - 6):
        for s in (-1, 1): g.box(c + 3 * s, 1, z, c + 3 * s, 4, z, log(B)); g.put(c + 3 * s, 1, z + 1, log(B, 'z'))
    z = d - 4; g.box(c - 1, 3, z, c + 1, 5, z + 1, log(B, 'z')); g.put(c, 3, z + 2, log(B)); g.put(c, 2, z + 2, log(B))
    for s in (-1, 1): g.put(c + s, 4, z + 2, 'black_concrete') if False else None; g.put(c + s, 4, z + 1, 'blackstone'); g.put(c + 2 * s, 3, z + 1, 'quartz_pillar[axis=x]'); g.put(c + 2 * s, 2, z + 2, 'quartz_pillar[axis=y]'); g.put(c + 2 * s, 1, z + 3, 'quartz_pillar[axis=z]') if z + 3 < d else None
    for _ in range(4): boulder(g, r.randrange(1, w - 1), r.choice([1, d - 2]), r)
    return g


def grove(kind='oak', under=None):
    def f(w, d, r):
        g = Grid()
        for x, z in ((3, 3), (w - 4, d - 4), (w - 4, 2) if r.random() < .5 else (2, d - 3)): big_tree(g, x, z, r, kind, q=2 if min(w, d) < 10 else 3)
        boulder(g, w // 2, r.randrange(2, d - 2), r)
        for _ in range(w * d // 4):
            x, z = r.randrange(w), r.randrange(d); g.setdefault((x, 1, z), under or r.choice(['fern', 'short_grass', 'short_grass', 'azalea', 'brown_mushroom', 'poppy', 'oxeye_daisy']))
        return g
    return f


# --- 2. Bronze -------------------------------------------------------------
def adobe(g, x0, z0, x1, z1, y0, h, m, r, trim='stripped_oak_log', win=True):
    """Volume d'adobe : poutres saillantes, acrotère crénelé, fenêtres à claire-voie."""
    body(g, x0, y0, z0, x1, y0 + h, z1, m); g.box(x0, y0 + h, z0, x1, y0 + h, z1, 'packed_mud')
    for f in faces(g, x0, z0, x1, z1):
        for u in range(f.n):
            if u % 2 == 0: f.put(u, y0 + h + 1, 0, sl('mud_brick') if 0 < u < f.n - 1 else m)
        for u in f.bays(2, 1): f.put(u, y0 + h - 1, 1, trim + '[axis=%s]' % ('z' if f.side in 'sn' else 'x'))
        if win:
            for u in f.bays(4, 2): f.put(u, y0 + 2, 0, trap('oak', '<o>')); f.put(u, y0 + 1, 1, st('mud_brick', '<i>', 'top'))


def mudhouse(w, d, r):
    g = Grid(); m = r.choice(['mud_bricks', 'packed_mud', 'mud_bricks', 'terracotta']); h = r.randint(4, 5); z1 = d - 4; side = r.random() < .5
    g.box(0, 0, 0, w - 1, 0, d - 1, 'packed_mud'); adobe(g, 1, 1, w - 2, z1, 1, h, m, r)
    k = w // 2 + 1; ux = (1, k) if side else (w - 1 - k, w - 2)
    adobe(g, ux[0], 1, ux[1], max(4, z1 - 3), h + 2, 3, 'mud_bricks' if m != 'mud_bricks' else 'packed_mud', r)
    c = r.choice(['red', 'orange', 'blue', 'cyan', 'yellow'])
    f = Face(g, 's', 1, 1, w - 2, z1); u = f.n // 2
    f.box(u - 1, 1, 0, u + 1, 3, 0, 'smooth_sandstone'); doorway(f, u, 1, 'acacia', lamps=None); f.put(u, 3, 1, 'smooth_sandstone_slab[type=bottom]')
    a, b = (u + 2, f.n - 1) if side else (0, u - 2)                       # auvent de toile
    for x in range(a, b + 1): f.put(x, 3, 1, f'{c}_wool' if x % 2 else 'white_wool'); f.put(x, 3, 2, sl('acacia', 'bottom'))
    for x in (a, b): f.box(x, 1, 2, x, 2, 2, 'acacia_fence')
    for x in range(a + 1, b): f.put(x, 1, 1, r.choice(['barrel[facing=up]', 'decorated_pot', log('hay_block'), 'composter']))
    lx = w - 3 if side else 2                                             # terrasse : échelle, treille, jarres
    g.box(lx, h + 2, z1 - 1, lx, h + 3, z1 - 1, 'acacia_fence'); g.put(lx, h + 4, z1 - 1, 'lantern[hanging=false]'); g.put(lx, h + 2, 2, 'decorated_pot'); g.put(lx + (1 if side else -1) * -1, h + 2, 2, 'azalea')
    for x, z in ((0, d - 1), (w - 1, d - 1), (0, 2)): g.put(x, 1, z, r.choice(['azalea', 'decorated_pot', 'dead_bush', log('hay_block', 'x')])) if r.random() < .8 else None
    return g


def granary(w, d, r):
    """Trois silos en ruche sur une plateforme, aire de battage."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'packed_mud'); g.box(1, 1, 1, w - 2, 1, d - 5, 'mud_bricks')
    Q = 2 if w < 15 else 3
    for x, q in ((Q + 1, Q), (w - Q - 2, Q)):
        z = (d - 4) // 2; g.tube(x, 2, 5, z, q, 'mud_bricks'); g.disc(x, 6, z, q, 'smooth_sandstone', q - 1)
        g.dome(x, 6, z, q, 'packed_mud', q + 1); g.put(x, 8 + q, z, 'mud_brick_wall')
        f = Face(g, 's', x, z - q, x, z + q); f.put(0, 2, 0, 'acacia_door[facing=<i>,half=lower,hinge=left,open=false]'); f.put(0, 3, 0, 'acacia_door[facing=<i>,half=upper,hinge=left,open=false]'); f.put(0, 5, 0, trap('oak'))
        for k in range(8):
            if k % 2: g.put(round(x + (q + .6) * math.cos(k * math.pi / 4)), 5, round(z + (q + .6) * math.sin(k * math.pi / 4)), log('stripped_oak_log'))
    for x in range(w // 2 - 1, w // 2 + 2): g.put(x, 1, d - 4, st('mud_brick', 'north'))
    for x in (0, 1, w - 3, w - 2): g.put(x, 1, d - 3, log('hay_block', r.choice('xyz'))); 
    g.put(1, 2, d - 3, log('hay_block', 'x')); g.put(w - 3, 1, d - 2, 'composter'); g.put(w // 2, 2, 2, 'decorated_pot')
    return g


def farm(w, d, r):
    """Champ irrigué, murets, épouvantail et cabane à outils."""
    g = Grid(); crop = r.choice(['wheat[age=7]', 'wheat[age=7]', 'carrots[age=7]', 'potatoes[age=7]'])
    for x in range(w):
        for z in range(d):
            if x in (0, w - 1) or z in (0, d - 1):
                g.put(x, 0, z, 'coarse_dirt')
                if (x + z) % 7 and abs(x - w // 2) > 1: g.put(x, 1, z, 'mud_brick_wall' if (x + z) % 3 else 'oak_fence')
            elif x == w // 2: g.put(x, 0, z, 'water'); g.put(x, 1, z, 'lily_pad') if r.random() < .2 else None
            else: g.put(x, 0, z, 'farmland[moisture=7]'); g.put(x, 1, z, crop if z % 5 else 'air')
    g.box(w // 2 - 1, 0, d // 2, w // 2 + 1, 0, d // 2, 'oak_planks'); x = 3
    g.box(x, 1, 3, x, 2, 3, 'oak_fence'); g.put(x, 3, 3, log('hay_block')); g.put(x, 4, 3, 'carved_pumpkin[facing=south]')
    for k in (-1, 1): g.put(x + k, 2, 3, 'oak_fence')
    X = w - 4; g.box(X, 1, 1, X + 2, 3, 3, 'mud_bricks'); g.box(X, 4, 1, X + 2, 4, 3, sl('acacia')); g.put(X + 1, 1, 3, trap('acacia', 'south')); g.put(X, 1, 4, 'composter'); g.put(X + 2, 1, 4, 'barrel[facing=up]')
    return g


def market(cols, post='oak', ground='packed_mud'):
    """Étals à toits de toile en pente, étagères garnies et lampions."""
    goods = ['melon', 'pumpkin', log('hay_block'), 'barrel[facing=up]', 'composter', 'decorated_pot', 'cake', 'flower_pot', 'brown_mushroom_block', 'honeycomb_block']
    def f(w, d, r):
        g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, ground); K = r.sample(cols, len(cols))
        for i, x in enumerate(range(0, w - 4, 6)):
            for j, z in enumerate(range(0, d - 4, 5)):
                c = K[(i + j) % len(K)]
                for a in (0, 4): g.box(x + a, 1, z, x + a, 3, z, f'{post}_fence'); g.box(x + a, 1, z + 3, x + a, 2, z + 3, f'{post}_fence')
                for a in range(5):
                    m = f'{c}_wool' if a % 2 else 'white_wool'; g.put(x + a, 4, z, m); g.put(x + a, 4, z + 1, m) if False else None
                    g.put(x + a, 4, z + 1, f'{c}_carpet' if False else m); g.put(x + a, 3, z + 2, m); g.put(x + a, 3, z + 3, m)
                for a in range(1, 4): g.put(x + a, 1, z + 2, f'{post}_planks' if False else r.choice(goods[:6])); g.put(x + a, 1, z, r.choice(goods))
                g.put(x + 2, 3, z + 1, 'lantern[hanging=true]')
        for x in range(1, w - 1, 4): g.put(x, 1, d - 1, r.choice(['decorated_pot', 'barrel[facing=up]', 'azalea']))
        return g
    return f


# --- 3. Antiquité ----------------------------------------------------------
def column(g, x, z, y0, y1):
    g.put(x, y0, z, 'chiseled_quartz_block'); g.box(x, y0 + 1, z, x, y1 - 1, z, 'quartz_pillar[axis=y]'); g.put(x, y1, z, 'chiseled_quartz_block')


def villa(w, d, r):
    """Domus : portique, façade à soubassement rouge, atrium ouvert avec bassin, toits de tuiles."""
    g = Grid(); m = r.choice(['smooth_sandstone', 'calcite', 'white_terracotta', 'yellow_terracotta']); h = 5; z1 = d - 4; big = min(w, d) > 11
    g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_sandstone'); body(g, 1, 1, 1, w - 2, h, z1, m); body(g, 1, 1, 1, w - 2, 1, z1, 'red_terracotta'); body(g, 1, 2, 1, w - 2, 2, z1, 'cut_sandstone')
    cornice(g, 1, h, 1, w - 2, z1, 'smooth_sandstone')
    for f in faces(g, 1, 1, w - 2, z1):
        for u in f.bays(3, 2):
            if f.side == 's' and abs(u - f.n // 2) < 2: continue
            window(f, u, 3, 2, sill='sandstone', shut='spruce' if f.n > 8 else None)
    if big:                                                                 # quatre ailes autour de l'atrium
        q = 3
        for (a, b, c, e, ax) in ((1, 1, w - 2, 1 + q, 'x'), (1, z1 - q, w - 2, z1, 'x')): roof(g, a, h + 1, b, c, e, ax, 'brick', m, over=0)
        for (a, b, c, e) in ((1, 2 + q, 1 + q, z1 - q - 1), (w - 2 - q, 2 + q, w - 2, z1 - q - 1)):
            if e >= b: roof(g, a, h + 1, b, c, e, 'z', 'brick', m, over=0)
        X0, X1, Z0, Z1 = 2 + q, w - 3 - q, 2 + q, z1 - q - 1
        if Z1 >= Z0: g.box(X0, 0, Z0, X1, 0, Z1, 'water'); g.walls(X0, 0, Z0, X1, 0, Z1, 'smooth_quartz'); g.put(w // 2, 1, Z0, 'azalea')
    else: roof(g, 1, h + 1, 1, w - 2, z1, 'x', 'brick', m)
    for x in range(1, w - 1, 2): column(g, x, d - 2, 1, h - 1)              # portique
    g.box(0, h, d - 3, w - 1, h, d - 1, sl('smooth_sandstone', 'top')); 
    for x in range(0, w): g.put(x, h + 1, d - 2, st('brick', 'north')); g.put(x, h + 1, d - 1, None)
    f = Face(g, 's', 1, 1, w - 2, z1); doorway(f, f.n // 2, 1, 'dark_oak', frame='chiseled_sandstone', lamps=None)
    g.put(w // 2, h - 1, d - 3, 'lantern[hanging=true]')
    for x in (0, w - 1):
        for z in (d - 1, 0): g.put(x, 1, z, r.choice(['azalea', 'flowering_azalea', 'decorated_pot']))
    if big: g.put(w // 2, 1, z1 - 1, 'lantern[hanging=false]')
    return g


def insula(w, d, r):
    """Immeuble romain : boutiques sous arcades, balcons de bois, toit de tuiles bas."""
    g = Grid(); m = r.choice(['bricks', 'yellow_terracotta', 'smooth_sandstone', 'orange_terracotta']); n = r.choice([2, 3]); z1 = d - 3; h = 4 + 3 * n
    g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_sandstone'); body(g, 1, 1, 1, w - 2, 4, z1, 'smooth_sandstone'); body(g, 1, 5, 1, w - 2, h, z1, m)
    for k in range(n): g.walls(1, 5 + 3 * k - 1, 1, w - 2, 5 + 3 * k - 1, z1, 'cut_sandstone'); g.box(2, 4 + 3 * k, 2, w - 3, 4 + 3 * k, z1 - 1, 'oak_planks')
    cornice(g, 1, h, 1, w - 2, z1, 'sandstone'); roof(g, 1, h + 1, 1, w - 2, z1, 'x', 'brick', m)
    for f in faces(g, 1, 1, w - 2, z1):
        for u in f.bays(3, 1):
            for k in range(n): window(f, u, 5 + 3 * k, 2, sill='sandstone' if f.side != 's' or k % 2 == 0 else None)
            if f.side == 's' and u + 1 < f.n: f.box(u, 1, 0, u + 1, 2, 0, None); f.put(u, 3, 0, st('sandstone', '<l>', 'top')); f.put(u + 1, 3, 0, st('sandstone', '<r>', 'top')); f.put(u, 1, 0, r.choice(['barrel[facing=up]', 'decorated_pot'])); f.put(u, 1, -2, 'lantern[hanging=false]')
        if f.side == 's':
            f.box(1, 7, 1, f.n - 2, 7, 1, sl('spruce', 'top')); f.box(1, 8, 1, f.n - 2, 8, 1, 'spruce_fence') if n > 1 else None
            c = r.choice(['red', 'orange', 'white']); 
            for u in range(f.n): f.put(u, 4, 1, f'{c}_wool' if u % 2 else 'white_wool')
    return g


def temple(w, d, r):
    """Temple périptère : degrés, colonnes à chapiteaux, frise, fronton orné."""
    g = Grid(); h = 9
    for k in range(3): g.box(k, k, k, w - 1 - k, k, d - 1 - k, 'smooth_quartz') if k < 2 else None
    for f in faces(g, 1, 1, w - 2, d - 2):
        for u in range(f.n): f.put(u, 1, 1, st('smooth_quartz'))
    x0, x1, z0, z1 = 1, w - 2, 1, d - 2
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            if ((x in (x0, x1) and (z - z0) % 2 == 0) or (z in (z0, z1) and (x - x0) % 2 == 0)): column(g, x, z, 2, h - 1)
    if (z1 - z0) % 2:
        for x in (x0, x1): column(g, x, z1, 2, h - 1)
    g.walls(x0, h, z0, x1, h, z1, 'smooth_quartz'); cornice(g, x0, h + 1, z0, x1, z1, 'smooth_quartz'); g.box(x0, h + 1, z0, x1, h + 1, z1, 'quartz_bricks')
    for f in faces(g, x0, z0, x1, z1):
        for u in range(1, f.n, 3): f.put(u, h, 0, 'light_blue_terracotta')
        for u in range(2, f.n, 3): f.put(u, h, 0, 'chiseled_quartz_block')
    a0, a1, b0, b1 = x0 + 2, x1 - 2, z0 + 2, z1 - 2; body(g, a0, 2, b0, a1, h, b1, 'calcite'); body(g, a0, 2, b0, a1, 2, b1, 'smooth_sandstone')
    f = Face(g, 's', a0, b0, a1, b1); u = f.n // 2; f.box(u - 1, 2, 0, u + 1, 5, 0, 'chiseled_quartz_block'); f.box(u, 2, 0, u, 4, 0, None)
    g.put(w // 2, 2, b0 + 1, 'gold_block'); g.put(w // 2, 3, b0 + 1, 'lantern[hanging=false]')
    top = roof(g, x0, h + 2, z0, x1, z1, 'z', 'cut_copper' if r.random() < .4 else 'brick', 'smooth_quartz', 'quartz', over=1)
    for z in (z1, z0):
        g.put(w // 2, h + 3, z, 'gold_block'); g.put(w // 2 - 2, h + 2, z, 'light_blue_terracotta'); g.put(w // 2 + 2, h + 2, z, 'light_blue_terracotta')
    for z in (0, d - 1): g.put(w // 2, top + 1, z, 'lightning_rod[facing=up]')
    for x in (w // 2 - 3, w // 2 + 3): g.box(x, 1, d - 1, x, 2, d - 1, 'chiseled_quartz_block'); g.put(x, 3, d - 1, 'campfire[lit=true]')
    return g


def baths(w, d, r):
    """Thermes : bassin turquoise à degrés, péristyle, niches et statue."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_quartz'); g.box(3, 0, 3, w - 4, 0, d - 4, 'water')
    for x in range(3, w - 3):
        for z in (3, d - 4): g.put(x, 0, z, 'prismarine_bricks')
    for z in range(3, d - 3):
        for x in (3, w - 4): g.put(x, 0, z, 'prismarine_bricks')
    for x in range(1, w - 1, 3):
        for z in (1, d - 2): column(g, x, z, 1, 5)
    for z in range(1, d - 1, 3):
        for x in (1, w - 2): column(g, x, z, 1, 5)
    corners(g, 1, 1, 1, w - 2, 5, d - 2, 'quartz_pillar[axis=y]')
    g.walls(1, 6, 1, w - 2, 6, d - 2, 'smooth_quartz'); cornice(g, 1, 6, 1, w - 2, d - 2, 'smooth_quartz'); 
    for f in faces(g, 1, 1, w - 2, d - 2):
        for u in range(f.n): f.put(u, 7, 0, st('brick')); f.put(u, 6, -1, sl('smooth_quartz', 'top')); f.put(u, 7, -1, sl('brick')) if 0 < u < f.n - 1 else None
    g.walls(1, 1, 1, w - 2, 5, 1, 'calcite') if False else g.box(2, 1, 1, w - 3, 5, 1, 'calcite')
    for x in range(3, w - 3, 3): g.box(x, 2, 1, x, 3, 1, None); g.put(x, 2, 1, 'decorated_pot'); g.put(x, 1, 1, 'light_blue_terracotta')
    c, e = w // 2, d // 2; g.put(c, 0, e, 'sea_lantern'); g.put(c, 1, e, 'chiseled_quartz_block'); g.put(c, 2, e, 'quartz_pillar[axis=y]'); g.put(c, 3, e, 'gold_block')
    for x in (2, w - 3): g.put(x, 1, d - 3, 'flowering_azalea'); g.put(x, 1, 2, 'lantern[hanging=false]')
    return g


# --- 4. Moyen Âge ----------------------------------------------------------
def timber(w, d, r):
    """Maison à colombages : rez de pierre, étage en encorbellement, toit raide, lucarnes, cheminée."""
    g = Grid(); wl = r.choice(['white_terracotta', 'calcite', 'mushroom_stem', 'yellow_terracotta', 'smooth_sandstone']); lg = r.choice(['dark_oak', 'spruce', 'dark_oak'])
    rf, tr = r.choice([('dark_oak', 'spruce'), ('spruce', 'dark_oak'), ('mangrove', 'dark_oak'), ('deepslate_tile', 'spruce'), ('brick', 'dark_oak')]); L = f'stripped_{lg}_log'; W = f'{lg}_log'
    x0, x1, z0, z1 = 2, w - 3, 2, d - 5; two = min(w, d) > 11 and r.random() < .6; h = 8 if two else 5
    g.box(x0, 0, z0, x1, 0, z1, 'cobblestone'); body(g, x0, 1, z0, x1, 4, z1, 'cobblestone'); corners(g, x0, 1, z0, x1, 4, z1, 'stone_bricks'); 
    X0, X1, Z0, Z1 = x0 - 1, x1 + 1, z0 - 1, z1 + 1                         # encorbellement
    g.box(X0, 4, Z0, X1, 4, Z1, f'{lg}_planks'); band(g, X0, 4, Z0, X1, Z1, W); H = 4 + (6 if two else 3)
    body(g, X0, 5, Z0, X1, H, Z1, wl); corners(g, X0, 5, Z0, X1, H, Z1, log(L))
    if two: band(g, X0, 8, Z0, X1, Z1, L); g.box(X0 + 1, 8, Z0 + 1, X1 - 1, 8, Z1 - 1, f'{lg}_planks'); corners(g, X0, 8, Z0, X1, 8, Z1, log(L))
    for f in faces(g, X0, Z0, X1, Z1):
        for u in range(1, f.n - 1, 2): f.put(u, 3, 0, st(lg, '<i>', 'top'))   # corbeaux
        bs = f.bays(4, 2)
        for y in (5, 9) if two else (5,):
            for u in bs: window(f, u, y + (1 if not two else 0), 2, sill=None, shut=lg if f.n > 8 else None, box=lg if f.side == 's' and y == 5 and two else None, r=r)
            for u in range(1, f.n - 1):
                if all(abs(u - b) > 1 for b in bs) and (u % 2 == 0): f.box(u, y, 0, u, y + 2, 0, log(L))
    axis = 'x' if w >= d - 2 and r.random() < .5 else 'z'
    top = roof(g, X0, H + 1, Z0, X1, Z1, axis, rf, wl, tr, over=1, steep=min(w, d) > 9 and r.random() < .7)
    fs = 's' if axis == 'x' else 'e'; f = Face(g, fs, X0, Z0, X1, Z1)
    if f.n > 8: dormer(f, f.n // 2, H + 2, -1, rf, wl)
    ff = Face(g, 's', X0, Z0, X1, Z1)
    if axis == 'z': window(ff, ff.n // 2, H + 1, 2, glass='glass_pane'); ff.put(ff.n // 2, H + 3, 0, log(L, '<a>'))
    f = Face(g, 's', x0, z0, x1, z1); u = f.n // 2; doorway(f, u, 1, lg, frame='stone_bricks', lamps=None); f.put(u, 3, 0, 'chiseled_stone_bricks'); f.put(u + 2 if u + 2 < f.n else u - 2, 3, 1, 'lantern[hanging=true]')
    for q in faces(g, x0, z0, x1, z1):
        for v in q.bays(4, 2):
            if q.side != 's' or abs(v - u) > 1: q.put(v, 2, 0, 'glass_pane'); q.put(v, 1, 1, 'barrel[facing=up]' if r.random() < .3 else None) if q.side == 's' else None
    cx = X1 - 1; cz = Z0 + 1; g.box(cx, 1, cz, cx, top + 1, cz, 'bricks'); g.put(cx, top + 2, cz, 'campfire[lit=true]')
    garden(g, w, d, r, d - 3, 'cobblestone', w // 2, 'spruce_fence' if r.random() < .5 else None, ['barrel[facing=up]', log('hay_block', 'x'), 'composter', log('spruce_log', 'x')])
    return g


def tavern(w, d, r):
    """Auberge en L : deux corps de toits croisés, porche sur poteaux, enseigne et tonneaux."""
    g = Grid(); wl = r.choice(['white_terracotta', 'calcite', 'bricks']); L = 'stripped_spruce_log'; rf = r.choice(['dark_oak', 'mangrove', 'deepslate_tile']); z1 = d - 4; m = w // 2
    g.box(1, 0, 1, w - 2, 0, z1, 'cobblestone'); body(g, 1, 1, 1, w - 2, 3, z1 - 3, 'stone_bricks'); body(g, 1, 1, 1, m, 3, z1, 'stone_bricks'); g.box(2, 1, z1 - 3, m - 1, 3, z1 - 3, None)
    body(g, 1, 4, 1, w - 2, 7, z1 - 3, wl); body(g, 1, 4, 1, m, 7, z1, wl); g.box(2, 5, z1 - 3, m - 1, 7, z1 - 3, None); band(g, 1, 4, 1, w - 2, z1 - 3, L); band(g, 1, 4, 1, m, z1, L); g.box(2, 4, 2, m - 1, 4, z1 - 1, 'spruce_planks'); g.box(m, 4, 2, w - 3, 4, z1 - 4, 'spruce_planks')
    corners(g, 1, 1, 1, m, 7, z1, log(L)); g.box(w - 2, 1, 1, w - 2, 7, 1, log(L)); g.box(w - 2, 1, z1 - 3, w - 2, 7, z1 - 3, log(L))
    for f, st_ in ((Face(g, 's', 1, 1, m, z1), 0), (Face(g, 's', m, 1, w - 2, z1 - 3), 1), (Face(g, 'w', 1, 1, m, z1), 0), (Face(g, 'e', 1, 1, w - 2, z1 - 3), 0), (Face(g, 'n', 1, 1, w - 2, z1), 0)):
        for u in f.bays(3, 2): window(f, u, 5, 2, shut='spruce' if f.n > 7 else None); f.put(u, 2, 0, 'glass_pane')
    roof(g, 1, 8, 1, w - 2, z1 - 3, 'x', rf, wl, 'spruce'); top = roof(g, 1, 8, 1, m, z1, 'z', rf, wl, 'spruce'); window(Face(g, 's', 1, 1, m, z1), (m - 1) // 2, 8, 2)
    f = Face(g, 's', m, 1, w - 2, z1 - 3); u = f.n // 2; doorway(f, u, 1, 'spruce', lamps=None)
    for a in range(1, f.n): f.put(a, 4, 1, st(rf)) ; f.put(a, 3, 2, st(rf)); f.put(a, 0, 1, 'spruce_planks'); f.put(a, 0, 2, 'spruce_planks')
    for a in (1, f.n - 1): f.box(a, 1, 2, a, 2, 2, 'spruce_fence')
    f.put(u + 1, 3, 1, 'lantern[hanging=true]')
    for a, b in ((f.n - 1, 'barrel[facing=<o>]'), (f.n - 2, 'barrel[facing=up]')): f.put(a, 1, 1, b)
    g.box(2, 1, 2, 2, top + 1, 2, 'cobblestone'); g.put(2, top + 2, 2, 'campfire[lit=true]')
    garden(g, w, d, r, d - 3, 'cobblestone', m + u, None, ['barrel[facing=up]', log('hay_block', 'x'), log('spruce_log', 'z')])
    return g


def church(w, d, r):
    """Église : contreforts, vitraux en ogive, rosace, clocher à flèche."""
    g = Grid(); m = 'stone_bricks'; c = w // 2; q = 3 if w < 15 else 4; h = 8; z1 = d - 6
    g.box(c - q - 1, 0, 0, c + q + 1, 0, d - 1, m); body(g, c - q, 1, 1, c + q, h, z1, m); roof(g, c - q, h + 1, 1, c + q, z1, 'z', 'deepslate_tile', m, 'stone_brick', steep=True)
    for s in 'ew':
        f = Face(g, s, c - q, 1, c + q, z1)
        for u in range(0, f.n, 3): f.box(u, 1, 1, u, 5, 1, m); f.put(u, 6, 1, 'stone_bricks'); f.box(u, 7, 1, u, 8, 1, 'stone_brick_wall'); f.put(u, 9, 1, 'lightning_rod[facing=up]')
        for u in range(1, f.n - 1, 3):
            col = r.choice(['blue', 'red', 'purple', 'cyan']); f.box(u, 3, 0, u + 1, 6, 0, f'{col}_stained_glass_pane'); f.put(u, 7, 0, st('stone_brick', '<l>', 'top')); f.put(u + 1, 7, 0, st('stone_brick', '<r>', 'top')); f.box(u, 2, 1, u + 1, 2, 1, st('stone_brick', '<i>', 'top'))
    t = 2; z0 = d - 6; H = 17                                               # clocher
    body(g, c - t, 1, z0, c + t, H, z0 + 4, m)
    for f in faces(g, c - t, z0, c + t, z0 + 4):
        for u in (0, 4): f.box(u, 1, 1, u, 4, 1, m) if f.side != 'n' else None; f.put(u, 5, 1, st('stone_brick')) if f.side != 'n' else None
        f.box(1, H - 4, 0, 3, H - 2, 0, None); f.put(1, H - 2, 0, st('stone_brick', '<l>', 'top')); f.put(3, H - 2, 0, st('stone_brick', '<r>', 'top')); f.box(1, H - 4, 0, 3, H - 4, 0, 'stone_brick_wall')
        f.box(2, 8, 0, 2, 10, 0, 'glass_pane') if f.side != 's' else None
    cornice(g, c - t, H, z0, c + t, z0 + 4, 'stone_brick'); cornice(g, c - t, 11, z0, c + t, z0 + 4, 'stone_brick')
    g.box(c - 1, H - 5, z0 + 1, c + 1, H - 5, z0 + 3, 'spruce_planks'); g.put(c, H - 2, z0 + 2, 'bell[attachment=ceiling,facing=north]'); g.put(c, H - 1, z0 + 2, 'spruce_planks')
    y = H + 1
    for k in range(3):
        g.walls(c - 2 + k, y, z0 + k, c + 2 - k, y + 1, z0 + 4 - k, 'deepslate_tiles') if k < 2 else g.box(c, y, z0 + 2, c, y + 3, z0 + 2, 'deepslate_tiles')
        if k < 2:
            for f in faces(g, c - 2 + k, z0 + k, c + 2 - k, z0 + 4 - k):
                for u in range(f.n): f.put(u, y + 2, 0, st('deepslate_tile'))
        y += 3
    g.put(c, y + 1, z0 + 2, 'gold_block'); g.put(c, y + 2, z0 + 2, 'lightning_rod[facing=up]')
    f = Face(g, 's', c - t, z0, c + t, z0 + 4); doorway(f, 2, 1, 'dark_oak', lamps=None); f.put(1, 3, 0, st('stone_brick', '<l>', 'top')); f.put(3, 3, 0, st('stone_brick', '<r>', 'top')); f.put(2, 3, 0, 'chiseled_stone_bricks')
    for a, b, k in ((2, 7, 'yellow'), (1, 7, 'red'), (3, 7, 'red'), (2, 6, 'blue'), (2, 8, 'blue')): f.put(a, b, 0, f'{k}_stained_glass')
    g.box(c, 1, z0, c, 3, z0, None); g.put(c, 1, 3, 'gold_block'); g.put(c, 2, 3, 'lantern[hanging=false]'); g.put(c, 1, z1 // 2, 'lantern[hanging=false]')
    for x in (0, w - 1):
        for z in range(2, d - 2, 4): g.box(x, 1, z, x, r.choice([1, 2]), z, r.choice(['stone_brick_wall', 'mossy_cobblestone_wall'])) if abs(x - c) > q + 1 else None
    return g


def windmill(w, d, r):
    """Moulin tronconique à calotte de bois et grandes ailes entoilées."""
    g = Grid(); c, e = w // 2, d // 2 - 1; Q = min(w, d) // 2 - 2
    for y in range(1, 13):
        q = Q - (y > 5) - (y > 10) * (Q > 4); g.tube(c, y, y, e, q, 'cobblestone' if y < 5 else 'stripped_spruce_wood[axis=y]' if y == 5 else 'mushroom_stem')
    q = Q - 1; g.disc(c, 5, e, Q + 1, sl('spruce', 'top'), Q - 1); 
    for k in range(16): g.put(round(c + (Q + 1) * math.cos(k * math.pi / 8)), 6, round(e + (Q + 1) * math.sin(k * math.pi / 8)), 'spruce_fence')
    for y, rr in enumerate((q + .5, q, q - 1, q - 2), 13):
        if rr >= 0: g.disc(c, y, e, rr, 'dark_oak_planks')
    z = e + Q + 1; hy = 11; g.box(c, hy, e, c, hy, z, log('stripped_oak_log', 'z')); g.put(c, hy, z, 'oak_planks')
    L = min(w // 2, 6)
    for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(1, L + 2):
            if abs(a * k) > w // 2: continue
            g.put(c + a * k, hy + b * k, z, 'spruce_fence')
            if k > 1: g.put(c + a * k + b, hy + b * k - a, z, 'white_wool' if k % 2 else 'white_terracotta'); 
    f = Face(g, 's', c - Q, e - Q, c + Q, e + Q); doorway(f, Q, 1, 'spruce', lamps=None)
    for y in (3, 8): g.put(c - Q + (y > 5), y, e, 'glass_pane'); g.put(c + Q - (y > 5), y, e, 'glass_pane'); g.put(c, y, e - Q + (y > 5), 'glass_pane')
    g.put(c, 1, e, 'lantern[hanging=false]')
    for x, zz in ((1, d - 2), (2, d - 2), (1, d - 3), (w - 2, d - 2)): g.put(x, 1, zz, r.choice([log('hay_block'), 'barrel[facing=up]', 'composter']))
    return g


def watchtower(w, d, r):
    """Tour de guet : fruit à la base, mâchicoulis, hourds et bannières."""
    g = Grid(); c, e = w // 2, d // 2; q = 3; H = 15; g.box(c - 4, 0, e - 4, c + 4, 0, e + 4, 'cobblestone')
    body(g, c - q, 1, e - q, c + q, H, e + q, 'stone_bricks'); body(g, c - q, 1, e - q, c + q, 4, e + q, 'cobblestone')
    for f in faces(g, c - q, e - q, c + q, e + q):
        for u in (0, 6): f.box(u, 1, 1, u, 3, 1, 'cobblestone'); f.put(u, 4, 1, st('cobblestone'))
        for u in range(-1, f.n + 1): f.put(u, H - 1, 1, st('stone_brick', '<i>', 'top')); f.put(u, H, 1, 'stone_bricks'); f.put(u, H + 1, 1, 'stone_bricks' if u % 2 else sl('stone_brick'))
        for y in (6, 10): f.box(3, y, 0, 3, y + 1, 0, 'iron_bars')
        f.put(2, 12, 1, 'red_wall_banner[facing=<o>]'); f.put(4, 12, 1, 'red_wall_banner[facing=<o>]')
    g.box(c - q, H, e - q, c + q, H, e + q, 'spruce_planks'); corners(g, c - q, H + 1, e - q, c + q, H + 3, e + q, log('stripped_spruce_log')); g.hip(c - q - 1, H + 4, e - q - 1, c + q + 1, e + q + 1, 'dark_oak'); g.put(c, H + 3, e, 'lantern[hanging=true]')
    f = Face(g, 's', c - q, e - q, c + q, e + q); doorway(f, 3, 1, 'spruce', lamps=None)
    for x, z in ((1, d - 2), (w - 2, d - 2), (w - 2, 1)): g.put(x, 1, z, r.choice(['barrel[facing=up]', log('hay_block', 'x'), 'target']))
    return g


# --- 5. Renaissance --------------------------------------------------------
def palazzo(w, d, r):
    """Palais : bossages et arcades, pilastres, balcon, corniches et toit à lucarnes."""
    g = Grid(); wl = r.choice(['orange_terracotta', 'yellow_terracotta', 'white_terracotta', 'pink_terracotta', 'calcite']); T = 'quartz'; n = 3 if min(w, d) > 11 and r.random() < .6 else 2
    x0, x1, z0, z1 = 1, w - 2, 1, d - 3; h = 5 + 4 * (n - 1); g.box(0, 0, 0, w - 1, 0, d - 1, 'polished_andesite')
    body(g, x0, 1, z0, x1, 4, z1, 'polished_andesite'); body(g, x0, 5, z0, x1, h, z1, wl); corners(g, x0, 1, z0, x1, h, z1, 'quartz_bricks')
    for y in range(5, h, 4): body(g, x0, y, z0, x1, y, z1, 'smooth_quartz'); g.box(x0 + 1, y, z0 + 1, x1 - 1, y, z1 - 1, 'oak_planks')
    for f in faces(g, x0, z0, x1, z1):
        B = f.bays(3, 2)
        for u in range(1, f.n - 1):
            if u not in B and (u - B[0]) % 3 == (1 if len(B) > 1 else 9): f.box(u, 6, 0, u, h, 0, 'quartz_pillar[axis=y]') if n == 3 else None
        for u in B:
            for k in range(1, n):
                y = 6 + 4 * (k - 1); window(f, u, y, 3 if k == 1 else 2, sill=T, lintel=None); f.put(u, y + (3 if k == 1 else 2), 1, sl('smooth_quartz')) if y + 3 <= h else None
                if f.n > 8: f.box(u - 1, y, 1, u - 1, y + 1, 1, trap('dark_oak')); f.box(u + 1, y, 1, u + 1, y + 1, 1, trap('dark_oak'))
            if f.side in 'sn': f.box(u, 1, 0, u, 3, 0, None); f.box(u, 1, -1, u, 3, -1, 'glass_pane' if u != f.n // 2 else None); f.put(u, 4, 0, 'chiseled_stone_bricks')
            else: window(f, u, 2, 2)
    cornice(g, x0, 5, z0, x1, z1, 'stone_brick'); cornice(g, x0, h + 1, z0, x1, z1, 'smooth_quartz'); g.box(x0, h + 1, z0, x1, h + 1, z1, 'smooth_quartz')
    rf = r.choice(['deepslate_tile', 'brick', 'deepslate_tile', 'waxed_oxidized_cut_copper']); g.hip(x0, h + 2, z0, x1, z1, rf, 4)
    f = Face(g, 's', x0, z0, x1, z1); u = f.n // 2
    for v in ([u - 3, u + 3] if f.n > 10 else [u]): dormer(f, v, h + 3, -1, rf, 'smooth_quartz', depth=2)
    f.box(u - 2, 5, 1, u + 2, 5, 1, sl('smooth_quartz', 'top')); f.box(u - 2, 6, 1, u + 2, 6, 1, 'diorite_wall'); doorway(f, u, 1, 'dark_oak', lamps=None)  # balcon
    for x in (x0 + 2, x1 - 2): g.box(x, h + 2, z0 + 2, x, h + 6, z0 + 2, 'bricks'); g.put(x, h + 7, z0 + 2, 'campfire[lit=true]') if x == x0 + 2 else None
    for x in (0, w - 1): g.put(x, 1, d - 1, 'stone_brick_wall'); g.put(x, 2, d - 1, 'lantern[hanging=false]')
    for x in (w // 2 - 3, w // 2 + 3): g.put(x, 1, d - 1, 'flowering_azalea')
    for k in range(n): g.put(w // 2, 1 + 4 * k + (k > 0), z0 + 2, 'lantern[hanging=false]')
    return g


def canal(w, d, r):
    """Rang de maisons étroites à pignons à redents, couleurs alternées."""
    g = Grid(); z1 = d - 3; P = r.sample(['bricks', 'yellow_terracotta', 'white_terracotta', 'red_terracotta', 'gray_terracotta', 'light_blue_terracotta', 'orange_terracotta'], 3)
    g.box(0, 0, 0, w - 1, 0, d - 1, 'stone_bricks'); n = 3 if w >= 15 else 2; k0 = (w - 5 * n) // 2
    for i in range(n):
        a = k0 + 5 * i; b = a + 4; h = r.choice([8, 9, 11, 12]); m = P[i]; f = Face(g, 's', a, 1, b, z1)
        body(g, a, 1, 1, b, h, z1, m); body(g, a, 1, 1, b, 1, z1, 'stone_bricks'); roof(g, a, h + 1, 1, b, z1 - 1, 'z', 'deepslate_tile', m, over=0)
        for ff in (f, Face(g, 'n', a, 1, b, z1)):
            for y in range(6, h - 1, 4 if h > 10 else 3): window(ff, 1, y, 2); window(ff, 3, y, 2); ff.box(0, y - 1, 1, 4, y - 1, 1, sl('smooth_quartz', 'top')) if ff is f else None
            for q, (u0, u1) in enumerate(((0, 4), (0, 4), (1, 3), (1, 3), (2, 2))): ff.box(u0, h + q, 0, u1, h + q, 0, m)          # pignon à redents
            for u, y in ((0, h + 2), (4, h + 2), (1, h + 4), (3, h + 4), (2, h + 5)): ff.put(u, y, 0, sl('smooth_quartz'))
            ff.put(2, h + 1, 0, 'glass_pane'); ff.put(2, h + 3, 0, 'chiseled_quartz_block')
        doorway(f, 1, 1, r.choice(['dark_oak', 'mangrove', 'warped']), lamps=None); window(f, 3, 2, 2, sill='smooth_quartz'); f.put(1, 3, 0, 'glass_pane'); f.put(2, 1, 1, r.choice(['azalea', 'flowering_azalea', 'barrel[facing=up]'])); f.put(1, 0, 1, 'smooth_stone')
        f.put(2, h + 1, 1, 'stripped_oak_log[axis=z]'); f.put(2, 3, 1, 'lantern[hanging=true]') if False else None
        for y in (2, 6): g.put(a + 2, y, 3, 'lantern[hanging=false]') if y == 2 else None
    for x in range(1, w, 4): g.put(x, 1, d - 1, 'stone_brick_wall')
    return g


def domed(w, d, r):
    """Rotonde : plan centré, portique à fronton, tambour à fenêtres, coupole nervurée et lanternon."""
    g = Grid(); c, e = w // 2, d // 2 - 1; q = min(w, d) // 2 - 2; g.box(0, 0, 0, w - 1, 0, d - 1, 'polished_andesite'); g.box(c - q - 1, 0, e - q - 1, c + q + 1, 0, e + q + 1, 'smooth_quartz')
    body(g, c - q, 1, e - q, c + q, 7, e + q, 'calcite'); body(g, c - q, 1, e - q, c + q, 1, e + q, 'polished_andesite'); corners(g, c - q, 1, e - q, c + q, 7, e + q, 'quartz_bricks')
    g.box(c - q, 8, e - q, c + q, 8, e + q, 'smooth_quartz'); cornice(g, c - q, 8, e - q, c + q, e + q, 'smooth_quartz')
    for f in faces(g, c - q, e - q, c + q, e + q):
        for u in range(0, f.n, 2): f.box(u, 1, 0, u, 7, 0, 'quartz_pillar[axis=y]')
        for u in range(1, f.n, 2): f.box(u, 3, 0, u, 5, 0, 'light_blue_stained_glass_pane')
        for u in range(0, f.n, 2): f.put(u, 9, 0, 'diorite_wall')
    Q = q - 1; g.tube(c, 9, 12, e, Q, 'calcite')
    for k in range(8):
        a = k * math.pi / 4; X, Z = round(c + Q * math.cos(a)), round(e + Q * math.sin(a)); g.box(X, 10, Z, X, 11, Z, 'light_blue_stained_glass')
    g.disc(c, 13, e, Q + 1, 'smooth_quartz', Q - 1); m = r.choice(['waxed_oxidized_copper', 'waxed_oxidized_copper', 'bricks', 'waxed_weathered_copper']); g.dome(c, 13, e, Q, m, Q + 1)
    for k in range(8):
        a = k * math.pi / 4
        for y in range(Q + 1):
            rr = Q * max(0, 1 - (y / (Q + 1.4)) ** 2) ** .5; g.put(round(c + rr * math.cos(a)), 13 + y, round(e + rr * math.sin(a)), 'waxed_oxidized_cut_copper' if 'copper' in m else 'smooth_quartz')
    y = 14 + Q; g.disc(c, y, e, 1, 'smooth_quartz'); corners(g, c - 1, y + 1, e - 1, c + 1, y + 2, e + 1, 'quartz_pillar[axis=y]'); g.put(c, y + 1, e, 'lantern[hanging=false]'); g.box(c - 1, y + 3, e - 1, c + 1, y + 3, e + 1, sl('smooth_quartz')); g.put(c, y + 4, e, 'gold_block') if False else g.put(c, y + 3, e, 'gold_block'); g.put(c, y + 4, e, 'lightning_rod[facing=up]')
    z = e + q; 
    for x in (c - 3, c - 1, c + 1, c + 3): column(g, x, z + 2, 1, 5) if z + 2 < d else None
    g.box(c - 3, 6, z + 1, c + 3, 6, z + 2, 'smooth_quartz')
    for k in range(4): g.box(c - 3 + k, 7 + k, z + 1, c + 3 - k, 7 + k, z + 2, 'smooth_quartz') if k == 3 else [g.box(c - 3 + k, 7 + k, z + 1, c - 3 + k, 7 + k, z + 2, st('smooth_quartz', 'east')), g.box(c + 3 - k, 7 + k, z + 1, c + 3 - k, 7 + k, z + 2, st('smooth_quartz', 'west')), g.box(c - 2 + k, 7 + k, z + 1, c + 2 - k, 7 + k, z + 2, 'smooth_quartz')]
    g.put(c, 7, z + 2, 'gold_block'); g.box(c, 1, z, c, 3, z, None); g.put(c, 1, e, 'sea_lantern')
    return g


def jardin(w, d, r):
    """Jardin à la française : parterres, haies taillées, topiaires, fontaine à vasques."""
    g = Grid(); c, e = w // 2, d // 2
    for x in range(w):
        for z in range(d):
            a, b = abs(x - c), abs(z - e)
            if a < 2 or b < 2 or x in (0, w - 1) or z in (0, d - 1): g.put(x, 0, z, 'smooth_sandstone' if (x + z) % 5 else 'gravel'); continue
            g.put(x, 0, z, 'grass_block'); edge = a == 2 or b == 2 or x in (1, w - 2) or z in (1, d - 2)
            g.put(x, 1, z, 'oak_leaves[persistent=true]' if edge else ['poppy', 'cornflower', 'dandelion', 'allium'][(x > c) * 2 + (z > e)])
    q = min(3, min(w, d) // 2 - 2); g.disc(c, 0, e, q, 'smooth_quartz'); g.disc(c, 1, e, q, None); g.disc(c, 0, e, q - 1, 'water')
    for a in range(-q, q + 1):
        for b in range(-q, q + 1):
            if q - 1 + .3 < math.hypot(a, b) <= q + .3: g.put(c + a, 1, e + b, sl('smooth_quartz'))
    g.box(c, 0, e, c, 2, e, 'quartz_pillar[axis=y]'); g.disc(c, 3, e, 1, sl('smooth_quartz', 'top')); g.put(c, 3, e, 'chiseled_quartz_block'); g.put(c, 4, e, 'sea_lantern'); g.put(c, 5, e, sl('smooth_quartz'))
    for x, z in ((2, 2), (w - 3, 2), (2, d - 3), (w - 3, d - 3)):
        for y, rr in ((1, 0), (2, 1), (3, 1), (4, 0), (5, 0)): g.disc(x, y, z, rr, 'spruce_leaves[persistent=true]')
    for x, z in ((c - 2, 0), (c + 2, d - 1)): g.put(x, 1, z, st('oak', 'north' if z == 0 else 'south')) if False else None
    for x in (c - 3, c + 3):
        for z in (0, d - 1):
            if 0 <= x < w: g.put(x, 1, z, 'stone_brick_wall'); g.put(x, 2, z, 'lantern[hanging=false]')
    return g


# --- 6. Industrie ----------------------------------------------------------
def stack(g, x, z, H, m='bricks', smoke=True):
    """Cheminée d'usine fuselée, bagues de métal et fumée."""
    g.box(x - 1, 1, z - 1, x + 1, 6, z + 1, m); g.box(x - 1, 7, z - 1, x + 1, 7, z + 1, 'create:andesite_casing')
    for y in range(8, H + 1):
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): g.put(x + a, y, z + b, 'waxed_weathered_copper' if y % 6 == 0 else m)
    for f in faces(g, x - 1, z - 1, x + 1, z + 1): f.put(1, H, 1, st('brick', '<i>', 'top')) if False else None
    g.disc(x, H + 1, z, 1, 'polished_blackstone_bricks'); g.put(x, H, z, 'hay_block[axis=y]'); g.put(x, H + 1, z, 'campfire[lit=true,signal_fire=true]') if smoke else None


def factory(w, d, r):
    """Manufacture : pilastres, grandes baies cintrées, sheds vitrés, quai de chargement, tuyauterie."""
    g = Grid(); m = r.choice(['bricks', 'bricks', 'granite', 'red_terracotta']); I = 'create:industrial_iron_block'; h = 7; x0, x1, z0, z1 = 1, w - 2, 1, d - 4
    g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone'); g.box(0, 0, d - 3, w - 1, 0, d - 1, 'gravel'); body(g, x0, 1, z0, x1, h, z1, m); body(g, x0, 1, z0, x1, 1, z1, 'stone_bricks'); g.box(x0, h + 1, z0, x1, h + 1, z1, 'smooth_stone')
    for f in faces(g, x0, z0, x1, z1):
        B = f.bays(4, 2)
        for u in {0, f.n - 1} | {b + 2 for b in B if b + 2 < f.n - 1}: f.box(u, 1, 1, u, h, 1, m); f.put(u, 1, 1, 'stone_bricks'); f.put(u, h + 1, 1, sl('stone_brick'))
        for b in B:
            f.box(b - 1, 3, 0, b + 1, 5, 0, 'glass_pane'); f.put(b - 1, 6, 0, st('brick', '<l>', 'top')); f.put(b + 1, 6, 0, st('brick', '<r>', 'top')); f.put(b, 6, 0, 'glass_pane'); f.box(b - 1, 2, 1, b + 1, 2, 1, st('stone_brick', '<i>', 'top'))
    cornice(g, x0, h + 1, z0, x1, z1, 'stone_brick') 
    for z in range(z0, z1 - 2, 4):                                          # sheds
        for k in range(3):
            g.box(x0, h + 2 + k, z + k, x1, h + 2 + k, z + k, st('deepslate_tile', 'south'))
            for x in (x0, x1): g.box(x, h + 2, z + k, x, h + 1 + k, z + k, m) if k else None
        for x in range(x0, x1 + 1): g.box(x, h + 2, z + 3, x, h + 3, z + 3, I if (x - x0) % 4 == 0 or x == x1 else 'light_blue_stained_glass_pane'); g.put(x, h + 4, z + 3, sl('deepslate_tile'))
    stack(g, x1 - 2, z0 + 2, r.randint(20, 26), 'bricks')
    f = Face(g, 's', x0, z0, x1, z1); u = f.n // 2; f.box(u - 1, 1, 0, u + 1, 3, 0, 'iron_bars'); f.box(u - 1, 4, 0, u + 1, 4, 0, I); f.box(u - 2, 4, 1, u + 2, 4, 1, sl('waxed_cut_copper', 'top')); f.put(u, 5, 1, 'lantern[hanging=false]')
    f.box(u - 1, 1, 0, u + 1, 2, 0, None); g.put(w // 2, 1, z1 - 2, 'lantern[hanging=false]')
    e = Face(g, 'e', x0, z0, x1, z1)                                        # tuyaux
    e.box(1, 1, 1, 1, h + 2, 1, 'waxed_copper_block'); e.put(1, 4, 1, 'create:brass_casing'); 
    for x in range(0, w): g.put(x, 0, d - 2, 'gravel'); g.put(x, 1, d - 2, 'rail[shape=east_west]')
    for x in (1, 2, w - 3): g.put(x, 1, d - 3, r.choice(['barrel[facing=up]', 'create:andesite_casing', 'coal_block', 'create:copper_casing']))
    g.put(1, 2, d - 3, 'barrel[facing=south]')
    return g


def tenement(w, d, r):
    """Immeuble de rapport : boutiques à stores, bow-windows, escaliers de secours, combles mansardés."""
    g = Grid(); m, t = r.choice([('bricks', 'stone_brick'), ('red_terracotta', 'sandstone'), ('mud_bricks', 'stone_brick'), ('light_gray_terracotta', 'stone_brick'), ('bricks', 'sandstone')]); n = r.randint(2, 4); x0, x1, z0, z1 = 1, w - 2, 1, d - 3; h = 4 + 4 * n
    g.box(0, 0, 0, w - 1, 0, d - 1, 'stone_bricks'); body(g, x0, 1, z0, x1, h, z1, m); body(g, x0, 1, z0, x1, 1, z1, 'polished_andesite')
    for k in range(n + 1): body(g, x0, 4 + 4 * k, z0, x1, 4 + 4 * k, z1, {'stone_brick': 'stone_bricks', 'sandstone': 'cut_sandstone'}[t]); g.box(x0 + 1, 4 + 4 * k, z0 + 1, x1 - 1, 4 + 4 * k, z1 - 1, 'spruce_planks')
    for f in faces(g, x0, z0, x1, z1):
        for u in f.bays(3, 2):
            for k in range(n): window(f, u, 6 + 4 * k, 2, sill=t, lintel=t)
        for u in (0, f.n - 1):
            for y in range(1, h + 1): f.put(u, y, 0, {'stone_brick': 'stone_bricks', 'sandstone': 'cut_sandstone'}[t] if y % 2 else m)
    f = Face(g, 's', x0, z0, x1, z1); u = f.n // 2; c = r.choice(['green', 'red', 'blue', 'cyan', 'brown'])
    f.box(1, 2, 0, f.n - 2, 3, 0, 'glass'); f.box(u - 1, 1, 0, u + 1, 3, 0, 'dark_oak_planks'); doorway(f, u, 1, 'dark_oak', lamps=None)
    for a in range(0, f.n):
        if abs(a - u) > 1: f.put(a, 4, 1, f'{c}_wool' if a % 2 else 'white_wool')
    f.put(u, 3, 1, 'lantern[hanging=true]'); f.put(u, 4, 1, sl(t, 'bottom'))
    if n > 1:                                                                # bow-window ou escaliers de secours
        if r.random() < .5:
            for a in (u,): f.box(a - 1, 5, 1, a + 1, 4 * n + 3, 1, m); [f.box(a - 1, 6 + 4 * k, 1, a + 1, 7 + 4 * k, 1, 'glass_pane') for k in range(n)]; f.box(a - 1, 4 * n + 4, 1, a + 1, 4 * n + 4, 1, sl(t)); f.box(a - 1, 4, 1, a + 1, 4, 1, st(t, '<i>', 'top'))
        else:
            for k in range(1, n): f.box(1, 4 + 4 * k, 1, 4, 4 + 4 * k, 1, 'iron_trapdoor[facing=<o>,half=top,open=false]'); f.box(1, 5 + 4 * k, 1, 1, 5 + 4 * k, 1, 'iron_bars'); f.box(4, 5 + 4 * k, 1, 4, 5 + 4 * k, 1, 'iron_bars'); f.box(2, 5 + 4 * k, 1, 3, 5 + 4 * k, 1, 'iron_bars'); f.box(4, 5 + 4 * (k - 1), 1, 4, 3 + 4 * k, 1, 'ladder[facing=<o>]') if k > 1 else None
    cornice(g, x0, h + 1, z0, x1, z1, t); g.box(x0, h + 1, z0, x1, h + 1, z1, 'smooth_stone')
    rf = r.choice(['deepslate_tile', 'waxed_oxidized_cut_copper', 'deepslate_tile'])
    if r.random() < .7:                                                      # mansarde
        full = 'deepslate_tiles' if 'deep' in rf else rf; body(g, x0, h + 2, z0, x1, h + 2, z1, full)
        for ff in faces(g, x0, z0, x1, z1):
            for a in range(ff.n): ff.put(a, h + 3, 0, st(rf))
            for a in range(1, ff.n - 1): ff.put(a, h + 4, -1, st(rf))
            for a in ff.bays(3, 2): dormer(ff, a, h + 2, 0, rf, m, depth=2)
        g.box(x0 + 2, h + 4, z0 + 2, x1 - 2, h + 4, z1 - 2, sl('smooth_stone'))
        top = h + 5
    else:
        g.walls(x0, h + 2, z0, x1, h + 2, z1, 'stone_brick_wall'); top = h + 3; cx = x0 + 3; cz = z0 + 3      # château d'eau
        for a in (0, 2):
            for b in (0, 2): g.box(cx + a - 1, h + 2, cz + b - 1, cx + a - 1, h + 3, cz + b - 1, 'spruce_fence')
        g.box(cx - 1, h + 4, cz - 1, cx + 1, h + 6, cz + 1, log('stripped_spruce_log')); g.hip(cx - 1, h + 7, cz - 1, cx + 1, cz + 1, 'spruce')
    for x in (x1 - 1, x1 - 3): g.box(x, h + 2, z0 + 1, x, top + 1, z0 + 1, 'bricks'); g.put(x, top + 2, z0 + 1, 'campfire[lit=true]') if x == x1 - 1 else None
    for k in range(n + 1): g.put(w // 2, 1 + 4 * k, z0 + 2, 'lantern[hanging=false]')
    return g


def gasometer(w, d, r):
    """Gazomètre : cuve rivetée, charpente de guidage en treillis, escalier hélicoïdal."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'gravel'); c, e = w // 2, d // 2; q = min(w, d) // 2 - 1; I = 'create:industrial_iron_block'
    g.disc(c, 1, e, q - 1, 'stone_bricks'); g.tube(c, 1, 2, e, q, 'stone_bricks')
    for y in range(3, 11): g.tube(c, y, y, e, q - 1, 'waxed_weathered_copper' if y in (3, 7) else 'light_gray_concrete')
    g.dome(c, 11, e, q - 1, 'waxed_weathered_cut_copper', 2); g.put(c, 14, e, 'create:brass_casing')
    n = 8
    for k in range(n): 
        a = k * 2 * math.pi / n; x, z = round(c + q * math.cos(a)), round(e + q * math.sin(a)); g.box(x, 3, z, x, 15, z, I); g.put(x, 16, z, 'lantern[hanging=false]')
    for y in (9, 15): 
        for k in range(64):
            a = k * math.pi / 32; g.setdefault((round(c + q * math.cos(a)), y, round(e + q * math.sin(a))), 'create:brass_casing' if y == 15 else 'iron_bars')
    for k in range(9):
        a = k * .32 + 1.2; g.put(round(c + (q + .3) * math.cos(a)), 3 + k, round(e + (q + .3) * math.sin(a)), sl('waxed_cut_copper'))
    for x, z in ((0, d - 1), (1, d - 1), (w - 1, d - 1)): g.put(x, 1, z, r.choice(['barrel[facing=up]', 'coal_block', 'create:copper_casing']))
    return g


def halle(w, d, r):
    """Halle de fer et de verre : nef voûtée, tympan rayonnant, horloge."""
    g = Grid(); I = 'waxed_oxidized_cut_copper'; J = r.choice(['green_concrete', 'create:industrial_iron_block', 'waxed_oxidized_copper']); c = w // 2; q = w // 2 - 1; g.box(0, 0, 0, w - 1, 0, d - 1, 'polished_andesite'); h = 5
    body(g, 1, 1, 1, w - 2, 2, d - 2, 'bricks')
    for f in faces(g, 1, 1, w - 2, d - 2):
        for u in range(f.n): f.box(u, 3, 0, u, h, 0, J if u % 3 == 0 or u == f.n - 1 else 'glass_pane'); f.put(u, h + 1, 0, J); f.put(u, h + 1, 1, st('waxed_oxidized_cut_copper', '<i>', 'top'))
    for z in range(1, d - 1):
        for k in range(181):
            a = math.pi * k / 180; x, y = round(c - q * math.cos(a)), h + 1 + round(min(q, 7) * math.sin(a)); g.put(x, y, z, J if (z - 1) % 3 == 0 or z == d - 2 else 'light_blue_stained_glass' if y > h + 1 else J)
        g.put(c, h + 2 + min(q, 7), z, sl(I))
    for z in (1, d - 2):
        for x in range(c - q, c + q + 1):
            for y in range(h + 2, h + 1 + min(q, 7)):
                if ((x - c) / q) ** 2 + ((y - h - 1) / min(q, 7)) ** 2 < .82: g.put(x, y, z, J if x == c or abs(x - c) == y - h - 1 else 'glass_pane')
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): g.put(c + a, h + 4 + b, z, 'smooth_quartz'); 
        g.put(c, h + 4, z, 'black_concrete'); g.put(c, h + 5, z, 'black_concrete')
    f = Face(g, 's', 1, 1, w - 2, d - 2); u = f.n // 2; f.box(u - 1, 1, 0, u + 1, 4, 0, None)
    for x in range(3, w - 3, 3):
        for z in range(3, d - 3, 3): g.put(x, 1, z, r.choice(['barrel[facing=up]', 'melon', 'pumpkin', 'composter', 'flowering_azalea', log('hay_block')])); 
    g.put(c, 1, 2, 'sea_lantern'); g.put(c, 1, d - 4, 'lantern[hanging=false]')
    return g


# --- 7. Moderne ------------------------------------------------------------
LIT = ['light_gray_concrete', 'sea_lantern']


def roofkit(g, x0, z0, x1, z1, y, r, wall):
    """Toiture technique : garde-corps, groupes froids, trappe, panneaux, antenne ou héliport."""
    g.walls(x0, y, z0, x1, y, z1, wall); k = r.random(); cx, cz = (x0 + x1) // 2, (z0 + z1) // 2
    if x1 - x0 < 6 or z1 - z0 < 6: g.box(cx, y, cz, cx, y + 5, cz, 'iron_bars'); g.put(cx, y + 6, cz, 'redstone_block'); return
    if k < .35:
        g.disc(cx, y, cz, 3, 'gray_concrete'); g.disc(cx, y, cz, 3, 'yellow_concrete', 2)
        for a in (-1, 0, 1): g.put(cx - 1, y, cz + a, 'white_concrete'); g.put(cx + 1, y, cz + a, 'white_concrete')
        g.put(cx, y, cz, 'white_concrete')
    elif k < .7:
        g.box(x0 + 2, y, z0 + 2, x0 + 4, y + 1, z0 + 4, 'light_gray_concrete'); g.put(x0 + 3, y + 2, z0 + 3, 'iron_trapdoor[facing=north,half=bottom,open=false]'); g.box(x1 - 2, y, z0 + 2, x1 - 2, y + 7, z0 + 2, 'iron_bars'); g.put(x1 - 2, y + 8, z0 + 2, 'redstone_block')
        for x in range(x0 + 2, x1 - 1): g.put(x, y, z1 - 2, 'daylight_detector')
    else:
        for x in range(x0 + 1, x1):
            for z in range(z0 + 1, z1): g.put(x, y - 1, z, 'grass_block'); g.put(x, y, z, r.choice(['azalea', 'flowering_azalea', 'short_grass', 'oxeye_daisy'])) if r.random() < .5 else None
        big_tree(g, cx, cz, r, 'birch', 3, y, 2)


def tower(w, d, r, h=None):
    """Gratte-ciel : socle vitré, fûts en retraits, façade en relief, étages éclairés, couronnement."""
    g = Grid(); h = h or r.randint(22, 38); style = r.choice(['curtain', 'grid', 'deco', 'balcon']); g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone')
    fr, gl, ac = r.choice([('white_concrete', 'light_blue_stained_glass', 'light_gray_concrete'), ('gray_concrete', 'cyan_stained_glass', 'light_gray_concrete'), ('light_gray_concrete', 'blue_stained_glass', 'white_concrete'), ('black_concrete', 'gray_stained_glass', 'gray_concrete'), ('smooth_sandstone', 'gray_stained_glass', 'cut_sandstone'), ('polished_deepslate', 'light_blue_stained_glass', 'smooth_quartz')])
    if style == 'deco': fr, ac = r.choice([('smooth_sandstone', 'cut_sandstone'), ('light_gray_terracotta', 'smooth_quartz'), ('white_terracotta', 'gold_block')])
    parts = [(1, 1, 5), (1, 1, h)] if style != 'deco' else [(1, 1, int(h * .55)), (2, 2, int(h * .8)), (3, 3, h)]
    y = 1
    for i, (a, b, H) in enumerate(parts):
        x0, x1, z0, z1 = a, w - 1 - a, b, d - 1 - b
        if x1 - x0 < 4 or z1 - z0 < 4: break
        for Y in range(y, H + 1):
            k = (Y - 1) % 4; slab = k == 3 and Y > 5
            for f in faces(g, x0, z0, x1, z1):
                for u in range(f.n):
                    edge = u in (0, f.n - 1); mul = (u - (f.n // 2)) % (2 if style == 'deco' else 3) == 0
                    if Y <= 5: b_ = fr if edge or Y == 5 else 'glass'
                    elif style == 'curtain': b_ = ac if slab else fr if edge else gl
                    elif style == 'grid': b_ = fr if slab or mul or edge else gl
                    elif style == 'deco': b_ = fr if mul or edge else ac if slab else gl
                    else: b_ = fr if edge or slab else gl if k < 2 or mul else fr
                    f.put(u, Y, 0, b_)
                    if Y > 5 and not edge:
                        if style == 'curtain' and mul: f.put(u, Y, 1, 'iron_bars' if False else 'quartz_pillar[axis=y]' if fr != 'black_concrete' else 'polished_blackstone')
                        if style == 'grid' and slab: f.put(u, Y, 1, sl('smooth_stone', 'top'))
                        if style == 'deco' and mul and Y < H - 1: f.put(u, Y, 1, fr) if i == 0 else None
                        if style == 'balcon' and f.side in 'sn':
                            if slab: f.put(u, Y, 1, sl('smooth_quartz', 'top'))
                            elif k == 0: f.put(u, Y, 1, 'light_blue_stained_glass_pane' if (u + Y // 4) % 4 else 'flowering_azalea')
            if slab or Y in (4, 5) and Y == 5:
                g.box(x0 + 1, Y, z0 + 1, x1 - 1, Y, z1 - 1, 'smooth_stone')
            if k == 2 and Y > 5:
                for f in faces(g, x0, z0, x1, z1):                          # bureaux allumés
                    for u in range(2, f.n - 2, 2):
                        if r.random() < .22: f.put(u, Y, -1, 'sea_lantern')
        y = H + 1; g.box(x0, H + 1, z0, x1, H + 1, z1, fr); 
        if style == 'deco':
            for f in faces(g, x0, z0, x1, z1):
                for u in range(0, f.n, 2): f.put(u, H + 2, 0, ac)
            y = H + 1
        last = (x0, z0, x1, z1, H)
    x0, z0, x1, z1, H = last
    if style == 'deco':
        c, e = w // 2, d // 2
        for k, q in enumerate((2, 1)): g.box(c - q, H + 2 + 2 * k, e - q, c + q, H + 3 + 2 * k, e + q, fr); g.walls(c - q, H + 3 + 2 * k, e - q, c + q, H + 3 + 2 * k, e + q, ac)
        g.box(c, H + 6, e, c, H + 11, e, 'lightning_rod[facing=up]')
    else: roofkit(g, x0, z0, x1, z1, H + 2, r, 'light_gray_stained_glass_pane' if style == 'curtain' else fr)
    f = Face(g, 's', 1, 1, w - 2, d - 2); u = f.n // 2; f.box(u - 1, 1, 0, u + 1, 3, 0, None); f.box(u - 2, 4, 1, u + 2, 4, 1, sl('smooth_quartz', 'top')); g.put(w // 2, 5, d // 2, 'sea_lantern'); g.box(3, 1, 3, w - 4, 1, 3, 'smooth_quartz') if w > 9 else None
    for x in (0, 1, w - 2, w - 1): g.put(x, 1, d - 1, r.choice(['azalea', 'flowering_azalea', 'oak_leaves[persistent=true]']))
    return g


def flats(w, d, r):
    """Résidence : loggias végétalisées en quinconce, brise-soleil de bois, commerces au pied."""
    g = Grid(); n = r.randint(3, 6); x0, x1, z0, z1 = 0, w - 1, 1, d - 3; c = r.choice(['orange', 'lime', 'light_blue', 'red', 'yellow', 'pink']); wood = r.choice(['spruce', 'oak', 'dark_oak']); g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone')
    wl = r.choice(['white_concrete', 'light_gray_concrete', 'bricks', 'white_terracotta'])
    body(g, x0, 1, z0, x1, 3, z1, 'gray_concrete'); f = Face(g, 's', x0, z0, x1, z1); f.box(1, 1, 0, f.n - 2, 2, 0, 'glass'); g.box(x0, 4, z0, x1, 4, z1, 'smooth_stone')
    for u in range(f.n): f.put(u, 3, 1, f'{c}_concrete')
    for k in range(n):
        y = 5 + 4 * k; body(g, x0, y, z0, x1, y + 2, z1, wl); g.box(x0, y + 3, z0, x1, y + 3, z1, 'light_gray_concrete')
        for ff in faces(g, x0, z0, x1, z1):
            if ff.side in 'sn':
                for u in range(1, ff.n - 1):
                    s = (u // 4 + k) % 2
                    if u % 4 == 0: ff.box(u, y, 0, u, y + 2, 0, f'{wood}_planks'); continue
                    ff.box(u, y, 0, u, y + 2, 0, 'glass_pane' if u % 4 != 2 else 'light_gray_stained_glass_pane')
                    if s: ff.put(u, y - 1, 1, sl('smooth_quartz', 'top')); ff.put(u, y, 1, 'light_gray_stained_glass_pane' if u % 4 != 2 else r.choice(['flowering_azalea', 'azalea', 'light_gray_stained_glass_pane']))
            else:
                for u in ff.bays(3, 2): window(ff, u, y, 2)
                ff.box(ff.n // 2, y, 1, ff.n // 2, y + 3, 1, f'{c}_concrete') if False else None
        g.put(3, y + 2, z1 - 2, 'sea_lantern'); g.put(w - 4, y + 2, z1 - 2, 'sea_lantern') if r.random() < .6 else None
    y = 5 + 4 * n; roofkit(g, x0, z0, x1, z1, y, r, 'light_gray_stained_glass_pane'); f.box(f.n // 2 - 1, 1, 0, f.n // 2 + 1, 2, 0, None); g.put(w // 2, 3, z1 - 2, 'sea_lantern')
    for x in range(1, w - 1, 3): g.put(x, 1, d - 1, r.choice(['azalea', 'flowering_azalea', 'oak_leaves[persistent=true]']))
    return g


def park(w, d, r):
    """Square : allée courbe, étang, kiosque, bancs et grands arbres."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'grass_block'); c = w // 2
    for z in range(d):
        x = c + round(2 * math.sin(z / d * 6)); g.box(x - 1, 0, z, x + 1, 0, z, 'smooth_stone')
    path = lambda x, z: g.get((x, 0, z)) == 'smooth_stone'
    for x in range(w):
        for z in range(d):
            if (x - w + 4) ** 2 / 9 + (z - 4) ** 2 / 7 < 1 and not path(x, z): g.put(x, 0, z, 'water')
            elif not path(x, z) and r.random() < .3: g.put(x, 1, z, r.choice(['short_grass', 'short_grass', 'poppy', 'oxeye_daisy', 'cornflower', 'pink_tulip', 'azalea']))
    big_tree(g, 3, 3, r, 'oak'); big_tree(g, 3, d - 4, r, 'cherry' if r.random() < .5 else 'birch', q=2); big_tree(g, w - 4, d - 4, r, 'birch', q=2)
    for z in (d // 3, 2 * d // 3):
        x = c + round(2 * math.sin(z / d * 6)) + 2; g.put(x, 1, z, st('spruce', 'east')); g.put(x, 1, z + 1, st('spruce', 'east')); g.box(x, 1, z - 1, x, 3, z - 1, 'iron_bars'); g.put(x, 4, z - 1, 'sea_lantern')
    return g


def stadium(w, d, r):
    """Stade : gradins colorés, toiture en porte-à-faux, projecteurs."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone'); g.box(3, 0, 3, w - 4, 0, d - 4, 'lime_concrete'); g.walls(3, 0, 3, w - 4, 0, d - 4, 'white_concrete'); g.box(w // 2, 0, 3, w // 2, 0, d - 4, 'white_concrete'); K = r.choice([('blue', 'red'), ('orange', 'white'), ('purple', 'yellow')])
    for f in faces(g, 0, 0, w - 1, d - 1):
        for k in range(3):
            for u in range(k, f.n - k): f.box(u, 1, -k, u, 3 - k, -k, 'light_gray_concrete'); f.put(u, 4 - k, -k, f'{K[(u // 3) % 2]}_concrete')
        for u in range(f.n): f.box(u, 5, 0, u, 6, 0, 'light_blue_stained_glass_pane' if u % 3 else 'white_concrete'); f.put(u, 7, 0, 'white_concrete'); f.put(u, 7, 1, sl('smooth_quartz')); f.put(u, 8, -1, sl('smooth_quartz')) if 0 < u < f.n - 1 else None
    f = Face(g, 's', 0, 0, w - 1, d - 1); f.box(f.n // 2 - 1, 1, -2, f.n // 2 + 1, 3, 0, None)
    for x in (0, w - 1):
        for z in (0, d - 1): g.box(x, 8, z, x, 13, z, 'iron_bars'); g.box(x, 14, z, x, 15, z, 'sea_lantern')
    return g


# --- 8. Futur --------------------------------------------------------------
NEON = ['cyan', 'magenta', 'light_blue', 'purple', 'lime', 'pink']
SHELL = ['smooth_quartz'] * 4


def spire(w, d, r, h=None):
    """Flèche biomorphe : nervures torsadées, noyau vitré, jardins suspendus et anneaux lumineux."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'white_concrete'); c, e = w // 2, d // 2; q0 = min(w, d) / 2 - .9; h = h or r.randint(36, 54); n = r.choice(NEON)
    tw = r.choice([.05, .09, -.09, .13]); ribs = r.choice([3, 4]); waist = r.uniform(.25, .55); g.disc(c, 0, e, q0 + 1, 'light_gray_concrete', q0); dark = r.random() < .3; glass = 'gray_stained_glass' if dark else 'light_blue_stained_glass'
    prof = lambda t: q0 * max(.16, 1 - .55 * t - .28 * math.sin(math.pi * min(1, t / (2 * waist))) * (t < 2 * waist) + (.16 * math.sin((t - .62) / .2 * math.pi) if .62 < t < .82 else 0))
    for y in range(1, h + 1):
        q = prof(y / h)
        for x in range(w):
            for z in range(d):
                a, b = x - c, z - e; dd = math.hypot(a, b)
                k = ((math.atan2(b, a) / (2 * math.pi) + tw * y / 6) * ribs) % 1; rib = k < .3 or k > .9
                if q - 1 < dd <= q + .35: g.put(x, y, z, SHELL[y % 4] if rib else f'{n}_stained_glass' if y % 6 == 0 else glass)
                
        if y % 6 == 0:
            g.disc(c, y, e, q - 1, 'white_concrete'); 
            for a in (0, 2, 4): g.put(round(c + (q - 1.2) * math.cos(a)), y + 1, round(e + (q - 1.2) * math.sin(a)), 'sea_lantern')
    for t in (.3, .55):                                                      # jardins suspendus
        y = int(h * t); q = prof(y / h) + 1.4; g.disc(c, y, e, q, 'smooth_quartz', q - 2); 
        for k in range(24):
            a = k * math.pi / 12; X, Z = round(c + q * math.cos(a)), round(e + q * math.sin(a))
            if r.random() < .7: g.setdefault((X, y + 1, Z), r.choice(['azalea', 'flowering_azalea', 'cherry_leaves[persistent=true]']))
    y = int(h * .8); q = min(prof(.8) + 2.4, q0 + 1); g.disc(c, y, e, q, 'sea_lantern', q - 1)
    for k in range(4):
        for t in range(1, int(q)): g.setdefault((round(c + t * math.cos(k * math.pi / 2)), y, round(e + t * math.sin(k * math.pi / 2))), 'white_concrete')
    g.disc(c, h + 1, e, prof(1), 'smooth_quartz'); g.box(c, h + 2, e, c, h + 4, e, 'quartz_pillar[axis=y]'); g.box(c, h + 5, e, c, h + 8, e, 'end_rod[facing=up]')
    g.box(c - 1, 1, e, c + 1, 3, d - 1, None); g.box(c - 1, 0, e, c + 1, 0, d - 1, f'{n}_concrete' if False else 'light_gray_concrete')
    for x, z in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1)): g.put(x, 0, z, 'grass_block'); g.put(x, 1, z, 'cherry_leaves[persistent=true]')
    return g


def biodome(w, d, r):
    """Serre géodésique : résille de nervures, jungle intérieure, bassin et cascade."""
    g = Grid(); c, e = w // 2, d // 2; q = min(w, d) // 2; g.box(0, 0, 0, w - 1, 0, d - 1, 'white_concrete'); g.disc(c, 0, e, q - 1, 'moss_block'); H = q + 2
    for y in range(0, H + 1):
        rr = q * max(0, 1 - (y / (H + .4)) ** 2) ** .5; nx = q * max(0, 1 - ((y + 1) / (H + .4)) ** 2) ** .5
        for x in range(-q, q + 1):
            for z in range(-q, q + 1):
                dd = math.hypot(x, z)
                if min(rr - 1, nx - .3) + .3 < dd <= rr + .3 or (y == H and dd <= rr + .3):
                    a = math.degrees(math.atan2(z, x)) % 360; rib = (a + y * 9) % 45 < 7 or (a - y * 9) % 45 < 7 or y == 0
                    g.put(c + x, y + 1, e + z, 'smooth_quartz' if rib else 'light_blue_stained_glass')
    big_tree(g, c - 1, e - 1, r, r.choice(['cherry', 'jungle', 'azalea' if False else 'cherry']), max(3, q - 3), 1, max(2, q // 2 - 1))
    g.put(c + 2, 0, e + 2, 'water'); g.put(c + 2, 0, e + 1, 'water'); g.put(c + 1, 0, e + 2, 'water')
    for _ in range(q * 4):
        x, z = c + r.randint(-q + 2, q - 2), e + r.randint(-q + 2, q - 2)
        if math.hypot(x - c, z - e) < q - 1.5 and (x, 1, z) not in g and g.get((x, 0, z)) == 'moss_block': g.put(x, 1, z, r.choice(['fern', 'flowering_azalea', 'azalea', 'allium', 'pink_tulip', 'blue_orchid', 'glowstone']))
    g.disc(c, 0, e, q + 1, 'sea_lantern', q); g.box(c - 1, 1, e + q - 1, c + 1, 3, e + q, None); g.box(c - 1, 4, e + q, c + 1, 4, e + q, 'smooth_quartz')
    for x in (c - 2, c + 2): g.box(x, 1, e + q, x, 4, e + q, 'smooth_quartz')
    return g


def pods(w, d, r):
    """Habitat-arbre : tronc structurel et capsules satellites reliées par des bras."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'white_concrete'); c, e = w // 2, d // 2; n = r.choice(NEON); k = r.randint(4, 6); q = 3 if min(w, d) < 13 else 4; off = min(w, d) // 2 - q
    for y in range(1, 6 * k + 3):
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): g.put(c + a, y, e + b, 'quartz_pillar[axis=y]')
        g.put(c, y, e, 'light_gray_concrete')
        if y % 6 == 1: g.put(c, y, e, 'sea_lantern')
    for t in range(1, 4):
        for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)): g.put(c + a * t, 4 - t, e + b * t, 'smooth_quartz') if t < 3 else None
    for i in range(k):
        y = 5 + 6 * i; a = i * 2.4 + r.random(); X, Z = round(c + off * math.cos(a)), round(e + off * math.sin(a)); Q = q if i < k - 1 else q - 1
        for dy, rr, m in ((-1, Q - 2, 'light_gray_concrete'), (0, Q - 1, 'smooth_quartz'), (1, Q, 'smooth_quartz'), (2, Q, 'g'), (3, Q, 'g'), (4, Q - 1, 'smooth_quartz'), (5, Q - 2, 'moss_block')):
            if rr <= 0: continue
            if m == 'g':
                g.disc(X, y + dy, Z, rr, 'gray_stained_glass' if i % 2 else 'light_blue_stained_glass', rr - 1)
                for s in range(6): g.put(round(X + rr * math.cos(s * math.pi / 3)), y + dy, round(Z + rr * math.sin(s * math.pi / 3)), 'smooth_quartz')
            else: g.disc(X, y + dy, Z, rr, m, rr - 1 if dy == 1 else None)
        g.disc(X, y + 1, Z, Q - 1, 'white_concrete'); g.disc(X, y + 4, Z, Q - 1, f'{n}_concrete', Q - 2); g.put(X, y + 3, Z, 'sea_lantern')
        for _ in range(3): g.setdefault((X + r.randint(-1, 1), y + 6, Z + r.randint(-1, 1)), r.choice(['azalea', 'flowering_azalea', 'fern']))
    y = 6 * k + 3; g.disc(c, y, e, 2, 'smooth_quartz'); g.disc(c, y + 1, e, 1, 'sea_lantern'); g.box(c, y + 2, e, c, y + 5, e, 'end_rod[facing=up]')
    for x, z in ((0, 0), (w - 1, d - 1), (0, d - 1), (w - 1, 0)): g.put(x, 0, z, 'grass_block'); g.put(x, 1, z, 'flowering_azalea')
    return g


def arcology(w, d, r):
    """Arcologie : terrasses-jardins décalées, façades inclinées, cascades et noyau lumineux."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'white_concrete'); n = r.randint(6, 10); a = r.choice(NEON); x0, z0, x1, z1 = 0, 0, w - 1, d - 1; sh = [(0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1), (0, 0, 1, 0)]; r.shuffle(sh)
    for k in range(n):
        y = 1 + 5 * k; B = Grid(); body(g, x0 + 1, y, z0 + 1, x1 - 1, y + 3, z1 - 1, 'light_blue_stained_glass' if k % 2 else 'gray_stained_glass'); g.box(x0, y + 4, z0, x1, y + 4, z1, 'smooth_quartz')
        for f in faces(g, x0 + 1, z0 + 1, x1 - 1, z1 - 1):
            for u in range(0, f.n, 3): f.box(u, y, 0, u, y + 3, 0, 'smooth_quartz'); f.put(u, y + 3, 1, st('smooth_quartz', '<i>', 'top'))
            for u in range(1, f.n - 1, 4): f.put(u, y + 3, -1, 'sea_lantern')
        s = sh[k % 4]; X0, Z0, X1, Z1 = x0 + s[0], z0 + s[1], x1 - s[2], z1 - s[3]
        if k % 2: X0, X1 = X0 + (k < n - 1 and X1 - X0 > 8), X1
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                if not (X0 <= x <= X1 and Z0 <= z <= Z1) or x in (x0, x1) or z in (z0, z1):
                    q = r.random(); g.put(x, y + 4, z, 'moss_block' if q < .7 else 'smooth_quartz')
                    if q < .35: g.put(x, y + 5, z, r.choice(['azalea', 'flowering_azalea', 'cherry_leaves[persistent=true]', 'fern']))
        x0, z0, x1, z1 = X0, Z0, X1, Z1
        if x1 - x0 < 5 or z1 - z0 < 5: break
    c, e = (x0 + x1) // 2, (z0 + z1) // 2; y += 5; big_tree(g, c, e, r, 'cherry', 4, y, 2); g.walls(x0, y - 1, z0, x1, y - 1, z1, f'{a}_concrete')
    f = Face(g, 's', 1, 1, w - 2, d - 2); f.box(f.n // 2 - 1, 1, 0, f.n // 2 + 1, 3, 0, None); g.put(w // 2, 1, d // 2, 'sea_lantern')
    return g


def hoverpad(w, d, r):
    """Aérogare : corolle portée par quatre arches, balisage lumineux, navette et tour de contrôle."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'white_concrete'); c, e = w // 2, d // 2; n = r.choice(NEON); q = min(w, d) // 2; y = 13
    for t in range(0, 13):
        o = round(1 + (q - 2) * (t / 12) ** 2.2)
        for a, b in ((1, 1), (-1, 1), (1, -1), (-1, -1)): g.put(c + a * min(o, q - 2), t + 1, e + b * min(o, q - 2), 'smooth_quartz'); g.put(c + a * min(o, q - 2), t, e + b * min(o, q - 2), 'smooth_quartz')
    g.box(c, 1, e, c, y, e, 'sea_lantern')
    for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): g.box(c + a, 1, e + b, c + a, y - 1, e + b, f'{n}_stained_glass')
    g.disc(c, y, e, q - 1, 'light_gray_concrete'); g.disc(c, y + 1, e, q, 'smooth_quartz'); g.disc(c, y + 1, e, q - 1, f'{n}_concrete', q - 2); g.disc(c, y + 1, e, q - 2, 'gray_concrete')
    for k in range(12): g.put(round(c + q * math.cos(k * math.pi / 6)), y + 2, round(e + q * math.sin(k * math.pi / 6)), 'end_rod[facing=up]')
    Y = y + 3                                                                # navette
    for z in range(-3, 4):
        ww = 1 if abs(z) < 3 else 0; g.box(c - ww, Y, e + z, c + ww, Y, e + z, 'white_concrete'); g.box(c - ww, Y - 1, e + z, c + ww, Y - 1, e + z, sl('smooth_quartz', 'top')) if abs(z) < 3 else None
        if -1 <= z <= 2: g.put(c, Y + 1, e + z, 'black_stained_glass' if z > 0 else 'smooth_quartz')
    for s in (-1, 1): g.put(c + s * 2, Y, e - 1, sl('smooth_quartz')); g.put(c + s * 2, Y, e - 2, 'white_concrete'); g.put(c + s * 3, Y, e - 2, sl('smooth_quartz')); g.put(c + s, Y, e - 3, 'shroomlight'); g.put(c + s * 2, Y + 1, e - 2, f'{n}_concrete'); g.put(c + s, Y - 2, e, 'iron_bars')
    for x, z in ((1, 1), (w - 2, 1), (1, d - 2), (w - 2, d - 2)): g.put(x, 0, z, 'grass_block'); g.put(x, 1, z, 'flowering_azalea')
    return g


# --- d'après le dossier de référence ---------------------------------------
def scar(w, d, r, h=None):
    """Tour à deux volumes : ailettes sombres dépassant le toit, dalles saillantes, rez en bois, plantes grimpantes."""
    g = Grid(); h = h or r.randint(22, 36); D = 'polished_deepslate'; wd = r.choice(['spruce', 'dark_oak', 'mangrove']); gl = r.choice(['light_blue_stained_glass', 'cyan_stained_glass', 'blue_stained_glass']); plant = r.random() < .5
    g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone'); m = w // 2 + 1; h2 = h - r.randint(4, 8); body(g, 1, 1, 1, w - 2, 4, d - 3, f'{wd}_planks'); g.box(0, 5, 0, w - 1, 5, d - 2, 'smooth_quartz'); cornice(g, 1, 4, 1, w - 2, d - 3, wd)
    f = Face(g, 's', 1, 1, w - 2, d - 3)
    for u in range(2, f.n - 2): f.box(u, 1, 0, u, 3, 0, 'glass' if u % 3 else f'stripped_{wd}_log[axis=y]')
    f.box(f.n // 2, 1, 0, f.n // 2 + 1, 2, 0, None)
    body(g, 1, 6, 1, m, h, d - 3, 'light_gray_concrete'); body(g, m, 6, 2, w - 2, h2, d - 4, gl)
    for y in range(6, h + 1, 4): g.box(2, y, 2, m - 1, y, d - 4, 'smooth_stone')
    for y in range(9, h2 + 1, 4):
        g.box(m, y, 1, w - 1, y, d - 3, 'smooth_quartz'); g.put(w - 3, y - 1, d // 2, 'sea_lantern')
        if plant:
            for x in range(m + 1, w - 1, 2): g.put(x, y + 1, d - 3, r.choice(['azalea', 'flowering_azalea', 'oak_leaves[persistent=true]']))
    for ff in (Face(g, 's', 1, 1, m, d - 3), Face(g, 'n', 1, 1, m, d - 3), Face(g, 'w', 1, 1, m, d - 3)):
        for u in ff.bays(3, 2): 
            for y in range(6, h - 1): ff.put(u, y, 0, gl if y % 4 else 'smooth_quartz')
    for x, z in ((m, d - 3), (m, 1), (1, d - 3), (1, 1)): g.box(x, 1, z, x, h + (4 if x == m else 2), z, D)
    for z in (0, d - 2): g.box(m, 6, z, m, h + 3, z, D)
    for z in (d // 2 - 1, d // 2 + 1): g.box(0, 6, z, 0, h + 1, z, D)
    if plant:
        for y in range(1, h):
            for x, z in ((m - 1, d - 2), (0, 2)):
                if r.random() < .55: g.put(x, y, z, r.choice(['azalea_leaves[persistent=true]', 'flowering_azalea_leaves[persistent=true]', 'oak_leaves[persistent=true]', 'moss_block']))
    g.box(1, h + 1, 1, m, h + 1, d - 3, 'smooth_stone'); g.box(m, h2 + 1, 1, w - 1, h2 + 1, d - 3, 'smooth_quartz'); g.box(m + 1, h2 + 1, 2, w - 2, h2 + 1, d - 4, 'moss_block')
    for x in range(m + 1, w - 1):
        for z in range(2, d - 3): g.put(x, h2 + 2, z, r.choice(['azalea', 'flowering_azalea', 'short_grass', 'fern'])) if r.random() < .5 else None
    g.box(3, h + 2, 3, 4, h + 3, 4, 'light_gray_concrete'); g.box(3, h + 4, 3, 3, h + 8, 3, 'iron_bars'); g.put(m // 2 + 1, 4, d // 2, 'sea_lantern')
    for x in (0, 1, w - 2, w - 1): g.put(x, 1, d - 1, 'flowering_azalea')
    return g


def twins(w, d, r, h=None):
    """Tours jumelles sombres à baies encadrées de clair, socle commun et passerelle."""
    if w < 13: return scar(w, d, r, h)
    g = Grid(); h = h or r.randint(24, 34); g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone'); body(g, 1, 1, 1, w - 2, 5, d - 3, 'polished_deepslate'); g.box(1, 6, 1, w - 2, 6, d - 3, 'smooth_stone'); cornice(g, 1, 6, 1, w - 2, d - 3, 'polished_deepslate')
    f = Face(g, 's', 1, 1, w - 2, d - 3)
    for u in range(1, f.n - 1): f.box(u, 1, 0, u, 4, 0, 'glass' if u % 3 else 'dark_oak_planks')
    f.box(f.n // 2, 1, 0, f.n // 2, 2, 0, None); q = (w - 5) // 2
    for i, (x0, H) in enumerate(((1, h), (w - 1 - q, h - r.randint(3, 6)))):
        x1 = x0 + q - 1; z0, z1 = 2, d - 4; body(g, x0, 7, z0, x1, H, z1, 'gray_concrete'); corners(g, x0, 7, z0, x1, H + 1, z1, 'black_concrete')
        for ff in faces(g, x0, z0, x1, z1):
            for u in ff.bays(3, 1 if ff.n < 6 else 2) if ff.n > 5 else [ff.n // 2]:
                for y in range(8, H - 2, 4): ff.box(u - 1, y, 0, u + 1, y + 2, 0, 'white_concrete') if ff.n > 4 else None; ff.box(u, y, 0, u, y + 1, 0, 'light_blue_stained_glass'); ff.put(u, y + 2, 1, sl('smooth_quartz')); ff.put(u, y, -1, 'sea_lantern') if r.random() < .35 else None
        for y in (H // 2 + 3, H): cornice(g, x0, y, z0, x1, z1, 'polished_deepslate')
        g.box(x0, H + 1, z0, x1, H + 1, z1, 'smooth_stone'); g.walls(x0, H + 2, z0, x1, H + 2, z1, 'polished_deepslate_wall'); c = (x0 + x1) // 2; g.box(c, H + 2, d // 2, c, H + 7, d // 2, 'lightning_rod[facing=up]')
    y = h // 2 + 6; e = d // 2 - 1; g.box(q, y, e - 1, w - 1 - q, y, e + 1, 'smooth_quartz'); g.box(q + 1, y + 1, e - 1, w - 2 - q, y + 2, e - 1, 'light_blue_stained_glass'); g.box(q + 1, y + 1, e + 1, w - 2 - q, y + 2, e + 1, 'light_blue_stained_glass'); g.box(q + 1, y + 3, e - 1, w - 2 - q, y + 3, e + 1, sl('smooth_quartz'))
    for x in range(1, w - 1, 3): g.put(x, 1, d - 1, 'azalea')
    return g


def modules(w, d, r):
    """Logements modulaires : cellules colorées décalées dans une ossature grise, passerelles et toits encombrés."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'smooth_stone'); n = 3 if min(w, d) < 13 else 4; nx, nz = w // 5, (d - 1) // 5; ox, oz = (w - 5 * nx) // 2, (d - 1 - 5 * nz) // 2; K = r.sample(['warped_planks', 'orange_terracotta', 'white_concrete', 'light_gray_concrete', 'cyan_terracotta', 'yellow_terracotta', 'white_concrete'], 5)
    for i in range(nx):
        for j in range(nz):
            H = max(1, n + r.choice([-1, 0, 0, 1]) - (j == nz - 1))
            for k in range(H):
                x, z, y = ox + 5 * i, oz + 5 * j, 1 + 5 * k; m = r.choice(K); body(g, x, y, z, x + 4, y + 3, z + 4, m); corners(g, x, y, z, x + 4, y + 4, z + 4, 'polished_andesite'); g.box(x, y + 4, z, x + 4, y + 4, z + 4, 'polished_andesite')
                for f in faces(g, x, z, x + 4, z + 4):
                    f.box(1, y + 1, 0, 3, y + 2, 0, 'glass_pane' if r.random() < .7 else 'yellow_stained_glass_pane')
                    if r.random() < .45: f.box(1, y, 1, 3, y, 1, sl('smooth_stone', 'top')); f.put(r.randint(1, 3), y + 1, 1, r.choice(['azalea', 'barrel[facing=up]', 'flowering_azalea']))
                    if r.random() < .5: f.box(1, y + 3, 1, 3, y + 3, 1, trap(r.choice(['warped', 'spruce', 'iron']), '<o>', 'false', 'top'))
                g.put(x + 2, y, z + 2, 'sea_lantern')
            y = 1 + 5 * H; t = r.random()
            if t < .3: g.box(x + 1, y, z + 1, x + 3, y, z + 3, 'moss_block'); g.put(x + 2, y + 1, z + 2, 'flowering_azalea')
            elif t < .55: g.box(x + 2, y, z + 2, x + 2, y + 4, z + 2, 'iron_bars'); g.put(x + 2, y + 5, z + 2, 'redstone_block')
            elif t < .8: g.box(x + 1, y, z + 1, x + 2, y + 1, z + 2, 'waxed_weathered_copper'); g.put(x + 3, y, z + 3, 'barrel[facing=up]')
            g.walls(x, y, z, x + 4, y, z + 4, 'andesite_wall') if t > .4 else None
    f = Face(g, 's', ox, oz, ox + 5 * nx - 1, oz + 5 * nz - 1); f.box(2, 1, 0, 2, 2, 0, None)
    for x in range(1, w - 1, 3): g.put(x, 1, d - 1, r.choice(['azalea', 'flowering_azalea', 'barrel[facing=up]']))
    return g


def neon(w, d, r, h=None):
    """Tour cyberpunk : masse sombre à redents, lignes lumineuses, écran géant, toit encombré."""
    g = Grid(); h = h or r.randint(32, 50); a, b = r.sample(NEON, 2); g.box(0, 0, 0, w - 1, 0, d - 1, 'gray_concrete'); lum = r.choice(['ochre_froglight[axis=y]', 'verdant_froglight[axis=y]', 'pearlescent_froglight[axis=y]', 'sea_lantern']); W = [(1, h * 6 // 10), (2, h * 85 // 100), (3, h)]; y = 1
    for i, (q, H) in enumerate(W):
        x0, x1, z0, z1 = q, w - 1 - q, q, d - 1 - q
        if x1 - x0 < 4 or z1 - z0 < 4: break
        body(g, x0, y, z0, x1, H, z1, 'gray_concrete' if i % 2 else 'black_concrete')
        for f in faces(g, x0, z0, x1, z1):
            for Y in range(y + 2, H - 1):
                if (Y - y) % 5 in (0, 1): f.box(2, Y, 0, f.n - 3, Y, 0, 'light_blue_stained_glass' if (Y // 5) % 3 else f'{a}_stained_glass')
                elif (Y - y) % 5 == 3 and (Y // 5) % 2 == 0: f.box(1, Y, 0, f.n - 2, Y, 0, lum)
            for u in (0, f.n - 1): f.box(u, y, 1, u, H, 1, 'polished_deepslate') if i < 2 and f.side in 'sn' else None
            f.box(f.n // 2, y + 1, 1, f.n // 2, H, 1, 'polished_blackstone' if i else 'polished_deepslate')
        cornice(g, x0, H, z0, x1, z1, 'polished_blackstone_brick'); g.box(x0, H + 1, z0, x1, H + 1, z1, 'polished_deepslate'); y = H + 1; last = (x0, z0, x1, z1, H + 2)
    f = Face(g, 's', 1, 1, w - 2, d - 2); n = f.n; Y = int(h * .32); art = r.randint(0, 9)      # écran
    f.box(1, Y - 1, 1, n - 2, Y + 7, 1, 'black_concrete')
    for u in range(2, n - 2):
        for k in range(7): f.put(u, Y + k, 1, 'shroomlight' if (u * 3 + k * 5 + art) % 11 == 0 else f'{a if math.sin(u * .9 + art) + math.cos(k * .8) > 0 else b}_concrete')
    f.box(n // 2 - 1, 1, 0, n // 2 + 1, 3, 1, None); f.box(1, 4, 1, n - 2, 4, 1, f'{a}_stained_glass')
    x0, z0, x1, z1, y = last; c, e = (x0 + x1) // 2, (z0 + z1) // 2; g.box(c - 1, y, e - 1, c + 1, y + 1, e + 1, 'gray_concrete'); g.box(c, y + 2, e, c, y + 7, e, 'iron_bars'); g.disc(c, y + 5, e, 2, f'{b}_concrete'); g.put(c, y + 8, e, 'redstone_block'); g.put(x0, y, z0, 'waxed_copper_block'); g.box(x1, y, z1, x1, y + 3, z1, 'lightning_rod[facing=up]')
    g.put(w // 2, 5, d // 2, 'sea_lantern')
    return g


def corolle(w, d, r):
    """Tour-champignon solarpunk : fût rond du brun au blanc, couronnes plantées, corolles et dôme de verre."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'white_concrete'); c, e = w // 2, d // 2; q = min(w, d) // 2; n = r.choice(['cyan', 'light_blue', 'lime', 'pink']); H = r.randint(28, 44); P = ['deepslate_bricks', 'mud_bricks', 'bricks', 'granite', 'terracotta', 'white_terracotta', 'calcite', 'smooth_quartz']; s = r.uniform(0, 9)
    for y in range(1, H + 1):
        t = y / H; rr = (q - 1.6) * (1 - .45 * math.sin(math.pi * min(1, t * 1.15)))
        for x in range(w):
            for z in range(d):
                a, b = x - c, z - e; dd = math.hypot(a, b)
                if rr - 1 < dd <= rr + .3:
                    A = math.atan2(b, a); win = y % 5 in (2, 3) and int((A + math.pi) / (2 * math.pi) * 12 + .5) % 2; v = t + .1 * math.sin(A * 3 + y * .4 + s)
                    g.put(x, y, z, 'light_blue_stained_glass' if win else P[max(0, min(7, int(v * 8 + r.uniform(-.3, .3))))])
        if y % 5 == 0: g.disc(c, y, e, rr - 1, 'smooth_stone'); g.put(c, y + 1, e, 'sea_lantern')
        if y % 10 == 0:
            g.disc(c, y, e, rr + 1.3, st('waxed_cut_copper', 'north', 'top').split('_stairs')[0], rr)
            for k in range(20):
                A = k * math.pi / 10
                if r.random() < .7: g.setdefault((round(c + (rr + 1) * math.cos(A)), y + 1, round(e + (rr + 1) * math.sin(A))), r.choice(['azalea', 'flowering_azalea', 'cherry_leaves[persistent=true]']))
    y = H + 1; g.disc(c, y, e, q - 2, 'smooth_quartz'); g.disc(c, y + 1, e, q, 'smooth_quartz'); g.disc(c, y + 1, e, q - 1, f'{n}_concrete'); g.disc(c, y + 2, e, q - 1, f'{n}_terracotta' if n != 'cyan' else 'warped_planks', q - 3); g.disc(c, y + 1, e, q - 3, 'moss_block')
    for k in range(16): g.put(round(c + q * math.cos(k * math.pi / 8)), y + 2, round(e + q * math.sin(k * math.pi / 8)), 'end_rod[facing=up]') if k % 2 else None
    g.dome(c, y + 2, e, max(2, q - 3), 'light_blue_stained_glass', max(2, q - 3)); g.put(c, y + 2, e, 'cherry_log[axis=y]'); g.put(c, y + 3, e, 'glowstone'); g.box(c, y + max(2, q - 3) + 3, e, c, y + q + 3, e, 'lightning_rod[facing=up]')
    g.box(c - 1, 1, e + 1, c + 1, 3, d - 1, None)
    for x, z in ((0, 0), (w - 1, 0), (0, d - 1), (w - 1, d - 1)): g.put(x, 0, z, 'moss_block'); g.put(x, 1, z, 'flowering_azalea')
    return g


def aiguille(w, d, r, h=None):
    """Tour fine de comblement : angles rabattus, meneaux clairs, jardins aux paliers, couronne lumineuse."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'light_gray_concrete'); h = h or r.randint(20, 34); n = r.choice(NEON); dark = r.random() < .3
    wall, glass, slab = ('polished_deepslate', 'gray_stained_glass', 'polished_blackstone') if dark else ('smooth_quartz', 'light_blue_stained_glass', 'white_concrete')
    cuts = sorted({round(h * t) for t in (.45, .78)}) if min(w, d) >= 7 else [round(h * .7)]; q = 0
    for y in range(1, h + 1):
        if y in cuts and min(w, d) - 2 * (q + 1) >= 3:                       # retrait planté
            for x in range(q, w - q):
                for z in range(q, d - q):
                    if x in (q, w - 1 - q) or z in (q, d - 1 - q): g.put(x, y, z, 'moss_block'); g.put(x, y + 1, z, r.choice(['azalea', 'flowering_azalea', 'fern', 'cherry_leaves[persistent=true]'])) if r.random() < .75 else None
            q += 1
        x0, x1, z0, z1 = q, w - 1 - q, q, d - 1 - q
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                ex, ez = x in (x0, x1), z in (z0, z1)
                if ex and ez: g.put(x, y, z, wall) if y < 4 or y % 5 == 0 else None
                elif ex or ez:
                    u = z - z0 if ex else x - x0; g.put(x, y, z, slab if y % 5 == 0 else wall if u % 2 else glass)
                elif y % 5 == 0: g.put(x, y, z, 'sea_lantern' if (x, z) == (w // 2, d // 2) else slab)
    for x, z in ((q, q), (w - 1 - q, q), (q, d - 1 - q), (w - 1 - q, d - 1 - q)): g.box(x, h + 1, z, x, h + 2, z, 'end_rod[facing=up]')
    g.box(q, h + 1, q, w - 1 - q, h + 1, d - 1 - q, slab); g.box(q + 1, h + 1, q + 1, w - 2 - q, h + 1, d - 2 - q, f'{n}_concrete'); g.put(w // 2, h + 2, d // 2, 'sea_lantern'); g.box(w // 2, h + 3, d // 2, w // 2, h + 5, d // 2, 'lightning_rod[facing=up]')
    g.box(w // 2, 1, d - 1, w // 2, 2, d - 1, None); g.put(w // 2, 3, d - 1, 'sea_lantern')
    return g


def ruche(w, d, r):
    """Petit habitat empilé : modules décalés d'un cran, balcons plantés, enseigne lumineuse."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'light_gray_concrete'); y = 1; n = r.sample(NEON, 2)
    for k in range(r.randint(3, 6)):
        a, b = r.choice([(0, 1), (1, 0), (0, 0), (1, 1)]); x0, z0, x1, z1 = a, b, w - 2 + a, d - 2 + b
        g.box(x0, y, z0, x1, y + 3, z1, 'smooth_quartz' if k % 2 else 'white_concrete'); g.box(x0 + 1, y + 1, z0 + 1, x1 - 1, y + 2, z1 - 1, None)
        for u in range(x0 + 1, x1): g.box(u, y + 1, z1, u, y + 2, z1, 'light_blue_stained_glass'); g.box(u, y + 1, z0, u, y + 2, z0, 'light_blue_stained_glass')
        for u in range(z0 + 1, z1): g.box(x0, y + 1, u, x0, y + 2, u, 'light_blue_stained_glass' if u % 2 else f'{n[k % 2]}_concrete'); g.box(x1, y + 1, u, x1, y + 2, u, 'light_blue_stained_glass' if u % 2 else f'{n[k % 2]}_concrete')
        g.put(w // 2, y + 3, d // 2, 'sea_lantern'); y += 4
        for u in range(w):
            if (z1 + 1 < d) and r.random() < .5: g.put(u, y - 1, d - 1, 'smooth_quartz_slab[type=top]')
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1): g.put(x, y, z, 'moss_block'); g.put(x, y + 1, z, r.choice(['azalea', 'flowering_azalea', 'fern', 'short_grass', 'cherry_leaves[persistent=true]'])) if r.random() < .6 else None
    g.box(w // 2, 1, d - 2, w // 2, 2, d - 1, None)
    return g


# (grands terrains, petits terrains) par âge
B, T_ = market(['orange', 'red', 'yellow'], 'acacia'), market(['red', 'purple', 'light_blue'], 'birch', 'smooth_sandstone')
STYLES = [
    ([hut, tipi, hut, bones, grove()], [tipi, hut, grove(), hut]),
    ([mudhouse, mudhouse, farm, granary, mudhouse], [mudhouse, farm, B, mudhouse]),
    ([villa, temple, villa, baths, insula, insula], [villa, insula, T_, insula]),
    ([timber, tavern, church, timber, windmill, tavern, watchtower], [timber, timber, market(['red', 'blue', 'green'], 'spruce', 'cobblestone'), timber]),
    ([palazzo, canal, domed, palazzo, jardin, canal], [palazzo, canal, canal, palazzo]),
    ([factory, tenement, gasometer, tenement, halle, factory], [tenement, tenement, halle, tenement]),
    ([tower, scar, flats, twins, park, tower, modules, scar], [flats, scar, tower, park, modules]),
    ([spire, neon, pods, corolle, arcology, spire, arcology, hoverpad, neon, corolle, biodome, spire], [pods, spire, corolle, neon, arcology, spire, biodome]),
]
TALL = (tower, spire, scar, twins, neon, aiguille)
COMBLEMENT = [aiguille, aiguille, aiguille, ruche, pods, spire]                # entre les grands immeubles de la ville futuriste
RAW = (grove, park, jardin)                                                 # rien à patiner


SOIL = {'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'moss_block', 'rooted_dirt', 'farmland', 'mud'}
POTS = {'azalea': 'azalea_bush', 'flowering_azalea': 'flowering_azalea_bush', **{k: k for k in 'fern poppy dandelion cornflower oxeye_daisy allium pink_tulip dead_bush'.split()}}


def tidy(g):
    """Plantes hors sol mises en pot, terres labourées couvertes rendues à la terre : rien ne se décroche en jeu."""
    for (x, y, z), b in sorted(g.items()):
        n = b.split('[')[0].removeprefix('minecraft:'); under = g.get((x, y - 1, z)); u = under and under.split('[')[0].removeprefix('minecraft:')
        if n in POTS or n in ('short_grass', 'brown_mushroom'):
            if u in SOIL or u is None and y == 1: 
                if n == 'brown_mushroom': g[x, y, z] = 'fern'
            elif u is None or n not in POTS or u in ('water', 'air'): del g[x, y, z]
            else: g[x, y, z] = 'potted_' + POTS[n]
        elif n == 'farmland':
            up = g.get((x, y + 1, z), 'air').split('[')[0].removeprefix('minecraft:')
            if up not in ('air', 'wheat', 'carrots', 'potatoes', 'beetroots'): g[x, y, z] = 'dirt'
    return g


def build(f, w, d, r, h=None):
    """Point d'entrée : construit puis applique les dégradés."""
    g = f(w, d, r, h) if h and f in TALL else f(w, d, r)
    return tidy(degrade(g, r))
