"""python3 -m generator.audit : la progression est-elle faisable, ni trop facile ni impossible ? (utilisé aussi à la construction)"""
from . import cuisine as Q, content as K
M, C, F, A = 'minecraft:', 'create:', 'farmersdelight:', 'archipel:'

# secondes par opération d'UNE machine à 128 tr/min (formules de Create 6 ; four : 1 ventilateur traite par lots)
SEC = dict(mix=3.5, compact=1.2, press=.8, cut=.8, deploy=.8, fill=1., mill=1., cook=.6, smelt=.6, haunt=.6, craft=1.5, grid=4., chain=.8)
# récolte horaire d'une case de champ irrigué, vitesse de pousse d'origine (tirage aléatoire 3) ; None : ne pousse pas
YIELD = {M+'wheat': 2.5, M+'wheat_seeds': 4., M+'carrot': 7., M+'potato': 7., M+'beetroot': 6., F+'tomato': 7., F+'onion': 7., F+'cabbage': 4., F+'rice': 2.5, M+'sugar_cane': 6.6, M+'cocoa_beans': 14., M+'sweet_berries': 20.}
FERTILE = 6                                                     # terres fertiles au maximum : pousse × 6
BURN = 160.                                                     # un gâteau de Blaze surchauffe 160 s

# premier âge (1-8) où chaque ressource est garantie : île de départ, sous-sol, puis cadeaux de fin d'âge
START = {M+x: 1 for x in 'wheat wheat_seeds carrot potato beetroot sweet_berries sugar_cane apple egg beef chicken mutton porkchop cod dried_kelp bowl iron_ingot gold_ingot glowstone_dust'.split()} | {F+'ham': 1, '~water': 1}
SEEDS = {F+'tomato_seeds': F+'tomato', F+'cabbage_seeds': F+'cabbage', M+'pumpkin_seeds': M+'pumpkin'}


def ages():
    """Premier âge où chaque matière première est garantie."""
    a = dict(START)
    for n, g in enumerate(K.GIFTS):
        for x in g:
            i = x.split('*')[0]; a.setdefault(SEEDS.get(i, i), n + 2)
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


def check():
    """Refuse un pack bloquant, trop facile ou infaisable."""
    Q.curve(K.QUESTS); R = report(); mean = lambda k: [sum(r[k] for r in R[5*a:5*a+5]) / 5 for a in range(8)]; m = mean('machine')
    assert not any(r['late'] for r in R), ('ingrédient introuvable', [(r['name'], r['late']) for r in R if r['late']])
    assert all(x < y for x, y in zip(m, m[1:])), ('travail non croissant', m)
    last = [r['machine'] for r in R[35:]]; assert last == sorted(last) and last[-1] >= 3 * max(r['machine'] for r in R[:35]), ('fin trop facile', last)
    for r in R: assert r['slow'][0] <= 5 and r['land'] / FERTILE <= 1500, ('infaisable', r)
    return R


if __name__ == '__main__':
    print(f'{"quête":28} gestes  machine·h  goulot(min)            chauffe·h gâteaux champs(case·h)  vente  prime  manque')
    for r in report():
        print(f'{r["age"]}.{r["s"]%5+1} {r["name"]:24} {r["steps"]:5} {r["machine"]:9.2f} {r["slow"][0]*60:7.0f} {r["slow"][1].split(":")[-1]:18} {r["heat"]:6.2f} {r["cakes"]:7.0f} {r["land"]:10.0f} {r["sale"]:9} {r["gain"]:7}  {[i.split(":")[1] for i in r["late"]] or ""}')
