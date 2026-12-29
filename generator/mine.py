"""La mine tycoon : une carrière en gradins sur son île. Géométrie ici, logique (dalles, foreuses, silos, fonderie) dans generator/mod/Mine.java."""
import math, random
from . import content as K

ANGLE, DIST, R = 28, 45, 17                                      # île de la mine : angle, distance, rayon
SOLS, RAYONS = (59, 55, 51, 47), (9, 7, 5, 3)                    # sol et rayon de chaque étage
DIRS = ((1, 0), (0, 1), (0, -1))                                 # trois foreuses par étage ; l'échelle est à l'ouest
PAROI = [['stone', 'stone', 'andesite', 'cobblestone', 'tuff'], ['deepslate', 'deepslate', 'cobbled_deepslate', 'tuff', 'polished_deepslate'], ['netherrack', 'netherrack', 'blackstone', 'basalt', 'magma_block'], ['end_stone', 'end_stone', 'end_stone_bricks', 'purpur_block', 'obsidian']]
SOL = ['stone_bricks', 'deepslate_tiles', 'polished_blackstone_bricks', 'end_stone_bricks']
LUMIERE = ['ochre_froglight', 'ochre_froglight', 'shroomlight', 'pearlescent_froglight']


def centre(): t = math.radians(ANGLE); return round(DIST * math.cos(t)), round(DIST * math.sin(t))
def station(k, r): cx, cz = centre(); t = math.radians(ANGLE + 180 + 24 * (k + 1)); return cx + round(r * math.cos(t)), cz + round(r * math.sin(t))


PHARE = (-46, 0, 10); H_ETAGE = 4                                # centre et rayon de l'îlot du phare, hauteur d'un étage


def config():
    """mine.txt : ce que lit Mine.java."""
    cx, cz = centre(); out = [f'C {cx} {cz}', 'P ' + ';'.join(map(str, (K.MINE_HAUSSE, K.MINE_PALIER, K.MINE_MAX, *K.RESERVE, K.FILON, *K.PHARE_SUITE, K.PHARE_BONUS, K.PHARE_MAX))), f'Q {PHARE[0]} {PHARE[1]}'] + [f'H {a};{o};' + ','.join(f'{i}:{n}' for i, n in c.items()) for a, o, c in K.PHARE]
    for i, (nom, brut, fin, minerai, base, prix) in enumerate(K.FOREUSES):
        e, k = divmod(i, 3); dx, dz = DIRS[k]; m = RAYONS[e] - 1
        out.append('F ' + ';'.join(map(str, (nom, brut, fin, minerai, int(base * 1000), prix, e + 1, *station(i, 12), *station(i, 14.4), cx + dx * m, SOLS[e], cz + dz * m, dx, dz))))
    for t, k, L in (('E', 13, K.ETAGES), ('O', 12, K.FONDERIE)): out += [f'{t} ' + ';'.join(map(str, (nom, age, ','.join(f'{i}:{n}' for i, n in cout.items()), *station(k, 12), *station(k, 14.4)))) for nom, age, cout in L]
    return '\n'.join(out) + '\n'


def rows(cx, cz, r, y0, y1, bloc, filtre):
    out = []
    for z in range(-int(r), int(r) + 1):
        w = int(math.sqrt(r * r - z * z)); out.append(f'fill {cx-w} {y0} {cz+z} {cx+w} {y1} {cz+z} {bloc} replace {filtre}')
    return out


def mine(p):
    from .pack import G, J, RAYON, player_dist, terrain, MINE, sign
    cx, cz = centre(); rnd = random.Random(19); ux, uz = math.cos(math.radians(ANGLE)), math.sin(math.radians(ANGLE)); free = 'replace #archipel:remplacable'
    dist = lambda x, z: R + .9 * math.sin(3 * math.atan2(z, x)) + .7 * math.sin(5 * math.atan2(z, x) + 1) - math.hypot(x, z)
    ores = sorted({f[3] for f in K.FOREUSES}); m = lambda i: i if ':' in i else 'minecraft:' + i
    p.js('archipel/tags/block/roche', {'values': sorted({m(b) for b in [*sum(PAROI, []), *SOL, *LUMIERE, *ores, 'dirt', 'sand', 'gravel', 'granite', 'diorite', 'clay', 'sandstone', 'calcite', 'coarse_dirt', 'grass_block', 'polished_andesite', 'smooth_stone']} | {'#archipel:remplacable'})})
    area = [(x, z) for x in range((cx - R - 6) >> 4, ((cx + R + 6) >> 4) + 1) for z in range((cz - R - 6) >> 4, ((cz + R + 6) >> 4) + 1)]
    out = [f'forceload add {x*16} {z*16}' for x, z in area] + [f'execute unless loaded {x*16+8} {G} {z*16+8} run return 0' for x, z in area] + ['gamerule commandModificationBlockLimit 4000000'] + terrain(dist, R + 5, cx, cz)
    for e, (lo, hi) in enumerate(((59, 62), (55, 58), (51, 54), (43, 50))): out += rows(cx, cz, 11, lo, hi, PAROI[e][0], '#archipel:roche')
    # parois : chaque étage a sa roche, ses veines et ses lumières
    for e in range(4):
        r, f = RAYONS[e], SOLS[e]
        for x in range(-r - 2, r + 3):
            for z in range(-r - 2, r + 3):
                if not r < math.hypot(x, z) < r + 1.8: continue
                for y in range(f + 1, f + (4 if e == 0 else 3) + 0):
                    b = LUMIERE[e] if y == f + 3 and abs(abs(x) - abs(z)) < 1 and e < 1 or y == f + 2 and abs(x) == abs(z) and e else rnd.choice([K.FOREUSES[3 * e + k][3] for k in range(3)]) if rnd.random() < .07 else rnd.choice(PAROI[e])
                    out.append(f'fill {cx+x} {y} {cz+z} {cx+x} {y} {cz+z} {b} replace #archipel:roche')
        out += rows(cx, cz, r + .3, f, f, SOL[e], '#archipel:roche')
    # quai de ronde autour du trou
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            q = math.hypot(x, z)
            if 9.4 < q < 13.6 + rnd.uniform(-.5, .5): out.append(f'fill {cx+x} {G} {cz+z} {cx+x} {G} {cz+z} ' + ('smooth_stone' if q < 10.5 else rnd.choice(['polished_andesite', 'andesite', 'stone_bricks', 'gravel' if q > 12.5 else 'polished_andesite'])) + ' replace #archipel:roche')
    def creuser(e):
        r, f = RAYONS[e], SOLS[e]; haut = G if e == 0 else SOLS[e - 1]
        return rows(cx, cz, r + .3, f + 1, haut, 'air', '#archipel:roche') + [f'fill {cx-r} {f+1} {cz} {cx-r} {haut} {cz} ladder[facing=east] replace air']
    out += creuser(0)
    pont = sorted({(round(ux * t / 2 - uz * k / 2), round(uz * t / 2 + ux * k / 2)) for t in range(2 * (RAYON - 3), 2 * (DIST - R + 2)) for k in range(-3, 4)})
    out += [f'fill {x} {G} {z} {x} {G} {z} spruce_planks {free}' for x, z in pont if player_dist(x, z) < .5 and dist(x - cx, z - cz) < .5]
    for t in (RAYON + 1, DIST - R):
        for k in (-2.6, 2.6): x, z = round(ux * t - uz * k), round(uz * t + ux * k); out += [f'fill {x} {G-3} {z} {x} {G} {z} spruce_log {free}', f'setblock {x} {G+1} {z} spruce_fence keep', f'setblock {x} {G+2} {z} lantern keep']
    # chevalement : deux chevalets et une poutre au-dessus du trou
    for z in (-10, 10):
        for s in (-1, 1): out += [f'fill {cx+2*s} {G+1} {cz+z} {cx+2*s} {G+4} {cz+z} stripped_spruce_log {free}', f'fill {cx+s} {G+5} {cz+z} {cx+s} {G+7} {cz+z} stripped_spruce_log {free}']
        out += [f'fill {cx-1} {G+4} {cz+z} {cx+1} {G+4} {cz+z} spruce_fence {free}', f'fill {cx} {G+7} {cz+z} {cx} {G+7} {cz+z} spruce_planks {free}']
    out += [f'fill {cx} {G+8} {cz-11} {cx} {G+8} {cz+11} stripped_spruce_log[axis=z] {free}', f'fill {cx} {G+3} {cz} {cx} {G+7} {cz} chain {free}', f'setblock {cx} {G+2} {cz} lantern[hanging=true] keep']
    x, z = round(cx - ux * 15), round(cz - uz * 15); vx, vz = round(uz * 3), round(-ux * 3)
    out += [sign(x + vx, G + 1, z + vz, round(((math.degrees(math.atan2(-uz, -ux)) - 90) % 360) / 22.5) % 16, ['La mine', 'Marche sur', 'une dalle jaune', 'pour acheter']) + ' keep',
            # l'ancien tonneau de la mine ne reçoit plus que les colis
            f'execute if block {MINE[0]-1} {MINE[1]} {MINE[2]} oak_sign run data merge block {MINE[0]-1} {MINE[1]} {MINE[2]} ' + sign(0, 0, 0, 0, ['Colis', 'de la ville']).split(']', 1)[1], f'execute if block {MINE[0]} {MINE[1]} {MINE[2]} barrel run data modify block {MINE[0]} {MINE[1]} {MINE[2]} CustomName set value \'"Colis de la ville"\'']
    p.fn('mine/ile', out + ['gamerule commandModificationBlockLimit 32768', 'schedule function archipel:init/nettoyer 3s', 'archipel mine', 'scoreboard players set #mine arc 1', f'playsound minecraft:entity.generic.explode master @a {cx} {G} {cz} 4 0.6',
        'tellraw @a ' + J(['', {'text': 'Une mine ', 'color': 'gold'}, {'text': 'a surgi à l’est, au bout du pont. Marche sur la dalle jaune pour acheter ta première foreuse.', 'color': 'gray'}])])
    for e in (1, 2, 3): p.fn(f'mine/etage{e+1}', ['gamerule commandModificationBlockLimit 4000000'] + creuser(e) + ['gamerule commandModificationBlockLimit 32768', f'particle minecraft:explosion_emitter {cx} {SOLS[e]+3} {cz} 3 1 3 0 8 force @a', f'playsound minecraft:entity.generic.explode master @a {cx} {G} {cz} 4 0.6', 'schedule function archipel:init/nettoyer 3s'])
    # Renaissance : les étages 2 à 4 se rebouchent, sans toucher aux blocs des joueurs ; personne ne reste enterré
    bas = [f'execute as @a[x={cx-9},y=30,z={cz-9},dx=18,dy={SOLS[0]-30},dz=18] run tp @s {cx-8} {G+1} {cz-9}', 'gamerule commandModificationBlockLimit 4000000']
    for e in (3, 2, 1):
        bas.append(f'fill {cx-RAYONS[e]} {SOLS[e]+1} {cz} {cx-RAYONS[e]} {SOLS[e-1]} {cz} air replace ladder'); bas += rows(cx, cz, RAYONS[e] + .3, SOLS[e] + 1, SOLS[e-1] - 1, PAROI[e][0], 'air') + rows(cx, cz, RAYONS[e] + .3, SOLS[e-1], SOLS[e-1], SOL[e-1], 'air')
    p.fn('mine/combler', bas + ['gamerule commandModificationBlockLimit 32768'])
    p.raw('mine.txt', config())


# --- phare -------------------------------------------------------------------
TOUR = [['cobbled_deepslate', 'deepslate_bricks'], ['deepslate_bricks', 'polished_deepslate', 'tuff_bricks'], ['tuff_bricks', 'polished_tuff', 'stone_bricks'], ['stone_bricks', 'stone', 'andesite'], ['andesite', 'polished_andesite', 'stone_bricks'],
        ['polished_andesite', 'light_gray_concrete', 'smooth_stone'], ['light_gray_concrete', 'smooth_stone', 'diorite'], ['diorite', 'polished_diorite', 'light_gray_concrete'], ['polished_diorite', 'calcite', 'white_concrete'], ['calcite', 'white_concrete', 'white_concrete']]
RT = [5, 5, 5, 4, 4, 4, 4, 3, 3, 3]


def phare(p):
    from .pack import G, J, RAYON, player_dist, terrain, sign
    cx, cz, r0 = PHARE; rnd = random.Random(12); free = 'replace #archipel:remplacable'
    dist = lambda x, z: r0 + .8 * math.sin(3 * math.atan2(z, x) + 1) + .6 * math.sin(5 * math.atan2(z, x)) - math.hypot(x, z)
    area = [(x, z) for x in range((cx - r0 - 6) >> 4, ((cx + r0 + 6) >> 4) + 1) for z in range((cz - r0 - 6) >> 4, ((cz + r0 + 6) >> 4) + 1)]
    out = [f'forceload add {x*16} {z*16}' for x, z in area] + [f'execute unless loaded {x*16+8} {G} {z*16+8} run return 0' for x, z in area] + terrain(dist, r0 + 5, cx, cz)
    disque = lambda r, f=lambda q: True: [(x, z) for x in range(-r - 1, r + 2) for z in range(-r - 1, r + 2) if math.hypot(x, z) < r + .5 and f(math.hypot(x, z))]
    out += [f'fill {cx+x} {G} {cz+z} {cx+x} {G} {cz+z} {rnd.choice(["cobbled_deepslate", "deepslate_bricks", "cobblestone", "andesite"])} replace #archipel:roche' for x, z in disque(6)]
    out += [f'fill {x} {G} {z} {x} {G} {z} spruce_planks {free}' for x in range(cx + r0 - 2, -RAYON + 4) for z in range(-1, 2) if player_dist(x, z) < .5 and dist(x - cx, z - cz) < .5]
    for x in (-RAYON - 1, cx + r0 + 1):
        for z in (-2, 2): out += [f'fill {x} {G-3} {z} {x} {G} {z} spruce_log {free}', f'setblock {x} {G+1} {z} spruce_fence keep', f'setblock {x} {G+2} {z} lantern keep']
    out += [sign(cx + 8, G + 1, -3, 12, ['Le phare', 'Chaque étage :', f'+{K.PHARE_BONUS} % de ventes', 'pour toujours']) + ' keep', 'scoreboard players set #phare arc 1', 'archipel mine phare', 'schedule function archipel:init/nettoyer 3s', f'playsound minecraft:block.bell.use master @a {cx} {G} {cz} 6 0.6',
        'tellraw @a ' + J(['', {'text': 'La ville veut un phare. ', 'color': 'gold'}, {'text': 'Paie ses étages à l’ouest, en couronnes et en minerai : +%d %% de ventes chacun, pour toujours.' % K.PHARE_BONUS, 'color': 'gray'}])]
    p.fn('phare/ile', out)
    pose = lambda x, y, z, b: f'fill {cx+x} {y} {cz+z} {cx+x} {y} {cz+z} {b} {free}'
    for n in range(12):
        y = G + 1 + H_ETAGE * n; out = []
        if n < 10:
            r = RT[n]; mur = disque(r, lambda q: q >= r - .5)
            for h in range(H_ETAGE):
                for x, z in mur:
                    axe = x == 0 or z == 0
                    if n == 0 and h < 2 and x > 0 and z == 0: continue                                     # la porte, côté pont
                    out.append(pose(x, y + h, z, 'light_blue_stained_glass' if axe and h in (1, 2) and n else rnd.choice(TOUR[n])))
            if n % 3 == 2 or RT[min(9, n + 1)] < r: out += [pose(x, y + 3, z, ('stone_brick_slab' if n < 5 else 'smooth_stone_slab') + '[type=top]') for x, z in disque(r + 1, lambda q: q >= r + .5)]
            out.append(pose(-1, y + 2, 0, 'wall_torch[facing=west]'))
        elif n == 10:
            out += [pose(x, y - 1, z, 'smooth_stone') for x, z in disque(4) if (x, z) not in ((0, 0), (1, 0))] + [pose(x, y, z, 'iron_bars') for x, z in disque(4, lambda q: q >= 3.5)]
            out += [pose(x, y + h, z, 'glass') for h in range(H_ETAGE) for x, z in disque(2, lambda q: q >= 1.5) if not (h < 2 and x == 2 and z == 0)]
        else:
            out += [pose(x, y, z, 'waxed_cut_copper') for x, z in disque(3)] + [pose(x, y + 1, z, 'waxed_cut_copper') for x, z in disque(2)] + [pose(x, y + 2, z, 'waxed_cut_copper') for x, z in disque(1)] + [pose(0, y + h, 0, 'lightning_rod') for h in (3, 4)]
        if n < 11: out = [f'fill {cx} {y} {cz} {cx} {y+3} {cz} ' + ('stripped_spruce_log' if n < 10 else 'sea_lantern') + f' {free}'] + ([f'fill {cx+1} {y} {cz} {cx+1} {y+3} {cz} ladder[facing=east] {free}'] if n < 10 else []) + out
        p.fn(f'phare/t{n+1}', list(dict.fromkeys(out)) + ['schedule function archipel:init/nettoyer 3s', f'particle minecraft:poof {cx} {y+2} {cz} 4 2 4 0.05 120 force @a', f'playsound minecraft:ui.toast.challenge_complete master @a {cx} {y} {cz} 6 1'])


# --- équilibrage -------------------------------------------------------------
def cout(i, n): return int(K.FOREUSES[i][5] * K.MINE_HAUSSE ** n)
def cadence(i, n, fond, etage): return K.FOREUSES[i][4] * n * 2 ** (n // K.MINE_PALIER) * 1.25 ** (etage - 1) * (1 + fond)      # comme Mine.java


def chantier(n):
    """(âge, couronnes, minerais) du chantier n du phare ; après le dernier étage, le dernier prix grimpe."""
    if n < len(K.PHARE): return K.PHARE[n]
    a, o, c = K.PHARE[-1]; k = n + 1 - len(K.PHARE); return a, int(o * K.PHARE_SUITE[0] ** k), {i: int(x * K.PHARE_SUITE[1] ** k) for i, x in c.items()}


def verifier():
    """Une partie entière simulée : la mine reste utile sans noyer le joueur, la caisse a toujours un emploi."""
    from . import equilibre as E
    assert cout(0, 0) <= K.REWARDS[0] // 2, 'première foreuse trop chère'
    vendus = {m for f in K.FOREUSES for m in f[1:3]}; assert not vendus & set(K.PRICES), 'minerai revendable'
    ages = {o[0]: o[3] for r in K.MARCHE for o in r[3]}; porte = [1] + [e[1] for e in K.ETAGES]
    for i, f in enumerate(K.FOREUSES): assert porte[i // 3] >= ages[f[2]] - 1, ('mine en avance sur le marché', f[0])
    for r in (1, .5):
        R, mem, _ = E.partie(rythme=r); B = E.besoins(); reste = [(x - y) / b for x, y, b in zip(mem['stock'], mem['depense'], B)]
        assert mem['et'] == 4 and mem['fo'] == 3 and mem['phare'] >= 10, ('mine ou phare inachevé', r, mem['et'], mem['fo'], mem['phare'])
        assert reste[2] < 30 and reste[5] < 12 and reste[7] < 10, ('mine trop généreuse', r, reste)
        assert R[-1]['caisse'] < 3 * K.PHARE[-1][1], ('couronnes sans emploi', r, R[-1]['caisse'])
        assert max(mem['niv']) < K.MINE_MAX, 'mine finie avant la ville'
        assert all(x['impots'] < x['ventes'] for x in R), ('impôts plus forts que les ventes', r)
    # des centaines de joueurs différents, pas seulement le joueur moyen
    S = E.serie(300, 11); med = lambda v: sorted(v)[len(v) // 2]; part = lambda f: sum(map(f, S)) / len(S)
    assert part(lambda x: x['impots'] > 1) <= .06, 'impôts plus forts que la cuisine'
    assert part(lambda x: x['caisse'] > 2) <= .08, 'couronnes sans emploi'
    assert part(lambda x: x['et'] == 4 and x['fo'] == 3 and x['phare'] >= 10) >= .97, 'mine ou phare hors d’atteinte'
    for nom in [e[0] for e in K.ETAGES + K.FONDERIE]: w = med([w for x in S for n, w in x['attente'] if n == nom]); assert 10 <= w <= 90, ('attente mal réglée', nom, w)
    for a in range(1, 8): assert med([x['gains'][a] / x['gains'][a - 1] for x in S]) >= 1.5, ('âge qui ne rapporte pas plus', a + 1)
    h = [med([x['h'] for x in S if x['kw']['achats'] == s]) for s in ('moins cher', 'commerce', 'impôts', 'mine', 'îlots')]; assert max(h) < 1.6 * min(h), ('une stratégie écrase les autres', h)
