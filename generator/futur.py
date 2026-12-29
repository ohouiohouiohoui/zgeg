"""Les six villes d'après la Renaissance. Chacune a sa matière, ses silhouettes, son monument, et bascule dans le futur un âge plus tôt que la précédente."""
import math
from . import prefabs as F
from .voxel import Grid

PLANTES = ['azalea', 'flowering_azalea', 'fern', 'cherry_leaves[persistent=true]']


# --- volumes ---------------------------------------------------------------
def boule(g, cx, cy, cz, r, mat, ry=None, creux=True):
    """Ellipsoïde ; mat(x, y, z) -> bloc."""
    ry = ry or r; R, H = math.ceil(r), math.ceil(ry); q = lambda x, y, z: (x * x + z * z) / (r + .3) ** 2 + y * y / (ry + .3) ** 2 <= 1
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            for y in range(-H, H + 1):
                if q(x, y, z) and not (creux and all(q(x + a, y + b, z + c) for a, b, c in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))): g.put(round(cx + x), round(cy + y), round(cz + z), mat(x, y, z))


def anneau(g, cx, cy, cz, r, mat, ax=0., az=0., e=.8):
    """Anneau de rayon r, incliné de ax et az (pentes)."""
    n = int(r * 9)
    for k in range(n):
        a = 2 * math.pi * k / n; x, z = math.cos(a), math.sin(a); c = 1 / math.sqrt(1 + (x * ax + z * az) ** 2)
        for t in ([0] if e < 1 else [i * .7 for i in range(int(e / .7) + 1)]):
            q = (r - t) * c; g.put(round(cx + q * x), round(cy + q * (x * ax + z * az)), round(cz + q * z), mat(k / n, t))


def roue(g, cx, cy, cz, r, mat, ep=1):
    """Anneau vertical, face au sud."""
    for x in range(-math.ceil(r) - 1, math.ceil(r) + 2):
        for y in range(-math.ceil(r) - 1, math.ceil(r) + 2):
            d = math.hypot(x, y)
            if r - ep - .3 < d <= r + .3:
                for z in (-1, 0, 1): g.put(cx + x, cy + y, cz + z, mat(math.atan2(y, x), z, d > r - .7))


def eclat(g, x0, z0, dx, dz, h, q, P, r, lum=None, y0=0):
    """Cristal hexagonal penché, du pied sombre à la pointe claire."""
    for y in range(h):
        t = y / h; rr = q * (.75 + .5 * t if t < .55 else (1 - t) / .45 * 1.02); cx, cz = x0 + dx * y, z0 + dz * y; R = math.ceil(rr) + 1
        for x in range(-R, R + 1):
            for z in range(-R, R + 1):
                f = lambda a, b: max(abs(a), abs(a) * .5 + abs(b) * .866)
                X, Z = x + round(cx) - cx, z + round(cz) - cz; d = f(X, Z)
                if d <= max(rr, .5) and (d > rr - 1.15 or t > .9): g.put(round(cx) + x, y0 + y, round(cz) + z, P[max(0, min(len(P) - 1, int(t * len(P) + r.uniform(-.45, .45))))])
        if lum and y % 4 == 2 and rr > 1.6: g.put(round(cx), y0 + y, round(cz), lum)


# --- la tour paramétrique --------------------------------------------------
FORMES = ['gradins', 'rond', 'vrille', 'biseau', 'jumeau', 'galbe', 'blocs', 'arche', 'hexa', 'sablier']


def tour(T, w, d, r, h, forme=None, peau=None, couronne=None):
    g = Grid(); cx, cz = (w - 1) / 2, (d - 1) / 2; mi = min(w, d); forme = forme or r.choice(T.formes if mi >= 9 else [f for f in T.formes if f in ('gradins', 'biseau', 'blocs', 'rond', 'hexa')] or ['gradins'])
    peau = peau or r.choice(T.peaux); e = 1 if T.saillie and mi >= 7 else 0; hx, hz = cx - e + .5, cz - e + .5; tw = r.choice((-1, 1)) * r.uniform(.6, 1.3); s0 = r.randint(0, 99); sens = r.randrange(4); acc, acc2 = r.sample(T.A, 2)
    cuts = sorted(r.uniform(.3, .9) for _ in range(3)); dec = [(r.randint(-1, 1), r.randint(-1, 1)) for _ in range(40)]; pas = r.choice((7, 9, 11)); lum = r.choice(T.L); V = r.choice(T.V)
    def dans(x, z, y):
        t = y / h; u, v = (x - cx) / hx, (z - cz) / hz; a, b = abs(u), abs(v)
        if forme == 'gradins': k = 1 - sum(t > c for c in cuts) * (.2 if mi > 8 else .12); return a <= k and b <= k
        if forme == 'rond': return u * u + v * v <= (1.03 - .42 * t ** 2) ** 2
        if forme == 'vrille': c, s = math.cos(tw * t), math.sin(tw * t); k = .86 - .2 * t; return abs(u * c - v * s) <= k and abs(u * s + v * c) <= k
        if forme == 'biseau': return a <= 1 and b <= 1 and y <= h * (.8 + .2 * (u, -u, v, -v)[sens])
        if forme == 'jumeau': return a <= 1 and b <= 1 and (abs(u if w >= d else v) > .24 or y < 7 or y % 18 in (0, 1, 2, 3) and y < h * .8) and not (t > .86 and (u if w >= d else v) > 0)
        if forme == 'galbe': k = .62 + .4 * math.sin(math.pi * (t * .95 + .12)); return u * u + v * v <= k * k
        if forme == 'blocs': o = dec[y // pas]; k = 1 if y < 5 else .84; return abs(x - cx - o[0]) / hx <= k and abs(z - cz - o[1]) / hz <= k
        if forme == 'arche': return a <= 1 and b <= .8 and not (a < .42 - .25 * max(0, (y - h * .45) / (h * .15)) and 5 < y < h * .62)
        if forme == 'hexa': k = 1 - .16 * sum(t > c for c in cuts); return max(a, a * .5 + b * .87) <= k
        k = .55 + .45 * abs(2 * t - 1) ** 1.3; return u * u + v * v <= k * k + .02
    S = [{(x, z) for x in range(w) for z in range(d) if dans(x, z, y)} for y in range(h + 1)] + [set()]
    g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); P, G = T.F if r.random() < .65 else T.F2, T.G
    gl = r.choice(G); L = len(P)
    ronde = forme in ('rond', 'vrille', 'galbe', 'sablier', 'hexa')
    def mur(x, z, y, coin):
        u, v = abs(x - cx) / hx, abs(z - cz) / hz; k = int(z if u >= v else x) + s0; t = y / h
        cadre = P[max(0, min(L - 1, int(t * L + math.sin(x * .7 + y * .35 + s0) * .55 + r.uniform(-.3, .3))))]
        if y <= 4: return lum if y == 4 and k % 3 == 0 else cadre if coin or y == 4 or k % 3 == 0 else gl
        if peau == 'rideau': b = cadre if y % 5 == 0 or k % 3 == 0 or coin else gl
        elif peau == 'bandes': b = (lum if y // 4 % 4 == 0 else acc if y // 4 % 4 == 2 else cadre) if y % 4 == 0 else cadre if y % 4 == 1 else gl
        elif peau == 'resille': b = cadre if (k + y) % 7 == 0 or (k - y) % 7 == 0 or coin else gl
        elif peau == 'neons': b = lum if (k % 8 == 0 if ronde else coin) and y % 7 else acc if y % 9 == 0 else cadre if k % 4 == 0 or y % 3 == 0 else gl
        elif peau == 'fentes': b = gl if k % 2 and y % 6 > 1 else acc if y % 18 == 0 else cadre
        elif peau == 'circuit': b = lum if (k % 5 == 0 and (y + k * 3) % 13 < 6) or (y % 13 == 6 and k % 5 < 3) else cadre
        else: b = gl if (y // 3 + k // 2) % 2 else cadre
        return lum if b == gl and r.random() < .035 else b
    N4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
    for y in range(1, h + 1):
        s, up = S[y], S[y + 1]
        for x, z in s:
            n = [(x + a, z + b) in s for a, b in N4]
            if not all(n): g[x, y, z] = mur(x, z, y, n.count(False) > 1)
            elif (x, z) not in up:                       # terrasse : jardin ou dalle
                g[x, y, z] = T.sol[1] if r.random() < T.vert else P[-1]
            elif y % 5 == 0: g[x, y, z] = T.dalle
        for x, z in S[y - 1] - s if y > 1 else ():      # rebord des retraits
            if (x, y, z) not in g and r.random() < T.vert and all(0 <= q < m for q, m in ((x, w), (z, d))): g[x, y - 1, z] = T.sol[1]; g[x, y, z] = r.choice(PLANTES)
    haut = max(y for y in range(h + 1) if S[y]); top = S[haut]; X, Z = round(sum(p[0] for p in top) / len(top)), round(sum(p[1] for p in top) / len(top)); q = mi // 2
    for y in range(6, h, 10): g.setdefault((X, y, Z), 'sea_lantern')
    couronne = couronne or r.choice(T.couronnes)
    if couronne == 'fleche': n = 4 + h // 9; g.box(X, haut + 1, Z, X, haut + n, Z, V); g.box(X, haut + n + 1, Z, X, haut + n + 3, Z, 'end_rod[facing=up]'); [g.put(X + a, haut + 1 + i, Z + b, V) for i in range(2) for a, b in N4 if mi > 6]
    elif couronne == 'halo': g.box(X, haut + 1, Z, X, haut + 5, Z, V); anneau(g, X, haut + 4, Z, max(2, q - .5), lambda k, t: lum)
    elif couronne == 'jardin': [g.put(x, haut + 1, z, r.choice(PLANTES)) for x, z in top if r.random() < .5]; g.box(X, haut + 1, Z, X, haut + 3, Z, f'{T.arbre}_log[axis=y]'); boule(g, X, haut + 5, Z, 2, lambda *a: f'{T.arbre}_leaves[persistent=true]', 1.6)
    elif couronne == 'dome': boule(g, X, haut, Z, max(1.5, q - 1.5), lambda x, y, z: lum if y < 1 else P[-1] if (x + z) % 3 == 0 else gl)
    elif couronne == 'gemme': y = haut + 5; [g.put(X + a, y + b, Z + c, r.choice(T.G) if abs(a) + abs(b) * .6 + abs(c) > 1 else lum) for a in (-2, -1, 0, 1, 2) for c in (-2, -1, 0, 1, 2) for b in range(-3, 4) if abs(a) + abs(b) * .6 + abs(c) <= 2.1]; g.put(X, haut + 1, Z, 'end_rod[facing=up]')
    elif couronne == 'pad' and mi >= 7: g.box(X, haut + 1, Z, X, haut + 2, Z, V); g.disc(X, haut + 3, Z, q - 1, 'light_gray_concrete'); g.disc(X, haut + 3, Z, q - 1, lum, q - 2); g.box(X - 1, haut + 5, Z - 1, X + 1, haut + 5, Z + 1, acc); g.put(X, haut + 6, Z, 'black_stained_glass')
    else: [g.put(x, haut + 1, z, acc) for x, z in top if any((x + a, z + b) not in top for a, b in N4)]; g.box(X, haut + 1, Z, X, haut + 5, Z, 'iron_bars'); g.put(X, haut + 6, Z, lum)
    T.deco(g, S, w, d, h, r, acc, acc2, lum)
    c = w // 2
    for z in range(d - 1, d // 2, -1):                   # l'entrée, au sud
        if (c, z) in S[1] and (c, z + 1) not in S[1]:
            g.box(c - (mi > 6), 1, z, c + (mi > 6), 3, z, None)
            if z + 1 < d: g.box(c - 1, 4, z + 1, c + 1, 4, z + 1, acc)
            break
    if r.random() < .3: g.put(c, 1, d // 2, 'sea_lantern')
    return g


def enseignes(g, S, w, d, h, r, a, b, lum):
    """Ville Néon : bandeaux verticaux et écrans, en saillie sur les façades."""
    for f in ('s', 'n', 'e', 'w'):
        n = w if f in 'sn' else d
        for _ in range(r.randint(1, 2) if n >= 7 else 1):
            u = r.randrange(1, n - 1); y = r.randint(7, max(8, h // 2)); H = r.randint(5, 16); ecran = n >= 11 and r.random() < .45; L = r.randint(4, 6) if ecran else 1; H = r.randint(5, 8) if ecran else H; ph = r.randint(0, 9); c = r.choice((a, b))
            for i in range(L):
                for k in range(H):
                    U, Y = min(n - 2, u + i), y + k
                    if Y >= h - 3: continue
                    x, z = {'s': (U, d - 1), 'n': (U, 0), 'e': (w - 1, U), 'w': (0, U)}[f]
                    if (x, z) in S[Y]: continue
                    g[x, Y, z] = (lum if (i * 3 + k * 5 + ph) % 7 == 0 else a if math.sin(i * 1.1 + ph) + math.cos(k * .9) > 0 else b) if ecran else lum if k in (0, H - 1) else 'black_concrete' if k % 4 == 2 else c


def lianes(g, S, w, d, h, r, a, b, lum):
    """Ville Canopée : balcons plantés débordant en quinconce."""
    for y in range(6, h - 2, 4):
        for x in range(w):
            for z in range(d):
                if (x, z) not in S[y] and any((x + i, z + j) in S[y] for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))) and ((x + z) // 3 + y // 4) % 3:
                    g[x, y, z] = 'moss_block'; q = r.random()
                    if q < .75: g[x, y + 1, z] = r.choice(['azalea', 'flowering_azalea', 'fern', 'oak_leaves[persistent=true]', 'cherry_leaves[persistent=true]', 'azalea_leaves[persistent=true]'])
                    if q < .25: g[x, y + 2, z] = 'azalea_leaves[persistent=true]'


def pousses(g, S, w, d, h, r, a, b, lum):
    """Ville Cristal : éclats au pied et aux angles."""
    if min(w, d) < 9: return
    for x, z in r.sample([(1, 1), (w - 2, 1), (1, d - 2), (w - 2, d - 2)], 2): eclat(g, x, z, 0, 0, r.randint(6, 13), 1, ['amethyst_block', 'purple_stained_glass', 'magenta_stained_glass', 'pink_stained_glass'], r, None, 1)


def capsules(g, S, w, d, h, r, a, b, lum):
    """Ville Orbitale : anneaux d'amarrage autour des tours."""
    if min(w, d) < 9: return
    c, e, q = w // 2, d // 2, min(w, d) / 2 - .5
    for t in r.sample((.35, .55, .75), 2):
        y = int(h * t); anneau(g, c, y, e, q, lambda k, t: lum if int(k * 24) % 4 == 0 else 'white_concrete')
        for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)): [g.setdefault((c + i * k, y, e + j * k), 'light_gray_concrete') for k in range(int(q))]


def panneaux(g, S, w, d, h, r, a, b, lum):
    """Ville Solaire : ailes de panneaux bleus cernées d'or."""
    if min(w, d) < 7: return
    c = w // 2
    for y in range(12, h - 4, 14):
        for x in range(w):
            for k in range(5):
                z = max((v for v in range(d) if (x, v) in S[y + k]), default=d) + 1      # contre la façade, jamais dans le vide
                if z >= d or abs(x - c) < 2: continue
                g[x, y + k, z] = 'waxed_cut_copper' if x in (0, w - 1) or k in (0, 4) else 'blue_concrete' if (x + k) % 2 else 'black_stained_glass'


def cubes(g, S, w, d, h, r, a, b, lum):
    """Singularité : cubes en suspension au-dessus des toits."""
    if min(w, d) < 9: return
    for _ in range(r.randint(2, 4)):
        k = r.randint(1, 2); x, z, y = r.randint(0, w - 1 - k), r.randint(0, d - 1 - k), h + r.randint(4, 14); g.box(x, y, z, x + k, y + k, z + k, r.choice(['polished_blackstone', 'black_concrete', 'obsidian'])); g.put(x, y, z, lum)


# --- bâtiments à part ------------------------------------------------------
def jardin_vertical(T, w, d, r, h):
    """Tour-forêt : dalles débordantes et vrais arbres aux balcons."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); q = 2 if min(w, d) > 8 else 1; x0, z0, x1, z1 = q, q, w - 1 - q, d - 1 - q; bois = r.choice(['spruce', 'mangrove', 'cherry'])
    for y in range(1, h + 1):
        k = y % 6
        if k == 0:
            s = y // 6 % 2
            for x in range(w):
                for z in range(d):
                    if ((x + z) // 4 + s) % 2 or (x0 - 1 <= x <= x1 + 1 and z0 - 1 <= z <= z1 + 1): g[x, y, z] = 'smooth_quartz' if (x0 <= x <= x1 and z0 <= z <= z1) else 'moss_block'
        else: g.walls(x0, y, z0, x1, y, z1, 'light_blue_stained_glass' if k < 5 else f'{bois}_planks'); [g.put(x, y, z, f'stripped_{bois}_log[axis=y]') for x in (x0, x1) for z in (z0, z1)]
        if k == 1 and y > 6:
            for x in range(w):
                for z in range(d):
                    if not (x0 <= x <= x1 and z0 <= z <= z1) and g.get((x, y - 1, z)) == 'moss_block':
                        p = r.random()
                        if p < .1 and y + 4 < h: g.box(x, y, z, x, y + 1, z, 'oak_log[axis=y]'); boule(g, x, y + 3, z, 1.4, lambda *a: r.choice(['oak', 'azalea', 'flowering_azalea', 'cherry']) + '_leaves[persistent=true]', 1.2)
                        elif p < .75: g.setdefault((x, y, z), r.choice(['azalea', 'flowering_azalea', 'fern', 'oak_leaves[persistent=true]']))
        if k == 5: g.put(w // 2, y, d // 2, 'glowstone')
    g.box(x0, h + 1, z0, x1, h + 1, z1, 'moss_block'); F.big_tree(g, w // 2, d // 2, r, r.choice(['oak', 'cherry']), 5, h + 2, 2)
    g.box(w // 2 - 1, 1, z1, w // 2 + 1, 3, z1, None); return g


def amas(T, w, d, r, h):
    """Bouquet de cristaux penchés sur un socle de basalte."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e, q = w // 2, d // 2, min(w, d) / 2
    g.disc(c, 1, e, q - 1, 'smooth_basalt'); g.disc(c, 2, e, q - 2, 'calcite'); P = r.choice(T.cristaux)
    for i in range(5 if q > 5 else 3): a = i * 2 * math.pi / (5 if q > 5 else 3) + r.random(); L = int(h * r.uniform(.35, .6)); k = (q - 1.6) * .75 / L; eclat(g, c + math.cos(a) * q * .22, e + math.sin(a) * q * .22, math.cos(a) * k, math.sin(a) * k, L, max(1, q * .22), P, r, 'sea_lantern', 1)
    eclat(g, c, e, 0, 0, h, max(1.2, q * .36), P, r, 'pearlescent_froglight[axis=y]', 1); return g


def geode(T, w, d, r, h):
    """Géode ouverte : coque de basalte, cœur d'améthyste."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e, q = w // 2, d // 2, min(w, d) // 2 - 1; ph = r.random() * 6
    for k, m in ((0, ['smooth_basalt', 'deepslate_tiles']), (1, ['calcite', 'diorite']), (2, ['amethyst_block', 'purple_concrete'])):
        if q - k < 2: break
        boule(g, c, q + 1, e, q - k, lambda x, y, z: m[r.random() < .25] if not (y > 0 and math.cos(math.atan2(z, x) - ph) * .8 + y / q > .75) else None)
    eclat(g, c, e, 0, 0, max(8, min(h, q * 4)), max(1, q * .3), T.cristaux[0], r, 'sea_lantern', 3)
    for i in range(5): a = i * 1.26; eclat(g, c + math.cos(a) * q * .4, e + math.sin(a) * q * .4, math.cos(a) * .12, math.sin(a) * .12, q + r.randint(0, 5), 1, T.cristaux[0], r, None, 3)
    return g


def soucoupe(T, w, d, r, h):
    """Restaurant tournant : mât caréné et une à trois soucoupes éclairées."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e, q = w // 2, d // 2, min(w, d) / 2 - .6; n = 1 if h < 34 else 2 if h < 60 else 3; a, lum = r.choice(T.A), r.choice(T.L)
    for y in range(1, h + 1): rr = 1 + 2.2 * max(0, 1 - y / 9) ** 2 + (.8 if q > 6 else 0); g.disc(c, y, e, rr, T.F[min(len(T.F) - 1, y * len(T.F) // h)] if y % 6 else lum, rr - 1)
    for i in range(n):
        y = h - i * 16; k = q * (1 - .13 * i)
        for dy, f, m in ((-3, .35, 'light_gray_concrete'), (-2, .62, 'white_concrete'), (-1, .86, 'smooth_quartz'), (0, 1, None), (1, .97, a), (2, .8, 'white_concrete'), (3, .5, 'light_blue_stained_glass')):
            if m: g.disc(c, y + dy, e, k * f, m, k * f - 3 if dy < 3 else None)
            else: g.disc(c, y, e, k, 'smooth_quartz'); anneau(g, c, y, e, k, lambda t, _: lum if int(t * 32) % 2 else 'light_blue_stained_glass')
    g.box(c, h + 4, e, c, h + 9, e, 'lightning_rod[facing=up]'); return g


def fusee(T, w, d, r, h):
    """Fusée sur son pas de tir, avec sa tour de service."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, 'gray_concrete'); g.walls(0, 0, 0, w - 1, 0, d - 1, 'yellow_concrete'); c, e = w // 2, d // 2; q = min(3.4, min(w, d) * .2); H = max(18, min(h, 62)); a = r.choice(['orange_concrete', 'red_concrete', 'light_blue_concrete'])
    for y in range(4, H + 1):
        t = (y - 4) / (H - 4); rr = q if t < .72 else q * max(.12, 1 - ((t - .72) / .28) ** 1.7); m = a if t > .72 or .4 < t < .44 or y == 8 else 'white_concrete' if y % 9 else 'light_gray_concrete'
        g.disc(c, y, e, rr, m, rr - 1.1)
        if .5 < t < .6 and q > 2: g.put(c, y, e + round(q), 'light_blue_stained_glass'); g.put(c - round(q), y, e, 'light_blue_stained_glass')
    g.disc(c, 3, e, q - .5, 'polished_blackstone'); g.disc(c, 2, e, q - 1.4, 'shroomlight'); g.disc(c, 1, e, q, 'smooth_stone')
    for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in range(1, 12): k = round(q + max(0, 3 - y * .3)); [g.put(c + i * z, y, e + j * z, a) for z in range(round(q) + 1, k + 1) if y > 2 or z == k]
    x = 1
    for y in range(1, H - 3): 
        for i, j in ((0, 0), (2, 0), (0, 2), (2, 2)): g.put(x + i, y, x + j, 'red_concrete' if y // 4 % 2 else 'white_concrete')
        if y % 4 == 0: g.walls(x, y, x, x + 2, y, x + 2, 'iron_bars')
        if y % 14 == 10: n = max(1, c - x - 2); [g.put(x + 2 + k, y, x + 2 + min(k, e - x - 2), 'light_gray_concrete') for k in range(n)]
    g.put(x + 1, H - 3, x + 1, 'sea_lantern'); return g


def tore(T, w, d, r, h):
    """Station : grande roue habitée dressée sur ses jambes."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e, q = w // 2, d // 2, w // 2 - 1; y0 = q + 4 + max(0, min(14, h // 5)); lum, a = r.choice(T.L), r.choice(T.A)
    roue(g, c, y0, e, q, lambda t, z, ext: 'light_blue_stained_glass' if z and int(t * q / 2) % 2 else lum if not z and ext and int(t * q) % 4 == 0 else 'smooth_quartz' if ext else 'white_concrete', 2)
    for k in range(-q + 2, q - 1): g.put(c + k, y0, e, 'light_gray_concrete'); g.put(c, y0 + k, e, 'light_gray_concrete')
    boule(g, c, y0, e, 2, lambda x, y, z: a if y == 0 else 'white_concrete')
    for y in range(1, y0 - 1): k = round((y0 - y) * .32); [g.put(c + s * min(k, q), y, e + i, 'smooth_quartz' if y % 5 else a) for s in (-1, 1) for i in (-1, 1)]
    return g


def pyramide(T, w, d, r, h):
    """Arcologie pyramidale : arêtes d'or, verrières et capteurs, pyramidion en lévitation."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); q = min(w, d) // 2; p = max(2, min(5, h // max(1, q))); ox, oz = w // 2 - q, d // 2 - q; k = 0; y = 1
    while q - k >= 1:
        x0, z0, x1, z1 = ox + k, oz + k, ox + 2 * q - k, oz + 2 * q - k
        for j in range(p):
            for f in F.faces(g, x0, z0, x1, z1):
                for u in range(f.n): f.put(u, y, 0, 'gold_block' if u in (0, f.n - 1) else 'black_concrete' if j == p - 1 else 'blue_concrete' if u % 3 else 'ochre_froglight[axis=y]' if (y + k) % 4 == 0 else 'waxed_cut_copper')
            y += 1
        g.box(x0, y - 1, z0, x1, y - 1, z1, 'smooth_sandstone'); g.walls(x0, y - 1, z0, x1, y - 1, z1, 'waxed_cut_copper'); k += 1
    c, e = ox + q, oz + q; y += 2
    for i, m in enumerate((2, 1, 0)): g.box(c - m, y + i, e - m, c + m, y + i, e + m, 'gold_block')
    g.box(c, y - 3, e, c, y - 1, e, 'end_rod[facing=up]'); g.box(w // 2 - 1, 1, d - 3, w // 2 + 1, 3, d - 1, None); return g


def tournesol(T, w, d, r, h):
    """Héliostat : tige courbe et corolle de miroirs tournée vers le ciel."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e, q = w // 2, d // 2, min(w, d) / 2 - .5
    for y in range(1, h): rr = 1.2 + 1.6 * max(0, 1 - y / 10) ** 2; g.disc(c, y, e, rr, 'waxed_cut_copper' if y % 7 else 'ochre_froglight[axis=y]', rr - 1)
    for x in range(w):
        for z in range(d):
            u, v = x - c, z - e; dd = math.hypot(u, v)
            if dd > q: continue
            y = h + round((dd / q) ** 2 * 3 - v * .35); a = math.atan2(v, u); pet = int((a + math.pi) / (2 * math.pi) * 12) % 2
            g[x, y, z] = 'gold_block' if dd > q - 1.1 else 'shroomlight' if dd < 1.6 else 'yellow_concrete' if dd < q * .4 else 'blue_concrete' if pet else 'black_stained_glass'
            if dd < q - 1: g[x, y - 1, z] = 'waxed_copper_block'
    g.box(c, h, e, c, h + 5, e, 'end_rod[facing=up]')
    for i in range(3):
        y = int(h * (.3 + .2 * i)); a = i * 2.1; [g.put(round(c + math.cos(a) * k), y + k // 2, round(e + math.sin(a) * k), 'waxed_oxidized_cut_copper') for k in range(1, int(q))]
    return g


def monolithe(T, w, d, r, h):
    """Stèle noire parcourue de circuits, fendue de lumière."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c = w // 2; z0, z1 = max(0, d // 2 - max(2, d // 5)), min(d - 1, d // 2 + max(2, d // 5)); lum = r.choice(T.L); g.walls(1, 0, 1, w - 2, 0, d - 2, lum) if min(w, d) > 6 else None
    for y in range(3, h + 1):
        for x in range(1, w - 1):
            for z in range(z0, z1 + 1):
                if not (x in (1, w - 2) or z in (z0, z1) or y in (3, h)): continue
                f = abs(x - c - round(2 * math.sin(y * .13))) if h > 30 else abs(x - c)
                g[x, y, z] = lum if f == 0 or (x * 7 + y // 9 * 5) % 11 == 0 and y % 9 < 5 or y % 9 == 5 and (x + y) % 6 < 2 else 'crying_obsidian' if (x * 31 + y * 17 + z * 7) % 41 == 0 else T.F[(x * 13 + y * 7 + z * 5) // 9 % 2]
    g.box(c, 1, d // 2, c, 2, d // 2, 'end_rod[facing=up]')
    for i in range(6): a = i * math.pi / 3; x, z = round(c + (w / 2 - 1.5) * math.cos(a)), round(d // 2 + (d / 2 - 1.5) * math.sin(a)); y = h // 2 + 3 * i; g.box(x, y, z, x + 1, y + 1, z + 1, 'polished_blackstone') if x + 1 < w and z + 1 < d else None
    return g


def fractale(T, w, d, r, h):
    """Cubes emboîtés empilés avec un vide entre chacun : l'édifice flotte."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e = w // 2, d // 2; q = min(w, d) // 2; y = 1; k = q; lum = r.choice(T.L); a = r.choice(T.A)
    while k >= 1 and y < h:
        ox, oz = (0, 0) if k == q else (r.randint(k - q, q - k), r.randint(k - q, q - k)); X, Z = c + ox, e + oz; H = 2 * k
        for dx in range(-k, k + 1):
            for dz in range(-k, k + 1):
                for dy in range(H + 1):
                    b = (abs(dx) == k) + (abs(dz) == k) + (dy in (0, H))
                    if b == 0: continue
                    creux = b == 1 and k > 2 and max(abs(dx) if abs(dx) < k else 0, abs(dz) if abs(dz) < k else 0, abs(dy - k) if 0 < dy < H else 0) < k * .55
                    g.put(X + dx, y + dy, Z + dz, r.choice(T.G) if creux else lum if b == 3 else a if b == 2 and (dx + dz + dy) % 4 == 0 else T.F[(dx * dx + dz + dy) % 3])
        g.box(X, y + H + 1, Z, X, y + H + 2, Z, 'end_rod[facing=up]'); y += H + 3
        if y > h * .55 or r.random() < .6: k -= 1
    return g


def portail(T, w, d, r, h):
    """Anneau de passage ouvert sur le vide."""
    g = Grid(); g.box(0, 0, 0, w - 1, 0, d - 1, T.sol[0]); c, e, q = w // 2, d // 2, w // 2 - 1; y0 = q + 3 + min(12, h // 6); lum = r.choice(T.L)
    for x in range(-q, q + 1):
        for y in range(-q, q + 1):
            if math.hypot(x, y) < q - 1.5: a = math.atan2(y, x) + math.hypot(x, y) * .55; g[c + x, y0 + y, e] = ['purple_stained_glass', 'magenta_stained_glass', 'black_stained_glass', 'blue_stained_glass'][int(a * 2 / math.pi * 2) % 4]
    roue(g, c, y0, e, q, lambda t, z, ext: lum if int((t + math.pi) * 6) % 5 == 0 else 'polished_blackstone' if ext else 'crying_obsidian', 2)
    for y in range(1, y0): k = round(q * .55 * (1 - (y / y0) ** 2)); [g.put(c + s * (k + 2), y, e + i, 'polished_deepslate') for s in (-1, 1) for i in (-1, 0, 1)] if y < y0 - q + 4 else None
    for i in range(1, 5): g.box(c - 3, 0, e + i, c + 3, 0, e + i, 'polished_blackstone_bricks') if e + i < d else None
    return g


def ancien(f, n=1.):
    """Bâtiment de la première ville futuriste, à la hauteur demandée quand il l'accepte."""
    return lambda T, w, d, r, h: F.build(f, w, d, r, int(h * n) if f in F.TALL else None)


# --- monuments (25 × 25), s : avancement de 0 à 1 --------------------------
def mon_neon(T, r, s):
    g = tour(T, 25, 25, r, int(60 + 58 * s), 'gradins', 'neons', 'fleche'); c = 12
    for i, y in enumerate(range(22, int(40 + 50 * s), 18)):                 # couronnes d'écrans en lévitation
        for k in range(300):
            a = k * math.pi / 150; q = 11.8; x, z = round(c + q * math.cos(a)), round(c + q * math.sin(a))
            if k // 12 % 5 == 4: continue
            for j in range(6): g[x, y + j, z] = 'black_concrete' if j in (0, 5) else ['cyan_concrete', 'magenta_concrete', 'pearlescent_froglight[axis=y]', 'purple_concrete', 'light_blue_concrete'][int(k / 25 + j * .7 + i) % 5]
    return g


def mon_canopee(T, r, s):
    """L'Arbre-Monde : tronc noueux, capsules habitées, couronne lumineuse."""
    g = Grid(); g.box(0, 0, 0, 24, 0, 24, 'moss_block'); c = 12; H = int(34 + 40 * s); bois = ['dark_oak_wood[axis=y]', 'spruce_wood[axis=y]', 'mangrove_wood[axis=y]']
    for y in range(1, H + 1):
        t = y / H; q = 2.6 + 6.5 * (1 - t) ** 3 + 1.2 * t
        for x in range(-10, 11):
            for z in range(-10, 11):
                a = math.atan2(z, x); dd = math.hypot(x, z); k = q * (1 + .22 * math.sin(a * 5 + y * .12))
                if k - 1.4 < dd <= k: g[c + x, y, c + z] = 'verdant_froglight[axis=y]' if abs((a * 5 + y * .12) % (2 * math.pi) - 4.7) < .25 and y % 5 else r.choice(bois)
    for i in range(9):
        a = i * 2.4; y = int(H * (.35 + .07 * i)); L = 9 - i * .35
        for k in range(int(L) * 2): g[round(c + math.cos(a) * k / 2), y + k // 5, round(c + math.sin(a) * k / 2)] = 'dark_oak_wood[axis=y]'
        X, Z = round(c + math.cos(a) * L), round(c + math.sin(a) * L); boule(g, X, y + 3, Z, 2.4, lambda x, y, z: 'smooth_quartz' if y in (-2, 2) else 'glowstone' if (x + z) % 4 == 0 and y == 0 else 'light_blue_stained_glass'); boule(g, X, y + 7, Z, 3.3, lambda x, y, z: r.choice(['oak', 'azalea', 'flowering_azalea', 'jungle']) + '_leaves[persistent=true]', 2)
    for i in range(int(8 + 8 * s)):
        a, q = i * 2.4, 2 + 6.4 * math.sqrt(i / 16); R = 4.4 + 1.2 * s
        boule(g, c + math.cos(a) * min(q, 11.8 - R * .75), H + 5 - q * .5 + r.randint(-2, 3), c + math.sin(a) * min(q, 11.8 - R * .75), R, lambda x, y, z: 'shroomlight' if r.random() < .035 else r.choice(['oak', 'azalea', 'flowering_azalea', 'cherry' if i % 3 == 0 else 'jungle']) + '_leaves[persistent=true]', 3.4)
    return g


def mon_cristal(T, r, s):
    """Le Grand Prisme : cristal en lévitation au-dessus d'une couronne d'éclats, ceint d'anneaux."""
    g = Grid(); g.box(0, 0, 0, 24, 0, 24, 'calcite'); g.walls(1, 0, 1, 23, 0, 23, 'amethyst_block'); c = 12; H = int(42 + 32 * s); P = T.cristaux[0]
    for i in range(10): a = i * math.pi / 5; L = r.randint(14, 24); eclat(g, c + math.cos(a) * 7, c + math.sin(a) * 7, math.cos(a) * .12, math.sin(a) * .12, L, 1.9, r.choice(T.cristaux), r, 'sea_lantern', 1)
    g.box(c, 1, c, c, 13, c, 'end_rod[facing=up]')
    for y in range(H):
        t = y / H; q = 8 * (t / .38 if t < .38 else (1 - t) / .62) + .4
        for x in range(-9, 10):
            for z in range(-9, 10):
                dd = max(abs(x), abs(x) * .5 + abs(z) * .866)
                if q - 1.3 < dd <= q: g[c + x, 14 + y, c + z] = 'white_stained_glass' if abs(math.atan2(z, x) * 3 / math.pi % 1 - .0) < .12 else P[max(0, min(len(P) - 1, int(t * len(P) + r.uniform(-.5, .5))))]
        if y % 4 == 0 and q > 3: g.box(c - 1, 14 + y, c - 1, c + 1, 14 + y, c + 1, 'pearlescent_froglight[axis=y]')
    for k, y in enumerate((14 + H * .38, 14 + H * .6)): anneau(g, c, y, c, 11.6, lambda k, t: 'sea_lantern' if int(k * 40) % 5 == 0 else 'smooth_quartz', .3 - .6 * k, .2, 1.4)
    return g


def mon_orbital(T, r, s):
    """L'ascenseur spatial : câble habité, stations annulaires, socle à arcs-boutants."""
    g = Grid(); g.box(0, 0, 0, 24, 0, 24, 'light_gray_concrete'); g.disc(12, 0, 12, 11, 'white_concrete'); g.disc(12, 0, 12, 11, 'sea_lantern', 10); c = 12; H = int(70 + 60 * s)
    for y in range(1, H + 1):
        q = 1.6 + 8.5 * max(0, 1 - y / 26) ** 2.6
        g.disc(c, y, c, q, ('sea_lantern' if y % 8 == 0 else 'smooth_quartz') if q < 3 or y % 6 < 4 else 'light_blue_stained_glass', q - 1)
        for i in range(4):
            a = i * math.pi / 2 + .78; k = 11 * max(0, 1 - y / 40) ** 1.5
            if k > 2: [g.put(round(c + math.cos(a) * k) + u, y, round(c + math.sin(a) * k) + v, 'orange_concrete' if y % 10 == 0 else 'white_concrete') for u in (0, 1) for v in (0, 1)]
    for i, y in enumerate(range(34, H - 4, 26)):
        q = 11.6 - i * 1.4; anneau(g, c, y, c, q, lambda k, t: 'light_blue_stained_glass' if int(k * 60) % 3 and t < .5 else 'white_concrete', e=2.2); anneau(g, c, y + 1, c, q - .5, lambda k, t: 'orange_concrete', e=1.5); anneau(g, c, y - 1, c, q - .5, lambda k, t: 'sea_lantern' if int(k * 40) % 2 else 'smooth_quartz', e=1.5)
        for k in range(8): a = k * math.pi / 4; [g.setdefault((round(c + math.cos(a) * u / 2), y, round(c + math.sin(a) * u / 2)), 'light_gray_concrete') for u in range(int(q * 2))]
    boule(g, c, H + 3, c, 5, lambda x, y, z: 'orange_concrete' if y == 0 else 'light_blue_stained_glass' if y in (1, 2) else 'white_concrete', 3); g.box(c, H + 7, c, c, H + 14, c, 'lightning_rod[facing=up]')
    return g


def mon_solaire(T, r, s):
    """Le Soleil captif : sphère de lumière dans ses anneaux, au sommet d'une pyramide tronquée."""
    g = Grid(); g.box(0, 0, 0, 24, 0, 24, 'smooth_sandstone'); c = 12; n = int(16 + 14 * s)
    for y in range(1, n + 1):
        k = min(8, y * 8 // n); x0, x1 = k, 24 - k
        for f in F.faces(g, x0, x0, x1, x1):
            for u in range(f.n): f.put(u, y, 0, 'gold_block' if u in (0, f.n - 1) else 'waxed_cut_copper' if y % 5 == 0 else 'ochre_froglight[axis=y]' if u % 6 == 3 and y % 5 == 3 else 'blue_concrete' if u % 3 else 'black_concrete')
        if min(8, (y + 1) * 8 // n) != k or y == n: g.box(x0 + 1, y, x0 + 1, x1 - 1, y, x1 - 1, 'smooth_sandstone')
    R = 5 + 2.6 * s; Y = n + R + 7
    for i, j in ((1, 1), (1, -1), (-1, 1), (-1, -1)): 
        for k in range(int(R + 7)): q = 3 + 5.5 * math.sin(k / (R + 7) * math.pi / 2); g[round(c + i * q), n + k, round(c + j * q)] = 'waxed_copper_block' if k % 4 else 'gold_block'
    boule(g, c, Y, c, R, lambda x, y, z: r.choice(['ochre_froglight[axis=y]', 'ochre_froglight[axis=y]', 'shroomlight', 'glowstone', 'yellow_stained_glass']))
    for ax, az in ((.9, 0), (-.5, .8), (0, -.9)): anneau(g, c, Y, c, 11.7, lambda k, t: 'gold_block' if int(k * 48) % 6 else 'waxed_copper_block', ax, az)
    return g


def mon_singulier(T, r, s):
    """Le trou noir : sphère d'ombre et disque de lumière, tenus par quatre griffes."""
    g = Grid(); g.box(0, 0, 0, 24, 0, 24, 'polished_blackstone_bricks'); c = 12
    for q in (11, 8, 5): g.disc(c, 0, c, q, 'pearlescent_froglight[axis=y]', q - .9)
    Y = int(34 + 34 * s); R = 4.6 + 1.6 * s
    for i in range(4):
        a = i * math.pi / 2 + .78
        for y in range(1, Y + 8):
            t = y / (Y + 8); k = 9 + 2.4 * math.sin(math.pi * t) - 3.5 * max(0, t - .72) / .28; q = 1.7 * (1 - t) + .5
            for u in range(-2, 3):
                for v in range(-2, 3):
                    if math.hypot(u, v) <= q: g[round(c + math.cos(a) * k) + u, y, round(c + math.sin(a) * k) + v] = 'sea_lantern' if y % 9 == 0 and not u and not v else r.choice(['polished_blackstone', 'polished_deepslate', 'black_concrete'])
    boule(g, c, Y, c, R, lambda *a: 'black_concrete')
    P = ['white_stained_glass', 'pearlescent_froglight[axis=y]', 'ochre_froglight[axis=y]', 'orange_concrete', 'magenta_concrete', 'purple_stained_glass']
    for i in range(int((11.8 - R) / .5)): q = R + .9 + i * .5; anneau(g, c, Y, c, min(q, 11.9), lambda k, t: P[min(5, i * 6 // int((11.8 - R) / .5))] if (int(k * 30 + i) % 7) else 'black_stained_glass', .45, .25)
    anneau(g, c, Y, c, R + 1.2, lambda k, t: 'white_concrete', 6, .3)
    g.box(c, 1, c, c, Y - round(R) - 3, c, 'end_rod[facing=up]'); return g


# --- les thèmes ------------------------------------------------------------
class Theme:
    saillie = False; vert = .25; V = ['quartz_pillar[axis=y]']; arbre = 'cherry'; cristaux = []; deco = staticmethod(lambda *a: None); peaux = ['rideau', 'bandes', 'resille', 'fentes']
    couronnes = ['fleche', 'halo', 'jardin', 'dome', 'pad']; formes = FORMES; F2 = None
    def __init__(self, **k): self.__dict__.update(k); self.F2 = self.F2 or self.F
    def bati(self, L, w, d, r, h):
        f = r.choice(L); return F.tidy(f(self, w, d, r, h) if f else tour(self, w, d, r, h))


O = None                                                                     # la tour paramétrique
THEMES = [
    Theme(cle='b', nom='Ville Néon', mot='Elle rêve d’écrans et de pluie.', fut=6, haut=74, mon=mon_neon, saillie=True, vert=.08, deco=enseignes, arbre='cherry', couronnes=['fleche', 'halo', 'pad', 'antenne', 'antenne'], peaux=['neons', 'fentes', 'bandes', 'neons', 'damier'],
          F=['black_concrete', 'polished_blackstone', 'polished_deepslate', 'gray_concrete', 'cyan_terracotta'], F2=['deepslate_tiles', 'polished_deepslate', 'gray_concrete', 'tuff_bricks'], G=['blue_stained_glass', 'cyan_stained_glass', 'purple_stained_glass', 'gray_stained_glass'], V=['polished_deepslate', 'iron_bars'],
          L=['pearlescent_froglight[axis=y]', 'ochre_froglight[axis=y]', 'verdant_froglight[axis=y]', 'sea_lantern'], A=['magenta_concrete', 'cyan_concrete', 'pink_concrete', 'light_blue_concrete', 'purple_concrete', 'lime_concrete'], dalle='gray_concrete', sol=['gray_concrete', 'polished_deepslate'],
          rue=('black_concrete', 'gray_concrete', 'magenta_concrete'), lampe=('polished_blackstone_wall', 'pearlescent_froglight[axis=y]'), quai=('polished_deepslate', 'cyan_concrete'), rail=('pearlescent_froglight[axis=y]', 'black_concrete', 'magenta_stained_glass'),
          grand=[O, O, O, O, ancien(F.neon, 1.1)], petit=[O, O, O, ancien(F.modules)], places=[ancien(F.neon, 1.3), O, portail, soucoupe]),
    Theme(cle='c', nom='Ville Canopée', mot='Elle pousse au lieu de se bâtir.', fut=5, haut=66, mon=mon_canopee, saillie=True, vert=.95, deco=lianes, arbre='oak', couronnes=['jardin', 'jardin', 'dome', 'halo'], formes=['gradins', 'rond', 'vrille', 'galbe', 'blocs', 'arche', 'sablier'],
          F=['mud_bricks', 'terracotta', 'white_terracotta', 'calcite', 'smooth_quartz'], F2=['stripped_spruce_log[axis=y]', 'stripped_oak_log[axis=y]', 'birch_planks', 'smooth_quartz'], G=['light_blue_stained_glass', 'green_stained_glass', 'cyan_stained_glass', 'lime_stained_glass'], V=['stripped_oak_log[axis=y]'],
          L=['verdant_froglight[axis=y]', 'glowstone', 'shroomlight'], A=['lime_concrete', 'waxed_oxidized_cut_copper', 'waxed_oxidized_copper', 'warped_planks'], dalle='birch_planks', sol=['smooth_quartz', 'moss_block'],
          rue=('moss_block', 'packed_mud', 'verdant_froglight[axis=y]'), lampe=('mangrove_fence', 'shroomlight'), quai=('birch_planks', 'stripped_birch_log[axis=y]'), rail=('verdant_froglight[axis=y]', 'smooth_quartz', 'lime_stained_glass'),
          grand=[jardin_vertical, jardin_vertical, O, O, ancien(F.corolle), ancien(F.arcology)], petit=[jardin_vertical, O, O, ancien(F.pods), ancien(F.biodome)], places=[jardin_vertical, ancien(F.corolle), ancien(F.biodome), O]),
    Theme(cle='d', nom='Ville Cristal', mot='Elle chante quand le vent se lève.', fut=4, haut=80, mon=mon_cristal, vert=.1, deco=pousses, arbre='cherry', couronnes=['gemme', 'gemme', 'fleche', 'halo'], formes=['biseau', 'hexa', 'vrille', 'hexa', 'gradins', 'galbe'], peaux=['resille', 'rideau', 'damier', 'fentes'],
          F=['purple_terracotta', 'amethyst_block', 'purpur_block', 'pink_concrete', 'white_concrete'], F2=['smooth_basalt', 'diorite', 'calcite', 'smooth_quartz'], G=['purple_stained_glass', 'magenta_stained_glass', 'pink_stained_glass', 'white_stained_glass', 'light_blue_stained_glass'], V=['purpur_pillar[axis=y]', 'quartz_pillar[axis=y]'],
          L=['pearlescent_froglight[axis=y]', 'sea_lantern'], A=['magenta_concrete', 'pink_concrete', 'amethyst_block', 'purple_concrete'], dalle='calcite', sol=['calcite', 'amethyst_block'],
          cristaux=[['purple_concrete', 'amethyst_block', 'purple_stained_glass', 'magenta_stained_glass', 'pink_stained_glass', 'white_stained_glass'], ['blue_concrete', 'blue_stained_glass', 'light_blue_stained_glass', 'white_stained_glass'], ['magenta_concrete', 'magenta_stained_glass', 'pink_stained_glass', 'white_stained_glass']],
          rue=('calcite', 'smooth_basalt', 'pearlescent_froglight[axis=y]'), lampe=('end_rod[facing=up]', 'pearlescent_froglight[axis=y]'), quai=('calcite', 'amethyst_block'), rail=('pearlescent_froglight[axis=y]', 'purpur_block', 'pink_stained_glass'),
          grand=[amas, O, O, O, geode], petit=[amas, O, O, O], places=[amas, geode, amas, O]),
    Theme(cle='e', nom='Ville Orbitale', mot='Elle a déjà les yeux dans le ciel.', fut=3, haut=88, mon=mon_orbital, vert=.12, deco=capsules, couronnes=['pad', 'fleche', 'halo', 'dome', 'antenne'], formes=['rond', 'galbe', 'sablier', 'gradins', 'jumeau', 'hexa'], peaux=['bandes', 'rideau', 'bandes', 'fentes'],
          F=['light_gray_concrete', 'polished_diorite', 'white_concrete', 'smooth_quartz'], F2=['cyan_terracotta', 'andesite', 'light_gray_concrete', 'white_concrete'], G=['light_blue_stained_glass', 'black_stained_glass', 'cyan_stained_glass'], L=['sea_lantern', 'sea_lantern', 'ochre_froglight[axis=y]'],
          A=['orange_concrete', 'red_concrete', 'light_blue_concrete', 'blue_concrete'], dalle='light_gray_concrete', sol=['light_gray_concrete', 'smooth_quartz'], rue=('gray_concrete', 'light_gray_concrete', 'orange_concrete'), lampe=('iron_bars', 'sea_lantern'), quai=('white_concrete', 'orange_concrete'),
          rail=('sea_lantern', 'white_concrete', 'light_blue_stained_glass'), grand=[O, O, O, soucoupe, fusee, ancien(F.spire)], petit=[O, O, soucoupe, ancien(F.pods)], places=[tore, fusee, soucoupe, O]),
    Theme(cle='f', nom='Ville Solaire', mot='Elle boit la lumière.', fut=2, haut=84, mon=mon_solaire, saillie=True, vert=.3, deco=panneaux, arbre='jungle', couronnes=['fleche', 'halo', 'dome', 'jardin'], formes=['gradins', 'biseau', 'arche', 'jumeau', 'gradins', 'vrille'], peaux=['fentes', 'rideau', 'bandes', 'resille'],
          F=['black_concrete', 'brown_concrete', 'waxed_cut_copper', 'waxed_copper_block', 'gold_block'], F2=['cut_sandstone', 'smooth_sandstone', 'smooth_quartz', 'white_concrete'], G=['orange_stained_glass', 'yellow_stained_glass', 'black_stained_glass', 'light_blue_stained_glass'], V=['gold_block', 'waxed_copper_block'],
          L=['ochre_froglight[axis=y]', 'shroomlight', 'glowstone'], A=['gold_block', 'orange_concrete', 'yellow_concrete', 'waxed_oxidized_cut_copper'], dalle='smooth_sandstone', sol=['smooth_sandstone', 'waxed_cut_copper'],
          rue=('smooth_sandstone', 'cut_sandstone', 'ochre_froglight[axis=y]'), lampe=('sandstone_wall', 'ochre_froglight[axis=y]'), quai=('smooth_sandstone', 'gold_block'), rail=('ochre_froglight[axis=y]', 'waxed_cut_copper', 'orange_stained_glass'),
          grand=[O, O, O, pyramide, tournesol], petit=[O, O, O, tournesol], places=[pyramide, tournesol, O, pyramide]),
    Theme(cle='g', nom='Singularité', mot='Plus personne ne sait qui l’a dessinée.', fut=1, haut=100, mon=mon_singulier, vert=0., deco=cubes, couronnes=['gemme', 'antenne', 'halo', 'fleche'], formes=['blocs', 'jumeau', 'biseau', 'sablier', 'arche', 'vrille', 'hexa'], peaux=['circuit', 'neons', 'circuit', 'fentes'],
          F=['black_concrete', 'polished_blackstone', 'obsidian', 'polished_deepslate', 'gray_concrete'], F2=['white_concrete', 'smooth_quartz', 'white_concrete', 'polished_diorite'], G=['black_stained_glass', 'cyan_stained_glass', 'purple_stained_glass', 'white_stained_glass'], V=['polished_blackstone', 'quartz_pillar[axis=y]'],
          L=['pearlescent_froglight[axis=y]', 'sea_lantern', 'verdant_froglight[axis=y]'], A=['cyan_concrete', 'purple_concrete', 'crying_obsidian', 'white_concrete'], dalle='polished_blackstone', sol=['polished_blackstone', 'polished_deepslate'],
          rue=('polished_blackstone_bricks', 'polished_deepslate', 'sea_lantern'), lampe=('end_rod[facing=up]', 'sea_lantern'), quai=('polished_blackstone_bricks', 'crying_obsidian'), rail=('sea_lantern', 'obsidian', 'purple_stained_glass'),
          grand=[O, O, O, monolithe, fractale], petit=[O, O, monolithe, fractale], places=[fractale, portail, monolithe, O]),
]
