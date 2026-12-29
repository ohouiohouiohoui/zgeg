"""La ville voisine : 8 âges × 5 étapes (4 quartiers + centre)."""
import math, random
import numpy as np
from . import futur, prefabs as F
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


def lamp(g, x, z, post='oak_fence', head='lantern[hanging=false]', h=3, y=1):
    g.box(x, y, z, x, y + h - 1, z, post)
    g.put(x, y + h, z, head)


ROADS = [('coarse_dirt', 'dirt_path', None), ('packed_mud', 'gravel', None), ('smooth_sandstone', 'sandstone', None),
         ('cobblestone', 'mossy_cobblestone', None), ('polished_andesite', 'stone_bricks', None), ('stone_bricks', 'smooth_stone', None),
         ('gray_concrete', 'black_concrete', 'white_concrete'), ('white_concrete', 'light_gray_concrete', 'sea_lantern')]
LAMPS = [None, ('mud_brick_wall', 'campfire[lit=true]'), ('sandstone_wall', 'lantern[hanging=false]'), ('spruce_fence', 'lantern[hanging=false]'),
         ('stone_brick_wall', 'lantern[hanging=false]'), ('polished_blackstone_wall', 'lantern[hanging=false]'), ('iron_bars', 'sea_lantern'), ('end_rod[facing=up]', 'sea_lantern')]


def street_lamp(g, a, x, y, z):
    """Réverbère de l'époque : socle, fût, bras et lanterne suspendue."""
    if T and fut(a): g.box(x, y, z, x, y + 2, z, T.lampe[0]); g.put(x, y + 3, z, T.lampe[1]); return
    post, head = LAMPS[a]
    if a in (3, 4, 5):
        base = {3: 'cobblestone_wall', 4: 'chiseled_stone_bricks', 5: 'polished_blackstone_bricks'}[a]; g.put(x, y, z, base); g.box(x, y + 1, z, x, y + 3, z, post); g.put(x + 1, y + 3, z, post); g.put(x + 1, y + 2, z, 'lantern[hanging=true]')
        if a > 3: g.put(x - 1, y + 3, z, post); g.put(x - 1, y + 2, z, 'lantern[hanging=true]'); g.put(x, y + 4, z, 'lightning_rod[facing=up]')
    elif a == 6: g.put(x, y, z, 'polished_deepslate'); g.box(x, y + 1, z, x, y + 4, z, post); g.put(x, y + 5, z, 'smooth_quartz_slab[type=bottom]'); g.put(x + 1, y + 5, z, 'smooth_quartz_slab[type=top]'); g.put(x + 1, y + 4, z, 'sea_lantern')
    elif a == 7: g.put(x, y, z, 'smooth_quartz'); g.box(x, y + 1, z, x, y + 3, z, post); g.put(x, y + 4, z, 'pearlescent_froglight[axis=y]'); g.put(x, y + 5, z, 'smooth_quartz_slab[type=bottom]')
    else: lamp(g, x, z, post, head, 2, y)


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
            for f in F.faces(g, 2 + 2 * k, 2 + 2 * k, 22 - 2 * k, 22 - 2 * k):
                for u in range(0, f.n, 3): f.box(u, 1 + 3 * k, 1, u, 2 + 3 * k, 1, 'mud_brick_wall'); f.put(u, 3 + 3 * k, 1, 'mud_brick_stairs[facing=<i>,half=top]')
                for u in range(1, f.n - 1):
                    if k and r.random() < .4: f.put(u, 1 + 3 * k, 1, r.choice(['azalea', 'flowering_azalea', 'oak_leaves[persistent=true]']))
        for y in range(1, 16):
            z = 23 - round((y - 1) * 10 / 15); g.box(11, 1, z, 13, y, z, 'mud_bricks'); g.box(11, y, z, 13, y, z, 'mud_brick_stairs[facing=north,half=bottom]')
        g.walls(10, 16, 10, 14, 18, 14, 'cut_copper'); g.box(10, 19, 10, 14, 19, 14, 'gold_block'); g.box(12, 16, 14, 12, 17, 14, None); g.put(12, 20, 12, 'campfire[lit=true]')
    elif a == 2:
        for k in range(3): g.box(1 + k, 1 + k, 1 + k, 23 - k, 1 + k, 23 - k, 'smooth_quartz')
        t = F.temple(19, 19, r)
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
        for x0, z0, x1, z1, h in ((7, 6, 17, 16, 19), (1, 1, 5, 5, 13), (19, 1, 23, 5, 13), (1, 19, 5, 23, 13), (19, 19, 23, 23, 13)):
            F.cornice(g, x0, h, z0, x1, z1, 'stone_brick')
            for f in F.faces(g, x0, z0, x1, z1):
                for u in (0, f.n - 1): f.box(u, 1, 1, u, 3, 1, 'cobblestone'); f.put(u, 4, 1, F.st('cobblestone'))
                f.put(f.n // 2, h - 3, 1, 'red_wall_banner[facing=<o>]')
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
        for x0, z0, x1, z1 in ((2, 6, 22, 18), (6, 2, 18, 22)):
            F.cornice(g, x0, 10, z0, x1, z1, 'smooth_quartz')
            for f in F.faces(g, x0, z0, x1, z1):
                for u in range(0, f.n, 4): f.box(u, 1, 1, u, 9, 1, 'quartz_pillar[axis=y]'); f.put(u, 11, 0, 'chiseled_quartz_block')
        for k in range(16): g.put(round(c + 8.4 * math.cos(k * math.pi / 8)), 17, round(c + 8.4 * math.sin(k * math.pi / 8)), 'diorite_wall')
        for x in (3, 21): g.walls(x - 1, 1, 21, x + 1, 17, 23, 'calcite'); g.hip(x - 1, 18, 21, x + 1, 23, 'waxed_oxidized_cut_copper')
    elif a == 5:       # tour de fer + horloge
        m = 'create:industrial_iron_block'
        for y in range(1, 47):
            q = max(1, round(11 * (1 - y / 46) ** 1.9 + .6)); th = 2 if y < 14 else 1
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for i in range(th):
                        for j in range(th): g.put(c + sx * (q - i), y, c + sz * (q - j), 'deepslate_tiles' if y < 12 else 'polished_deepslate' if y < 26 else m)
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
        for f, q, h, y0 in ((F.scar, 19, 26, 0), (F.neon, 13, 44, 0)):
            for (x, y, z), b in f(q, q, R(5), h).items():
                if y > 0 or q == 19: g.put(x + (25 - q) // 2 - (0 if q == 19 else 1), y, z + (25 - q) // 2 - (0 if q == 19 else 2), b)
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
    return F.tidy(F.degrade(g, R(a + 77)))


# --- terrain & assemblage --------------------------------------------------


# --- géographie : un anneau de terre naturel autour de l'île du joueur -----
N = 216                                   # demi-côté de la carte
RM = 144                                  # rayon moyen de l'anneau
SPAN = [20, 43, 67, 91, 115, 139, 163, 200]   # demi-ouverture (degrés) de la ville à chaque âge ; 200 = cercle fermé
T = None                                   # thème d'après une Renaissance (generator/futur.py) ; None : la première ville
fut = lambda a: a == 7 if T is None else a >= T.fut
SEL = 0                                    # décale les tirages : chaque Renaissance bâtit une autre ville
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
    def __init__(self, seed=7, dense=False):
        r = R(seed); rough = noise(46, seed) * 11 + noise(12, seed + 1, 2) * 2.5
        ph = (seed - 7) * 47; thick = 43 + 5 * np.sin(np.radians(ANG * 3 + 40 + ph)) + 4 * np.sin(np.radians(ANG * 5 + 200 + ph))
        v = RR - RM - 7 * np.sin(np.radians(ANG * 2 + 70 + ph)) - 5 * np.sin(np.radians(ANG * 5 + ph)); self.v = v
        self.D = []
        for span in SPAN:                                # distance au rivage : capsule arquée, bouts arrondis
            over = np.maximum(0, np.radians(np.abs(ANG) - span + np.degrees(20 / RM)) * RM) if span < 180 else 0
            self.D.append(np.minimum(thick - np.hypot(v, over) + rough, RR - 84 + noise(20, seed + 5) * 3))
        for k in range(1, 8): self.D[k] = np.maximum(self.D[k], self.D[k - 1])
        F = self.D[-1]; big = self.big = RM + 9 * np.sin(np.radians(ANG * 3 + 15 + ph)) + 5 * np.sin(np.radians(ANG * 7 + 80 + ph))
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

        # densification futuriste : les immeubles s'étendent jusqu'à ne laisser que des ruelles, puis des tours fines comblent les vides
        full = np.zeros(XX.shape, bool); ok = (F >= 4) & ~self.boul
        put = lambda l: full.__setitem__((slice(l[0] + N, l[0] + l[2] + N), slice(l[1] + N, l[1] + l[3] + N)), True)
        for l in self.lots: put(l)
        self.grown = [list(l) for l in self.lots]
        for _ in range(7 if dense else 4):
            for l in self.grown:
                if l[5] in ('monument', 'place'): continue
                for sx, sz, lim in ((-1, 0, 2), (1, 0, 2), (0, -1, 3), (0, 1, 3)):
                    x, z, w, d = l[:4]; X, Z = x + N, z + N
                    if (w if sx else d) >= 19: continue
                    k = 2 if dense else 3                                    # largeur minimale d'une ruelle
                    strip = (slice(X - k, X) if sx < 0 else slice(X + w, X + w + k) if sx > 0 else slice(X - 2, X + w + 2), slice(Z - k, Z) if sz < 0 else slice(Z + d, Z + d + k) if sz > 0 else slice(Z - 2, Z + d + 2))
                    if full[strip].any() or not ok[strip].all(): continue
                    if sx: l[2] += 1; l[0] += min(sx, 0)
                    else: l[3] += 1; l[1] += min(sz, 0)
                    put(l)
        self.infill = [[] for _ in self.lots]; self.taken = np.full(XX.shape, -1)
        for i, l in enumerate(self.grown): self.taken[l[0] + N:l[0] + l[2] + N, l[1] + N:l[1] + l[3] + N] = i
        for size, tries in (((9, 9), 12000), ((9, 7), 12000), ((7, 7), 25000), ((7, 5), 25000), ((5, 5), 40000)):
            for _ in range(tries):
                w, d = size if r.random() < .5 else size[::-1]; t, q = r.uniform(-math.pi, math.pi), r.uniform(84, 206); x, z = round(q * math.cos(t)), round(q * math.sin(t)); X, Z = x + N, z + N
                if not (20 < X < 2 * N - 20 and 20 < Z < 2 * N - 20): continue
                e = 1 if dense else 2; m = (slice(X - e, X + w + e), slice(Z - e, Z + d + e)); i = int(own[X + w // 2, Z + d // 2])
                if full[m].any() or not ok[m].all() or i <= 0 or plaza[m].any(): continue
                self.infill[i].append((x, z, w, d, r.randrange(4))); put((x, z, w, d)); self.taken[X:X + w, Z:Z + d] = i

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
WILD = [.1, .2, .16, .08, .05, .03, .03, .03]       # part de parcelles laissées à la nature


def dock(g, m, age):
    """Ponton de la ville, face à l'île du joueur (les tonneaux de livraison sont à son extrémité)."""
    plank, post = T.quai if T and fut(age) else DOCKS[age]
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
        if all(abs(x - u) + abs(z - v) > 5 for u, v in put): put.append((x, z)); F.big_tree(g, x, z, r, kind, y=m.at(m.h, x, z) + 1, q=r.choice([2, 2, 3]))
    for x, z in ok:
        h = m.at(m.h, x, z)
        if r.random() < .05 and (x, h + 1, z) not in g and g.get((x, h, z)) == 'grass_block': g[x, h + 1, z] = r.choice(['poppy', 'dandelion', 'cornflower', 'short_grass', 'short_grass'])


def place(age, i, r):
    """Place secondaire 19×19 : un grand bâtiment de l'époque au milieu des pavés."""
    g = Grid(); main, alt, _ = ROADS[age]
    g.disc(9, 0, 9, 11, main); g.disc(9, 0, 9, 8.6, alt, 7.6)
    stars = [[F.bones, F.hut], [F.granary, F.mudhouse], [F.temple, F.baths], [F.church, F.watchtower, F.windmill], [F.domed, F.jardin, F.palazzo], [F.halle, F.gasometer, F.factory], [F.twins, F.scar, F.modules], [F.corolle, F.hoverpad, F.biodome, F.neon]][age]
    f = stars[i % len(stars)]; g.stamp(F.build(f, 13, 13, r), 3, 3, 13, 13, i % 4); return g


def is_built(m, a, i, r):
    """Vrai si la parcelle porte un bâtiment à l'âge a (sinon elle reste à la nature)."""
    x, z, w, d, _, kind = m.lots[i]
    return m.D[a][x + N:x + w + N, z + N:z + d + N].min() >= 3.5 and (kind in ('monument', 'place') or r.random() >= (0 if T and fut(a) else WILD[a]))


def hauteur(x, z):
    """Amphithéâtre : bas près de l'eau, plus haut derrière, pour que tout se voie depuis l'île."""
    return .5 + .75 * min(1, max(0, (math.hypot(x, z) - 92) / 85))


MAGLEV = 17                                             # altitude du viaduc


def maglev(g, m, cells):
    """Train magnétique suspendu : viaduc blanc à fil lumineux au-dessus du boulevard, piles en Y et rames en route."""
    axe, bord, verre = T.rail if T else ('sea_lantern', 'smooth_quartz', 'light_blue_stained_glass')
    for c in cells:
        if not m.at(m.boul, *c) or m.at(m.D[7], *c) < 4 or abs(c[1]) <= 2 and c[0] < RM: continue
        off = m.at(RR - m.big, *c); arc = m.at(ANG, *c) * 2.5; x, z = c
        if abs(off) > 2.4: continue
        g[x, MAGLEV, z] = axe if abs(off) < .55 else bord if abs(off) < 1.6 else verre
        if arc % 15 < .5 and abs(off) < .8:
            for y in range(m.at(m.h, x, z) + 1, MAGLEV): g[x, y, z] = 'smooth_quartz' if y > 5 else 'light_gray_concrete'
        elif arc % 15 < .5: g[x, MAGLEV - 1, z] = 'smooth_quartz'
        k = arc % 75                                    # une rame tous les 30 degrés
        if k < 13 and abs(off) < 1.6:
            for y in (1, 2, 3): g[x, MAGLEV + y, z] = 'light_blue_stained_glass' if y == 2 and k % 3 > .7 else 'white_concrete' if y < 3 else 'smooth_quartz'
            if k < .5 or k > 12.5: g[x, MAGLEV + 1, z] = 'sea_lantern'


COURSES = ['yellow_concrete', 'white_concrete', 'red_concrete', 'light_blue_concrete', 'lime_concrete', 'orange_concrete', 'black_concrete']


def trafic(g, m, a, cells):
    """Villes d'après : voitures volantes sur deux couloirs et, au dernier âge, l'anneau suspendu qui ceint toute la ville."""
    for x, z in cells:
        if not m.at(m.boul, x, z) or m.at(m.D[a], x, z) < 2 or abs(z) <= 3 and x < RM + 14: continue
        off = m.at(RR - m.big, x, z); arc = m.at(ANG, x, z) * 2.5 + 500
        for y, o, pas in ((25, 1.5, 19), (30, -1.5, 23)):
            n = int(arc // pas); k = arc % pas - (n * 7 % 5); c = COURSES[n * 5 % 7]
            if not 0 <= k < 5 or abs(off - o) >= 1.4: continue
            c2 = abs(off - o) < .6; g[x, y, z] = ('ochre_froglight[axis=y]' if o > 0 else 'shroomlight') if k < .8 and not c2 else 'shroomlight' if k >= 4.2 and not c2 else c
            if 1 <= k < 4 and c2: g[x, y + 1, z] = 'black_stained_glass'
        if a == 7 and abs(off) <= 3.2:
            y = 44; g[x, y, z] = T.rail[0] if abs(off) < .6 else T.F[-1] if abs(off) < 2.3 else T.A[0]
            if abs(off) >= 2.3: g[x, y + 1, z] = T.rail[2]
            elif int(arc) % 9 == 0 and abs(off) > 1.4: g[x, y - 1, z] = T.L[0]


def develop(g, m, a, i):
    """Reconstruit la parcelle i (bâtiment, jardin et bouts de rues qui lui appartiennent) dans le style de l'âge a."""
    x, z, w, d, rot, kind = m.lots[i]; r = R(a * 4001 + i + SEL); D = m.D[a]; main, alt, line = T.rue if T and fut(a) else ROADS[a]
    cells = [c for c in m.cells[i] if m.at(D, *c) >= 0]
    if not cells: return
    built = is_built(m, a, i, r)
    ferme = lambda l: m.D[a][l[0] + N:l[0] + l[2] + N, l[1] + N:l[1] + l[3] + N].min() >= 3.5
    comble = [l for l in m.infill[i] if not T or ferme(l)]
    if T and fut(a):                                     # toutes ses cases, bâties ou non : l'âge d'avant y a peut-être laissé une tour
        if built and ferme(m.grown[i]): x, z, w, d = m.grown[i][:4]
        cells = [c for c in cells if m.at(m.taken, *c) in (-1, i)] + [(u, v) for l in m.infill[i] + [m.grown[i]] for u in range(l[0], l[0] + l[2]) for v in range(l[1], l[1] + l[3]) if m.at(m.owner, u, v) != i and m.at(D, u, v) >= 0]
    elif a == 7:                                         # chaque chantier possède aussi le sol de ses tours de comblement
        if built: x, z, w, d = m.grown[i][:4]
        cells = [c for c in cells if m.at(m.taken, *c) in (-1, i)] + [(u, v) for l in (m.infill[i] if built else []) + ([m.grown[i]] if built else []) for u in range(l[0], l[0] + l[2]) for v in range(l[1], l[1] + l[3]) if m.at(m.owner, u, v) != i]
    surface(g, m, a, cells)
    lamps = []
    for c in cells:
        bo, st = m.at(m.boul, *c), m.at(m.street, *c)
        if m.at(D, *c) < 2 or fut(a) and m.at(m.taken, *c) >= 0: continue
        if not (bo or st):
            if T and fut(a) and built and m.at(D, *c) >= 4: g[c[0], m.at(m.h, *c), c[1]] = T.sol[(c[0] // 2 + c[1] // 2) % 5 == 0]      # cours dallées
            continue
        h = m.at(m.h, *c); off = m.at(RR - m.big, *c); arc = m.at(ANG, *c) * 2.5
        g[c[0], h, c[1]] = (line if line and abs(off) < .55 and arc % 4 < 2 else alt if abs(off) > 2.3 else main) if bo else (alt if (c[0] * 7 + c[1] * 13) % 5 == 0 and (a < 6 or T) else main)
        if LAMPS[a] and (c[0] + 2 * c[1]) % 5 == 0 and (abs(off) > 2.3 if bo else m.at(m.gap, *c) >= 2) and all(abs(c[0] - u) + abs(c[1] - v) > 10 for u, v in lamps): lamps.append(c)
    if built:
        big, small = F.STYLES[a]; f = None; lw, ld = (w, d) if rot % 2 == 0 else (d, w); h = m.at(m.h, m.lots[i][0] + m.lots[i][2] // 2, m.lots[i][1] + m.lots[i][3] // 2)
        if fut(a):                                       # la parcelle agrandie est remise à niveau
            for u in range(x, x + w):
                for v in range(z, z + d):
                    if not (m.lots[i][0] <= u < m.lots[i][0] + m.lots[i][2] and m.lots[i][1] <= v < m.lots[i][1] + m.lots[i][3]):
                        g.cut(u, v, h)
                        for y in range(max(0, m.at(m.h, u, v)), h + 1): g[u, y, v] = 'smooth_quartz' if y < h else 'white_concrete'
        if T and fut(a):
            s = (a - T.fut + 1) / (8 - T.fut)            # chaque âge futuriste rebâtit plus haut
            H = T.haut * (.42 + .58 * s) * hauteur(x + w // 2, z + d // 2)
            b = F.tidy(T.mon(T, R(900 + SEL), s)) if kind == 'monument' else T.bati([T.places[i % len(T.places)]] if kind == 'place' else T.grand if kind == 'grand' else T.petit, lw, ld, r, int(H * (1.25 if kind == 'place' else r.uniform(.72, 1.12))))
        elif kind == 'monument': b = monument(a, R(a + 900 + SEL))
        elif kind == 'place': b = place(a, i, r)
        else:
            f = r.choice(big if kind == 'grand' else small); near = min(math.hypot(x - u, z - v) for u, v, *_, k in m.lots[:14])
            top = {F.spire: 64, F.neon: 56}.get(f, 34); b = F.build(f, lw, ld, r, int(top - min(near, 60) * (.3 if a == 7 else .4) + r.randint(-4, 8)) if f in F.TALL else None)
        # les toits et balcons peuvent déborder d'un bloc sur la rue, au-dessus des passants
        b = Grid({(p[0], p[1] + h, p[2]): v for p, v in b.items() if (kind == 'place' or 0 <= p[0] < lw and 0 <= p[2] < ld or p[1] >= 3 and -1 <= p[0] <= lw and -1 <= p[2] <= ld) and 0 <= p[1] and (v or p[1])})
        g.stamp(b, x, z, lw, ld, rot)
    taken = set()
    if fut(a) and built:                                 # la ville futuriste se densifie jusque dans les cours
        for x1, z1, w1, d1, rot1 in comble:
            h1 = max(m.at(m.h, u, v) for u in (x1, x1 + w1 - 1) for v in (z1, z1 + d1 - 1)); q1 = R(x1 * 977 + z1); f = q1.choice(F.COMBLEMENT if min(w1, d1) >= 7 else F.COMBLEMENT[:4])
            for u in range(x1, x1 + w1):
                for v in range(z1, z1 + d1):
                    taken.add((u, v))
                    for y in range(m.at(m.h, u, v), h1): g[u, y, v] = 'smooth_quartz'
            lw1, ld1 = (w1, d1) if rot1 % 2 == 0 else (d1, w1); near = min(math.hypot(x1 - u, z1 - v) for u, v, *_, k in m.lots[:14])
            b = T.bati([None], lw1, ld1, q1, int(T.haut * (.42 + .58 * s) * hauteur(x1, z1) * q1.uniform(.4, .85))) if T else F.build(f, lw1, ld1, q1, int(40 - min(near, 60) * .25 + q1.randint(-7, 7)) if f in F.TALL else None)
            g.stamp(Grid({(p[0], p[1] + h1, p[2]): v for p, v in b.items() if 0 <= p[0] < lw1 and 0 <= p[2] < ld1 and p[1] >= 0}), x1, z1, lw1, ld1, rot1)
    if fut(a): maglev(g, m, cells)
    if T and fut(a): trafic(g, m, a, cells)
    outside = [c for c in cells if c not in taken and not (x - 3 <= c[0] < x + w + 3 and z - 3 <= c[1] < z + d + 3)] if built else cells
    if not built:                                        # rocher et buissons : une parcelle sauvage se remarque aussi
        ok = [c for c in cells if m.at(D, *c) >= 5 and not m.at(m.boul, *c) and not m.at(m.street, *c)]
        for u, v in r.sample(ok, min(2, len(ok))): F.boulder(g, u, v, r, m.at(m.h, u, v) + 1)
    plant(g, m, a, outside, r, (.004 if fut(a) else .006) if built else .025, T.arbre if T and fut(a) else TREES[a])
    if built:
        for u, v in lamps: street_lamp(g, a, u, m.at(m.h, u, v) + 1, v)


def steps(seed=7, theme=None):
    """Produit (monde, diff, terres à remblayer, point de repère) pour l'île vierge puis chacune des 160 étapes."""
    global SEL, T
    T = theme; SEL = (seed - 7) * 100003; m = Map(seed, bool(theme)); w = World(); g = View(w); r = R(3)
    land = lambda a, sg=0: [(int(i) - N, int(j) - N) for i, j in zip(*np.nonzero((m.D[a] >= 0) & ((m.D[a - 1] < 3.2) if a else True) & ((ZZ * sg >= 0) if sg else True)))]
    c0 = land(0); surface(g, m, 0, c0); plant(g, m, 0, c0, r, .012, 'oak'); dock(g, m, 0); yield m, w, w.diff(), [(0, 0)], (110, 0, 0)
    order = sorted(range(1, len(m.lots)), key=lambda i: abs(m.at(ANG, m.lots[i][0] + m.lots[i][2] // 2, m.lots[i][1] + m.lots[i][3] // 2)) + r.uniform(-7, 7))
    for a in range(8):
        jobs = []; todo = [1, -1] if a else []
        for i in order:
            c = m.cells[i]
            if sum(m.at(m.D[a], *p) >= 4 for p in c) < 12: continue             # quelques grains de sable : rien à voir
            if todo and any(m.at(m.D[a - 1], *p) < 0 <= m.at(m.D[a], *p) for p in c): jobs += [(6, 'land', sg) for sg in todo]; todo = []
            jobs.append((3 if m.lots[i][5] == 'place' else 1 if is_built(m, a, i, R(a * 4001 + i + SEL)) else .1, 'lot', i))
        jobs += [(6, 'land', sg) for sg in todo]
        # une parcelle laissée à la nature accompagne le chantier voisin plutôt que d'occuper une étape à elle seule
        packs = []
        for j in jobs:
            if packs and j[0] < 1 and len(jobs) - sum(map(len, packs)) > STEPS - len(packs): packs[-1].append(j)
            else: packs.append([j])
        jobs = packs; total = sum(j[0] for k in jobs for j in k) + .001; groups = [[] for _ in range(STEPS)]; acc = 0
        n = 0
        for k in range(STEPS):                           # parts égales, jamais d'étape vide
            while n < len(jobs) and (not groups[k] or acc < total * (k + 1) / STEPS and len(jobs) - n > STEPS - k - 1):
                groups[k] += jobs[n]; acc += sum(j[0] for j in jobs[n]); n += 1
        groups[-1] += [j for k in jobs[n:] for j in k]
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
