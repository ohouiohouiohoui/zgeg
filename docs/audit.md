# Audit de la progression

Produit par `python3 -m generator.audit`. La construction du pack échoue si une quête est bloquante, si le travail ne croît pas d'un âge à l'autre ou si la fin redevient trop facile.

- **Machine·h** : temps total si chaque opération passait par une seule machine à 128 tr/min.
- **Goulot** : durée de la quête avec une seule machine pour chaque recette.
- **Champs** : cases × heures de pousse avec Terres fertiles au maximum. L'île et ses quatre îlots comptent environ 3 800 cases.
- Ces durées sont des estimations tirées des formules de Create, pas des parties chronométrées.

## Problèmes trouvés et corrigés

| Problème | Correction |
|---|---|
| **Quasi-blocage en 2.1** : le cacao des biscuits ne s'obtenait qu'au hasard des colis ou en agrandissant l'île | Cacao et pousses de jungle offerts à la fin de l'âge 1, et vendus par le grainetier |
| **Partie bloquée** si l'on perd ses dernières graines (tomate, oignon, chou, riz, champignon) | Un grainetier échange du blé contre toutes les semences et les bêtes ; chaque colis en contient un lot |
| **Six brûleurs en tout**, impossibles à fabriquer sans aller au Nether | Recette : brûleur vide + seau de lave + 2 poudres de glowstone |
| Lave non garantie pour les gâteaux de Blaze | Poches de lave au fond du sous-sol, charbon doublé |
| **Fin trop facile** : le dernier plat se bouclait en 1 h 15 avec une machine par recette | Commandes de l'âge 8 à deux plats, chaînes plus longues, appétit de la ville |
| Négociation à −40 % : elle annulait la difficulté finale | Plafonnée à −25 % |
| Ages 3 à 7 trop courts | Quantités relevées de 10 à 220 % |
| Huile de graines comptée quatre fois trop cher | Coût corrigé, donc prix des frites aussi |

## De nouvelles fermes à chaque âge

Avant, 11 cultures ou élevages arrivaient aux âges 2 et 3, puis presque plus rien. Désormais, chaque âge ouvre sa famille d'ingrédients. Le grainetier et les colis ne vendent une famille qu'à partir de son âge, et la construction échoue si un ingrédient est demandé avant d'être accessible.

| Âge | Ingrédient | Où le trouver |
|---|---|---|
| 1 | `carrot` | grainetier dès l’âge 1 : carrot |
| 1 | `beef` | grainetier dès l’âge 1 : cow_spawn_egg |
| 1 | `wheat` | départ |
| 1 | `water` | mer |
| 1 | `potato` | grainetier dès l’âge 1 : potato |
| 2 | `cocoa_beans` | grainetier dès l’âge 2 : cocoa_beans |
| 2 | `beetroot` | grainetier dès l’âge 2 : beetroot_seeds |
| 2 | `bowl` | grainetier dès l’âge 1 : oak_sapling |
| 2 | `egg` | grainetier dès l’âge 2 : chicken_spawn_egg |
| 2 | `pumpkin` | grainetier dès l’âge 2 : pumpkin_seeds |
| 2 | `sugar_cane` | grainetier dès l’âge 2 : sugar_cane |
| 3 | `rice` | grainetier dès l’âge 3 : rice |
| 3 | `tomato` | grainetier dès l’âge 3 : tomato_seeds |
| 3 | `cod` | grainetier dès l’âge 3 : cod_bucket |
| 4 | `cabbage` | grainetier dès l’âge 4 : cabbage_seeds |
| 4 | `porkchop` | grainetier dès l’âge 4 : pig_spawn_egg |
| 4 | `onion` | grainetier dès l’âge 4 : onion |
| 4 | `chicken` | grainetier dès l’âge 2 : chicken_spawn_egg |
| 4 | `mutton` | grainetier dès l’âge 4 : sheep_spawn_egg |
| 5 | `apple` | grainetier dès l’âge 1 : oak_sapling |
| 5 | `sweet_berries` | grainetier dès l’âge 5 : sweet_berries |
| 5 | `melon` | grainetier dès l’âge 5 : melon_seeds |
| 5 | `ham` | grainetier dès l’âge 4 : pig_spawn_egg |
| 6 | `wheat_seeds` | départ |
| 6 | `iron_ingot` | sous-sol |
| 6 | `brown_mushroom` | grainetier dès l’âge 6 : brown_mushroom |
| 6 | `cactus` | grainetier dès l’âge 6 : cactus |
| 7 | `bamboo` | grainetier dès l’âge 7 : bamboo |
| 7 | `dried_kelp` | grainetier dès l’âge 7 : kelp |
| 7 | `glow_berries` | grainetier dès l’âge 7 : glow_berries |
| 7 | `gold_ingot` | sous-sol |
| 8 | `glowstone_dust` | sous-sol |
| 8 | `nether_wart` | grainetier dès l’âge 8 : nether_wart |
| 8 | `red_mushroom` | grainetier dès l’âge 8 : red_mushroom |
| 8 | `chorus_fruit` | grainetier dès l’âge 8 : chorus_flower |

## Quêtes

| Quête | Gestes | Machine·h | Goulot (min) | Champs (case·h) | Appétit |
|---|---|---|---|---|---|
| 1.1 La cueillette | 0 | 0.00 | 0 | 0 |  |
| 1.2 Le premier feu | 1 | 0.00 | 0 | 0 |  |
| 1.3 Le premier pain | 3 | 0.03 | 1 | 2 |  |
| 1.4 Sous la cendre | 1 | 0.01 | 0 | 1 |  |
| 1.5 Le festin du clan | 4 | 0.06 | 2 | 3 |  |
| 2.1 Biscuits d’orge | 1 | 0.01 | 0 | 2 |  |
| 2.2 Le rouge des rois | 1 | 0.01 | 1 | 4 |  |
| 2.3 Le casse-croûte | 5 | 0.07 | 2 | 2 |  |
| 2.4 La fête des moissons | 2 | 0.03 | 1 | 1 |  |
| 2.5 Les offrandes | 8 | 0.14 | 2 | 9 |  |
| 3.1 Le riz d’Orient | 2 | 0.06 | 4 | 4 |  |
| 3.2 La sauce rouge | 1 | 0.12 | 7 | 6 |  |
| 3.3 Le plat du légionnaire | 7 | 0.18 | 6 | 11 |  |
| 3.4 Le port d’Ostie | 2 | 0.09 | 6 | 5 |  |
| 3.5 Le banquet du Forum | 12 | 0.47 | 6 | 20 |  |
| 4.1 L’auberge | 7 | 0.28 | 7 | 14 |  |
| 4.2 Les ravioles | 8 | 0.40 | 7 | 25 |  |
| 4.3 Le tournoi | 10 | 0.43 | 8 | 29 |  |
| 4.4 Le carême | 7 | 0.56 | 11 | 43 |  |
| 4.5 Le grand banquet | 16 | 0.61 | 11 | 43 |  |
| 5.1 Brioche et chocolat | 9 | 0.81 | 15 | 27 |  |
| 5.2 Les confiseurs | 8 | 0.76 | 19 | 23 |  |
| 5.3 Le salon de thé | 8 | 0.64 | 11 | 77 |  |
| 5.4 Le goûter | 12 | 1.13 | 24 | 30 |  |
| 5.5 Les noces ducales | 17 | 1.23 | 20 | 35 |  |
| 6.1 La friterie | 14 | 1.35 | 30 | 72 |  |
| 6.2 La conserverie | 11 | 1.28 | 30 | 57 |  |
| 6.3 La tourte de l’usine | 13 | 1.76 | 45 | 200 |  |
| 6.4 Le triple burger | 25 | 2.65 | 30 | 115 |  |
| 6.5 La pause de midi | 46 | 3.60 | 35 | 138 |  |
| 7.1 Le bar à makis | 17 | 3.30 | 102 | 93 |  |
| 7.2 La pizzeria | 16 | 3.43 | 37 | 151 |  |
| 7.3 Une soirée à l’opéra | 26 | 3.86 | 109 | 77 |  |
| 7.4 Trois étages de lasagnes | 26 | 5.56 | 75 | 224 |  |
| 7.5 Trois étoiles | 73 | 6.75 | 56 | 244 |  |
| 8.1 Les perles de saveur | 19 | 9.98 | 124 | 303 | 1 %/min |
| 8.2 Le steak de synthèse | 63 | 15.39 | 109 | 547 | 1 %/min |
| 8.3 Le cube nutritif | 77 | 19.10 | 110 | 754 | 1 %/min |
| 8.4 Le peuple des étoiles | 123 | 28.28 | 178 | 957 | 2 %/min |
| 8.5 Le banquet stellaire | 159 | 43.64 | 277 | 1498 | 2 %/min |

## Marché, paliers et express (1.5)

- Le prix du marché part du coût réel des recettes (fer 10, cuivre 5, zinc 8, or 25…), multiplié par 1,5 pour les minerais, 2 pour les pièces et 2,5 pour les machines, puis par 1,4 à chaque âge. Un lot coûte au plus 16 % de ce que rapporte l'âge où il apparaît, et cette part baisse ensuite.
- Rien de ce qui se vend au marché ne se revend au quai. La carotte dorée passe de 40 à 24 couronnes pour qu'on ne puisse pas s'enrichir en achetant de l'or.
- Premier palier d'un plat : sa plus grosse commande, et au moins 1 500 couronnes de ventes. Les suivants : 8 et 64 fois plus.
- Prime express : 10 % de la récompense de la quête d'origine, plus deux fois la valeur du lot.
- Les couronnes n'avancent jamais une quête à elles seules : il faut toujours produire les plats. La construction échoue si l'une de ces règles n'est plus respectée.

## Rythme, joueurs et Renaissance (1.6)

- **Combo** : seuil de 40 à 10 000 couronnes par minute selon l'âge, soit les ventes de commandes d'un âge étalées sur 18 à 113 minutes. ×3 demande 10 minutes de production continue.
- **Joueurs** : la taille des commandes est fixée quand la commande arrive. Une arrivée ou un départ compte à la suivante.
- **Renaissance** : 10 étoiles, plus 2 par contrat infini rempli (20 au plus). Les six bonus coûtent 224 étoiles au total. Commandes et primes : +50 % à chaque fois.
- **Limite technique** : tous les bonus empilés, une pile de 64 banquets triplée reste sous 2^31 (vérifié à la construction).
- **Essayé en jeu** : 40 quêtes de suite, deux Renaissances (dont une coupée par un arrêt du serveur), trois joueurs connectés. 2 500 blocs contrôlés après effacement et 2 500 dans la seconde ville, sans écart. Le rythme réel reste à juger en jouant.

## Manettes et écran partagé (1.7)

- **Essayé en jeu** : deux clients sur le même écran avec deux manettes simulées par SDL. Chacune ne commande que son joueur, même quand sa fenêtre n'a pas le clavier. Un seul écran partagé, puis un écran par joueur. Livre, marché, `F7`, `F8`, une seule manette, monde fermé puis rouvert.
- **Pas essayé** : de vraies manettes, Windows, et la vérification des deux comptes Minecraft.

## La ville vivante (1.8)

- **Goûts** : vendre pour un seuil de combo, au prix de base, retire 0,1 à l'envie d'un plat. Elle remonte de 0,02 par minute, entre ×0,5 et ×2. Un plat vendu à ce rythme tombe à ×0,5 en 6 minutes ; réparti sur cinq plats, rien ne baisse. Un plat commandé ne descend jamais sous ×1 : la lassitude ne ralentit aucune quête.
- **Levain** : le niveau n arrive à 5 × n² minutes nourries. +6 % après 1 h, +20 % après 10 h, +42 % après 40 h, +100 % au plus. Il mange 1 farine par minute, 1 de plus tous les 5 niveaux.
- **La ville t'imite** : un atelier rapporte la moitié de la cadence du plat vedette, au prix de base, multipliée par le commerce, le combo, le levain et le musée, sans le palier. Après une Renaissance, l'atelier d'un âge rouvre quand la ville revient à cet âge : le début ne devient pas gratuit.
- **Musée** : +5 % par Renaissance, 16 fois au plus. Les huit premières posent un vestige, les huit suivantes dorent son socle.
- **Limite technique** : une vente est plafonnée à deux milliards. Vérifié en jeu avec tous les bonus empilés.
- **Essayé en jeu** : 40 quêtes de suite, une Renaissance complète, une partie 1.7.1 reprise avec des constructions à la place du levain et du musée (rien n'est remplacé), chaque système mesuré vente par vente. Le rythme réel, sur plusieurs heures de jeu, reste à juger en jouant.

## 1.9 : la mine

- **Simulation** (`generator/mine.py`) : 20 % des gains de chaque âge vont à la mine. Production totale : 19 minerais par minute à l'âge 1, 176 à l'âge 3, 1 253 à l'âge 5, 12 255 à l'âge 8. La foreuse la plus avancée finit au niveau 31 sur 40.
- **Étages et fonderie** : de 20 à 67 minutes de production chacun. La construction échoue hors de 3 à 90 minutes. Calcul fait avec les seules foreuses du début d'âge : la partie simulée ci-dessous donne des attentes bien plus courtes.
- **Marché** : aucun minerai de la mine ne se revend, et la mine n'ouvre un minerai qu'à un âge près de sa mise en vente.
- **Essayé en jeu** : achats, refus, paliers, quatre étages, fonderie, silo vidé par entonnoir, Renaissance, partie 1.8.1 reprise avec des blocs du joueur sur l'emplacement.
- **Pas essayé** : le rythme réel sur une longue partie. Les durées sont calculées.

## Audit d'équilibrage de la 1.9.0

`python3 -m generator.equilibre` joue une partie entière, minute par minute : ventes, paliers, combo, levain, impôts, ateliers, boutique et mine. Hypothèses : un joueur seul, qui ne vend que les commandes de la ville, met 20 % de ses gains dans la mine et achète toujours le boost le moins cher. Le temps de construction n'est pas compté : les durées sont des planchers. Rien n'a été chronométré en jeu.

| Rythme de vente (part du seuil de combo) | Durée | Combo actif aux âges 4 à 8 | Couronnes sans emploi à la fin |
|---|---|---|---|
| Plein | 5,5 h | 97 à 100 % du temps | 17,7 M |
| Moitié | 10,6 h | 95 à 100 % | 19,5 M |
| Quart | 20,8 h | 97 à 100 % | 22,5 M |

1. **Mine trop généreuse.** Au rythme plein, elle sort 282 fois le fer utile (recettes et machines), 69 fois l'or, 23 fois la glowstone, 48 fois le diamant. Le dosage est bon jusqu'à l'âge 3 (1,6 fois tout le fer de la partie), puis s'emballe. Dès l'âge 4, étages et fonderie s'ouvrent une minute après le début de l'âge. Les minerais du marché ne servent plus à rien.
2. **Combo acquis d'office.** Le seuil est comparé aux ventes après bonus. Avec ×12 de bonus à l'âge 4, un quart du rythme prévu suffit.
3. **Fin sans dépense.** La boutique est achetée en entier à l'âge 7 ou 8 ; il reste 17 à 22 M de couronnes.
4. **Impôts trop forts aux âges 2 à 4** pour un joueur lent : au quart du rythme, ils dépassent les ventes (2,5 fois à l'âge 2).
5. **Renaissance** : la mine conservée produit tout dès la première minute ; étages et fonderie sont déjà ouverts. À la première, la boutique est finie à l'âge 6 et il reste 80 M.

Tient bien : la durée des âges monte sans mur (32 à 44 min, puis 87 à l'âge 8), chaque âge rapporte plus que le précédent, le marché ne permet aucune revente.

Réglages essayés dans le simulateur, pas dans le jeu : combo mesuré avant bonus et impôts à 2 au lieu de 5 ramènent les impôts de 2,5 à 0,85 fois les ventes au quart du rythme, presque sans changer la durée (21,1 h au lieu de 20,8). Mine à +60 % par niveau, production divisée par 2, étages et fonderie 3 fois plus chers : fer à 29 fois le besoin au lieu de 282, et de 26 à 43 minutes d'attente par étage ou fonderie à partir de l'âge 2. C'est encore large : il faut aussi un débouché pour le minerai.

## Après correction (1.9.1)

`python3 -m generator.equilibre serie` joue en parallèle 400 parties de profils tirés au sort : 1 à 5 joueurs, rythme de 0,25 à 2 fois le seuil, 5 à 40 % des gains dans la mine, 0 à 20 minutes de chantier par quête, cinq façons de dépenser, vente de surplus, contrats infinis. Le joueur bâtit avec son minerai avant de le donner à la ville. Dernier tour, sur 2 000 parties d'un tirage jamais utilisé pour régler :

| Critère | Résultat |
|---|---|
| Durée (5 % / médiane / 95 %) | 3,6 / 12,5 / 27,2 h |
| Attente médiane d'un étage ou de la fonderie | 44 à 66 min |
| Fer restant à la fin, contre le fer utile | ×23 (×282 en 1.9.0, au rythme plein) |
| Impôts plus forts que les ventes à un âge | 3 % des parties, toutes avec les impôts achetés en premier |
| Caisse finale au-dessus de deux chantiers du phare | 5 % des parties, surtout les plus rapides |
| Écart entre les cinq façons de dépenser | 11,6 à 14,5 h |

La construction échoue si ces critères ne tiennent plus (`mine.verifier`). Limites : l'âge 8 rapporte environ 9 fois l'âge 7, et le temps réel de construction reste à mesurer en jouant.

## Renaissances (1.10.0)

600 profils tirés au sort, joués en parallèle. Chacun enchaîne sept parties : la première, puis les six villes, avec leurs recettes et la mine conservée. Soit 4 200 parties.

| Critère | Avant réglage | Après |
|---|---|---|
| Durée médiane, partie 1 / 2 / 4 / 7 | 13,5 / 19,9 / 27,6 / 36 h | 13,5 / 18,8 / 23,4 / 28,5 h |
| Âge où la boutique est vidée, partie 5 | 2 à 4 | 5 à 7 (1 % à l'âge 4) |
| Plus de la moitié des gains du dernier âge dort en caisse, parties 2 à 7 | 31 % des parties | 7 % |
| Impôts plus forts que les ventes à un âge, partie 1 | 2,7 % | 2,7 % |
| Impôts plus forts que les ventes, parties 2 à 7 | 3 parties | 0 |
| Écart entre les cinq façons de dépenser, partie 7 | 34 à 37,6 h | 26,8 à 30 h |

Réglages : quantités et primes +30 % par Renaissance (50), prix de la boutique × (1 + 3 × Renaissances), rayon du phare × 1,6 (2), quatre sucres de cristal par éclat d'améthyste (2).

- **Difficulté** : à chaque étape concernée, la commande demande plus de gestes que dans la première ville. Plat le plus long de chaque ville : 84, 100, 103, 169, 200, 395 gestes (banquet stellaire : 159). Vérifié à la construction (`audit.cartes_`).
- **Limites** : le fer s'accumule loin au-delà du besoin après plusieurs Renaissances, ce qui est voulu puisque la mine reste. L'âge 8 prend près d'un tiers de la durée d'une partie. Le temps de construction des nouvelles chaînes n'est pas simulé : les durées sont des planchers.
- **Essayé en jeu** : 36 recettes chargées, 138 étapes de commande contrôlées dans les six villes, 40 quêtes de suite, six villes comparées bloc à bloc sans écart, île et mine comparées avant et après une Renaissance (3 blocs sur 104 519), partie 1.9.1 reprise dans sa deuxième ville, fermes récoltées par des machines. Seule la meule a été essayée parmi les nouvelles recettes ; les chaînes complètes n'ont pas été fabriquées de bout en bout, ni la foreuse mobile sur l'améthyste. Les champignons poussent lentement : prévoir plusieurs plateaux de nylium.

## Doublons entre systèmes (1.10.0)

Chaque système est lu dans le code, puis retiré seul du simulateur : 48 profils, 5 parties de suite. « Perte » : part des revenus de toute la partie qui disparaît sans lui (valeur médiane). Les pertes ne s'additionnent pas, car les bonus se multiplient.

| Système | Effet | Ce qui le fait monter | Perte, partie 1 / 3 / 5 |
|---|---|---|---|
| Commerce | ventes +20 % par niveau | couronnes | 77 / 78 / 77 % |
| Combo | ventes jusqu'à ×3 | cadence de l'usine | 56 / 61 / 60 % |
| Phare | ventes +5 % par étage | couronnes et minerai | 37 / 51 / 53 % |
| Renommée | ventes +25 % par niveau | étoiles | 0 / 45 / 52 % |
| Levain | ventes +2 % par niveau | farine et temps | 19 / 33 / 41 % |
| Livre de recettes | ventes +1 % par plat | variété | 9 / 10 / 11 % |
| Paliers | un plat ×2, ×4, ×8 | quantité d'un plat | 8 / 15 / 14 % |
| Musée | ventes +5 % par vestige | Renaissance | 0 / 9 / 17 % |
| Ateliers de la ville | couronnes par minute | fin d'âge | 3 / 14 / 22 % |
| Impôts | couronnes par minute | couronnes | 1 / 0 / 0 % |

**Doublons**

1. **Main-d'œuvre** (vitesse et célérité) et **pouvoirs des âges 1 et 5** (course +20 %, minage ×2) : même effet, l'un payant, l'autre offert.
2. **Vieux routier** et **Trésor enterré** : deux aides au redémarrage. À la première Renaissance, le Trésor niveau 4 (20 étoiles, 250 000 couronnes) paie les 10 niveaux de Commerce de Vieux routier (40 étoiles, 145 280 couronnes).
3. **Musée** et **phare** : +5 % de ventes chacun, définitifs, sur une île à part.
4. **Impôts** et **ateliers** : deux revenus par minute. Les impôts sont presque invisibles sur une partie entière ; un joueur lent en tire tout de même jusqu'à un quart de ses revenus à l'âge 5.
5. **Négociation** et **Réputation** : toutes deux baissent les commandes. Au maximum, −55 % ensemble.

**Se ressemblent sans se gêner** : paliers (spécialiser) contre goûts et livre (varier) ; quêtes, express et contrats (trois durées) ; contremaître, étages, fonderie et filon (tous montent la mine, mais se paient autrement) ; Grand combo (relève le plafond du combo). Habitants et record sont de simples affichages.

**Constat de fond** : retirer un bonus de ventes ne change la durée d'une partie que de 0 à 2 %. Seule Négociation la raccourcit nettement (sans elle : +12 à +21 %). Les couronnes servent surtout à gagner plus de couronnes ; le phare en absorbe à lui seul 44 à 53 %. Limite : le simulateur fixe la cadence de cuisine, il ne compte donc pas le temps gagné en achetant des machines au marché.

## Après correction des doublons (1.11.0)

- **Main-d'œuvre** : +10 % de tours par niveau aux machines Create (`generator/mod/Cadence.java`), au lieu de la vitesse déjà offerte par les pouvoirs. Un tapis ne regarde une presse, un bec ou un déployeur qu'à un tour précis de leur cycle : ce tour n'est jamais sauté.
- **Impôts → Ateliers**, **Vieux routier → Chef étoilé**, **musée → étoiles**, **Réputation → appétit de l'âge 8**. Chaque effet n'existe plus qu'à un endroit.
- **Mesuré en jeu**, 40 secondes sur tapis, sans puis avec Main-d'œuvre 8, machines à 64 tr/min : ramen néon (quatre déployeurs) 38 puis 50 plats ; galette crue (déployeur, bec, presse) 17 puis 28. À 256 tr/min aussi, aucun plat n'est sorti sans avoir reçu toutes ses étapes.

600 profils, 7 parties chacun, simulateur complété par l'appétit de l'âge 8 et la vitesse des machines (la moitié du bonus compte, le reste dépend des fermes et des tapis) :

| Critère | 1.10.0 | 1.11.0 |
|---|---|---|
| Durée médiane, partie 1 / 2 / 4 / 7 | 13,5 / 18,8 / 23,4 / 28,5 h | 12,8 / 17,4 / 21,8 / 28,4 h |
| Plus de la moitié des gains du dernier âge dort en caisse, parties 2 à 7 | 7 % | 6,5 % |
| Boutique vidée avant l'âge 5 | 1 % des parties 5 | jamais |
| Part des ateliers dans les revenus, partie 1 / 7 | 3 / 23 % | 2 / 23 % |
| Écart entre les façons de dépenser, partie 7 | 26,8 à 30 h | 25,4 à 32,1 h |

- **Limites** : à la septième partie, les ateliers dépassent les ventes à un âge chez 7 % des joueurs. Miser d'abord sur les ateliers est le choix le plus lent. Le phare demande 30 % de minerai en moins : sans cela, les joueurs qui accélèrent leurs machines manquaient de minerai et leurs couronnes dormaient.

**Fermeture.** Quitter pendant que la ville se construit pouvait bloquer Minecraft sur la sauvegarde : il redemande sans fin un tronçon encore en génération. `generator/mod/Fermeture.java` les laisse finir d'abord. Mondes neufs fermés après 8, 9, 10 et 11 secondes, puis en plein chantier : 5 fermetures sur 5 en 4 secondes.

## Bugs (1.11.0)

Lecture du code Java et des fonctions, puis essais sur un vrai serveur. Les quatre bugs sont corrigés dans la 1.11.1.

| Gravité | Bug | Preuve | Correction prévue |
|---|---|---|---|
| Grave | Un joueur qui quitte pendant la création de l'île, ou qui arrive puis repart pendant une Renaissance, revient bloqué en spectateur : `joueur/debarquer` n'est appelé que pour les présents, à la fin | Reproduit : retour en mode 3, étiquette `arc.attente` gardée | L'appeler chaque seconde pour tout joueur `arc.attente` |
| Moyen | Couper le jeu pendant que la mer reprend la ville laisse des tronçons chargés pour toujours : `Renaissance.arret` oublie la liste sans les libérer | Un essai : 285 tronçons forcés après reprise, 51 sans coupure | Libérer avant l'arrêt, puis nettoyer à la fin de l'effacement |
| Moyen | La prime annoncée en fin de quête est celle du solo sans Renaissance | Quête 1 à trois joueurs : 100 affichées, 220 reçues. Quête 11 après trois Renaissances : 730 affichées, 1 387 reçues | Afficher `#gain` |
| Faible | La prime des contrats dépasse la limite des scores et devient négative | Calcul : après 1 428 contrats en solo, 458 à cinq joueurs, sans Renaissance | Plafonner le multiplicateur |

**Vérifié sans défaut** : ventes au maximum de tous les bonus (1,87 milliard pour une pile du plat le plus cher, sous la limite) ; 58 fonctions à variables, toutes valides ; aucune fonction appelée n'est absente ; prix de la boutique ; chantier coupé puis repris ; mélangeur et presse sur bassin avec Main-d'œuvre 8, sans perte ni copie ; meule accélérée. Les lignes « Display entityNot a string » du journal viennent de Minecraft, pour tout texte affiché sans alignement.

**Pas vérifié** : Windows, manettes réelles, plusieurs vrais joueurs en même temps, scie, établi mécanique et roues de broyage accélérés.

**Après correction (1.11.1)**, sur un vrai serveur : le joueur parti pendant la création revient en survie sur l'île ; 48 tronçons forcés après une Renaissance coupée (40 pour l'île et le quai, 8 pour l'îlot acheté), et 25 tronçons ajoutés à la main sont rendus au rechargement ; quête 1 à trois joueurs : 220 affichées et reçues ; prime positive jusqu'à un million de contrats. Le multiplicateur des contrats est plafonné à ×900.

## Équilibrage solo (1.12.0)

Seul, un joueur portait 100 % de la commande de base ; à trois, chacun en porte 220 / 3 = 73 %. Dans le simulateur, à rythme égal par joueur, la partie seul durait 37 % de plus (19,6 h contre 14,0 h au quart du seuil).

Correction : seul, la ville demande 75 % des plats (`content.SOLO`), chaque vente est payée 100 / 75, le seuil du combo baisse d'autant et les foreuses produisent 15 % de plus (`content.SOLO_MINE`) : sans cela 10 % des parties solo finissaient avec trop de couronnes sans emploi ; à un tiers de plus, l'or débordait. Revenus et primes par quête restent donc ceux déjà audités, et les prix fixes (marché, mine, phare) gardent leur poids.

| Rythme par joueur | Seul avant | Seul après | À trois |
|---|---|---|---|
| Quart du seuil | 19,6 h | 14,7 h | 14,0 h |
| Moitié du seuil | 9,6 h | 7,2 h | 7,0 h |
| Seuil | 4,8 h | 3,7 h | 3,6 h |
| Seuil, 10 min de chantier par quête | 11,7 h | 10,5 h | 10,4 h |

Ces durées viennent du simulateur, pas de parties jouées. Limite connue : une seule personne bâtit toutes les machines, ce que le simulateur ne compte que par un temps fixe par quête.
