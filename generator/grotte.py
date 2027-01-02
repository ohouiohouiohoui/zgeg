"""La grotte : une colline creuse au sud de l'île, pour miner à la main dès les premières minutes.
Entrée boisée, rampe en spirale, grande salle avec son lac, puis un puits vers la chambre basse. Les filons repoussent."""
import math, random

ANGLE, DIST, R = 112, 47, 13                                     # entre les îlots 1 et 3
REPOUSSE = (10, 8, 7, 6, 5)                                      # minutes de jeu entre deux repousses, selon le nombre de joueurs
T0, T1, HAUT, BAS = -62, -292, 63, 46                            # rampe : angles et altitudes du sol, de l'entrée au fond
SALLE, CHAMBRE = (0, 50, 1, 10, 7.5, 9.5), (1, 38.5, 1, 8, 3.6, 6.5)
PUITS = (8, 1)                                                   # échelle vers la chambre basse
# (minerai, blocs, lieu) ; les derniers, en bas, ne repoussent pas
FILONS = [('coal', 8, 'rampe'), ('copper', 7, 'rampe'), ('iron', 6, 'rampe'), ('coal', 7, 'rampe'), ('coal', 8, 'salle'), ('copper', 8, 'salle'), ('iron', 7, 'salle'), ('iron', 7, 'salle'), ('zinc', 6, 'salle'), ('copper', 6, 'salle'),
          ('coal', 6, 'chambre'), ('iron', 6, 'chambre'), ('zinc', 6, 'chambre'), ('redstone', 6, 'chambre'), ('lapis', 5, 'chambre'), ('gold', 5, 'chambre'), ('diamond', 3, 'chambre')]
COFFRES = {'mineur': {'iron_pickaxe': 1, 'torch': 32, 'ladder': 16, 'water_bucket': 1},
           'galerie': {'create:andesite_alloy': 12, 'create:cogwheel': 4, 'create:shaft': 8},
           'tresor': {'create:andesite_casing': 8, 'create:belt_connector': 4, 'create:large_cogwheel': 2, 'create:goggles': 1, 'gold_ingot': 6}}


def centre(): t = math.radians(ANGLE); return round(DIST * math.cos(t)), round(DIST * math.sin(t))
def rive(x, z): w = math.atan2(z, x); return R + .8 * math.sin(3 * w + 2) + .5 * math.sin(5 * w) - math.hypot(x, z)
def bruit(x, y, z, k=1.): return (math.sin(.9 * k * x + .6 * k * y + 1) + math.sin(.8 * k * z - .5 * k * y + 2.1) + math.sin(.55 * k * (x + z) + .7 * k * y)) / 3
def minerai(o, y): z = 'create:' if o == 'zinc' else ''; return z + ('deepslate_' if y < 46 else '') + o + '_ore'


def colline(x, z):
    """Hauteur de la roche au-dessus du sol."""
    d = math.hypot(x + 1, z - 2); h = 12.5 * max(0, 1 - (d / 12) ** 2) ** .7 + 2.4 * bruit(x, 0, z, 1.2) * min(1, max(0, 12 - d) / 3)
    return 0 if rive(x, z) < 1.5 or d > 11.8 else max(0, round(h))


def rampe(x, z):
    """(altitude du sol au demi-bloc, angle) si la colonne est sur la rampe."""
    r = math.hypot(x, z - 1)
    if not 6.2 <= r <= 9.9: return None
    a = math.degrees(math.atan2(z - 1, x)); a = a if a <= T0 else a - 360
    if a < T1: return None
    return round(2 * (HAUT + (BAS - HAUT) * (T0 - a) / (T0 - T1))) / 2, a


def creux():
    """(cases vides → lieu, sols de la rampe, demi-dalles)."""
    vide, force, dalles = {}, set(), {}
    for nom, (a, b, c, rx, ry, rz) in (('salle', SALLE), ('chambre', CHAMBRE)):
        bas = BAS + 1 if nom == 'salle' else 36
        for x in range(-12, 13):
            for y in range(34, 60):
                for z in range(-12, 13):
                    if y >= bas and math.sqrt(((x - a) / rx) ** 2 + ((y - b) / ry) ** 2 + ((z - c) / rz) ** 2) < 1 + .09 * bruit(x, y, z): vide[x, y, z] = nom
    for x in range(-11, 12):
        for z in range(-10, 13):
            q = rampe(x, z)
            if not q: continue
            s, a = q; f = math.floor(s); r = math.hypot(x, z - 1)
            for y in range(f + 1, f + 5 - (abs(r - 8) > 1.3)): vide[x, y, z] = vide.get((x, y, z), 'rampe')
            for y in range(f - 1 if a > -180 else BAS, f + 1): force.add((x, y, z))
            if s > f: dalles[x, f + 1, z] = 1
    for c in force: vide.pop(c, None)
    dalles = {c for c in dalles if c not in force}
    # bouche de la mine : du palier haut de la rampe jusqu'à la plage
    for z in range(-13, -4):
        m = 3.9 - .4 * (z + 6)
        for x in range(-12, 13):
            if abs(x - m) <= 1.6:
                for y in range(64, 68): vide[x, y, z] = 'bouche'
    for y in range(37, BAS + 1): vide[PUITS[0], y, PUITS[1]] = 'puits'
    return vide, dalles


def eau():
    return {(x, y, z) for x in range(-5, 6) for z in range(-4, 7) for y in (44, 45, 46) if ((x + .3) / 4.3) ** 2 + ((z - 1) / 3.7) ** 2 + .06 * bruit(3 * x, 0, 3 * z) < (1, .72, .35)[46 - y]}


def voisins(c): x, y, z = c; return ((x + 1, y, z), (x - 1, y, z), (x, y, z + 1), (x, y, z - 1), (x, y + 1, z), (x, y - 1, z))


def filons(vide, lac, pris):
    rnd = random.Random(7); out = []; lieux = {}
    for c, l in vide.items():
        for k, v in enumerate(voisins(c)):
            if k > 3 or v in vide or v in lac or v in pris: continue                       # parois seulement, à portée de main
            sol = next((n for n in range(1, 6) if (c[0], c[1] - n, c[2]) not in vide), 9)
            if sol <= 4: lieux.setdefault(l, set()).add(v)
    for o, n, l in FILONS:
        cand = sorted(c for c in lieux[l] if all(math.dist(c, q) > 4.5 for _, _, b in out for q in b)); assert cand, (o, l)
        loin = lambda c: min([math.dist(c, q) for _, _, b in out for q in b] + [9])
        graine = max(rnd.sample(cand, min(14, len(cand))), key=loin); bloc = [graine]
        while len(bloc) < n:
            bord = sorted({v for c in bloc for v in voisins(c) if v not in vide and v not in lac and v not in pris and v not in bloc and not any(v in b for _, _, b in out)}, key=lambda v: (-sum(w in vide for w in voisins(v)), math.dist(v, graine), v))
            bloc.append(bord[0] if rnd.random() < .7 else rnd.choice(bord[:5]))
        out.append((o, l, bloc))
    return out


def construire():
    """Tout en coordonnées locales : roche à couler, vide, habillage, décor, filons, points de lumière."""
    rnd = random.Random(3); vide, dalles = creux(); lac = eau(); P = {}; D = {}
    # habillage : la roche change avec la profondeur, par plaques
    for c in vide:
        for k, v in enumerate(voisins(c)):
            if v in vide or v in lac or v in P: continue
            x, y, z = v; b = bruit(x, y, z, 1.3)
            if vide[c] == 'bouche' and y > 63 and colline(x, z) < 2: continue        # dehors, pas de tunnel : juste le portique
            e = y + 2 * b + rnd.uniform(-1, 1)
            if k == 5: q = ['gravel', 'andesite', 'stone', 'coarse_dirt'] if y > 57 else ['stone', 'andesite', 'tuff', 'moss_block' if b > .1 else 'gravel'] if y > 42 else ['deepslate', 'cobbled_deepslate', 'tuff', 'smooth_basalt']
            elif e > 58: q = ['stone', 'stone', 'andesite', 'cobblestone']
            elif e > 51: q = ['stone', 'andesite', 'stone', 'mossy_cobblestone' if b > .2 else 'tuff']
            elif e > 42: q = ['tuff', 'andesite', 'stone', 'dripstone_block' if b > .25 else 'tuff']
            else: q = ['deepslate', 'deepslate', 'cobbled_deepslate', 'calcite' if b > .3 else 'tuff']
            P[v] = q[min(3, int((b + .75) * 2.6 + rnd.random() * .5)) if b > -.75 else 0]
            if P[v] == 'gravel' and (x, y - 1, z) in vide: P[v] = 'andesite'
    for c in lac:
        for v in voisins(c):
            if v not in lac and v not in vide: P[v] = rnd.choice(['clay', 'gravel', 'mossy_cobblestone', 'moss_block']) if v[1] >= 45 else rnd.choice(['tuff', 'clay'])
    px, pz = PUITS; F = filons(vide, lac, {c for c in P if c[1] == 46 and (c[0], 47, c[2]) in vide} | {(px + 1, y, pz) for y in range(36, BAS + 1)} | {(x, y, z) for x in range(-2, 13) for y in (63,) for z in range(-14, -5)})
    for o, _, b in F:
        for c in b: P[c] = minerai(o, c[1])
    pose = lambda b, *cs: D.update({c: b for c in cs})
    libre = lambda c: c in vide and c not in D and c not in dalles
    pose('andesite_slab', *dalles)
    # bouche : deux cadres de bois, une lanterne, des rails
    for z in (-10, -7):
        m = round(3.9 - .4 * (z + 6)); pose('stripped_spruce_log', *((m + s, y, z) for s in (-2, 2) for y in (64, 65, 66))); pose('stripped_spruce_log[axis=x]', *((m + k, 67, z) for k in range(-2, 3))); pose('lantern[hanging=true]', (m, 66, z))
    # deux étais en travers de la rampe, aux points cardinaux
    for dx, dz, ax in ((0, -1, 'z'), (-1, 0, 'x')):
        f = math.floor(rampe(8 * dx, 1 + 8 * dz)[0])
        for r in (6, 10): pose('stripped_spruce_log', *((r * dx, y, 1 + r * dz) for y in range(f + 1, f + 4)))
        pose(f'stripped_spruce_log[axis={ax}]', *((r * dx, f + 4, 1 + r * dz) for r in range(6, 11))); pose('lantern[hanging=true]', (8 * dx, f + 3, 1 + 8 * dz))
    # grande salle : colonnes de calcaire, camp du mineur, voie ferrée, puits
    for x, z, r in ((-4, -4, 1), (3, -6, 0)):
        for y in range(47, 60):
            for a in range(-r, r + 1):
                for b in range(-r, r + 1):
                    c = (x + a, y, z + b)
                    if c in vide and (abs(a) + abs(b) <= (1 if y < 49 or y > 53 else 0)): pose('dripstone_block' if (x + y + z) % 4 else 'calcite', c)
    pose('rail[shape=north_south]', *(c for z in range(-5, 7) for c in [(5, 47, z)] if libre(c)))
    for k, b in {(7, 47, -2): 'crafting_table', (7, 47, -3): 'furnace[facing=west]', (7, 48, -3): 'lantern', (7, 47, -4): 'barrel[facing=west]', (4, 47, -3): 'campfire', (6, 47, -5): 'cobblestone', (6, 48, -5): 'cobblestone_slab'}.items(): assert k in vide, k; pose(b, k)
    pose('ladder[facing=west]', *((px, y, pz) for y in range(37, BAS + 1)))
    for y in range(36, BAS + 1): P[px + 1, y, pz] = 'cobbled_deepslate' if y < 42 else 'tuff'; vide.pop((px + 1, y, pz), None); D.pop((px + 1, y, pz), None)
    for z in (pz - 1, pz + 1): pose('spruce_fence', *(c for c in [(px, 47, z)] if c in vide))
    pose('lantern', *(c for c in [(px, 48, pz - 1)] if c in vide))
    # chambre basse : ossements d'une bête ancienne, lanternes bleues, trésor
    for x in (-4, -2, 0):
        for z, ys in ((-1, (36, 37)), (3, (36, 37)), (0, (38,)), (2, (38,))): pose('bone_block' if len(ys) > 1 else 'bone_block[axis=z]', *((x, y, z) for y in ys if (x, y, z) in vide))
    pose('bone_block[axis=x]', *((x, 38, 1) for x in range(-5, 2) if (x, 38, 1) in vide)); pose('skeleton_skull[rotation=4]', *(c for c in [(3, 36, 1)] if c in vide))
    for c, b in {(-3, 36, -4): 'soul_lantern', (4, 36, 5): 'soul_lantern', (5, 36, -3): 'soul_lantern'}.items():
        if c in vide: pose(b, c)
    coffre = {}
    t = min((c for c, l in vide.items() if l == 'chambre' and libre(c) and (c[0], c[1] - 1, c[2]) not in vide and (c[0], c[1] + 1, c[2]) in vide), key=lambda c: math.dist(c, (-5, 36, 4))); pose('barrel[facing=up]', t); coffre['tresor'] = t; coffre['mineur'] = (7, 47, -4)
    g = next(c for c in sorted((c for c, l in vide.items() if l == 'salle' and c[1] == 47 and c not in D and (c[0], 46, c[2]) not in vide and sum(v in vide for v in voisins(c)) <= 3), key=lambda c: math.dist(c, (-5, 47, -7)))); pose('barrel[facing=up]', g); coffre['galerie'] = g
    # stalactites, racines, mousse
    for (x, y, z), l in sorted(vide.items()):
        c = (x, y, z)
        if not libre(c) or l in ('bouche', 'puits'): continue
        q = rnd.random(); plafond, sol = (x, y + 1, z) not in vide, (x, y - 1, z) not in vide and (x, y - 1, z) not in lac
        if plafond and y > 62 and q < .18: pose('hanging_roots', c)
        elif plafond and l == 'salle' and q < .17:
            n = rnd.randint(1, 3); L = [(x, y - i, z) for i in range(n)]
            if all(map(libre, L)) and libre((x, y - n - 2, z)):
                for i, k in enumerate(L): pose('pointed_dripstone[vertical_direction=down,thickness=%s]' % ('tip' if i == n - 1 else 'frustum' if i == n - 2 else 'base'), k)
        elif sol and P.get((x, y - 1, z)) == 'moss_block' and q < .4: pose('moss_carpet' if q < .25 else 'fern', c)
        elif sol and l == 'salle' and y == 47 and q > .96: pose('pointed_dripstone[vertical_direction=up,thickness=tip]', c)
    source = (0, 56, 1); assert source[1] - 1 and (0, 55, 1) in vide; haut = next(y for y in range(50, 62) if (0, y, 1) not in vide); source = (0, haut, 1)
    for y in range(47, haut): D.pop((0, y, 1), None)
    lum = []
    for c, l in sorted(vide.items()):
        if libre(c) and c[0:3:2] != (0, 1) and all(math.dist(c, q) > 4.2 for q in lum) and l != 'bouche': lum.append(c)
    return vide, lac, P, D, F, coffre, source, lum


def fossile(D):
    """Les os de la chambre basse (sans le crâne) : ils repoussent comme un filon. Du centre vers les bords."""
    return sorted((math.dist(c, (-2, 38, 1)), c, b) for c, b in D.items() if b.startswith('bone_block'))


def verifier():
    vide, lac, P, D, F, coffre, source, lum = construire()
    for n, c in coffre.items(): assert c in vide and (c[0], c[1] - 1, c[2]) not in vide, ('coffre mal posé', n)
    for o, _, b in F:
        for c in b: assert P[c] == minerai(o, c[1]) and c not in vide, ('filon écrasé', o, c)
    for c in [*vide, *lac]:
        if c[1] < 63:
            for x, y, z in voisins(c): assert y >= 33 and (math.hypot(x, z) <= 15.5 if y <= 58 else rive(x, z) >= 0), ('la mer entrerait', c)
    bouche = [c for c in vide if vide[c] == 'bouche' and c[1] == 64]; vus, file = {bouche[0]}, [bouche[0]]
    plein = lambda c: c not in vide or D.get(c, '').split('[')[0] in ('stripped_spruce_log', 'dripstone_block', 'calcite', 'barrel', 'bone_block', 'cobblestone', 'furnace', 'crafting_table', 'spruce_fence')
    while file:                                                  # on descend et on remonte à pied, sauf par l'échelle
        x, y, z = file.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            for h in (1, 0, -1):
                c = (x + a, y + h, z + b)
                if c in vus or plein(c) or plein((c[0], c[1] + 1, c[2])) or not plein((c[0], c[1] - 1, c[2])) or (h == 1 and plein((x, y + 2, z))): continue
                vus.add(c); file.append(c)
    assert any(math.dist(c, (px := PUITS[0], 47, PUITS[1])) <= 1.5 for c in vus), 'puits hors d’atteinte'
    for n in ('mineur', 'galerie'): assert any(math.dist(c, coffre[n]) <= 2 for c in vus), ('coffre hors d’atteinte', n)
    assert 15 <= len(fossile(D)) <= 30, len(fossile(D))
    return vide, P, F


def grotte(p):
    from .pack import G, J, RAYON, player_dist, terrain, sign
    from .mine import rows
    verifier(); vide, lac, P, D, F, coffre, source, lum = construire(); cx, cz = centre(); free = 'replace #archipel:remplacable'; roche = 'replace #archipel:roche'
    ux, uz = math.cos(math.radians(ANGLE)), math.sin(math.radians(ANGLE))
    def bandes(cases, filtre):
        """{case: bloc} → fill par bandes selon x, du bas vers le haut."""
        out = []; d = dict(cases)
        for y, z, x in sorted((c[1], c[2], c[0]) for c in d):
            if (x - 1, y, z) in d and d[x - 1, y, z] == d[x, y, z]: continue
            e = x
            while d.get((e + 1, y, z)) == d[x, y, z]: e += 1
            out.append(f'fill {cx+x} {y} {cz+z} {cx+e} {y} {cz+z} {d[x, y, z]} {filtre}')
        return out
    area = [(x, z) for x in range((cx - 19) >> 4, ((cx + 19) >> 4) + 1) for z in range((cz - 19) >> 4, ((cz + 19) >> 4) + 1)]
    out = [f'forceload add {x*16} {z*16}' for x, z in area] + [f'execute unless loaded {x*16+8} {G} {z*16+8} run return 0' for x, z in area] + ['scoreboard players set #grotte arc 1', 'gamerule commandModificationBlockLimit 4000000'] + terrain(rive, R + 5, cx, cz)
    out += rows(cx, cz, 16, 33, 58, 'stone', '#archipel:roche') + bandes({(x, y, z): 'stone' for x in range(-15, 16) for z in range(-15, 16) if rive(x, z) >= 0 for y in range(59, 62)}, roche)
    # la colline : herbe sur les replats, roche sur les pentes
    H = {(x, z): colline(x, z) for x in range(-14, 15) for z in range(-14, 15)}; rnd = random.Random(5); col = {}
    for (x, z), h in H.items():
        for y in range(G, G + h + 1):
            if not h: continue
            pente = max(h - H.get((x + a, z + b), 0) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            roc = bruit(x, 3, z, 2.1) > .38
            col[x, y, z] = (('mossy_cobblestone' if (x + z) % 3 else 'andesite') if roc else 'grass_block' if pente < 2 else 'moss_block' if pente == 2 else 'stone') if y == G + h else 'dirt' if y == G + h - 1 and pente < 2 else ('stone', 'andesite', 'stone', 'cobblestone')[int((bruit(x, y, z, 1.4) + 1) * 1.99)]
    out += bandes({c: b for c, b in col.items() if c[1] == G}, roche) + bandes({c: b for c, b in col.items() if c[1] > G}, free)
    out += bandes({c: 'air' for c in vide}, roche) + bandes(P, roche) + bandes({c: 'water' for c in lac}, roche) + [f'fill {cx+source[0]} {source[1]} {cz+source[2]} {cx+source[0]} {source[1]} {cz+source[2]} water {roche}']
    # le chemin de la plage à l'entrée
    out += [f'fill {cx+x} {G} {cz+z} {cx+x} {G} {cz+z} {rnd.choice(["gravel", "coarse_dirt", "andesite", "gravel"])} {roche}' for z in range(-14, -5) for x in range(-2, 13) if abs(x - (3.9 - .4 * (z + 6))) < 1.9 and rive(x, z) > 0]
    for c, n in ((c, n) for n, c in coffre.items()): D[c] += '{LootTable:"archipel:grotte/%s",CustomName:\'%s\'}' % (n, J({'mineur': 'Coffre du mineur', 'galerie': 'Cache', 'tresor': 'Trésor'}[n]))
    pend = lambda b: 'hanging' in b or 'direction=down' in b                     # ce qui pend se pose après son support, de haut en bas
    out += bandes({c: b for c, b in D.items() if not pend(b)}, free) + bandes({c: b for c, b in D.items() if pend(b)}, free)[::-1] + [f'fill {cx+x} {y} {cz+z} {cx+x} {y} {cz+z} light[level=7] {free}' for x, y, z in lum]
    tapis = [(x, z) for (x, z), h in H.items() if h > 1 and col.get((x, G + h, z)) in ('grass_block', 'moss_block')]; out += [f'fill {cx+x} {G+H[x, z]+1} {cz+z} {cx+x} {G+H[x, z]+1} {cz+z} {rnd.choice(["short_grass"] * 5 + ["fern"] * 4 + ["oxeye_daisy", "azure_bluet", "sweet_berry_bush[age=3]"])} {free}' for x, z in tapis if rnd.random() < .38]
    out += [f'place feature minecraft:spruce {cx+x} {G+H[x, z]+1} {cz+z}' for x, z in ((-5, 6), (4, 7), (-8, 0), (-1, 2))] + [f'summon minecart {cx+5}.5 47.1 {cz+2}.5']
    pont = sorted({(round(ux * t / 2 - uz * k / 2), round(uz * t / 2 + ux * k / 2)) for t in range(2 * (RAYON - 3), 2 * (DIST - R + 2)) for k in range(-3, 4)})
    out += [f'fill {x} {G} {z} {x} {G} {z} spruce_planks {free}' for x, z in pont if player_dist(x, z) < .5 and rive(x - cx, z - cz) < .5]
    for t in (RAYON + 1, DIST - R):
        for k in (-2.6, 2.6): x, z = round(ux * t - uz * k), round(uz * t + ux * k); out += [f'fill {x} {G-3} {z} {x} {G} {z} spruce_log {free}', f'setblock {x} {G+1} {z} spruce_fence keep', f'setblock {x} {G+2} {z} lantern keep']
    out += [sign(cx + 8, G + 1, cz - 10, 9, ['La grotte', 'Prends ta pioche !', 'Les filons', 'repoussent']) + ' keep']
    p.fn('grotte/ile', out + ['gamerule commandModificationBlockLimit 32768', 'schedule function archipel:init/nettoyer 3s', f'playsound minecraft:entity.generic.explode master @a {cx} {G} {cz} 4 0.6',
        'tellraw @a ' + J(['', {'text': 'Une grotte ', 'color': 'gold'}, {'text': 's’ouvre au sud, au bout du pont. Prends ta pioche : charbon, cuivre, fer et zinc t’attendent, et trois coffres sont cachés.', 'color': 'gray'}])])
    # repousse : un filon attend que le mineur s'éloigne, et ne remplace que du vide
    V = [(o, b) for o, _, b in F if o != 'diamond']
    for n, (o, b) in enumerate(V): p.fn(f'grotte/filon{n}', [f'execute store success score #v arc run fill {cx+x} {y} {cz+z} {cx+x} {y} {cz+z} {minerai(o, y)} replace air\nscoreboard players operation #gr arc += #v arc' for x, y, z in b])
    os = fossile(D); p.fn('grotte/fossile', [f'execute store success score #v arc run fill {cx+x} {y} {cz+z} {cx+x} {y} {cz+z} {b} replace air\nscoreboard players operation #gr arc += #v arc' for _, (x, y, z), b in os]); fx, fy, fz = os[0][1]
    p.fn('grotte/minute', ['execute unless entity @a run return 0', 'execute unless score #grotte arc matches 1 run return 0', 'scoreboard players add #grm arc 1', *[f'execute if score #nj arc matches {n}{".." if n == len(REPOUSSE) else ""} if score #grm arc matches ..{m-1} run return 0' for n, m in enumerate(REPOUSSE, 1)], 'execute if score #nj arc matches ..0 run return 0', f'execute unless loaded {cx} {G} {cz} run return 0', 'scoreboard players set #grm arc 0', 'scoreboard players set #gr arc 0',
        *[f'execute positioned {cx+b[0][0]} {b[0][1]} {cz+b[0][2]} unless entity @a[distance=..6] run function archipel:grotte/filon{n}' for n, (_, b) in enumerate(V)], f'execute positioned {cx+fx} {fy} {cz+fz} unless entity @a[distance=..8] run function archipel:grotte/fossile', 'execute if score #gr arc matches 12.. run title @a actionbar {"text":"Les filons et le fossile de la grotte ont repoussé","color":"gold"}'])
    for n, c in COFFRES.items():
        p.js(f'archipel/loot_table/grotte/{n}', {'type': 'minecraft:chest', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': i if ':' in i else 'minecraft:' + i, 'functions': [{'function': 'minecraft:set_count', 'count': k}]}]} for i, k in c.items()]})
    return area
