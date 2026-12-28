# Dossier de référence : architecture de la ville

Ce dossier relie des constructions d'Hermitcraft à ce que fait le générateur (`generator/prefabs.py`).
On en reprend des **principes** (volumes, palettes, relief), jamais un plan. Les captures appartiennent à leurs
auteurs : elles sont en lien, pas copiées ici. La colonne « ce qu'on voit » est notre lecture des captures du wiki ;
les blocs cités sont donc **nos** équivalents, pas la liste exacte utilisée par les constructeurs.

## Constructions étudiées

| Référence | Ce qu'on voit | Ce qu'on en tire |
|---|---|---|
| [Gothic Base, GeminiTay, saison 11](https://hermitcraft.fandom.com/wiki/GeminiTay%27s_Gothic_Base) | Faisceaux de piliers sombres, murs qui s'éclaircissent, forêt de pinacles, toits rouge sombre, rosace | `church` : contreforts à pinacles, rosace, dégradé ardoise → pierre claire |
| [Château, BdoubleO100, saison 7](https://hermitcraft.fandom.com/wiki/BdoubleO100%27s_Season_7_Castle) | Pierre grise, toits turquoise tachés d'orange, tours jumelles reliées | Toits de cuivre à oxydation irrégulière |
| [The King's Crastle, BdoubleO100, saison 9](https://hermitcraft.fandom.com/wiki/The_King%27s_Crastle) | Muraille irrégulière éclairée au pied, toits à bandes rouges, socle rocheux | `watchtower` : base évasée, mâchicoulis |
| [Palais, SmallishBeans, saison 11](https://hermitcraft.fandom.com/wiki/SmallishBeans%27_Season_11_Mega_Base) | Campaniles élancés, chaînes d'angle jaunes, toits roses très raides | `palazzo` : chaînes d'angle, corniches, campanile |
| [ScarCity, GoodTimesWithScar, saison 5](https://hermitcraft.fandom.com/wiki/ScarCity) | Ailettes sombres plus hautes que le toit, dalles d'étage saillantes, rez en bois, plantes grimpantes, tours jumelles et passerelle | `scar`, `twins` |
| [The City, Keralis, saison 7](https://hermitcraft.fandom.com/wiki/Keralis%27_Season_7_City) | Immeubles tous différents, port, grues, mobilier de rue | Variété des silhouettes, toitures techniques |
| [The Mega City, MumboJumbo, saison 11](https://hermitcraft.fandom.com/wiki/The_Mega_City) | Modules colorés empilés dans une ossature grise, cheminées blanches qui grisent au sommet | `modules`, cheminées dégradées |
| [Ville d'impulseSV et BdoubleO100, saison 10](https://hermitcraft.fandom.com/wiki/File:Impulse_and_bdubs_hermitcraft_10_city_base.png) | Gratte-ciel sombres à lignes lumineuses, panneaux géants, toits encombrés | `neon` |
| [Cyber Punk City, FalseSymmetry, saison 7](https://hermitcraft.fandom.com/wiki/FalseSymmetry%27s_Season_7_Cyber_Punk_City) | Fûts gris sombre coiffés de corolles cyan | `corolle` |
| [Solarpunk Base, PearlescentMoon, saison 10](https://hermitcraft.fandom.com/wiki/Solarpunk_Base) | Tour ronde du brun au blanc, dôme de verre, végétation partout | `corolle`, `biodome`, terrasses plantées |

## Règles de dégradé

D'après le [guide de WesterosCraft](https://westeroscraft.com/docs/building/fundamentals/gradients) :

1. **Ordonner la palette par luminosité**, puis par teinte, puis par texture.
2. **Pas d'éclaboussures** : ne jamais sauter un cran. Deux voisins sont au plus à un ou deux crans.
3. **Pas de « variole »** : une palette trop courte mélangée au hasard donne un mur sale et plat.
4. **Pas de sandwich** : pas de couches horizontales ; les transitions ondulent et suivent le relief.
5. **La lumière va où l'on veut le regard** : autour des fenêtres et vers le haut.

`degrade()` applique ces règles : la position dans la palette dépend de la hauteur, d'un bruit continu et du relief
(angles et pied plus sombres, abords des fenêtres plus clairs), puis d'un léger tramage entre deux crans voisins.

## Relief

- Jamais plus de quatre blocs de mur nu : pilastre, bandeau, volet ou fenêtre.
- Trois plans au minimum : vitrage en retrait, mur, ossature en saillie.
- Un socle plus lourd, un couronnement plus fin, un toit qui déborde.
- Au moins un élément qui casse la boîte : tourelle, aile, lucarne, cheminée, auvent.
