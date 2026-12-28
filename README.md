# Archipel — modpack Create incrémental

Tu apparais sur une île. En face, une tribu vient de s'installer. Automatise ta production avec **Create**,
livre la ville, gagne des couronnes, achète des boosts, et regarde-la traverser **8 âges**, de la Préhistoire au futur.

| Vierge | Préhistoire | Bronze |
|---|---|---|
| ![](docs/age0.png) | ![](docs/age1.png) | ![](docs/age2.png) |
| **Antiquité** | **Moyen Âge** | **Renaissance** |
| ![](docs/age3.png) | ![](docs/age4.png) | ![](docs/age5.png) |
| **Industrie** | **Moderne** | **Futuriste** |
| ![](docs/age6.png) | ![](docs/age7.png) | ![](docs/age8.png) |

## Installer

1. Télécharge [`dist/Archipel-1.0.0.mrpack`](dist/Archipel-1.0.0.mrpack).
2. Ouvre-le avec **Modrinth App** ou **Prism Launcher** (Ajouter une instance → Importer).
3. Crée un nouveau monde en laissant le type de monde **Par défaut** : c'est l'archipel. Attends quelques secondes que les îles se construisent.

Minecraft 1.21.1, NeoForge. Prévois 6 Go de RAM. Les mondes existants ne sont pas convertis.

## Jouer

- **Vendre** : le tonneau du quai (à l'est) avale chaque seconde les objets qui ont un prix. Un entonnoir Create suffit à l'alimenter. Les objets sans valeur restent dedans : filtre tes tapis.
- **Quêtes** : la commande en cours est à droite de l'écran, l'ensemble dans les progrès (touche `L`). 5 quêtes par âge ; chacune reconstruit un quartier, la 5ᵉ le centre et le monument.
- **Boutique** : clic droit sur un comptoir. Agrandir l'île, commerce, terres fertiles, mine automatique, main-d'œuvre, négociation, impôts, colis mystère.
- **Quai de la ville** : livrer là-bas (tapis, train, bateau…) paie +50 %.
- **Manuel de l'ingénieur** : 23 objectifs qui apprennent Create et rapportent des couronnes.
- **Après l'âge 8** : contrats infinis, +25 % à chaque fois.
- `/trigger ile` ramène sur l'île. Le jeu est coopératif : couronnes et boosts sont partagés.

Ne construis pas dans la ville : ses quartiers sont remplacés à chaque quête.

## Modifier

Tout l'équilibrage (quêtes, prix, boosts, butins) est dans `generator/content.py`, l'architecture dans `generator/city.py`, la liste des mods dans `modpack.json`.

```
python3 -m generator.mrpack            # régénère le mod et le .mrpack
python3 -m generator.mrpack --lock     # idem, en mettant à jour les mods depuis Modrinth
python3 -m generator.build --images    # images des âges (nécessite Pillow)
```
