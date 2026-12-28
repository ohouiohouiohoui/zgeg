"""Génère le contenu du mod « archipel » (datapack 1.21.1 emballé en mod sans code)."""
import json, math, random
from . import city, content as K
from .voxel import structure_bytes

G = 63                 # altitude du sol des îles (la mer s'arrête à y=62)
CX, CZ = 144, 0        # centre de la ville
RADII = [24, 28, 32, 36, 41]
QUAY = (30, G + 1, 0)                                   # tonneau du quai du joueur
RELAY = [(CX - 65, G + 1, -2), (CX - 65, G + 1, 2)]     # tonneaux du quai de la ville (+50 %)
MINE = (14, G + 1, -13)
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
def player_dist(x, z, level):
    a = abs(math.degrees(math.atan2(z, x)))             # l'est reste ouvert : c'est le port
    t = min(1, max(0, (a - 35) / 25)); t = t * t * (3 - 2 * t)
    ang = math.atan2(z, x)
    return RADII[0] + (RADII[level] - RADII[0]) * t + 1.2 * math.sin(3 * ang) + .9 * math.sin(7 * ang + 1) - math.hypot(x, z)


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


def ring_spots(level, n, seed, margin=1.5):
    """n points espacés dans l'anneau de terre ajouté par ce niveau."""
    pts = [(x, z) for x in range(-42, 43) for z in range(-42, 43) if player_dist(x, z, level) > margin and player_dist(x, z, level - 1) < -.5]
    random.Random(seed).shuffle(pts); out = []
    for x, z in pts:
        if len(out) < n and all(abs(x - a) + abs(z - b) > 6 for a, b in out): out.append((x, z))
    assert len(out) == n, (level, len(out))
    return out


def summon_txt(x, y, z, tag, text, scale=1.0, bill='vertical'):
    return (f"summon text_display {x} {y} {z} {{Tags:[\"arc\",\"{tag}\"],billboard:\"{bill}\",line_width:180,text:'{esc(text)}',"
            f"transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[{scale}f,{scale}f,{scale}f]}}}}")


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


# --- île du joueur ---------------------------------------------------------
def player_island(p):
    d = lambda l: (lambda x, z: player_dist(x, z, l))
    p.fn('init/ile', terrain(d(0), 34, 0, 0))
    r = random.Random(4); deco = [f'fillbiome -48 {G-20} -48 47 {G+60} 47 minecraft:plains', f'fillbiome 78 {G-20} -64 207 {G+90} 64 minecraft:plains']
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
    for x in (-14, -7, 0, 7, 16): deco += [f'fill {x} {G+1} -10 {x} {G+4} -10 stripped_dark_oak_log', f'setblock {x} {G+4} -11 lantern[hanging=true]']
    for i, x in enumerate(SHOP_X):
        t, desc, icon, _ = K.BOOSTS[i]; n = i + 1
        deco += [f'setblock {x} {G+1} {SHOP_Z} chiseled_stone_bricks',
                 f'summon item_display {x}.5 {G+2}.45 {SHOP_Z}.5 {{Tags:["arc"],billboard:"vertical",item:{{id:"{icon}",count:1}},item_display:"gui",transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.7f,0.7f,0.7f]}}}}',
                 summon_txt(f'{x}.5', f'{G+2}.95', f'{SHOP_Z}.5', f'arc.l{n}', '…', .55),
                 f'summon interaction {x}.5 {G+1} {SHOP_Z}.5 {{Tags:["arc","arc.shop","arc.b{n}"],width:1.4f,height:2.4f,response:1b}}',
                 f'scoreboard players set @e[type=interaction,tag=arc.b{n}] arc {n}']
    deco += [summon_txt(MINE[0] + .5, MINE[1] + 1.4, MINE[2] + .5, 'arc.t', {'text': 'Mine automatique', 'color': 'gray'}, .7),
             summon_txt(QUAY[0] + .5, QUAY[1] + 1.4, .5, 'arc.t', {'text': 'QUAI\nDépose ici tes livraisons', 'color': 'gold'}, .9),
             summon_txt(RELAY[0][0] + .5, G + 3, .5, 'arc.t', {'text': 'QUAI DE LA VILLE\n+50 % sur chaque vente', 'color': 'aqua'}, 1.2),
             summon_txt(17, G + 3, -5, 'arc.board', '…', 1.1, 'center')]
    for e, x, z in (('cow', -5, -5), ('cow', -7, -4), ('sheep', 6, 6), ('sheep', 8, 5), ('chicken', 4, 9), ('chicken', 5, 9), ('pig', -12, -4), ('pig', -13, -5)):
        deco.append(f'summon {e} {x} {G+1} {z} {{PersistenceRequired:1b}}')
    p.fn('init/deco', deco)
    # extensions
    for l in range(1, 5):
        out = terrain(d(l), 50, 0, 0, prev=d(l - 1)); s = ring_spots(l, 9, l)
        if l == 1:
            out += [f'place feature minecraft:{r.choice(["oak","birch","spruce","fancy_oak"])} {x} {G+1} {z}' for x, z in s]
        elif l == 2:
            for i, (x, z) in enumerate(s):
                if i < 4:
                    out += [f'fill {x} {G+1} {z} {x} {G+5} {z} jungle_log', f'fill {x-1} {G+5} {z-1} {x+1} {G+6} {z+1} jungle_leaves[persistent=true] replace air', f'setblock {x+1} {G+2} {z} cocoa[age=2,facing=west]', f'setblock {x-1} {G+3} {z} cocoa[age=2,facing=east]']
                else: out += [f'setblock {x} {G+1} {z} {"pumpkin" if i % 2 else "melon"}', f'summon {"cow" if i % 2 else "sheep"} {x} {G+2} {z} {{PersistenceRequired:1b}}']
        elif l == 3:
            for i, (x, z) in enumerate(s):
                o = ['iron_ore', 'copper_ore', 'gold_ore', 'create:zinc_ore', 'coal_ore'][i % 5]
                if ':' in o: p.fn('ile/zinc', [f'fill {x} {G+1} {z} {x+1} {G+2} {z+1} {o} replace air']); out.append('function archipel:ile/zinc')
                else: out.append(f'fill {x} {G+1} {z} {x+1} {G+2} {z+1} {o} replace air')
        else:
            for i, (x, z) in enumerate(s):
                if i < 3: out += [f'fill {x-1} {G-1} {z-1} {x+1} {G} {z+1} stone', f'setblock {x} {G} {z} lava']
                elif i < 6: out += [f'fill {x} {G+1} {z} {x} {G+2} {z} budding_amethyst', f'fill {x+1} {G+1} {z} {x+1} {G+1} {z} calcite']
                else: out.append(f'place feature minecraft:cherry {x} {G+1} {z}')
        p.fn(f'ile/ext{l}', out)


# --- ville -----------------------------------------------------------------
def the_city(p):
    p.fn('init/ville', terrain(lambda x, z: city.coast(x, z, city.CITY_R, 2), 72, CX, CZ, top=False))
    prev, stats, states = {}, [], []
    for s, g in enumerate(city.stages()):
        states.append(g)
        diff = {q: b for q, b in g.items() if prev.get(q) != b}
        diff.update({q: 'minecraft:water' if q[1] < 0 else 'minecraft:air' for q in prev if q not in g})
        sl = {}
        for q, b in diff.items(): sl.setdefault(0 if q[1] < 4 else 1 + (q[1] - 4) // 6, {})[q] = b
        ks = sorted(sl)
        for i, k in enumerate(ks):
            mn, data = structure_bytes(sl[k]); p.raw(f'data/archipel/structure/ville/s{s}_{i}.nbt', data)
            xs, zs = [q[0] for q in sl[k]], [q[2] for q in sl[k]]
            mx, mz = CX + (min(xs) + max(xs)) // 2, CZ + (min(zs) + max(zs)) // 2; y = G + min(q[1] for q in sl[k]) + 3
            dx, dz = max(1, (max(xs) - min(xs)) // 4), max(1, (max(zs) - min(zs)) // 4)
            last = i == len(ks) - 1
            p.fn(f'chantier/s{s}/{i}', [f'place template archipel:ville/s{s}_{i} {CX+mn[0]} {G+mn[1]} {CZ+mn[2]}',
                f'particle minecraft:cloud {mx} {y} {mz} {dx} 2 {dz} 0.05 250 force @a[distance=0..]' if s else '',
                f'playsound minecraft:block.anvil.use block @a[x={CX},y={G},z={CZ},distance=..260] {mx} {y} {mz} 6 {0.7 + i * .07:.2f}' if s else '',
                'scoreboard players set #chantier arc 0' if last else f'scoreboard players set #etape arc {i+1}', 'function archipel:chantier/fin' if last and s else ''])
        prev = g; stats.append(len(diff))
    p.fn('chantier/etape', ['execute store result storage archipel:tmp c.s int 1 run scoreboard players get #stage arc', 'execute store result storage archipel:tmp c.k int 1 run scoreboard players get #etape arc',
        'function archipel:chantier/poser with storage archipel:tmp c', f'execute as @e[type=item,x={CX-50},y={G-2},z=-52,dx=102,dy=100,dz=104] unless data entity @s Thrower run kill @s'])
    p.fn('chantier/poser', '$function archipel:chantier/s$(s)/$(k)')
    r = random.Random(1)
    fin = [f'execute as @e[type=item,x={CX-50},y={G-2},z=-52,dx=102,dy=100,dz=104] unless data entity @s Thrower run kill @s',
           'execute store result score #hab arc if entity @e[type=villager,tag=arc.hab]', 'execute if score #hab arc matches ..27 run function archipel:chantier/habitant',
           'scoreboard players operation #m arc = #stage arc', 'scoreboard players operation #m arc %= #5 arc', 'execute if score #m arc matches 0 run function archipel:chantier/nouvel_age']
    p.fn('chantier/fin', fin)
    types = ['savanna', 'desert', 'desert', 'plains', 'plains', 'taiga', 'swamp', 'snow']; jobs = 'butcher fisherman shepherd mason toolsmith librarian cleric armorer'.split()
    p.fn('chantier/habitant', ['execute store result score #r arc run random value 0..7'] + [
        f'execute if score #r arc matches {i} run summon villager {CX+x} {G+1} {z} {{Tags:["arc.hab"],Invulnerable:1b,PersistenceRequired:1b,Offers:{{Recipes:[]}},VillagerData:{{type:"minecraft:{types[i]}",profession:"minecraft:{jobs[i]}",level:5}},Xp:1}}'
        for i, (x, z) in enumerate([(-40, 0), (-20, 0), (20, 0), (40, 0), (0, 40), (0, -40), (0, 20), (0, -20)])])
    fw = [f'summon firework_rocket {CX+r.randint(-40,40)} {G+r.randint(30,60)} {r.randint(-40,40)} {{Life:0,LifeTime:{r.randint(5,40)},FireworksItem:{{id:"minecraft:firework_rocket",count:1,components:{{"minecraft:fireworks":{{flight_duration:2,explosions:[{{shape:"large_ball",colors:[I;{r.choice([16711680,65535,16776960,16711935,65280])}],fade_colors:[I;16777215],has_twinkle:true}}]}}}}}}}}' for _ in range(16)]
    p.fn('chantier/feux', fw)
    vt = [f'execute if score #stage arc matches {5*a}..{5*a+4} as @e[type=villager,tag=arc.hab] run data modify entity @s VillagerData.type set value "minecraft:{types[a]}"' for a in range(8)]
    p.fn('chantier/nouvel_age', vt + ['function archipel:chantier/feux', 'execute if score #stage arc matches 40 run function archipel:chantier/drones',
        'execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s'])
    p.fn('chantier/drones', [f'summon allay {CX+x} {G+20} {z} {{Tags:["arc.drone"],Invulnerable:1b,PersistenceRequired:1b}}' for x, z in ((0, 20), (20, 0), (-20, 0), (0, -20), (30, 30), (-30, 30))])
    return states, stats


# --- moteur ----------------------------------------------------------------
def engine(p):
    fc = [f'forceload add -48 -48 47 47', f'forceload add {CX-80} -64 {CX-1} 63', f'forceload add {CX} -64 {CX+70} 63']
    chunks = [(x, z) for x in range(-48, 48, 16) for z in range(-48, 48, 16)] + [(x, z) for x in range(CX - 80, CX + 71, 16) for z in range(-64, 64, 16)]
    p.js('minecraft/tags/function/load', {'values': ['archipel:load']}); p.js('minecraft/tags/function/tick', {'values': ['archipel:tick']})
    quests = K.QUESTS + K.CONTRACTS
    for t, _, _, it in quests:
        for n, ids, _ in it:
            for i in ids: assert i in K.PRICES, i
    p.fn('load', ['scoreboard objectives add arc dummy', 'scoreboard objectives add arc.hud dummy {"text":"ARCHIPEL","color":"gold","bold":true}', 'scoreboard objectives add ile trigger',
        'scoreboard objectives setdisplay sidebar arc.hud', *[f'scoreboard players set #{n} arc {n}' for n in (5, 20, 25, 50, 100, 150)],
        'data modify storage archipel:db prices set value {' + ','.join(f'"{k}":{v}' for k, v in K.PRICES.items()) + '}',
        *[f'data modify storage archipel:db costs.b{i+1} set value {json.dumps(b[3])}' for i, b in enumerate(K.BOOSTS)],
        'bossbar add archipel:quete "Archipel"', 'bossbar set archipel:quete max 100', 'bossbar set archipel:quete color yellow', 'bossbar set archipel:quete style notched_10',
        'execute unless score #init arc matches 1 run function archipel:init/debut', 'execute if score #pret arc matches 1 run function archipel:quete/afficher', 'execute if score #pret arc matches 1 run function archipel:boutique/rafraichir'])
    p.fn('init/debut', ['scoreboard players set #init arc 1', 'scoreboard players set #pret arc 0', *[f'scoreboard players set #{v} arc 0' for v in 'coins stage contrats chantier etape t b1 b2 b3 b4 b5 b6 b7 b8 pop p1 p2 p3 min'.split()],
        *fc, 'gamerule spawnRadius 0', 'gamerule randomTickSpeed 3', f'setworldspawn 0 {G+1} 0 -90'])
    p.fn('init/attente', [f'execute unless loaded {x} {G} {z} run return 0' for x, z in chunks] + ['scoreboard players set #pret arc 2', 'schedule function archipel:init/ile 1t', 'schedule function archipel:init/ville 5t',
        'schedule function archipel:init/vierge 10t', 'schedule function archipel:init/deco 25t', 'schedule function archipel:init/fini 35t'])
    p.fn('init/vierge', [f[len('data/archipel/function/'):-len('.mcfunction')].join(['function archipel:', '']) for f in sorted(x for x in p.files if '/chantier/s0/' in x)] + ['scoreboard players set #etape arc 0'])
    p.fn('init/fini', ['scoreboard players set #pret arc 1', 'function archipel:quete/demarrer', 'function archipel:boutique/rafraichir', 'time set day', 'execute as @a[tag=arc.attente] run function archipel:joueur/debarquer'])
    p.fn('tick', ['execute if score #pret arc matches 0 run function archipel:init/attente', 'execute as @a[tag=!arc.vu] run function archipel:joueur/nouveau',
        'execute unless score #pret arc matches 1 run return 0',
        'execute as @e[type=interaction,tag=arc.shop] if data entity @s interaction run function archipel:boutique/clic',
        'execute as @a[scores={ile=1..}] run function archipel:joueur/retour',
        'scoreboard players add #t arc 1', 'scoreboard players operation #m arc = #t arc', 'scoreboard players operation #m arc %= #5 arc',
        'execute if score #chantier arc matches 1 if score #m arc matches 0 run function archipel:chantier/etape', 'execute if score #t arc matches 20.. run function archipel:seconde'])
    # joueurs
    p.fn('joueur/nouveau', ['tag @s add arc.vu', 'execute if entity @s[gamemode=creative] run tag @s add arc.creatif', 'tag @s add arc.attente',
        'execute if score #pret arc matches 1 run return run function archipel:joueur/debarquer', 'gamemode spectator @s', f'tp @s 0 {G+40} 0 -90 30', 'title @s times 10 200 20', 'title @s title {"text":"ARCHIPEL","color":"gold","bold":true}', 'title @s subtitle "Les îles émergent de l’océan…"'])
    book = ','.join("'" + J({'text': t}).replace('\\n', '\\\\n') + "'" for t in K.GUIDE)
    p.fn('joueur/debarquer', ['tag @s remove arc.attente', 'execute if entity @s[tag=!arc.creatif] run gamemode survival @s', 'execute if entity @s[tag=arc.creatif] run gamemode creative @s',
        f'execute in minecraft:overworld run tp @s 0.5 {G+1} 0.5 -90 0', f'spawnpoint @s 0 {G+1} 0 -90', 'title @s times 10 70 20', 'title @s title {"text":"ARCHIPEL","color":"gold","bold":true}', 'title @s subtitle "Nourris l’île d’en face. Fais-la entrer dans l’Histoire."',
        f'give @s written_book[written_book_content={{title:"Guide de l’Archipel",author:"Le Port",pages:[{book}]}}]', 'give @s bread 16', 'give @s stone_axe', 'give @s stone_pickaxe', 'give @s oak_sapling 4', 'give @s wheat_seeds 16',
        'bossbar set archipel:quete players @a', 'scoreboard players enable @s ile', 'advancement grant @s only archipel:technique/root', 'function archipel:quete/synchro'])
    p.fn('joueur/retour', ['scoreboard players set @s ile 0', 'scoreboard players enable @s ile', f'execute in minecraft:overworld run tp @s 0.5 {G+1} 0.5 -90 0'])
    # boucle seconde
    barrel = lambda q, n: f"execute unless block {q[0]} {q[1]} {q[2]} barrel run setblock {q[0]} {q[1]} {q[2]} barrel[facing=up]{{CustomName:'{J(n)}'}}"
    p.fn('seconde', ['scoreboard players set #t arc 0', barrel(QUAY, 'Quai de livraison'), *[barrel(q, 'Quai de la ville (+50 %)') for q in RELAY], barrel(MINE, 'Mine automatique'),
        f'function archipel:quai/scan {{x:{QUAY[0]},y:{QUAY[1]},z:{QUAY[2]},bonus:100}}', *[f'function archipel:quai/scan {{x:{q[0]},y:{q[1]},z:{q[2]},bonus:150}}' for q in RELAY],
        'execute if score #chantier arc matches 0 run function archipel:quete/verifier', 'bossbar set archipel:quete players @a', 'scoreboard players enable @a ile', 'execute as @a[tag=!arc.sync] run function archipel:quete/synchro',
        f'execute if score #b5 arc matches 1 run effect give @a[x=-50,y={G-60},z=-50,dx=100,dy=200,dz=100] speed 3 0 true', f'execute if score #b5 arc matches 1.. run effect give @a[x=-50,y={G-60},z=-50,dx=100,dy=200,dz=100] haste 3 0 true',
        f'execute if score #b5 arc matches 2.. run effect give @a[x=-50,y={G-60},z=-50,dx=100,dy=200,dz=100] speed 3 1 true', f'execute if score #b5 arc matches 3 run effect give @a[x=-50,y={G-60},z=-50,dx=100,dy=200,dz=100] haste 3 1 true',
        f'execute as @e[type=#archipel:monstres,x={CX-56},y={G-1},z=-56,dx=112,dy=100,dz=112] run tp @s ~ -300 ~',
        'scoreboard players add #min arc 1', 'execute if score #min arc matches 60.. run function archipel:minute', 'function archipel:hud/maj'])
    p.js('archipel/tags/entity_type/monstres', {'values': ['minecraft:' + c for c in CREATURES]})
    p.js('archipel/tags/block/remplacable', {'values': ['minecraft:' + b for b in 'air cave_air water seagrass tall_seagrass kelp kelp_plant bubble_column'.split()]})
    p.js('archipel/tags/block/plage', {'values': ['#archipel:remplacable', 'minecraft:sand']})
    p.fn('minute', ['scoreboard players set #min arc 0', *[f'execute if score #b4 arc matches {l} run loot insert {MINE[0]} {MINE[1]} {MINE[2]} loot archipel:mine/n{l}' for l in range(1, 9)],
        # impôts : (étape + 1) × niveau × 6
        'scoreboard players operation #imp arc = #stage arc', 'scoreboard players add #imp arc 1', 'scoreboard players operation #imp arc *= #b7 arc', 'scoreboard players operation #imp arc *= #5 arc', 'scoreboard players operation #coins arc += #imp arc'])
    # quais
    p.fn('quai/scan', ['$execute unless data block $(x) $(y) $(z) Items[0] run return 0', '$data modify storage archipel:tmp items set from block $(x) $(y) $(z) Items', '$data modify storage archipel:tmp cur set value {x:$(x),y:$(y),z:$(z)}', '$scoreboard players set #bonus arc $(bonus)',
        '# multiplicateur = bonus du quai × (100 + 20 × commerce) / 100', 'scoreboard players operation #mult arc = #b2 arc', 'scoreboard players operation #mult arc *= #20 arc', 'scoreboard players add #mult arc 100', 'scoreboard players operation #mult arc *= #bonus arc', 'scoreboard players operation #mult arc /= #100 arc', 'function archipel:quai/suivant'])
    p.fn('quai/suivant', ['data modify storage archipel:tmp cur.id set from storage archipel:tmp items[0].id', 'data modify storage archipel:tmp cur.slot set from storage archipel:tmp items[0].Slot',
        'execute store result score #n arc run data get storage archipel:tmp items[0].count', 'function archipel:quai/objet with storage archipel:tmp cur',
        'data remove storage archipel:tmp items[0]', 'execute if data storage archipel:tmp items[0] run function archipel:quai/suivant'])
    p.fn('quai/objet', ['scoreboard players set #prix arc 0', '$execute store result score #prix arc run data get storage archipel:db prices."$(id)"', 'execute if score #prix arc matches 0 run return 0',
        '$item replace block $(x) $(y) $(z) container.$(slot) with minecraft:air', 'scoreboard players set #i arc 0', '$execute store result score #i arc run data get storage archipel:tmp besoin."$(id)"',
        *[f'execute if score #i arc matches {i} run scoreboard players operation #p{i} arc += #n arc' for i in (1, 2, 3)],
        'scoreboard players operation #prix arc *= #n arc', 'scoreboard players operation #prix arc *= #mult arc', 'scoreboard players operation #prix arc /= #100 arc', 'scoreboard players operation #coins arc += #prix arc'])
    # quêtes
    q_text = lambda i, t: ([{'text': f'{city.AGES[i // 5]} — {i % 5 + 1}/5\n', 'color': 'yellow'}] if i < 40 else [{'text': 'Mégalopole\n', 'color': 'aqua'}])
    for i, (t, story, icon, items) in enumerate(quests):
        bes = ','.join(f'"{x}":{k+1}' for k, (_, ids, _) in enumerate(items) for x in ids)
        body = [*[f'scoreboard players set #n{k} arc {items[k-1][2] if k <= len(items) else 0}' for k in (1, 2, 3)], f'scoreboard players set #gain arc {K.REWARDS[i]}', f'data modify storage archipel:tmp besoin set value {{{bes}}}',
                *[f'data modify storage archipel:hud l{k} set value "{items[k-1][0] if k <= len(items) else ""}"' for k in (1, 2, 3)],
                f'bossbar set archipel:quete name {J([{"text": t, "color": "gold", "bold": True}])}',
                f"data modify entity @e[type=text_display,tag=arc.board,limit=1] text set value '{J(['', *q_text(i, t), {'text': t + chr(10), 'color': 'gold', 'bold': True}, {'text': story, 'color': 'white'}])}'".replace('\\n', '\\\\n')]
        p.fn(f'quete/q{i}', body)
    p.fn('quete/demarrer', [*[f'scoreboard players set #p{k} arc 0' for k in (1, 2, 3)], 'scoreboard players operation #qid arc = #stage arc',
        f'execute if score #stage arc matches 40.. store result score #qid arc run random value 40..{39 + len(K.CONTRACTS)}',
        'scoreboard players operation #b8 arc = #stage arc', 'scoreboard players operation #b8 arc /= #5 arc', 'execute if score #b8 arc matches 8.. run scoreboard players set #b8 arc 7',
        *[f'execute if score #stage arc matches {i} run scoreboard players set #pop arc {n}' for i, n in enumerate(K.POP) if i < 40], f'execute if score #stage arc matches 40 if score #contrats arc matches 0 run scoreboard players set #pop arc {K.POP[40]}',
        *[f'execute if score #stage arc matches {5*a}..{5*a+4} run scoreboard players set #age arc {a+1}' for a in range(8)], 'execute if score #stage arc matches 40.. run scoreboard players set #age arc 8',
        'function archipel:quete/afficher', 'function archipel:boutique/rafraichir'])
    scale = lambda v: [f'scoreboard players operation {v} arc *= #neg arc', f'scoreboard players operation {v} arc /= #100 arc']
    p.fn('quete/afficher', ['execute store result storage archipel:tmp q.i int 1 run scoreboard players get #qid arc', 'function archipel:quete/charger with storage archipel:tmp q',
        '# négociation −5 % par niveau, contrats infinis +25 % par contrat', 'scoreboard players operation #neg arc = #b6 arc', 'scoreboard players operation #neg arc *= #5 arc', 'scoreboard players operation #sup arc = #100 arc', 'scoreboard players operation #sup arc -= #neg arc', 'scoreboard players operation #neg arc = #sup arc',
        'scoreboard players operation #sup arc = #contrats arc', 'scoreboard players operation #sup arc *= #25 arc', 'scoreboard players add #sup arc 100',
        *[l for k in (1, 2, 3) for l in (f'execute if score #n{k} arc matches 1.. run function archipel:quete/ajuste{k}',)],
        'scoreboard players operation #gain arc *= #sup arc', 'scoreboard players operation #gain arc /= #100 arc', 'scoreboard players reset * arc.hud', 'function archipel:hud/maj'])
    for k in (1, 2, 3):
        p.fn(f'quete/ajuste{k}', [*scale(f'#n{k}'), f'scoreboard players operation #n{k} arc *= #sup arc', f'scoreboard players operation #n{k} arc /= #100 arc', f'execute if score #n{k} arc matches ..0 run scoreboard players set #n{k} arc 1'])
    p.fn('quete/charger', '$function archipel:quete/q$(i)')
    p.fn('quete/verifier', [*[f'execute if score #p{k} arc < #n{k} arc run return 0' for k in (1, 2, 3)], 'function archipel:quete/reussie'])
    p.fn('quete/reussie', ['scoreboard players operation #coins arc += #gain arc', 'execute if score #stage arc matches 40.. run return run function archipel:quete/contrat',
        'scoreboard players add #stage arc 1', 'scoreboard players set #etape arc 0', 'scoreboard players set #chantier arc 1',
        'execute store result storage archipel:tmp f.i int 1 run scoreboard players get #stage arc', 'function archipel:quete/annonce with storage archipel:tmp f', 'execute as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 0.8', 'function archipel:quete/demarrer'])
    p.fn('quete/contrat', ['scoreboard players add #contrats arc 1', 'scoreboard players operation #bon arc = #pop arc', 'scoreboard players operation #bon arc /= #20 arc', 'execute if score #pop arc matches ..1500000000 run scoreboard players operation #pop arc += #bon arc',
        'function archipel:chantier/feux', 'title @a title {"text":"Contrat rempli !","color":"aqua"}', 'function archipel:quete/demarrer'])
    p.fn('quete/annonce', '$function archipel:quete/fin$(i)')
    sync = ['tag @s add arc.sync', 'advancement grant @s only archipel:age1/root']
    quarters = ['Le quartier sud-ouest', 'Le quartier nord-ouest', 'Le quartier sud-est', 'Le quartier nord-est']
    for i in range(1, 41):
        a, k = divmod(i - 1, 5); t = K.QUESTS[i-1][0]; adv = f'archipel:age{a+1}/q{k+1}'
        b = [f'advancement grant @a only {adv}', f'tellraw @a {J(["", {"text": "✔ " + t, "color": "green", "bold": True}, {"text": f"  +{K.REWARDS[i-1]} couronnes", "color": "gold"}])}', 'title @a times 10 70 20']
        sync.append(f'execute if score #stage arc matches {i}.. run advancement grant @s only {adv}')
        if k == 4:
            nxt = city.AGES[a+1] if a < 7 else 'Mégalopole infinie'
            b += [f'title @a subtitle {J({"text": "La ville a achevé : " + city.AGES[a], "color": "yellow"})}', f'title @a title {J({"text": nxt, "color": "gold", "bold": True})}', f'function archipel:cadeau/age{a+1}']
            p.fn(f'cadeau/age{a+1}', [f'give @a {g.replace("*", " ")}' for g in K.GIFTS[a]])
            if a < 7: b.append(f'advancement grant @a only archipel:age{a+2}/root'); sync.append(f'execute if score #stage arc matches {i}.. run advancement grant @s only archipel:age{a+2}/root')
        else: b += [f'title @a subtitle {J({"text": quarters[k] + " se transforme…", "color": "yellow"})}', f'title @a title {J({"text": t, "color": "gold"})}']
        p.fn(f'quete/fin{i}', b)
    p.fn('quete/synchro', sync)
    # affichage
    p.fn('hud/maj', ['scoreboard players set #pct arc 0', 'scoreboard players set #k arc 0', *[f'execute if score #n{k} arc matches 1.. run function archipel:hud/ligne{k}' for k in (1, 2, 3)],
        'scoreboard players operation #pct arc /= #k arc', 'execute store result bossbar archipel:quete value run scoreboard players get #pct arc',
        *[f'execute store result storage archipel:hud {n} int 1 run scoreboard players get #{n} arc' for n in ('coins', 'pop', 'age')], 'function archipel:hud/tete with storage archipel:hud'])
    p.fn('hud/tete', [l for n, (lab, val, c) in enumerate([('Couronnes', '$(coins)', 'gold'), ('Habitants', '$(pop)', 'green'), ('Âge', '$(age)/8', 'aqua')]) for l in
        (f'scoreboard players set h{n} arc.hud {9-n}', f'scoreboard players display name h{n} arc.hud {J({"text": lab, "color": "white"})}', f'$scoreboard players display numberformat h{n} arc.hud fixed {J({"text": val, "color": c})}')])
    for k in (1, 2, 3):
        p.fn(f'hud/ligne{k}', ['scoreboard players add #k arc 1', f'scoreboard players operation #v arc = #p{k} arc', f'scoreboard players operation #v arc < #n{k} arc', f'execute store result storage archipel:hud p{k} int 1 run scoreboard players get #v arc', f'execute store result storage archipel:hud n{k} int 1 run scoreboard players get #n{k} arc',
            'scoreboard players operation #v arc *= #100 arc', f'scoreboard players operation #v arc /= #n{k} arc', 'scoreboard players operation #pct arc += #v arc', f'function archipel:hud/ligne{k}b with storage archipel:hud'])
        p.fn(f'hud/ligne{k}b', [f'scoreboard players set q{k} arc.hud {5-k}', f'$scoreboard players display name q{k} arc.hud {J({"text": f"▸ $(l{k})", "color": "yellow"})}', f'$scoreboard players display numberformat q{k} arc.hud fixed {J({"text": f"$(p{k})/$(n{k})", "color": "white"})}'])
    # boutique
    p.fn('boutique/clic', ['execute store result storage archipel:tmp b.i int 1 run scoreboard players get @s arc', 'execute on target run function archipel:boutique/acheter with storage archipel:tmp b', 'data remove entity @s interaction'])
    p.fn('boutique/cout', ['$execute store result storage archipel:tmp b.lvl int 1 run scoreboard players get #b$(i) arc', 'scoreboard players set #cout arc 0', 'function archipel:boutique/cout2 with storage archipel:tmp b'])
    p.fn('boutique/cout2', '$execute store result score #cout arc run data get storage archipel:db costs.b$(i)[$(lvl)]')
    p.fn('boutique/acheter', ['$data modify storage archipel:tmp b set value {i:$(i)}', 'function archipel:boutique/cout with storage archipel:tmp b',
        'execute if score #cout arc matches 0 run return run title @s actionbar {"text":"Niveau maximum atteint","color":"aqua"}',
        'execute if score #coins arc < #cout arc run return run title @s actionbar ["",{"text":"Il faut ","color":"red"},{"score":{"name":"#cout","objective":"arc"},"color":"gold"},{"text":" couronnes","color":"red"}]',
        'scoreboard players operation #coins arc -= #cout arc', '$execute unless score #b$(i) arc = #b8 arc run scoreboard players add #b$(i) arc 0', '$function archipel:boost/b$(i)', 'execute at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.4', 'function archipel:boutique/rafraichir', 'function archipel:hud/maj'])
    p.files['data/archipel/function/boutique/acheter.mcfunction'] = b'\n'.join(l for l in p.files['data/archipel/function/boutique/acheter.mcfunction'].split(b'\n') if b'#b8 arc run' not in l)
    after = {1: [f'execute if score #b1 arc matches {l} run function archipel:ile/ext{l}' for l in range(1, 5)] + ['title @a actionbar {"text":"L’île s’agrandit !","color":"green"}'],
             2: [], 3: [f'execute if score #b3 arc matches {l} run gamerule randomTickSpeed {3+3*l}' for l in range(1, 6)], 4: [], 5: [], 6: ['function archipel:quete/afficher'], 7: [],
             8: [f'execute if score #b8 arc matches {l-1} run loot give @s loot archipel:colis/n{l}' for l in range(1, 9)]}
    for i, a in after.items(): p.fn(f'boost/b{i}', ([f'scoreboard players add #b{i} arc 1'] if i < 8 else []) + a)
    p.fn('boutique/rafraichir', [f'function archipel:boutique/etiquette {{i:{i}}}' for i in range(1, 9)])
    p.fn('boutique/etiquette', ['$data modify storage archipel:tmp b set value {i:$(i)}', 'function archipel:boutique/cout with storage archipel:tmp b', 'execute store result storage archipel:tmp b.c int 1 run scoreboard players get #cout arc',
        '$execute if score #cout arc matches 0 run function archipel:boutique/e$(i)max with storage archipel:tmp b', '$execute if score #cout arc matches 1.. run function archipel:boutique/e$(i) with storage archipel:tmp b'])
    for i, (t, desc, _, costs) in enumerate(K.BOOSTS, 1):
        for mx in ('', 'max'):
            lv = [{'text': 'MAX' if mx else '$(c) couronnes', 'color': 'aqua' if mx else 'yellow'}] + ([] if i == 8 or mx else [{'text': f'\nNiveau $(lvl)/{len(costs)}', 'color': 'gray'}])
            p.fn(f'boutique/e{i}{mx}', ('$' if '$(' in J(lv) else '') + f"data modify entity @e[type=text_display,tag=arc.l{i},limit=1] text set value '{J(['', {'text': t + chr(10), 'color': 'gold', 'bold': True}, {'text': desc + chr(10), 'color': 'white'}, *lv])}'".replace('\\n', '\\\\n'))


# --- progrès, butins -------------------------------------------------------
def data(p):
    IMP = {'x': {'trigger': 'minecraft:impossible'}}
    disp = lambda t, d, icon, frame='task', **k: {'icon': {'id': icon}, 'title': {'text': t}, 'description': {'text': d}, 'frame': frame, 'announce_to_chat': False, **k}
    bg = ['dirt', 'mud_bricks', 'sandstone_bottom', 'cobblestone', 'bricks', 'polished_deepslate', 'gray_concrete', 'cyan_concrete']
    icons = ['campfire', 'copper_ingot', 'quartz_pillar', 'iron_sword', 'bookshelf', 'blast_furnace', 'glass', 'beacon']
    for a in range(8):
        p.js(f'archipel/advancement/age{a+1}/root', {'display': disp(f'{a+1}. {city.AGES[a]}', 'Cinq commandes à livrer pour faire évoluer la ville.', 'minecraft:' + icons[a], background=f'minecraft:textures/block/{bg[a]}.png', show_toast=False), 'criteria': IMP})
        for k in range(5):
            t, s, icon, items = K.QUESTS[5*a+k]
            d = s + '\n' + '\n'.join(f'• {n} × {q}' for n, _, q in items) + f'\n→ {K.REWARDS[5*a+k]} couronnes'
            p.js(f'archipel/advancement/age{a+1}/q{k+1}', {'parent': f'archipel:age{a+1}/' + (f'q{k}' if k else 'root'), 'display': disp(t, d, icon, 'challenge' if k == 4 else 'goal'), 'criteria': IMP})
    p.js('archipel/advancement/technique/root', {'display': disp('Manuel de l’ingénieur', 'Apprends Create pas à pas et gagne des couronnes.', 'minecraft:crafting_table', background='minecraft:textures/block/andesite.png', show_toast=False), 'criteria': IMP})
    for i, par, t, d, icon, c in K.TECH:
        p.js(f'archipel/advancement/technique/{i}', {'parent': f'archipel:technique/{par or "root"}', 'display': disp(t, f'{d}\n→ {c} couronnes', icon), 'criteria': {'x': {'trigger': 'minecraft:inventory_changed', 'conditions': {'items': [{'items': icon}]}}}, 'rewards': {'function': f'archipel:prime/{c}'}})
        p.fn(f'prime/{c}', [f'scoreboard players add #coins arc {c}', f'title @s actionbar {{"text":"+{c} couronnes","color":"gold"}}'])
    def table(path, kind, pool, rolls, mul=1):
        p.js(f'archipel/loot_table/{path}', {'type': f'minecraft:{kind}', 'pools': [{'rolls': rolls, 'entries': [{'type': 'minecraft:item', 'name': i if ':' in i else 'minecraft:' + i, 'weight': w,
             **({'functions': [{'function': 'minecraft:set_count', 'count': {'type': 'minecraft:uniform', 'min': round(a * mul), 'max': round(b * mul)}}]} if b > 1 else {})} for i, a, b, w in pool]}]})
    for l in range(1, 9): table(f'mine/n{l}', 'chest', K.MINE[(l - 1) // 2], 1 + (l + 1) // 2)
    for l in range(1, 9): table(f'colis/n{l}', 'chest', K.CRATE, 2 + (l + 1) // 2)


def build(version):
    p = Pack(); world(p); states, stats = the_city(p); player_island(p); engine(p); data(p)
    p.raw('pack.mcmeta', json.dumps({'pack': {'pack_format': 48, 'description': 'Archipel'}}))
    p.raw('META-INF/MANIFEST.MF', 'Manifest-Version: 1.0\n')
    p.raw('META-INF/neoforge.mods.toml', f'''modLoader="lowcodefml"
loaderVersion="[1,)"
license="MIT"
[[mods]]
modId="archipel"
version="{version}"
displayName="Archipel"
description="Fais grandir la ville d'en face, de la Préhistoire au futur."
[[dependencies.archipel]]
modId="create"
type="required"
versionRange="[6,)"
ordering="AFTER"
side="BOTH"
''')
    return p, states, stats
