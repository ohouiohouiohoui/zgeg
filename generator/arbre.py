"""L'arbre FTB Quests : config/ftbquests/quests (chapitres et textes) et arbre.txt, la table que lit generator/mod/Arbre.java.
Chaque tâche suit un score du jeu en direct : commandes du quai, boosts, foreuses, phare. Sans FTB Quests, rien de tout cela ne sert et rien ne casse."""
import hashlib, json
from . import content as K, grotte, mine, vivant

M, C, F, A = K.M, K.C, K.F, K.A
DEMANDE_MAX = 1


def ident(*nom): return '%016X' % (int(hashlib.sha256('/'.join(map(str, nom)).encode()).hexdigest()[:16], 16) >> 1 | 1 << 32)


def snbt(o):
    if isinstance(o, dict): return '{' + ', '.join(f'{k if k.replace("_", "").isalnum() else json.dumps(k)}: {snbt(v)}' for k, v in o.items()) + '}'
    if isinstance(o, list): return '[' + ', '.join(map(snbt, o)) + ']'
    if isinstance(o, bool): return 'true' if o else 'false'
    if isinstance(o, float): return f'{o:g}d'
    if isinstance(o, int): return str(o)
    return json.dumps(o, ensure_ascii=False)


# FTB Quests n'a pas de traduction française : ce que voit le joueur
FRANCAIS = {**{'ftbquests.' + k: v for k, v in {
    'keys': 'FTB Quests', 'file.completed': 'Tous les chapitres sont finis !', 'chapter.completed': 'Chapitre fini !', 'quest.completed': 'Quête finie !', 'task.completed': 'Étape finie !', 'task': 'Étape', 'tasks': 'Étapes', 'reward': 'Récompense', 'rewards': 'Récompenses',
    'quest.locked': 'Verrouillée : finis d’abord les quêtes précédentes', 'quest.misc.optional': 'Quête facultative', 'quest.misc.optional_task': 'Étape facultative', 'quest.misc.completion_count': 'Finie %s fois', 'quest.misc.completion_count.plural': 'Finie %s fois', 'quest.hidden_quests_footer': '%d cachées', 'quest.min_required_header': '%d requises',
    'dependencies.show.completed': 'Finies (%s)', 'dependencies.show.uncompleted': 'À finir (%s)', 'gui.preferences': 'Préférences', 'gui.no_tasks': 'Aucune étape', 'gui.no_rewards': 'Aucune récompense', 'gui.requires': 'Demande', 'gui.required_by': 'Ouvre', 'gui.collect_rewards': 'Clique pour tout récupérer !',
    'gui.pin': 'Épingler', 'gui.unpin': 'Détacher', 'gui.autopin.on': 'Épinglage auto : oui', 'gui.autopin.off': 'Épinglage auto : non', 'gui.view_dependencies': 'Voir les quêtes précédentes', 'gui.view_dependants': 'Voir les quêtes suivantes', 'gui.no_dependencies': 'Aucune quête avant', 'gui.no_dependants': 'Aucune quête après',
    'gui.goto_linked_quest': 'Aller à la quête (chapitre : %s)', 'gui.view_quest_links': 'Voir les liens de la quête', 'gui.xp_rewards_claimed': 'Expérience récupérée', 'gui.all_rewards_claimed': 'Tout est récupéré', 'gui.submit': 'Donner', 'gui.wiki': 'Ouvrir le wiki', 'gui.change_progress': 'Changer la progression', 'gui.reward_selector': 'Choisis ta récompense',
    'task.ftbquests.item': 'Objet', 'task.ftbquests.item.consume_true': 'L’objet est pris', 'task.ftbquests.item.consume_false': 'Tu gardes l’objet', 'task.ftbquests.item.valid_items': 'Objets acceptés :', 'task.ftbquests.item.view_items': 'Clique pour voir les objets acceptés', 'task.ftbquests.item.click_recipe': 'Clique pour voir la recette',
    'task.click_to_submit': 'Clique pour donner', 'task.auto_detected': 'Détecté tout seul dans ton inventaire', 'task.task_screen_only': 'À donner sur l’écran dédié', 'task.click_to_submit_all': 'Clique pour tout donner',
    'task.ftbquests.custom': 'Suivi en direct', 'task.ftbquests.checkmark': 'À cocher', 'reward.ftbquests.item': 'Objet', 'reward.ftbquests.xp': 'Expérience', 'reward.team_reward': 'Récompense d’équipe', 'reward.claim_all': 'Tout récupérer', 'reward.claim_xp': 'Récupérer l’expérience', 'reward.collected': 'Récompense reçue !'}.items()},
    'key.ftbquests.quests': 'Ouvrir l’arbre de quêtes', 'key.ftbquests.cycle_pinned_tracker': 'Afficher les quêtes épinglées', 'item.ftbquests.book.tooltip': 'Clic droit pour ouvrir l’arbre de quêtes', 'sidebar_button.ftbquests.quests': 'Quêtes', 'sidebar_button.ftbquests.quests.no_team': 'Rejoins une équipe pour faire les quêtes'}


class Arbre:
    def __init__(s): s.lang, s.table, s.chapitres, s.groupes, s.quetes = {}, [], [], [], {}

    def groupe(s, nom): g = ident('groupe', nom); s.groupes.append({'id': g}); s.lang[f'chapter_group.{g}.title'] = nom; s.g = g

    def chapitre(s, cle, nom, icone, sous):
        c = ident('chapitre', cle); s.c = {'id': c, 'group': s.g, 'order_index': len(s.chapitres), 'filename': cle, 'icon': {'id': icone, 'count': 1}, 'default_quest_shape': '', 'default_hide_dependency_lines': False, 'quests': [], 'quest_links': []}
        s.chapitres.append(s.c); s.lang[f'chapter.{c}.title'] = nom; s.lang[f'chapter.{c}.chapter_subtitle'] = [sous]

    def quete(s, cle, x, y, nom, icone, texte, taches, avant=(), dons=(), xp=0, forme='', taille=0., option=False, sous=''):
        """taches : ('score', titre, icône, suivi, maximum) | ('objet', id, n) | ('lu',). suivi : « S score objectif », « N … » (reste acquis), « V x y z rayon », « T statistique », « Q étape ligne »."""
        q = ident('quete', cle); assert cle not in s.quetes, cle; assert all(a in s.quetes for a in avant), (cle, avant); s.quetes[cle] = q; T = []
        for n, t in enumerate(taches):
            i = ident('tache', cle, n)
            if t[0] == 'score': T.append({'id': i, 'type': 'custom', 'icon': {'id': t[2], 'count': 1}, 'recipe_focus': {'id': t[2], 'count': 1}}); s.lang[f'task.{i}.title'] = t[1]; s.table.append(f'{i} {t[4]} {t[3]}')
            elif t[0] == 'objet': T.append({'id': i, 'type': 'item', 'item': {'id': t[1], 'count': 1}, **({'count': t[2]} if t[2] > 1 else {})})
            else: T.append({'id': i, 'type': 'checkmark'}); s.lang[f'task.{i}.title'] = 'J’ai compris'
        for t in T: t['disable_toast'] = True                                  # une notification par quête suffit
        R = [{'id': ident('don', cle, n), 'type': 'item', 'item': {'id': i, 'count': 1}, 'count': k} for n, (i, k) in enumerate(dons)] + ([{'id': ident('xp', cle), 'type': 'xp', 'xp': xp}] if xp else [])
        s.c['quests'].append({'id': q, 'x': float(x), 'y': float(y), 'icon': {'id': icone, 'count': 1}, **({'shape': forme} if forme else {}), **({'size': float(taille)} if taille else {}), **({'optional': True} if option else {}), **({'dependencies': [s.quetes[a] for a in avant]} if avant else {}), 'tasks': T, 'rewards': R})
        s.lang[f'quest.{q}.title'] = nom; s.lang[f'quest.{q}.quest_desc'] = texte.split('\n')
        if sous: s.lang[f'quest.{q}.quest_subtitle'] = sous

    def lien(s, cle, x, y, taille=1.): s.c['quest_links'].append({'id': ident('lien', s.c['id'], cle), 'linked_quest': cle, 'x': float(x), 'y': float(y), 'size': float(taille)})

    def fichiers(s):
        for c in s.chapitres:
            for l in c['quest_links']: l['linked_quest'] = s.quetes.get(l['linked_quest'], l['linked_quest'])
        d = {'version': 13, 'default_reward_team': False, 'default_consume_items': False, 'default_autoclaim_rewards': 'disabled', 'default_quest_shape': 'circle', 'default_quest_disable_jei': False, 'emergency_items_cooldown': 300, 'drop_loot_crates': False, 'disable_gui': False, 'grid_scale': .5,
             'pause_game': False, 'lock_message': '', 'progression_mode': 'linear', 'detection_delay': 20, 'show_lock_icons': True, 'drop_book_on_death': False, 'hide_excluded_quests': False, 'fallback_locale': 'fr_fr', 'verify_on_load': False}
        t = lambda o: '{\n' + '\n'.join(f'\t{json.dumps(k) if "." in k else k}: {snbt(v)}' for k, v in o.items()) + '\n}\n'
        out = {'data.snbt': t(d), 'chapter_groups.snbt': t({'chapter_groups': s.groupes}), **{f'chapters/{c["filename"]}.snbt': t(c) for c in s.chapitres}, **{f'lang/{l}.snbt': t(s.lang) for l in ('fr_fr', 'en_us')}}
        ids = [s.lang and q for q in s.quetes.values()]; assert len(set(ids)) == len(ids)
        return {'config/ftbquests/quests/' + k: v.encode() for k, v in out.items()}


def conseils():
    """Ce que le joueur simulé possède à la fin de chaque âge : ce sont les améliorations conseillées."""
    from . import equilibre as E
    R, _, _ = E.partie(rythme=.5, min_quete=5); return [(r['b'], r['niv']) for r in R]


def construire():
    from .pack import ETAL, QUAY, G
    a = Arbre(); S = lambda titre, icone, suivi, n: ('score', titre, icone, suivi, n); gx, gz = grotte.centre(); mx, mz = mine.centre(); vx, vz = vivant.centre(); px, pz, _ = mine.PHARE
    # --- découvrir ----------------------------------------------------------
    a.groupe('Découvrir')
    a.chapitre('premiers_pas', 'Premiers pas', M+'oak_sapling', 'Du premier coup de pioche à la première vente automatique.')
    a.quete('bienvenue', 0, 0, 'Bienvenue sur l’Archipel', M+'filled_map', 'En face de ton île, une tribu vient de s’installer. Elle a faim.\n\nCuisine pour elle : chaque commande remplie fait grandir la ville, de la &6Préhistoire&r au &6futur&r.\n\nCet arbre te montre tout, pas à pas.', [('lu',)], dons=[(M+'torch', 16)], forme='hexagon', taille=2, sous='Le but du jeu')
    a.quete('grotte', 3, 0, 'La grotte', M+'iron_pickaxe', 'Au &6sud&r de l’île, traverse le pont et entre dans la colline.\n\nCharbon, cuivre, fer et zinc en haut ; redstone, lapis, or et diamants tout en bas.\n\nLes filons &6repoussent&r quand tu t’en éloignes. Trois coffres sont cachés.', [S('Entre dans la grotte', M+'torch', f'V {gx} 47 {gz} 17', 1)], ['bienvenue'], [(M+'bread', 4)], sous='Tes premières ressources')
    a.quete('coffre', 3, -2, 'Le coffre du mineur', M+'barrel', 'Dans la grande salle, près du feu de camp, un mineur a laissé sa pioche en &6fer&r.', [('objet', M+'iron_pickaxe', 1)], ['grotte'], [(M+'ladder', 8)], option=True)
    a.quete('fond', 3, 2, 'La chambre du fond', M+'bone_block', 'À droite de la grande salle, un puits descend vers la chambre cachée.\n\nUn vieux squelette y garde un &6trésor&r.', [S('Descends dans la chambre', M+'ladder', f'V {gx} 38 {gz} 8', 1)], ['grotte'], [(C+'andesite_alloy', 8)], option=True)
    a.quete('engrais', 6, 2, 'Le fossile', M+'bone_meal', 'Les os de la chambre du fond &6repoussent&r avec les filons. Un bloc d’os donne 9 &6poudres d’os&r.\n\nClique sur tes cultures avec la poudre : elles poussent aussitôt. De quoi remplir tes premières commandes sans attendre.', [('objet', M+'bone_meal', 18)], ['fond'], [(M+'wheat_seeds', 8)], sous='Fais pousser d’un clic')
    a.quete('arbre_auto', 0, 2.5, 'L’arbre automatique', M+'oak_log', 'Au sud de la place, un arbre pousse et se coupe tout seul.\n\nPrends le bois dans son tonneau.', [('objet', M+'oak_log', 16)], ['bienvenue'], [(M+'bone_meal', 8)], option=True)
    a.quete('meule', 6, 0, 'La roue et la meule', C+'millstone', 'Ton kit contient une &6roue à eau&r, des &6arbres&r, des &6rouages&r et une &6meule&r.\n\nPose la roue dans un courant d’eau, relie-la à la meule avec des arbres, et jette ton blé dedans.\n\nMaintiens &9W&r sur un objet Create pour voir son tutoriel.', [('objet', C+'wheat_flour', 8)], ['grotte'], [(C+'shaft', 8), (C+'cogwheel', 4)], sous='Ta première machine')
    a.quete('premiere_vente', 9, 0, 'La première vente', M+'barrel', f'Le tonneau du &6quai&r, à l’est, avale chaque seconde tout ce qui se mange.\n\nPlus un plat est long à préparer, plus il rapporte de &6couronnes&r. La caisse est en bas à gauche, commune à tous.', [S('Remplis une commande de la ville', M+'bread', 'N #stage arc', 1)], ['meule'], [(C+'andesite_funnel', 2)], forme='hexagon', taille=1.5, sous='À l’est, au bout du chemin')
    a.quete('livre', 9, 2.5, 'Le livre de recettes', M+'book', 'Tu l’as reçu au début. Il dit comment faire &6chaque plat&r, ce qu’il rapporte et combien il en manque avant le prochain palier.\n\nPerdu ? Tape &9/trigger livre&r.\n\nChaque plat vendu pour la première fois : &6+1 %&r sur toutes tes ventes.', [S('Plats différents vendus', M+'book', 'N #livre arc', 5)], ['premiere_vente'], xp=30)
    a.quete('auto', 12, 0, 'Plus les mains dans le tonneau', C+'andesite_funnel', 'Pose un &6entonnoir&r face au tonneau du quai, et amène les plats par un &6tapis&r.\n\nÀ partir de là, ton usine vend pendant que tu construis la suite.', [('objet', C+'andesite_funnel', 1), ('objet', C+'belt_connector', 1)], ['premiere_vente'], [(C+'andesite_alloy', 8)], sous='Le début du tycoon')
    a.quete('combo', 15, 0, 'Le combo', M+'blaze_powder', 'Plus tu produis chaque minute, plus tes prix montent : jusqu’à &6×3&r.\n\nTa production et le combo sont à droite de l’écran. Si l’usine ralentit, il retombe.', [S('Atteins un combo de ×2', M+'blaze_powder', 'N #combo arc', 200)], ['auto'], xp=60, sous='Produire sans s’arrêter')
    a.quete('joueurs', 0, -2.5, 'Seul ou à plusieurs', M+'player_head', 'Quelqu’un arrive ou part ? La commande, les prix et la mine s’ajustent &6tout seuls&r, sans rien perdre de ta progression.\n\n&6Seul&r : un quart de plats en moins, chaque vente paie un tiers de plus.\n\n&6À plusieurs&r : tout est plus gros, et la caisse est commune.', [('lu',)], ['bienvenue'], option=True)
    a.chapitre('marches', 'Les marchés', M+'emerald', 'Qui vend quoi, et quand y aller.')
    a.quete('m_intro', 0, 0, 'Trois façons de dépenser', M+'gold_ingot', '&6Le marchand&r vend minerais, pièces et machines.\n&6Le grainetier&r échange ton blé contre des graines.\n&6La boutique&r vend des bonus permanents.\n\nLa mine et le phare prennent le reste de tes couronnes.', [('lu',)], forme='hexagon', taille=2)
    a.quete('m_marchand', 3, -3, 'Le marchand', C+'cogwheel', 'Son étal rayé est au bord du chemin du quai.\n\nIl vend les minerais et les pièces &6Create&r sans les fabriquer.\n\nClic : un lot. Maj + clic : une pile.', [S('Va voir l’étal', M+'red_wool', f'V {ETAL[0]} {G+1} {ETAL[1]} 7', 1)], ['m_intro'], dons=[(C+'shaft', 8)], sous='Près du quai')
    a.quete('m_achat', 6, -3, 'Premier achat', C+'andesite_alloy', 'Acheter évite de miner ou d’assembler : pratique quand il te manque deux pièces.\n\nFabriquer reste moins cher.', [S('Achète un lot au marchand', M+'gold_ingot', 'N #achats arc', 1)], ['m_marchand'], dons=[(C+'cogwheel', 4)])
    a.quete('m_rayons', 9, -3, 'Un catalogue qui grandit', C+'mechanical_press', 'Chaque âge ouvre de &6nouveaux objets&r : mélangeur à l’âge 3, presse à l’âge 4, déployeur à l’âge 5, bras mécanique à l’âge 6.\n\nLes prix montent aussi, mais moins vite que tes revenus.', [S('Lots achetés', M+'gold_ingot', 'N #achats arc', 25)], ['m_achat'], xp=60)
    a.quete('m_grain', 3, 0, 'Le grainetier', M+'wheat', 'À l’est de la boutique, ce villageois échange ton &6blé&r contre des graines, des pousses et des bêtes, sans limite.\n\nÀ chaque âge, il propose une &6nouvelle famille&r d’ingrédients.', [S('Fais un échange', M+'wheat', 'T traded_with_villager', 1)], ['m_intro'], dons=[(M+'bone_meal', 16)], sous='Tout ce qui se plante')
    a.quete('m_ferme', 6, 0, 'Une ferme par famille', M+'carrot', '\n'.join(f'&6Âge {i+1}&r : {x[0]}' for i, x in enumerate(K.SAISONS)) + '\n\nBâtis la ferme dès qu’une famille arrive : les commandes suivantes s’en servent.', [S('Échanges chez le grainetier', M+'wheat', 'T traded_with_villager', 20)], ['m_grain'], dons=[(M+'bone_meal', 32)])
    a.quete('m_boutique', 3, 3, 'La boutique', M+'emerald', 'Au nord de l’île : &6clic droit&r sur un comptoir pour acheter un bonus.\n\nIl sert à tous les joueurs, tout le temps.\n\n' + '\n'.join(f'&6{b[0]}&r : {b[1]}' for b in K.BOOSTS), [S('Achète Commerce', M+'gold_ingot', 'N #b2 arc', 1)], ['m_intro'], dons=[(C+'andesite_alloy', 8)], sous='Des bonus pour de bon')
    a.quete('m_ilot', 6, 3, 'Un nouvel îlot', M+'grass_block', 'Là où flottent les bouées, la boutique fait surgir quatre &6îlots&r.\n\nRien de ce que tu as construit n’est remplacé.', [S('Îlots', M+'grass_block', 'N #b1 arc', 1)], ['m_boutique'], dons=[(M+'bone_meal', 16)])
    a.quete('m_colis', 9, 3, 'Le colis mystère', M+'chest', 'Un lot surprise qui change avec l’âge, déposé dans le tonneau &6Colis de la ville&r.\n\nIl contient toujours des semences.', [('lu',)], ['m_boutique'], option=True)
    a.quete('m_quai2', 12, 3, 'Un second tonneau', M+'barrel', 'Au niveau 10 de &6Commerce&r, un second tonneau de vente s’ouvre.\n\nAu niveau 20, une vente sur dix paie &6triple&r.', [S('Commerce', M+'gold_ingot', 'N #b2 arc', 10)], ['m_boutique'], xp=100)
    a.quete('m_ville', 9, 0, 'Le quai de la ville', M+'oak_boat', 'Les tonneaux posés sur le quai d’&6en face&r paient &6+50 %&r.\n\nTapis, train ou bateau : à toi de trouver comment livrer là-bas.', [S('Va voir le quai de la ville', M+'oak_boat', 'V 79 64 0 7', 1)], ['m_grain'], xp=60, option=True)
    a.chapitre('ville', 'La ville vivante', M+'bell', 'Ses goûts, ses surprises et ce qu’elle te rend.')
    a.quete('v_intro', 0, 0, 'Elle grandit grâce à toi', M+'bell', 'La ville ne commande que de la &6nourriture&r, chaque fois plus élaborée.\n\nCinq commandes remplies = un &6nouvel âge&r, et un &6pouvoir&r pour toi.', [S('Passe à l’âge 2', M+'bell', 'N #agemax arc', 2)], dons=[(M+'bone_meal', 16)], forme='hexagon', taille=2)
    a.quete('v_gouts', 3, -3, 'Les goûts de la ville', M+'cake', 'Elle se lasse de ce que tu vends trop : jusqu’à &6×0,5&r. Ce qui lui manque monte jusqu’à &6×2&r.\n\nSon envie du moment est à droite de l’écran. Elle ne se lasse jamais de ce qu’elle commande.', [S('Plats différents vendus', M+'cake', 'N #livre arc', 15)], ['v_intro'], xp=60)
    a.quete('v_paliers', 6, -3, 'Les paliers', M+'gold_block', 'Vends beaucoup d’un même plat : son prix passe &6×2&r, puis &6×4&r, puis &6×8&r.\n\nLe livre de recettes dit combien il en manque.', [S('Plats différents vendus', M+'gold_block', 'N #livre arc', 30)], ['v_gouts'], xp=120)
    a.quete('v_express', 3, 0, 'La commande express', M+'clock', 'Toutes les dix minutes environ, une &cbarre rouge&r apparaît en haut : livre ce plat à temps et la prime tombe.\n\nGarde toujours un peu de stock des anciens plats !', [S('Commandes express livrées', M+'clock', 'N #xok arc', 1)], ['v_intro'], dons=[(C+'belt_connector', 2)])
    a.quete('v_express5', 6, 0, 'Toujours prêt', M+'clock', 'Un coffre de chaque plat près du quai suffit à ne plus jamais en rater une.', [S('Commandes express livrées', M+'clock', 'N #xok arc', 5)], ['v_express'], xp=120)
    a.quete('v_levain', 3, 3, 'Le levain', C+'wheat_flour', 'Cette pâte vivante, près de la place, mange de la &6farine&r.\n\nPlus elle est vieille, plus &6toutes&r tes ventes rapportent. Sans farine, elle s’endort.\n\nUn entonnoir peut la nourrir.', [S('Niveau du levain', C+'wheat_flour', 'N #levn arc', 1)], ['v_intro'], dons=[(C+'andesite_funnel', 2)])
    a.quete('v_levain5', 6, 3, 'Un levain bien nourri', C+'dough', 'Il lui faut deux heures éveillé pour arriver au niveau 5. Automatise sa farine et oublie-le.', [S('Niveau du levain', C+'dough', 'N #levn arc', 5)], ['v_levain'], xp=120)
    a.quete('v_ateliers', 9, 0, 'La ville t’imite', M+'smoker', 'À la fin de chaque âge, elle copie ton &6plat vedette&r et le cuisine seule : des couronnes chaque minute.\n\nLe bonus &6Ateliers&r de la boutique augmente ce revenu.', [S('Améliore les Ateliers', M+'emerald', 'N #b7 arc', 1)], ['v_express'], xp=80)
    a.quete('v_pouvoirs', 9, -3, 'Tes pouvoirs', M+'nether_star', '\n'.join(f'&6{n}. {p[0]}&r : {p[1]}' for n, p in enumerate(K.POUVOIRS, 1)), [S('Pouvoirs obtenus', M+'nether_star', 'N #agemax arc', 8)], ['v_paliers'], xp=300)
    # --- mine d'abord définie, les âges y renvoient --------------------------
    a.groupe('Le tycoon'); rang = len(a.chapitres)
    conseil = conseils(); age_mine = {i: next(n for n, (_, v) in enumerate(conseil, 1) if v[i]) for i in range(12)}
    a.groupe('Bâtir'); bat = a.g; tyc = a.groupes[1]['id']
    a.chapitre('mine', 'La mine et le phare', M+'iron_pickaxe', 'Tes couronnes creusent, ton minerai bâtit.')
    a.quete('mine', 0, 0, 'La mine', M+'yellow_carpet', 'Au bout du pont, à l’&6est&r : marche sur une &6dalle jaune&r pour acheter une foreuse.\n\nChaque silo se vide à la main ou par entonnoir. Réserve pleine, la foreuse attend.', [S('Va voir la mine', M+'yellow_carpet', f'V {mx} {G+1} {mz} 17', 1)], dons=[(M+'torch', 16)], forme='hexagon', taille=2)
    for i, (nom, brut, fin, *_r) in enumerate(K.FOREUSES):
        e, k = divmod(i, 3); x, y = 3 + 5 * e, 2 * k - 2
        if k == 0 and e: a.quete(f'etage{e}', x - 2, 0, f'L’étage {K.ETAGES[e-1][0]}', ['', M+'deepslate', M+'netherrack', M+'end_stone'][e], 'Creuser ouvre &6trois minerais&r et augmente toute la mine de &625 %&r.\n\nL’étage se paie en minerai :\n' + '\n'.join(f'• {K.FOREUSES[f][0]} : {n}' for f, n in K.ETAGES[e-1][2].items()) + f'\n\nDisponible dès l’âge {K.ETAGES[e-1][1]}.', [S('Creuse l’étage', M+'iron_pickaxe', 'N #etage arc.m', e + 1)], [f'foreuse{3*e-3+1}'], xp=100 * e, forme='gear', taille=1.5)
        a.quete(f'foreuse{i}', x, y, f'Foreuse : {nom.lower()}', fin, 'Tous les 5 niveaux, sa production fait &6×2&r.\n\nElle tourne même quand tu cuisines.', [S('Niveau de la foreuse', fin, f'N #n{i} arc.m', 1)], [f'etage{e}' if e else 'mine'], xp=20 + 20 * e)
        a.quete(f'foreuse{i}b', x + 1, y, f'{nom} : niveau 5', fin, 'Premier palier : production &6×2&r.', [S('Niveau de la foreuse', fin, f'N #n{i} arc.m', 5)], [f'foreuse{i}'], xp=40 + 40 * e, option=True)
    av = 'mine'
    for n, (nom, age, cout) in enumerate(K.FONDERIE, 1): a.quete(f'fonderie{n}', 3 + 4 * (n - 1), 5, nom, [M+'furnace', M+'water_bucket', M+'blast_furnace'][n-1], f'La fonderie multiplie tout le minerai : &6×{n+1}&r avec cette étape.\n\n' + '\n'.join(f'• {K.FOREUSES[f][0]} : {q}' for f, q in cout.items()) + f'\n\nDisponible dès l’âge {age}.', [S('Bâtis cette étape', M+'blast_furnace', 'N #fond arc.m', n)], [av], xp=60 * n); av = f'fonderie{n}'
    a.quete('phare', 0, 8, 'Le phare', M+'sea_lantern', f'À l’&6ouest&r, la ville bâtit un phare. Paie ses étages en couronnes et en minerai.\n\nChaque étage : &6+{K.PHARE_BONUS} %&r sur toutes tes ventes, pour toujours, même après une Renaissance.', [S('Va voir le chantier', M+'sea_lantern', f'V {px} {G+1} {pz} 11', 1)], ['mine'], forme='hexagon', taille=2); av = 'phare'
    for n, (age, prix, cout) in enumerate(K.PHARE, 1):
        a.quete(f'phare{n}', 2 + 1.25 * n + (n == len(K.PHARE)) * .5, 8 + (n % 2) * .75, f'Phare, étage {n}' if n < len(K.PHARE) else 'Le phare est allumé', M+'lantern' if n < len(K.PHARE) else M+'beacon', f'Dès l’âge {age}.\n\n• {format(prix, ",").replace(",", " ")} couronnes\n' + '\n'.join(f'• {K.FOREUSES[f][0]} : {q}' for f, q in cout.items()) + '\n\nÀ plusieurs, ces quantités suivent votre nombre.', [S('Étages bâtis', M+'lantern', 'N #phn arc', n)], [av], xp=25 * n, **({'forme': 'gear', 'taille': 2.} if n == len(K.PHARE) else {})); av = f'phare{n}'
    a.chapitre('manuel', 'Le manuel Create', C+'wrench', 'Chaque machine, dans l’ordre où elle te servira.')
    enfants = {}; [enfants.setdefault(t[1], []).append(t) for t in K.TECH]; ligne = [0]
    def poser(t, prof):
        y0 = None; avant = [f't_{t[1]}'] if t[1] else []; moi = len(a.c['quests'])
        y = ligne[0] * 1.5; a.quete(f't_{t[0]}', prof * 2, y, t[2], t[4], t[3] + '\n\nMaintiens &9W&r sur l’objet pour son tutoriel, &9R&r pour sa recette.', [('objet', t[4], 1)], avant, xp=min(200, t[5] // 4 + 5))
        for n, e in enumerate(enfants.get(t[0], [])):
            if n: ligne[0] += 1
            poser(e, prof + 1)
    for n, t in enumerate(enfants[None]):
        if n: ligne[0] += 1
        poser(t, 0)
    a.chapitre('renaissance', 'La Renaissance', M+'nether_star', 'Recommencer, en plus fort.')
    # --- un chapitre par âge : les commandes du quai, et les améliorations conseillées au même moment ---
    bases = a.chapitres[:]; a.g = tyc; n_age = []
    vu_tech = {}
    for r in K.MARCHE:
        for o in r[3]: vu_tech[o[0]] = o[3]
    from . import city
    for n in range(8):
        a.chapitre(f'age{n+1}', f'Âge {n+1} : {city.AGES[n]}', K.QUESTS[5*n+4][2], 'En haut, tes bonus. Au milieu, les commandes du quai. En bas, tes machines.'); n_age.append(a.c)
        for k in range(5):
            s = 5 * n + k; t, conte, icone, lignes = K.QUESTS[s]; av = [f'q{s-1}'] if s else []
            a.quete(f'q{s}', 3 * k, 0, t, icone, conte + '\n\nLivre au &6quai&r. Le compteur suit le tonneau en direct, et la quantité s’ajuste au nombre de joueurs.\n\nClique sur un plat pour voir sa recette.' + (f'\n\n&cAppétit&r : la ville en mange {K.APPETIT[s]} % par minute. Chaque quart atteint est acquis.' if s in K.APPETIT else '') + f'\n\nPrime de base : &6{format(K.REWARDS[s], ",").replace(",", " ")} couronnes&r.',
                    [S(nom, ids[0], f'Q {s} {j}', q) for j, (nom, ids, q) in enumerate(lignes, 1)], av, xp=10 * (n + 1) + (40 * (n + 1) if k == 4 else 0), forme='gear' if k == 4 else 'hexagon', taille=2.2 if k == 4 else 1.6, sous=f'Commande {n+1}.{k+1}')
        b0 = conseil[n-1][0] if n else [0] * 7; b1 = conseil[n][0]; L = [i for i in range(7) if b1[i] > b0[i]]
        for j, i in enumerate(L):
            nom, effet, ic, _ = K.BOOSTS[i]; pas = [f'&6Niveau {l}&r : {x}' for l, x in K.JALONS.get(i + 1, {}).items() if b0[i] < l <= b1[i]]
            a.quete(f'b{i}_{n}', 12 * j / max(1, len(L) - 1) if len(L) > 1 else 6, -2.5, f'{nom} {b1[i]}', ic, effet + ' par niveau.\n\n' * bool(i) + ('.\n\n' if not i else '') + ('\n'.join(pas) + '\n\n' if pas else '') + 'À la &6boutique&r, au nord de l’île. C’est le niveau conseillé avant de changer d’âge.', [S(f'Niveau de {nom}', ic, f'S #b{i+1} arc', b1[i])], [f'q{5*n + min(4, 5 * j // len(L))}'], xp=10 * (n + 1), option=True)
        bas = [f't_{t[0]}' for t in K.TECH if vu_tech.get(t[4], 99) == n + 1 and t[0] not in ('arbre', 'engrenage')] + [f'foreuse{i}' for i in range(12) if age_mine[i] == n + 1] + [f'etage{e}' for e, x in enumerate(K.ETAGES, 1) if x[1] == n + 1] + [f'fonderie{e}' for e, x in enumerate(K.FONDERIE, 1) if x[1] == n + 1] + [f'phare{e}' for e, x in enumerate(K.PHARE, 1) if x[0] == n + 1]
        for j, c in enumerate(bas): w = 7; a.lien(c, 2 * (j % w), 2.5 + 1.5 * (j // w))
    # Renaissance : après les âges, elle en dépend
    a.c = next(c for c in a.chapitres if c['filename'] == 'renaissance')
    a.quete('r_intro', 0, 0, 'Renaître', M+'nether_star', 'Une fois la ville achevée, le &6marchand&r propose de tout recommencer.\n\n&6Tu gardes&r : constructions, îlots, mine, phare, pouvoirs, livre et levain.\n&6Tu perds&r : couronnes et bonus de la boutique.\n\nUne autre ville naît, plus dense, plus tôt futuriste. Les chapitres des âges repartent à zéro avec elle.', [S('Renaissances', M+'nether_star', 'N #ren arc', 1)], xp=500, forme='hexagon', taille=2)
    for n, (nom, effet, ic, prix) in enumerate(K.ETOILES, 1): a.quete(f'e{n}', 3 + 2 * ((n - 1) % 3), -3 + 1.5 * ((n - 1) // 3), nom, ic, f'{effet}.\n\nS’achète en &6étoiles&r chez le marchand, pour toujours.', [S(f'Niveau de {nom}', ic, f'N #e{n} arc', 1)], ['r_intro'], xp=100, option=True)
    a.quete('r_musee', 3, 1.5, 'Le musée', M+'chiseled_quartz_block', f'Une île accueille un &6vestige&r de chaque ville passée, avec tes records.\n\nChaque vestige : &6+{K.VESTIGE} étoile&r à toutes les Renaissances suivantes.', [S('Va voir le musée', M+'chiseled_quartz_block', f'V {vx} {G+1} {vz} 11', 1)], ['r_intro'], xp=100); av = 'r_intro'
    from .cartes import VILLES
    for n, v in enumerate(VILLES, 1): a.quete(f'r{n}', 3 + 2 * (n - 1), 4, f'La ville {n}' if n < 6 else 'La dernière ville', v[3][0][1], 'Elle réclame ses propres plats, faits d’une ferme que seul le &6grainetier&r peut t’ouvrir.\n\nSes commandes ajoutent sa spécialité aux plats habituels.', [S('Renaissances', M+'nether_star', 'N #ren arc', n)] + [S('Termine sa dernière commande', M+'bell', f'R {n} 40', 1)], [av] if n > 1 else ['r_intro'], xp=300 * n, forme='gear', taille=1.5); av = f'r{n}'
    # ordre des chapitres : découvrir, âges, bâtir
    a.chapitres = bases[:3] + n_age + bases[3:]
    for i, c in enumerate(a.chapitres): c['order_index'] = i
    return a


def verifier(a):
    """Rien ne se superpose, tout est atteignable, chaque tâche suivie existe."""
    for c in a.chapitres:
        P = [(q['x'], q['y'], q.get('size') or 1, q['id']) for q in c['quests'] + c['quest_links']]
        for i, p in enumerate(P):
            for q in P[:i]: assert max(abs(p[0] - q[0]), abs(p[1] - q[1])) >= (p[2] + q[2]) / 2 - .01, ('quêtes superposées', c['filename'], p, q, a.lang.get(f'quest.{p[3]}.title'), a.lang.get(f'quest.{q[3]}.title'))
    assert sum(l.split()[2] == 'Q' for l in a.table) == sum(len(q[3]) for q in K.QUESTS)


def fichiers():
    a = construire(); verifier(a); return a.fichiers(), '\n'.join(a.table) + '\n'


if __name__ == '__main__':
    a = construire(); verifier(a); print(len(a.chapitres), 'chapitres,', len(a.quetes), 'quêtes,', len(a.table), 'tâches suivies en direct')
    for c in a.chapitres: print(c['filename'], len(c['quests']), len(c['quest_links']))
