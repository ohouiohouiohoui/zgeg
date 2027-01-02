"""Génère le contenu du mod « archipel » (datapack 1.21.1 emballé en mod sans code)."""
import json, math, random, struct
import numpy as np
from . import arbre as quetes_ftb, audit, city, cartes, cuisine, futur, grotte, mine, vivant, content as K
from .voxel import parse

G = 63                 # altitude du sol des îles (la mer s'arrête à y=62)
CX, CZ = 144, 0        # centre de la ville
RAYON = 24                                              # île du joueur
ILOTS = [(75, 50, 14), (285, 51, 15), (150, 52, 16), (215, 54, 19)]      # (angle, distance, rayon) : îles neuves, là où rien n'est encore bâti
QUAY = (30, G + 1, 0)                                   # tonneau du quai du joueur
RELAY = [(CX - 65, G + 1, -2), (CX - 65, G + 1, 2)]     # tonneaux du quai de la ville (+50 %)
MINE = (14, G + 1, -13)
ARBRE = (6, 6)                                          # arbre automatique
ETAL = (16, 5)                                          # étal du marchand
SHOP_Z, SHOP_X = -13, [-12, -9, -6, -3, 0, 3, 6, 9]
J = lambda o: json.dumps(o, ensure_ascii=False)
esc = lambda o: J(o).replace('\\n', '\\\\n')          # \\n à l'intérieur d'une chaîne SNBT
CREATURES = 'zombie husk drowned zombie_villager skeleton stray bogged creeper spider cave_spider witch phantom slime enderman pillager vindicator ravager vex'.split()


class Pack:
    def __init__(self): self.files = {}
    def raw(self, path, data): self.files[path] = data if isinstance(data, bytes) else data.encode()
    def js(self, path, obj): self.raw(f'data/{path}.json', json.dumps(obj, ensure_ascii=False, indent=1))
    def fn(self, name, body):
        lines = body.splitlines() if isinstance(body, str) else body
        self.raw(f'data/archipel/function/{name}.mcfunction', '\n'.join(l.strip() for l in lines if l.strip()) + '\n')


# --- terrain en commandes fill --------------------------------------------
def player_dist(x, z, level=0):
    ang = math.atan2(z, x)
    return RAYON + 1.2 * math.sin(3 * ang) + .9 * math.sin(7 * ang + 1) - math.hypot(x, z)


def terrain(dist, R, ox, oz, top=True, prev=None):
    out = []
    def rows(test, y0, y1, block, flt='#archipel:remplacable'):
        for z in range(-R, R + 1):
            start = None
            for x in range(-R, R + 2):
                ok = x <= R and test(x, z)
                if ok and start is None: start = x
                if not ok and start is not None:
                    out.append(f'fill {ox+start} {G+y0} {oz+z} {ox+x-1} {G+y1} {oz+z} {block} replace {flt}'); start = None
    # une bande n'est remplie que là où elle peut encore manquer
    new = lambda q: (lambda x, z: dist(x, z) >= q and (prev is None or prev(x, z) < q + 3))
    for y0, y1, q, b in ((-30, -14, -7, 'stone'), (-13, -9, -5, 'stone'), (-8, -5, -3.5, 'stone'), (-4, -3, -2, 'dirt'), (-2, -1, -1, 'dirt')):
        rows(new(q), y0, y1, b)
    if top:
        rows(lambda x, z: dist(x, z) >= 2.5 and (prev is None or prev(x, z) < 2.5), 0, 0, 'grass_block', '#archipel:plage')
        rows(lambda x, z: 0 <= dist(x, z) < 2.5 and (prev is None or prev(x, z) < 0), 0, 0, 'sand')
    return out


def ilot(l):
    """(centre x, centre z, distance au rivage en coordonnées locales) de l'îlot n° l."""
    a, d, R = ILOTS[l - 1]; t = math.radians(a)
    def dist(x, z):
        w = math.atan2(z, x); return R + 1.1 * math.sin(3 * w + l) + .8 * math.sin(5 * w + 2 * l) - math.hypot(x, z)
    return round(d * math.cos(t)), round(d * math.sin(t)), dist


def ilot_spots(l, n, margin=4):
    """n points espacés sur l'îlot, hors de l'arrivée du pont."""
    cx, cz, dist = ilot(l); R = ILOTS[l - 1][2]; d = math.hypot(cx, cz)
    pts = [(x, z) for x in range(-R, R + 1) for z in range(-R, R + 1) if dist(x, z) > margin and not (abs(x * cz - z * cx) / d < 3 and x * cx + z * cz < 0)]
    random.Random(l).shuffle(pts); out = []
    for x, z in pts:
        if len(out) < n and all(abs(x - a) + abs(z - b) > 6 for a, b in out): out.append((x, z))
    assert len(out) == n, (l, len(out))
    return [(cx + x, cz + z) for x, z in out]


BLOCS = 'cake apple_pie chocolate_pie sweet_berry_cheesecake shepherds_pie_block honey_glazed_ham_block roast_chicken_block stuffed_pumpkin_block cooking_pot mechanical_mixer basin andesite_funnel deployer depot brass_casing water_wheel mechanical_press mechanical_saw mechanical_crafter blaze_burner spout fluid_tank mechanical_pump fluid_pipe brass_funnel mechanical_arm steam_engine encased_fan soul_sand beacon bee_nest brown_mushroom red_mushroom jungle_sapling cactus kelp bamboo chorus_flower end_stone'.split()


def item_key(i):
    """Clé de traduction du nom d'un objet."""
    ns, n = i.split(':'); return f'{"block" if n in BLOCS else "item"}.{ns}.{n}'


def summon_txt(x, y, z, tag, text, scale=1.0, yaw=0, width=180, extra='default_background:1b'):
    """Texte fixe (non orienté vers la caméra), fond des pseudos vanilla par défaut."""
    return (f"summon text_display {x} {y} {z} {{Tags:[\"arc\",\"{tag}\"],Rotation:[{yaw}f,0f],line_width:{width},{extra},brightness:{{sky:15,block:15}},text:'{esc(text)}',"
            f"transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[{scale}f,{scale}f,{scale}f]}}}}")


def sign(x, y, z, rot, lines):
    """Vraie pancarte, lisible des deux côtés et cirée (non modifiable). rot : 0 sud, 4 ouest, 8 nord, 12 est."""
    m = ','.join("'" + J(l) + "'" for l in (lines + [''] * 4)[:4])
    return f'setblock {x} {y} {z} oak_sign[rotation={rot}]{{is_waxed:1b,front_text:{{messages:[{m}]}},back_text:{{messages:[{m}]}}}}'


def world(p):
    zero = {k: 0 for k in 'barrier fluid_level_floodedness fluid_level_spread lava temperature vegetation continents erosion depth ridges vein_toggle vein_ridged vein_gap'.split()}
    floor = {'type': 'minecraft:add', 'argument1': {'type': 'minecraft:y_clamped_gradient', 'from_y': 22, 'to_y': 58, 'from_value': 1, 'to_value': -1},
             'argument2': {'type': 'minecraft:mul', 'argument1': .18, 'argument2': {'type': 'minecraft:noise', 'noise': 'minecraft:gravel', 'xz_scale': 1.0, 'y_scale': 0.0}}}
    st = lambda n, **pr: {'type': 'minecraft:block', 'result_state': {'Name': n, **({'Properties': pr} if pr else {})}}
    vg = lambda n, a, b: {'type': 'minecraft:vertical_gradient', 'random_name': n, 'true_at_and_below': a, 'false_at_and_above': b}
    cond = lambda c, r: {'type': 'minecraft:condition', 'if_true': c, 'then_run': r}
    p.js('archipel/worldgen/noise_settings/ocean', {
        'sea_level': 63, 'disable_mob_generation': False, 'aquifers_enabled': False, 'ore_veins_enabled': False, 'legacy_random_source': False,
        'default_block': {'Name': 'minecraft:stone'}, 'default_fluid': {'Name': 'minecraft:water', 'Properties': {'level': '0'}},
        'noise': {'min_y': -64, 'height': 384, 'size_horizontal': 1, 'size_vertical': 2},
        'noise_router': {**zero, 'initial_density_without_jaggedness': floor, 'final_density': floor}, 'spawn_target': [],
        'surface_rule': {'type': 'minecraft:sequence', 'sequence': [
            cond(vg('minecraft:bedrock_floor', {'above_bottom': 0}, {'above_bottom': 5}), st('minecraft:bedrock')),
            cond({'type': 'minecraft:above_preliminary_surface'}, cond({'type': 'minecraft:stone_depth', 'offset': 0, 'add_surface_depth': True, 'secondary_depth_range': 0, 'surface_type': 'floor'}, st('minecraft:sand'))),
            cond(vg('minecraft:deepslate', {'absolute': 0}, {'absolute': 8}), st('minecraft:deepslate', axis='y'))]}})
    dims = {'minecraft:overworld': {'type': 'minecraft:overworld', 'generator': {'type': 'minecraft:noise', 'settings': 'archipel:ocean', 'biome_source': {'type': 'minecraft:fixed', 'biome': 'minecraft:ocean'}}},
            'minecraft:the_nether': {'type': 'minecraft:the_nether', 'generator': {'type': 'minecraft:noise', 'settings': 'minecraft:nether', 'biome_source': {'type': 'minecraft:multi_noise', 'preset': 'minecraft:nether'}}},
            'minecraft:the_end': {'type': 'minecraft:the_end', 'generator': {'type': 'minecraft:noise', 'settings': 'minecraft:end', 'biome_source': {'type': 'minecraft:the_end'}}}}
    p.js('minecraft/worldgen/world_preset/normal', {'dimensions': dims})   # monde par défaut = archipel
    # grande muraille circulaire derrière la ville (generator/mod/Muraille.java)
    p.js('archipel/worldgen/configured_feature/muraille', {'type': 'archipel:muraille', 'config': {}})
    p.js('archipel/worldgen/placed_feature/muraille', {'feature': 'archipel:muraille', 'placement': []})
    p.js('archipel/neoforge/biome_modifier/muraille', {'type': 'neoforge:add_features', 'biomes': 'minecraft:ocean', 'features': 'archipel:muraille', 'step': 'top_layer_modification'})


# --- limites : l'île et la mer autour, jusqu'au bout du quai de la ville ---
# (un courant circulaire plutôt que la bordure du monde, dont le mur bleu gâcherait la vue sur la ville)
LIMIT = 84


# --- île du joueur ---------------------------------------------------------
def player_island(p):
    d = lambda l: (lambda x, z: player_dist(x, z, l))
    p.fn('init/ile', terrain(d(0), 34, 0, 0))
    r = random.Random(4); deco = ['gamerule commandModificationBlockLimit 4000000', f'fillbiome -48 {G-20} -48 47 {G+60} 47 minecraft:plains', f'fillbiome 78 {G-3} -100 207 {G+90} 100 minecraft:plains']
    for x, z, t in ((-14, 10, 'oak'), (-9, 16, 'birch'), (-17, 3, 'oak'), (-3, 18, 'oak'), (7, 17, 'birch'), (-18, -6, 'fancy_oak')):
        deco.append(f'place feature minecraft:{t} {x} {G+1} {z}')
    deco += [f'fill -9 {G-1} 4 -5 {G-1} 8 clay', f'fill -9 {G} 4 -5 {G} 8 water']                      # mare, argile, canne à sucre
    deco += [f'setblock {x} {G+1} {z} sugar_cane' for x, z in ((-10, 5), (-10, 7), (-4, 5), (-4, 6), (-7, 9), (-6, 9))]
    deco += [f'fill 12 {G+1} 10 15 {G+1} 13 andesite', f'fill 13 {G+2} 10 15 {G+2} 12 andesite', f'setblock 14 {G+3} 11 andesite', f'setblock 13 {G+2} 11 iron_ore', f'setblock 15 {G+1} 12 copper_ore']
    # place, chemins, quai
    deco += [f'fill -2 {G} -2 2 {G} 2 smooth_stone', f'fill 3 {G} -1 24 {G} 1 dirt_path', f'fill -1 {G} -9 1 {G} -3 dirt_path',
             f'fill 24 {G} -2 32 {G} 2 spruce_planks', f'fill 29 {G+1} -1 29 {G+1} 1 air']
    for x in (26, 32):
        for z in (-2, 2): deco += [f'fill {x} {G-14} {z} {x} {G} {z} spruce_log', f'setblock {x} {G+1} {z} spruce_fence', f'setblock {x} {G+2} {z} lantern']
    # boutique
    deco += [f'fill -14 {G} -16 16 {G} -10 spruce_planks', f'fill -14 {G+5} -17 16 {G+5} -10 dark_oak_slab', f'fill -14 {G+1} -16 16 {G+4} -16 stripped_spruce_wood']
    for x in (-14, -5, 5, 16): deco += [f'fill {x} {G+1} -10 {x} {G+4} -10 stripped_dark_oak_log', f'setblock {x} {G+4} -11 lantern[hanging=true]']
    for i, x in enumerate(SHOP_X):
        t, desc, icon, _ = K.BOOSTS[i]; n = i + 1
        deco += [f'setblock {x} {G+1} {SHOP_Z} chiseled_stone_bricks',
                 f'summon item_display {x+.5} {G+2.4} {SHOP_Z+.5} {{Tags:["arc"],Rotation:[180f,0f],brightness:{{sky:15,block:15}},item:{{id:"{icon}",count:1}},item_display:"gui",transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}}}}',
                 summon_txt(x + .5, G + 2.85, SHOP_Z + .5, f'arc.l{n}', {'text': '…'}, .55, width=170),
                 f'summon interaction {x+.5} {G+1} {SHOP_Z+.5} {{Tags:["arc","arc.shop","arc.b{n}"],width:1.4f,height:2.4f,response:1b}}',
                 f'scoreboard players set @e[type=interaction,tag=arc.b{n}] arc {n}']
    # signalétique : pancartes du jeu + un panneau d'affichage en bois pour la commande en cours
    deco += [sign(MINE[0] - 1, MINE[1], MINE[2], 0, ['Colis', 'de la ville']), sign(QUAY[0], QUAY[1], 1, 4, ['Quai', 'Dépose ici', 'tes livraisons']),
             sign(RELAY[0][0], RELAY[0][1], 0, 4, ['Quai de la ville', '+50 %', 'sur les ventes']), sign(3, G + 1, -9, 0, ['Boutique', 'Clic droit', 'sur un comptoir']),
             f'fill 12 {G+1} -8 12 {G+3} -4 spruce_planks', f'fill 12 {G+1} -8 12 {G+4} -8 stripped_dark_oak_log', f'fill 12 {G+1} -4 12 {G+4} -4 stripped_dark_oak_log', f'fill 12 {G+4} -7 12 {G+4} -5 dark_oak_slab',
             summon_txt(11.97, G + 2.15, -5.5, 'arc.board', {'text': '…'}, .6, yaw=90, width=185, extra='background:0,shadow:1b')]
    for e, x, z in (('cow', -5, -5), ('cow', -7, -4), ('sheep', 6, 6), ('sheep', 8, 5), ('cow', -12, -4), ('cow', -13, -5)):
        deco.append(f'summon {e} {x} {G+1} {z} {{PersistenceRequired:1b}}')
    # bouées : elles annoncent la place des futurs îlots
    bouees = []
    for a, d, R in ILOTS: t = math.radians(a); bouees.append((round(44 * math.cos(t)), round(44 * math.sin(t)), round(((a + 90) % 360) / 22.5) % 16))
    for n, (x, z, rot) in enumerate(bouees, 1): deco += [f'setblock {x} {G-1} {z} spruce_log', sign(x, G, z, rot, [f'Îlot {n}', 'à faire surgir', 'depuis', 'la boutique'])]
    # grainetier : interface de commerce du jeu, échanges illimités ; il revient s'il disparaît
    offre = lambda n, o, k: f'{{buy:{{id:"minecraft:wheat",count:{n}}},sell:{{id:"{o}",count:{k}}},maxUses:2147483647,rewardExp:0b,priceMultiplier:0f,xp:0}}'
    for a in range(1, 9):
        L = [t for _, f in reversed(K.SAISONS[:a]) for t in f]                      # les nouveautés en tête de liste
        p.fn(f'init/troc{a}', [f'scoreboard players set #troc arc {a}', 'data modify entity @e[type=villager,tag=arc.graines,limit=1] Offers.Recipes set value [' + ','.join(offre(*t) for t in L) + ']', 'function archipel:init/troc_villes'])
    p.fn('init/troc_villes', ['# les fermes des villes d’après, dès la Renaissance qui les réclame', *[f'execute if score #ren arc matches {v}.. run data modify entity @e[type=villager,tag=arc.graines,limit=1] Offers.Recipes prepend value {offre(*t)}' for v, c in enumerate(cartes.VILLES, 1) for t in reversed(c[3])]])
    gx, gz = 12, -12
    p.fn('init/grainetier', [f'execute unless loaded {gx} {G} {gz} run return 0', 'execute store result score #v arc if entity @e[type=villager,tag=arc.graines]', 'execute if score #v arc matches 2.. run tp @e[type=villager,tag=arc.graines,limit=1] ~ -300 ~',
        'execute if score #v arc matches 0 run scoreboard players set #troc arc 0',
        f'execute if score #v arc matches 0 run summon villager {gx+.5} {G+1} {gz+.5} {{Tags:["arc","arc.graines"],NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Rotation:[0f,0f],CustomName:\'"Grainetier"\',CustomNameVisible:1b,VillagerData:{{type:"minecraft:plains",profession:"minecraft:farmer",level:5}},Xp:250,Offers:{{Recipes:[]}}}}',
        *[f'execute if score #agemax arc matches {a} unless score #troc arc matches {a} run function archipel:init/troc{a}' for a in range(1, 9)]])
    PONTS.clear()
    # marché : étal rayé au bord du chemin du quai ; l'écran est dans generator/mod/Marche.java
    mx, mz = ETAL; deco.append(f'fill {mx-2} {G+1} {mz-2} {mx+2} {G+5} {mz+2} air')
    etal = [f'fill {mx-2} {G} {mz-1} {mx+2} {G} {mz+2} spruce_planks replace #archipel:terrain']
    etal += [f'fill {x} {G+1} {z} {x} {G+3} {z} spruce_fence' for x in (mx - 2, mx + 2) for z in (mz - 1, mz + 2)] + [f'fill {x} {G+4} {mz-2} {x} {G+4} {mz+2} {"white" if x % 2 else "red"}_wool' for x in range(mx - 2, mx + 3)]
    etal += [f'setblock {mx-1} {G+1} {mz-1} barrel[facing=up]', f'setblock {mx+1} {G+1} {mz-1} barrel[facing=up]', f'setblock {mx-1} {G+1} {mz+2} create:andesite_casing', f'setblock {mx} {G+1} {mz+2} create:brass_casing', f'setblock {mx+1} {G+1} {mz+2} create:copper_casing',
             f'setblock {mx+1} {G+2} {mz+2} create:cogwheel[axis=y]', f'setblock {mx-1} {G+2} {mz+2} raw_iron_block', f'setblock {mx} {G+3} {mz-1} lantern[hanging=true]', sign(mx - 1, G + 2, mz - 1, 8, ['Marché', 'Minerais', 'et machines', 'Create'])]
    # monde d'avant la 1.5 : l'étal ne prend que les cases vides
    p.fn('init/etal', [l if l.startswith('fill') and 'replace' in l else l + (' replace #archipel:remplacable' if l.startswith('fill') else ' keep') for l in etal] + ['scoreboard players set #etal arc 1', 'scoreboard players set #style arc 1'])
    p.js('archipel/tags/block/terrain', {'values': ['#archipel:remplacable', '#archipel:terre', 'minecraft:dirt_path']})
    p.fn('init/marchand', [f'execute unless loaded {mx} {G} {mz} run return 0', 'execute unless score #etal arc matches 1 run function archipel:init/etal', 'execute if entity @e[type=wandering_trader,tag=arc.marche] run return 0',
        f'summon wandering_trader {mx+.5} {G+1} {mz+.5} {{Tags:["arc","arc.marche"],NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,DespawnDelay:0,Rotation:[180f,0f],CustomName:\'"Marchand"\',CustomNameVisible:1b,Offers:{{Recipes:[]}}}}'])
    cuisine.livre(p, K)
    p.raw('marche.txt', ''.join(f'# {ic} {nom}\n' + ''.join(f'{i} {lot} {age} ' + ' '.join(str(K.prix_marche(mg, lot, v, a)) for a in range(1, 9)) + '\n' for i, lot, v, age in of) for nom, ic, mg, of in K.MARCHE))
    ax, az = ARBRE; deco.append(f'fill {ax-1} {G+1} {az-2} {ax+1} {G+7} {az+1} air')
    p.fn('init/deco', deco + ['function archipel:init/grainetier', 'function archipel:init/marchand'])
    # îlots : des terres neuves au large. Seules l'eau et l'air sont remplacés, jamais une construction.
    for l in range(1, 5):
        cx, cz, dist = ilot(l); a, d, R = ILOTS[l - 1]; s = ilot_spots(l, 9); bx, bz, _ = bouees[l - 1]; PONTS[l] = []; free = 'replace #archipel:remplacable'
        area = [(x, z) for x in range((cx - R - 9) >> 4, ((cx + R + 9) >> 4) + 1) for z in range((cz - R - 9) >> 4, ((cz + R + 9) >> 4) + 1)]
        out = [f'forceload add {x*16} {z*16}' for x, z in area] + [f'execute unless loaded {x*16+8} {G} {z*16+8} run return run schedule function archipel:ile/ext{l} 5t' for x, z in area]
        out += [f'execute if block {bx} {G} {bz} oak_sign run setblock {bx} {G} {bz} air', f'execute if block {bx} {G-1} {bz} spruce_log run setblock {bx} {G-1} {bz} water']
        out += terrain(dist, R + 9, cx, cz) + [f'fillbiome {x*16} {G-3} {z*16} {x*16+15} {G+92} {z*16+15} minecraft:plains' for x, z in area]
        ux, uz = cx / math.hypot(cx, cz), cz / math.hypot(cx, cz); pont = sorted({(round(ux * t / 2 - uz * k / 2), round(uz * t / 2 + ux * k / 2)) for t in range(2 * (RAYON - 3), 2 * (d - R + 2)) for k in range(-3, 4)})
        out += [f'fill {x} {G} {z} {x} {G} {z} spruce_planks {free}' for x, z in pont if player_dist(x, z) < .5 and dist(x - cx, z - cz) < .5]
        PONTS[l] += [((x, G, z), (x, G, z), 0) for x, z in pont if player_dist(x, z) < .5 and dist(x - cx, z - cz) < .5]
        for t in (RAYON + 1, d - R): 
            for k in (-2.6, 2.6):
                x, z = round(ux * t - uz * k), round(uz * t + ux * k); out += [f'fill {x} {G-3} {z} {x} {G} {z} spruce_log {free}', f'setblock {x} {G+1} {z} spruce_fence keep', f'setblock {x} {G+2} {z} lantern keep']; PONTS[l] += [((x, G + 1, z),) * 2 + (6,), ((x, G + 2, z),) * 2 + (7,)]
        if l == 1:
            out += [f'place feature minecraft:{r.choice(["oak","birch","spruce","fancy_oak"])} {x} {G+1} {z}' for x, z in s[:7]] + [f'setblock {x} {G+1} {z} hay_block keep' for x, z in s[7:]]
        elif l == 2:
            for i, (x, z) in enumerate(s):
                if i < 4:
                    out += [f'fill {x} {G+1} {z} {x} {G+5} {z} jungle_log replace air', f'fill {x-1} {G+5} {z-1} {x+1} {G+6} {z+1} jungle_leaves[persistent=true] replace air', f'setblock {x+1} {G+2} {z} cocoa[age=2,facing=west] keep', f'setblock {x-1} {G+3} {z} cocoa[age=2,facing=east] keep']
                else: out += [f'setblock {x} {G+1} {z} {"pumpkin" if i % 2 else "melon"} keep', f'summon {"cow" if i % 2 else "sheep"} {x} {G+2} {z} {{PersistenceRequired:1b}}']
        elif l == 3:
            for i, (x, z) in enumerate(s):
                o = ['iron_ore', 'copper_ore', 'gold_ore', 'create:zinc_ore', 'coal_ore'][i % 5]; out.append(f'fill {x} {G+1} {z} {x+1} {G+2} {z+1} {o} replace air')
        else:
            for i, (x, z) in enumerate(s):
                if i < 3: out += [f'fill {x-1} {G-1} {z-1} {x+1} {G} {z+1} stone replace #archipel:terre', f'execute if block {x} {G} {z} stone run setblock {x} {G} {z} lava']
                elif i < 6: out += [f'fill {x} {G+1} {z} {x} {G+2} {z} budding_amethyst replace air', f'fill {x+1} {G+1} {z} {x+1} {G+1} {z} calcite replace air']
                else: out.append(f'place feature minecraft:cherry {x} {G+1} {z}')
        out.append('scoreboard players set #style arc 1')          # le pont prend le style de l'âge en cours
        out += [f'particle minecraft:cloud {cx} {G+2} {cz} {R//2} 1 {R//2} 0.05 200 force @a', f'playsound minecraft:entity.generic.explode master @a {cx} {G} {cz} 4 0.6', 'schedule function archipel:init/nettoyer 3s']
        p.fn(f'ile/ext{l}', out)


# --- sous-sol : assez de tout pour finir le jeu ----------------------------
# minerai : (bloc, bloc en profondeur, rendement moyen, altitude min, altitude max)
ORES = {'coal': ('coal_ore', 'deepslate_coal_ore', 1, 5, 44), 'iron': ('iron_ore', 'deepslate_iron_ore', 1, -20, 44), 'copper': ('copper_ore', 'deepslate_copper_ore', 3.5, 0, 44), 'zinc': ('create:zinc_ore', 'create:deepslate_zinc_ore', 1, -10, 40),
        'andesite': ('andesite', 'andesite', 1, -8, 44), 'gold': ('gold_ore', 'deepslate_gold_ore', 1, -45, 20), 'redstone': ('redstone_ore', 'deepslate_redstone_ore', 4.5, -56, 10), 'lapis': ('lapis_ore', 'deepslate_lapis_ore', 6.5, -40, 20),
        'diamond': ('diamond_ore', 'deepslate_diamond_ore', 1, -56, -20), 'emerald': ('emerald_ore', 'deepslate_emerald_ore', 1, -56, 0), 'quartz': ('nether_quartz_ore', 'nether_quartz_ore', 1, -56, -12), 'glowstone': ('glowstone', 'glowstone', 3, -56, -8),
        'netherrack': ('netherrack', 'netherrack', 1, -56, -12), 'soul_sand': ('soul_sand', 'soul_sand', 1, -56, -12), 'obsidian': ('obsidian', 'obsidian', 1, -56, -30), 'lava': ('lava', 'lava', 1, -56, -24)}


def subsoil(p):
    """Filons sous l'île de départ : trois fois ce que consomment les 40 quêtes et les machines d'un joueur seul."""
    r = random.Random(11); need = dict(K.MACHINES); q = cuisine.raw(K.QUESTS)
    for o, i in (('iron', 'iron_ingot'), ('gold', 'gold_ingot'), ('glowstone', 'glowstone_dust')): need[o] += q['minecraft:' + i]
    slots = [(x, y, z) for x in range(-24, 23, 4) for z in range(-24, 23, 4) for y in range(-56, 44, 4) if math.hypot(x + 1.5, z + 1.5) <= (13 if y > 28 else 23)]
    r.shuffle(slots); out = []; p.ores = {}
    for o in sorted(ORES, key=lambda o: ORES[o][4] - ORES[o][3]):              # les plus exigeants choisissent d'abord
        top, deep, y_, lo, hi = ORES[o]; want = 3 * need[o] / y_; n = 0
        while n < want:
            i = next((i for i, c in enumerate(slots) if lo <= c[1] <= hi), None); assert i is not None, ('sous-sol plein', o, n, want)
            x, y, z = slots.pop(i); x += r.randint(0, 1); y += r.randint(0, 1); z += r.randint(0, 1); b = deep if y < 0 else top
            boxes = [(x, y, z, x + 2, y + 1, z + 2), (x + r.randint(0, 1), y + 2, z + r.randint(0, 1)) * 2]; a = boxes[1]; boxes[1] = (*a[:3], a[0] + 1, a[1], a[2] + 1)
            out += ['fill ' + ' '.join(map(str, c)) + ' ' + b for c in boxes]; n += 22
        p.ores[o] = (n, round(need[o] / y_))
    p.fn('init/sous_sol', out)


# --- ville -----------------------------------------------------------------
PERM = {(x, z) for x in range(-3, 3) for z in range(-3, 3)} | {(x, z) for x in (4, 5) for z in (-1, 0)}     # île du joueur + quai de la ville
# objets et monstres égarés dans la ville : tout l'anneau, sauf l'île du joueur et le quai
RING = f'x=-214,y={G-1},z=-214,dx=428,dy=110,dz=428'
HOLE = f'x=-78,y=-64,z=-78,dx=174,dy=400,dz=156'


def chunk_rows(chunks):
    """Regroupe des chunks en bandes pour limiter le nombre de forceload."""
    out = []
    for z in sorted({c[1] for c in chunks}):
        xs = sorted(c[0] for c in chunks if c[1] == z); a = xs[0]
        for i, x in enumerate(xs):
            if i + 1 == len(xs) or xs[i + 1] != x + 1:
                out.append((a * 16, z * 16, x * 16)); a = xs[i + 1] if i + 1 < len(xs) else None
    return out


def land_job(m, a, sg):
    """Terres gagnées sur la mer à l'âge a (côté sg), sous le niveau de la surface."""
    out = []; D = m.D[a]; n = city.N
    for y0, y1, q, b in ((-30, -14, -7, 'stone'), (-13, -9, -5, 'stone'), (-8, -5, -3.5, 'stone'), (-4, -3, -2, 'dirt'), (-2, -1, -1, 'dirt')):
        ok = D >= q
        if a: ok = ok & (m.D[a - 1] < q + 3)
        if sg: ok = ok & (city.ZZ * sg >= 0)
        for j in range(2 * n + 1):
            col = ok[:, j]; e = [int(i) for i in (col[1:] != col[:-1]).nonzero()[0] + 1]
            if col[0]: e = [0] + e
            if len(e) % 2: e.append(2 * n + 1)
            for i0, i1 in zip(e[::2], e[1::2]):
                out += [f'fill {i-n} {G+y0} {j-n} {min(i+255, i1-1)-n} {G+y1} {j-n} {b} replace #archipel:remplacable' for i in range(i0, i1, 256)]
    return out


PRES = 92                                               # jusque-là, le joueur a pu bâtir : la Renaissance n'y efface que les blocs de la ville


# --- la ville habitée : peu de villageois, toujours sur la rive visible ; fumées et bruits font le reste ---
def passants(m, w, chunks, r):
    """{secteur: [emplacements]} : un villageois par tranche de 15° de rive, plus quatre au quai (secteur 24)."""
    if not hasattr(m, 'rive'): m.rive = (m.D[7] >= 2) & (m.D[7] < 9) & (city.RR < m.big)
    N = city.N; out = {}
    ok = lambda x, z: (b := w.get((x, m.at(m.h, x, z), z))) and 'water' not in b and not any(w.get((x, m.at(m.h, x, z) + k, z)) for k in (1, 2))
    c = [(x, z) for q in sorted(chunks) for x in range(q[0] * 16, q[0] * 16 + 16) for z in range(q[1] * 16, q[1] * 16 + 16) if abs(x) <= N and abs(z) <= N and m.rive[x + N, z + N]]
    r.shuffle(c)
    for x, z in c:
        k = 24 if abs(z) <= 9 and x > 0 else int((m.at(city.ANG, x, z) % 360) // 15)
        if len(out.get(k, ())) < (4 if k == 24 else 1) and ok(x, z): out.setdefault(k, []).append((x, m.at(m.h, x, z), z))
    return out


# bruits de la ville à chaque âge
BRUITS = [['entity.villager.ambient', 'block.campfire.crackle', 'entity.wolf.ambient', 'block.wood.hit'], ['entity.villager.ambient', 'block.anvil.use', 'entity.cow.ambient', 'block.gravel.step'], ['entity.villager.celebrate', 'block.bell.use', 'entity.horse.gallop', 'block.stone.hit'],
          ['entity.villager.work_toolsmith', 'block.bell.use', 'entity.sheep.ambient', 'block.wooden_door.close'], ['entity.villager.trade', 'block.note_block.flute', 'block.bell.use', 'entity.villager.work_librarian'], ['block.piston.extend', 'block.anvil.use', 'entity.minecart.riding', 'entity.villager.yes'],
          ['entity.minecart.riding', 'entity.villager.ambient', 'block.iron_door.close', 'block.note_block.bell'], ['block.beacon.ambient', 'entity.allay.ambient_without_item', 'block.amethyst_block.chime', 'entity.villager.celebrate']]


def vie(p, a, w, m, r, v='s'):
    """Ambiance de la ville une fois l'âge a construit : toits qui fument (puis scintillent) et bruits venus de la rive."""
    top = {}
    for (x, y, z), b in w.items():
        if b and y > top.get((x, z), 0): top[x, z] = y
    lots = [l for l in m.lots[1:] if l[5] != 'place' and math.hypot(l[0] + l[2] / 2, l[1] + l[3] / 2) < 150 and top.get((l[0] + l[2] // 2, l[1] + l[3] // 2), 0) > m.at(m.h, l[0] + l[2] // 2, l[1] + l[3] // 2) + 3]
    pts = [(l[0] + l[2] // 2, G + top[l[0] + l[2] // 2, l[1] + l[3] // 2] + 1, l[1] + l[3] // 2) for l in r.sample(lots, min(12, len(lots)))]
    kind = ('campfire_signal_smoke', .15, .02, 1) if a < 7 else ('end_rod', 1.5, .03, 4)
    p.fn(f'hab/{v}vie{a}', [f'particle minecraft:{kind[0]} {x}.5 {y} {z}.5 {kind[1]} .3 {kind[1]} {kind[2]} {kind[3]} force @a' for x, y, z in pts])
    p.fn(f'hab/{v}bruit{a}', ['execute store result score #v arc run random value 0..19'] + [f'execute if score #v arc matches {i} at @r[x=-90,y=0,z=-90,dx=180,dy=320,dz=180] facing 95 {G+3} {r.randint(-25, 25)} run playsound minecraft:{b} ambient @a ^ ^ ^14 0.5 {r.uniform(.8, 1.15):.2f}' for i, b in enumerate(BRUITS[a - 1])])


VILLES = ['s'] + [t.cle for t in futur.THEMES]           # #ville : 0 la première partie, puis une ville par Renaissance, en boucle de 1 à 6


def varint(v):
    out = bytearray()
    while v > 127: out.append(v & 127 | 128); v >>= 7
    return bytes(out) + bytes([v])


def tranches_bin(tr):
    """[[{(x, y, z): bloc}]] -> octets lus par generator/mod/Cite.java : palette, puis pour chaque morceau les écarts de position et les blocs."""
    full = lambda b: '%s%s' % ((q := parse(b))[0], '[' + ','.join(f'{k}={x}' for k, x in q[1].items()) + ']' if q[1] else ''); pal = {}; body = bytearray()
    for cells_list in tr:
        body += struct.pack('>H', len(cells_list))
        for cells in cells_list:
            mn = [min(q[i] for q in cells) for i in range(3)]; sx, sy, sz = (max(q[i] for q in cells) - mn[i] + 1 for i in range(3)); L = sorted((((y - mn[1]) * sx + x - mn[0]) * sz + z - mn[2], b) for (x, y, z), b in cells.items())
            body += struct.pack('>6h', mn[0], G + mn[1], mn[2], sx, sy, sz) + varint(len(L)); k = -1
            for i, _ in L: body += varint(i - k - 1); k = i
            for _, b in L: body += varint(pal.setdefault(full(b), len(pal)))
    return struct.pack('>H', len(pal)) + b''.join(struct.pack('>H', len(b.encode())) + b.encode() for b in pal) + struct.pack('>H', len(tr)) + bytes(body)


def ville_seule(n):
    """Une ville d'après, calculée à part (un processus par ville)."""
    p = Pack(); p.mask = np.zeros((2 * city.N + 1,) * 2, np.uint8); p.pres = set(); p.firsts = {}; p.etats = {}; the_city(p, VILLES[n], 7 + n, futur.THEMES[n - 1]); return p.files, p.mask, p.pres, p.firsts, p.etats


def the_city(p, v='s', seed=7, theme=None):
    """Ville v : « s » pour la première partie, les autres après chaque Renaissance."""
    r = random.Random(1); stats, checks = [], []; snaps = {}; fin = '' if v == 's' else '_' + v; vus = set(); rr = city.RR; N = city.N
    types = ['savanna', 'desert', 'desert', 'plains', 'plains', 'taiga', 'swamp', 'snow']; jobs = 'butcher fisherman shepherd mason toolsmith librarian cleric armorer'.split()
    for s, (m, w, diff, lands, at) in enumerate(city.steps(seed, theme)):
        if s == 0: p.fn('init/ville' + fin, land_job(m, 0, 0))
        for x, y, z in diff:
            p.mask[x + N, z + N] = 1
            if x * x + z * z <= PRES ** 2: p.pres.add((x, y, z))
        stats.append(len(diff)); checks.append({q: diff[q] for q in r.sample(sorted(diff), min(120, len(diff)))})
        vus |= {q for q in diff if (q[0] * 73856093 ^ q[1] * 19349663 ^ q[2] * 83492791) % 211 == 0}
        if s % 20 == 0:
            p.etats[v, s // 20] = {q: w.get(q) for q in vus}      # échantillon pour contrôler la ville en jeu
            if v == 's': snaps[s // 20] = city.Grid(w)
        sl = {}
        for q, b in diff.items():
            y = q[1] - (1 if b and 'half=upper' in b else 0) + (1 if b and 'hanging=true' in b else 0)      # une porte se pose d'un seul tenant, une lanterne après son crochet
            sl.setdefault(0 if y < 4 else 1 + (y - 4) // 7, {}).setdefault((q[0] // 48 + 5, q[2] // 48 + 5), {})[q] = b or ('minecraft:water' if q[1] < 0 else 'minecraft:air')
        ch = set(); pre = []
        for layer in sl.values():                        # « place template » exige que tout le rectangle englobant soit chargé
            for cells in layer.values():
                xs, zs = [q[0] >> 4 for q in cells], [q[2] >> 4 for q in cells]
                ch |= {(x, z) for x in range(min(xs), max(xs) + 1) for z in range(min(zs), max(zs) + 1)}
        if s:
            for age, sg in lands:
                name = f"terrain/{v}{age+1}{'s' if sg > 0 else 'n'}"; p.fn(name, land_job(m, age, sg)); pre.append(f'function archipel:{name}')
                ch |= {(int(x) - city.N >> 4, int(z) - city.N >> 4) for x, z in zip(*((m.D[age] >= -7) & (m.D[age - 1] < 3) & (city.ZZ * sg >= 0)).nonzero())}
        # biome des nouvelles terres : herbe verte et vie de plaine
        for x, z in sorted(ch) if lands and s else []: pre.append(f'fillbiome {x*16} {G-3} {z*16} {x*16+15} {G+92} {z*16+15} minecraft:plains')
        extra = ch - PERM; rows = chunk_rows(extra) if extra else []
        if not s: extra = set(); pre = []; first = rows
        vx, vh, vz = at; ks = sorted(sl) or [0]; sl = sl or {0: {}}; n = len(ks)
        # 0 : charger la zone ; 1 : attendre qu'elle soit prête, remblayer ; 2… : poser les tranches de bas en haut
        p.fn(f'chantier/{v}{s}/0', [*[f'forceload add {a} {z} {b} {z}' for a, z, b in rows], f'scoreboard players set #etape arc 1'])
        p.fn(f'chantier/{v}{s}/1', [*[f'execute unless loaded {x*16+8} {G} {z*16+8} run return 0' for x, z in sorted(extra)], *pre, 'scoreboard players set #etape arc 2'])
        p.raw(f'ville/{v}{s}.bin', tranches_bin([[c for _, c in sorted(sl[k].items())] for k in ks]))
        for i, k in enumerate(ks):
            body, last = [], i == n - 1
            body.append(f'archipel batir {v}{s} {i}')
            for t, cells in sorted(sl[k].items()):
                mn = [min(q[j] for q in cells) for j in range(3)]
                xs, zs = [q[0] for q in cells], [q[2] for q in cells]; mx, mz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2; y = G + mn[1] + 3
                if s: body += [f'particle minecraft:cloud {mx} {y} {mz} {max(1, (max(xs)-min(xs))//4)} 2 {max(1, (max(zs)-min(zs))//4)} 0.05 120 force @a', f'playsound minecraft:block.anvil.use block @a[x={mx},y={G},z={mz},distance=..260] {mx} {y} {mz} 6 {min(2, .7 + i * .07):.2f}']
            if not last: body.append(f'scoreboard players set #etape arc {i+3}')
            elif s:
                a = (s - 1) // 20
                for k, spots in sorted(passants(m, w, ch, r).items()):              # le villageois du secteur s'installe devant le chantier fini
                    body += [f'tp @e[type=villager,tag=arc.h{k}] 0 -300 0'] + [f'execute if loaded {x} {G} {z} run summon villager {x}.5 {G+h+1} {z}.5 {{Tags:["arc.hab","arc.h{k}"],Invulnerable:1b,PersistenceRequired:1b,Silent:1b,Rotation:[{r.randrange(360)}f,0f],Offers:{{Recipes:[]}},VillagerData:{{type:"minecraft:{types[a]}",profession:"minecraft:{r.choice(jobs)}",level:5}},Xp:1{",Age:-2000000000" if r.random() < .15 else ""}}}' for x, h, z in spots]
                if s % 20 == 0: vie(p, a + 1, w, m, r, v)
                body += [f'execute as @e[type=item,{RING}] unless entity @s[{HOLE}] unless data entity @s Thrower run kill @s', *[f'forceload remove {a} {z} {b} {z}' for a, z, b in rows],
                         f'scoreboard players set #bati arc {s}', 'scoreboard players set #chantier arc 0', *(['function archipel:chantier/nouvel_age'] if s % 20 == 0 else [])]
            p.fn(f'chantier/{v}{s}/{i+2}', body)
    p.mask |= (m.D[7] >= -2)
    p.raw(f'data/archipel/function/chantier/{v}0/0.mcfunction', '\n'.join(f'forceload add {a} {z} {b} {z}' for a, z, b in first) + '\n')
    p.firsts[v] = sorted({(x, a[1] >> 4) for a in first for x in range(a[0] >> 4, (a[2] >> 4) + 1)}), first
    if v != 's': return snaps, stats
    p.first, p.first_rows = p.firsts[v]; p.checks = checks; p.map = m
    p.fn('chantier/lancer', ['scoreboard players set #chantier arc 1', 'scoreboard players set #etape arc 0', 'scoreboard players operation #pas arc = #bati arc', 'scoreboard players add #pas arc 1'])
    p.fn('chantier/etape', ['execute store result storage archipel:tmp c.s int 1 run scoreboard players get #pas arc', 'execute store result storage archipel:tmp c.k int 1 run scoreboard players get #etape arc', 'data modify storage archipel:tmp c.v set from storage archipel:db ville', 'function archipel:chantier/poser with storage archipel:tmp c'])
    p.fn('chantier/poser', '$function archipel:chantier/$(v)$(s)/$(k)')
    p.fn('chantier/objectif', ['# 4 étapes par quête : 25, 50, 75 et 100 %', 'scoreboard players operation #but arc = #stage arc', 'scoreboard players operation #but arc *= #4 arc', 'scoreboard players operation #v arc = #pct arc', 'scoreboard players operation #v arc /= #25 arc',
        'execute if score #v arc matches 4.. run scoreboard players set #v arc 3', 'scoreboard players operation #but arc += #v arc', 'execute if score #but arc matches 161.. run scoreboard players set #but arc 160',
        'execute if score #chantier arc matches 0 if score #bati arc < #but arc run function archipel:chantier/lancer'])
    fw = [f'summon firework_rocket {r.randint(90, 180)} {G+r.randint(30,60)} {r.randint(-60,60)} {{Life:0,LifeTime:{r.randint(5,40)},FireworksItem:{{id:"minecraft:firework_rocket",count:1,components:{{"minecraft:fireworks":{{flight_duration:2,explosions:[{{shape:"large_ball",colors:[I;{r.choice([16711680,65535,16776960,16711935,65280])}],fade_colors:[I;16777215],has_twinkle:true}}]}}}}}}}}' for _ in range(16)]
    p.fn('chantier/feux', fw)
    p.fn('chantier/nouvel_age', ['function archipel:chantier/feux', 'execute if score #bati arc matches 160 run function archipel:chantier/drones', 'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s'])
    p.fn('chantier/drones', [f'summon allay {CX-50+x} {G+20} {z} {{Tags:["arc.drone"],Invulnerable:1b,PersistenceRequired:1b}}' for x, z in ((0, 9), (5, 5), (-10, 0), (0, -9), (8, 12), (-8, 12))])
    return snaps, stats


# --- moteur ----------------------------------------------------------------
def engine(p):
    fc = [f'forceload add {a} {z} {b} {z}' for a, z, b in chunk_rows(PERM) + p.first_rows]
    chunks = [(x * 16 + 8, z * 16 + 8) for x, z in sorted(PERM | set(p.first))]
    ilots = {l: [(x, z) for x in range((cx - R - 9) >> 4, ((cx + R + 9) >> 4) + 1) for z in range((cz - R - 9) >> 4, ((cz + R + 9) >> 4) + 1)] for l in range(1, 5) for cx, cz, _ in [ilot(l)] for R in [ILOTS[l - 1][2]]}
    p.fn('init/troncons', ['# seuls l’île, le quai et les îlots restent chargés sans joueur ; tout reste d’un chantier ou d’un effacement coupé est rendu', 'forceload remove all', *[f'forceload add {a} {z} {b} {z}' for a, z, b in chunk_rows(PERM)],
        *[f'execute if score #b1 arc matches {l}.. run forceload add {a} {z} {b} {z}' for l, q in ilots.items() for a, z, b in chunk_rows(q)]])
    p.js('minecraft/tags/function/load', {'values': ['archipel:load']}); p.js('minecraft/tags/function/tick', {'values': ['archipel:tick']})
    quests = K.QUESTS + K.CONTRACTS
    for t, _, _, it in quests:
        for n, ids, _ in it:
            for i in ids: assert i in K.PRICES, i
    p.fn('load', ['gamerule doInsomnia false', 'kill @e[type=phantom]', 'scoreboard objectives add arc dummy', 'scoreboard objectives add arc.hud dummy "Archipel"', 'scoreboard objectives add ile trigger', 'scoreboard objectives add livre trigger',
        'scoreboard objectives setdisplay sidebar arc.hud', *[f'scoreboard players set #{n} arc {n}' for n in (2, 3, 4, 5, 8, 10, *{300, K.ATELIER[1], K.VESTIGE, K.LEVAIN[0], K.REN_COMMANDE, K.REN_PRIX // 100} - {2, 3, 4, 5, 8, 10}, 20, 25, 50, 60, 100, 150, 1000, 100000, 1000000, 100000000, 1000000000)],
        'data modify storage archipel:db prices set value {' + ','.join(f'"{k}":{v}' for k, v in K.PRICES.items()) + '}',
        'data modify storage archipel:db seuils set value {' + ','.join(f'"{k}":{v}' for k, v in K.livre().items()) + '}', 'data modify storage archipel:db livre set value {' + ','.join(f'"{k}":{n}' for n, k in enumerate(K.livre())) + '}',
        'scoreboard objectives add arc.v dummy', 'scoreboard objectives add arc.p dummy', 'scoreboard objectives add arc.a dummy', 'scoreboard objectives add arc.g dummy', 'scoreboard objectives add arc.c dummy', 'scoreboard objectives add arc.m dummy', 'scoreboard players set #neg1 arc -1', *[f'scoreboard players add #{v} arc 0' for v in 'livre xt xw xq xg etal b2 b4 b6 b7 ren etoiles e1 e2 e3 e4 e5 e6 ville q2 colis flux debit record agemax tage vage gage ct efface tren vren gren gs at envie lev leva levn levb levr mus muile souffle im1 im2 im3 im4 im5 im6 im7 im8 phn usine fluxb nj jt jv jage'.split()], '# ateliers d’avant la 1.11 : la ville copie un sixième de la cadence au lieu de la moitié, le boost Ateliers fait le reste', *[f'execute unless score #ate arc matches 1 run scoreboard players operation #im{a} arc /= #3 arc' for a in range(1, 9)], 'scoreboard players set #ate arc 1', 'function archipel:levain/faim', 'function archipel:elan/charger', 'execute unless score #style arc matches 1.. run scoreboard players set #style arc 1',
        'bossbar add archipel:express "Commande express"', f'bossbar set archipel:express max {K.XP_DUREE}', 'bossbar set archipel:express color red', 'bossbar set archipel:express players',
        *[f'data modify storage archipel:db costs.b{i+1} set value {json.dumps(b[3])}' for i, b in enumerate(K.BOOSTS)], *[f'data modify storage archipel:db jalons.b{i+1} set value {J([jalon(i + 1, l) for l in range(len(b[3]))])}' for i, b in enumerate(K.BOOSTS)],
        'bossbar add archipel:quete "Archipel"', 'bossbar set archipel:quete max 100', 'bossbar set archipel:quete color yellow', 'bossbar set archipel:quete style notched_10',
        'execute unless score #init arc matches 1 run function archipel:init/debut', 'execute if score #pret arc matches 1 run function archipel:quete/afficher', 'execute if score #pret arc matches 1 run function archipel:boutique/rafraichir', 'execute if score #pret arc matches 1 if score #chantier arc matches 0 run function archipel:init/troncons'])
    p.fn('init/debut', ['scoreboard players set #init arc 1', 'scoreboard players set #pret arc 0', *[f'scoreboard players set #{v} arc 0' for v in 'coins stage bati contrats chantier etape t b1 b2 b3 b4 b5 b6 b7 b8 pop p1 p2 p3 min'.split()],
        *fc, 'gamerule spawnRadius 0', 'gamerule randomTickSpeed 3', f'setworldspawn 0 {G+1} 0 -90'])
    p.fn('init/attente', [f'execute unless loaded {x} {G} {z} run return 0' for x, z in chunks] + ['scoreboard players set #pret arc 2', 'schedule function archipel:init/ile 1t', 'schedule function archipel:init/sous_sol 3t', 'schedule function archipel:init/ville 5t',
        'schedule function archipel:init/vierge 10t', 'schedule function archipel:init/deco 25t', 'schedule function archipel:init/fini 35t'])
    for v, fin, rows in ((v, '' if v == 's' else '_' + v, p.firsts[v][1]) for v in VILLES):
        vierge = sorted((f for f in p.files if f'/chantier/{v}0/' in f and int(f.split('/')[-1].split('.')[0]) > 1), key=lambda f: int(f.split('/')[-1].split('.')[0]))
        p.fn('init/vierge' + fin, [f"function archipel:{f[len('data/archipel/function/'):-len('.mcfunction')]}" for f in vierge] + [f'forceload remove {a} {z} {b} {z}' for a, z, b in rows])
    # le sable naturel du fond marin s'effondre sous l'île neuve : ses débris remonteraient à la surface
    p.fn('init/nettoyer', ['kill @e[type=falling_block]', 'kill @e[type=item,nbt={Item:{id:"minecraft:sand"}}]', 'kill @e[type=item,nbt={Item:{id:"minecraft:gravel"}}]', 'kill @e[type=item,nbt={Item:{id:"minecraft:kelp"}}]'])
    p.fn('init/fini', ['gamerule commandModificationBlockLimit 32768', 'function archipel:init/nettoyer', 'schedule function archipel:init/nettoyer 3s', 'schedule function archipel:init/nettoyer 12s append', 'scoreboard players set #pret arc 1', 'function archipel:quete/demarrer', 'function archipel:boutique/rafraichir', 'time set day', 'execute as @a[tag=arc.attente] run function archipel:joueur/debarquer'])
    p.fn('tick', ['execute if score #pret arc matches 0 run function archipel:init/attente', 'execute as @a[tag=!arc.vu] run function archipel:joueur/nouveau',
        'execute unless score #pret arc matches 1 run return 0',
        'execute as @e[type=interaction,tag=arc.shop] if data entity @s interaction run function archipel:boutique/clic',
        f'execute in minecraft:overworld as @a[x=-400,y=-64,z=-400,dx=800,dy=500,dz=800,gamemode=!spectator,gamemode=!creative] at @s positioned 0.5 ~ 0.5 unless entity @s[distance=..{LIMIT}] run function archipel:joueur/courant',
        'execute as @a[scores={ile=1..}] run function archipel:joueur/retour', 'execute as @a[scores={livre=1..}] run function archipel:joueur/livre',
        'scoreboard players add #t arc 1', 'scoreboard players operation #m arc = #t arc', 'scoreboard players operation #m arc %= #5 arc',
        'execute if score #chantier arc matches 1 if score #m arc matches 0 run function archipel:chantier/etape', 'execute if score #t arc matches 20.. run function archipel:seconde'])
    # joueurs
    p.fn('joueur/nouveau', ['tag @s add arc.vu', 'execute if entity @s[gamemode=creative] run tag @s add arc.creatif', 'tag @s add arc.attente',
        'execute if score #pret arc matches 1 run return run function archipel:joueur/debarquer', 'gamemode spectator @s', f'tp @s 0 {G+40} 0 -90 30', 'title @s times 10 200 20', 'title @s title "Archipel"', 'title @s subtitle "Les îles émergent de l’océan…"'])
    book = ','.join("'" + J({'text': t}).replace('\\n', '\\\\n') + "'" for t in K.GUIDE)
    p.fn('joueur/debarquer', ['tag @s remove arc.attente', 'execute if entity @s[tag=!arc.creatif] run gamemode survival @s', 'execute if entity @s[tag=arc.creatif] run gamemode creative @s',
        f'execute in minecraft:overworld run tp @s 0.5 {G+1} 0.5 -90 0', f'spawnpoint @s 0 {G+1} 0 -90', 'title @s times 10 70 20', 'title @s title "Archipel"', 'title @s subtitle "Nourris l’île d’en face. Fais-la entrer dans l’Histoire."',
        f'give @s written_book[written_book_content={{title:"Guide de l’Archipel",author:"Le Port",pages:[{book}]}}]', 'give @s bread 16', 'give @s stone_axe', 'give @s stone_pickaxe', 'give @s oak_sapling 4', 'give @s wheat_seeds 16', 'give @s potato 8', 'give @s carrot 8',
        'bossbar set archipel:quete players @a', 'scoreboard players enable @s ile', 'advancement grant @s only archipel:technique/root', 'function archipel:quete/synchro'])
    p.fn('joueur/courant', [f'execute unless entity @s[distance=..{LIMIT + 12}] run return run execute at @s run tp @s 0.5 {G+1} 0.5 -90 0', f'execute at @s facing 0.5 ~ 0.5 rotated ~ 0 run tp @s ^ ^ ^1.2', 'title @s actionbar {"text":"Le courant te ramène vers ton île","color":"aqua"}'])
    p.fn('joueur/retour', ['scoreboard players set @s ile 0', 'scoreboard players enable @s ile', f'execute in minecraft:overworld run tp @s 0.5 {G+1} 0.5 -90 0'])
    # boucle seconde
    barrel = lambda q, n: f"execute unless block {q[0]} {q[1]} {q[2]} barrel run setblock {q[0]} {q[1]} {q[2]} barrel[facing=up]{{CustomName:'{J(n)}'}}"
    p.fn('seconde', ['scoreboard players set #t arc 0', 'execute as @e[type=phantom] run tp @s ~ -300 ~', barrel(QUAY, 'Quai de livraison'), *[barrel(q, 'Quai de la ville (+50 %)') for q in RELAY], barrel(MINE, 'Colis de la ville'),
        f'function archipel:quai/scan {{x:{QUAY[0]},y:{QUAY[1]},z:{QUAY[2]},bonus:100}}', *[f'function archipel:quai/scan {{x:{q[0]},y:{q[1]},z:{q[2]},bonus:150}}' for q in RELAY],
        'execute if score #q2 arc matches 1.. run function archipel:quai/second', 'function archipel:elan/seconde', 'function archipel:levain/seconde', 'function archipel:musee/seconde', 'execute unless score #mine arc matches 1 if entity @a run function archipel:mine/ile', 'execute unless score #phare arc matches 1 if entity @a run function archipel:phare/ile', 'execute unless score #grotte arc matches 1 if score #mine arc matches 1 if score #phare arc matches 1 if entity @a run function archipel:grotte/ile', 'function archipel:joueurs/seconde', 'function archipel:atelier/calcul', 'execute if score #gs arc matches 1 run archipel envie', 'function archipel:quete/verifier', 'bossbar set archipel:quete players @a', 'scoreboard players enable @a ile', 'scoreboard players enable @a livre', 'execute as @a[tag=!arc.sync] run function archipel:quete/synchro', '# parti pendant la création ou une Renaissance : il débarque à son retour', 'execute as @a[tag=arc.attente] run function archipel:joueur/debarquer',
        f'execute as @e[type=#archipel:monstres,{RING}] unless entity @s[x=-78,y=-64,z=-78,dx=156,dy=400,dz=156] run tp @s ~ -300 ~',
        'scoreboard players add #min arc 1', 'execute if score #min arc matches 60.. run function archipel:minute', 'function archipel:express/seconde', 'function archipel:arbre/seconde', 'execute as @a[tag=arc.vu,tag=!arc.attente,tag=!arc.kit] run function archipel:joueur/kit', 'execute as @a[tag=arc.vu,tag=!arc.attente,tag=!arc.livre] run function archipel:joueur/livre', 'execute if score #style arc < #age arc run function archipel:style/maj', 'execute as @a run function archipel:pouvoir/joueur', 'function archipel:hud/maj', 'function archipel:chantier/objectif', 'function archipel:boutique/rafraichir',
        *[f'execute if score #bati arc matches {20*a}..{20*a+19} if score #ville arc matches {n} run function archipel:hab/{v}{f}{a}' for a in range(1, 9) for f in ('vie', 'bruit') for n, v in enumerate(VILLES)]])
    p.js('archipel/tags/entity_type/monstres', {'values': ['minecraft:' + c for c in CREATURES]})
    p.js('archipel/tags/block/remplacable', {'values': ['minecraft:' + b for b in 'air cave_air water seagrass tall_seagrass kelp kelp_plant bubble_column'.split()]})
    p.js('archipel/tags/block/terre', {'values': ['minecraft:grass_block', 'minecraft:dirt', 'minecraft:sand']})
    p.js('archipel/tags/block/plage', {'values': ['#archipel:remplacable', 'minecraft:sand']})
    p.fn('minute', ['scoreboard players set #min arc 0', 'function archipel:gout/minute', 'function archipel:levain/minute', 'function archipel:grotte/minute', 'execute if score #b2 arc matches 10.. if score #q2 arc matches 0 run function archipel:quai/ouvrir',
        'scoreboard players operation #coins arc += #at arc', 'execute if score #coins arc matches ..-1 run scoreboard players set #coins arc 2000000000', 'execute if entity @a if score #b7 arc matches 12.. run function archipel:elan/colis', 'execute if entity @a if score #stage arc matches 35.. run function archipel:quete/appetit', 'function archipel:init/grainetier', 'function archipel:init/marchand'])
    style(p); arbre(p)
    # appétit de la ville : la commande fond chaque minute, jamais en dessous du dernier quart atteint
    p.fn('quete/appetit', ['# réputation (étoiles) : un tiers de moins par niveau', 'execute if score #e5 arc matches 3.. run return 0', 'scoreboard players set #q arc 3', 'scoreboard players operation #q arc -= #e5 arc', *[f'execute if score #stage arc matches {s}{".." if s == max(K.APPETIT) else ""} run scoreboard players set #faim arc {v}' for s, v in K.APPETIT.items()], 'scoreboard players operation #faim arc *= #q arc', 'scoreboard players set #mange arc 0',
        *[f'execute if score #n{k} arc matches 1.. if score #p{k} arc < #n{k} arc run function archipel:quete/appetit{k}' for k in (1, 2, 3)],
        'execute if score #mange arc matches 1.. run title @a actionbar ["",{"text":"La ville a mangé ","color":"yellow"},{"score":{"name":"#mange","objective":"arc"},"color":"gold"},{"text":" plats","color":"yellow"}]'])
    for k in (1, 2, 3):
        P, N = f'#p{k} arc', f'#n{k} arc'
        p.fn(f'quete/appetit{k}', ['# perte = max(1, n × faim / 300)', f'scoreboard players operation #v arc = {N}', 'scoreboard players operation #v arc *= #faim arc', 'scoreboard players operation #v arc /= #300 arc', 'execute if score #v arc matches ..0 run scoreboard players set #v arc 1',
            '# palier = quart atteint, arrondi au-dessus', f'scoreboard players operation #q arc = {P}', 'scoreboard players operation #q arc *= #4 arc', f'scoreboard players operation #q arc /= {N}', f'scoreboard players operation #q arc *= {N}', 'scoreboard players add #q arc 3', 'scoreboard players operation #q arc /= #4 arc',
            f'scoreboard players operation #mange arc += {P}', f'scoreboard players operation {P} -= #v arc', f'scoreboard players operation {P} > #q arc', f'scoreboard players operation #mange arc -= {P}'])
    # quais
    p.fn('quai/scan', ['$execute unless data block $(x) $(y) $(z) Items[0] run return 0', '$data modify storage archipel:tmp items set from block $(x) $(y) $(z) Items', '$data modify storage archipel:tmp cur set value {x:$(x),y:$(y),z:$(z)}', '$scoreboard players set #bonus arc $(bonus)',
        'function archipel:quai/mult', 'function archipel:quai/suivant'])
    p.fn('quai/mult', ['# multiplicateur = bonus du quai × (100 + 20 × commerce) / 100', 'scoreboard players operation #mult arc = #b2 arc', 'scoreboard players operation #mult arc *= #20 arc', 'scoreboard players add #mult arc 100', 'scoreboard players operation #mult arc *= #bonus arc', 'scoreboard players operation #mult arc /= #100 arc', 'scoreboard players operation #bonus arc *= #livre arc', 'scoreboard players operation #bonus arc /= #100 arc', 'scoreboard players operation #mult arc += #bonus arc', '# × renommée (étoiles) × combo', 'scoreboard players operation #bonus arc = #e1 arc', 'scoreboard players operation #bonus arc *= #25 arc', 'scoreboard players add #bonus arc 100', 'scoreboard players operation #mult arc *= #bonus arc', 'scoreboard players operation #mult arc /= #100 arc', 'scoreboard players operation #mult arc *= #combo arc', 'scoreboard players operation #mult arc /= #100 arc'])
    p.fn('quai/suivant', ['data modify storage archipel:tmp cur.id set from storage archipel:tmp items[0].id', 'data modify storage archipel:tmp cur.slot set from storage archipel:tmp items[0].Slot',
        'execute store result score #n arc run data get storage archipel:tmp items[0].count', 'function archipel:quai/objet with storage archipel:tmp cur',
        'data remove storage archipel:tmp items[0]', 'execute if data storage archipel:tmp items[0] run function archipel:quai/suivant'])
    p.fn('quai/objet', ['scoreboard players set #prix arc 0', '$execute store result score #prix arc run data get storage archipel:db prices."$(id)"', 'execute if score #prix arc matches 0 run return 0',
        '$item replace block $(x) $(y) $(z) container.$(slot) with minecraft:air', 'scoreboard players set #i arc 0', '$execute store result score #i arc run data get storage archipel:tmp besoin."$(id)"',
        *[f'execute if score #i arc matches {i} run scoreboard players operation #p{i} arc += #n arc' for i in (1, 2, 3)],
        'scoreboard players set #s arc 0', '$execute store result score #s arc run data get storage archipel:db seuils."$(id)"', 'scoreboard players set #pal arc 1', 'execute if score #s arc matches 1.. run function archipel:quai/palier with storage archipel:tmp cur',
        '# prix × quantité × palier × multiplicateur / 100, en deux temps pour ne jamais dépasser 2^31', 'scoreboard players operation #prix arc *= #n arc', 'scoreboard players operation #base arc = #prix arc', 'scoreboard players operation #prix arc *= #pal arc', 'scoreboard players operation #r arc = #prix arc', 'scoreboard players operation #r arc %= #100 arc', 'scoreboard players operation #r arc *= #mult arc', 'scoreboard players operation #r arc /= #100 arc',
        'scoreboard players operation #prix arc /= #100 arc', 'scoreboard players operation #prix arc *= #mult arc', 'scoreboard players operation #prix arc += #r arc', '# × goût de la ville × levain × musée', 'scoreboard players set #k arc 1000', 'execute if score #s arc matches 1.. run function archipel:gout/vente with storage archipel:tmp cur', 'function archipel:quai/bonus', 'function archipel:quai/facteur', 'execute if score #b2 arc matches 20.. run function archipel:quai/jackpot', 'function archipel:elan/vente', 'scoreboard players operation #coins arc += #prix arc', 'execute if score #coins arc matches ..-1 run scoreboard players set #coins arc 2000000000',
        'execute if score #xt arc matches ..0 run return 0', 'scoreboard players set #i arc 0', '$execute store result score #i arc run data get storage archipel:express plats."$(id)"', 'execute if score #i arc matches 1 run function archipel:express/livre'])
    nombre(p); elan(p); rythme(p); renaissance(p); vivant.ventes(p); vivant.levain(p); vivant.musee(p); mine.mine(p); mine.phare(p); grotte.grotte(p)
    # quêtes
    q_text = lambda i, t: ([{'text': f'{city.AGES[i // 5]}, quête {i % 5 + 1}/5\n', 'color': 'gray'}] if i < 40 else [{'text': 'Mégalopole\n', 'color': 'gray'}])
    def commande(items, gain):
        bes = ','.join(f'"{x}":{k+1}' for k, (_, ids, _) in enumerate(items) for x in ids)
        return [*[f'scoreboard players set #n{k} arc {items[k-1][2] if k <= len(items) else 0}' for k in (1, 2, 3)], f'scoreboard players set #gain arc {gain}', f'data modify storage archipel:tmp besoin set value {{{bes}}}',
                *[f'data modify storage archipel:hud l{k} set value "{items[k-1][0] if k <= len(items) else ""}"' for k in (1, 2, 3)]]
    for i, (t, story, icon, items) in enumerate(quests):
        p.fn(f'quete/q{i}', [*commande(items, K.REWARDS[i]), f'bossbar set archipel:quete name {J(t)}',
                f"data modify entity @e[type=text_display,tag=arc.board,limit=1] text set value '{J(['', *q_text(i, t), {'text': t + chr(10), 'color': 'white'}, {'text': story, 'color': 'white'}])}'".replace('\\n', '\\\\n')])
    # villes d'après la Renaissance : leur spécialité s'ajoute à certaines commandes
    for v, C in K.COMMANDES.items():
        p.fn(f'quete/carte{v}', [f'execute if score #qid arc matches {i} run function archipel:quete/carte{v}_{i}' for i in C])
        for i, (items, gain) in C.items(): p.fn(f'quete/carte{v}_{i}', commande(items, gain))
    p.fn('quete/demarrer', ['function archipel:quete/taille', *[f'scoreboard players set #p{k} arc 0' for k in (1, 2, 3)], 'scoreboard players operation #qid arc = #stage arc',
        f'execute if score #stage arc matches 40.. store result score #qid arc run random value 40..{39 + len(K.CONTRACTS)}',
        'scoreboard players operation #b8 arc = #stage arc', 'scoreboard players operation #b8 arc /= #5 arc', 'execute if score #b8 arc matches 8.. run scoreboard players set #b8 arc 7',
        *[f'execute if score #stage arc matches {i} run scoreboard players set #pop arc {n}' for i, n in enumerate(K.POP) if i < 40], f'execute if score #stage arc matches 40 if score #contrats arc matches 0 run scoreboard players set #pop arc {K.POP[40]}',
        *[f'execute if score #stage arc matches {5*a}..{5*a+4} run scoreboard players set #age arc {a+1}' for a in range(8)], 'execute if score #stage arc matches 40.. run scoreboard players set #age arc 8', 'scoreboard players operation #agemax arc > #age arc',
        'function archipel:quete/afficher', 'function archipel:boutique/rafraichir'])
    nj = len(K.JOUEURS)
    p.fn('quete/taille', ['# nouvelle commande : seul le tout premier compte se fait ici, ensuite joueurs/seconde suit le groupe', 'execute if score #nj arc matches 0 if entity @a run function archipel:joueurs/taille', '# aucune part de prime acquise', *[f'scoreboard players set #{v} arc 0' for v in ('gv', 'gf')], 'scoreboard players set #gplein arc -1'])
    p.fn('joueurs/taille', ['execute store result score #nj arc if entity @a', 'scoreboard players set #jt arc 0', *[f'execute if score #nj arc matches {n}{".." if n == nj else ""} run scoreboard players set #taille arc {t}' for n, t in enumerate(K.JOUEURS, 1)], '# seul : part des plats demandés, en %', 'scoreboard players set #part arc 100', f'execute if score #nj arc matches 1 run scoreboard players set #part arc {K.SOLO}'])
    s = 'scoreboard players '; g, d = K.DELAI
    p.fn('joueurs/seconde', ['execute unless score #pret arc matches 1 run return 0', '# quete/afficher vient de remettre la prime pleine (rechargement) : on reprend la prime partagée', 'execute if score #gplein arc = #gain arc run scoreboard players operation #gain arc = #gpart arc', 'execute unless entity @a run return 0', 'execute store result score #nv arc if entity @a', f'execute if score #nv arc = #nj arc run return run {s}set #jt arc 0', '# le compte à rebours repart si le nombre change encore', f'execute unless score #nv arc = #jv arc run {s}set #jt arc 0', s + 'operation #jv arc = #nv arc', s + 'add #jt arc 1', '# première arrivée : tout de suite', 'execute if score #nj arc matches 0 run return run function archipel:joueurs/changer',
        f'execute if score #nv arc > #nj arc if score #jt arc matches {g}.. run return run function archipel:joueurs/changer', f'execute if score #nv arc < #nj arc if score #jt arc matches {d}.. run function archipel:joueurs/changer'])
    p.fn('joueurs/changer', [*[s + f'operation #{a} arc = #{b} arc' for a, b in (('ot', 'taille'), ('op', 'part'), ('on1', 'n1'), ('on2', 'n2'), ('on3', 'n3'), ('og', 'gain'), ('oj', 'nj'))], 'function archipel:joueurs/taille', 'execute if score #ot arc = #taille arc if score #op arc = #part arc run return 0', 'function archipel:quete/afficher',
        '# progression, prime et commande express (generator/mod/Joueurs.java)', 'archipel joueurs', 'execute if score #xt arc matches 1.. run function archipel:express/titre', 'function archipel:hud/maj', 'function archipel:atelier/calcul', 'function archipel:boutique/rafraichir', 'execute if score #oj arc matches 0 run return 0',
        'execute if score #nj arc matches 1 run tellraw @a ' + J(['', {'text': 'Tu es seul sur l’île. ', 'color': 'gold'}, {'text': 'Commande, prix et mine s’ajustent. Ta progression est gardée.', 'color': 'gray'}]),
        'execute if score #nj arc matches 2.. run tellraw @a ' + J(['', {'text': 'Vous êtes ', 'color': 'gold'}, {'score': {'name': '#nj', 'objective': 'arc'}, 'color': 'yellow'}, {'text': ' sur l’île. ', 'color': 'gold'}, {'text': 'Commande, prix et mine s’ajustent. Votre progression est gardée.', 'color': 'gray'}]), 'execute as @a at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 0.7 1.2'])
    scale = lambda v: [f'scoreboard players operation {v} arc *= #neg arc', f'scoreboard players operation {v} arc /= #100 arc']
    p.fn('quete/afficher', ['execute store result storage archipel:tmp q.i int 1 run scoreboard players get #qid arc', 'function archipel:quete/charger with storage archipel:tmp q', *[f'execute if score #ville arc matches {v} run function archipel:quete/carte{v}' for v in K.COMMANDES],
        '# négociation −5 % par niveau, contrats infinis +25 % par contrat', 'scoreboard players operation #neg arc = #b6 arc', 'scoreboard players operation #neg arc *= #5 arc', 'scoreboard players operation #sup arc = #100 arc', 'scoreboard players operation #sup arc -= #neg arc', 'scoreboard players operation #neg arc = #sup arc',
        'scoreboard players operation #sup arc = #contrats arc', 'scoreboard players operation #sup arc *= #25 arc', 'scoreboard players add #sup arc 100', '# bonus de quantité par renaissance, puis nombre de joueurs', 'scoreboard players operation #v arc = #ren arc', f'scoreboard players operation #v arc *= #{K.REN_COMMANDE} arc', 'scoreboard players operation #sup arc += #v arc', 'execute if score #sup arc matches 90001.. run scoreboard players set #sup arc 90000', 'scoreboard players operation #sup arc *= #taille arc', 'scoreboard players operation #sup arc /= #100 arc', 'execute if score #sup arc matches 90001.. run scoreboard players set #sup arc 90000',
        *[l for k in (1, 2, 3) for l in (f'execute if score #n{k} arc matches 1.. run function archipel:quete/ajuste{k}',)],
        '# prime × sup / 100, en deux temps pour rester sous 2^31', 'scoreboard players operation #r arc = #gain arc', 'scoreboard players operation #r arc %= #100 arc', 'scoreboard players operation #r arc *= #sup arc', 'scoreboard players operation #r arc /= #100 arc', 'scoreboard players operation #gain arc /= #100 arc', 'scoreboard players operation #gain arc *= #sup arc', 'scoreboard players operation #gain arc += #r arc', 'scoreboard players reset * arc.hud', 'function archipel:hud/maj'])
    for k in (1, 2, 3):
        p.fn(f'quete/ajuste{k}', [*scale(f'#n{k}'), f'scoreboard players operation #n{k} arc *= #sup arc', f'scoreboard players operation #n{k} arc /= #100 arc', f'scoreboard players operation #n{k} arc *= #part arc', f'scoreboard players add #n{k} arc 99', f'scoreboard players operation #n{k} arc /= #100 arc', f'execute if score #n{k} arc matches ..0 run scoreboard players set #n{k} arc 1'])
    p.fn('quete/reputation', ['execute unless score #pret arc matches 1 run return 0', 'function archipel:quete/afficher', 'function archipel:boutique/rafraichir'])
    p.fn('quete/charger', '$function archipel:quete/q$(i)')
    p.fn('quete/verifier', [*[f'execute if score #p{k} arc < #n{k} arc run return 0' for k in (1, 2, 3)], 'function archipel:quete/reussie'])
    p.fn('quete/reussie', ['scoreboard players operation #coins arc += #gain arc', 'execute if score #coins arc matches ..-1 run scoreboard players set #coins arc 2000000000', 'execute if score #stage arc matches 40.. run return run function archipel:quete/contrat',
        'scoreboard players add #stage arc 1',
        'execute store result storage archipel:tmp f.i int 1 run scoreboard players get #stage arc', 'function archipel:quete/annonce with storage archipel:tmp f', 'execute as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 0.8', 'function archipel:quete/demarrer'])
    p.fn('quete/contrat', ['scoreboard players add #contrats arc 1', 'scoreboard players operation #bon arc = #pop arc', 'scoreboard players operation #bon arc /= #20 arc', 'execute if score #pop arc matches ..1500000000 run scoreboard players operation #pop arc += #bon arc',
        'function archipel:chantier/feux', 'title @a actionbar {"text":"Contrat rempli","color":"green"}', 'function archipel:quete/demarrer'])
    p.fn('quete/annonce', '$function archipel:quete/fin$(i)')
    sync = ['tag @s add arc.sync', 'advancement grant @s only archipel:age1/root', 'advancement grant @s only archipel:livre/root']
    for i in range(1, 41):
        a, k = divmod(i - 1, 5); t = K.QUESTS[i-1][0]; adv = f'archipel:age{a+1}/q{k+1}'
        b = [f'advancement grant @a only {adv}', 'title @a actionbar ' + J([{'text': '+', 'color': 'gold'}, {'score': {'name': '#gain', 'objective': 'arc'}}, ' couronnes'])]
        sync.append(f'execute if score #stage arc matches {i}.. run advancement grant @s only {adv}')
        if k == 4:
            nxt = city.AGES[a+1] if a < 7 else 'Mégalopole infinie'
            b += [f'execute unless score #agemax arc matches {min(8, a + 2)}.. run scoreboard players set #agemax arc {min(8, a + 2)}', 'effect give @a resistance 20 4 true', f'archipel fete {a + 1}', 'title @a times 10 70 20', f'title @a subtitle {J({"text": "La ville s’agrandit" if a < 7 else "Le cercle est refermé", "color": "gray"})}', f'title @a title {J(nxt)}', f'function archipel:cadeau/age{a+1}']
            p.fn(f'cadeau/age{a+1}', [f'give @a {g.replace("*", " ")}' for g in K.GIFTS[a]] + ['tellraw @a ' + J(['', {'text': 'La ville t’offre : ', 'color': 'gold'}, *[c for n, g in enumerate(K.GIFTS[a]) for c in (([{'text': ', ', 'color': 'gray'}] if n else []) + [{'translate': item_key(g.split('*')[0])}, {'text': ' ×' + g.split('*')[1], 'color': 'yellow'}])]]), 'tellraw @a ' + (J({'text': f'Nouvelles fermes à bâtir : {K.SAISONS[a+1][0]}. Le grainetier en vend les graines.', 'color': 'green'}) if a < 7 else J({'text': 'La ville est accomplie. Contrats infinis ouverts, et le marchand propose la Renaissance !', 'color': 'green'})), *(['execute if score #ren arc matches 0 run tellraw @a ' + J(['', {'text': f'Nouveau pouvoir : {K.POUVOIRS[a+1][0]}. ', 'color': 'light_purple'}, {'text': K.POUVOIRS[a+1][1], 'color': 'gray'}])] if a < 7 else []), 'function archipel:init/grainetier'])
            if a < 7: b.append(f'advancement grant @a only archipel:age{a+2}/root'); sync.append(f'execute if score #stage arc matches {i}.. run advancement grant @s only archipel:age{a+2}/root')
        p.fn(f'quete/fin{i}', b)
    for n, i in enumerate(K.livre()): sync.append(f'execute if score #{i} arc.v matches 1.. run advancement grant @s only archipel:livre/r{n}')
    p.fn('quete/synchro', sync)
    # affichage
    p.fn('hud/maj', ['scoreboard players set #pct arc 0', 'scoreboard players set #k arc 0', *[f'execute if score #n{k} arc matches 1.. run function archipel:hud/ligne{k}' for k in (1, 2, 3)],
        'scoreboard players operation #pct arc /= #k arc', 'execute store result bossbar archipel:quete value run scoreboard players get #pct arc',
        *[f'execute store result storage archipel:hud {n} int 1 run scoreboard players get #{n} arc' for n in ('age',)], *[l for n in ('pop', 'debit', 'record', 'seuil', 'at', 'usine') for l in court(f'#{n}', f'archipel:hud {n}')], 'scoreboard players operation #v arc = #combo arc', 'execute store result storage archipel:hud c1 int 0.01 run scoreboard players get #combo arc', 'scoreboard players operation #v arc %= #100 arc', 'execute store result storage archipel:hud c2 int 0.1 run scoreboard players get #v arc',
        'function archipel:hud/combo with storage archipel:hud', 'function archipel:hud/tete with storage archipel:hud', '# envie du moment et ateliers de la ville', 'scoreboard players operation #v arc = #envie arc', 'execute store result storage archipel:hud e1 int 0.001 run scoreboard players get #v arc', 'scoreboard players operation #v arc %= #1000 arc', 'execute store result storage archipel:hud e2 int 0.01 run scoreboard players get #v arc', 'execute if score #envie arc matches ..1099 run scoreboard players reset h5 arc.hud', 'execute if score #envie arc matches 1100.. run function archipel:hud/envie with storage archipel:hud', 'execute if score #at arc matches ..0 run scoreboard players reset h6 arc.hud', 'execute if score #at arc matches 1.. run function archipel:hud/atelier with storage archipel:hud'])
    p.fn('hud/envie', ['scoreboard players set h5 arc.hud 7', '$scoreboard players display name h5 arc.hud ' + J(['', {'text': 'Envie : ', 'color': 'white'}, {'translate': '$(envie)', 'color': 'white'}]), '$scoreboard players display numberformat h5 arc.hud fixed ' + J({'text': '×$(e1),$(e2)', 'color': 'green'})])
    p.fn('hud/atelier', ['scoreboard players set h6 arc.hud 6', 'scoreboard players display name h6 arc.hud ' + J({'text': 'La ville cuisine', 'color': 'white'}), '$scoreboard players display numberformat h6 arc.hud fixed ' + J({'text': '+$(at)/min', 'color': 'gold'})])
    p.fn('hud/tete', [l for n, (lab, val, c) in enumerate([('Ventes par minute', '$(debit)', 'gold'), ('Record', '$(record)', 'gray'), ('$(cn)', '×$(c1),$(c2)', 'light_purple'), ('Habitants', '$(pop)', 'yellow'), ('Âge', '$(age)/8', 'yellow')]) for l in
        (f'scoreboard players set h{n} arc.hud {12-n}', f'{"$" if "$" in lab else ""}scoreboard players display name h{n} arc.hud {J({"text": lab, "color": "white"})}', f'$scoreboard players display numberformat h{n} arc.hud fixed {J({"text": val, "color": c})}')])
    p.fn('hud/combo', '$data modify storage archipel:hud cn set value "Combo $(usine)/$(seuil)"')
    for k in (1, 2, 3):
        p.fn(f'hud/ligne{k}', ['scoreboard players add #k arc 1', f'scoreboard players operation #v arc = #p{k} arc', f'scoreboard players operation #v arc < #n{k} arc', f'execute store result storage archipel:hud p{k} int 1 run scoreboard players get #v arc', f'execute store result storage archipel:hud n{k} int 1 run scoreboard players get #n{k} arc',
            'scoreboard players operation #v arc *= #100 arc', f'scoreboard players operation #v arc /= #n{k} arc', 'scoreboard players operation #pct arc += #v arc', f'function archipel:hud/ligne{k}b with storage archipel:hud'])
        p.fn(f'hud/ligne{k}b', [f'scoreboard players set q{k} arc.hud {5-k}', f'$scoreboard players display name q{k} arc.hud {J({"text": f"$(l{k})", "color": "gray"})}', f'$scoreboard players display numberformat q{k} arc.hud fixed {J({"text": f"$(p{k})/$(n{k})", "color": "yellow"})}'])
    # boutique
    p.fn('boutique/clic', ['execute store result storage archipel:tmp b.i int 1 run scoreboard players get @s arc', 'execute on target run function archipel:boutique/acheter with storage archipel:tmp b', 'data remove entity @s interaction'])
    p.fn('boutique/cout', ['$execute store result storage archipel:tmp b.lvl int 1 run scoreboard players get #b$(i) arc', 'scoreboard players set #cout arc 0', 'function archipel:boutique/cout2 with storage archipel:tmp b', '# joueurs, puis remise fidélité (étoiles) ; un prix ne tombe jamais à zéro', 'execute if score #cout arc matches 0 run return 0', 'scoreboard players operation #cout arc *= #taille arc', 'scoreboard players operation #cout arc /= #100 arc', 'scoreboard players operation #v arc = #e4 arc', 'scoreboard players operation #v arc *= #10 arc', 'scoreboard players set #r arc 100', 'scoreboard players operation #r arc -= #v arc', 'scoreboard players operation #cout arc *= #r arc', 'scoreboard players operation #cout arc /= #100 arc',
        '# prix des renaissances, en dernier pour rester sous 2^31', 'scoreboard players operation #r arc = #ren arc', 'execute if score #r arc matches 17.. run scoreboard players set #r arc 16', f'scoreboard players operation #r arc *= #{K.REN_PRIX // 100} arc', 'scoreboard players add #r arc 1', 'scoreboard players operation #cout arc *= #r arc'])
    p.fn('boutique/cout2', '$execute store result score #cout arc run data get storage archipel:db costs.b$(i)[$(lvl)]')
    p.fn('boutique/acheter', ['# ateliers : inutiles tant que la ville n’a rien copié', 'scoreboard players set #v arc 0', '$scoreboard players set #v arc $(i)', 'execute if score #v arc matches 7 if score #at arc matches ..0 run return run title @s actionbar {"text":"Finis d’abord un âge : la ville copiera ton plat vedette","color":"yellow"}', '$data modify storage archipel:tmp b set value {i:$(i)}', 'function archipel:boutique/cout with storage archipel:tmp b',
        'execute if score #cout arc matches 0 run return run title @s actionbar {"text":"Niveau maximum atteint","color":"red"}',
        'execute if score #coins arc < #cout arc run return run title @s actionbar ["",{"text":"Il faut ","color":"red"},{"score":{"name":"#cout","objective":"arc"},"color":"gold"},{"text":" couronnes","color":"red"}]',
        'scoreboard players operation #coins arc -= #cout arc', '$execute unless score #b$(i) arc = #b8 arc run scoreboard players add #b$(i) arc 0', '$function archipel:boost/b$(i)', 'execute at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.4', 'function archipel:boutique/rafraichir', 'function archipel:hud/maj'])
    p.files['data/archipel/function/boutique/acheter.mcfunction'] = b'\n'.join(l for l in p.files['data/archipel/function/boutique/acheter.mcfunction'].split(b'\n') if b'#b8 arc run' not in l)
    after = {1: [f'execute if score #b1 arc matches {l} run function archipel:ile/ext{l}' for l in range(1, 5)] + ['title @a actionbar {"text":"Un îlot surgit de la mer !","color":"green"}'],
             2: [], 3: [f'execute if score #b3 arc matches {l} run gamerule randomTickSpeed {3+3*l}' for l in range(1, 6)], 4: [], 5: [], 6: ['function archipel:quete/afficher'], 7: [],
             8: [f'execute if score #stage arc matches {5*a-5}..{5*a-1 if a < 8 else ""} run loot give @a loot archipel:colis/age{a}' for a in range(1, 9)]}
    for i, j in K.JALONS.items(): after[i] += [f'execute if score #b{i} arc matches {l} run function archipel:boost/jalon{i}_{l}' for l in j]
    for i, a in after.items(): p.fn(f'boost/b{i}', ([f'scoreboard players add #b{i} arc 1'] if i < 8 else []) + a)
    for i, j in K.JALONS.items():
        for l, t in j.items(): p.fn(f'boost/jalon{i}_{l}', ['tellraw @a ' + J(['', {'text': f'{K.BOOSTS[i-1][0]}, niveau {l} : ', 'color': 'light_purple'}, {'text': t, 'color': 'white'}]), 'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 0.7 1.2'] + (['function archipel:quai/ouvrir'] if (i, l) == (2, 10) else []))
    x = SHOP_X[4] + .5; plume = f'@e[type=item_display,x={x},y={G+2.4},z={SHOP_Z+.5},distance=..0.6,limit=1]'
    p.fn('boutique/icone', ['# parties d’avant la 1.11 : la main-d’œuvre montre un rouage, plus une plume', f'execute unless entity {plume} run return 0', f'data modify entity {plume} item.id set value "{K.BOOSTS[4][2]}"', 'scoreboard players set #icone arc 1'])
    p.fn('boutique/rafraichir', ['execute unless score #icone arc matches 1 run function archipel:boutique/icone', *[f'function archipel:boutique/etiquette {{i:{i}}}' for i in range(1, 9)]])
    p.fn('boutique/etiquette', ['$data modify storage archipel:tmp b set value {i:$(i)}', 'function archipel:boutique/cout with storage archipel:tmp b', *court('#cout', 'archipel:tmp b.c'), 'data modify storage archipel:tmp b.k set value "red"', 'data modify storage archipel:tmp b.j set value ""', 'execute if score #cout arc matches 1.. run function archipel:boutique/jalon with storage archipel:tmp b', 'execute if score #coins arc >= #cout arc run data modify storage archipel:tmp b.k set value "green"',
        '$execute if score #cout arc matches 0 run function archipel:boutique/e$(i)max with storage archipel:tmp b', '$execute if score #cout arc matches 1.. run function archipel:boutique/e$(i) with storage archipel:tmp b'])
    p.fn('boutique/jalon', '$data modify storage archipel:tmp b.j set from storage archipel:db jalons.b$(i)[$(lvl)]')
    for i, (t, desc, _, costs) in enumerate(K.BOOSTS, 1):
        for mx in ('', 'max'):
            lv = [{'text': 'Niveau maximum', 'color': 'gray'}] if mx else ([] if i == 8 else [{'text': f'Niveau $(lvl)/{len(costs)}\n', 'color': 'gray'}]) + [{'text': '$(c) couronnes', 'color': '$(k)'}]
            if not mx and i in K.JALONS: lv.insert(0, {'text': '$(j)', 'color': 'light_purple'})
            p.fn(f'boutique/e{i}{mx}', ('$' if '$(' in J(lv) else '') + f"data modify entity @e[type=text_display,tag=arc.l{i},limit=1] text set value '{J(['', {'text': t + chr(10), 'color': 'white'}, {'text': desc + chr(10), 'color': 'gray'}, *lv])}'".replace('\\n', '\\\\n'))


def court(score, cible):
    """Écrit un score en abrégé (9999, 12,3k, 100k, 1,5M, 2Md) dans un stockage."""
    return [f'scoreboard players operation #x arc = {score} arc', 'function archipel:nombre/court', f'data modify storage {cible} set from storage archipel:tmp court']


def nombre(p):
    s = 'scoreboard players '; get = lambda k, v: f'execute store result storage archipel:tmp k.{k} int 1 run scoreboard players get #{v} arc'
    p.fn('nombre/court', ['execute if score #x arc matches ..9999 run return run function archipel:nombre/entier', *[f'execute if score #x arc matches {a}..{b} run return run function archipel:nombre/{u}' for a, b, u in ((10000, 999999, 'k'), (1000000, 999999999, 'm'))], 'function archipel:nombre/md'])
    p.fn('nombre/entier', [get('a', 'x'), 'function archipel:nombre/ecrire0 with storage archipel:tmp k'])
    for f, d, u in (('k', 1000, 'k'), ('m', 10**6, 'M'), ('md', 10**9, 'Md')):
        p.fn(f'nombre/{f}', [f'data modify storage archipel:tmp k.u set value "{u}"', s + 'operation #y arc = #x arc', s + f'operation #y arc /= #{d} arc', s + 'operation #x arc %= ' + f'#{d} arc', s + f'operation #x arc /= #{d // 10} arc', get('a', 'y'), get('b', 'x'),
            'execute if score #y arc matches ..99 if score #x arc matches 1.. run return run function archipel:nombre/ecrire2 with storage archipel:tmp k', 'function archipel:nombre/ecrire1 with storage archipel:tmp k'])
    for n, t in enumerate(('$(a)', '$(a)$(u)', '$(a),$(b)$(u)')): p.fn(f'nombre/ecrire{n}', f'$data modify storage archipel:tmp court set value "{t}"')


def jalon(i, l):
    """Prochain effet d'un boost de niveau l, pour son étiquette."""
    n = next((k for k in sorted(K.JALONS.get(i, ())) if k > l), None); return f'Niv. {n} : {K.JALONS[i][n]}\\\\n' if n else ''


nb = lambda n: f'{n:,}'.replace(',', ' ')
PONTS = {}


def elan(p):
    """Paliers de production, livre de recettes, commandes express."""
    p.fn('quai/palier', ['$data modify storage archipel:tmp cur.r set from storage archipel:db livre."$(id)"', '$execute unless score #$(id) arc.v matches 1.. run function archipel:quai/decouverte with storage archipel:tmp cur',
        '$scoreboard players add #$(id) arc.p 0', '$scoreboard players operation #$(id) arc.v += #n arc', '$scoreboard players operation #u arc = #$(id) arc.v',
        *[l for m in (2, 4, 8) for l in (f'execute if score #u arc >= #s arc run scoreboard players set #pal arc {m}', 'scoreboard players operation #s arc *= #8 arc')],
        '$execute if score #pal arc matches 2.. if score #pal arc > #$(id) arc.p run function archipel:quai/monte with storage archipel:tmp cur'])
    p.fn('quai/decouverte', ['scoreboard players add #livre arc 1', '$scoreboard players set #$(id) arc.v 0', 'advancement grant @a only archipel:livre/root', '$advancement grant @a only archipel:livre/r$(r)', '$function archipel:livre/r$(r)'])
    p.fn('quai/monte', ['$scoreboard players operation #$(id) arc.p = #pal arc', '$function archipel:livre/p$(r)', 'execute as @a at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.2'])
    nom = lambda i: {'translate': item_key(i), 'color': 'yellow'}; sc = lambda n: {'score': {'name': n, 'objective': 'arc'}, 'color': 'gold'}; L = K.livre()
    for n, i in enumerate(L):
        p.fn(f'livre/r{n}', 'tellraw @a ' + J(['', {'text': 'Nouvelle recette : ', 'color': 'green'}, nom(i), {'text': ' (', 'color': 'gray'}, sc('#livre'), {'text': f'/{len(L)}). Ventes +', 'color': 'gray'}, sc('#livre'), {'text': ' %', 'color': 'gray'}]))
        p.fn(f'livre/p{n}', 'tellraw @a ' + J(['', {'text': 'Palier atteint : ', 'color': 'gold'}, nom(i), {'text': ' se vend maintenant ×', 'color': 'gray'}, sc('#pal')]))
    # express
    p.fn('express/seconde', ['execute unless entity @a run return 0', 'execute if score #xt arc matches 1.. run return run function archipel:express/decompte', 'execute if score #stage arc matches ..1 run return 0',
        'scoreboard players add #xw arc 1', f'execute if score #xw arc matches {K.XP_ATTENTE}.. run return run function archipel:express/lancer', f'execute if score #b6 arc matches 5.. if score #xw arc matches {K.XP_ATTENTE // 2}.. run function archipel:express/lancer'])
    p.fn('express/lancer', ['scoreboard players set #xw arc 0', 'execute store result score #r arc run random value 1..8', 'scoreboard players operation #xi arc = #stage arc', 'scoreboard players operation #xi arc -= #r arc', 'execute if score #xi arc matches ..-1 run scoreboard players set #xi arc 0',
        'execute store result storage archipel:express i int 1 run scoreboard players get #xi arc', 'function archipel:express/charger with storage archipel:express',
        *[l for k in 'qg' for l in (f'scoreboard players operation #x{k} arc *= #taille arc', f'scoreboard players operation #x{k} arc /= #100 arc')], 'scoreboard players operation #xq arc *= #part arc', 'scoreboard players add #xq arc 99', 'scoreboard players operation #xq arc /= #100 arc', '# pouvoir de l’âge 7 : prime doublée', 'execute if score #agemax arc matches 7.. run scoreboard players operation #xg arc *= #2 arc', f'scoreboard players set #xt arc {K.XP_DUREE}', '# plats et prime au plein tarif, rien d’acquis : voir Joueurs.java', 'scoreboard players operation #xo arc = #xq arc', 'scoreboard players operation #xp arc = #xg arc', 'scoreboard players set #xv arc 0', 'scoreboard players set #xf arc 0', f'bossbar set archipel:express value {K.XP_DUREE}', 'bossbar set archipel:express players @a', 'function archipel:express/titre',
        'execute as @a at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 1', 'title @a actionbar {"text":"Commande express !","color":"red"}'])
    p.fn('express/charger', '$function archipel:express/c$(i)')
    for i in range(40):
        t, ids, q, g = K.express(i)
        p.fn(f'express/c{i}', [f'scoreboard players set #xq arc {q}', f'scoreboard players set #xg arc {g}', 'data modify storage archipel:express plats set value {' + ','.join(f'"{x}":1' for x in ids) + '}', f'data modify storage archipel:express nom set value "{t}"'])
    p.fn('express/titre', ['execute store result storage archipel:express q int 1 run scoreboard players get #xq arc', 'execute store result storage archipel:express g int 1 run scoreboard players get #xg arc', 'function archipel:express/titre2 with storage archipel:express'])
    p.fn('express/titre2', '$bossbar set archipel:express name ' + J(['', {'text': 'Express : ', 'color': 'white'}, {'text': '$(nom) ×$(q)', 'color': 'yellow'}, {'text': ' → $(g) couronnes', 'color': 'gold'}]))
    p.fn('express/decompte', ['scoreboard players remove #xt arc 1', 'execute store result bossbar archipel:express value run scoreboard players get #xt arc', 'bossbar set archipel:express players @a',
        'execute if score #xt arc matches 0 run bossbar set archipel:express players', 'execute if score #xt arc matches 0 run title @a actionbar {"text":"Commande express manquée","color":"gray"}'])
    p.fn('express/livre', ['scoreboard players operation #xq arc -= #n arc', 'execute if score #xq arc matches 1.. run return run function archipel:express/titre', 'scoreboard players set #xt arc 0', 'scoreboard players add #xok arc 1', 'scoreboard players operation #coins arc += #xg arc', 'execute if score #coins arc matches ..-1 run scoreboard players set #coins arc 2000000000', 'bossbar set archipel:express players',
        'tellraw @a ' + J(['', {'text': 'Commande express livrée : +', 'color': 'green'}, sc('#xg'), {'text': ' couronnes', 'color': 'green'}]), 'execute as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2'])
    # pouvoirs : réappliqués chaque seconde, ils survivent à la mort et aux nouveaux joueurs
    at = lambda age, a, v, op='add_value': f'execute if score #agemax arc matches {age}.. run attribute @s {a} modifier add archipel:pouvoir{age} {v} {op}'
    zone = f'execute if score #agemax arc matches %d.. if entity @s[x=-78,y={G-60},z=-78,dx=156,dy=200,dz=156] run effect give @s %s true'
    p.fn('pouvoir/joueur', [at(1, 'minecraft:generic.movement_speed', .2, 'add_multiplied_base'), at(2, 'minecraft:generic.step_height', .5), zone % (3, 'saturation 1 0'), at(4, 'minecraft:player.block_interaction_range', 3),
        at(5, 'minecraft:player.block_break_speed', 1), zone % (6, 'night_vision 20 0'), at(8, 'neoforge:creative_flight', 1)])


def rythme(p):
    """Compteur de ventes par minute, combo, effets des boosts à paliers, bilan d'âge."""
    s = 'scoreboard players '; son = lambda n, v=1, h=1: f'execute as @a at @s run playsound minecraft:{n} master @s ~ ~ ~ {v} {h}'
    p.fn('elan/charger', ['execute unless score #combo arc matches 100.. run scoreboard players set #combo arc 100', 'execute unless score #taille arc matches 1.. run scoreboard players set #taille arc 100', 'execute unless score #part arc matches 1.. run scoreboard players set #part arc 100', '# avant la 1.13 : ateliers et durée d’âge ramenés à un joueur', *[f'execute unless score #jm arc matches 1 run scoreboard players operation #im{a} arc {o}' for a in range(1, 9) for o in ('*= #100 arc', '/= #taille arc')], 'execute unless score #jm arc matches 1 run scoreboard players operation #jage arc = #tage arc', 'execute unless score #jm arc matches 1 run scoreboard players operation #jage arc *= #taille arc', s + 'set #jm arc 1', s + 'operation #agemax arc > #age arc',
        'execute unless data storage archipel:db ville run data modify storage archipel:db ville set value "s"', 'execute unless data storage archipel:debit l[59] run function archipel:elan/vider', 'execute unless data storage archipel:debit b[59] run function archipel:elan/vider',
        '# monde d’avant la 1.6 : le premier bilan part d’aujourd’hui', 'execute unless score #v16 arc matches 1 run function archipel:elan/bilan', 'scoreboard players set #v16 arc 1'])
    p.fn('elan/vider', ['data modify storage archipel:debit l set value [' + ','.join('0' * 60) + ']', 'data modify storage archipel:debit b set from storage archipel:debit l', *[s + f'set #{v} arc 0' for v in ('debit', 'flux', 'usine', 'fluxb')]])
    p.fn('elan/bilan', [s + f'set #{v} arc 0' for v in ('tage', 'vage', 'gage', 'jage')] + [s + f'operation #{i} arc.a = #{i} arc.v' for i in K.livre()])
    # chaque vente nourrit le compteur (plafonné : 60 secondes tiennent dans un entier)
    p.fn('elan/vente', ['# le combo compte les ventes au prix de base', s + 'operation #r arc = #base arc', 'execute if score #r arc matches 30000000.. run scoreboard players set #r arc 30000000', s + 'operation #fluxb arc += #r arc', 'execute if score #fluxb arc matches 30000000.. run scoreboard players set #fluxb arc 30000000', s + 'operation #vage arc += #n arc', s + 'operation #vren arc += #n arc', s + 'operation #gren arc += #prix arc', 'execute if score #gren arc matches ..-1 run scoreboard players set #gren arc 2000000000', s + 'operation #gage arc += #prix arc', 'execute if score #gage arc matches ..-1 run scoreboard players set #gage arc 2000000000',
        s + 'operation #r arc = #prix arc', 'execute if score #r arc matches 30000000.. run scoreboard players set #r arc 30000000', s + 'operation #flux arc += #r arc', 'execute if score #flux arc matches 30000000.. run scoreboard players set #flux arc 30000000'])
    p.fn('quai/jackpot', ['execute store result score #r arc run random value 1..10', 'execute unless score #r arc matches 1 run return 0', 'execute if score #prix arc matches 666666666.. run scoreboard players set #prix arc 666666666', s + 'operation #prix arc *= #3 arc', 'title @a actionbar {"text":"Vente triplée !","color":"gold"}', son('entity.experience_orb.pickup', .6, .8)])
    p.fn('elan/seconde', ['execute if entity @a run scoreboard players add #tage arc 1', 'execute if entity @a run scoreboard players operation #jage arc += #taille arc', 'execute if entity @a run scoreboard players add #tren arc 1', '# somme glissante des 60 dernières secondes', 'data modify storage archipel:debit l append value 0', 'execute store result storage archipel:debit l[-1] int 1 run scoreboard players get #flux arc', s + 'operation #debit arc += #flux arc',
        'execute store result score #v arc run data get storage archipel:debit l[0]', s + 'operation #debit arc -= #v arc', 'data remove storage archipel:debit l[0]', s + 'set #flux arc 0', 'data modify storage archipel:debit b append value 0', 'execute store result storage archipel:debit b[-1] int 1 run scoreboard players get #fluxb arc', s + 'operation #usine arc += #fluxb arc', 'execute store result score #v arc run data get storage archipel:debit b[0]', s + 'operation #usine arc -= #v arc', 'data remove storage archipel:debit b[0]', s + 'set #fluxb arc 0',
        *[f'execute if score #age arc matches {a} run scoreboard players set #seuil arc {n}' for a, n in enumerate(K.COMBO, 1)], s + 'operation #seuil arc *= #taille arc', s + 'operation #seuil arc /= #100 arc', s + 'operation #seuil arc *= #part arc', s + 'operation #seuil arc /= #100 arc',
        '# combo', s + 'operation #cmax arc = #e3 arc', s + 'operation #cmax arc *= #100 arc', s + 'add #cmax arc 300', '# plafond du moment : 100 + (maximum − 100) × production / seuil', s + 'operation #but arc = #usine arc', s + 'operation #but arc < #seuil arc', s + 'operation #but arc *= #100 arc', s + 'operation #but arc /= #seuil arc', s + 'operation #v arc = #cmax arc', s + 'remove #v arc 100', s + 'operation #but arc *= #v arc', s + 'operation #but arc /= #100 arc', s + 'add #but arc 100', 'execute if score #combo arc < #but arc run function archipel:elan/monte', 'execute if score #combo arc > #but arc run function archipel:elan/baisse',
        '# record : annoncé une fois par élan', 'execute if score #debit arc > #record arc run function archipel:elan/record', s + 'operation #v arc = #debit arc', s + 'operation #v arc *= #2 arc', 'execute if score #debit arc matches ..1000000000 if score #v arc < #record arc run scoreboard players set #elan arc 0'])
    p.fn('elan/monte', ['execute if score #combo arc >= #cmax arc run return 0', s + 'add #ct arc 1', 'execute if score #ct arc matches ..2 run return 0', s + 'set #ct arc 0', s + 'add #combo arc 1', 'execute if score #combo arc < #cmax arc run return 0', 'title @a actionbar {"text":"Combo au maximum !","color":"light_purple"}', son('ui.toast.challenge_complete', .5, 1.4)])
    p.fn('elan/baisse', ['# main-d’œuvre 4 : deux fois moins vite', 'execute if score #b5 arc matches 4.. run ' + s + 'add #combo arc 1', s + 'remove #combo arc 2', s + 'operation #combo arc > #but arc', s + 'set #ct arc 0'])
    p.fn('elan/record', ['execute if score #record arc matches 100.. unless score #elan arc matches 1 run function archipel:elan/fier', s + 'operation #record arc = #debit arc', s + 'set #elan arc 1'])
    p.fn('elan/fier', ['title @a actionbar {"text":"Nouveau record de ventes !","color":"gold"}', son('block.note_block.chime', 1, 1.6)])
    p.fn('elan/colis', [s + 'add #colis arc 1', 'execute if score #colis arc matches ..9 run return 0', s + 'set #colis arc 0', *[f'execute if score #age arc matches {a} run loot insert {MINE[0]} {MINE[1]} {MINE[2]} loot archipel:colis/age{a}' for a in range(1, 9)],
        'tellraw @a {"text":"La ville a déposé un colis dans son tonneau, près de la boutique.","color":"green"}'])
    # second tonneau : la première case libre du quai, jamais à la place d'une construction
    lieux = [(30, -1), (31, 0), (31, -1), (28, -1), (28, 1), (31, 1), (28, 0), (27, -1)]; y = G + 1
    p.fn('quai/ouvrir', ['execute if score #q2 arc matches 1.. run return 0'] + [f'execute if score #q2 arc matches 0 if block {x} {y} {z} #archipel:remplacable run scoreboard players set #q2 arc {n}' for n, (x, z) in enumerate(lieux, 1)] + ['execute if score #q2 arc matches 0 run tellraw @a {"text":"Libère une case autour du tonneau du quai pour le second.","color":"yellow"}'])
    p.fn('quai/second', [l for n, (x, z) in enumerate(lieux, 1) for l in (f'execute if score #q2 arc matches {n} if block {x} {y} {z} #archipel:remplacable run setblock {x} {y} {z} barrel[facing=up]{{CustomName:\'"Quai de livraison"\'}}', f'execute if score #q2 arc matches {n} if block {x} {y} {z} barrel run function archipel:quai/scan {{x:{x},y:{y},z:{z},bonus:100}}')])
    p.raw('ages.txt', '\n'.join(city.AGES))


def renaissance(p):
    """Après l'âge 8 : la mer reprend la ville (generator/mod/Renaissance.java), une autre naît, les étoiles restent."""
    s = 'scoreboard players '; L = K.livre()
    nommer = [f'execute if score #ville arc matches {n} run data modify storage archipel:db ville set value "{v}"' for n, v in enumerate(VILLES)]
    p.raw('etoiles.txt', ''.join(f'{ic};{n};{d};{",".join(map(str, c))}\n' for n, d, ic, c in K.ETOILES))
    p.raw('effacement.bin', p.mask.tobytes() + struct.pack('>i', len(p.pres)) + b''.join(struct.pack('>hhh', *q) for q in sorted(p.pres)))
    p.fn('renaissance/lancer', ['# étoiles : 10 + 2 par contrat rempli, 20 contrats au plus', s + 'operation #v arc = #contrats arc', 'execute if score #v arc matches 21.. run scoreboard players set #v arc 20', s + 'operation #v arc *= #2 arc', s + 'add #v arc 10', '# musée', s + 'operation #r arc = #mus arc', s + f'operation #r arc *= #{K.VESTIGE} arc', s + 'operation #v arc += #r arc', s + 'operation #etoiles arc += #v arc', s + 'add #ren arc 1', 'archipel vestige',
        s + 'set #pret arc 2', s + 'set #efface arc 1', *[s + f'set #{v} arc 0' for v in 'coins stage bati contrats chantier etape b3 b4 b5 b6 b7 pop p1 p2 p3 min xt xw colis ct elan tren vren gren envie'.split()], 'gamerule randomTickSpeed 3', 'bossbar set archipel:express players', s + 'set #combo arc 100', 'function archipel:elan/vider',
        *[f'execute if score #e2 arc matches {l} run scoreboard players set #coins arc {c}' for l, c in enumerate(K.TRESOR, 1)], s + 'set #b2 arc 0',
        '# paliers à zéro, livre de recettes conservé ; chef étoilé : ×2 gardé, un cinquième du livre par niveau', *[l for n, (i, q) in enumerate(L.items()) for l in (f'execute unless score #{i} arc.p matches 2.. run ' + s + f'set #{i} arc.p 0', f'execute if score #{i} arc.p matches 2.. run ' + s + f'set #{i} arc.p 1',
            f'execute if score #e6 arc matches {5 * n // len(L) + 1}.. if score #{i} arc.p matches 1 run ' + s + f'set #{i} arc.p 2', f'execute if score #{i} arc.v matches 1.. run ' + s + f'set #{i} arc.v 1', f'execute if score #{i} arc.p matches 2 run ' + s + f'set #{i} arc.v {q}', f'execute if score #{i} arc.p matches 1 run ' + s + f'set #{i} arc.p 0', s + f'set #{i} arc.g 1000')], 'function archipel:elan/bilan', '# rien ne quitte l’île : constructions, machines, mine et phare restent',
        s + 'add #ville arc 1', f'execute if score #ville arc matches {len(VILLES)}.. run ' + s + 'set #ville arc 1', s + 'set #cites arc 2', *nommer,
        *[f'advancement revoke @a from archipel:age{a}/root' for a in range(1, 9)], 'title @a times 10 80 20', 'title @a subtitle {"text":"La mer reprend la ville. Une autre va naître.","color":"gray"}', 'title @a title "Renaissance"', 'execute as @a at @s run playsound minecraft:ambient.underwater.enter master @s ~ ~ ~ 1 0.6',
        'tellraw @a ' + J(['', {'text': 'Renaissance ', 'color': 'light_purple'}, {'score': {'name': '#ren', 'objective': 'arc'}, 'color': 'light_purple'}, {'text': ' : +', 'color': 'gray'}, {'score': {'name': '#v', 'objective': 'arc'}, 'color': 'gold'}, {'text': ' étoiles. Dépense-les chez le marchand.', 'color': 'gray'}]), 'archipel effacer'])
    p.fn('renaissance/reprendre', ['schedule clear archipel:renaissance/' + f for f in ('rebatir', 'attendre', 'ville', 'fini')] + [f'schedule clear archipel:init/vierge{f}' for f in [''] + ['_' + v for v in VILLES[1:]]] + ['archipel effacer'])
    # partie d'avant la 1.10 déjà dans sa deuxième ville : on la rebâtit dans la nouvelle, sans toucher aux quêtes
    p.fn('renaissance/refonte', ['execute if score #cites arc matches 2 run return 0', s + 'set #cites arc 2', 'execute unless score #ville arc matches 1 run return 0', *nommer, s + 'set #refonte arc 1', *[s + f'set #{q} arc 0' for q in ('bati', 'chantier', 'etape')], s + 'set #pret arc 2', s + 'set #efface arc 1', 'archipel effacer'])
    p.fn('renaissance/rebatir', ['kill @e[type=allay,tag=arc.drone]', 'kill @e[type=villager,tag=arc.hab]', *[f'execute if score #ville arc matches {n} run function archipel:chantier/{v}0/0' for n, v in enumerate(VILLES)], s + 'set #etape arc 0', 'schedule function archipel:renaissance/attendre 5t'])
    for v in VILLES:
        fin = '' if v == 's' else '_' + v; p.fn('renaissance/pret' + fin, [f'execute unless loaded {x*16+8} {G} {z*16+8} run return run schedule function archipel:renaissance/attendre 5t' for x, z in p.firsts[v][0]] + ['function archipel:init/ville' + fin, f'schedule function archipel:init/vierge{fin} 5t', 'schedule function archipel:renaissance/fini 20t'])
    p.fn('renaissance/attendre', [f"execute if score #ville arc matches {n} run function archipel:renaissance/pret{'' if v == 's' else '_' + v}" for n, v in enumerate(VILLES)])
    nom_de = lambda i: {'translate': item_key(i.split('*')[0])}
    for n, (plats, dons, ferme, _) in enumerate(cartes.VILLES, 1):
        p.fn(f'renaissance/ferme{n}', [f'give @a {x.replace("*", " ")}' for x in dons] + [s + 'set #troc arc 0', 'function archipel:init/grainetier',
            'tellraw @a ' + J(['', {'text': 'Nouvelle cuisine : ', 'color': 'light_purple'}, *[c for k, i in enumerate(plats) for c in (([{'text': ', ', 'color': 'gray'}] if k else []) + [{**nom_de(i), 'color': 'yellow'}])], {'text': '. Recettes dans ton livre.', 'color': 'gray'}]),
            'tellraw @a ' + J(['', {'text': 'Nouvelle ferme. ', 'color': 'green'}, {'text': ferme + ' De quoi démarrer est dans ton inventaire, le grainetier vend le reste. Poudre d’os : mélangeur chauffé, 8 graines de blé + 1 algue séchée + 250 mB d’eau.', 'color': 'gray'}])])
    p.fn('renaissance/fini', ['function archipel:init/troncons', s + 'set #efface arc 0', s + 'set #etape arc 0', s + 'set #pret arc 1', *[f'execute if score #ville arc matches {n} run function archipel:renaissance/ferme{n}' for n in K.COMMANDES], 'execute if score #refonte arc matches 1 run function archipel:quete/afficher', 'execute if score #refonte arc matches 1 run function archipel:boutique/rafraichir', 'execute if score #refonte arc matches 1 run return run ' + s + 'set #refonte arc 0', 'function archipel:quete/demarrer', 'function archipel:boutique/rafraichir', 'execute as @a run function archipel:quete/synchro', 'execute as @a[tag=arc.attente] run function archipel:joueur/debarquer',
        'title @a times 10 90 20', 'title @a subtitle {"text":"Une nouvelle tribu débarque. Elle a faim.","color":"gray"}', 'title @a title "Préhistoire"',
        *[f'execute if score #ville arc matches {n} run {c}' for n, t in enumerate(futur.THEMES, 1) for c in ('title @a subtitle ' + J({'text': t.mot, 'color': 'gray'}), 'title @a title ' + J({'text': t.nom, 'color': 'aqua'}),
            'tellraw @a ' + J(['', {'text': t.nom, 'color': 'aqua'}, {'text': ' : elle se souvient du futur et y entrera dès l’âge ', 'color': 'gray'}, {'text': f'{t.fut + 1}. {city.AGES[t.fut]}', 'color': 'gold'}, {'text': '.', 'color': 'gray'}]))], 'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s'])


def arbre(p):
    """Arbre automatique : toutes les 20 s il pousse, reste une seconde, tombe, et son bois va dans le tonneau.
    Un plant seul de chêne noir ne pousse jamais de lui-même : seule cette horloge le fait grandir."""
    x, z = ARBRE; y = G + 1; bar = f'{x} {y} {z-2}'
    tronc = [(x, y + i, z) for i in range(5)]
    feu = [(x + i, y + h, z + k) for h in (3, 4) for i in (-1, 0, 1) for k in (-1, 0, 1) if i or k] + [(x, y + 5, z)] + [(x + i, y + 5, z + k) for i, k in ((1, 0), (-1, 0), (0, 1), (0, -1))]
    libre = 'replace #archipel:remplacable'; pos = lambda c: '%d %d %d' % c
    p.fn('arbre/seconde', [f'execute unless loaded {x} {G} {z} run return 0', 'execute unless entity @a run return 0', 'execute unless score #arbre arc matches 1.. run function archipel:arbre/poser',
        'scoreboard players add #arbre arc 1', 'execute if score #arbre arc matches 20 run function archipel:arbre/pousser', 'execute if score #arbre arc matches 21.. run function archipel:arbre/couper'])
    p.fn('arbre/poser', [f'fill {x} {G} {z} {x} {G} {z} rooted_dirt replace #archipel:terrain', f'setblock {bar} barrel[facing=up]{{CustomName:\'"Arbre automatique"\'}} keep', f'setblock {x+1} {y} {z} stonecutter[facing=east] keep',
        sign(x - 1, y, z - 2, 8, ['Arbre', 'automatique', 'Bois dans', 'le tonneau']) + ' keep', f'setblock {pos(tronc[0])} dark_oak_sapling keep', 'scoreboard players set #arbre arc 1'])
    p.fn('arbre/pousser', [f'execute unless block {pos(tronc[0])} dark_oak_sapling run return 0', f'setblock {pos(tronc[0])} dark_oak_log', *[f'fill {pos(c)} {pos(c)} dark_oak_log {libre}' for c in tronc[1:]], *[f'fill {pos(c)} {pos(c)} dark_oak_leaves[persistent=true] {libre}' for c in feu],
        f'particle happy_villager {x} {y+3} {z} 1 1.5 1 0 25', f'playsound minecraft:item.bone_meal.use block @a {x} {y} {z} 0.7 1'])
    p.fn('arbre/couper', ['scoreboard players set #arbre arc 1', f'execute if block {pos(tronc[0])} dark_oak_log run function archipel:arbre/tomber', f'setblock {pos(tronc[0])} dark_oak_sapling keep'])
    p.fn('arbre/tomber', [f'fill {pos(c)} {pos(c)} air replace dark_oak_log' for c in tronc] + [f'fill {pos(c)} {pos(c)} air replace dark_oak_leaves[persistent=true]' for c in feu]
        + [f'execute if block {bar} barrel run loot insert {bar} loot archipel:arbre', f'particle block{{block_state:"minecraft:dark_oak_log"}} {x} {y+2} {z} 0.3 1.5 0.3 0 60', f'particle block{{block_state:"minecraft:dark_oak_leaves"}} {x} {y+4} {z} 1 0.6 1 0 80', f'playsound minecraft:entity.zombie.attack_wooden_door block @a {x} {y} {z} 0.25 1.3', f'playsound minecraft:block.wood.break block @a {x} {y} {z} 1 0.8'])
    p.js('archipel/loot_table/arbre', {'type': 'minecraft:chest', 'pools': [{'rolls': 1, 'entries': [{'type': 'minecraft:item', 'name': 'minecraft:dark_oak_log', 'functions': [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': 5, 'max': 8}}]}]}]})
    p.fn('joueur/livre', ['tag @s add arc.livre', 'scoreboard players set @s livre 0', 'give @s written_book[custom_data={archipel_livre:1b},written_book_content={title:"Livre de recettes",author:"Le Port",pages:[]},lore=[\'{"text":"Toutes les recettes, à jour de tes ventes","color":"gray","italic":false}\']]'])
    p.fn('joueur/kit', ['tag @s add arc.kit'] + [f'give @s {i} {n}' for i, n in K.KIT] + ['tellraw @s ' + J(['', {'text': 'Kit de départ : ', 'color': 'gold'}, {'text': 'une pioche et des torches pour la grotte, une roue à eau, des arbres, des rouages, une meule et des entonnoirs Create.', 'color': 'gray'}])])


def style(p):
    """L'île du port change de matériaux à chaque âge. Seuls les blocs posés par le jeu, encore en place, sont remplacés."""
    SOL, MUR, TOIT, POT, PLACE, ALLEE, CLOT, LUM = range(8); mx, mz = ETAL; b = lambda x, y, z, X, Y, Z, r: ((x, G + y, z), (X, G + Y, Z), r)
    zones = [b(-2, 0, -2, 2, 0, 2, PLACE), b(3, 0, -1, 24, 0, 1, ALLEE), b(-1, 0, -9, 1, 0, -3, ALLEE), b(24, 0, -2, 32, 0, 2, SOL), b(-14, 0, -16, 16, 0, -10, SOL), b(-14, 5, -17, 16, 5, -10, TOIT), b(-14, 1, -16, 16, 4, -16, MUR), b(mx - 2, 0, mz - 1, mx + 2, 0, mz + 2, SOL)]
    zones += [b(x, 1, -10, x, 4, -10, POT) for x in (-14, -5, 5, 16)] + [b(x, 4, -11, x, 4, -11, LUM) for x in (-14, -5, 5, 16)] + [b(x, y, z, x, y, z, r) for x in (26, 32) for z in (-2, 2) for y, r in ((1, CLOT), (2, LUM))]
    zones += [b(x, 1, z, x, 3, z, CLOT) for x in (mx - 2, mx + 2) for z in (mz - 1, mz + 2)] + [b(mx, 3, mz - 1, mx, 3, mz - 1, LUM)]
    pend = {(x, G + 4, -11) for x in (-14, -5, 5, 16)} | {(mx, G + 3, mz - 1)}
    for z in PONTS.values(): zones += z
    for a in range(1, 8):
        out = []
        for lo, hi, r in zones:
            old, new = K.STYLES[a-1][r], K.STYLES[a][r]
            if old == new: continue
            if r == LUM and lo in pend: new += '[facing=down]' if new == 'end_rod' else '[hanging=true]'
            out.append('fill %d %d %d ' % lo + '%d %d %d ' % hi + f'{new} replace {old}')
        p.fn(f'style/a{a+1}', out)
    p.fn('style/maj', [f'execute unless loaded {x} {G} {z} run return 0' for x, z in ((-14, -16), (32, 2), (16, 7))] + [f'execute if score #style arc matches ..{a-1} if score #age arc matches {a}.. run function archipel:style/a{a}' for a in range(2, 9)] + ['scoreboard players operation #style arc = #age arc'])


# --- progrès, butins -------------------------------------------------------
def data(p):
    IMP = {'x': {'trigger': 'minecraft:impossible'}}
    disp = lambda t, d, icon, frame='task', **k: {'icon': {'id': icon}, 'title': {'text': t}, 'description': {'text': d}, 'frame': frame, 'announce_to_chat': False, **k}
    bg = ['dirt', 'mud_bricks', 'sandstone_bottom', 'cobblestone', 'bricks', 'polished_deepslate', 'gray_concrete', 'cyan_concrete']
    icons = ['campfire', 'copper_ingot', 'quartz_pillar', 'iron_sword', 'bookshelf', 'blast_furnace', 'glass', 'beacon']
    for a in range(8):
        p.js(f'archipel/advancement/age{a+1}/root', {'display': disp(f'{a+1}. {city.AGES[a]}', f'Cinq commandes à livrer pour faire évoluer la ville.\nQuantités pour un joueur : ×1,6 à deux, ×2,2 à trois.\nNouvelles fermes : {K.SAISONS[a][0]}.\nPouvoir : {K.POUVOIRS[a][1]}', 'minecraft:' + icons[a], background=f'minecraft:textures/block/{bg[a]}.png', show_toast=False), 'criteria': IMP})
        for k in range(5):
            t, s, icon, items = K.QUESTS[5*a+k]
            d = s + '\n' + '\n'.join(f'• {n} × {q}' for n, _, q in items) + (f'\nLa ville en mange {K.APPETIT[5*a+k]} % par minute.' if 5*a+k in K.APPETIT else '') + (f'\nAprès une Renaissance : la spécialité de la ville en plus.' if 5*a+k in cartes.ETAPES else '') + f'\n→ {K.REWARDS[5*a+k]} couronnes'
            p.js(f'archipel/advancement/age{a+1}/q{k+1}', {'parent': f'archipel:age{a+1}/' + (f'q{k}' if k else 'root'), 'display': disp(t, d, icon, 'challenge' if k == 4 else 'goal'), 'criteria': IMP})
    p.js('archipel/advancement/livre/root', {'display': disp('Livre de recettes', 'Chaque plat vendu pour la première fois rapporte +1 % sur toutes les ventes.', 'farmersdelight:cooking_pot', background='minecraft:textures/block/dark_oak_planks.png', show_toast=False), 'criteria': IMP})
    for n, (i, s) in enumerate(K.livre().items()):
        d = f'{K.PRICES[i]} couronnes pièce\nVentes pour ×2 : {nb(s)}\nPour ×4 : {nb(8*s)}\nPour ×8 : {nb(64*s)}'
        o = disp('', d, i); o['title'] = {'translate': item_key(i)}
        p.js(f'archipel/advancement/livre/r{n}', {'parent': f'archipel:livre/' + (f'r{n-1}' if n % 9 else 'root'), 'display': o, 'criteria': IMP})
    p.js('archipel/advancement/technique/root', {'display': disp('Manuel de l’ingénieur', 'Apprends Create pas à pas et gagne des couronnes.', 'minecraft:crafting_table', background='minecraft:textures/block/andesite.png', show_toast=False), 'criteria': IMP})
    for i, par, t, d, icon, c in K.TECH:
        p.js(f'archipel/advancement/technique/{i}', {'parent': f'archipel:technique/{par or "root"}', 'display': disp(t, f'{d}\n→ {c} couronnes', icon), 'criteria': {'x': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': icon}]}}}, 'rewards': {'function': f'archipel:prime/{c}'}})
        p.fn(f'prime/{c}', [f'scoreboard players add #coins arc {c}', f'title @s actionbar {{"text":"+{c} couronnes","color":"gold"}}'])
    def table(path, kind, pool, rolls, mul=1, sure=None):
        p.js(f'archipel/loot_table/{path}', {'type': f'minecraft:{kind}', 'pools': [{'rolls': n, 'entries': [{'type': 'minecraft:item', 'name': i if ':' in i else 'minecraft:' + i, 'weight': w,
             **({'functions': [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': round(a * mul), 'max': round(b * mul)}}]} if b > 1 else {})} for i, a, b, w in q]} for n, q in ((rolls, pool), *(((1, sure),) if sure else ()))]})
    # un colis contient toujours un lot de semences ; la famille de l'âge en cours sort trois fois plus souvent
    for a in range(1, 9): table(f'colis/age{a}', 'chest', K.CRATE, 1 + (a + 1) // 2, sure=[(o, 1 if 'egg' in o or 'bucket' in o else 2, 1 if 'egg' in o or 'bucket' in o else 4, 3 if g == a - 1 else 1) for g in range(a) for _, o, _ in K.SAISONS[g][1]])


def mod_class(p):
    """Compile le petit mod Java si le serveur NeoForge local est présent, sinon reprend la dernière classe compilée."""
    import glob, os, shutil, subprocess, tempfile, zipfile
    here = os.path.join(os.path.dirname(__file__), 'mod'); src = sorted(glob.glob(os.path.join(here, '**/*.java'), recursive=True))
    # le client d'abord : l'écran du livre de recettes en a besoin
    jars = [j for d in ('server/client/libraries/net/neoforged/neoforge', 'server/client/libraries/net/minecraft/client', 'server/client/libraries/org/lwjgl', 'server/libraries') for j in glob.glob(d + '/**/*.jar', recursive=True)] + [j for m in ('create-*', 'controlify-*', 'dynamic-fps-*') for j in glob.glob(f'server/client/game/mods/{m}.jar')] + glob.glob('server/ftb/*.jar') + glob.glob('server/client/game/mods/architectury-*.jar')
    if len(jars) > 1 and any(not os.path.exists(f[:-4] + 'class') or os.path.getmtime(f) > os.path.getmtime(f[:-4] + 'class') for f in src):
        with tempfile.TemporaryDirectory() as t, tempfile.TemporaryDirectory() as dedans:
            for j in [j for j in jars if os.path.basename(j).startswith('create-')]:                                            # Ponder est rangé dans le jar de Create
                with zipfile.ZipFile(j) as z: jars += [z.extract(n, dedans) for n in z.namelist() if n.startswith('META-INF/jarjar/ponder')]
            subprocess.run(['javac', '-proc:none', '-nowarn', '-d', t, '-cp', ':'.join(jars), *src], check=True)
            for f in glob.glob(os.path.join(here, '**/*.class'), recursive=True): os.remove(f)
            for f in glob.glob(t + '/archipel/**/*.class', recursive=True): shutil.copy(f, os.path.join(here, os.path.relpath(f, t + '/archipel')))
    for f in sorted(glob.glob(os.path.join(here, '**/*.class'), recursive=True)): p.raw('archipel/' + os.path.relpath(f, here), open(f, 'rb').read())
    p.raw('archipel.mixins.json', json.dumps({'required': False, 'package': 'archipel.mixin', 'compatibilityLevel': 'JAVA_21', 'client': ['ControlifyMixin'], 'injectors': {'defaultRequire': 0}}))


def build(version):
    audit.check()                                        # progression faisable, de plus en plus dure
    p = Pack(); p.mask = np.zeros((2 * city.N + 1,) * 2, np.uint8); p.pres = set(); p.firsts = {}; p.etats = {}
    import multiprocessing as mp
    with mp.get_context('fork').Pool(3) as pool:         # les six villes d'après pendant que la première se calcule ici
        autres = pool.map_async(ville_seule, range(len(VILLES) - 1, 0, -1), 1); world(p); states, stats = the_city(p)
        for fichiers, masque, pres, firsts, etats in autres.get(): p.files.update(fichiers); p.mask |= masque; p.pres |= pres; p.firsts.update(firsts); p.etats.update(etats)
    player_island(p); subsoil(p); engine(p); data(p); cuisine.files(p); mod_class(p); p.raw('arbre.txt', quetes_ftb.fichiers()[1]); p.raw('assets/ftbquests/lang/fr_fr.json', json.dumps(quetes_ftb.FRANCAIS, ensure_ascii=False))
    p.raw('pack.mcmeta', json.dumps({'pack': {'pack_format': 48, 'description': 'Archipel'}}))
    p.raw('META-INF/MANIFEST.MF', 'Manifest-Version: 1.0\n')
    p.raw('META-INF/neoforge.mods.toml', f'''modLoader="javafml"
loaderVersion="[4,)"
license="MIT"
[[mods]]
modId="archipel"
version="{version}"
displayName="Archipel"
description="Nourris la ville d'en face, de la Préhistoire au futur."
[[mixins]]
config="archipel.mixins.json"
[[dependencies.archipel]]
modId="create"
type="required"
versionRange="[6,)"
ordering="AFTER"
side="BOTH"
[[dependencies.archipel]]
modId="farmersdelight"
type="required"
versionRange="[1,)"
ordering="AFTER"
side="BOTH"
[[dependencies.archipel]]
modId="createaddition"
type="required"
versionRange="[1,)"
ordering="AFTER"
side="BOTH"
''')
    return p, states, stats
