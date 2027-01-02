"""python3 -m generator.equilibre : une partie entière simulée minute par minute (ventes, bonus, boutique, mine), un joueur seul.
Le joueur ne vend que ce que la ville commande, à un rythme donné en part du seuil de combo de l'âge. Le temps de construction n'est pas compté : les durées sont des planchers."""
import copy, math, random, sys
from multiprocessing import Pool
from . import content as K, mine as m
NOM = ['Îlot', 'Commerce', 'Terres', 'Contremaître', 'Main-d’œuvre', 'Négociation', 'Ateliers']
MACHINE = .5                                                        # part de la main-d'œuvre qui se retrouve dans la cadence : les fermes et les tapis, eux, n'accélèrent pas


BATIR = (.02, .06, .13, .23, .36, .52, .73, 1)                      # part du minerai utile déjà posée à la fin de chaque âge


def partie(rythme=1., part_mine=.2, ren=0, etoiles=(0,) * 6, memoire=None, min_quete=0, joueurs=1, bruit=0, achats='moins cher', graine=0, surplus=0., contrats=0, presence=()):
    """presence : (minutes, nombres de joueurs) — le groupe change en pleine partie, comme joueurs/changer. seul : K.SOLO % des plats pour les mêmes couronnes. joueurs : à n, on produit n fois plus pour des commandes, prix et seuils × K.JOUEURS[n] ; tout est ramené à un joueur. bruit : écart du rythme d'une quête à l'autre. achats : ordre de la boutique. surplus : part de l'usine qui vend hors commande, au goût du jour. contrats : commandes infinies jouées après l'âge 8. etoiles : niveaux de Renommée, Trésor, Grand combo, Remise, Réputation, Chef étoilé. min_quete : minutes de chantier entre deux quêtes."""
    e1, e2, e3, e4, e5, e6 = etoiles; L = K.livre(); mem = memoire or {'niv': [0] * 12, 'et': 1, 'fo': 0, 'livre': set(), 'lev': 0, 'stock': [0.] * 12, 'im': [0] * 8, 'phare': 0}
    hasard = random.Random(graine); taille_j = (K.SOLO if joueurs == 1 else K.JOUEURS[joueurs - 1]) / 100; pas = rythme; fort = pas * joueurs / taille_j
    PRIO = {'moins cher': (), 'commerce': (1,), 'ateliers': (6,), 'machines': (4,), 'mine': (3,), 'îlots': (0, 2)}[achats]
    caisse = K.TRESOR[e2 - 1] if e2 else 0.; bourse = 0.; b = [0] * 7; vendu = {i: L[i] / taille_j for i in list(L)[:-(-len(L) * e6 // 5)] if i in mem['livre']}; faim_e = 1 - e5 / 3; combo = 100.; t = 0; pop = mem['niv']; out = []; fini = None; depense = mem.setdefault('depense', [0.] * 12); BES = besoins(); bati = [0.] * 12; gout = {}; manque = 0
    def lev():
        n = 0
        while n < 50 and mem['lev'] >= 5 * (n + 1) ** 2: n += 1
        return 1 + .02 * n
    for a in range(8):
        r = dict(age=a + 1, t0=t, base=0., ventes=0., primes=0., atelier=0., mine=0., boosts=0., comb=0, mult=[]); vus = {}; s0 = list(mem['stock'])
        for q in [*range(5 * a, 5 * a + 5), *(range(40, 40 + contrats) if a == 7 else ())]:
            ecart = 1 + hasard.uniform(-bruit, bruit); rythme = fort * ecart; sup = (1 - .05 * b[5]) * (1 + K.REN_COMMANDE / 100 * ren + (.25 * (q - 40) if q > 40 else 0)); e = q if q < 40 else 40 + hasard.randrange(len(K.CONTRACTS)); com, prime = K.COMMANDES[(ren - 1) % 6 + 1].get(e, (0, 0)) if ren else (0, 0); com = com or (K.QUESTS + K.CONTRACTS)[e][3]; prime = prime or K.REWARDS[e]
            reste = [[x[1][0], max(1, x[2] * sup), K.PRICES[x[1][0]]] for x in com]; total = [x[1] for x in reste]; faim = K.APPETIT.get(min(q, max(K.APPETIT)), 0) / 100 * faim_e; pause = min_quete
            while pause > 0 or any(n > 1e-6 for _, n, _ in reste):
                if presence and t % presence[0] == 0 and (nj := presence[1][t // presence[0] % len(presence[1])]) != joueurs:
                    # tout est compté par joueur : à l'arrivée d'un ami, la caisse, les ventes et les minerais gardés pèsent moins
                    k = K.JOUEURS[joueurs - 1] / K.JOUEURS[nj - 1]; caisse *= k; bourse *= k; v = taille_j; taille_j = (K.SOLO if nj == 1 else K.JOUEURS[nj - 1]) / 100; joueurs = nj
                    for i in vendu: vendu[i] *= v / taille_j
                    for i in range(12): mem['stock'][i] = depense[i] + (mem['stock'][i] - depense[i]) * k
                    fort = pas * joueurs / taille_j; rythme = fort * ecart
                t += 1; mem['lev'] += 1; gain = 0.; cad = rythme * K.COMBO[a] * (1 + K.OUVRIERS / 100 * MACHINE * b[4]); cad0 = cad; mult = (1 + .2 * b[1] + .01 * len(mem['livre'])) * (1 + .25 * e1) * combo / 100 * lev() * (1 + K.PHARE_BONUS / 100 * mem['phare']) * (1.2 if b[1] >= 20 else 1)
                if pause > 0: pause -= 1; cad = 0
                for x in reste:
                    n = min(x[1], cad / x[2]); x[1] -= n; cad -= n * x[2]
                    if not n: continue
                    s = L.get(x[0]); s = s and s / taille_j; vendu[x[0]] = v = vendu.get(x[0], 0) + n; pal = 1
                    if s: mem['livre'].add(x[0]); pal = 8 if v >= 64 * s else 4 if v >= 8 * s else 2 if v >= s else 1
                    g = n * x[2] * mult * pal; gain += g; r['base'] += n * x[2]; vus[x[0]] = vus.get(x[0], 0) + n * x[2]
                if faim:                                                     # l'appétit : la commande remonte, jamais au-delà du dernier quart atteint ; un joueur prudent stocke avant de livrer : il ne perd pas plus de 30 % de sa cadence
                    for x, n in zip(reste, total):
                        if x[1] > 1e-6: x[1] = max(x[1], min(x[1] + min(n * faim, .3 * cad0 / x[2]), n * math.ceil(4 * x[1] / n - 1e-9) / 4))
                but = 100 + (200 + 100 * e3) * min(1, rythme * (1 + K.OUVRIERS / 100 * MACHINE * b[4])) if gain else 100; chaud = but >= 150       # comme le jeu : plafond selon les ventes au prix de base
                combo = min(but, combo + 20) if combo < but else max(but, combo - (60 if b[4] >= 4 else 120))
                if chaud: r['comb'] += 1
                # surplus : le meilleur plat déjà appris, selon palier et goût
                libre = surplus * rythme * K.COMBO[a]
                if libre and vendu:
                    for k in gout: gout[k] = min(2., gout[k] + .02)
                    i, pal = max(((k, 1 if k not in L else 8 if v >= 64 * L[k] / taille_j else 4 if v >= 8 * L[k] / taille_j else 2 if v >= L[k] / taille_j else 1) for k, v in vendu.items()), key=lambda z: z[1] * gout.get(z[0], 1.))
                    g = libre * pal * gout.get(i, 1.) * mult; gain += g; r['surplus'] = r.get('surplus', 0) + g; vendu[i] += libre / K.PRICES[i]; gout[i] = max(.5, gout.get(i, 1.) - .1 * libre / K.COMBO[a] * taille_j / taille_j)
                if gain: r['mult'].append(gain / max(1e-9, rythme * K.COMBO[a] - max(0, cad)))
                at = sum(mem['im'][:a + 1]) * mult * (1 + K.ATELIER[1] / 100 * b[6]) * (1 + K.ATELIER[2] / 100 * (b[6] >= 6))
                r['ventes'] += gain; r['atelier'] += at; caisse += (gain + at) * (1 - part_mine); bourse += (gain + at) * part_mine
                # boutique : le moins cher d'abord
                while True:
                    c = [(K.BOOSTS[i][3][b[i]] * (1 - .1 * e4) * (1 + K.REN_PRIX / 100 * min(16, ren)), i) for i in range(7) if b[i] < len(K.BOOSTS[i][3]) and (i != 6 or any(mem['im'][:a + 1]))]
                    if not c: fini = fini or (a + 1, t); break
                    c = [x for x in c if x[1] in PRIO] or c
                    if min(c)[0] > caisse: break
                    caisse -= min(c)[0]; r['boosts'] += min(c)[0]; b[min(c)[1]] += 1
                # mine : foreuse neuve d'abord, puis la moins chère
                niv = mem['niv']
                while True:
                    c = [(m.cout(i, niv[i]) * (1 - .1 * e4), i) for i in range(3 * mem['et']) if niv[i] < K.MINE_MAX]; c = [x for x in c if not niv[x[1]]] or c
                    if not c or min(c)[0] > bourse: break
                    bourse -= min(c)[0]; r['mine'] += min(c)[0]; niv[min(c)[1]] += 1
                for i in range(12):
                    if not niv[i]: continue
                    c = m.cadence(i, niv[i], mem['fo'], mem['et']) * (K.SOLO_MINE / 100 if joueurs == 1 else 1) * (1 + .25 * b[3]) * (1 + K.FILON / 100 * min(16, ren)); x = mem['stock'][i] - depense[i]
                    mem['stock'][i] += max(0, min(c, max(K.RESERVE[0], K.RESERVE[1] * c) - x))          # réserve pleine : la foreuse attend
                for L2, k in ((K.ETAGES, 'et'), (K.FONDERIE, 'fo')):
                    n = mem[k] - (k == 'et')
                    if n < 3 and L2[n][1] <= a + 1 and all(mem['stock'][i] - depense[i] >= c for i, c in L2[n][2].items()):
                        for i, c in L2[n][2].items(): depense[i] += c
                        mem[k] += 1; r.setdefault('ouvre', []).append(f'{L2[n][0]} à {t} min')
                # le joueur bâtit de plus en plus, et se sert avant la ville
                for i in range(3 * mem['et']):
                    x = max(0, min(BES[i] * BATIR[a] - bati[i], mem['stock'][i] - depense[i])); bati[i] += x; depense[i] += x
                # phare : tout le minerai et toutes les couronnes en trop
                while mem['phare'] < K.PHARE_MAX:
                    age, or_, ore = m.chantier(mem['phare'])
                    if age > a + 1 or caisse < or_ or any(mem['stock'][i] - depense[i] < c for i, c in ore.items()): break
                    mem.setdefault('avant', []).append([x - y for x, y in zip(mem['stock'], depense)]); caisse -= or_; r['phare'] = r.get('phare', 0) + or_; mem['phare'] += 1; r.setdefault('ouvre', []).append(f"Phare {mem['phare']} à {t} min")
                    for i, c in ore.items(): depense[i] += c
            p = prime * sup; caisse += p * (1 - part_mine); bourse += p * part_mine; r['primes'] += p
        if vus: mem['im'][a] += min(20000, max(vus.values()) / max(10, t - r['t0']) / K.ATELIER[0])
        r.update(manque=[round(1 - b / (B * BATIR[a]), 2) for b, B in zip(bati, BES)], t1=t, caisse=caisse, bourse=bourse, b=list(b), niv=list(mem['niv']), et=mem['et'], fo=mem['fo'], pris=[round(x - y) for x, y in zip(mem['stock'], s0)], use=list(depense), moy=sum(r['mult']) / max(1, len(r['mult']))); out.append(r)
    return out, mem, fini


def besoins():
    """Minerai utile sur une partie : recettes et budget de machines (content.MACHINES), dans l'ordre des foreuses."""
    from . import cuisine as Q
    raw = Q.raw(K.QUESTS); g = lambda x: raw.get('minecraft:' + x, 0); M = K.MACHINES
    return [M['coal'], M['copper'], M['iron'] + g('iron_ingot'), M['zinc'], M['redstone'], M['gold'] + g('gold_ingot'), M['quartz'], M['glowstone'] + g('glowstone_dust'), M['lapis'], M['obsidian'], M['emerald'], M['diamond']]


def renaissances(n=3, **kw):
    """n parties de suite, les étoiles (10 par partie) toujours dans le bonus le moins cher."""
    mem, et, solde, out = None, [0] * 6, 0, []
    for r in range(n):
        R, mem, fini = partie(ren=r, etoiles=tuple(et), memoire=mem, **kw); out.append((R, copy.deepcopy(mem), fini)); solde += 10 + K.VESTIGE * min(16, r)
        while c := [(K.ETOILES[i][3][et[i]], i) for i in range(6) if et[i] < len(K.ETOILES[i][3])]:
            if min(c)[0] > solde: break
            solde -= min(c)[0]; et[min(c)[1]] += 1
    return out


def suite(kw): return [une_de(r, kw) for r in renaissances(4, **kw)]


def une_de(r, kw):
    R, mem, fini = r; B = besoins(); return dict(h=R[-1]['t1'] / 60, caisse=R[-1]['caisse'] / m.chantier(mem['phare'])[1], phare=mem['phare'], reste=[(x - y) / b for x, y, b in zip(mem['stock'], mem['depense'], B)], fini=fini and fini[0], ore1=sum(R[0]['pris']), niv=max(mem['niv']))


def une(kw):
    """Résumé d'une partie : ce qu'un audit doit surveiller."""
    R, mem, fini = partie(**kw); B = besoins(); g = [r['ventes'] + r['primes'] + r['atelier'] for r in R]; d = [r['t1'] - r['t0'] for r in R]
    att = []
    for r in R:
        for o in r.get('ouvre', []):
            nom, t = o.rsplit(' à ', 1)
            for L in (K.ETAGES, K.FONDERIE):
                for n, a, _ in L:
                    if n == nom: att.append((n, int(t.split()[0]) - R[a - 1]['t0']))
    c = [0.] * 12; tot = []
    for r in R: c = [x + y for x, y in zip(c, r['pris'])]; tot.append(c[2] / B[2])
    return dict(kw=kw, h=R[-1]['t1'] / 60, durees=d, gains=g, combo=sum(r['comb'] for r in R) / sum(d), atelier=max(r['atelier'] / r['ventes'] for r in R), caisse=R[-1]['caisse'] / m.chantier(mem['phare'])[1], phare=mem['phare'], et=mem['et'], fo=mem['fo'], attente=att,
                reste=[(x - y) / b for x, y, b in zip(mem['stock'], mem['depense'], B)], fer=tot, niv=max(mem['niv']), fini=fini and fini[0], surplus=max(r.get('surplus', 0) / r['ventes'] for r in R), manque=[r['manque'] for r in R], part=[r['caisse'] / max(1, x) for r, x in zip(R, g)])


def serie(n=400, graine=1):
    """n parties de profils tirés au sort, jouées en parallèle."""
    h = random.Random(graine)
    P = [dict(rythme=round(2 ** h.uniform(-2, 1), 2), part_mine=round(h.uniform(.05, .4), 2), min_quete=h.choice((0, 0, 5, 10, 20)), joueurs=h.choice((1, 1, 2, 3, 3, 5)), bruit=.4, surplus=h.choice((0, 0, .3, 1)), contrats=h.choice((0, 0, 3)), achats=h.choice(('moins cher', 'commerce', 'ateliers', 'machines', 'mine', 'îlots')), graine=i) for i in range(n)]
    with Pool() as p: return p.map(une, P, chunksize=4)


def synthese(S):
    q = lambda v: (lambda x: '%.3g / %.3g / %.3g' % (x[len(x) // 20], x[len(x) // 2], x[-1 - len(x) // 20]))(sorted(v))
    print(f'{len(S)} parties (5 % / médiane / 95 %)'); print(' heures', q([x['h'] for x in S])); print(' combo actif', q([x['combo'] for x in S])); print(' ateliers / ventes, pire âge', q([x['atelier'] for x in S])); print(' caisse finale / prix du prochain chantier', q([x['caisse'] for x in S]))
    print(' chantiers du phare', q([x['phare'] for x in S]), '| mine finie', sum(x['et'] == 4 and x['fo'] == 3 for x in S), '| foreuse au maximum', sum(x['niv'] >= K.MINE_MAX for x in S), '| boutique vidée à l’âge', {a: sum(x['fini'] == a for x in S) for a in (5, 6, 7, 8, None)})
    for i, f in enumerate(K.FOREUSES): print(f'  reste / utile {f[0]:11}', q([x['reste'][i] for x in S]))
    for a in range(8): print(f'  âge {a+1} : minutes', q([x['durees'][a] for x in S]), '| gain contre l’âge d’avant ×', q([x['gains'][a] / x['gains'][a - 1] for x in S]) if a else '', '| fer cumulé / utile', q([x['fer'][a] for x in S]))
    print('  parties où les ateliers dépassent la moitié des ventes :', sum(x['atelier'] > .5 for x in S))
    for n in [x[0] for x in K.ETAGES + K.FONDERIE]: v = [w for x in S for m2, w in x['attente'] if m2 == n]; print(f'  attente {n:14}', q(v), f'({len(v)})')


if __name__ == '__main__':
    if 'serie' in sys.argv:
        synthese(serie()); q = lambda v: '%.3g / %.3g / %.3g' % (sorted(v)[len(v) // 20], sorted(v)[len(v) // 2], sorted(v)[-1 - len(v) // 20])
        with Pool() as p: Z = p.map(suite, [dict(rythme=2 ** h.uniform(-1.5, 1), part_mine=h.uniform(.1, .3), min_quete=h.choice((0, 5, 10)), bruit=.3, graine=i) for h in [random.Random(5)] for i in range(100)])
        for r in range(4): X = [z[r] for z in Z]; print(f'  partie {r+1} : heures', q([x['h'] for x in X]), '| phare', q([x['phare'] for x in X]), '| caisse', q([x['caisse'] for x in X]), '| fer', q([x['reste'][2] for x in X]), '| or', q([x['reste'][5] for x in X]), '| minerai de l’âge 1', q([x['ore1'] for x in X]))
        sys.exit()
    f = lambda n: f'{n/1e6:.1f}M' if n >= 1e6 else f'{n/1e3:.0f}k' if n >= 1e4 else f'{n:.0f}'
    for nom, kw in (('rythme = seuil', {}), ('rythme = moitié', dict(rythme=.5)), ('rythme = quart', dict(rythme=.25)), ('seuil, 10 min de chantier par quête', dict(min_quete=10))):
        R, mem, fini = partie(**kw); print(f'\n{nom} : {R[-1]["t1"]/60:.1f} h, boutique achetée en entier à (âge, min) {fini}')
        for r in R: print(f"  âge {r['age']} {r['t1']-r['t0']:4} min  base {f(r['base']):>5} ventes {f(r['ventes']):>6} (×{r['moy']:.1f}) primes {f(r['primes']):>5} ateliers {f(r['atelier']):>5} | boosts {f(r['boosts']):>5} mine {f(r['mine']):>5} phare {f(r.get('phare', 0)):>5} caisse {f(r['caisse']):>6} | com {r['b'][1]:2} machines {r['b'][4]} ateliers {r['b'][6]:2} | combo {100*r['comb']//(r['t1']-r['t0'])} % | {r.get('ouvre','')}")
        B = besoins(); tot = [sum(r['pris'][i] for r in R) for i in range(12)]
        print('  minerai extrait, part bue par les chantiers, reste / utile :', ', '.join(f"{K.FOREUSES[i][0]} {f(tot[i])} {100*R[-1]['use'][i]/max(1,tot[i]):.0f} % ×{(tot[i]-R[-1]['use'][i])/B[i]:.1f}" for i in range(12)))
