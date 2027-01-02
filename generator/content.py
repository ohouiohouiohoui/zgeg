"""Tout l'équilibrage du modpack : quêtes, prix, boosts, butins. C'est le fichier à modifier."""
import sys
from . import cuisine, cartes
M, C, F, A = 'minecraft:', 'create:', 'farmersdelight:', 'archipel:'
MEAT = [M+f'cooked_{m}' for m in ('beef', 'porkchop', 'mutton', 'chicken', 'cod', 'salmon', 'rabbit')]
LEGUMES = [M+'carrot', M+'potato', M+'beetroot', F+'tomato', F+'onion', F+'cabbage', M+'apple', M+'sweet_berries']

# (nom affiché, identifiant(s) acceptés, quantité)
def I(name, ids, n): return (name, [ids] if isinstance(ids, str) else ids, n)

# 8 âges × 5 quêtes : (titre, histoire, icône, plats). Uniquement de la nourriture, toujours plus longue à fabriquer.
QUESTS = [
 # Préhistoire : cueillir et cuire
 ('La cueillette', 'Une tribu échoue sur l’île d’en face. Elle a faim.', M+'carrot', [I('Fruits ou légumes', LEGUMES, 16)]),
 ('Le premier feu', 'Le clan découvre la cuisson.', M+'campfire', [I('Viande ou poisson cuits', MEAT, 8)]),
 ('Le premier pain', 'Trois épis, un miracle.', M+'bread', [I('Pain', M+'bread', 24)]),
 ('Sous la cendre', 'On enterre les patates près des braises.', M+'baked_potato', [I('Patates cuites', M+'baked_potato', 40)]),
 ('Le festin du clan', 'Le clan fête son premier hiver.', M+'cooked_beef', [I('Viande ou poisson cuits', MEAT, 20), I('Pain', M+'bread', 40)]),
 # Bronze : le poulailler, la canne à sucre, le cacao
 ('Biscuits d’orge', 'Les enfants les échangent comme de la monnaie.', M+'cookie', [I('Biscuits', M+'cookie', 96)]),
 ('Le rouge des rois', 'Une soupe couleur de pourpre.', M+'beetroot_soup', [I('Soupes de betterave', M+'beetroot_soup', 24)]),
 ('Le casse-croûte', 'Pour les ouvriers de la ziggourat.', F+'egg_sandwich', [I('Sandwichs aux œufs', F+'egg_sandwich', 32)]),
 ('La fête des moissons', 'Des citrouilles à perte de vue.', M+'pumpkin_pie', [I('Tartes à la citrouille', M+'pumpkin_pie', 40)]),
 ('Les offrandes', 'Les dieux préfèrent le sucré.', M+'cookie', [I('Sandwichs aux œufs', F+'egg_sandwich', 40), I('Tartes à la citrouille', M+'pumpkin_pie', 48), I('Biscuits', M+'cookie', 256)]),
 # Antiquité : la rizière, les tomates et la pêche
 ('Le riz d’Orient', 'Une graine venue de loin.', F+'cooked_rice', [I('Riz cuit', F+'cooked_rice', 128)]),
 ('La sauce rouge', 'Des tomates longuement remuées.', F+'tomato_sauce', [I('Sauce tomate', F+'tomato_sauce', 128)]),
 ('Le plat du légionnaire', 'Une armée marche avec son estomac.', F+'beef_stew', [I('Ragoûts de bœuf', F+'beef_stew', 96)]),
 ('Le port d’Ostie', 'Les filets reviennent pleins.', F+'baked_cod_stew', [I('Ragoûts de morue', F+'baked_cod_stew', 96)]),
 ('Le banquet du Forum', 'Du pain, des pâtes et des jeux.', F+'pasta_with_meatballs', [I('Pâtes aux boulettes', F+'pasta_with_meatballs', 96), I('Ragoûts de morue', F+'baked_cod_stew', 64)]),
 # Moyen Âge : le potager du château, la porcherie et la bergerie
 ('L’auberge', 'Du lard, du chou, une bonne chope.', F+'bacon_sandwich', [I('Sandwichs au lard', F+'bacon_sandwich', 128)]),
 ('Les ravioles', 'Une recette de marchands.', F+'dumplings', [I('Ravioles', F+'dumplings', 256)]),
 ('Le tournoi', 'Un plat qu’on tient d’une main.', F+'hamburger', [I('Hamburgers', F+'hamburger', 144)]),
 ('Le carême', 'Quarante jours sans viande.', F+'ratatouille', [I('Ratatouilles', F+'ratatouille', 192), I('Ragoûts de poisson', F+'fish_stew', 128), I('Soupes de légumes', F+'vegetable_soup', 128)]),
 ('Le grand banquet', 'Le seigneur invite tout le comté.', F+'roast_chicken_block', [I('Poulets rôtis garnis', F+'roast_chicken_block', 48), I('Hachis de berger', F+'shepherds_pie_block', 48), I('Hamburgers', F+'hamburger', 144)]),
 # Renaissance : les douceurs de Create, puis les premiers plats inédits
 ('Brioche et chocolat', 'Le petit déjeuner de la cour.', C+'bar_of_chocolate', [I('Tablettes de chocolat', C+'bar_of_chocolate', 256), I('Brioches', C+'sweet_roll', 160)]),
 ('Les confiseurs', 'Trempés un à un sous le bec verseur.', C+'chocolate_glazed_berries', [I('Baies au chocolat', C+'chocolate_glazed_berries', 320), I('Pommes au miel', C+'honeyed_apple', 128)]),
 ('Le salon de thé', 'Artistes et inventeurs s’y retrouvent.', F+'fruit_salad', [I('Salades de fruits', F+'fruit_salad', 160), I('Gâteaux', M+'cake', 128), I('Tartes au chocolat', F+'chocolate_pie', 96)]),
 ('Le goûter', 'Miel, biscuit, chocolat : ta première chaîne.', A+'barre_chocolatee', [I('Barres chocolatées', A+'barre_chocolatee', 288)]),
 ('Les noces ducales', 'Toute l’Europe est à table.', A+'macaron', [I('Macarons', A+'macaron', 512), I('Jambons au miel', F+'honey_glazed_ham_block', 48)]),
 # Industrie : plats inédits faits avec les plats précédents
 ('La friterie', 'Coupées à la scie, frites à l’huile de graines.', A+'frites', [I('Frites', A+'frites', 1024), I('Hamburgers', F+'hamburger', 192)]),
 ('La conserverie', 'Le ragoût qui ne se gâte jamais.', A+'conserve_ragout', [I('Ragoûts en conserve', A+'conserve_ragout', 512)]),
 ('La tourte de l’usine', 'Deux croûtes, une farce, un four.', A+'tourte', [I('Tourtes', A+'tourte', 384)]),
 ('Le triple burger', 'Deux tours complets de la chaîne.', A+'triple_burger', [I('Triples burgers', A+'triple_burger', 224)]),
 ('La pause de midi', 'Toute l’usine s’arrête en même temps.', A+'gamelle', [I('Gamelles', A+'gamelle', 160), I('Frites', A+'frites', 1024)]),
 # Moderne : longues chaînes d’assemblage
 ('Le bar à makis', 'Roulés, pressés, tranchés.', A+'maki', [I('Makis', A+'maki', 3072), I('Frites', A+'frites', 768)]),
 ('La pizzeria', 'Livrée en trente minutes.', A+'pizza', [I('Pizzas', A+'pizza', 640)]),
 ('Une soirée à l’opéra', 'Quatre couches de thé, crème et chocolat.', A+'opera', [I('Opéras', A+'opera', 512)]),
 ('Trois étages de lasagnes', 'Chaque couche repasse par la chaîne.', A+'lasagnes', [I('Lasagnes', A+'lasagnes', 320)]),
 ('Trois étoiles', 'Un menu complet sous cloche.', A+'menu_gastronomique', [I('Menus gastronomiques', A+'menu_gastronomique', 192)]),
 # Futur : la cuisine surchauffée
 ('Les perles de saveur', 'Une bouchée, un souvenir.', A+'perle_saveur', [I('Perles de saveur', A+'perle_saveur', 4096), I('Macarons', A+'macaron', 1024)]),
 ('Le steak de synthèse', 'Affiné trois fois, saisi au feu des âmes.', A+'steak_synthese', [I('Steaks de synthèse', A+'steak_synthese', 512), I('Lasagnes', A+'lasagnes', 256)]),
 ('Le cube nutritif', 'Un repas entier dans un centimètre cube.', A+'cube_nutritif', [I('Cubes nutritifs', A+'cube_nutritif', 1536), I('Triples burgers', A+'triple_burger', 512)]),
 ('Le peuple des étoiles', 'Les navettes emportent leurs repas.', A+'repas_orbital', [I('Repas orbitaux', A+'repas_orbital', 192), I('Menus gastronomiques', A+'menu_gastronomique', 256)]),
 ('Le banquet stellaire', 'Un plat de chaque âge, sur une seule table.', A+'banquet_stellaire', [I('Banquets stellaires', A+'banquet_stellaire', 64), I('Repas orbitaux', A+'repas_orbital', 64)]),
]

# Après l'âge 8 : commandes infinies tirées au sort, +25 % à chaque fois.
CONTRACTS = [
 ('Ravitaillement orbital', 'Contrat infini.', A+'repas_orbital', [I('Repas orbitaux', A+'repas_orbital', 432)]),
 ('Congrès galactique', 'Contrat infini.', A+'banquet_stellaire', [I('Banquets stellaires', A+'banquet_stellaire', 76)]),
 ('Rations de colonie', 'Contrat infini.', A+'cube_nutritif', [I('Cubes nutritifs', A+'cube_nutritif', 4992)]),
 ('Restaurant du dôme', 'Contrat infini.', A+'menu_gastronomique', [I('Menus gastronomiques', A+'menu_gastronomique', 1216)]),
 ('Bal des ambassadeurs', 'Contrat infini.', A+'macaron', [I('Macarons', A+'macaron', 9216), I('Opéras', A+'opera', 2688)]),
 ('Flotte marchande', 'Contrat infini.', A+'steak_synthese', [I('Steaks de synthèse', A+'steak_synthese', 1984)]),
 ('Nostalgie terrienne', 'Contrat infini.', A+'gamelle', [I('Gamelles', A+'gamelle', 960), I('Pizzas', A+'pizza', 3328)]),
 ('Festival des saveurs', 'Contrat infini.', A+'perle_saveur', [I('Perles de saveur', A+'perle_saveur', 22528)]),
]

# Appétit : à partir de l'âge 8 la ville mange chaque minute une part (%) de la commande en cours.
# Un quart de commande atteint n'est jamais reperdu. Étape → % par minute ; les contrats infinis valent APPETIT[-1].
APPETIT = {35: 1, 36: 1, 37: 1, 38: 2, 39: 2, 40: 2}

REWARDS = [round(100 * 1.22 ** i / 10) * 10 for i in range(40)] + [60000] * len(CONTRACTS)
POP = [round(5 * (400000 ** (i / 40))) for i in range(41)]

# Le quai n'accepte que ce qui se mange. Prix = ingrédients + travail de chaque machine traversée (cuisine.cost).
PRICES = {i: max(1, round(cuisine.cost(i))) for i in [*cuisine.RAW, *cuisine.KNOWN, *cuisine.RECIPES]
          if i[0] != '~' and i not in cartes.INVENDABLE | {M+'bone_meal'} | {M+x for x in 'wheat_seeds bowl gold_ingot iron_ingot glowstone_dust beef chicken mutton porkchop cod egg sugar_cane cactus bamboo nether_wart melon red_mushroom brown_mushroom'.split()} | {C+'golden_sheet', C+'iron_sheet', A+'boite_vide', A+'conserve_ouverte', F+'ham', F+'pumpkin_slice'}}
PRICES |= {i: 7 for i in MEAT} | {M+'melon_slice': 1, M+'mushroom_stew': 8, M+'golden_carrot': 8, F+'grilled_salmon': 16, F+'chicken_soup': 14, F+'noodle_soup': 20, F+'fried_rice': 14,
           F+'stuffed_pumpkin_block': 24, F+'steak_and_potatoes': 18, F+'mutton_wrap': 16, F+'chicken_sandwich': 16, F+'sweet_berry_cheesecake': 30, F+'rice_roll_medley_block': 40, F+'cod_roll': 6, F+'salmon_roll': 6}

COMMANDES = {v: cartes.commandes(v, sys.modules[__name__]) for v in range(1, len(cartes.VILLES) + 1)}   # {ville: {étape: (plats, prime)}}

def geo(base, k, n): return [round(base * k ** i / 10) * 10 for i in range(n)]
# (titre, description, icône, coûts par niveau)
BOOSTS = [
 ('Nouvel îlot', 'Une île neuve, reliée par un pont', M+'grass_block', [500, 3000, 15000, 75000]),
 ('Commerce', '+20 % de couronnes par vente', M+'gold_ingot', geo(200, 1.6, 20)),
 ('Terres fertiles', 'Tout pousse plus vite', M+'bone_meal', geo(400, 2.6, 5)),
 ('Contremaître', 'Mine : +25 % de production', M+'iron_pickaxe', geo(600, 2.2, 8)),
 ('Main-d’œuvre', 'Machines Create 10 % plus rapides', C+'cogwheel', geo(1500, 3, 8)),
 ('Négociation', 'Commandes de la ville −5 %', M+'writable_book', geo(500, 3.2, 5)),
 ('Ateliers', 'La ville cuisine +10 % pour toi', M+'emerald', geo(1000, 1.7, 12)),
 ('Colis mystère', 'Un lot surprise, selon l’âge', M+'chest', geo(150, 1.9, 8)),
]

# Butins : (objet, min, max, poids)
# Foreuses de la mine, trois par étage : (nom, minerai, une fois fondu, bloc, production par minute et par niveau, prix du niveau 1). Chaque niveau coûte MINE_HAUSSE fois le précédent ; tous les MINE_PALIER niveaux, ×2.
FOREUSES = [('Charbon', M+'coal', M+'coal', 'coal_ore', 1.3, 40), ('Cuivre', M+'raw_copper', M+'copper_ingot', 'copper_ore', 1.3, 60), ('Fer', M+'raw_iron', M+'iron_ingot', 'iron_ore', 1.2, 90),
            ('Zinc', C+'raw_zinc', C+'zinc_ingot', 'create:deepslate_zinc_ore', .75, 250), ('Redstone', M+'redstone', M+'redstone', 'deepslate_redstone_ore', .75, 400), ('Or', M+'raw_gold', M+'gold_ingot', 'deepslate_gold_ore', .4, 800),
            ('Quartz', M+'quartz', M+'quartz', 'nether_quartz_ore', .75, 2500), ('Glowstone', M+'glowstone_dust', M+'glowstone_dust', 'glowstone', 1, 3500), ('Lapis', M+'lapis_lazuli', M+'lapis_lazuli', 'lapis_ore', .4, 3000),
            ('Obsidienne', M+'obsidian', M+'obsidian', 'crying_obsidian', .2, 10000), ('Émeraude', M+'emerald', M+'emerald', 'emerald_ore', .06, 15000), ('Diamant', M+'diamond', M+'diamond', 'diamond_ore', .06, 20000)]
MINE_HAUSSE, MINE_PALIER, MINE_MAX = 2, 5, 25
RESERVE = (3000, 45)                                              # une foreuse s'arrête quand sa réserve atteint 45 minutes de production, et au moins 3 000
FILON = 25                                                        # % de production en plus par Renaissance
# Se paient en minerai : (nom, âge requis, {n° de foreuse: quantité})
ETAGES = [('Ardoise', 2, {0: 150, 1: 150, 2: 120}), ('Nether', 4, {3: 800, 4: 800, 5: 200}), ('End', 6, {6: 2000, 7: 2500, 8: 800})]
FONDERIE = [('Broyeur', 1, {0: 20, 1: 12}), ('Laverie', 3, {2: 600, 3: 250}), ('Haut fourneau', 5, {4: 2800, 6: 1500})]
# Le phare, grand chantier de la ville : (âge requis, couronnes, minerais). Douze étages, puis des rayons sans fin, PHARE_SUITE fois plus chers à chaque fois (couronnes, minerai). +PHARE_BONUS % de ventes chacun, pour toujours.
PHARE = [(1, 200, {0: 30, 1: 15}), (2, 1500, {0: 260, 1: 220, 2: 63}), (3, 5000, {0: 520, 1: 340, 2: 150, 3: 28}), (4, 20000, {0: 2100, 1: 2000, 3: 350, 5: 84}), (4, 40000, {0: 4200, 1: 3900, 2: 2600, 4: 280}), (5, 80000, {1: 6200, 3: 2400, 4: 2000, 8: 210}),
         (5, 130000, {0: 7000, 1: 5600, 2: 7000, 5: 490}), (6, 250000, {0: 8400, 3: 2800, 4: 2500, 8: 490}), (7, 600000, {1: 20000, 2: 17000, 5: 1800, 6: 2200}), (7, 1000000, {0: 15000, 3: 7000, 7: 1800, 8: 1200}), (8, 2000000, {2: 24000, 4: 4500, 6: 2800, 9: 290}), (8, 3500000, {1: 17000, 3: 5600, 4: 5000, 5: 2100, 11: 35})]
PHARE_SUITE, PHARE_BONUS, PHARE_MAX = (1.6, 1.1), 5, 40
# Main-d'œuvre : % de tours en plus par niveau pour les machines Create (generator/mod/Cadence.java).
OUVRIERS = 10
# Ateliers de la ville : part de ta cadence qu'elle copie (une sur ATELIER[0]), % en plus par niveau du boost, % en plus au palier 6.
ATELIER = (6, 10, 50)
CRATE = [('bone_meal', 8, 16, 5), ('leather', 4, 8, 4), ('slime_ball', 4, 8, 4), ('ender_pearl', 1, 4, 3), ('blaze_powder', 2, 6, 3), ('experience_bottle', 4, 12, 4), ('bee_nest', 1, 1, 1), ('lava_bucket', 1, 1, 2),
         ('emerald', 2, 6, 2), ('diamond', 1, 2, 1), ('golden_apple', 1, 2, 1), ('saddle', 1, 1, 1)]
# Chaque âge ouvre une famille d'ingrédients : de nouvelles fermes à bâtir, jamais toutes d'avance.
# (nom, [(prix en blé, objet vendu, quantité)]) ; le grainetier et les colis ne proposent que les familles déjà ouvertes.
SAISONS = [
 ('blé, patate, carotte, bœuf', [(4, M+'carrot', 2), (4, M+'potato', 2), (4, M+'oak_sapling', 2), (32, M+'cow_spawn_egg', 1)]),
 ('cacao, betterave, œuf, citrouille, sucre', [(8, M+'cocoa_beans', 4), (8, M+'jungle_sapling', 2), (4, M+'beetroot_seeds', 4), (4, M+'pumpkin_seeds', 2), (4, M+'sugar_cane', 2), (24, M+'chicken_spawn_egg', 1)]),
 ('riz, tomate, morue', [(8, F+'rice', 4), (4, F+'tomato_seeds', 4), (32, M+'cod_bucket', 1)]),
 ('chou, oignon, porc, mouton', [(4, F+'cabbage_seeds', 4), (8, F+'onion', 2), (32, M+'pig_spawn_egg', 1), (32, M+'sheep_spawn_egg', 1)]),
 ('baies, melon, pomme, miel', [(4, M+'sweet_berries', 2), (4, M+'melon_seeds', 2), (48, M+'bee_spawn_egg', 1)]),
 ('champignon brun, cactus, huile de graines', [(8, M+'brown_mushroom', 4), (8, M+'cactus', 2)]),
 ('algue, bambou, baies lumineuses', [(4, M+'kelp', 2), (8, M+'bamboo', 2), (8, M+'glow_berries', 2)]),
 ('verrue du Nether, champignon rouge, chorus', [(16, M+'nether_wart', 4), (8, M+'red_mushroom', 4), (32, M+'chorus_flower', 1), (8, M+'end_stone', 4)]),
]
# Budget de matériaux pour les machines et le confort, en plus de ce que réclament les recettes
MACHINES = {'iron': 1800, 'copper': 1200, 'zinc': 800, 'gold': 250, 'coal': 1800, 'redstone': 500, 'lapis': 80, 'diamond': 40, 'quartz': 500, 'glowstone': 200, 'andesite': 2500, 'netherrack': 900, 'lava': 80, 'soul_sand': 48, 'obsidian': 60, 'emerald': 24}

# Cadeaux offerts à chaque joueur à la fin d'un âge : de quoi cuisiner les plats du suivant
GIFTS = [[M+'cocoa_beans*8', M+'jungle_sapling*4', M+'beetroot_seeds*8', M+'pumpkin_seeds*4', M+'chicken_spawn_egg*4', F+'cooking_pot*1', C+'andesite_alloy*32', C+'goggles*1'],
         [F+'rice*16', F+'tomato_seeds*8', M+'cod_bucket*2', C+'mechanical_mixer*1', C+'basin*2', C+'water_wheel*2', C+'belt_connector*8', C+'andesite_funnel*8'],
         [F+'cabbage_seeds*8', F+'onion*8', M+'pig_spawn_egg*2', M+'sheep_spawn_egg*2', C+'mechanical_press*1', C+'mechanical_saw*1', C+'mechanical_crafter*9'],
         [M+'sweet_berries*8', M+'melon_seeds*4', M+'bee_nest*2', M+'bee_spawn_egg*4', C+'blaze_burner*2', C+'spout*2', C+'fluid_tank*4', C+'mechanical_pump*2', C+'fluid_pipe*16', C+'deployer*2'],
         [M+'brown_mushroom*16', M+'cactus*8', C+'deployer*2', C+'depot*4', C+'brass_casing*16', C+'zinc_ingot*32'],
         [M+'kelp*16', M+'bamboo*8', M+'glow_berries*8', C+'deployer*4', C+'spout*2', C+'mechanical_arm*2', C+'brass_funnel*8', C+'steam_engine*2'],
         [M+'nether_wart*16', M+'soul_sand*16', M+'red_mushroom*16', M+'chorus_flower*4', M+'end_stone*16', C+'blaze_cake*32', M+'lava_bucket*4', C+'blaze_burner*4', C+'encased_fan*2', M+'glowstone_dust*64', C+'mechanical_crafter*16', C+'precision_mechanism*4'],
         [M+'beacon*1', M+'nether_star*1', M+'netherite_ingot*4']]

# Guide technique : (id, parent, titre, explication, icône/objet, couronnes)
TECH = [
 ('marmite', None, 'À la marmite', 'Pose une marmite sur un feu de camp : elle cuisine les plats de Farmer’s Delight.', F+'cooking_pot', 30),
 ('alliage', None, 'Tout commence ici', 'Fabrique de l’alliage d’andésite : andésite + pépites de fer ou de zinc.', C+'andesite_alloy', 30),
 ('arbre', 'alliage', 'Ça tourne !', 'Fabrique un arbre : il transmet la rotation en ligne droite.', C+'shaft', 20),
 ('engrenage', 'arbre', 'Rouage', 'Fabrique une roue dentée. Petite contre grande = vitesse ×2.', C+'cogwheel', 20),
 ('roue', 'arbre', 'L’eau travaille pour toi', 'Fabrique une roue à eau, et fais couler de l’eau dessus.', C+'water_wheel', 60),
 ('moulin', 'roue', 'Le vent aussi', 'Fabrique un palier d’éolienne : plus il porte de voiles, plus il est fort.', C+'windmill_bearing', 120),
 ('vapeur', 'moulin', 'À toute vapeur', 'Fabrique une machine à vapeur, à poser sur une chaudière chauffée.', C+'steam_engine', 600),
 ('moisson', 'moulin', 'Moissonneuse', 'Des moissonneuses sur un palier mécanique récoltent tes champs.', C+'mechanical_harvester', 120),
 ('tapis', 'arbre', 'Tapis roulant', 'Fabrique des tapis et relie tes cuisines au quai.', C+'belt_connector', 60),
 ('entonnoir', 'tapis', 'Livraison automatique', 'Pose un entonnoir face au tonneau du quai : les plats se vendent seuls !', C+'andesite_funnel', 80),
 ('ventilateur', 'tapis', 'Four géant', 'Un ventilateur devant du feu fume les plats, devant du feu des âmes il les hante.', C+'encased_fan', 100),
 ('meule', 'engrenage', 'Farine maison', 'Fabrique une meule : elle moud le blé en farine.', C+'millstone', 60),
 ('pate', 'meule', 'La pâte', 'Farine + eau. La base du pain, des pâtes, des pizzas et des lasagnes.', C+'dough', 40),
 ('presse', 'meule', 'Aplatir', 'Fabrique une presse mécanique : pâte étalée, fromage, conserves.', C+'mechanical_press', 120),
 ('mixeur', 'presse', 'Le mélangeur', 'Au-dessus d’un bassin chauffé, il remplace la marmite : riz, ragoûts, ratatouilles.', C+'mechanical_mixer', 150),
 ('scie', 'presse', 'La découpe', 'La scie mécanique débite bacon, pâtes fraîches et frites.', C+'mechanical_saw', 120),
 ('etabli', 'mixeur', 'L’établi mécanique', 'Il suit une recette de fabrication sans toi. Relie-en plusieurs.', C+'mechanical_crafter', 200),
 ('blaze', 'mixeur', 'Chaud devant', 'Un brûleur à Blaze sous un bassin cuit les recettes « chauffées ».', C+'blaze_burner', 200),
 ('bec', 'blaze', 'Le bec verseur', 'Il nappe de miel, de chocolat ou de lait tout ce qui passe dessous.', C+'spout', 200),
 ('chocolat', 'bec', 'Chocolatier', 'Cacao + sucre + lait, chauffés puis compactés.', C+'bar_of_chocolate', 200),
 ('deployeur', 'bec', 'La main mécanique', 'Le déployeur garnit un plat posé sur un tapis.', C+'deployer', 250),
 ('chaine', 'deployeur', 'Chaîne d’assemblage', 'Un plat repasse plusieurs fois sous les mêmes machines. Commence par la barre chocolatée.', A+'barre_chocolatee', 800),
 ('bras', 'chaine', 'Le bras mécanique', 'Il sert plusieurs machines à la fois.', C+'mechanical_arm', 500),
 ('etoile', 'chaine', 'Sous la cloche', 'Réunis cinq plats dans un menu gastronomique.', A+'menu_gastronomique', 3000),
 ('surchauffe', 'etoile', 'Surchauffe', 'Un gâteau de Blaze surchauffe le brûleur : les saveurs cristallisent.', A+'perle_saveur', 5000),
]

# Livre de recettes et paliers de production : chaque plat vendu pour la première fois rapporte +1 % sur toutes les ventes ;
# un plat vendu S, 8·S puis 64·S fois se vend ×2, ×4 puis ×8. S = la plus grosse commande de ce plat, et au moins 1 500 couronnes de ventes.
SANS_PALIER = {F+x for x in 'wheat_dough cabbage_leaf pie_crust beef_patty minced_beef raw_pasta bacon cake_slice salmon_roll grilled_salmon rice_roll_medley_block'.split()} | {C+x for x in 'dough wheat_flour'.split()} | {M+x for x in 'sugar melon_slice cooked_salmon cooked_rabbit'.split()} \
    | {A+x for x in 'batonnets tourte_crue pate_etalee pizza_crue lasagnes_crues creme_patissiere pate_macaron coque trame_proteique steak_synthese_cru'.split()} | cartes.PREPARATIONS


def livre():
    """{plat: seuil du premier palier}, du plat le moins cher au plus cher ; les spécialités des villes d'après viennent à la fin, ville par ville."""
    from .cuisine import RAW
    out = {}; villes = [x for l, *_ in cartes.VILLES for x in l]
    for i, p in sorted(PRICES.items(), key=lambda x: x[1]):
        if i in RAW or i in SANS_PALIER or i in villes: continue
        out[i] = max([rond(1500 / p)] + [n for q in QUESTS for _, ids, n in q[3] if i in ids])
    for v in range(1, len(cartes.VILLES) + 1):
        c = [x for s, (l, _) in COMMANDES[v].items() if s < 40 for x in l]
        for i in cartes.VILLES[v - 1][0]: out[i] = max([rond(1500 / PRICES[i])] + [n for _, ids, n in c if i in ids])
    return out


# Kit offert une fois à chaque joueur, pour lancer une première machine sans rien fabriquer.
KIT = [(M+'stone_pickaxe', 1), (M+'torch', 16), (C+'water_wheel', 1), (C+'shaft', 8), (C+'cogwheel', 4), (C+'millstone', 1), (C+'andesite_funnel', 2), (M+'water_bucket', 1)]

# Un pouvoir permanent par âge : (nom, effet affiché, icône)
POUVOIRS = [('Pied léger', 'Tu cours 20 % plus vite.', M+'leather_boots'), ('Pas de géant', 'Tu montes un bloc sans sauter.', M+'copper_block'), ('Table ouverte', 'Tu n’as plus jamais faim sur ton île.', M+'golden_apple'), ('Bras longs', 'Tu poses et casses 3 blocs plus loin.', M+'stick'),
 ('Main de maître', 'Tu mines deux fois plus vite.', M+'diamond_pickaxe'), ('Éclairage public', 'Tu vois la nuit comme en plein jour.', M+'lantern'), ('Livraison prioritaire', 'Les commandes express paient double.', M+'clock'), ('Antigravité', 'Tu voles : saute deux fois.', M+'elytra')]

# Style de l'île du port à chaque âge : sol, mur, toit, poteau, place, allée, clôture, lumière
STYLES = [('spruce_planks', 'stripped_spruce_wood', 'dark_oak_slab', 'stripped_dark_oak_log', 'smooth_stone', 'dirt_path', 'spruce_fence', 'lantern'),
 ('acacia_planks', 'mud_bricks', 'acacia_slab', 'stripped_acacia_log', 'packed_mud', 'coarse_dirt', 'acacia_fence', 'lantern'),
 ('smooth_sandstone', 'smooth_quartz', 'waxed_cut_copper_slab', 'quartz_pillar', 'cut_sandstone', 'sandstone', 'sandstone_wall', 'lantern'),
 ('stone_bricks', 'white_terracotta', 'spruce_slab', 'dark_oak_log', 'mossy_stone_bricks', 'cobblestone', 'cobblestone_wall', 'soul_lantern'),
 ('polished_granite', 'calcite', 'brick_slab', 'bricks', 'polished_diorite', 'polished_andesite', 'brick_wall', 'lantern'),
 ('deepslate_tiles', 'bricks', 'deepslate_tile_slab', 'create:industrial_iron_block', 'create:cut_andesite_bricks', 'stone_bricks', 'iron_bars', 'soul_lantern'),
 ('light_gray_concrete', 'white_concrete', 'smooth_quartz_slab', 'gray_concrete', 'smooth_stone', 'gray_concrete', 'light_gray_stained_glass_pane', 'lantern'),
 ('white_concrete', 'cyan_stained_glass', 'dark_prismarine_slab', 'sea_lantern', 'dark_prismarine', 'light_blue_concrete', 'cyan_stained_glass_pane', 'end_rod')]

# À plusieurs : taille des commandes, primes, impôts et prix des boosts (%) selon le nombre de joueurs présents quand la commande arrive.
JOUEURS = [100, 160, 220, 270, 310, 345, 375, 400]
# Le jeu suit les arrivées et les départs en direct : secondes d'attente avant d'ajuster (à l'arrivée, au départ). Un départ attend plus : une déconnexion ne change rien.
DELAI = (15, 120)
# Seul, personne ne partage le travail : SOLO % des plats demandés, chaque plat payé 100/SOLO fois plus, même prime. C'est l'effort de chacun à trois (220 / 3 = 73 %).
SOLO = 75
SOLO_MINE = 115                                                   # seul, la partie est plus courte : les foreuses tournent un peu plus vite (%)

# Combo : plafond = 1 + 2 × ventes de la dernière minute (au prix de base) / ce seuil (âges 1 à 8), ×3 au plus. +1 % toutes les 3 s jusqu'au plafond, −2 % par seconde au-dessus.
COMBO = [40, 100, 200, 400, 800, 2000, 4000, 10000]

# Goûts de la ville, en millièmes : plancher, plafond, envie qui revient chaque minute. Vendre pour un seuil de combo (prix de base) en retire 100.
GOUT = (500, 2000, 20)
# Levain : +2 % de ventes par niveau, 50 niveaux ; le niveau n demande 5 × n² minutes de jeu nourri.
LEVAIN = (2, 50)
# Musée : étoiles en plus à chaque Renaissance, par vestige déjà exposé ; 16 vestiges au plus.
VESTIGE = 1

# Boosts à paliers : {n° du boost: {niveau: effet ajouté}}
JALONS = {2: {10: '2e tonneau de vente', 20: '1 vente sur 10 paie triple'}, 
          5: {4: 'le combo retombe 2 fois moins vite'}, 6: {5: 'commandes express 2 fois plus souvent'}, 7: {6: 'ateliers +50 %', 12: 'un colis gratuit toutes les 10 min'}}

# Renaissance : étoiles gagnées = 10 + 2 par contrat infini rempli (20 au plus) ; chaque renaissance ajoute REN_COMMANDE % aux commandes et aux primes, et REN_PRIX % aux prix de la boutique, car les bonus gardés multiplient les ventes.
REN_COMMANDE, REN_PRIX = 30, 300
# (nom, effet par niveau, icône, prix en étoiles de chaque niveau). Chef étoilé : les plats les moins chers d'abord, un cinquième du livre par niveau.
ETOILES = [('Renommée', 'Ventes +25 %', M+'emerald', list(range(2, 12))), ('Trésor enterré', 'Repars avec 2 000 couronnes, ×5 par niveau', M+'chest', [2, 4, 6, 8, 10]), ('Grand combo', 'Combo maximum : +1', M+'blaze_powder', [8, 16]),
           ('Remise fidélité', 'Boutique et marché −10 %', M+'gold_nugget', [3, 5, 7, 9, 11]), ('Réputation', 'Âge 8 : la ville mange 1/3 de moins', M+'writable_book', [5, 10, 15]), ('Chef étoilé', 'Garde le palier ×2 d’un plat sur cinq', M+'gold_ingot', [4, 6, 8, 10, 12])]
TRESOR = [2000 * 5 ** l for l in range(5)]

# Commandes express : toutes les 10 minutes, 8 minutes pour livrer un vingtième d'une commande récente.
XP_ATTENTE, XP_DUREE = 600, 480


def express(i):
    """(nom, plats acceptés, quantité, prime) de la commande express tirée de la quête i."""
    nom, ids, n = QUESTS[i][3][i % len(QUESTS[i][3])]; p = min(PRICES[x] for x in ids); q = max(1 if p > 50 else 4, round(n / 20))
    return nom, ids, q, rond(REWARDS[i] / 10 + 2 * p * q)


# Marché : (rayon, icône, marge, [(objet, lot, valeur à l'unité, âge de mise en vente)])
# La valeur vient des recettes : matériaux bruts comptés en couronnes (fer 10, cuivre 5, zinc 8, or 25…). La marge paie le minage ou l'assemblage évité.
# Les prix montent de 40 % par âge, quand les revenus font ×2 à ×3 : acheter reste un choix, mais pèse de moins en moins.
INFLATION = 1.4
MARCHE = [
 ('Minerais', M+'iron_ingot', 1.5, [(M+'andesite', 32, 1, 1), (M+'coal', 16, 4, 1), (M+'copper_ingot', 16, 5, 1), (M+'iron_ingot', 16, 10, 1), (C+'zinc_ingot', 16, 8, 1), (M+'redstone', 16, 5, 2), (M+'lapis_lazuli', 16, 8, 2), (M+'gold_ingot', 16, 25, 3), (M+'quartz', 16, 12, 4), (M+'glowstone_dust', 16, 6, 4),
   (M+'obsidian', 4, 30, 4), (M+'netherrack', 32, 2, 4), (M+'soul_sand', 8, 15, 5), (M+'lava_bucket', 1, 45, 5), (M+'emerald', 1, 120, 5), (M+'diamond', 1, 250, 5)]),
 ('Alliages et pièces', C+'andesite_alloy', 2, [(C+'andesite_alloy', 16, 3, 1), (C+'iron_sheet', 16, 10.5, 3), (C+'copper_sheet', 16, 5.5, 3), (C+'golden_sheet', 16, 25.5, 4), (C+'brass_ingot', 16, 8, 5), (C+'brass_sheet', 16, 8.5, 5), (C+'rose_quartz', 4, 53, 5), (C+'electron_tube', 4, 26, 5), (C+'precision_mechanism', 1, 170, 6), (C+'sturdy_sheet', 4, 40, 6),
   (C+'andesite_casing', 8, 7.5, 1), (C+'copper_casing', 8, 9.5, 4), (C+'brass_casing', 8, 11.5, 5), (C+'railway_casing', 2, 52, 6)]),
 ('Énergie et rouages', C+'cogwheel', 2.5, [(C+'shaft', 16, 1, 1), (C+'cogwheel', 8, 3, 1), (C+'large_cogwheel', 8, 4, 1), (C+'hand_crank', 1, 6, 1), (C+'water_wheel', 1, 9.5, 1), (C+'large_water_wheel', 1, 18, 2), (C+'gearbox', 1, 28, 1), (C+'vertical_gearbox', 1, 28, 1), (C+'clutch', 1, 14, 2), (C+'gearshift', 1, 18, 2), (C+'encased_chain_drive', 4, 11.5, 2), (C+'adjustable_chain_gearshift', 1, 36, 5),
   (C+'windmill_bearing', 1, 12, 2), (C+'white_sail', 8, 6.5, 2), (C+'speedometer', 1, 53, 3), (C+'stressometer', 1, 53, 3), (C+'steam_engine', 1, 60, 6), (C+'sequenced_gearshift', 1, 41, 5), (C+'rotation_speed_controller', 1, 182, 6), (C+'goggles', 1, 32, 1), (C+'wrench', 1, 60, 1)]),
 ('Machines', C+'mechanical_press', 2.5, [(C+'millstone', 1, 14, 1), (C+'basin', 1, 14, 2), (C+'depot', 1, 11, 2), (C+'mechanical_mixer', 1, 71, 3), (C+'mechanical_press', 1, 99, 4), (C+'mechanical_saw', 1, 50, 4), (C+'encased_fan', 1, 54, 3), (C+'mechanical_crafter', 3, 14, 4), (C+'mechanical_harvester', 1, 40, 3), (C+'mechanical_plough', 1, 47, 3), (C+'mechanical_drill', 1, 26, 3), (C+'mechanical_bearing', 1, 12, 3), (C+'mechanical_piston', 1, 12, 3), (C+'rope_pulley', 1, 27, 3), (C+'linear_chassis', 4, 6.5, 3), (C+'radial_chassis', 4, 6.5, 3), (C+'super_glue', 1, 32, 3),
   (C+'deployer', 1, 65, 5), (C+'spout', 1, 20, 5), (C+'item_drain', 1, 14, 5), (C+'empty_blaze_burner', 1, 45, 4), (C+'blaze_burner', 1, 100, 5), (C+'crushing_wheel', 2, 45, 6), (C+'mechanical_arm', 1, 207, 6), (C+'weighted_ejector', 1, 42, 4)]),
 ('Logistique', C+'belt_connector', 2.5, [(C+'belt_connector', 4, 6.5, 1), (C+'andesite_funnel', 2, 6, 2), (C+'andesite_tunnel', 2, 6, 2), (C+'chute', 4, 8, 2), (C+'item_vault', 1, 30, 3), (C+'portable_storage_interface', 1, 16, 3), (C+'filter', 1, 11, 3), (C+'brass_funnel', 2, 16.5, 5), (C+'brass_tunnel', 2, 20.5, 5), (C+'smart_chute', 1, 40, 5), (C+'content_observer', 1, 64, 5), (C+'stockpile_switch', 1, 69, 5), (C+'attribute_filter', 1, 20, 5),
   (C+'packager', 1, 63, 5), (C+'package_frogport', 1, 43, 5), (C+'stock_link', 1, 67, 6), (C+'stock_ticker', 1, 94, 6), (C+'redstone_requester', 1, 83, 6), (C+'display_link', 1, 50, 5), (C+'track', 16, 5, 6), (C+'track_station', 1, 60, 6), (C+'controls', 1, 224, 6)]),
 ('Fluides', C+'fluid_tank', 2.5, [(C+'fluid_pipe', 8, 4.5, 5), (C+'mechanical_pump', 1, 10, 5), (C+'fluid_tank', 1, 19.5, 5), (C+'fluid_valve', 1, 15.5, 5), (C+'smart_fluid_pipe', 1, 36, 5), (C+'hose_pulley', 1, 45, 5), (C+'portable_fluid_interface', 1, 18, 5)]),
]


def rond(x):
    """Arrondi à deux chiffres significatifs, pour des étiquettes lisibles."""
    k = 10 ** max(0, len(str(int(x))) - 2); return max(1, int(round(x / k) * k))


def prix_marche(marge, lot, valeur, age): return rond(marge * lot * valeur * INFLATION ** (age - 1))


GUIDE = [
 '§lARCHIPEL§r\n\nTu as une île. En face, une tribu vient de s’installer, et elle a faim.\n\nCuisine pour elle, et regarde-la traverser les âges… jusqu’au futur.',
 '§lVendre§r\n\nLe tonneau du §6quai§r (à l’est) avale chaque seconde tout ce qui se mange.\n\nPlus un plat est long à préparer, plus il rapporte de §6couronnes§r.\n\nUn entonnoir Create suffit à l’alimenter !\n\nLa caisse, en bas à gauche, est §6commune§r.',
 '§lLes quêtes§r\n\nLa ville ne commande que de la nourriture, chaque fois plus élaborée.\n\nLa commande est à droite de l’écran. Toutes les quêtes : touche §9L§r.\n\nCinq quêtes = un nouvel âge.',
 '§lLa cuisine§r\n\n§6Âges 1-2§r : à la main\n§6Âges 3-4§r : Farmer’s Delight\n§6Âge 5§r : douceurs de Create\n§6Dès l’âge 5§r : plats inédits, faits avec les précédents\n\nGarde tes anciennes chaînes : tout ressert !',
 '§lAutomatiser§r\n\nLa marmite cuisine à la main. Un §6mélangeur§r sur un §6bassin chauffé§r fait les mêmes plats tout seul.\n\nVise un plat et tape §9R§r pour voir ses recettes, §9U§r pour ses usages.',
 '§lManquer de rien§r\n\n• Lait : riz + eau au mélangeur\n• Miel : sucre + eau, chauffés\n• Haché : farine + riz cuit + betterave, chauffés\n\nPlus besoin d’élevage géant.',
 '§lL’appétit§r\n\nÀ l’§6âge futuriste§r, la ville mange pendant que tu cuisines : 1 à 2 % de la commande disparaissent chaque minute.\n\nChaque §6quart§r atteint est acquis.\n\nProduis vite, ou stocke avant de livrer.',
 '§lLe grainetier§r\n\nÀ l’est de la boutique, il échange ton blé contre des graines, des pousses et des bêtes.\n\nÀ chaque âge, il propose une §6nouvelle famille§r d’ingrédients : à toi de bâtir la ferme !',
 '§lBien démarrer§r\n\nTu as déjà une roue à eau, des arbres, des rouages, une meule et des entonnoirs : de quoi moudre ton blé.\n\nL’§6arbre automatique§r, au sud de la place, pousse et se coupe tout seul. Prends le bois dans son tonneau.',
 '§lLa grotte§r\n\nAu sud, au bout du pont. Charbon, cuivre, fer et zinc à la pioche, puis plus rare tout en bas.\n\nLes filons §6repoussent§r toutes les 5 à 10 minutes selon votre nombre, quand tu t’en éloignes.\n\nTrois coffres t’y attendent.',
 '§lLe fossile§r\n\nTout au fond de la grotte, un vieux squelette. Ses os §6repoussent§r avec les filons.\n\nUn bloc d’os donne 9 §6poudres d’os§r.\n\nClique avec sur tes cultures : elles poussent aussitôt.',
 '§lSeul ou à plusieurs§r\n\nQuelqu’un arrive ou part ? Commande, prix et mine s’ajustent tout seuls, sans rien perdre de ta progression.\n\n§6Seul§r : un quart de plats en moins, un tiers de couronnes en plus par vente.\n\n§6À plusieurs§r : commandes, primes et prix plus gros, mine plus rapide.',
 '§lLe marché§r\n\nLe §6marchand§r, près du quai, vend minerais, pièces et machines Create, sans les fabriquer.\n\nClic : un lot. Maj + clic : une pile.\n\nDe nouveaux objets à chaque âge. Les prix aussi suivent l’âge.',
 '§lExpress et paliers§r\n\n§6Commande express§r : une barre rouge en haut. Livre à temps, la prime tombe.\n\n§6Paliers§r : vends beaucoup d’un même plat, son prix passe ×2, ×4 puis ×8.',
 '§lLivre de recettes§r\n\nChaque plat vendu pour la première fois : §6+1 %§r sur toutes tes ventes, pour toujours.\n\nTon §6livre de recettes§r dit comment faire chaque plat. Perdu ? Tape §9/trigger livre§r.',
 '§lLes goûts de la ville§r\n\nElle se lasse de ce que tu vends trop : jusqu’à §6×0,5§r. Ce qui lui manque monte jusqu’à §6×2§r.\n\nSon envie du moment est à droite de l’écran, les autres dans ton livre de recettes.\n\nElle ne se lasse jamais de ce qu’elle commande.',
 '§lLe levain§r\n\nCette pâte vivante, près de la place, mange de la §6farine§r. Plus elle est vieille, plus toutes tes ventes rapportent.\n\nSans farine elle s’endort et son bonus s’arrête. Elle ne meurt jamais, même à la Renaissance.\n\nUn entonnoir peut la nourrir !',
 '§lLa ville t’imite§r\n\nÀ la fin de chaque âge, elle copie ton plat vedette et le cuisine §6seule, pour toujours§r : des couronnes chaque minute.\n\nCe plat ne lui manquera plus : passe à plus dur.\n\nAprès une Renaissance, chaque atelier rouvre à son âge.',
 '§lLe musée§r\n\nÀ chaque Renaissance, une île accueille un §6vestige§r de l’ancienne ville, avec tes records.\n\nChaque vestige exposé : §6+1 étoile§r à toutes les Renaissances suivantes.',
 '§lLa mine§r\n\nAu bout du pont, à l’est : marche sur une §6dalle jaune§r pour acheter ou améliorer une foreuse.\n\nTous les 5 niveaux : §6×2§r.\n\nChaque silo se vide à la main ou par entonnoir. Réserve pleine, la foreuse attend.',
 '§lDescendre§r\n\nLa §6fonderie§r multiplie le minerai jusqu’à ×4.\n\nCreuser un §6étage§r ouvre trois minerais et augmente toute la mine de 25 %.\n\nLa Renaissance ne touche pas à ta mine, et ajoute §6+25 %§r de production.',
 '§lLe phare§r\n\nÀ l’ouest, la ville bâtit un phare. Paie chaque étage en couronnes et en minerai, sur la dalle jaune.\n\nChaque étage : §6+5 %§r sur toutes tes ventes, pour toujours, même après une Renaissance.\n\nUne fois fini, tu peux allonger son rayon sans fin.',
 '§lTes pouvoirs§r\n\n' + '\n'.join(f'§6{a}.§r {n}' for a, (n, _, _) in enumerate(POUVOIRS, 1)) + '\n\nUn par âge atteint, à vie. L’île du port change aussi de style.',
 '§lÀ cultiver (1)§r\n\n'+'\n'.join(f'§6Âge {i+1}§r : {x[0]}' for i, x in enumerate(SAISONS[:4])),
 '§lÀ cultiver (2)§r\n\n'+'\n'.join(f'§6Âge {i+5}§r : {x[0]}' for i, x in enumerate(SAISONS[4:])),
 '§lBien cultiver§r\n\n• §6Cacao§r : sur un tronc d’arbre de la jungle.\n• §6Riz§r : dans l’eau, sur de la terre.\n• §6Chou§r : coupe-le au couteau.\n• §6Verrue§r : sur du sable des âmes.\n• §6Chorus§r : sur de la pierre de l’End.',
 '§lLes îlots§r\n\nLa boutique fait surgir quatre îlots, là où flottent les bouées.\n\nRien de ce que tu as construit n’est remplacé.',
 '§lLa boutique§r\n\nAu nord de l’île, fais un clic droit sur un comptoir pour acheter un boost.\n\nIls profitent à tous les joueurs.\n\nÀ certains niveaux, un §6vrai effet§r s’ajoute : second tonneau, ventes triplées…',
 '§lLe combo§r\n\nPlus tu produis chaque minute, plus tes prix montent, jusqu’à §6×3§r au seuil.\n\nÀ droite de l’écran : ta production et le seuil, au prix de base, sans tes bonus. À mi-chemin, le combo va jusqu’à ×2.\n\nSi l’usine ralentit, il retombe.',
 '§lÀ plusieurs§r\n\nLes commandes suivent le nombre de joueurs : §6×1,6§r à deux, §6×2,2§r à trois. Primes et boosts aussi.\n\nÀ trois, partagez-vous le travail : §6fermes§r, §6cuisine§r, §6livraison§r.\n\nUn colis mystère sert tout le monde.',
 '§lRenaissance§r\n\nUne fois la ville achevée, le §6marchand§r propose de tout recommencer.\n\nTu gardes constructions, îlots et pouvoirs. Une §6autre ville§r naît, plus dense et plus tôt futuriste : six t’attendent.\n\nTes §6étoiles§r achètent des bonus définitifs.',
 '§lLe quai de la ville§r\n\nLes tonneaux posés sur le quai d’en face paient §6+50 %§r.\n\nTapis, train ou bateau : à toi de trouver comment livrer là-bas.',
 '§lSous tes pieds§r\n\n§6Près du sol§r : charbon, fer, cuivre, zinc, andésite\n§6Plus bas§r : or, redstone, lapis\n§6Au fond§r : diamant, quartz, glowstone, obsidienne, netherrack\n\nInutile d’aller dans le Nether.\n\n§6Brûleur§r : brûleur vide + seau de lave + 2 poudres de glowstone.',
 '§lLes limites§r\n\nTu peux naviguer tout autour de ton île, jusqu’au quai de la ville.\n\nLa ville, elle, vit sa vie : elle se regarde grandir depuis l’eau.',
 '§lAstuces§r\n\n• Tout le sous-sol de ton île est truffé de filons.\n• Maintiens §9W§r sur un objet Create pour voir son tutoriel.\n• Perdu ? Tape §9/trigger ile§r pour revenir.',
]
