"""Les cuisines des six villes d'après : une ferme nouvelle par ville, quatre plats chacune, toujours bâtis sur ceux d'avant. Les machines du joueur restent d'une Renaissance à l'autre."""
A, C, F, M = 'archipel:', 'create:', 'farmersdelight:', 'minecraft:'


def R(kind, n, ing, **k): return dict(kind=kind, n=n, ing=ing, **k)


# id : (nom, nutrition, saturation, forme, palette claire → foncée, palette de garniture)
PLATS = {
 'bouillon_neon': ('Bouillon néon', 4, .5, 'bol', '8ff4ff 38d0e0 1f8fa8 125468', '5a5470 403a56 2a263c 191626'),
 'ramen_neon': ('Ramen néon', 14, 1.0, 'ramen', '9ff6ff 3fd6e6 f6dc90 d9a850', '5a5470 403a56 f04ab8 191626'),
 'gyoza_cru': ('Gyozas crus', 1, .1, 'gyoza', 'f7ead0 e6cfa4 c2a473 8f7147', None),
 'gyoza': ('Gyozas grillés', 9, .9, 'gyoza', 'f8d890 e0a24c b06c2a 6e3e18', None),
 'brochette_holo': ('Brochette holographique', 15, 1.1, 'brochette', 'ff9af0 e84fc8 9a3ad0 4a2080', '8ff4ff 3fd0f0 d8b070 7c5a30'),
 'bento_minuit': ('Bento de minuit', 28, 1.4, 'gamelle', '6a6480 4a4460 322e46 1e1a2e', 'f04ab8 3fd6e6 f6dc50 8a4ae0'),
 'gelee_petales': ('Gelée de pétales', 3, .5, 'cube', 'ffd9ea f8a8cc e07aa8 a84f7c', None),
 'salade_cimes': ('Salade des cimes', 13, 1.0, 'bol', 'c8f088 8ccc4c 58962c 34601c', 'c89a60 a5743f 7a5228 4f3416'),
 'rayon_croquant': ('Rayon croquant', 10, 1.0, 'dalle', 'ffe28a f6b838 cc8420 80500f', None),
 'tarte_cimes_crue': ('Tarte des cimes crue', 2, .2, 'tourte', 'ffe4ee f0c0d0 c89098 8f6468', None),
 'tarte_cimes': ('Tarte des cimes', 16, 1.1, 'tourte', 'ffc0d8 e88a9c b0584c 703428', None),
 'jardin_comestible': ('Jardin comestible', 30, 1.4, 'jardin', 'd8a070 b07848 845430 54341c', 'b0f070 68b83c ff9ad0 ffe070'),
 'sucre_cristal': ('Sucre de cristal', 1, .1, 'geode', 'f8e8ff d8b0ff a878e0 6a40a0', None),
 'bonbon_geode': ('Bonbon géode', 9, .9, 'geode', 'ff9af8 c860f0 8038c0 40207a', None),
 'pate_meringue': ('Pâte à meringue', 1, .1, 'boule', 'fbf4ff e6d4f8 c0a4dc 80689c', None),
 'meringue_nue': ('Meringue nature', 4, .6, 'coque', 'ffffff f6eee0 dccab0 9c8468', None),
 'meringue': ('Meringue sonnante', 9, 1.0, 'coque', 'ffffff eadcff b89ae0 7a5ca8', None),
 'prisme_glace': ('Prisme glacé', 18, 1.2, 'prisme', 'ffffff c8f0ff 88b8ff 5068c0', 'ffc0f0 e080e0 a050c8 603088'),
 'symphonie': ('Symphonie de cristal', 34, 1.5, 'cloche', 'f8e8ff d0a8ff 9868d8 583498', 'ffe27a f0b83a c07f22 7c4e18'),
 'caviar_algue': ('Caviar d’algue', 4, .6, 'perle', 'c8ffb0 78d868 38944c 1c5438', None),
 'repas_lyophilise': ('Repas lyophilisé', 13, 1.0, 'capsule', 'ffffff dbe4ee a3b2c6 5e6c86', 'f0c070 c88a40 90582a 583418'),
 'tube_energie': ('Tube énergétique', 14, 1.1, 'tube', 'ffffff d4dce6 9aa8ba 56627a', 'ffb050 f07820 b84c10 702c08'),
 'nigiri_zero_g': ('Nigiri zéro-G', 12, 1.1, 'nigiri', 'ffffff f0f0ea d0d0c8 98988c', 'ff9a70 f0683c c0442a 283848'),
 'festin_apesanteur': ('Festin d’apesanteur', 36, 1.5, 'banquet', 'f4f8ff c0d0e4 8294b0 48566e', 'ff9a40 60d0ff ffffff 40587c'),
 'farine_soleil': ('Farine de soleil', 1, .1, 'boule', 'fff6b0 ffe060 e0a830 987018', None),
 'galette_crue': ('Galette crue', 1, .1, 'disque', 'fff0b0 f4d878 d0a848 90702c', None),
 'galette_solaire': ('Galette solaire', 10, .9, 'soleil', 'fff0a0 ffc840 e08a20 8f4c10', None),
 'nougat_or': ('Nougat d’or', 12, 1.0, 'part', 'fffbe0 f8e8b0 e0c070 a08038', 'fff080 f8c830 d09018 8a5c10'),
 'paella_royale': ('Paëlla royale', 20, 1.2, 'pizza', '5a5a62 404048 2c2c34 1a1a20', 'ffd850 f0a828 e8503c 68b83c'),
 'couronne_solaire': ('Couronne solaire', 38, 1.6, 'couronne', 'fff8b0 ffd040 e09018 8f500c', 'ff7048 60d0ff d83020 8f500c'),
 'creme_vide': ('Crème du vide', 3, .5, 'bol', '6a4a98 43286e 281448 140828', 'b0a8c0 807890 544c64 302a3c'),
 'truffe_noire': ('Truffe du néant', 13, 1.1, 'perle', '8a5ad8 3c2068 201038 0e061c', None),
 'soupe_antimatiere': ('Soupe d’antimatière', 18, 1.2, 'ramen', 'ff70e0 a030c0 40e8ff 2090c0', '3a3448 262032 ffffff 100c18'),
 'steak_quantique_cru': ('Steak quantique cru', 4, .4, 'steak', 'b088ff 7a50d0 482890 28144e', 'e0c8ff b088ff 7a50d0 482890'),
 'steak_quantique': ('Steak quantique', 26, 1.4, 'steak', '70ffe8 28b8c8 5038b0 28145e', 'ffffff b0fff4 50e0e0 6a48d0'),
 'dernier_repas': ('Le dernier repas', 60, 2.0, 'trou', 'fff0c0 ffa040 e04080 5a1878', '18101e 0c0812 060408 020104'),
}
CHAINES = ['salade_cimes', 'rayon_croquant', 'bonbon_geode', 'meringue', 'repas_lyophilise', 'galette_crue', 'nougat_or', 'paella_royale', 'soupe_antimatiere', 'ramen_neon', 'gyoza_cru', 'brochette_holo', 'bento_minuit', 'tarte_cimes_crue', 'jardin_comestible', 'prisme_glace', 'symphonie', 'tube_energie', 'nigiri_zero_g', 'festin_apesanteur', 'truffe_noire', 'steak_quantique_cru']
RECIPES = {
 # 1. Ville Néon : le champignon bleu, sur du nylium
 A+'bouillon_neon': R('mix', 2, [M+'warped_fungus', M+'dried_kelp', '#c:crops/onion', M+'bowl', ('~water', 500)], heat=1),
 A+'ramen_neon': R('chain', 1, [A+'bouillon_neon', '+'+F+'raw_pasta', '+'+F+'fried_egg', '+'+F+'cooked_bacon', '+'+M+'dried_kelp'], loops=1),
 A+'gyoza_cru': R('chain', 4, [A+'pate_etalee', '+'+M+'warped_fungus', '+'+F+'minced_beef', '+'+F+'cabbage_leaf', 'presse', 'coupe'], loops=2),
 A+'gyoza': R('smelt', 1, [A+'gyoza_cru']),
 A+'brochette_holo': R('chain', 1, [M+'bamboo', '+'+A+'gyoza', '+'+C+'honeyed_apple', '+'+A+'cornichon', '~create:honey:100'], loops=3),
 A+'bento_minuit': R('chain', 1, [A+'boite_vide', '+'+A+'ramen_neon', '+'+A+'brochette_holo', '+'+A+'maki', '+'+A+'perle_saveur', 'presse'], loops=2),
 # 2. Ville Canopée : pétales de cerisier et cire d'abeille
 A+'gelee_petales': R('mix', 2, [(M+'pink_petals', 2), (M+'sugar', 2), ('~create:honey', 250)], heat=1),
 A+'salade_cimes': R('chain', 1, [F+'mixed_salad', '+'+M+'pink_petals', '+'+A+'gelee_petales', '+'+M+'glow_berries', '~create:honey:100'], loops=2),
 A+'rayon_croquant': R('chain', 1, [M+'honeycomb', '~create:honey:100', '+'+M+'cookie', '+'+A+'gelee_petales', 'presse'], loops=2),
 A+'tarte_cimes_crue': R('chain', 1, [F+'pie_crust', '+'+A+'gelee_petales', '+'+M+'apple', '~create:honey:100', '+'+A+'creme_patissiere', 'presse'], loops=3),
 A+'tarte_cimes': R('smelt', 1, [A+'tarte_cimes_crue']),
 A+'jardin_comestible': R('chain', 1, [A+'tarte_cimes', '+'+A+'salade_cimes', '+'+A+'rayon_croquant', '~create:tea:100', '+'+A+'macaron', '+'+A+'brochette_holo'], loops=3),
 # 3. Ville Cristal : l'améthyste qui pousse
 A+'sucre_cristal': R('mill', 4, [M+'amethyst_shard']),
 A+'bonbon_geode': R('chain', 2, [M+'sweet_berries', '~create:honey:50', '+'+A+'sucre_cristal', 'presse', 'coupe'], loops=2),
 A+'pate_meringue': R('mix', 2, [('#c:eggs', 2), (A+'sucre_cristal', 2), M+'sugar'], heat=1),
 A+'meringue': R('chain', 1, [A+'meringue_nue', '~milk:50', '+'+A+'sucre_cristal', '+'+A+'creme_patissiere'], loops=1),
 A+'meringue_nue': R('smelt', 1, [A+'pate_meringue']),
 A+'prisme_glace': R('chain', 1, [A+'bonbon_geode', '~milk:250', '+'+A+'sucre_cristal', '+'+A+'gelee_petales', 'presse'], loops=4),
 A+'symphonie': R('chain', 1, [C+'golden_sheet', '+'+A+'meringue', '+'+A+'prisme_glace', '+'+A+'opera', '+'+A+'rayon_croquant', '~create:tea:100', '+'+A+'perle_saveur', 'presse'], loops=3),
 # 4. Ville Orbitale : les cornichons de mer
 A+'caviar_algue': R('wash', 2, [M+'sea_pickle']),
 A+'repas_lyophilise': R('chain', 1, [F+'beef_stew', '+'+F+'cooked_rice', '+'+A+'caviar_algue', '~milk:100', 'presse'], loops=2),
 A+'tube_energie': R('chain', 1, [A+'boite_vide', '+'+A+'caviar_algue', '~create:honey:100', '+'+A+'fromage', '~milk:100', 'presse'], loops=3),
 A+'nigiri_zero_g': R('chain', 2, [F+'cooked_rice', '+'+A+'caviar_algue', '+'+F+'fried_egg', '+'+M+'cooked_cod', '+'+M+'dried_kelp', 'presse'], loops=3),
 A+'festin_apesanteur': R('chain', 1, [C+'golden_sheet', '+'+A+'nigiri_zero_g', '+'+A+'tube_energie', '+'+A+'repas_orbital', '+'+A+'prisme_glace', '~create:tea:100', '+'+A+'repas_lyophilise', 'presse'], loops=3),
 # 5. Ville Solaire : les tournesols et l'or de la mine
 A+'farine_soleil': R('mix', 2, [(M+'sunflower', 2), C+'wheat_flour']),
 A+'galette_crue': R('chain', 1, [A+'pate_etalee', '+'+A+'farine_soleil', '~createaddition:seed_oil:50', 'presse'], loops=2),
 A+'galette_solaire': R('smelt', 1, [A+'galette_crue']),
 A+'nougat_or': R('chain', 2, [A+'farine_soleil', '~create:honey:100', '+'+M+'gold_nugget', '+'+M+'sugar', 'presse', 'coupe'], loops=2),
 A+'paella_royale': R('chain', 2, [F+'cooked_rice', '+'+A+'farine_soleil', '~createaddition:seed_oil:100', '+'+F+'tomato', '+'+M+'cooked_chicken', '+'+A+'caviar_algue'], loops=2),
 A+'couronne_solaire': R('grid', 1, ['LNONL', 'NPFPN', 'OFSFO', 'NPFPN', 'LNONL'], key={'L': A+'galette_solaire', 'N': A+'nougat_or', 'O': C+'golden_sheet', 'P': A+'paella_royale', 'F': A+'nigiri_zero_g', 'S': A+'festin_apesanteur'}),
 # 6. Singularité : le champignon rouge, le chorus éclaté et l'obsidienne de la mine
 A+'creme_vide': R('mix', 2, [C+'powdered_obsidian', (M+'popped_chorus_fruit', 2), M+'crimson_fungus', ('~milk', 250)], heat=2),
 A+'truffe_noire': R('chain', 1, [C+'bar_of_chocolate', '+'+A+'creme_vide', '~create:chocolate:50', '+'+A+'sucre_cristal', 'presse'], loops=2),
 A+'soupe_antimatiere': R('chain', 1, [A+'bouillon_neon', '+'+A+'creme_vide', '+'+M+'crimson_fungus', '~milk:100', '+'+A+'gyoza'], loops=2),
 A+'steak_quantique_cru': R('chain', 1, [A+'steak_synthese', '+'+A+'creme_vide', '+'+A+'nougat_or', '~create:chocolate:50', '+'+A+'trame_proteique', 'presse'], loops=4),
 A+'steak_quantique': R('haunt', 1, [A+'steak_quantique_cru']),
 A+'dernier_repas': R('grid', 1, ['TQTGTQT', 'QBTSTBQ', 'TTJYJTT', 'GSYKYSG', 'TTJYJTT', 'QBTSTBQ', 'TQTGTQT'], key={'T': A+'truffe_noire', 'Q': A+'steak_quantique', 'G': C+'golden_sheet', 'S': A+'soupe_antimatiere', 'Y': A+'symphonie',
        'B': A+'bento_minuit', 'J': A+'jardin_comestible', 'K': A+'couronne_solaire'}),
}
KNOWN = {C+'powdered_obsidian': R('crush', 1, [M+'obsidian']), M+'popped_chorus_fruit': R('cook', 1, [M+'chorus_fruit']), M+'cooked_cod': R('cook', 1, [M+'cod'])}
RAW = {M+'warped_fungus': 3, M+'crimson_fungus': 3, M+'pink_petals': 2, M+'honeycomb': 5, M+'amethyst_shard': 6, M+'sea_pickle': 3, M+'sunflower': 2, M+'gold_nugget': 3, M+'obsidian': 30}
INVENDABLE = {*RAW, *KNOWN}                                                # rien de tout cela ne se vend ; la morue cuite a son propre prix
PREPARATIONS = {A+x for x in 'bouillon_neon gyoza_cru gelee_petales tarte_cimes_crue sucre_cristal pate_meringue meringue_nue caviar_algue farine_soleil galette_crue creme_vide steak_quantique_cru'.split()}

# Une entrée par ville : (quatre plats, du premier âge au dernier ; départ offert ; comment bâtir la ferme ; [(prix en blé, objet, quantité)] chez le grainetier)
VILLES = [
 ([A+x for x in ('ramen_neon', 'gyoza', 'brochette_holo', 'bento_minuit')], [M+'warped_nylium*8', M+'warped_fungus*8', M+'bone_meal*64'],
  'Champignons biscornus : un déployeur met de la poudre d’os sur du nylium, une foreuse récolte.', [(16, M+'warped_nylium', 2), (8, M+'warped_fungus', 4)]),
 ([A+x for x in ('salade_cimes', 'rayon_croquant', 'tarte_cimes', 'jardin_comestible')], [M+'pink_petals*16', M+'bee_nest*2', M+'bee_spawn_egg*4', M+'shears*1', M+'bone_meal*64'],
  'Pétales roses : de la poudre d’os sur des pétales en donne d’autres. Rayons de miel : un déployeur avec des cisailles sur une ruche pleine, vidé par un entonnoir.', [(8, M+'pink_petals', 4), (32, M+'bee_nest', 1)]),
 ([A+x for x in ('bonbon_geode', 'meringue', 'prisme_glace', 'symphonie')], [M+'budding_amethyst*12'],
  'Améthyste : les cristaux poussent seuls sur l’améthyste bourgeonnante. Une foreuse mobile les récolte. Ne casse pas le bloc, il ne se ramasse pas.', [(32, M+'budding_amethyst', 1)]),
 ([A+x for x in ('repas_lyophilise', 'tube_energie', 'nigiri_zero_g', 'festin_apesanteur')], [M+'sea_pickle*16', M+'brain_coral_block*16', M+'bone_meal*64'],
  'Cornichons de mer : sous l’eau, sur du corail vivant, la poudre d’os les multiplie.', [(8, M+'sea_pickle', 4), (16, M+'brain_coral_block', 4)]),
 ([A+x for x in ('galette_solaire', 'nougat_or', 'paella_royale', 'couronne_solaire')], [M+'sunflower*16', M+'bone_meal*64'],
  'Tournesols : chaque poudre d’os sur un tournesol en fait tomber un autre. Un déployeur suffit. L’or vient de ta mine.', [(8, M+'sunflower', 2)]),
 ([A+x for x in ('truffe_noire', 'soupe_antimatiere', 'steak_quantique', 'dernier_repas')], [M+'crimson_nylium*8', M+'crimson_fungus*8', M+'chorus_flower*4', M+'end_stone*16'],
  'Champignons écarlates : comme les biscornus, sur du nylium écarlate. L’obsidienne de ta mine passe sous les roues de concassage.', [(16, M+'crimson_nylium', 2), (8, M+'crimson_fungus', 4)]),
]
# étape de quête → numéro du plat de la ville ajouté à la commande
ETAPES = {4: 0, 7: 0, 9: 0, 12: 1, 14: 1, 17: 1, 19: 1, 22: 2, 24: 2, 27: 2, 29: 2, 32: 3, 34: 3, 37: 3, 39: 3}


def commandes(v, K):
    """{étape: (plats, prime)} de la ville v (1 à 6) : sa spécialité s'ajoute à la commande, ou remplace le plus simple de trois plats."""
    from .cuisine import steps
    out = {}; prix = lambda i: K.PRICES[i[1][0]]
    for s, k in {**ETAPES, **{40 + c: 3 if c % 2 else 2 for c in range(len(K.CONTRACTS))}}.items():
        L = list((K.QUESTS + K.CONTRACTS)[s][3]); vente = sum(prix(i) * i[2] for i in L); plat = VILLES[v - 1][0][k]
        val = .6 * vente if len(L) < 3 else 1.3 * (lambda x: prix(x) * x[2])(L.pop(min(range(3), key=lambda j: steps(L[j][1][0])))); n = max(2, val / K.PRICES[plat]); n = round(n) if n < 12 else round(n / 4) * 4 if n < 100 else round(n / 16) * 16
        out[s] = (L + [(PLATS[plat.split(':')[1]][0], [plat], n)], round(K.REWARDS[s] * .13) * 10)
    return out


SPR = {
 'ramen': '................\n......44........\n....44c144......\n..441c3231244...\n.41232c1323124..\n.4131b1c3b1324..\n.dc4231322b4cd..\n.dcc44333344ccd.\n.dabcc4444ccccd.\n.dabbbbccccccd..\n..dabbbbccccd...\n..dabbbccccdd...\n...ddbbcccdd....\n.....dddddd.....\n................\n................',
 'gyoza': '................\n................\n.....44444......\n...441112244....\n..41121122234...\n.4112211222234..\n.4242424243434..\n..44444444444...\n......4444444...\n....441112224...\n...41121122234..\n..4112211222334.\n..4242424243434.\n...44444444444..\n................\n................',
 'brochette': '..............d.\n.............dc.\n..........44dc..\n.........4124c..\n........412334..\n.......4d23344..\n......4ab4444...\n.....4aabb4.....\n....44abb4......\n...4124b4.......\n..4123344.......\n..423334........\n..d43344........\n.dc.444.........\n.c..............\n................',
 'jardin': '......cc........\n.....cddc..b....\n......cc..bab...\n...b..b..babbb..\n..bab.b.b.bb.c..\n.babbbbbabb.cdc.\n..bb4bab4bb4.c..\n.44abbabbabbb44.\n.4baabbbaabbab4.\n.41111111112224.\n.42222222222334.\n..422222222334..\n..433333333344..\n...4333333344...\n....44444444....\n................',
 'geode': '................\n.......44.......\n......4114......\n..44..41124.....\n.4124.411234....\n.41234412334.44.\n.412344123344124\n..41234123341234\n..4123412334234.\n...423412334234.\n...423422334334.\n..44334223343344\n.433333333333334\n..4433333333344.\n....44444444....\n................',
 'prisme': '.......44.......\n......4114......\n.....411224.....\n.....411224.....\n....41122234....\n....4a122234....\n...4aa1222334...\n...4ab1222334...\n..4aabb222b334..\n..4abbb22bb334..\n.4aabbcc2bbc334.\n.4abbccccbccc34.\n..44bcccddcc44..\n....44cddc44....\n......4444......\n................',
 'tube': '................\n...........444..\n..........41234.\n.........4412334\n........4123434.\n.......412234...\n......4ab234....\n.....4aabb4.....\n....41abbcc4....\n...4122bcc4.....\n..4122234c4.....\n.4122223344.....\n.422223344......\n.43233344.......\n..444444........\n................',
 'nigiri': '................\n................\n................\n.....dddddd.....\n...ddaaaabbdd...\n..daabaabbabcd..\n.daabaabddbabcd.\n.dabbabbddabbcd.\n.dccbbbcddbbccd.\n.4dddddddddddd4.\n.4111121dd12224.\n.4211122dd22234.\n.4322222dd22334.\n..444333333444..\n....44444444....\n................',
 'soleil': '.......44.......\n.......41.......\n..4..444444..4..\n...4411122244...\n...4112112234...\n..411221122234..\n..412112211234..\n441122112212334.\n.42211221123344.\n..421122112334..\n..422112211334..\n...4221122334...\n...4422233344...\n..4..444444..4..\n.......34.......\n.......44.......',
 'couronne': '................\n.......44.......\n......4aa4......\n..4...4aa4...4..\n.4b4..4114..4b4.\n.4144.4124.4414.\n.41124122412234.\n.41112112212234.\n.41212221222334.\n.42122122122334.\n.422222222222334\n.44444444444444.\n.41a12b22a23b34.\n.42222222233334.\n..444444444444..\n................',
 'trou': '................\n..........44....\n......4433334...\n....443322234...\n...43322112234..\n..4332aaaa22334.\n..432aabbaa2234.\n.4321abccba1234.\n.4321abccba1234.\n.4322aabbaa234..\n.43322aaaa2334..\n..43221122334...\n...432223344....\n...433334444....\n....44..........\n................',
}
