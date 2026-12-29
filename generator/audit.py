"""python3 -m generator.audit : la progression est-elle faisable, ni trop facile ni impossible ? (utilisé aussi à la construction)"""
from . import cuisine as Q, content as K, mine
M, C, F, A = 'minecraft:', 'create:', 'farmersdelight:', 'archipel:'

# secondes par opération d'UNE machine à 128 tr/min (formules de Create 6 ; four : 1 ventilateur traite par lots)
SEC = dict(mix=3.5, compact=1.2, press=.8, cut=.8, deploy=.8, fill=1., mill=1., cook=.6, smelt=.6, haunt=.6, craft=1.5, grid=4., chain=.8)
# récolte horaire d'une case de champ irrigué, vitesse de pousse d'origine (tirage aléatoire 3) ; None : ne pousse pas
YIELD = {M+'wheat': 2.5, M+'wheat_seeds': 4., M+'carrot': 7., M+'potato': 7., M+'beetroot': 6., F+'tomato': 7., F+'onion': 7., F+'cabbage': 4., F+'rice': 2.5, M+'sugar_cane': 6.6, M+'cocoa_beans': 14., M+'sweet_berries': 20., M+'melon': 3., M+'cactus': 6.6, M+'bamboo': 15., M+'glow_berries': 6., M+'nether_wart': 4., M+'chorus_fruit': 4.}
FERTILE = 6                                                     # terres fertiles au maximum : pousse × 6
BURN = 160.                                                     # un gâteau de Blaze surchauffe 160 s

# premier âge (1-8) où chaque ressource est garantie : île de départ, sous-sol, puis cadeaux de fin d'âge
START = {M+x: 1 for x in 'wheat wheat_seeds carrot potato sugar_cane apple beef mutton cod dried_kelp bowl iron_ingot gold_ingot glowstone_dust'.split()} | {'~water': 1}
SEEDS = {F+'tomato_seeds': F+'tomato', F+'cabbage_seeds': F+'cabbage', M+'pumpkin_seeds': M+'pumpkin', M+'melon_seeds': M+'melon', M+'beetroot_seeds': M+'beetroot', M+'chicken_spawn_egg': M+'egg', M+'chorus_flower': M+'chorus_fruit', M+'pig_spawn_egg': M+'porkchop'}


def ages():
    """Premier âge où chaque matière première est garantie."""
    a = dict(START)
    for n, g in enumerate(K.GIFTS):
        for x in g:
            i = x.split('*')[0]; a.setdefault(SEEDS.get(i, i), n + 2)
            if i == M+'chicken_spawn_egg': a.setdefault(M+'chicken', n + 2)
            if i == M+'pig_spawn_egg': a.setdefault(F+'ham', n + 2)
    return a


def ops(items):
    """Opérations {recette: (procédé, nombre, chaleur)} et matières premières pour une commande."""
    out, raw = {}, {}
    def add(i, n):
        if i in Q.RAW: raw[i] = raw.get(i, 0) + n; return
        r = Q.recipe(i); ing, k = Q.needs(i); b = n / r['n']; o = out.setdefault(i, [r['kind'], 0, r.get('heat', 0)]); o[1] += b * k
        for x, q in ing: add(x, q * b)
    for _, ids, n in items: add(ids[0], n)
    return out, raw


def report():
    rows = []; seen = ages()
    for s, (t, _, _, items) in enumerate(K.QUESTS):
        o, raw = ops(items); age = s // 5 + 1
        machine = sum(n * SEC[k] for k, n, _ in o.values()) / 3600; slow = max((n * SEC[k] / 3600, i) for i, (k, n, _) in o.items()) if o else (0, '')
        heat = sum(n * SEC[k] for k, n, h in o.values() if h) / 3600; blue = sum(n * SEC[k] for k, n, h in o.values() if h == 2)
        land = sum(n / YIELD[i] for i, n in raw.items() if i in YIELD)
        rows.append(dict(s=s, name=t, age=age, machine=machine, slow=slow, heat=heat, cakes=blue / BURN, land=land, steps=Q.steps(*[i[1][0] for i in items]),
                         late=[i for i in raw if seen.get(i, 99) > age], sale=sum(K.PRICES[i[1][0]] * i[2] for i in items), gain=K.REWARDS[s]))
    return rows


# matière première -> ce que vend le grainetier pour la produire ; les autres viennent du sous-sol, de l'eau ou des arbres
SOURCE = {M+'melon': M+'melon_seeds', M+'chorus_fruit': M+'chorus_flower'} | {M+x: M+x for x in 'wheat_seeds carrot potato sweet_berries sugar_cane cocoa_beans brown_mushroom red_mushroom cactus bamboo glow_berries nether_wart'.split()} | {F+'onion': F+'onion', F+'rice': F+'rice', F+'cabbage': F+'cabbage_seeds', F+'tomato': F+'tomato_seeds',
          M+'wheat': M+'wheat_seeds', M+'beetroot': M+'beetroot_seeds', M+'pumpkin': M+'pumpkin_seeds', M+'apple': M+'oak_sapling', M+'bowl': M+'oak_sapling', M+'dried_kelp': M+'kelp', M+'egg': M+'chicken_spawn_egg', M+'chicken': M+'chicken_spawn_egg',
          M+'beef': M+'cow_spawn_egg', M+'porkchop': M+'pig_spawn_egg', F+'ham': M+'pig_spawn_egg', M+'mutton': M+'sheep_spawn_egg', M+'cod': M+'cod_bucket'}
AUTRE = {M+'iron_ingot': 'sous-sol', M+'gold_ingot': 'sous-sol', M+'glowstone_dust': 'sous-sol', '~water': 'mer'}


DEPART = {M+'wheat_seeds'}                                          # donné au départ, et l'herbe en redonne sans fin


def acces():
    """[(âge du premier usage, ingrédient brut, où le trouver)] pour toutes les quêtes et tous les contrats."""
    vendu = {o: a + 1 for a, (_, t) in enumerate(K.SAISONS) for _, o, _ in t} | {i: 1 for i in DEPART}; out = []; vus = set()
    for s, q in enumerate(K.QUESTS + K.CONTRACTS):
        age = min(8, s // 5 + 1)
        for i in sorted(set(Q.raw([q])) - vus):
            vus.add(i)
            if i in AUTRE: out.append((age, i, AUTRE[i])); continue
            o = SOURCE.get(i); assert vendu.get(o, 99) <= age, ('ingrédient inaccessible', q[0], i, o, vendu.get(o))
            out.append((age, i, 'départ' if o in DEPART else f'grainetier dès l’âge {vendu[o]} : {o.split(":")[1]}'))
    for a in range(1, 9): assert sum(x[0] == a and x[2] != 'mer' for x in out) >= 3, ('trop peu de nouveaux ingrédients', a, [x for x in out if x[0] == a])
    return out


def cartes_():
    """Chaque ville d'après demande des plats plus longs, faits d'ingrédients qu'on peut tous produire à ce moment-là."""
    from . import cartes as V
    base = set(Q.raw(K.QUESTS)); out = []
    neuf = {}; mine_ = {M+'obsidian', M+'gold_nugget'}
    for v, (plats, dons, _, troc) in enumerate(V.VILLES, 1):
        donne = {x.split('*')[0] for x in dons} | {o for _, o, _ in troc} | ({M+'honeycomb'} if any('bee_nest' in x for x in dons) else set()) | ({M+'amethyst_shard'} if any('budding' in x for x in dons) else set())
        for x in donne: neuf.setdefault(x, v)
        for p in plats:                                                       # chaque plat passe sous un déployeur ou un bec verseur, lui ou sa version crue
            gestes = lambda i: ((Q.recipe(i) or {}).get('ing') if (Q.recipe(i) or {}).get('kind') == 'chain' else [])
            assert any(e[0] in '+~' for i in [p, *[x for x, _ in Q.needs(p)[0]]] if i in Q.RECIPES for e in gestes(i)[1:]), ('plat sans déployeur ni bec verseur', p)
        for s, (items, gain) in K.COMMANDES[v].items():
            raw = Q.raw([(0, 0, 0, items)]); perdus = [i for i in raw if i not in base | mine_ and neuf.get(i, 9) > v]; assert not perdus, ('ingrédient inaccessible', v, s, perdus)
            q = (K.QUESTS + K.CONTRACTS)[s]; assert Q.steps(*[i[1][0] for i in items]) > Q.steps(*[i[1][0] for i in q[3]]) and gain > K.REWARDS[s], ('pas plus dur', v, s)
        out.append(max(Q.steps(p) for p in plats))
    assert out[-1] == max(out) > 1.5 * Q.steps(A+'banquet_stellaire'), out
    return out


def marche():
    """Le marché dépanne sans remplacer la mine ni l'atelier : un lot coûte une part raisonnable de ce que rapporte l'âge."""
    gain = [sum(K.REWARDS[5 * a:5 * a + 5]) + sum(K.PRICES[i[1][0]] * i[2] for q in K.QUESTS[5 * a:5 * a + 5] for i in q[3]) for a in range(8)]; out = []
    for nom, _, marge, offres in K.MARCHE:
        assert len(offres) <= 45
        for i, lot, val, age in offres:
            assert i not in K.PRICES, ('revendable au quai', i)
            part = [K.prix_marche(marge, lot, val, a) / gain[a - 1] for a in range(age, 9)]; out.append((nom, i, lot, age, K.prix_marche(marge, lot, val, age), part[0]))
            assert part[0] <= .25, ('hors de prix', i, part[0])
            assert all(x > y for x, y in zip(part, part[1:])), ('de plus en plus cher', i, part)
    vendu = {o[0]: o[3] for r in K.MARCHE for o in r[3]}
    for n, g in enumerate(K.GIFTS):                                          # un cadeau n'est jamais vendu avant d'être offert
        for x in g: assert vendu.get(x.split('*')[0], 9) >= n + 2 or x.split('*')[0] in COURANT, ('cadeau déjà en vente', x)
    return out


COURANT = {C+x for x in 'andesite_alloy goggles belt_connector andesite_funnel water_wheel basin depot mechanical_crafter deployer spout blaze_burner brass_casing zinc_ingot encased_fan steam_engine mechanical_arm precision_mechanism brass_funnel'.split()} | {M+'soul_sand', M+'glowstone_dust', M+'lava_bucket'}


def elan():
    """Paliers, livre et express accélèrent sans écraser les quêtes."""
    s = K.livre(); assert len(s) >= 60 and all(K.PRICES[i] * n >= 1400 for i, n in s.items())
    for i, (_, _, _, items) in enumerate(K.QUESTS):
        _, _, q, g = K.express(i); assert g <= .6 * K.REWARDS[i], ('express trop payée', i, g); assert q <= max(4, .06 * max(x[2] for x in items))


def rythme():
    """Le combo demande une vraie production, sans être hors d'atteinte ; tout bonus empilé tient dans un entier de 32 bits."""
    for a in range(8):
        v = sum(K.PRICES[i[1][0]] * i[2] for q in K.QUESTS[5 * a:5 * a + 5] for i in q[3]); assert 15 <= v / K.COMBO[a] <= 130, ('seuil de combo', a + 1, v / K.COMBO[a])
    mult = 150 * (100 + 20 * len(K.BOOSTS[1][3])) // 100 + 150 * len(K.livre()) // 100
    mult = mult * (100 + 25 * len(K.ETOILES[0][3])) // 100 * (300 + 100 * len(K.ETOILES[2][3])) // 100
    assert max(K.PRICES.values()) * 64 * 8 / 100 * mult < 2 ** 31, 'vente trop grosse'     # goût, levain et phare : quai/facteur plafonne à 2 milliards
    assert 999 * 10 * mult * (100 + K.LEVAIN[0] * K.LEVAIN[1]) // 100 < 2 ** 31, 'atelier trop gros'
    assert max(K.BOOSTS[1][3]) * max(K.JOUEURS) < 2 ** 31
    assert max(max(b[3]) for b in K.BOOSTS) * max(K.JOUEURS) // 100 * (1 + 16 * K.REN_PRIX // 100) < 2 ** 31, 'boutique trop chère'
    assert f'PART = {K.OUVRIERS},' in open(__file__.replace('audit.py', 'mod/Cadence.java')).read(), 'Cadence.java et content.OUVRIERS diffèrent'
    for i, j in K.JALONS.items(): assert max(j) <= len(K.BOOSTS[i - 1][3])
    assert min(40, 10 + 40) < sum(sum(e[3]) for e in K.ETOILES) and 10 >= min(min(e[3]) for e in K.ETOILES)


def check():
    """Refuse un pack bloquant, trop facile ou infaisable."""
    acces(); cartes_(); marche(); elan(); rythme(); mine.verifier(); Q.curve(K.QUESTS); R = report(); mean = lambda k: [sum(r[k] for r in R[5*a:5*a+5]) / 5 for a in range(8)]; m = mean('machine')
    assert not any(r['late'] for r in R), ('ingrédient introuvable', [(r['name'], r['late']) for r in R if r['late']])
    assert all(x < y for x, y in zip(m, m[1:])), ('travail non croissant', m)
    last = [r['machine'] for r in R[35:]]; assert last == sorted(last) and last[-1] >= 3 * max(r['machine'] for r in R[:35]), ('fin trop facile', last)
    for r in R: assert r['slow'][0] <= 5 and r['land'] / FERTILE <= 1500, ('infaisable', r)
    return R


if __name__ == '__main__':
    print(f'{"quête":28} gestes  machine·h  goulot(min)            chauffe·h gâteaux champs(case·h)  vente  prime  manque')
    for r in report():
        print(f'{r["age"]}.{r["s"]%5+1} {r["name"]:24} {r["steps"]:5} {r["machine"]:9.2f} {r["slow"][0]*60:7.0f} {r["slow"][1].split(":")[-1]:18} {r["heat"]:6.2f} {r["cakes"]:7.0f} {r["land"]:10.0f} {r["sale"]:9} {r["gain"]:7}  {[i.split(":")[1] for i in r["late"]] or ""}')
