"""Cuisine : nouveaux plats, recettes Create, complexité et prix. Chaque plat de fin de partie se bâtit sur les précédents."""
import io, json, math
from functools import lru_cache
from . import cartes
A, C, F, M = 'archipel:', 'create:', 'farmersdelight:', 'minecraft:'

# id : (nom, nutrition, saturation, forme, palette claire → foncée, palette de garniture)
PLATS = {
 'boite_vide': ('Boîte de conserve', 0, 0, 'boite', 'e8ecec b9c0c4 7f888e 4b5358', 'd8dcdc a8b0b4 70787c 4b5358'),
 'batonnets': ('Bâtonnets de patate', 1, .3, 'frites', 'f6e7a4 e3c96a b99a42 7d6428', None),
 'pate_etalee': ('Pâte étalée', 1, .2, 'disque', 'f7ead0 e6cfa4 c2a473 8f7147', None),
 'fromage': ('Fromage', 4, .6, 'fromage', 'fff0a0 f6cf53 d79b2b 96621a', None),
 'creme_patissiere': ('Crème pâtissière', 3, .4, 'bol', 'fff3c4 f3d98a d0a858 8a5a34', 'a8744a 8a5a34 6b4326 4a2e1a'),
 'frites': ('Frites', 6, .6, 'cornet', 'ffe27a f2b93c c9852a 7d4a1a', 'f04a3a c92f2a 931f22 611519'),
 'conserve_ouverte': ('Conserve ouverte', 0, 0, 'boite', 'e8ecec b9c0c4 7f888e 4b5358', 'c98a50 a5602f 7a4020 4f2a16'),
 'conserve_ragout': ('Ragoût en conserve', 11, .9, 'boite', 'e8ecec b9c0c4 7f888e 4b5358', 'f0684a c93a2c 93261f 5e1a18'),
 'barre_chocolatee': ('Barre chocolatée', 8, .7, 'barre', '9a5c38 74402a 53291d 341812', 'ffd772 f0a832 c07a22 7c4a18'),
 'tourte_crue': ('Tourte crue', 2, .2, 'tourte', 'f7ead0 e6cfa4 c2a473 8f7147', None),
 'tourte': ('Tourte de l’usine', 13, .9, 'tourte', 'f6c878 dc9c48 ab6a2a 6c3c18', None),
 'cornichon': ('Cornichons de cactus', 2, .3, 'frites', 'b8e070 86b848 58862e 34541c', None),
 'triple_burger': ('Triple burger', 16, 1.0, 'burger', 'f3bf6e d8913f a7622a 6c3a1a', '8b4a30 68331f 7fc24a ffd052'),
 'gamelle': ('Gamelle de l’ouvrier', 20, 1.1, 'gamelle', 'dfe5e8 a9b4ba 717d85 434c54', 'f2b93c c93a2c 6da33c 74402a'),
 'maki': ('Maki', 6, .7, 'maki', '4f6b4a 34503a 24382c 162420', 'ffffff eef0e4 f59a3a ffd84a'),
 'pizza_crue': ('Pizza crue', 2, .2, 'pizza', 'f7ead0 e6cfa4 c2a473 8f7147', 'f0684a d8452f fff0c0 a8744a'),
 'pizza': ('Pizza', 14, .9, 'pizza', 'f0c272 d99a45 ad6b2c 733f1a', 'e0482f bf3222 ffd860 8a3a24'),
 'lasagnes_crues': ('Lasagnes crues', 2, .2, 'part', 'f7ead0 e6cfa4 c2a473 8f7147', 'd8452f a83020 fff0c0 e6cfa4'),
 'lasagnes': ('Lasagnes', 16, 1.0, 'part', 'ffd860 f0a83c c4722c 7c3f1c', 'c93a2c 93261f f6cf53 d9a050'),
 'pate_macaron': ('Pâte à macaron', 1, .1, 'boule', 'ffc9dc f59abb d06a92 96405f', None),
 'coque': ('Coque de macaron', 2, .2, 'coque', 'ffb3cf ee7fa8 c4557f 8a3357', None),
 'macaron': ('Macaron', 7, .8, 'macaron', 'ffb3cf ee7fa8 c4557f 8a3357', 'fff6da f3e2b0 d9bf86 b0935c'),
 'opera': ('Opéra', 12, 1.0, 'part', '7a4630 5a2f20 3f1f17 28120e', 'f3d98a d9b058 6a3a26 4a251a'),
 'menu_gastronomique': ('Menu gastronomique', 24, 1.2, 'cloche', 'f6fafa cdd8dc 94a2aa 5a666e', 'ffe27a f0b83a c07f22 7c4e18'),
 'perle_saveur': ('Perle de saveur', 5, 1.0, 'perle', 'ffd9f6 f58be0 b84fc4 6a2a8a', None),
 'trame_proteique': ('Trame protéique', 2, .2, 'dalle', 'ffdcd2 f0a99c c8786e 8a4a48', None),
 'steak_synthese_cru': ('Steak de synthèse cru', 3, .3, 'steak', 'ff9f9a e8605f b83a48 74223a', 'ffe0dc ffc0bc e8605f b83a48'),
 'steak_synthese': ('Steak de synthèse', 18, 1.2, 'steak', 'b8f0f0 5fc8d8 3a86b0 24507c', 'f0ffff c8f8f8 5fc8d8 3a86b0'),
 'cube_nutritif': ('Cube nutritif', 14, 1.2, 'cube', 'd8ffb0 9ae860 5cb43c 35702c', None),
 'repas_orbital': ('Repas orbital', 26, 1.3, 'capsule', 'ffffff dbe4ee a3b2c6 5e6c86', '8ff4ff 3fd0f0 2a8cc8 1f5490'),
 'banquet_stellaire': ('Banquet stellaire', 40, 1.5, 'banquet', 'fff2a8 f8c848 c88a28 7c4e1c', 'ff9ae8 b060f0 5fe0ff ffffff'),
}
CHAINES = ['tourte_crue', 'maki', 'triple_burger', 'barre_chocolatee', 'gamelle', 'pizza_crue', 'lasagnes_crues', 'macaron', 'opera', 'menu_gastronomique', 'steak_synthese_cru', 'repas_orbital']

# --- recettes : résultat → (procédé, nombre, ingrédients, options) ----------
# ingrédient : 'id', '#tag', ('id', n) ou ('~fluide', mB). Étapes de chaîne : '+objet', '~fluide:mB', 'presse', 'coupe'.
def R(kind, n, ing, **k): return dict(kind=kind, n=n, ing=ing, **k)
RECIPES = {
 # Farmer's Delight et l'élevage, automatisables par Create
 F+'cooked_rice': R('mix', 2, [F+'rice', ('~water', 250)], heat=1),
 F+'minced_beef': R('mix', 2, [C+'wheat_flour', F+'cooked_rice', '#c:crops/beetroot'], heat=1, name='hache_vegetal'),
 F+'raw_pasta': R('cut', 1, [C+'dough']),
 F+'bacon': R('cut', 2, [M+'porkchop']),
 F+'vegetable_soup': R('mix', 1, ['#c:crops/carrot', '#c:crops/potato', '#c:crops/beetroot', '#c:crops/cabbage', M+'bowl', ('~water', 250)], heat=1),
 F+'beef_stew': R('mix', 1, [F+'minced_beef', '#c:crops/carrot', '#c:crops/potato', M+'bowl', ('~water', 250)], heat=1),
 F+'ratatouille': R('mix', 1, ['#c:crops/tomato', '#c:crops/onion', '#c:crops/beetroot', '#c:crops/carrot', M+'bowl'], heat=1),
 F+'fish_stew': R('mix', 1, ['#c:foods/safe_raw_fish', F+'tomato_sauce', '#c:crops/onion', ('~water', 250)], heat=1),
 F+'baked_cod_stew': R('mix', 1, ['#c:foods/raw_cod', '#c:crops/potato', '#c:eggs', '#c:crops/tomato', ('~water', 250)], heat=1),
 F+'pasta_with_meatballs': R('mix', 1, [F+'minced_beef', F+'raw_pasta', F+'tomato_sauce', ('~water', 250)], heat=1),
 F+'dumplings': R('mix', 2, [C+'dough', '#c:crops/cabbage', '#c:crops/onion', F+'minced_beef'], heat=1),
 '~milk': R('mix', 1000, [F+'rice', ('~water', 1000)], name='lait_de_riz'),
 '~create:honey': R('mix', 500, [(M+'sugar', 2), ('~water', 500)], heat=1, name='sirop'),
 # engrais des fermes : la poudre d'os sans monstres
 M+'bone_meal': R('mix', 2, [(M+'wheat_seeds', 8), M+'dried_kelp', ('~water', 250)], heat=1, name='engrais'),
 # Industrie
 A+'boite_vide': R('cut', 2, [C+'iron_sheet']),
 A+'batonnets': R('cut', 2, [M+'potato']),
 A+'frites': R('mix', 2, [(A+'batonnets', 2), ('~createaddition:seed_oil', 100)], heat=1),
 A+'conserve_ouverte': R('deploy', 1, [A+'boite_vide', F+'beef_stew']),
 A+'conserve_ragout': R('press', 1, [A+'conserve_ouverte']),
 A+'barre_chocolatee': R('chain', 1, [C+'bar_of_chocolate', '~create:honey:100', '+'+M+'cookie', '~create:chocolate:100', 'presse'], loops=1),
 A+'fromage': R('compact', 1, [('~milk', 500)]),
 A+'cornichon': R('mix', 2, [M+'cactus', ('~water', 250)], heat=1),
 A+'triple_burger': R('chain', 1, [F+'hamburger', '+'+F+'beef_patty', '+'+A+'fromage', '+'+A+'cornichon', '+'+F+'tomato_sauce', 'presse'], loops=2),
 A+'tourte_crue': R('chain', 1, [F+'pie_crust', '+'+F+'minced_beef', '+'+F+'onion', '+'+M+'brown_mushroom', 'presse', '+'+F+'pie_crust'], loops=1),
 A+'tourte': R('smelt', 1, [A+'tourte_crue']),
 A+'gamelle': R('chain', 1, [A+'boite_vide', '+'+A+'triple_burger', '+'+A+'frites', '+'+A+'barre_chocolatee', 'presse'], loops=1),
 # Moderne
 A+'pate_etalee': R('press', 1, [C+'dough']),
 A+'maki': R('chain', 4, [M+'dried_kelp', '+'+F+'cooked_rice', '+'+M+'bamboo', '+'+F+'fried_egg', 'presse', 'coupe'], loops=2),
 A+'pizza_crue': R('chain', 1, [A+'pate_etalee', '+'+F+'tomato_sauce', '+'+A+'fromage', '+'+F+'beef_patty', '+'+F+'onion'], loops=1),
 A+'pizza': R('smelt', 1, [A+'pizza_crue']),
 A+'lasagnes_crues': R('chain', 1, [A+'pate_etalee', '+'+F+'minced_beef', '+'+F+'tomato_sauce', '+'+A+'fromage', '+'+A+'pate_etalee', 'presse'], loops=3),
 A+'lasagnes': R('smelt', 1, [A+'lasagnes_crues']),
 A+'creme_patissiere': R('mix', 4, ['#c:eggs', M+'sugar', ('~milk', 500)], heat=1),
 A+'pate_macaron': R('mix', 6, ['#c:eggs', (M+'sugar', 2), M+'sweet_berries', C+'wheat_flour'], heat=1),
 A+'coque': R('smelt', 1, [A+'pate_macaron']),
 A+'macaron': R('chain', 1, [A+'coque', '+'+A+'creme_patissiere', '+'+A+'coque', 'presse'], loops=1),
 A+'opera': R('chain', 1, [F+'cake_slice', '~create:tea:50', '+'+A+'creme_patissiere', '~create:chocolate:50', 'presse'], loops=4),
 A+'menu_gastronomique': R('chain', 1, [C+'golden_sheet', '+'+F+'ratatouille', '+'+A+'lasagnes', '+'+A+'pizza', '+'+A+'macaron', '+'+A+'opera', '+'+M+'glow_berries', 'presse'], loops=1),
 # Futur
 A+'perle_saveur': R('mix', 4, [C+'chocolate_glazed_berries', A+'macaron', M+'glowstone_dust', M+'nether_wart', ('~create:chocolate', 250), ('~create:honey', 250)], heat=2),
 A+'trame_proteique': R('mix', 2, [(F+'cooked_rice', 2), A+'fromage', F+'minced_beef', M+'red_mushroom', ('~milk', 250)], heat=2),
 A+'steak_synthese_cru': R('chain', 1, [A+'trame_proteique', '+'+A+'perle_saveur', '~milk:100', '+'+A+'trame_proteique', 'presse'], loops=4),
 A+'steak_synthese': R('haunt', 1, [A+'steak_synthese_cru']),
 A+'cube_nutritif': R('compact', 4, [(A+'conserve_ragout', 2), A+'pizza', A+'steak_synthese', A+'perle_saveur', M+'chorus_fruit'], heat=2),
 A+'repas_orbital': R('chain', 1, [C+'golden_sheet', '+'+A+'steak_synthese', '+'+A+'cube_nutritif', '~create:tea:100', '+'+A+'macaron', 'presse'], loops=3),
 A+'banquet_stellaire': R('grid', 1, ['PCOCP', 'BGMGS', 'ORNRO', 'TGMGH', 'PCOCP'], key={'P': A+'perle_saveur', 'C': M+'bread', 'O': A+'repas_orbital', 'B': M+'pumpkin_pie', 'S': F+'ratatouille', 'G': A+'gamelle',
        'M': A+'menu_gastronomique', 'R': A+'cube_nutritif', 'N': M+'cake', 'T': F+'shepherds_pie_block', 'H': F+'honey_glazed_ham_block'}),
}
# Recettes déjà présentes dans les mods : seulement pour calculer complexité et prix.
KNOWN = {
 M+'bread': R('cook', 1, [C+'dough']), C+'dough': R('mix', 1, [C+'wheat_flour', ('~water', 1000)]), C+'wheat_flour': R('mill', 1, [M+'wheat']),
 M+'baked_potato': R('cook', 1, [M+'potato']), M+'cooked_beef': R('cook', 1, [M+'beef']), M+'cooked_chicken': R('cook', 1, [M+'chicken']), M+'cooked_mutton': R('cook', 1, [M+'mutton']),
 M+'sugar': R('craft', 1, [M+'sugar_cane']), M+'cookie': R('craft', 8, [(M+'wheat', 2), M+'cocoa_beans']), M+'pumpkin_pie': R('craft', 1, [M+'pumpkin', M+'sugar', M+'egg']),
 F+'fried_egg': R('cook', 1, [M+'egg']), F+'egg_sandwich': R('craft', 1, [M+'bread', (F+'fried_egg', 2)]), F+'cabbage_leaf': R('cut', 2, [F+'cabbage']),
 M+'beetroot_soup': R('craft', 1, [(M+'beetroot', 6), M+'bowl']), M+'melon_slice': R('cut', 9, [M+'melon']), F+'pumpkin_slice': R('cut', 4, [M+'pumpkin']),
 F+'fruit_salad': R('craft', 1, [M+'apple', (M+'melon_slice', 2), (M+'sweet_berries', 2), F+'pumpkin_slice', M+'bowl']),
 F+'mixed_salad': R('craft', 1, [F+'cabbage_leaf', F+'tomato', M+'beetroot', M+'bowl']), F+'tomato_sauce': R('mix', 1, [(F+'tomato', 2)]),
 F+'pie_crust': R('mix', 1, [(M+'wheat', 3), ('~milk', 250)]), F+'apple_pie': R('craft', 1, [F+'pie_crust', (M+'apple', 3), (M+'wheat', 3), (M+'sugar', 2)]),
 F+'beef_patty': R('cook', 1, [F+'minced_beef']), F+'cooked_bacon': R('cook', 1, [F+'bacon']), F+'bacon_sandwich': R('craft', 1, [M+'bread', F+'cooked_bacon', F+'cabbage_leaf', F+'tomato']),
 F+'hamburger': R('craft', 1, [M+'bread', F+'beef_patty', F+'cabbage_leaf', F+'tomato', F+'onion']),
 F+'shepherds_pie_block': R('craft', 1, [(M+'baked_potato', 2), ('~milk', 250), (M+'cooked_mutton', 3), (F+'onion', 2), M+'bowl']),
 F+'roast_chicken_block': R('craft', 1, [F+'onion', M+'egg', M+'bread', (M+'carrot', 2), M+'cooked_chicken', (M+'baked_potato', 2), M+'bowl']),
 C+'honeyed_apple': R('fill', 1, [M+'apple', ('~create:honey', 250)]), C+'sweet_roll': R('fill', 1, [M+'bread', ('~milk', 250)]),
 '~create:chocolate': R('mix', 250, [M+'sugar', M+'cocoa_beans', ('~milk', 250)], heat=1), C+'bar_of_chocolate': R('compact', 1, [('~create:chocolate', 250)]),
 C+'chocolate_glazed_berries': R('fill', 1, [M+'sweet_berries', ('~create:chocolate', 250)]), '~create:tea': R('mix', 500, [('~water', 250), ('~milk', 250)], heat=1),
 F+'chocolate_pie': R('craft', 1, [F+'pie_crust', (M+'cocoa_beans', 3), ('~milk', 750), (M+'sugar', 2)]),
 M+'cake': R('craft', 1, [(M+'wheat', 3), (M+'sugar', 2), M+'egg', ('~milk', 750)]), F+'cake_slice': R('cut', 7, [M+'cake']),
 F+'smoked_ham': R('cook', 1, [F+'ham']), F+'honey_glazed_ham_block': R('craft', 1, [(M+'sweet_berries', 4), ('~create:honey', 250), F+'smoked_ham', (F+'cooked_rice', 2), M+'bowl']),
 '~createaddition:seed_oil': R('compact', 100, [M+'wheat_seeds']), C+'golden_sheet': R('press', 1, [M+'gold_ingot']), C+'iron_sheet': R('press', 1, [M+'iron_ingot']),
}
RAW = {M+'wheat': 2, M+'dried_kelp': 1, M+'carrot': 1, M+'potato': 1, M+'beetroot': 2, F+'tomato': 2, F+'onion': 2, F+'cabbage': 3, F+'rice': 2, M+'apple': 3, M+'sweet_berries': 1, M+'sugar_cane': 1, M+'cocoa_beans': 2, M+'egg': 4,
       M+'pumpkin': 3, M+'melon': 6, M+'brown_mushroom': 3, M+'red_mushroom': 3, M+'cactus': 2, M+'bamboo': 1, M+'glow_berries': 2, M+'nether_wart': 3, M+'chorus_fruit': 5, M+'cod': 4, M+'beef': 6, M+'chicken': 5, M+'mutton': 5, M+'porkchop': 6, F+'ham': 14, M+'wheat_seeds': 0, M+'bowl': 1, M+'gold_ingot': 12, M+'iron_ingot': 6, M+'glowstone_dust': 6, '~water': 0}
TAGS = {'#c:crops/tomato': F+'tomato', '#c:crops/onion': F+'onion', '#c:crops/cabbage': F+'cabbage', '#c:crops/carrot': M+'carrot', '#c:crops/potato': M+'potato', '#c:crops/beetroot': M+'beetroot', '#c:eggs': M+'egg', '#c:foods/raw_cod': M+'cod', '#c:foods/safe_raw_fish': M+'cod'}
WORK = dict(craft=1, cook=1, smelt=1, mill=1, crush=1, wash=2, cut=1.5, press=1.5, mix=2, fill=2.5, compact=2.5, deploy=3, haunt=6, chain=2.5, grid=80)   # valeur ajoutée d'un geste

for d in ('PLATS', 'RECIPES', 'KNOWN', 'RAW'): globals()[d] |= getattr(cartes, d)
CHAINES += cartes.CHAINES


def recipe(i): return RECIPES.get(i) or KNOWN.get(i)


def needs(i):
    """[(ingrédient, quantité)] pour une fournée, et nombre de gestes."""
    r = recipe(i); out = []
    if r['kind'] == 'grid':
        for row in r['ing']: out += [(r['key'][c], 1) for c in row]
        return out, 1
    if r['kind'] == 'chain':
        n = 0
        for s in r['ing'][1:]:
            n += 1
            if s[0] == '+': out.append((s[1:], r['loops']))
            elif s[0] == '~': f, q = s.rsplit(':', 1); out.append((f, int(q) * r['loops']))
        return [(r['ing'][0], 1)] + out, n * r['loops']
    return [(TAGS.get(x, x), 1) if isinstance(x, str) else (TAGS.get(x[0], x[0]), x[1]) for x in r['ing']], 1


@lru_cache(None)
def cost(i):
    if i in RAW: return RAW[i]
    r = recipe(i); ing, n = needs(i); s = sum(cost(x) * q for x, q in ing)
    return (s * (1.08 + .04 * r.get('heat', 0)) + WORK[r['kind']] * n) / r['n']


@lru_cache(None)
def chain(i):
    """Toutes les transformations distinctes nécessaires pour obtenir i depuis les cultures."""
    return frozenset() if i in RAW else frozenset({i}).union(*[chain(x) for x, _ in needs(i)[0]])


def steps(*ids):
    """Difficulté : nombre de gestes à automatiser, une cuisson au bassin chauffé ou surchauffé comptant davantage."""
    return sum(needs(x)[1] + recipe(x).get('heat', 0) for x in frozenset().union(*map(chain, ids)))


def raw(quests):
    """Matières premières nécessaires pour livrer toutes ces commandes."""
    out = {}
    def add(i, n):
        if i in RAW: out[i] = out.get(i, 0) + n; return
        for x, q in needs(i)[0]: add(x, q * n / recipe(i)['n'])
    for q in quests:
        for _, ids, n in q[3]: add(ids[0], n)
    return out


def curve(quests):
    """Difficulté moyenne de chaque âge ; refuse un pack dont la courbe redescend."""
    d = [steps(*[ids[0] for _, ids, _ in q[3]]) for q in quests]
    m = [sum(d[5 * a:5 * a + 5]) / 5 for a in range(8)]
    assert all(x < y for x, y in zip(m, m[1:])), ('difficulté non croissante', m, d)
    return d, m


# Livre de recettes : fiches qui diffèrent de KNOWN (simplifié pour les prix) ou qui n'y sont pas.
FICHES = {
 F+'pie_crust': R('mix', 1, [(C+'wheat_flour', 3), ('~milk', 250)]), F+'tomato_sauce': R('pot', 1, [(F+'tomato', 2)]),
 M+'sugar': R('mill', 2, [M+'sugar_cane']), M+'cooked_porkchop': R('cook', 1, [M+'porkchop']), M+'cooked_cod': R('cook', 1, [M+'cod']), M+'mushroom_stew': R('craft', 1, [M+'brown_mushroom', M+'red_mushroom', M+'bowl']),
 M+'golden_carrot': R('craft', 1, [M+'carrot', (M+'gold_nugget', 8)]), F+'chicken_soup': R('pot', 1, [M+'chicken', M+'carrot', F+'cabbage_leaf', '!Un légume', M+'bowl']), F+'noodle_soup': R('pot', 1, [F+'raw_pasta', M+'egg', M+'dried_kelp', M+'porkchop', M+'bowl']),
 F+'fried_rice': R('pot', 1, [F+'rice', M+'egg', M+'carrot', F+'onion', M+'bowl']), F+'stuffed_pumpkin_block': R('pot', 1, [F+'rice', F+'onion', M+'brown_mushroom', M+'potato', M+'sweet_berries', '!Un légume', M+'pumpkin']),
 F+'steak_and_potatoes': R('craft', 1, [M+'baked_potato', M+'cooked_beef', F+'onion', F+'cooked_rice', M+'bowl']), F+'mutton_wrap': R('craft', 1, [M+'bread', M+'cooked_mutton', F+'cabbage_leaf', F+'onion']),
 F+'chicken_sandwich': R('craft', 1, [M+'bread', M+'cooked_chicken', F+'cabbage_leaf', M+'carrot']), F+'sweet_berry_cheesecake': R('craft', 1, [F+'pie_crust', (M+'sweet_berries', 6), ('~milk', 500)]), F+'cod_roll': R('craft', 2, [(F+'cod_slice', 2), F+'cooked_rice']),
 F+'cod_slice': R('cut', 2, [M+'cod']),
}
GESTES = dict(craft='Établi', cook='Four ou fumoir', smelt='Four ou fumoir', mill='Meule', crush='Roues de concassage', wash='Ventilateur, à travers l’eau', cut='Scie mécanique', press='Presse mécanique', board='Planche à découper', mix='Mélangeur', pot='Marmite', fill='Bec verseur', compact='Compactage', deploy='Déployeur', haunt='Ventilateur, feu des âmes', chain='Assemblage', grid='Établis mécaniques')
ICONES = dict(craft=M+'crafting_table', cook=M+'smoker', smelt=M+'smoker', mill=C+'millstone', crush=C+'crushing_wheel', wash=C+'encased_fan', cut=C+'mechanical_saw', board=F+'cutting_board', press=C+'mechanical_press', mix=C+'mechanical_mixer', pot=F+'cooking_pot', fill=C+'spout', compact=C+'mechanical_press', deploy=C+'deployer', haunt=C+'encased_fan', chain=C+'deployer', grid=C+'mechanical_crafter')
LIQUIDES = {'water': 'Eau', 'milk': 'Lait', 'create:honey': 'Miel', 'create:chocolate': 'Chocolat', 'create:tea': 'Thé', 'createaddition:seed_oil': 'Huile'}


def livre(p, K):
    """livre.txt : objet;prix;seuil;quantité;méthode;machines;étapes. Les plats d'abord, puis leurs préparations."""
    fiche = lambda i: FICHES.get(i) or recipe(i); plats = K.livre(); prep = []; vus = set(plats); ville = {x: str(n) for n, (l, *_) in enumerate(cartes.VILLES, 1) for x in l}
    def etapes(r):
        if r['kind'] == 'grid':
            c = [r['key'][x] for l in r['ing'] for x in l]; return [f'{x}*{c.count(x)}' if c.count(x) > 1 else x for x in dict.fromkeys(c)]
        out = []
        for x in r['ing']:
            x, n = (x, 1) if isinstance(x, str) else x; x = TAGS.get(x, x)
            if r['kind'] == 'chain':
                if x in ('presse', 'coupe'): out.append({'presse': '!Presser', 'coupe': '!Scier'}[x]); continue
                if x[0] == '~': x, n = x.rsplit(':', 1)
                x = x.lstrip('+')
            if x[0] == '~' and r['kind'] == 'craft': x, n = {'~milk': F+'milk_bottle', '~create:honey': M+'honey_bottle'}[x], int(n) // 250
            out.append(f'~{LIQUIDES[x[1:]]}*{n}' if x[0] == '~' else x if n == 1 else f'{x}*{n}')
        return out
    def creuse(i):
        for e in etapes(fiche(i)):
            x = e.split('*')[0]
            if x[0] not in '~!' and x not in vus and fiche(x): vus.add(x); prep.append(x); creuse(x)
    for i in plats: creuse(i)
    rows = []
    for i in [*plats, *prep]:
        r = fiche(i); h = {1: ' chauffé', 2: ' surchauffé'}.get(r.get('heat'), ''); g = 'board' if r['kind'] == 'cut' and i not in RECIPES else r['kind']; m = [ICONES[g]] + ([M+'soul_campfire'] if g == 'haunt' else [M+'water_bucket'] if g == 'wash' else []) + ([C+'blaze_cake' if r['heat'] == 2 else C+'blaze_burner'] if h else [])
        rows.append(f"{i};{K.PRICES.get(i, 0)};{plats.get(i, 0)};{r['n']};{GESTES[g]}{h}{', ' + str(r['loops']) + ' tours' if r.get('loops', 1) > 1 else ''};{','.join(m)};{','.join(etapes(r))};{ville.get(i, 0)}")
    p.raw('livre.txt', '\n'.join(rows) + '\n')


# --- fichiers --------------------------------------------------------------
def ingr(x, single=False):
    x, n = (x, 1) if isinstance(x, str) else x
    if x[0] == '~':
        f = x[1:]; return [{'type': 'neoforge:tag', 'amount': n, 'tag': 'c:' + f.split(':')[-1]} if f in ('milk', 'create:honey') else {'type': 'neoforge:single', 'amount': n, 'fluid': f if ':' in f else M + f}]
    return [{'tag': x[1:]} if x[0] == '#' else {'item': x}] * n


def files(p):
    HEAT = {1: 'heated', 2: 'superheated'}
    for i, r in RECIPES.items():
        k, n = r['kind'], r['n']; name = r.get('name') or i.split(':')[1]
        res = [{'id': 'minecraft:milk' if i == '~milk' else i[1:], 'amount': n}] if i[0] == '~' else [{'id': i, **({'count': n} if n > 1 else {})}]
        path = f'archipel/recipe/{name}'
        if k in ('mix', 'compact', 'cut', 'press', 'deploy', 'haunt', 'mill', 'wash'):
            t = dict(mix='mixing', compact='compacting', cut='cutting', press='pressing', deploy='deploying', haunt='haunting', mill='milling', wash='splashing')[k]
            p.js(path, {'type': 'create:' + t, **({'heat_requirement': HEAT[r['heat']]} if r.get('heat') else {}), 'ingredients': [y for x in r['ing'] for y in ingr(x)], **({'processing_time': 50 if k == 'cut' else 100} if k in ('cut', 'mill') else {}), 'results': res})
        elif k == 'smelt':
            for t, s, d in (('smelting', '', 200), ('smoking', '_fumoir', 100), ('campfire_cooking', '_feu', 600)):
                p.js(path + s, {'type': 'minecraft:' + t, 'category': 'food', 'ingredient': {'item': r['ing'][0]}, 'result': {'id': i}, 'experience': .5, 'cookingtime': d})
        elif k == 'grid': p.js(path, {'type': 'create:mechanical_crafting', 'accept_mirrored': False, 'category': 'misc', 'key': {c: {'item': x} for c, x in r['key'].items()}, 'pattern': r['ing'], 'result': {'count': 1, 'id': i}, 'show_notification': True})
        elif k == 'chain':
            t = f'{i}_en_cours'; seq = []
            for s in r['ing'][1:]:
                if s in ('presse', 'coupe'): q = ({'presse': 'pressing', 'coupe': 'cutting'}[s], [])
                elif s[0] == '+': q = ('deploying', ingr(s[1:]))
                else: f, a = s.rsplit(':', 1); q = ('filling', ingr((f, int(a))))
                seq.append({'type': 'create:' + q[0], 'ingredients': [{'item': t}] + q[1], 'results': [{'id': t}], **({'processing_time': 50} if s == 'coupe' else {})})
            p.js(path, {'type': 'create:sequenced_assembly', 'ingredient': {'item': r['ing'][0]}, 'transitional_item': {'id': t}, 'sequence': seq, 'loops': r['loops'], 'results': [{'id': i, **({'count': n} if n > 1 else {})}]})
    # le Nether n'est pas nécessaire : un brûleur s'allume avec de la lave et de la glowstone du sous-sol
    p.js('archipel/recipe/bruleur', {'type': 'minecraft:crafting_shapeless', 'category': 'misc', 'ingredients': [{'item': C+'empty_blaze_burner'}, {'item': M+'lava_bucket'}, {'item': M+'glowstone_dust'}, {'item': M+'glowstone_dust'}], 'result': {'id': C+'blaze_burner', 'count': 1}})
    lang = {'itemGroup.archipel': 'Archipel : la grande cuisine', 'key.archipel.ecran': 'Écran partagé : changer de place', 'key.archipel.manette': 'Écran partagé : changer de manette'}; rows = []
    for i, (nm, food, sat, shape, a, b) in PLATS.items():
        ids = [(i, nm, food, sat, 'plat')] + ([(i + '_en_cours', nm + ' (en préparation)', 0, 0, 'chaine')] if i in CHAINES else [])
        for j, label, fo, sa, kind in ids:
            lang[f'item.archipel.{j}'] = label; rows.append(f'{j} {fo} {sa} {kind}')
            p.raw(f'assets/archipel/models/item/{j}.json', json.dumps({'parent': 'minecraft:item/generated', 'textures': {'layer0': f'archipel:item/{j}'}}))
            p.raw(f'assets/archipel/textures/item/{j}.png', sprite(shape, a, b, kind == 'chaine'))
    for l in ('fr_fr', 'en_us'): p.raw(f'assets/archipel/lang/{l}.json', json.dumps(lang, ensure_ascii=False))
    p.raw('plats.txt', '\n'.join(rows) + '\n')


# --- textures 16×16, dans l'esprit des objets du jeu -----------------------
# 1-4 : palette principale (clair → foncé) ; a-d : garniture ; . : vide. Lumière en haut à gauche, contour foncé non noir.
SPR = {
 'boite': '................\n.....444444.....\n...4422222244...\n..421111122234..\n..432222222334..\n..444333333444..\n..4abbbbbbbcd4..\n..4aabbbbbccd4..\n..4a1111113cd4..\n..4a1bbbb13cd4..\n..4a1111113cd4..\n..4abbbbbbccd4..\n..42333333334...\n...4433333344...\n.....444444.....\n................',
 'frites': '................\n...........44...\n..........4114..\n....44...41234..\n...4114.412344..\n...4123441234...\n....412312344...\n..4441232344....\n.411412233444...\n.4123123341124..\n..412312341234..\n...4123412344...\n....44124234....\n......4444......\n................\n................',
 'disque': '................\n................\n.....444444.....\n...4422222244...\n..421111122234..\n.42111122222334.\n.42111222222334.\n.42112222223334.\n.42122222233334.\n.42222222333334.\n..432223333344..\n...4433333444...\n.....444444.....\n................\n................\n................',
 'fromage': '................\n................\n..........444...\n........441124..\n......44111224..\n....4411132224..\n..441111222224..\n.4111132222234..\n.4444444444444..\n.4222233222234..\n.4223342222334..\n.4222332224334..\n.4322222233334..\n.4444444444444..\n................\n................',
 'bol': '................\n................\n.....444444.....\n...4411112244...\n..411112222234..\n.dc4211222334cd.\n.dcc44333344ccd.\n.dabcc4444ccccd.\n.dabbbbccccccd..\n..dabbbbccccd...\n..dabbbccccdd...\n...ddbbcccdd....\n.....dddddd.....\n................\n................\n................',
 'cornet': '...4....44......\n..414..4124.44..\n..41244123441 4.\n..41234123412 4.\n.4412341234123 4\n.41412341231234.\n.d4aa1234aabb4d.\n.dabaabbbbaabcd.\n.dabbbbbbbbbccd.\n..dabbb11bbbcd..\n..dabb1221bbcd..\n..dabbb22bbccd..\n...dabbbbbbcd...\n...dabbbbbccd...\n....dddddddd....\n................',
 'barre': '................\n............44..\n..........44124.\n........4411223.\n......441122334.\n....441122233444\n..44112223344bb4\n.4112222334aabc4\n.422223344abccd.\n.4322344abbcd4..\n..43344abccd....\n...444abcdd.....\n.....dccd.......\n......dd........\n................\n................',
 'burger': '................\n....44444444....\n..441111112244..\n.41121121122334.\n.41111112222334.\n.43222222233334.\n.cdccddccdccddc.\n.4aaaabbaaabbb4.\n.dccddccccddccd.\n.4aabaaaabbabb4.\n.cddcccddccdccc.\n.4aaaabbaabbbb4.\n.42222222223334.\n..433333333344..\n...4444444444...\n................',
 'gamelle': '................\n.44444444444444.\n4111111111111124\n41aa4bbb4ccc4d24\n4aaaa4bbbb4cc424\n41aaa4bbb4ccc424\n4aaa44bbbb4cc424\n4444444444444424\n41dddd4aacc4bb24\n4ddddd4ccaa4b424\n4111111111111234\n4222222222222334\n.43333333333334.\n..444444444444..\n................\n................',
 'pizza': '................\n.....444444.....\n...4411112244...\n..41aabaaabb24..\n.41abccabddab24.\n.41accbabddba34.\n41abaabccaabba34\n41addabccabccb34\n41addbabaabcca34\n42abbabddbaabb34\n.42accbddaccb34.\n.42bccabaacc334.\n..42babbaab334..\n...4433333344...\n.....444444.....\n................',
 'part': '................\n................\n.......444......\n.....4411144....\n...441111122444.\n.44111112222234.\n.41112222223334.\n.4444222233344d.\n.4aaa4444444bbd.\n.4cccddddccccbd.\n.4aaabbbbaaabbd.\n.4ccccddddcccbd.\n.4aabbbbbbbbbdd.\n..444444444ddd..\n................\n................',
 'tourte': '................\n................\n......4444......\n....44111244....\n...4111411124...\n..411411114224..\n..421111411224..\n.44224222422344.\n.41414141414134.\n.42222222222334.\n..432222222334..\n..432323232344..\n...4333333344...\n....44444444....\n................\n................',
 'maki': '................\n................\n.....444444.....\n...44aaaabb44...\n..4aaabbbabab4..\n.41aabccddbab34.\n.41abaccddabb34.\n.421abaccbab334.\n.4221abbaab3334.\n.41224444443334.\n.41222222333334.\n.41122222333334.\n..412222333334..\n...4433333344...\n.....444444.....\n................',
 'boule': '................\n................\n.....44444......\n...441111244....\n..41111112234...\n..411111222234..\n.4111112222234..\n.4111122222334..\n.4211222223334..\n.4222222233334..\n..42222233334...\n..4333333344....\n...44444444.....\n................\n................\n................',
 'coque': '................\n................\n................\n.....444444.....\n...4411111244...\n..411111122234..\n.41111122222334.\n.41111222223334.\n.43222222333334.\n.44343434343444.\n..443343434344..\n...4444444444...\n................\n................\n................\n................',
 'macaron': '................\n.....444444.....\n...4411111244...\n..411111122234..\n.41111222222334.\n.43222222333334.\n.44343434343434.\n..aaabbbbbbccd..\n.aabbbbbbbccccd.\n.44343434343434.\n.41222222223334.\n..422222233334..\n...4433333344...\n.....444444.....\n................\n................',
 'cloche': '.......dd.......\n......dabd......\n......dbcd......\n.....444444.....\n...4411122244...\n..411112222234..\n..411122222234..\n.41112222222334.\n.41122222223334.\n.41222222223334.\n.42222222233334.\n.44444444444444.\ndaaaabbbbbbbbccd\n.dbbbbbbbccccd..\n..dddddddddd....\n................',
 'perle': '................\n................\n......4444......\n....44222244....\n...4211122234...\n..421111222334..\n..411112222334..\n.42111222223334.\n.42222222233334.\n.42222222331334.\n..422222331134..\n..433333311334..\n...4433333344...\n.....444444.....\n................\n................',
 'dalle': '................\n................\n......4444......\n....44121244....\n..441212121244..\n.41212121212124.\n.42121212121234.\n.43212121212334.\n.4334212123 334.\n.43333442433334.\n..443333333344..\n....44333344....\n......4444......\n................\n................\n................',
 'steak': '................\n................\n.....4444444....\n...44aabaa2244..\n..4abb222ba2234.\n.4ab22a222ba234.\n.4a222ba22222334\n.4b2222ba22a2334\n.4a22a222bba2334\n.422ba2222223334\n.43222ab2223334.\n..4332222233334.\n...44333333344..\n.....4444444....\n................\n................',
 'cube': '................\n.......44.......\n.....441144.....\n...4411111144...\n.44111121111144.\n.42411111111434.\n.42224411443334.\n.42222244333334.\n.42122234333134.\n.42222234333334.\n.42221234313334.\n.44222234333344.\n...4422343344...\n.....442444.....\n.......44.......\n................',
 'capsule': '................\n......4444......\n....44111244....\n...4111112234...\n..411111222234..\n..4dddddddddd4..\n..daaabbbbbccd..\n..da1abbbbbccd..\n..daabbbbbbccd..\n..dabbbbbbcccd..\n..4dddddddddd4..\n..422222222334..\n..432222223334..\n...4333333334...\n....44444444....\n................',
 'banquet': '.......dd.......\n...a..dddd..a...\n..aba..dd..aba..\n...a.4.44.4.a...\n....4144144.....\n...411111124....\n.c..4a2b2c4..c..\nccc.41222234.ccc\n.c.41111112234c.\n..41a2b2c2a234..\n.411111111222 4.\n.42222222223334.\n4111111111111224\n4222222222333334\n.44444444444444.\n................',
}

SPR |= cartes.SPR


def sprite(shape, a, b, wip=False):
    from PIL import Image
    rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)); pal = dict(zip('1234', map(rgb, a.split())))
    pal.update(zip('abcd', map(rgb, (b or a).split()))); im = Image.new('RGBA', (16, 16)); rows = SPR[shape].split('\n')
    for y, row in enumerate(rows):
        for x, c in enumerate(row[:16]):
            if c not in pal: continue
            v = pal[c]
            if wip:                                                          # en préparation : pâle, un pixel sur deux au bord droit
                if x > 9 and (x + y) % 2: continue
                g = sum(v) // 3; v = tuple((q + g + 40) // 2 if (q + g + 40) // 2 < 255 else 255 for q in v)
            im.putpixel((x, y), (*v, 255))
    o = io.BytesIO(); im.save(o, 'PNG', optimize=True); return o.getvalue()


if __name__ == '__main__':
    from . import content as K
    print('difficulté moyenne par âge', curve(K.QUESTS)[1])
    for q, (t, _, _, it) in enumerate(K.QUESTS):
        print(f'{q//5+1}.{q%5+1} {t:28}', f'{steps(*[z[1][0] for z in it]):4} gestes  ', ' + '.join(f'{x} {n} ({K.PRICES[ids[0]]} c)' for n, ids, x in it))
