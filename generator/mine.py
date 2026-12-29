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


def config():
    """mine.txt : ce que lit Mine.java."""
    cx, cz = centre(); out = [f'C {cx} {cz}']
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
    p.raw('mine.txt', config())


# --- équilibrage -------------------------------------------------------------
def cout(i, n): return int(K.FOREUSES[i][5] * K.MINE_HAUSSE ** n)
def cadence(i, n, fond, etage): return K.FOREUSES[i][4] * n * 2 ** (n // 10) * 1.25 ** (etage - 1) * (1 + fond)      # comme Mine.java


def simuler(part=.2):
    """Par âge : une part des gains (ventes grossies par commerce, paliers et combo, estimation prudente) va à la mine : d'abord chaque foreuse neuve, puis la moins chère. Rend [(âge, étage, fonderie, niveaux, minerai par minute, minutes de production pour payer étage et fonderie)]."""
    gains = [sum(K.REWARDS[5 * a:5 * a + 5]) + (1, 1.3, 1.7, 2.2, 3, 4, 5, 6)[a] * sum(K.PRICES[i[1][0]] * i[2] for q in K.QUESTS[5 * a:5 * a + 5] for i in q[3]) for a in range(8)]
    niv = [0] * 12; et = 1; fo = 0; bourse = 0; out = []
    for a, g in enumerate(gains, 1):
        bourse += g * part; attente = []; e0, f0 = et, fo
        while et < 4 and K.ETAGES[et - 1][1] <= a: et += 1
        while fo < 3 and K.FONDERIE[fo][1] <= a: fo += 1
        while True:
            c, i = min((cout(i, niv[i]), i) for i in range(3 * et) if niv[i] < K.MINE_MAX); neuves = [i for i in range(3 * et) if not niv[i]]
            if neuves: i = neuves[0]; c = cout(i, 0)
            if c > bourse: break
            bourse -= c; niv[i] += 1
        # attente pour payer, avec les foreuses de l'âge mais sans l'amélioration elle-même
        attente = [max(n / max(.01, cadence(i, niv[i], f0, e0)) for i, n in K.ETAGES[k - 1][2].items()) for k in range(e0, et)] + [max(n / max(.01, cadence(i, niv[i], f0, e0)) for i, n in K.FONDERIE[k][2].items()) for k in range(f0, fo)]
        out.append((a, et, fo, list(niv), round(sum(cadence(i, n, fo, et) for i, n in enumerate(niv))), [round(x) for x in attente]))
    return out


def verifier():
    assert cout(0, 0) <= K.REWARDS[0] // 2, 'première foreuse trop chère'
    assert max(cout(i, K.MINE_MAX - 1) for i in range(12)) * max(K.JOUEURS) // 100 < 2 ** 31
    S = simuler()
    assert sum(S[0][3]) >= 3 and all(sum(x[3]) < sum(y[3]) for x, y in zip(S, S[1:])), 'mine sans achat à un âge'
    for a, et, fo, niv, tot, att in S: assert all(3 <= x <= 90 for x in att), ('étage ou fonderie mal réglé', a, att)
    assert S[-1][1] == 4 and S[-1][2] == 3 and max(S[-1][3]) < K.MINE_MAX, 'mine finie avant la ville'
    vendus = {m for f in K.FOREUSES for m in f[1:3]}; assert not vendus & set(K.PRICES), 'minerai revendable'
    ages = {o[0]: o[3] for r in K.MARCHE for o in r[3]}; porte = [1] + [e[1] for e in K.ETAGES]
    for i, f in enumerate(K.FOREUSES): assert porte[i // 3] >= ages[f[2]] - 1, ('mine en avance sur le marché', f[0])
    return S
