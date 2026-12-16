# User stories : page projet « Automatisation des benchmarks de masse » (Smartscan)

Créé le 16/12/2026. Même méthode que Connect (stories 4.x) et Indice de prix (9.x) : une story = une session Claude Code en plan mode, puis `/clear`. On ne passe à la suivante qu'après le test dans le navigateur et le commit. Les grosses stories sont découpées en paliers testables.

## Ordre de réalisation

| # | Story | Qui |
|---|---|---|
| 10.1 | Ranger les fichiers de référence dans le projet | Louise (sans Claude Code) |
| 10.2 | Ouvrir la page `#smartscan` au clic sur son vinyle, et en revenir ; couleurs des vinyles (Benchmarks violet, Picard bleu) | Claude Code |
| 10.3 | Construire le contenu et la mise en page (4 paliers) | Claude Code |
| 10.4 | Intégrer les 2 animations de wireframes | Claude Code |
| 10.5 | Effets propres à la page (impression du listing, compteur 75, feuilles, question) | Claude Code |

## Fichiers de référence

| Fichier | Où le mettre | Rôle |
|---|---|---|
| maquette-projet-smartscan.svg | maquettes/page-projet/ | Référence visuelle (page entière, 1440 px). Validée le 16/12 |
| ecrans-projet-smartscan.svg | maquettes/page-projet/ | La même page vue écran par écran |
| fiche-projet-smartscan.md | maquettes/page-projet/ | Les textes définitifs, à reprendre mot pour mot |
| wireframe-smartscan-avant.html, wireframe-smartscan-apres.html | public/wireframes/ | Les animations, servies telles quelles par Vite. Validées le 16/12 |
| wireframe-smartscan-avant.jpg, wireframe-smartscan-apres.jpg | maquettes/page-projet/ | Images fixes (emplacements des animations dans la maquette) |
| gen_projet_smartscan.py, wireframes_smartscan.py | maquettes/generateurs/ | Les générateurs (gen_projet_smartscan.py a besoin de gen_projet_indices.py, à côté) |
| stories-page-smartscan.md | docs/ | Ce fichier |

Les pastilles « à vérifier » et notes de maquette ne doivent pas apparaître sur le site. Le texte « Exemple fictif » du petit listing, lui, reste visible.

## Décisions (rappel)

- **Même gabarit que Connect et Indice de prix** : barre du haut, sommaire fixe, disque en fond, animation de lancement, bouton « ← Bibliothèque », adresse `#smartscan`. On réutilise le code existant (`PROJETS_DISPONIBLES`, `montrerProjet`, `ouvrirProjet`, `changerCouleurFondVinyle`, module `src/effets-defilement.js` avec une fiche de réglages par projet), on ne le duplique pas.
- **Convention de nommage** : adresse `#smartscan`, article `#smartscan`, titre `#smartscan-titre`, vinyle `#vinyle-smartscan` (à adapter à l'identifiant réel du vinyle « Automatisation des benchmarks de masse » dans la scène : le lire dans le code avant de choisir).
- **Une mise en page propre à ce projet** : styles limités à `#smartscan`, pour ne rien casser ailleurs.
- **Couleurs des vinyles (décision du 16/12) :** « Automatisation des benchmarks de masse » = **violet `#8B5CF6`** ; « Refonte du tunnel de checkout Picard » = **bleu `#3B82F6`**. Avant : Benchmarks bleu, Picard violet. À changer partout : scène d'accueil, variable `--couleur-vinyle`, infobulles, barre du haut, cartes précédent/suivant, disque de fond. La page Formations deviendra une page de présentation complète (nom du libellé provisoire : « Me découvrir »), hors périmètre ici.
- **Univers visuel : le « papier listing » années 80**, uniquement en version nuit : feuilles zébrées sombres à bords perforés (`#171220` / `#1F1930`), liseré violet léger, pliure perforée en pointillés violets entre les sections. IBM Plex Mono seulement sur les listings et les chiffres. Tilt Neon pour les titres, Nunito pour le texte. Pas de papier clair, pas de grand faux rapport (rejetés par Louise).
- **Largeurs :** colonne de 740 px, blocs larges et animations sur 860 px. Libellés toujours au-dessus des blocs. 12 px minimum.
- **Chiffres :** un seul grand chiffre dans les Résultats, **75** rapports récurrents programmés par les clients à M+6, discret (pas de barre, pas d'objectif), avec la mention « Chiffres modifiés par souci de confidentialité. » Le lien entre abonnement et volume n'est pas publié.
- **Wireframes (validés le 16/12) :** le bouton « Télécharger » est une pastille légère avec texte dans l'animation « avant » et une simple icône dans l'animation « après ». Ne pas modifier les fichiers `wireframe-smartscan-*.html`.

---

## Story 10.1 : ranger les fichiers de référence (Louise)

Placer les fichiers du tableau ci-dessus, puis commiter : « Page Smartscan : maquette, fiche, wireframes ». Si `gen_projet_indices.py` n'est pas dans `maquettes/generateurs/`, le mettre aussi.

---

## Story 10.2 : ouvrir la page projet au clic sur son vinyle

**En tant que** recruteur, **je veux** cliquer sur le vinyle « Automatisation des benchmarks de masse » et arriver sur la page du projet, **afin de** découvrir ce projet en détail.

**Critères d'acceptation**
1. Au clic sur ce vinyle, l'animation de lancement se joue (la même que pour Connect et Indice de prix, avec la couleur violette), puis la section `#smartscan` s'affiche en haut de page.
2. Le disque en fond de la page projet est violet `#8B5CF6`. La variable `--accent` de `#smartscan` vaut le violet.
3. **Couleurs des vinyles :** le vinyle « Automatisation des benchmarks de masse » est violet et celui de « Refonte du tunnel de checkout Picard » est bleu `#3B82F6`, partout où une couleur est définie (scène, infobulle, lancement, disque de fond). Les autres vinyles ne changent pas.
4. L'adresse devient `…/#smartscan`. Ouverte directement, elle affiche la page sans animation. Le bouton retour du navigateur et « ← Bibliothèque » ramènent à l'accueil (comme pour les autres projets, y compris entre projets avec `pushState`).
5. **Barre du haut :** « Smartscan » (libellé existant du projet) est actif sur cette page, et « Indice de prix » mène à sa page. Les projets non disponibles restent inactifs.
6. **Pieds de page :** sur Indice de prix, « Benchmarks de masse → » (suivant) devient actif. Sur Smartscan : « ← Indice de prix » actif, « Checkout Picard → » visible mais inactif. Les cartes utilisent la variable `--couleur` (Indice de prix : jaune soleil, Picard : bleu).
7. Au clavier, le focus va sur le titre du projet à l'ouverture, puis revient sur le vinyle au retour.
8. La section contient pour l'instant un titre provisoire. Le contenu arrive en 10.3.
9. Pendant que le fichier est ouvert : corriger le libellé « Projet précédent / suivant » (11,5 px sur Connect, minimum visé : 12 px).

**Pour tester :** clic sur le vinyle, passage Connect ↔ Indice de prix ↔ Smartscan par la barre du haut et les pieds de page, retour navigateur, rechargement sur `#smartscan`, « réduire les animations », vérifier les couleurs des deux vinyles échangés.

---

## Story 10.3 : construire le contenu et la mise en page

**En tant que** recruteur, **je veux** lire l'histoire du projet, **afin de** comprendre en moins de 30 secondes ce que Louise a fait, puis d'approfondir.

**Références :** maquettes/page-projet/maquette-projet-smartscan.svg (visuel) et fiche-projet-smartscan.md (textes, mot pour mot). Réutiliser les composants de la page Indice de prix quand ils sont identiques (en-tête de section, fiche d'identité, train de livraisons).

**Paliers (un à la fois, test entre chaque)**

**Palier 1 · En-tête**
- Surtitre en IBM Plex Mono violet, titre néon « Automatisation des benchmarks de masse » (couleurs d'après la maquette), accroche.
- Fiche d'identité sur une ligne, séparée par des filets (Entreprise, Produit, Pour, Mon rôle, Équipe en 3 lignes : produit, data, dev).
- Petit listing sombre en haut de page (fiche d'identité résumée sur 4 lignes, puis extrait d'analyse fictif de 4 lignes, mention « Exemple fictif »). Rendu en HTML/CSS ou SVG `aria-hidden`, pas en image.

**Palier 2 · Contexte**
- En-tête de section commun aux 4 sections (numéro, libellé mono violet, sous-titre néon), pliure perforée en pointillés violets entre les sections.
- Fiche produit « Smartscan, c'est quoi ? » : texte + 4 chiffres (100 000 lignes, 3 modes, + de 2 milliards de données, Excel) + usages.
- Le point de départ, puis la liste « Ce qui décourageait les clients » (4 freins, losanges et filet à gauche) et la phrase de synthèse en italique.
- Emplacement vide de l'animation « Avant » (rempli en 10.4).

**Palier 3 · Problématique et Réalisations**
- La question en citation néon violette, la phrase « En filigrane ».
- Contraintes C1 et C2 ; indicateur suivi jusqu'à M+6 (nombre de rapports récurrents programmés). Pas d'objectif chiffré.
- Réalisations : train de livraisons (Discovery, Livraison 1 = une feuille, Livraison 2 = une pile de feuilles, Suivi), une ligne courte par point, puis le zoom « Des erreurs traitées plus tôt » avec les deux feuillets (fichier en erreur / lignes en erreur).
- Emplacement vide de l'animation « Après », puis la phrase « Le client prépare son fichier une fois… ».

**Palier 4 · Résultats et pied de page**
- Le « 75 » (grand chiffre discret, dimension d'après la maquette) avec « rapports récurrents programmés par les clients, à M+6 » et la mention de confidentialité.
- « Ce que j'en retiens » (avec « il restait à gagner du temps de traitement. » en gras), « Prochaine piste » (question en gras, puis le texte).
- Pied de page : « ← Retour à la bibliothèque », cartes précédent / suivant (voir 10.2).

**Critères communs**
1. **Desktop :** colonne de contenu calée comme sur Connect et Indice de prix (départ à ~30 % de la largeur).
2. **Sous 768 px :** une seule colonne ; le train de livraisons passe en voie verticale ; aucun défilement horizontal ; le listing et les feuilles se réduisent sans déborder.
3. **HTML sémantique :** `<section>` par partie, titres `<h1>` à `<h3>` dans l'ordre, listes en `<ul>`, chiffres lisibles par les lecteurs d'écran. Éléments décoratifs (listing, feuilles, pliures, grands numéros) en `aria-hidden`.
4. Le texte est mot pour mot celui de la fiche. Aucune annotation de maquette sur le site.

**Pour tester :** comparer côte à côte avec la maquette, en 1440 px puis 375 px, après chaque palier. Les polices Tilt Neon et Nunito ne se voient pas dans mes rendus de maquette (réseau bloqué) : vérifier les retours à la ligne sur le site.

---

## Story 10.4 : intégrer les animations de wireframes

**Critères d'acceptation**
1. Deux `<iframe>` : `/wireframes/wireframe-smartscan-avant.html` (fin du Contexte) et `/wireframes/wireframe-smartscan-apres.html` (Réalisations), avec un `title` explicite (« Animation : l'ancien Smartscan », « Animation : le nouveau Smartscan avec rapports récurrents »).
2. **Même mécanisme que Connect (4.4) et Indice de prix (9.4)**, réutilisé et non copié : classe `.bloc-animation__iframe`, proportions 1200 × 692 + 44 px, `loading="lazy"`, lecture seulement quand l'animation est visible, pause quand elle sort de l'écran (`postMessage`), image finale avec « réduire les animations », lien « Voir en grand » sous 480 px. Les durées sont courtes (≈ 8 s et ≈ 18 s) : la boucle doit rester discrète.
3. Les fichiers `public/wireframes/wireframe-smartscan-*.html` ne sont pas modifiés (ils écoutent déjà « lecture » et « pause »).
4. La main du scratch reste cachée tant qu'une animation est à l'écran (comportement existant).

---

## Story 10.5 : effets propres à la page

**Critères d'acceptation** (une fiche de réglages `smartscan` dans `src/effets-defilement.js`, effets créés à la première ouverture de l'article)
1. **Listing d'en-tête :** ses lignes s'impriment une à une à l'arrivée sur la page (≈ 1,2 s), comme sortant d'une imprimante.
2. **Feuilles :** la feuille de la livraison 1 et la pile de la livraison 2 glissent en place à leur entrée à l'écran ; les deux feuillets d'erreur apparaissent l'un après l'autre.
3. **La question de la Problématique** s'allume (halo violet) quand elle arrive au centre de l'écran, comme les questions des autres pages.
4. **Le « 75 »** s'incrémente de 0 à 75 à son entrée à l'écran (≈ 1 s). Texte final lisible même sans JavaScript.
5. **Apparitions des blocs :** mêmes effets que Connect (4.5) et Indice de prix.
6. **Avec « réduire les animations » :** tout est affiché directement, sans mouvement. Le texte est lisible même si le JavaScript ne charge pas.

---

## Message type pour Claude Code (plan mode)

```
Lis CLAUDE.md, puis docs/stories-page-smartscan.md, section « Story 10.X ».
Références : maquettes/page-projet/maquette-projet-smartscan.svg et fiche-projet-smartscan.md. Réutilise le code des pages Connect et Indice de prix (stories 4.x, 7.x et 9.x) pour tout ce qui est commun.
Propose un plan court (fichiers touchés, étapes, risques), découpé en paliers testables, puis attends ma validation.
Après validation : un palier à la fois, lance npm run build, et arrête-toi avant le commit pour que je teste.
```
