# Audit de la progression

Produit par `python3 -m generator.audit`. La construction du pack échoue si une quête est bloquante, si le travail ne croît pas d'un âge à l'autre ou si la fin redevient trop facile.

- **Machine·h** : temps total si chaque opération passait par une seule machine à 128 tr/min.
- **Goulot** : durée de la quête avec une seule machine pour chaque recette.
- **Champs** : cases × heures de pousse avec Terres fertiles au maximum. L'île agrandie compte environ 3 800 cases.
- Ces durées sont des estimations tirées des formules de Create, pas des parties chronométrées.

## Problèmes trouvés et corrigés

| Problème | Correction |
|---|---|
| **Quasi-blocage en 2.1** : le cacao des biscuits ne s'obtenait qu'au hasard des colis ou en agrandissant l'île | Cacao et pousses de jungle offerts à la fin de l'âge 1 |
| **Partie bloquée** si l'on perd ses dernières graines (tomate, oignon, chou, riz, champignon) | Semences et œufs de secours dans les colis mystère |
| **Six brûleurs en tout**, impossibles à fabriquer sans aller au Nether | Recette : brûleur vide + seau de lave + 2 poudres de glowstone |
| Lave non garantie pour les gâteaux de Blaze | Poches de lave au fond du sous-sol, charbon doublé |
| **Fin trop facile** : le dernier plat se bouclait en 1 h 15 avec une machine par recette | Commandes de l'âge 8 à deux plats, chaînes plus longues, appétit de la ville |
| Négociation à −40 % : elle annulait la difficulté finale | Plafonnée à −25 % |
| Ages 3 à 7 trop courts | Quantités relevées de 10 à 220 % |
| Huile de graines comptée quatre fois trop cher | Coût corrigé, donc prix des frites aussi |

## Quêtes

| Quête | Gestes | Machine·h avant | Machine·h | Goulot (min) | Champs (case·h) | Appétit |
|---|---|---|---|---|---|---|
| 1.1 La cueillette | 0 | 0.00 | 0.00 | 0 | 0 |  |
| 1.2 Le premier feu | 1 | 0.00 | 0.00 | 0 | 0 |  |
| 1.3 Le premier pain | 3 | 0.03 | 0.03 | 1 | 2 |  |
| 1.4 Sous la cendre | 1 | 0.01 | 0.01 | 0 | 1 |  |
| 1.5 Le festin du clan | 4 | 0.06 | 0.06 | 2 | 3 |  |
| 2.1 Biscuits d’orge | 1 | 0.01 | 0.01 | 0 | 2 |  |
| 2.2 La sauce rouge | 1 | 0.03 | 0.03 | 2 | 2 |  |
| 2.3 Le jardin royal | 2 | 0.02 | 0.02 | 1 | 3 |  |
| 2.4 Le casse-croûte | 5 | 0.07 | 0.07 | 2 | 2 |  |
| 2.5 Les offrandes | 5 | 0.21 | 0.21 | 7 | 10 |  |
| 3.1 Le riz d’Orient | 2 | 0.05 | 0.06 | 4 | 4 |  |
| 3.2 Du pain et des jeux | 2 | 0.06 | 0.08 | 5 | 9 |  |
| 3.3 Le plat du légionnaire | 7 | 0.12 | 0.18 | 6 | 11 |  |
| 3.4 La table du consul | 2 | 0.09 | 0.12 | 7 | 13 |  |
| 3.5 Le banquet du Forum | 7 | 0.18 | 0.26 | 4 | 28 |  |
| 4.1 L’auberge | 7 | 0.16 | 0.28 | 7 | 14 |  |
| 4.2 Les ravioles | 8 | 0.25 | 0.40 | 7 | 25 |  |
| 4.3 Le tournoi | 10 | 0.24 | 0.43 | 8 | 29 |  |
| 4.4 Les pâtes du roi | 10 | 0.41 | 0.69 | 9 | 29 |  |
| 4.5 Le grand banquet | 9 | 0.08 | 0.18 | 3 | 14 |  |
| 5.1 Brioche et chocolat | 9 | 0.44 | 0.81 | 15 | 27 |  |
| 5.2 Les confiseurs | 8 | 0.42 | 0.76 | 19 | 23 |  |
| 5.3 Le salon de thé | 5 | 0.30 | 0.76 | 15 | 95 |  |
| 5.4 Le goûter | 12 | 0.50 | 1.13 | 24 | 30 |  |
| 5.5 Les noces ducales | 17 | 0.42 | 1.23 | 20 | 35 |  |
| 6.1 La friterie | 14 | 0.77 | 1.35 | 30 | 72 |  |
| 6.2 La conserverie | 11 | 0.48 | 1.28 | 30 | 57 |  |
| 6.3 La tourte de l’usine | 13 | 0.81 | 1.76 | 45 | 200 |  |
| 6.4 Le triple burger | 21 | 1.00 | 2.33 | 26 | 109 |  |
| 6.5 La pause de midi | 42 | 1.95 | 3.38 | 35 | 134 |  |
| 7.1 Le bar à makis | 17 | 1.13 | 3.30 | 102 | 113 |  |
| 7.2 La pizzeria | 16 | 2.40 | 3.43 | 37 | 151 |  |
| 7.3 Une soirée à l’opéra | 26 | 2.17 | 3.86 | 109 | 77 |  |
| 7.4 Trois étages de lasagnes | 26 | 3.61 | 5.56 | 75 | 224 |  |
| 7.5 Trois étoiles | 72 | 3.36 | 6.71 | 56 | 239 |  |
| 8.1 Les perles de saveur | 19 | 4.85 | 9.98 | 124 | 260 | 1 %/min |
| 8.2 Le steak de synthèse | 63 | 6.36 | 15.39 | 109 | 525 | 1 %/min |
| 8.3 Le cube nutritif | 73 | 7.46 | 18.38 | 110 | 705 | 1 %/min |
| 8.4 Le peuple des étoiles | 122 | 10.55 | 28.22 | 178 | 912 | 2 %/min |
| 8.5 Le banquet stellaire | 154 | 12.52 | 43.25 | 277 | 1419 | 2 %/min |
