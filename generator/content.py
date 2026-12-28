"""Tout l'équilibrage du modpack : quêtes, prix, boosts, butins. C'est le fichier à modifier."""
from . import cuisine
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
          if i[0] != '~' and i not in {M+x for x in 'wheat_seeds bowl gold_ingot iron_ingot glowstone_dust beef chicken mutton porkchop cod egg sugar_cane cactus bamboo nether_wart melon red_mushroom brown_mushroom'.split()} | {C+'golden_sheet', C+'iron_sheet', A+'boite_vide', A+'conserve_ouverte', F+'ham', F+'pumpkin_slice'}}
PRICES |= {i: 7 for i in MEAT} | {M+'melon_slice': 1, M+'mushroom_stew': 8, M+'golden_carrot': 40, F+'grilled_salmon': 16, F+'chicken_soup': 14, F+'noodle_soup': 20, F+'fried_rice': 14,
           F+'stuffed_pumpkin_block': 24, F+'steak_and_potatoes': 18, F+'mutton_wrap': 16, F+'chicken_sandwich': 16, F+'sweet_berry_cheesecake': 30, F+'rice_roll_medley_block': 40, F+'cod_roll': 6, F+'salmon_roll': 6}

def geo(base, k, n): return [round(base * k ** i / 10) * 10 for i in range(n)]
# (titre, description, icône, coûts par niveau)
BOOSTS = [
 ('Nouvel îlot', 'Une île neuve, reliée par un pont', M+'grass_block', [500, 3000, 15000, 75000]),
 ('Commerce', '+20 % de couronnes par vente', M+'gold_ingot', geo(200, 1.6, 20)),
 ('Terres fertiles', 'Tout pousse plus vite', M+'bone_meal', geo(400, 2.6, 5)),
 ('Mine automatique', 'Minerais gratuits chaque minute', M+'iron_pickaxe', geo(600, 2.2, 8)),
 ('Main-d’œuvre', 'Célérité et vitesse sur ton île', M+'feather', geo(800, 4, 3)),
 ('Négociation', 'Commandes de la ville −5 %', M+'writable_book', geo(500, 3.2, 5)),
 ('Impôts', 'La ville te verse un revenu', M+'emerald', geo(300, 1.9, 12)),
 ('Colis mystère', 'Un lot surprise, selon l’âge', M+'chest', geo(150, 1.9, 8)),
]

# Butins : (objet, min, max, poids)
MINE = [[('raw_iron', 4, 8, 4), ('raw_copper', 8, 16, 4), ('coal', 6, 12, 3), ('andesite', 16, 32, 3)],
        [('raw_iron', 8, 16, 4), ('raw_copper', 12, 24, 3), ('raw_gold', 3, 6, 2), ('redstone', 8, 16, 2)],
        [('raw_iron', 16, 32, 4), ('raw_gold', 8, 16, 3), ('glowstone_dust', 8, 16, 2), ('redstone', 16, 32, 2), ('quartz', 8, 24, 3), ('lapis_lazuli', 8, 16, 1)],
        [('raw_iron', 32, 64, 4), ('raw_gold', 32, 64, 4), ('glowstone_dust', 32, 64, 4), ('quartz', 24, 48, 2), ('diamond', 1, 3, 1), ('obsidian', 4, 8, 1)]]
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

GUIDE = [
 '§lARCHIPEL§r\n\nTu as une île. En face, une tribu vient de s’installer, et elle a faim.\n\nCuisine pour elle, et regarde-la traverser les âges… jusqu’au futur.',
 '§lVendre§r\n\nLe tonneau du §6quai§r (à l’est) avale chaque seconde tout ce qui se mange.\n\nPlus un plat est long à préparer, plus il rapporte de §6couronnes§r.\n\nUn entonnoir Create suffit à l’alimenter !',
 '§lLes quêtes§r\n\nLa ville ne commande que de la nourriture, chaque fois plus élaborée.\n\nLa commande est à droite de l’écran. Toutes les quêtes : touche §9L§r.\n\nCinq quêtes = un nouvel âge.',
 '§lLa cuisine§r\n\n§6Âges 1-2§r : à la main\n§6Âges 3-4§r : Farmer’s Delight\n§6Âge 5§r : douceurs de Create\n§6Dès l’âge 5§r : plats inédits, faits avec les précédents\n\nGarde tes anciennes chaînes : tout ressert !',
 '§lAutomatiser§r\n\nLa marmite cuisine à la main. Un §6mélangeur§r sur un §6bassin chauffé§r fait les mêmes plats tout seul.\n\nVise un plat et tape §9R§r pour voir ses recettes, §9U§r pour ses usages.',
 '§lManquer de rien§r\n\n• Lait : riz + eau au mélangeur\n• Miel : sucre + eau, chauffés\n• Haché : farine + riz cuit + betterave, chauffés\n\nPlus besoin d’élevage géant.',
 '§lL’appétit§r\n\nÀ l’§6âge futuriste§r, la ville mange pendant que tu cuisines : 1 à 2 % de la commande disparaissent chaque minute.\n\nChaque §6quart§r atteint est acquis.\n\nProduis vite, ou stocke avant de livrer.',
 '§lLe grainetier§r\n\nÀ l’est de la boutique, il échange ton blé contre des graines, des pousses et des bêtes.\n\nÀ chaque âge, il propose une §6nouvelle famille§r d’ingrédients : à toi de bâtir la ferme !',
 '§lÀ cultiver (1)§r\n\n'+'\n'.join(f'§6Âge {i+1}§r : {x[0]}' for i, x in enumerate(SAISONS[:4])),
 '§lÀ cultiver (2)§r\n\n'+'\n'.join(f'§6Âge {i+5}§r : {x[0]}' for i, x in enumerate(SAISONS[4:])),
 '§lBien cultiver§r\n\n• §6Cacao§r : sur un tronc d’arbre de la jungle.\n• §6Riz§r : dans l’eau, sur de la terre.\n• §6Chou§r : coupe-le au couteau.\n• §6Verrue§r : sur du sable des âmes.\n• §6Chorus§r : sur de la pierre de l’End.',
 '§lLes îlots§r\n\nLa boutique fait surgir quatre îlots, là où flottent les bouées.\n\nRien de ce que tu as construit n’est remplacé.',
 '§lLa boutique§r\n\nAu nord de l’île, fais un clic droit sur un comptoir pour acheter un boost.\n\nIls profitent à tous les joueurs.',
 '§lLe quai de la ville§r\n\nLes tonneaux posés sur le quai d’en face paient §6+50 %§r.\n\nTapis, train ou bateau : à toi de trouver comment livrer là-bas.',
 '§lSous tes pieds§r\n\n§6Près du sol§r : charbon, fer, cuivre, zinc, andésite\n§6Plus bas§r : or, redstone, lapis\n§6Au fond§r : diamant, quartz, glowstone, obsidienne, netherrack\n\nInutile d’aller dans le Nether.\n\n§6Brûleur§r : brûleur vide + seau de lave + 2 poudres de glowstone.',
 '§lLes limites§r\n\nTu peux naviguer tout autour de ton île, jusqu’au quai de la ville.\n\nLa ville, elle, vit sa vie : elle se regarde grandir depuis l’eau.',
 '§lAstuces§r\n\n• Tout le sous-sol de ton île est truffé de filons.\n• Maintiens §9W§r sur un objet Create pour voir son tutoriel.\n• Perdu ? Tape §9/trigger ile§r pour revenir.',
]
