"""La ville vivante : ses goûts, le levain, le musée des Renaissances et les plats qu'elle imite."""
import math, random
from . import content as K

s = 'scoreboard players '
LEV = [(4, -4), (-4, -4), (-4, 4), (4, -6), (-4, -6), (-6, -2), (9, -3), (-8, 2), (-6, 14), (0, 12)]      # places du levain : la première libre
MUSEE = (-32, 40, 11)                                                                   # angle, distance, rayon : au large, entre la boutique et le quai
FARINE = 'create:wheat_flour'


def centre(): a, d, _ = MUSEE; t = math.radians(a); return round(d * math.cos(t)), round(d * math.sin(t))


def socles():
    """Centres des huit socles, en cercle, l'arrivée du pont laissée libre."""
    cx, cz = centre(); return [(cx + round(6.8 * math.cos(math.radians(MUSEE[0] + 180 + 40 * n))), cz + round(6.8 * math.sin(math.radians(MUSEE[0] + 180 + 40 * n)))) for n in range(1, 9)]


def ventes(p):
    """Goûts : arc.g, en millièmes. Vendre lasse ; chaque minute, l'envie revient (Java, archipel gouts)."""
    p.fn('gout/vente', ['$execute unless score #$(id) arc.g matches 1.. run scoreboard players set #$(id) arc.g 1000', '$scoreboard players operation #k arc = #$(id) arc.g', '# lassitude : un dixième d’envie par seuil de combo vendu, au prix de base', s + 'operation #d arc = #base arc', s + 'operation #d arc *= #100 arc', s + 'operation #u arc = #seuil arc', 'execute if score #u arc matches ..39 run scoreboard players set #u arc 40', s + 'operation #d arc /= #u arc',
        'scoreboard players set #gs arc 1', '# jamais lassée du plat qu’elle commande', '$execute if score #i arc matches 1.. run return run function archipel:gout/commande {id:"$(id)"}', '$scoreboard players operation #$(id) arc.g -= #d arc', f'$execute if score #$(id) arc.g matches ..{K.GOUT[0]-1} run scoreboard players set #$(id) arc.g {K.GOUT[0]}'])
    p.fn('gout/commande', ['execute if score #k arc matches ..1000 run return run scoreboard players set #k arc 1000', '$scoreboard players operation #$(id) arc.g -= #d arc', '$execute if score #$(id) arc.g matches ..999 run scoreboard players set #$(id) arc.g 1000'])
    # bonus permanents : levain et phare, en millièmes avec le goût
    p.fn('quai/bonus', [s + 'operation #lv arc = #levb arc', s + 'add #lv arc 100', s + 'operation #k arc *= #lv arc', s + 'operation #k arc /= #100 arc', '# seul : moins de plats, mieux payés', 'execute if score #part arc matches 1..99 run ' + s + 'operation #k arc *= #100 arc', 'execute if score #part arc matches 1..99 run ' + s + 'operation #k arc /= #part arc', '# phare', s + 'operation #lv arc = #phn arc', s + f'operation #lv arc *= #{K.PHARE_BONUS} arc', s + 'add #lv arc 100', s + 'operation #k arc *= #lv arc', s + 'operation #k arc /= #100 arc'])
    p.fn('quai/facteur', ['# #prix × #k / 1000, plafonné à deux milliards', s + 'set #lim arc 2000000000', s + 'operation #lim arc /= #k arc', s + 'operation #r arc = #prix arc', s + 'operation #r arc %= #1000 arc', s + 'operation #prix arc /= #1000 arc', 'execute if score #prix arc >= #lim arc run return run scoreboard players set #prix arc 2000000000',
        s + 'operation #prix arc *= #k arc', s + 'operation #r arc *= #k arc', s + 'operation #r arc /= #1000 arc', s + 'operation #prix arc += #r arc'])
    p.fn('gout/minute', ['archipel gouts']); p.raw('gouts.txt', '%d %d %d' % (*K.GOUT[1:], K.ATELIER[0]))
    # ateliers : ce que la ville a copié à l'âge a rouvre dès qu'elle revient à cet âge
    p.fn('atelier/calcul', [s + 'set #prix arc 0', *[f'execute if score #age arc matches {a}.. run scoreboard players operation #prix arc += #im{a} arc' for a in range(1, 9)], 'execute if score #prix arc matches 0 run return run scoreboard players set #at arc 0', '# copié pour un joueur, payé selon le nombre de joueurs présents', s + 'operation #prix arc *= #taille arc', s + 'operation #prix arc /= #100 arc',
        s + 'set #bonus arc 100', 'function archipel:quai/mult', s + 'operation #k arc = #mult arc', s + 'operation #k arc *= #10 arc', 'function archipel:quai/bonus', 'function archipel:quai/facteur', f'# boost Ateliers : +{K.ATELIER[1]} % par niveau, +{K.ATELIER[2]} % au niveau 6', s + 'operation #k arc = #b7 arc', s + f'operation #k arc *= #{K.ATELIER[1]} arc', s + 'add #k arc 100', s + 'operation #k arc *= #10 arc', f'execute if score #b7 arc matches 6.. run ' + s + 'operation #k arc *= #3 arc', f'execute if score #b7 arc matches 6.. run ' + s + 'operation #k arc /= #2 arc', 'function archipel:quai/facteur', s + 'operation #at arc = #prix arc'])


def levain(p):
    from .pack import G, J
    y = G + 1; at = lambda f, extra='': [f'execute if score #lev arc matches {n} run function archipel:levain/{f} {{x:{x},y:{y},z:{z}{extra}}}' for n, (x, z) in enumerate(LEV, 1)]
    libre = lambda x, z: f'unless block {x} {G} {z} #archipel:remplacable ' + ' '.join(f'if block {x} {h} {z} #archipel:remplacable' for h in (y, y + 1, y + 2))
    p.fn('levain/poser', [f'execute unless loaded {x} {G} {z} run return 0' for x, z in LEV] + [f'execute if score #lev arc matches 0 {libre(x, z)} run scoreboard players set #lev arc {n}' for n, (x, z) in enumerate(LEV, 1)]
        + ['execute if score #lev arc matches 1.. run tellraw @a ' + J(['', {'text': 'Un levain ', 'color': 'gold'}, {'text': 't’attend près de la place. Mets de la farine dans son tonneau : plus il vieillit, plus toutes tes ventes rapportent.', 'color': 'gray'}])])
    p.fn('levain/seconde', ['execute if entity @a if score #lev arc matches 0 run function archipel:levain/poser', *at('ici')])
    p.fn('levain/ici', ['$execute unless loaded $(x) $(y) $(z) run return 0', '$execute if block $(x) $(y) $(z) #archipel:remplacable run setblock $(x) $(y) $(z) barrel[facing=up]{CustomName:\'"Levain : farine"\'}',
        'execute store result score #v arc if entity @e[tag=arc.lev]', 'execute unless score #v arc matches 2 run function archipel:levain/corps with storage archipel:db lev', '$data modify storage archipel:db lev set value {x:$(x),y:$(y),z:$(z)}',
        s + 'set #fa arc 0', f'$execute store result score #fa arc if items block $(x) $(y) $(z) container.* {FARINE}', '# endormi : il se réveille dès qu’on le nourrit', 'execute if score #levb arc matches 0 if score #levr arc matches 0 if score #fa arc >= #levf arc run function archipel:levain/repas with storage archipel:db lev',
        '$execute if entity @a[x=$(x),y=$(y),z=$(z),distance=..28] run function archipel:levain/vivre'])
    p.fn('levain/corps', ['kill @e[tag=arc.lev]', '$summon block_display $(x).0 $(y).0 $(z).0 {Tags:["arc","arc.lev","arc.pate"],block_state:{Name:"minecraft:white_terracotta"},brightness:{sky:15,block:7},transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0.3f,1f,0.3f],scale:[0.4f,0.3f,0.4f]}}',
        '$execute positioned $(x).0 $(y).0 $(z).0 run summon text_display ~0.5 ~2.15 ~0.5 {Tags:["arc","arc.lev","arc.levt"],billboard:"vertical",line_width:220,default_background:1b,brightness:{sky:15,block:15},text:\'"…"\',transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.55f,0.55f,0.55f]}}'])
    # un repas par minute de jeu ; #levr = 1 éveillé, #leva = âge en minutes, #levn = niveau
    mordre = lambda i: f'$execute if score #levm arc matches 1.. if items block $(x) $(y) $(z) container.{i} {FARINE} run function archipel:levain/mordre {{x:$(x),y:$(y),z:$(z),s:{i}}}'
    p.fn('levain/minute', ['execute unless entity @a run return 0', 'execute if score #lev arc matches 1.. run function archipel:levain/repas with storage archipel:db lev'])
    p.fn('levain/repas', ['$execute unless loaded $(x) $(y) $(z) run return 0', 'function archipel:levain/faim', s + 'set #fa arc 0', f'$execute store result score #fa arc if items block $(x) $(y) $(z) container.* {FARINE}', 'execute if score #fa arc < #levf arc run return run function archipel:levain/dormir',
        s + 'operation #levm arc = #levf arc', *map(mordre, range(27)), 'execute if score #levr arc matches 0 if score #leva arc matches 1.. run title @a actionbar {"text":"Le levain se réveille","color":"gold"}', s + 'set #levr arc 1', s + 'add #leva arc 1', '# niveau n à 5 × n² minutes', s + 'operation #v arc = #levn arc', s + 'add #v arc 1', s + 'operation #v arc *= #v arc', s + 'operation #v arc *= #5 arc',
        f'execute if score #leva arc >= #v arc if score #levn arc matches ..{K.LEVAIN[1]-1} run function archipel:levain/monte', 'function archipel:levain/effet', '$particle minecraft:happy_villager $(x) $(y) $(z) 0.6 0.8 0.6 0 6'])
    p.fn('levain/faim', ['# appétit : 1 farine, +1 tous les 5 niveaux', s + 'operation #levf arc = #levn arc', s + 'operation #levf arc /= #5 arc', s + 'add #levf arc 1'])
    p.fn('levain/mordre', ['$execute store result score #q arc run data get block $(x) $(y) $(z) Items[{Slot:$(s)b}].count', s + 'operation #q arc < #levm arc', s + 'operation #levm arc -= #q arc', s + 'operation #q arc *= #neg1 arc', '$item modify block $(x) $(y) $(z) container.$(s) {"function":"minecraft:set_count","count":{"type":"minecraft:score","target":{"type":"minecraft:fixed","name":"#q"},"score":"arc"},"add":true}'])
    p.fn('levain/effet', [s + 'operation #levb arc = #levn arc', s + f'operation #levb arc *= #{K.LEVAIN[0]} arc', 'function archipel:levain/faim'])
    p.fn('levain/dormir', ['execute if score #levr arc matches 0 run return 0', s + 'set #levr arc 0', s + 'set #levb arc 0', 'title @a actionbar {"text":"Le levain s’endort : il n’a plus de farine","color":"gray"}', 'execute as @a at @s run playsound minecraft:entity.cat.purr master @s ~ ~ ~ 1 0.7'])
    p.fn('levain/monte', [s + 'add #levn arc 1', s + 'operation #v arc = #levn arc', s + f'operation #v arc *= #{K.LEVAIN[0]} arc', 'title @a actionbar ["",{"text":"Le levain grandit : ventes +","color":"gold"},{"score":{"name":"#v","objective":"arc"},"color":"yellow"},{"text":" %","color":"yellow"}]', 'execute as @a at @s run playsound minecraft:block.note_block.chime master @s ~ ~ ~ 0.8 0.9'])
    # la pâte respire et grossit ; l'étiquette dit son niveau et sa réserve
    ecrire = lambda k, v, m='int 1': f'execute store result storage archipel:tmp lev.{k} {m} run scoreboard players get #{v} arc'
    p.fn('levain/vivre', ['# largeur 40 à 100, gonflée une seconde sur deux', s + 'operation #lw arc = #levn arc', 'execute if score #lw arc matches 31.. run scoreboard players set #lw arc 30', s + 'operation #lw arc *= #2 arc', s + 'add #lw arc 40', s + 'operation #lh arc = #lw arc', s + 'operation #lh arc *= #3 arc', s + 'operation #lh arc /= #4 arc',
        s + 'add #souffle arc 1', s + 'operation #souffle arc %= #2 arc', 'execute if score #levr arc matches 1 if score #souffle arc matches 1 run scoreboard players add #lh arc 7', 'execute if score #levr arc matches 1 if score #souffle arc matches 1 run scoreboard players remove #lw arc 3', 'execute if score #levr arc matches 0 run scoreboard players remove #lh arc 12',
        s + 'set #lx arc 100', s + 'operation #lx arc -= #lw arc', ecrire('w', 'lw', 'double 0.01'), ecrire('h', 'lh', 'double 0.01'), ecrire('t', 'lx', 'double 0.005'),
        s + 'operation #x arc = #leva arc', s + 'operation #x arc /= #60 arc', ecrire('a', 'x'), s + 'operation #x arc = #leva arc', s + 'operation #x arc %= #60 arc', ecrire('m', 'x'), s + 'operation #x arc = #fa arc', s + 'operation #x arc /= #levf arc', s + 'operation #y arc = #x arc', s + 'operation #x arc /= #60 arc', ecrire('ra', 'x'), s + 'operation #y arc %= #60 arc', ecrire('rm', 'y'),
        ecrire('n', 'levn'), ecrire('b', 'levb'), ecrire('f', 'levf'), 'function archipel:levain/forme with storage archipel:tmp lev', 'execute if score #levr arc matches 1 run return run function archipel:levain/eveil with storage archipel:tmp lev', 'function archipel:levain/sommeil with storage archipel:tmp lev'])
    p.fn('levain/forme', '$data merge entity @e[tag=arc.pate,limit=1] {start_interpolation:0,interpolation_duration:20,transformation:{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[$(t)f,1.0f,$(t)f],scale:[$(w)f,$(h)f,$(w)f]}}')
    T = lambda *l: "$data modify entity @e[tag=arc.levt,limit=1] text set value '" + J(['', *l]).replace('\\n', '\\\\n') + "'"
    p.fn('levain/eveil', T({'text': 'Levain, niveau $(n)\n', 'color': 'gold'}, {'text': 'Ventes +$(b) %\n', 'color': 'yellow'}, {'text': 'Âge : $(a) h $(m) min\n', 'color': 'white'}, {'text': 'Réserve : $(ra) h $(rm) min', 'color': 'gray'}))
    p.fn('levain/sommeil', T({'text': 'Levain endormi, niveau $(n)\n', 'color': 'gray'}, {'text': 'Mange $(f) farine par minute\n', 'color': 'white'}, {'text': 'Remplis son tonneau', 'color': 'yellow'}))


# --- musée ------------------------------------------------------------------
def reliques():
    """Un vestige par Renaissance : [(nom, {(x, y, z): bloc})], posé sur un socle de 3 × 3."""
    def col(d, x, z, blocs, y=0):
        for i, b in enumerate(blocs):
            if b: d[x, y + i, z] = b
    out = []
    d = {}; col(d, -1, 0, ['cobbled_deepslate', 'andesite', 'stone']); col(d, 1, 0, ['mossy_cobblestone', 'cobblestone', 'andesite']); col(d, 0, 0, ['campfire'])
    for x in (-1, 0, 1): d[x, 3, 0] = ('stone', 'andesite', 'stone')[x + 1]
    d[-1, 3, 1] = d[0, 3, -1] = 'stone_slab'; d[1, 4, 0] = 'moss_carpet'; d[-1, 0, 1] = 'cobblestone_slab'; out.append(('Le dolmen', d))
    d = {(x, 0, z): 'smooth_sandstone' if x and z else 'cut_sandstone' for x in (-1, 0, 1) for z in (-1, 0, 1)}; col(d, 0, 0, ['chiseled_sandstone', 'cut_sandstone', 'smooth_sandstone', 'cut_sandstone', 'sandstone_wall', 'gold_block'], 1)
    for x, z in ((-1, -1), (1, 1), (-1, 1), (1, -1)): d[x, 1, z] = 'sandstone_wall'
    out.append(('L’obélisque', d))
    d = {}; col(d, -1, 0, ['chiseled_quartz_block', 'quartz_pillar', 'quartz_pillar', 'quartz_pillar', 'smooth_quartz']); col(d, 1, 0, ['chiseled_quartz_block', 'quartz_pillar', 'calcite', 'diorite_wall']); d[0, 4, 0] = 'quartz_slab[type=top]'; d[-1, 5, 0] = 'quartz_slab'; d[1, 0, 1] = 'quartz_slab'; d[0, 0, -1] = 'diorite_slab'; d[0, 0, 0] = 'potted_azalea_bush'; d[-1, 0, -1] = 'moss_carpet'; out.append(('La colonnade', d))
    d = {}; r = random.Random(3); g = ['cobblestone', 'mossy_stone_bricks', 'stone_bricks', 'stone_bricks', 'polished_andesite']
    for y in range(5):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1): d[x, y, z] = g[y] if r.random() < .75 else r.choice(['cracked_stone_bricks', 'andesite'])
    for x in (-1, 0, 1):
        for z in (-1, 0, 1):
            if x or z: d[x, 5, z] = 'stone_brick_wall' if x and z else 'stone_brick_slab'
    d[0, 5, 0] = 'red_wool'; d[0, 6, 0] = 'spruce_fence'; d[0, 7, 0] = 'red_carpet'
    for k in ((0, 2, 1), (0, 2, -1), (1, 2, 0), (-1, 2, 0)): d[k] = 'black_stained_glass'
    out.append(('Le donjon', d))
    d = {(x, 0, z): 'smooth_quartz' for x in (-1, 0, 1) for z in (-1, 0, 1)}
    for y, b in ((1, 'bricks'), (2, 'calcite')):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1): d[x, y, z] = b if x and z else 'yellow_stained_glass' if x or z else 'glowstone'
    for x in (-1, 0, 1):
        for z in (-1, 0, 1): d[x, 3, z] = 'waxed_oxidized_cut_copper' if not (x and z) else 'waxed_oxidized_cut_copper_slab'
    d[0, 4, 0] = 'waxed_oxidized_copper'; d[0, 5, 0] = 'lightning_rod'; out.append(('La coupole', d))
    d = {(x, y, z): 'bricks' if y != 1 else 'brown_terracotta' for x in (-1, 0, 1) for z in (0, 1) for y in (0, 1)}; d[-1, 1, 1] = d[1, 1, 1] = 'orange_stained_glass'; d[0, 0, 1] = 'waxed_copper_block'
    for x in (-1, 0, 1): d[x, 2, 1] = d[x, 2, 0] = 'deepslate_tile_slab'
    col(d, 1, -1, ['deepslate_bricks', 'bricks', 'bricks', 'bricks', 'granite', 'bricks', 'campfire']); col(d, -1, -1, ['create:industrial_iron_block', 'waxed_exposed_copper', 'iron_bars']); out.append(('L’usine', d))
    d = {}
    for y in range(7):
        for x in (-1, 0, 1):
            for z in (-1, 0, 1):
                if y > 4 and x == 1: continue
                d[x, y, z] = 'white_concrete' if x and z else 'light_blue_stained_glass' if y % 2 else 'light_gray_concrete'
        d[0, y, 0] = 'sea_lantern'
    for z in (-1, 0, 1): d[1, 5, z] = 'moss_carpet'
    d[-1, 7, -1] = 'iron_bars'; d[-1, 8, -1] = 'lightning_rod'; out.append(('Le gratte-ciel', d))
    d = {(x, 0, z): 'dark_prismarine' if x and z else 'sea_lantern' for x in (-1, 0, 1) for z in (-1, 0, 1)}; col(d, 0, 0, ['prismarine_bricks', 'end_rod', None, 'light_blue_stained_glass', 'beacon', 'light_blue_stained_glass', 'end_rod'], 1)
    for x, z in ((1, 0), (-1, 0), (0, 1), (0, -1)): d[x, 5, z] = 'cyan_stained_glass'
    for x, z in ((1, 1), (-1, -1)): d[x, 1, z] = 'amethyst_block'; d[x, 2, z] = 'end_rod'
    out.append(('Le cristal', d)); return out


PANNEAU = ['Musée', 'Chaque vestige :', f'+{K.VESTIGE} étoile', 'par Renaissance']


def musee(p):
    from .pack import G, J, RAYON, player_dist, sign, summon_txt, terrain
    a, dist0, R = MUSEE; cx, cz = centre(); free = 'replace #archipel:remplacable'; r = random.Random(8); ux, uz = cx / math.hypot(cx, cz), cz / math.hypot(cx, cz)
    def dist(x, z): w = math.atan2(z, x); return R + .8 * math.sin(3 * w + 1) + .6 * math.sin(5 * w) - math.hypot(x, z)
    out = [f'execute unless loaded {x} {G} {z} run return 0' for x in (cx - R - 1, cx + R + 1) for z in (cz - R - 1, cz + R + 1)] + ['gamerule commandModificationBlockLimit 4000000'] + terrain(dist, R + 5, cx, cz)
    # dallage usé : plus clair au centre, mangé par la mousse au bord
    for x in range(-R, R + 1):
        for z in range(-R, R + 1):
            q = math.hypot(x, z) + r.uniform(-.9, .9)
            if dist(x, z) > 1.5 and q < 9: out.append(f'fill {cx+x} {G} {cz+z} {cx+x} {G} {cz+z} ' + ('polished_diorite' if q < 1.6 else 'smooth_stone' if q < 3 else 'polished_andesite' if q < 4.6 else 'stone_bricks' if q < 7 else r.choice(['mossy_stone_bricks', 'cobblestone', 'moss_block'])) + ' replace #archipel:terre')
    pont = sorted({(round(ux * t / 2 - uz * k / 2), round(uz * t / 2 + ux * k / 2)) for t in range(2 * (RAYON - 3), 2 * (dist0 - R + 2)) for k in range(-3, 4)})
    out += [f'fill {x} {G} {z} {x} {G} {z} spruce_planks {free}' for x, z in pont if player_dist(x, z) < .5 and dist(x - cx, z - cz) < .5]
    for t in (RAYON + 1, dist0 - R):
        for k in (-2.6, 2.6): x, z = round(ux * t - uz * k), round(uz * t + ux * k); out += [f'fill {x} {G-3} {z} {x} {G} {z} spruce_log {free}', f'setblock {x} {G+1} {z} spruce_fence keep', f'setblock {x} {G+2} {z} lantern keep']
    for x, z in socles(): out += [f'fill {x-1} {G} {z-1} {x+1} {G} {z+1} chiseled_stone_bricks replace #archipel:terrain', f'fill {x-1} {G+1} {z-1} {x+1} {G+1} {z+1} polished_diorite {free}']
    out += [f'setblock {cx} {G+1} {cz} chiseled_stone_bricks keep', f'setblock {cx} {G+2} {cz} lantern keep']
    for k in (-2, 2): x, z = round(cx - ux * 6.5 - uz * k), round(cz - uz * 6.5 + ux * k); out += [f'setblock {x} {G+1} {z} stone_brick_wall keep', f'setblock {x} {G+2} {z} lantern keep']
    x, z = round(cx - ux * 4), round(cz - uz * 4); out += [sign(x, G + 1, z, round(((math.degrees(math.atan2(-uz, -ux)) - 90) % 360) / 22.5) % 16, PANNEAU) + ' keep']
    p.fn('musee/ile', out + ['gamerule commandModificationBlockLimit 32768', s + 'set #muile arc 1', f'particle minecraft:cloud {cx} {G+2} {cz} 6 1 6 0.05 200 force @a', f'playsound minecraft:entity.generic.explode master @a {cx} {G} {cz} 4 0.6', 'schedule function archipel:init/nettoyer 3s'])
    pan = sign(x, G + 1, z, round(((math.degrees(math.atan2(-uz, -ux)) - 90) % 360) / 22.5) % 16, PANNEAU); p.fn('musee/panneau', ['# parties d’avant la 1.11 : le musée donne des étoiles, plus des ventes', f'execute unless loaded {x} {G+1} {z} run return 0', s + 'set #mpan arc 1', f'execute if block {x} {G+1} {z} oak_sign run data merge block {x} {G+1} {z} ' + pan.split(']', 1)[1]])
    p.fn('musee/seconde', ['execute if score #muile arc matches 1 unless score #mpan arc matches 1 run function archipel:musee/panneau', 'execute if score #mus arc >= #ren arc run return 0', 'execute if score #mus arc matches 16.. run return 0', 'execute unless entity @a run return 0', 'execute unless score #muile arc matches 1 run function archipel:musee/ile', 'execute unless score #muile arc matches 1 run return 0', s + 'add #mus arc 1', *[f'execute if score #mus arc matches {n} run function archipel:musee/v{n}' for n in range(1, 17)]])
    for n in range(1, 17):
        i = (n - 1) % 8; nom, blocs = reliques()[i]; x, z = socles()[i]; vx, vz = (cx - x, cz - z) if n <= 8 else (x - cx, z - cz); L = math.hypot(vx, vz); yaw = round(math.degrees(math.atan2(-vx, vz))); e = 1.75 / max(abs(vx) / L, abs(vz) / L)
        px, pz = x + .5 + vx / L * e, z + .5 + vz / L * e
        body = [f'execute unless loaded {x} {G} {z} run return run scoreboard players remove #mus arc 1', "data modify storage archipel:tmp mus.t set value '" + J({'text': f'Renaissance {n}\n', 'color': 'light_purple', 'extra': [{'text': 'Souvenir d’avant le musée', 'color': 'gray'}]}).replace('\\n', '\\\\\\\\n') + "'", f'data modify storage archipel:tmp mus.t set from storage archipel:musee r{n}']
        # posé du bas vers le haut ; le campement et l'usine fument
        body += [f'setblock {x+dx} {G+2+dy} {z+dz} {b} keep' for (dx, dy, dz), b in sorted(blocs.items(), key=lambda q: q[0][1])] if n <= 8 else [f'fill {x-1} {G+1} {z-1} {x+1} {G+1} {z+1} gold_block replace polished_diorite']
        body += [f'kill @e[tag=arc.mus{n}]', f'function archipel:musee/plaque{n} with storage archipel:tmp mus', f'particle minecraft:totem_of_undying {x+.5} {G+4} {z+.5} 1 1.5 1 0.1 60 force @a', f'playsound minecraft:block.beacon.activate master @a {x} {G} {z} 4 1',
                 s + 'operation #v arc = #mus arc', s + f'operation #v arc *= #{K.VESTIGE} arc', 'tellraw @a ' + J(['', {'text': 'Musée : ', 'color': 'light_purple'}, {'text': nom if n <= 8 else f'{nom} se couvre d’or', 'color': 'yellow'}, {'text': '. Prochaine Renaissance : +' if n > 8 else ' rejoint la collection. Prochaine Renaissance : +', 'color': 'gray'}, {'score': {'name': '#v', 'objective': 'arc'}, 'color': 'gold'}, {'text': ' étoile' + 's' * (n > 1) + '.', 'color': 'gray'}])]
        p.fn(f'musee/v{n}', body)
        p.fn(f'musee/plaque{n}', '$' + summon_txt(round(px, 2), G + 1.2, round(pz, 2), f'arc.mus{n}', {'text': ''}, .55, yaw=yaw, width=230).replace("text:'" + '{"text": ""}' + "'", "text:'$(t)'"))
