"""Tout l'équilibrage du modpack : quêtes, prix, boosts, butins. C'est le fichier à modifier."""
LOGS = [f'minecraft:{w}_log' for w in ('oak', 'birch', 'spruce', 'jungle', 'acacia', 'dark_oak', 'mangrove', 'cherry')]
DYES = 'white orange magenta light_blue yellow lime pink gray light_gray cyan purple blue brown green red black'.split()
WOOL = [f'minecraft:{c}_wool' for c in DYES]
CONCRETE = [f'minecraft:{c}_concrete' for c in DYES]
MEAT = [f'minecraft:cooked_{m}' for m in ('beef', 'porkchop', 'mutton', 'chicken', 'cod', 'salmon', 'rabbit')]

# (nom affiché, identifiant(s) acceptés, quantité)
def I(name, ids, n): return (name, [ids] if isinstance(ids, str) else ids, n)
C, M = 'create:', 'minecraft:'

# 8 âges × 5 quêtes : (titre, histoire, icône, objets)
QUESTS = [
 # Préhistoire
 ('Le premier feu', 'Une tribu échoue sur l’île d’en face. Elle a besoin de bois.', M+'campfire', [I('Bûches', LOGS, 48)]),
 ('Cueillette', 'Les ventres crient famine : envoie du blé.', M+'wheat', [I('Blé', M+'wheat', 32)]),
 ('Des abris solides', 'Les huttes ont besoin de fondations.', M+'cobblestone', [I('Pierres', M+'cobblestone', 128)]),
 ('La grande chasse', 'Le clan prépare un festin.', M+'cooked_beef', [I('Viande cuite', MEAT, 16), I('Bâtons', M+'stick', 64)]),
 ('Le cercle de pierres', 'Le clan dresse son premier monument.', M+'stone', [I('Pierre lisse cuite', M+'stone', 64), I('Pain', M+'bread', 24), I('Charbon', [M+'coal', M+'charcoal'], 32)]),
 # Bronze
 ('Première récolte', 'Une meule Create transforme le blé en farine.', C+'wheat_flour', [I('Farine', C+'wheat_flour', 64)]),
 ('Le métal rouge', 'Les forgerons découvrent le cuivre.', M+'copper_ingot', [I('Lingots de cuivre', M+'copper_ingot', 64), I('Pain', M+'bread', 48)]),
 ('Briques d’argile', 'La ville veut des murs qui durent.', M+'brick', [I('Briques (objet)', M+'brick', 128)]),
 ('L’alliage du savoir', 'L’andésite alliée ouvre l’ère mécanique.', C+'andesite_alloy', [I('Alliage d’andésite', C+'andesite_alloy', 64), I('Pain', M+'bread', 64)]),
 ('La ziggourat', 'Un temple qui touche le ciel.', C+'copper_sheet', [I('Plaques de cuivre', C+'copper_sheet', 48), I('Or', M+'gold_ingot', 16), I('Pain', M+'bread', 96)]),
 # Antiquité
 ('Voies pavées', 'Toutes les routes mènent au forum.', M+'stone_bricks', [I('Pierre taillée', M+'stone_bricks', 256)]),
 ('Du pain et des jeux', 'L’empereur veut nourrir l’arène.', M+'bread', [I('Pain', M+'bread', 192), I('Viande cuite', MEAT, 48)]),
 ('Le verre soufflé', 'Les thermes réclament des vitres.', M+'glass', [I('Verre', M+'glass', 192), I('Plaques de fer', C+'iron_sheet', 48)]),
 ('Les ingénieurs', 'La ville étudie tes mécanismes.', C+'cogwheel', [I('Arbres', C+'shaft', 64), I('Roues dentées', C+'cogwheel', 64)]),
 ('Le grand temple', 'Marbre, or et offrandes.', M+'quartz_pillar', [I('Pierre lisse', M+'smooth_stone', 192), I('Or', M+'gold_ingot', 48), I('Pain', M+'bread', 256)]),
 # Moyen Âge
 ('Les tisserands', 'L’hiver approche, il faut des étoffes.', M+'white_wool', [I('Laine', WOOL, 128), I('Pain', M+'bread', 256)]),
 ('La forge du roi', 'Le royaume s’arme.', M+'iron_ingot', [I('Lingots de fer', M+'iron_ingot', 256)]),
 ('Le banquet', 'Le seigneur invite tout le comté.', M+'baked_potato', [I('Patates cuites', M+'baked_potato', 256), I('Viande cuite', MEAT, 96)]),
 ('Les bâtisseurs', 'Les murailles montent.', M+'bricks', [I('Blocs de briques', M+'bricks', 192), I('Pierre taillée', M+'stone_bricks', 384)]),
 ('Le château fort', 'La bannière flotte sur le donjon.', M+'iron_bars', [I('Plaques de fer', C+'iron_sheet', 192), I('Grands engrenages', C+'large_cogwheel', 48), I('Pain', M+'bread', 512)]),
 # Renaissance
 ('L’imprimerie', 'Les idées circulent enfin.', M+'paper', [I('Papier', M+'paper', 384)]),
 ('Le laiton', 'Un mélangeur chauffé par un brûleur à Blaze.', C+'brass_ingot', [I('Lingots de laiton', C+'brass_ingot', 96), I('Pain', M+'bread', 384)]),
 ('Les douceurs', 'La cour raffole du chocolat.', C+'bar_of_chocolate', [I('Tablettes de chocolat', C+'bar_of_chocolate', 48), I('Biscuits', M+'cookie', 192)]),
 ('Les ateliers', 'Artistes et inventeurs passent commande.', C+'brass_sheet', [I('Plaques de laiton', C+'brass_sheet', 96), I('Plaques d’or', C+'golden_sheet', 64), I('Verre', M+'glass', 384)]),
 ('La cathédrale', 'La plus grande coupole du monde.', M+'book', [I('Livres', M+'book', 96), I('Blocs de briques', M+'bricks', 512), I('Pain', M+'bread', 640)]),
 # Industrie
 ('Le charbon', 'Les chaudières ont faim.', M+'coal', [I('Charbon', [M+'coal', M+'charcoal'], 768)]),
 ('Les cheminées', 'Les usines poussent plus vite que le blé.', M+'iron_block', [I('Blocs de fer', M+'iron_block', 96), I('Blocs de briques', M+'bricks', 768)]),
 ('L’électricité', 'Première lumière sans flamme.', C+'electron_tube', [I('Tubes électroniques', C+'electron_tube', 64), I('Pain', M+'bread', 1024)]),
 ('Haute précision', 'L’horlogerie devient une science.', C+'precision_mechanism', [I('Mécanismes de précision', C+'precision_mechanism', 16), I('Carters de laiton', C+'brass_casing', 64)]),
 ('La tour de fer', 'Trois cents mètres d’audace.', C+'steam_engine', [I('Machines à vapeur', C+'steam_engine', 12), I('Tuyaux', C+'fluid_pipe', 128), I('Lingots de fer', M+'iron_ingot', 1536)]),
 # Moderne
 ('Le béton', 'La skyline se dessine.', M+'white_concrete', [I('Béton', CONCRETE, 1024)]),
 ('Les tours de verre', 'Toujours plus haut.', M+'glass', [I('Verre', M+'glass', 1536), I('Plaques de fer', C+'iron_sheet', 768)]),
 ('Le supermarché', 'Une mégapole mange 24h/24.', M+'cookie', [I('Pain', M+'bread', 2048), I('Biscuits', M+'cookie', 1024), I('Chocolat', C+'bar_of_chocolate', 256)]),
 ('L’électronique', 'Tout le monde veut un écran.', M+'redstone', [I('Tubes électroniques', C+'electron_tube', 384), I('Redstone', M+'redstone', 1024)]),
 ('Le gratte-ciel', 'Le siège de la World Company.', C+'sturdy_sheet', [I('Plaques robustes', C+'sturdy_sheet', 64), I('Mécanismes de précision', C+'precision_mechanism', 64), I('Quartz', M+'quartz', 768)]),
 # Futur
 ('L’énergie rose', 'Le quartz rose alimente les réacteurs.', C+'polished_rose_quartz', [I('Quartz rose poli', C+'polished_rose_quartz', 512)]),
 ('Les cristaux', 'Des bâtiments qui poussent tout seuls.', M+'amethyst_shard', [I('Éclats d’améthyste', M+'amethyst_shard', 384), I('Diamants', M+'diamond', 64)]),
 ('L’intelligence mécanique', 'Les machines conçoivent des machines.', C+'mechanical_crafter', [I('Établis mécaniques', C+'mechanical_crafter', 192), I('Mécanismes de précision', C+'precision_mechanism', 128)]),
 ('Le peuple des étoiles', 'Les navettes quittent la Terre.', C+'sturdy_sheet', [I('Plaques robustes', C+'sturdy_sheet', 256), I('Pain', M+'bread', 4096), I('Perles de l’Ender', M+'ender_pearl', 64)]),
 ('La Singularité', 'La ville n’a plus besoin de fondations.', M+'nether_star', [I('Étoile du Nether', M+'nether_star', 1), I('Netherite', M+'netherite_ingot', 4), I('Tubes électroniques', C+'electron_tube', 1024)]),
]

# Après l'âge 8 : commandes infinies tirées au sort, +25 % à chaque fois.
CONTRACTS = [
 ('Ravitaillement orbital', 'Contrat infini.', M+'bread', [I('Pain', M+'bread', 2048)]),
 ('Extension du dôme', 'Contrat infini.', M+'glass', [I('Verre', M+'glass', 2048)]),
 ('Flotte de drones', 'Contrat infini.', C+'precision_mechanism', [I('Mécanismes de précision', C+'precision_mechanism', 64)]),
 ('Anneau orbital', 'Contrat infini.', C+'sturdy_sheet', [I('Plaques robustes', C+'sturdy_sheet', 128)]),
 ('Réseau neuronal', 'Contrat infini.', C+'electron_tube', [I('Tubes électroniques', C+'electron_tube', 384)]),
 ('Réacteur rose', 'Contrat infini.', C+'polished_rose_quartz', [I('Quartz rose poli', C+'polished_rose_quartz', 384)]),
 ('Fonderie spatiale', 'Contrat infini.', C+'brass_ingot', [I('Lingots de laiton', C+'brass_ingot', 768)]),
 ('Festival galactique', 'Contrat infini.', C+'bar_of_chocolate', [I('Chocolat', C+'bar_of_chocolate', 256), I('Biscuits', M+'cookie', 1024)]),
]

REWARDS = [round(100 * 1.22 ** i / 10) * 10 for i in range(40)] + [60000] * len(CONTRACTS)
POP = [round(5 * (400000 ** (i / 40))) for i in range(41)]

PRICES = {
 1: LOGS + [M+x for x in 'cobblestone stick stone gravel sand dirt andesite granite diorite wheat_seeds clay_ball'.split()],
 2: [M+x for x in 'wheat carrot potato beetroot apple sugar_cane pumpkin melon_slice brick smooth_stone stone_bricks paper sugar egg kelp dried_kelp coal charcoal glass sweet_berries cookie'.split()] + [C+'wheat_flour', C+'dough'],
 4: WOOL + CONCRETE + [M+'bread', M+'baked_potato', M+'redstone', M+'cocoa_beans', M+'leather', M+'quartz', C+'andesite_alloy', C+'shaft'],
 6: MEAT + [M+'copper_ingot', M+'bricks', C+'cogwheel', C+'copper_sheet', C+'zinc_ingot', M+'honeycomb', M+'lapis_lazuli'],
 8: [M+'iron_ingot', C+'iron_sheet', C+'large_cogwheel', M+'amethyst_shard', M+'pumpkin_pie'],
 12: [M+'gold_ingot', C+'golden_sheet', C+'brass_ingot', C+'brass_sheet', M+'book', C+'rose_quartz', C+'polished_rose_quartz', C+'fluid_pipe', C+'andesite_casing', C+'bar_of_chocolate', C+'sweet_roll'],
 25: [M+'cake', M+'ender_pearl', C+'electron_tube', C+'brass_casing', C+'honeyed_apple'],
 72: [M+'iron_block', M+'emerald', M+'obsidian', C+'mechanical_crafter'],
 150: [M+'diamond', C+'steam_engine', C+'sturdy_sheet', M+'golden_carrot'],
 400: [C+'precision_mechanism'],
 5000: [M+'netherite_ingot'], 20000: [M+'nether_star'],
}
PRICES = {i: p for p, ids in PRICES.items() for i in ids}

def geo(base, k, n): return [round(base * k ** i / 10) * 10 for i in range(n)]
# (titre, description, icône, coûts par niveau)
BOOSTS = [
 ('Agrandir l’île', 'Nouvelles terres, nouvelles ressources', M+'grass_block', [500, 3000, 15000, 75000]),
 ('Commerce', '+20 % de couronnes par vente', M+'gold_ingot', geo(200, 1.6, 20)),
 ('Terres fertiles', 'Tout pousse plus vite', M+'bone_meal', geo(400, 2.6, 5)),
 ('Mine automatique', 'Minerais gratuits chaque minute', M+'iron_pickaxe', geo(600, 2.2, 8)),
 ('Main-d’œuvre', 'Célérité et vitesse sur ton île', M+'feather', geo(800, 4, 3)),
 ('Négociation', 'Commandes de la ville −5 %', M+'writable_book', geo(500, 2.2, 8)),
 ('Impôts', 'La ville te verse un revenu', M+'emerald', geo(300, 1.9, 12)),
 ('Colis mystère', 'Un lot surprise, selon l’âge', M+'chest', geo(150, 1.9, 8)),
]

# Butins : (objet, min, max, poids)
MINE = [[('raw_iron', 4, 8, 4), ('raw_copper', 8, 16, 4), ('coal', 6, 12, 3), ('andesite', 16, 32, 3)],
        [('raw_iron', 8, 16, 4), ('raw_copper', 12, 24, 3), ('raw_gold', 3, 6, 2), ('redstone', 8, 16, 2)],
        [('raw_iron', 16, 32, 4), ('raw_gold', 6, 14, 3), ('redstone', 16, 32, 3), ('quartz', 8, 24, 3), ('lapis_lazuli', 8, 16, 1)],
        [('raw_iron', 32, 64, 4), ('raw_gold', 16, 32, 3), ('quartz', 32, 64, 3), ('diamond', 1, 3, 1), ('obsidian', 4, 8, 1)]]
CRATE = [('bone_meal', 8, 16, 5), ('leather', 4, 8, 4), ('jungle_sapling', 1, 2, 2), ('cocoa_beans', 4, 8, 4), ('slime_ball', 4, 8, 4), ('ender_pearl', 1, 4, 3),
         ('blaze_powder', 2, 6, 3), ('experience_bottle', 4, 12, 4), ('cow_spawn_egg', 1, 2, 2), ('sheep_spawn_egg', 1, 2, 2), ('bee_nest', 1, 1, 1), ('lava_bucket', 1, 1, 2),
         ('emerald', 2, 6, 2), ('diamond', 1, 2, 1), ('golden_apple', 1, 2, 1), ('saddle', 1, 1, 1)]
# Cadeaux offerts à chaque joueur à la fin d'un âge
GIFTS = [[C+'andesite_alloy*32', C+'goggles*1'], [C+'water_wheel*2', C+'belt_connector*8', C+'andesite_funnel*4'], [C+'empty_blaze_burner*2', M+'cocoa_beans*8', M+'jungle_sapling*2', M+'obsidian*10', M+'flint_and_steel*1'],
         [C+'mechanical_mixer*1', C+'basin*2', M+'blaze_rod*4', C+'zinc_ingot*32'], [C+'brass_casing*16', C+'mechanical_arm*2', C+'brass_funnel*4'],
         [C+'steam_engine*4', C+'fluid_tank*8', C+'precision_mechanism*4'], [C+'sturdy_sheet*8', C+'track*64', C+'wand_of_symmetry*1'], [M+'elytra*1', M+'firework_rocket*64', M+'beacon*1']]

# Guide technique : (id, parent, titre, explication, icône/objet, couronnes)
TECH = [
 ('alliage', None, 'Tout commence ici', 'Fabrique de l’alliage d’andésite : andésite + pépites de fer ou de zinc.', C+'andesite_alloy', 30),
 ('arbre', 'alliage', 'Ça tourne !', 'Fabrique un arbre : il transmet la rotation en ligne droite.', C+'shaft', 20),
 ('engrenage', 'arbre', 'Rouage', 'Fabrique une roue dentée. Petite contre grande = vitesse ×2.', C+'cogwheel', 20),
 ('roue', 'arbre', 'L’eau travaille pour toi', 'Fabrique une roue à eau, et fais couler de l’eau dessus.', C+'water_wheel', 60),
 ('moulin', 'roue', 'Le vent aussi', 'Fabrique un palier d’éolienne : plus il porte de voiles, plus il est fort.', C+'windmill_bearing', 120),
 ('vapeur', 'moulin', 'À toute vapeur', 'Fabrique une machine à vapeur, à poser sur une chaudière chauffée.', C+'steam_engine', 600),
 ('meule', 'engrenage', 'Farine maison', 'Fabrique une meule : elle moud le blé en farine.', C+'millstone', 60),
 ('tapis', 'arbre', 'Tapis roulant', 'Fabrique des tapis et relie tes machines au quai.', C+'belt_connector', 60),
 ('entonnoir', 'tapis', 'Livraison automatique', 'Pose un entonnoir face au tonneau du quai : les objets se vendent seuls !', C+'andesite_funnel', 80),
 ('ventilateur', 'tapis', 'Four géant', 'Un ventilateur devant de la lave cuit les objets, devant du feu il les fume.', C+'encased_fan', 100),
 ('moisson', 'moulin', 'Moissonneuse', 'Des moissonneuses sur un palier mécanique récoltent tes champs.', C+'mechanical_harvester', 120),
 ('foreuse', 'moulin', 'Pierre infinie', 'Une foreuse devant un générateur de pierre = cailloux à l’infini.', C+'mechanical_drill', 120),
 ('scie', 'moulin', 'Bûcheron mécanique', 'Une scie sur une structure mobile abat des arbres entiers.', C+'mechanical_saw', 120),
 ('presse', 'meule', 'Plaques de métal', 'Fabrique une presse mécanique pour aplatir les lingots.', C+'mechanical_press', 120),
 ('mixeur', 'presse', 'Alchimie', 'Fabrique un mélangeur mécanique, à placer au-dessus d’un bassin.', C+'mechanical_mixer', 150),
 ('blaze', 'mixeur', 'Chaud devant', 'Capture un Blaze du Nether dans un brûleur vide.', C+'blaze_burner', 300),
 ('laiton', 'blaze', 'L’âge du laiton', 'Cuivre + zinc dans un bassin chauffé = laiton.', C+'brass_ingot', 250),
 ('deployeur', 'presse', 'La main mécanique', 'Le déployeur utilise des objets à ta place.', C+'deployer', 250),
 ('tube', 'laiton', 'Électronique', 'Quartz rose poli + plaque de fer = tube électronique.', C+'electron_tube', 200),
 ('bras', 'tube', 'Bras mécanique', 'Il déplace les objets entre machines avec élégance.', C+'mechanical_arm', 500),
 ('precision', 'deployeur', 'Chaîne d’assemblage', 'Assemble un mécanisme de précision sur un tapis.', C+'precision_mechanism', 800),
 ('robuste', 'precision', 'Indestructible', 'Obsidienne pilée + lave + double pressage = plaque robuste.', C+'sturdy_sheet', 1000),
 ('train', 'robuste', 'Le train de l’archipel', 'Pose des rails jusqu’au quai de la ville : +50 % sur chaque vente !', C+'track', 1000),
]

GUIDE = [
 '§lARCHIPEL§r\n\nTu as une île. En face, une tribu vient de s’installer.\n\nNourris-la, équipe-la, et regarde-la traverser les âges… jusqu’au futur.',
 '§lVendre§r\n\nLe tonneau du §6quai§r (à l’est) avale tout objet qui a de la valeur, chaque seconde.\n\nIl te paie en §6couronnes§r et fait avancer la quête en cours.\n\nUn entonnoir Create suffit à l’alimenter !',
 '§lLes quêtes§r\n\nLa commande en cours est affichée à droite de l’écran.\n\nToutes les quêtes : touche §9L§r.\n\nLa ville se construit à chaque quart de quête. Cinq quêtes = un nouvel âge : elle s’étend jusqu’à encercler ton île.',
 '§lLa boutique§r\n\nAu nord de l’île, fais un clic droit sur un comptoir pour acheter un boost.\n\nIls profitent à tous les joueurs.',
 '§lLe quai de la ville§r\n\nLes tonneaux posés sur le quai d’en face paient §6+50 %§r.\n\nTapis, train ou bateau : à toi de trouver comment livrer là-bas.',
 '§lAstuces§r\n\n• Les minerais sont sous tes pieds.\n• Maintiens §9W§r sur un objet Create pour voir son tutoriel.\n• Perdu ? Tape §9/trigger ile§r pour revenir.',
]
