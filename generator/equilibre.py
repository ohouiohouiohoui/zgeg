"""python3 -m generator.equilibre : une partie entière simulée minute par minute (ventes, bonus, boutique, mine), un joueur seul.
Le joueur ne vend que ce que la ville commande, à un rythme donné en part du seuil de combo de l'âge. Le temps de construction n'est pas compté : les durées sont des planchers."""
import sys
from . import content as K, mine as m
NOM = ['Îlot', 'Commerce', 'Terres', 'Contremaître', 'Main-d’œuvre', 'Négociation', 'Impôts']


def partie(rythme=1., part_mine=.2, ren=0, etoiles=(0,) * 6, memoire=None, age_max=1, min_quete=0, combo_base=False, impot=5):
    """etoiles : niveaux de Renommée, Trésor, Grand combo, Remise, Réputation, Vieux routier. min_quete : minutes de chantier entre deux quêtes. combo_base et impot : réglages à l'essai (combo mesuré avant bonus, couronnes d'impôts par étape et niveau)."""
    e1, e2, e3, e4, e5, e6 = etoiles; L = K.livre(); mem = memoire or {'niv': [0] * 12, 'et': 1, 'fo': 0, 'livre': set(), 'lev': 0, 'stock': [0.] * 12, 'im': [0] * 8}
    caisse = K.TRESOR[e2 - 1] if e2 else 0.; bourse = 0.; b = [0] * 7; b[1] = 2 * e6; vendu = {}; combo = 100.; t = 0; pop = mem['niv']; out = []; amax = max(age_max, 1); fini = None
    def lev():
        n = 0
        while n < 50 and mem['lev'] >= 5 * (n + 1) ** 2: n += 1
        return 1 + .02 * n
    for a in range(8):
        r = dict(age=a + 1, t0=t, base=0., ventes=0., primes=0., impots=0., atelier=0., mine=0., boosts=0., comb=0, mult=[]); amax = max(amax, a + 1); vus = {}; s0 = list(mem['stock']); depense = [0.] * 12
        for q in range(5 * a, 5 * a + 5):
            sup = max(.05, 1 - .05 * b[5] - .1 * e5) * (1 + .5 * ren); taille = 1 + .5 * ren
            reste = [[x[1][0], max(1, x[2] * sup), K.PRICES[x[1][0]]] for x in K.QUESTS[q][3]]; pause = min_quete
            while pause > 0 or any(n > 1e-6 for _, n, _ in reste):
                t += 1; mem['lev'] += 1; gain = 0.; cad = rythme * K.COMBO[a]; mult = (1 + .2 * b[1] + .01 * len(mem['livre'])) * (1 + .25 * e1) * combo / 100 * lev() * (1 + .05 * min(16, ren)) * (1.2 if b[1] >= 20 else 1)
                if pause > 0: pause -= 1; cad = 0
                for x in reste:
                    n = min(x[1], cad / x[2]); x[1] -= n; cad -= n * x[2]
                    if not n: continue
                    s = L.get(x[0]); vendu[x[0]] = v = vendu.get(x[0], 0) + n; pal = 1
                    if s: mem['livre'].add(x[0]); pal = 8 if v >= 64 * s else 4 if v >= 8 * s else 2 if v >= s else 1
                    g = n * x[2] * mult * pal; gain += g; r['base'] += n * x[2]; vus[x[0]] = vus.get(x[0], 0) + n * x[2]
                chaud = (rythme * K.COMBO[a] if gain else 0) >= K.COMBO[a] if combo_base else gain >= K.COMBO[a]
                combo = min(300 + 100 * e3, combo + 20) if chaud else max(100, combo - 120)
                if chaud: r['comb'] += 1
                if gain: r['mult'].append(gain / max(1e-9, rythme * K.COMBO[a] - max(0, cad)))
                imp = (q + 1) * b[6] * impot * (2 if b[6] >= 6 else 1); at = sum(mem['im'][:a + 1]) * mult if a else mem['im'][0] * mult
                r['ventes'] += gain; r['impots'] += imp; r['atelier'] += at; caisse += (gain + imp + at) * (1 - part_mine); bourse += (gain + imp + at) * part_mine
                # boutique : le moins cher d'abord
                while True:
                    c = [(K.BOOSTS[i][3][b[i]] * (1 - .1 * e4), i) for i in range(7) if b[i] < len(K.BOOSTS[i][3])]
                    if not c: fini = fini or (a + 1, t); break
                    if min(c)[0] > caisse: break
                    caisse -= min(c)[0]; r['boosts'] += min(c)[0]; b[min(c)[1]] += 1
                # mine : foreuse neuve d'abord, puis la moins chère
                niv = mem['niv']
                while True:
                    c = [(m.cout(i, niv[i]) * (1 - .1 * e4), i) for i in range(3 * mem['et']) if niv[i] < K.MINE_MAX]; c = [x for x in c if not niv[x[1]]] or c
                    if not c or min(c)[0] > bourse: break
                    bourse -= min(c)[0]; r['mine'] += min(c)[0]; niv[min(c)[1]] += 1
                for i in range(12): mem['stock'][i] += m.cadence(i, niv[i], mem['fo'], mem['et']) * (1 + .25 * b[3]) if niv[i] else 0
                for L2, k in ((K.ETAGES, 'et'), (K.FONDERIE, 'fo')):
                    n = mem[k] - (k == 'et')
                    if n < 3 and L2[n][1] <= amax and all(mem['stock'][i] - depense[i] >= c for i, c in L2[n][2].items()):
                        for i, c in L2[n][2].items(): depense[i] += c
                        mem[k] += 1; r.setdefault('ouvre', []).append(f'{L2[n][0]} à {t} min')
            p = K.REWARDS[q] * sup; caisse += p * (1 - part_mine); bourse += p * part_mine; r['primes'] += p
        if vus: mem['im'][a] += min(20000, max(vus.values()) / max(10, t - r['t0']) / 2)
        r.update(t1=t, caisse=caisse, bourse=bourse, b=list(b), niv=list(mem['niv']), et=mem['et'], fo=mem['fo'], pris=[round(x - y) for x, y in zip(mem['stock'], s0)], moy=sum(r['mult']) / max(1, len(r['mult']))); out.append(r)
    return out, mem, fini


def besoins():
    """Minerai utile sur une partie : recettes et budget de machines (content.MACHINES), dans l'ordre des foreuses."""
    from . import cuisine as Q
    raw = Q.raw(K.QUESTS); g = lambda x: raw.get('minecraft:' + x, 0); M = K.MACHINES
    return [M['coal'], M['copper'], M['iron'] + g('iron_ingot'), M['zinc'], M['redstone'], M['gold'] + g('gold_ingot'), M['quartz'], M['glowstone'] + g('glowstone_dust'), M['lapis'], M['obsidian'], M['emerald'], M['diamond']]


if __name__ == '__main__':
    f = lambda n: f'{n/1e6:.1f}M' if n >= 1e6 else f'{n/1e3:.0f}k' if n >= 1e4 else f'{n:.0f}'
    for nom, kw in (('rythme = seuil', {}), ('rythme = moitié', dict(rythme=.5)), ('rythme = quart', dict(rythme=.25)), ('seuil, 10 min de chantier par quête', dict(min_quete=10))):
        R, mem, fini = partie(**kw); print(f'\n{nom} : {R[-1]["t1"]/60:.1f} h, boutique achetée en entier à (âge, min) {fini}')
        for r in R: print(f"  âge {r['age']} {r['t1']-r['t0']:4} min  base {f(r['base']):>5} ventes {f(r['ventes']):>6} (×{r['moy']:.1f}) primes {f(r['primes']):>5} impôts {f(r['impots']):>5} ateliers {f(r['atelier']):>5} | boosts {f(r['boosts']):>5} mine {f(r['mine']):>5} caisse {f(r['caisse']):>6} | com {r['b'][1]:2} imp {r['b'][6]:2} | combo {100*r['comb']//(r['t1']-r['t0'])} % | {r.get('ouvre','')}")
        B = besoins(); tot = [sum(r['pris'][i] for r in R) for i in range(12)]
        print('  minerai extrait / utile :', ', '.join(f"{K.FOREUSES[i][0]} {f(tot[i])}/{f(B[i])} ×{tot[i]/B[i]:.0f}" for i in range(12)))
