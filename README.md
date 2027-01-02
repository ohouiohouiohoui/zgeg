# Archipel — modpack Create incrémental

Nouveautés : [patchnote](PATCHNOTE.md)

Tu apparais sur une île. En face, une tribu vient de s'installer. Automatise ta cuisine avec **Create** et **Farmer's Delight**,
nourris la ville de plats de plus en plus élaborés, gagne des couronnes, achète des boosts, et regarde-la traverser **8 âges** en **160 étapes** :
elle gagne du terrain sur la mer jusqu'à former un cercle complet autour de ton île.

| Vierge | Préhistoire | Bronze |
|---|---|---|
| ![](docs/age0.png) | ![](docs/age1.png) | ![](docs/age2.png) |
| **Antiquité** | **Moyen Âge** | **Renaissance** |
| ![](docs/age3.png) | ![](docs/age4.png) | ![](docs/age5.png) |
| **Industrie** | **Moderne** | **Futuriste** |
| ![](docs/age6.png) | ![](docs/age7.png) | ![](docs/age8.png) |

## Installer

1. Télécharge la [**dernière version**](https://github.com/ohouiohouiohoui/zgeg/raw/claude/clever-pasteur-ii1xex/dist/Archipel.mrpack) (ce lien ne change jamais).
2. Ouvre-le avec **Modrinth App** ou **Prism Launcher** (Ajouter une instance → Importer).
3. Crée un nouveau monde en laissant le type de monde **Par défaut** : c'est l'archipel. Attends quelques secondes que les îles se construisent.

Minecraft 1.21.1, NeoForge. Prévois 6 Go de RAM. Une partie commencée depuis la 1.4 continue en 1.9, sans toucher à tes constructions.

### Manette et écran partagé

- **Manette** : Xbox, PlayStation ou Switch, grâce à Controlify. Branche, joue. Dans le livre et le marché, la croix saute d'une case à l'autre.
- **Écran partagé** : ouvre le jeu deux fois sur le même PC, avec deux instances et deux comptes Minecraft. `F7` range chaque fenêtre (moitiés, quarts, ou un écran entier par joueur si deux écrans sont branchés), `Maj + F7` revient à l'écran entier. Le monde du joueur 1 s'ouvre tout seul en réseau local et le joueur 2 le rejoint tout seul.
- **Une manette chacun** : la première branchée va au joueur 1, la deuxième au joueur 2. S'il n'y en a qu'une, elle va au joueur 2. `F8` en change. Compte 8 Go de RAM libres pour deux jeux.
- `python3 -m generator.mrpack --complet` fabrique trois packs qui contiennent tous les mods : un pour jouer seul, deux déjà réglés pour l’écran partagé. Ils ne sont pas publiés ici : la licence d'Essential l'interdit.

## Jouer

- **Tout est cuisine** : la ville ne commande et n'achète que de la nourriture. On commence par des baies et du pain, on finit par un banquet assemblé sur 25 établis mécaniques.
- **Le quai** : le tonneau à l'est avale chaque seconde les aliments. Un entonnoir Create suffit à l'alimenter. Plus une recette est longue, mieux elle paie. Le reste n'est pas accepté : filtre tes tapis.
- **Quêtes** : la commande en cours est à droite de l'écran, l'ensemble dans les progrès (touche `L`). 5 quêtes par âge. La ville avance à chaque quart de commande livré : 4 étapes de chantier par quête, 20 par âge.
- **Nouveaux plats** : une fois Farmer's Delight et les gourmandises de Create automatisés, ils deviennent les ingrédients de 19 plats inédits (triple burger, maki, pizza, lasagnes, macaron, opéra, repas orbital, banquet stellaire…), presque tous en assemblage séquencé. Les recettes sont dans JEI.
- **Une fin exigeante** : à l'âge futuriste, la ville mange chaque minute 1 à 2 % de la commande en cours. Chaque quart atteint est acquis. Produis vite, ou stocke avant de livrer. Détails dans l'[audit](docs/audit.md).
- **Une famille d'ingrédients par âge** : du blé au chorus, chaque âge demande de nouvelles fermes. Le grainetier, à l'est de la boutique, en vend toutes les graines et les bêtes contre du blé.
- **Boutique** : clic droit sur un comptoir. Nouveaux îlots (reliés par un pont, sans jamais toucher à tes constructions), commerce, terres fertiles, contremaître de la mine, main-d'œuvre (machines Create plus rapides), négociation, ateliers de la ville, colis mystère.
- **Mine** : une carrière au bout du pont, à l'est. Marche sur une dalle jaune pour acheter ou améliorer une foreuse : 12 minerais, 4 étages, production doublée tous les 5 niveaux. La fonderie monte le minerai jusqu'à ×4 et livre des lingots. Une foreuse attend quand sa réserve est pleine. Le minerai ne se vend pas : il sert à bâtir, et à payer la fonderie, les étages et le phare. Une Renaissance garde la mine et ajoute +25 % de production.
- **Phare** : à l'ouest, le grand chantier de la ville. Douze étages payés en couronnes et en minerai, puis un rayon qui s'allonge sans fin. +5 % de ventes à chaque fois, pour toujours.
- **Marché** : clic droit sur le marchand, près du quai. Minerais, alliages, rouages, machines, logistique et fluides de Create, sans rien fabriquer. Clic : un lot ; Maj + clic : une pile. Le catalogue s'étoffe à chaque âge.
- **Récolte au clic droit** : une culture mûre se récolte et se replante d'un clic droit (mod RightClickHarvest).
- **Départ rapide** : un kit Create (roue à eau, arbres, rouages, meule, entonnoirs) et un arbre automatique qui pousse, se coupe et range son bois toutes les 20 secondes.
- **Paliers** : un plat vendu en grand nombre se vend ×2, ×4 puis ×8.
- **Livre de recettes** : chaque plat vendu pour la première fois rapporte +1 % sur toutes les ventes, pour toujours. Chaque joueur reçoit au départ un livre à double page : tous les plats en icônes à gauche, la recette du plat cliqué à droite, avec les ventes à jour. `/trigger livre` en redonne un.
- **Ventes par minute** : un compteur à droite de l'écran, avec ton record. La caisse, commune à tous les joueurs, est en bas à gauche.
- **Goûts de la ville** : elle se lasse de ce que tu vends trop (jusqu'à ×0,5) et paie cher ce qui lui manque (jusqu'à ×2). Son envie du moment est à droite de l'écran, les autres dans le livre de recettes. Elle ne se lasse jamais de ce qu'elle commande.
- **Levain** : une pâte vivante près de la place. Mets de la farine dans son tonneau, à la main ou par entonnoir : plus elle vieillit, plus toutes tes ventes rapportent (+2 % par niveau, 50 niveaux). Sans farine elle s'endort ; elle ne meurt jamais, même à la Renaissance.
- **La ville t'imite** : à la fin de chaque âge, elle copie ton plat vedette et le cuisine seule, pour toujours. Tu touches des couronnes chaque minute, et ce plat ne lui manquera plus : passe à plus dur.
- **Musée** : à la première Renaissance, une île surgit au nord du quai. Chaque Renaissance y dépose un vestige de la ville disparue avec tes records. Chaque vestige exposé donne +1 étoile aux Renaissances suivantes.
- **Combo** : plus l'usine produit chaque minute, plus les prix montent, jusqu'à ×3 au seuil affiché (×2 à mi-chemin). La production est comptée au prix de base, sans les bonus. Le combo retombe si l'usine ralentit.
- **Boosts à paliers** : 2e tonneau de vente et ventes triplées (Commerce 10 et 20), combo qui retombe moins vite (Main-d'œuvre 4), express plus fréquentes (Négociation 5), ateliers +50 % et colis gratuits (Ateliers 6 et 12).
- **Fin d'âge** : survol de la ville, feux d'artifice et bilan de l'âge. S'accroupir pour passer.
- **Renaissance** : après l'âge 8, le marchand propose de recommencer. La mer reprend la ville, une autre naît : Ville Néon, Canopée, Cristal, Orbitale, Solaire, puis Singularité, de plus en plus denses et futuristes de plus en plus tôt. Chacune commande 4 plats nouveaux, bâtis sur ceux d'avant, et réclame une ferme nouvelle. [Tous les crafts](docs/recettes-renaissance.md), [en images JEI](docs/crafts). Commandes et primes : +30 % à chaque fois ; la boutique coûte plus cher. Tu gardes machines, constructions, îlots, mine, pouvoirs, livre de recettes, levain et ateliers de la ville, et tu gagnes des étoiles pour 6 bonus définitifs. À plusieurs, tous les joueurs présents doivent être d'accord.
- **À plusieurs** : commandes, primes et prix des boosts valent ×1,6 à deux, ×2,2 à trois, ×2,7 à quatre, et s'ajustent tout seuls, même en pleine commande, quand un joueur arrive ou part. Un colis mystère sert tout le monde.
- **Commandes express** : toutes les 10 minutes, 8 minutes pour livrer un petit lot contre une prime.
- **Pouvoirs** : un par âge, permanent, de la course rapide jusqu'au vol. L'île du port change aussi de style à chaque âge.
- **Quai de la ville** : livrer là-bas (tapis, train, bateau…) paie +50 %.
- **Grotte** : au sud de l'île, des filons à miner à la main dès le début. Ils repoussent toutes les 5 à 10 minutes selon le nombre de joueurs. Au fond, un fossile repousse aussi : ses os donnent la poudre d'os qui fait pousser les cultures d'un clic.
- **Seul** : un quart de plats en moins par commande, chaque vente payée un tiers de plus, des foreuses 15 % plus rapides.
- **Sous-sol** : l'île de départ contient au moins trois fois les minerais nécessaires à toutes les quêtes et aux machines d'un joueur seul, blocs du Nether compris.
- **Limite** : un courant te ramène si tu dépasses le quai de la ville (84 blocs). La ville se regarde grandir depuis l'eau.
- **Fluidité** : Sodium, Lithium, FerriteCore, ModernFix, EntityCulling, ImmediatelyFast, BadOptimizations, Clumps et Dynamic FPS sont inclus.
- **Horizon** : une grande muraille ronde à 24 tours se dresse une quarantaine de blocs derrière la ville et ferme la carte. Pour la voir depuis l'île, règle la distance d'affichage sur 16 chunks ou plus.
- **Manuel de l'ingénieur** : 25 objectifs qui apprennent Create et rapportent des couronnes.
- **Après l'âge 8** : contrats infinis, +25 % à chaque fois.
- **Entre amis** : Essential est inclus pour inviter tes amis dans ton monde sans serveur. Ses cosmétiques payants le restent. Tu peux retirer ce mod sans rien casser.
- `/trigger ile` ramène sur l'île. Le jeu est coopératif : couronnes et boosts sont partagés.

Un monde créé avant la 1.4 n'est pas converti : crée un nouveau monde.

## Modifier

L'équilibrage (quêtes, boosts, butins) est dans `generator/content.py`, les plats, recettes et textures dans `generator/cuisine.py`, les bâtiments dans `generator/prefabs.py` (références et règles de dégradé : [`docs/references`](docs/references/README.md)), la géographie procédurale dans `generator/city.py`, la liste des mods dans `modpack.json`.

`python3 -m generator.audit` mesure la progression. La construction échoue si une quête est bloquante ou trop facile, ou si le sous-sol ne peut pas contenir les minerais requis.

```
python3 -m generator.mrpack            # régénère le mod et le .mrpack
python3 -m generator.mrpack --lock     # idem, en mettant à jour les mods depuis Modrinth
python3 -m generator.mrpack --ajout    # idem, en ajoutant seulement les mods nouveaux de modpack.json
python3 -m generator.build --images    # images des âges (nécessite Pillow)
```
