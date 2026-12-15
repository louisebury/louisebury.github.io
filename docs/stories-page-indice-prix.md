# User stories : page projet « Refonte de la page indice de prix »

Créé le 15/12/2026. Même méthode que pour Connect (stories 4.x) : une story = une session Claude Code en plan mode, puis `/clear`. On ne passe à la suivante qu'après le test dans le navigateur et le commit. Les grosses stories sont découpées en paliers testables.

## Ordre de réalisation

| # | Story | Qui |
|---|---|---|
| 9.1 | Ranger les fichiers de référence dans le projet | Louise (sans Claude Code) |
| 9.2 | Ouvrir la page `#indice-prix` au clic sur son vinyle, et en revenir | Claude Code |
| 9.3 | Construire le contenu et la mise en page (en 4 paliers) | Claude Code |
| 9.4 | Intégrer les 2 animations de wireframes | Claude Code |
| 9.5 | Effets propres à la page (bandeau de cotation, courbe, barres, question) | Claude Code |

## Fichiers de référence

| Fichier | Où le mettre | Rôle |
|---|---|---|
| maquette-projet-indice-prix.svg | maquettes/page-projet/ | Référence visuelle (page entière, 1440 px) |
| ecrans-projet-indice-prix.svg | maquettes/page-projet/ | La même page vue écran par écran |
| fiche-projet-indice-prix.md | maquettes/page-projet/ | Les textes définitifs, à reprendre mot pour mot |
| wireframe-ufi-avant.html, wireframe-ufi-apres.html | public/wireframes/ | Les animations, servies telles quelles par Vite |
| gen_projet_indices.py, wireframes_ufi.py | maquettes/generateurs/ | Les générateurs (pour redessiner plus tard) |
| stories-page-indice-prix.md | docs/ | Ce fichier |

Les encadrés lavande « Note de maquette » et les pastilles « à vérifier » ne doivent pas apparaître sur le site.

## Décisions (rappel)

- **Même gabarit que Connect** pour tout ce qui est commun : barre du haut, sommaire fixe, disque en fond (7.3), animation de lancement (7.x), bouton « ← Bibliothèque », adresse `#indice-prix`. On réutilise le code existant, on ne le duplique pas.
- **Une mise en page propre à ce projet** pour le contenu : styles limités à `#indice-prix`, pour ne rien casser sur Connect.
- **Couleur du projet :** jaune soleil `#FFC46B` (variable `--accent` de la section, et `--couleur-vinyle` du vinyle).
- **Police à chasse fixe :** IBM Plex Mono (Google Fonts) pour les chiffres, libellés et le bandeau de cotation. Tilt Neon pour les titres, Nunito pour le texte, comme ailleurs.
- **Chiffres :** ceux de la fiche, modifiés par souci de confidentialité (mention visible sous les objectifs et sous les résultats). Les valeurs du bandeau de cotation sont décoratives.

---

## Story 9.1 : ranger les fichiers de référence (Louise)

Placer les fichiers du tableau ci-dessus, puis commiter : « Page indice de prix : maquette, fiche, wireframes ».

---

## Story 9.2 : ouvrir la page projet au clic sur son vinyle

**En tant que** recruteur, **je veux** cliquer sur le vinyle « Refonte de la page indice de prix » et arriver sur la page du projet, **afin de** découvrir ce projet en détail.

**Critères d'acceptation**
1. Au clic sur le vinyle « Refonte de la page indice de prix » de la scène d'accueil, l'animation de lancement se joue (la même que pour Connect, avec la couleur jaune soleil), puis la section `#indice-prix` s'affiche en haut de page.
2. Le disque en fond de la page projet prend la couleur du vinyle (jaune soleil).
3. L'adresse devient `…/#indice-prix`. Ouverte directement, elle affiche la page sans animation.
   - **Passage d'un projet à l'autre** (barre du haut, pied de page) : simple fondu, une nouvelle étape dans l'historique du navigateur. Le vinyle du projet quitté retrouve son casier dans la scène d'accueil (sans trou sombre).
   - **Bouton retour du navigateur** : il remonte les étapes une à une. Exemple : accueil → Connect → Indice de prix. Un premier Retour ramène sur Connect (fondu, sans animation de rangement), un second ramène à la bibliothèque (fondu, comme en 7.7).
   - **« ← Bibliothèque »** ramène toujours directement à l'accueil, quel que soit le nombre de projets visités, avec l'animation de retour. Seul le vinyle du projet affiché est rangé.
   - **Arrivée directe par l'adresse** (`#connect` ou `#indice-prix`), même suivie de changements de projet : « ← Bibliothèque » affiche l'accueil sans reculer dans l'historique, et ne fait donc jamais sortir du site.
4. **Barre du haut :** « Indice de prix » est actif sur cette page. « Connect » et « Indice de prix » sont cliquables depuis les deux pages ; les autres projets restent inactifs.
5. **Pied de page :** sur Connect, « Projet suivant : Refonte de la page indice de prix » devient actif. Sur Indice de prix : « ← Connect » (précédent) actif, « Benchmarks de masse → » (suivant) visible mais inactif.
6. Au clavier, le focus va sur le titre du projet à l'ouverture, puis revient sur le vinyle au retour.
7. La section contient pour l'instant un titre provisoire. Le contenu arrive en 9.3.

**Pour tester :** clic sur le vinyle, passage Connect ↔ Indice de prix par la barre du haut et le pied de page, retour navigateur, rechargement sur `#indice-prix`, « réduire les animations ».

---

## Story 9.3 : construire le contenu et la mise en page

**En tant que** recruteur, **je veux** lire l'histoire du projet, **afin de** comprendre en moins de 30 secondes ce que Louise a fait, puis d'approfondir.

**Références :** maquettes/page-projet/maquette-projet-indice-prix.svg (visuel) et fiche-projet-indice-prix.md (textes, mot pour mot).

**Paliers (un à la fois, test entre chaque)**

**Palier 1 · En-tête**
- Surtitre en IBM Plex Mono jaune, titre néon sur 2 lignes (« Refonte de la page » blanc, « indice de prix » jaune), accroche.
- Fiche d'identité sur une seule ligne, séparée par des filets (pas de cartes) : Entreprise, Produit, Pour, Mon rôle, Équipe (3 lignes : produit, data, dev).
- Bandeau de cotation sous le sommaire, statique pour l'instant (il défilera en 9.5).
- Courbe d'indice en fond, sous l'accroche, très discrète (opacité ~20 %), sans légende. En SVG dans le HTML, `aria-hidden`.

**Palier 2 · Contexte**
- En-tête de section commun aux 4 sections : grand numéro au trait (01 à 04), libellé de section en mono jaune, sous-titre néon. Libellés de marge en majuscules mono 14 px jaunes avec un petit trait jaune au-dessus.
- Fiche produit « écran de cotation » : barre « UFI · Upply Freight Indexes » / « Le produit étudié », titre « Les UFI, c'est quoi ? », texte à gauche, grille de 4 chiffres à droite, usages en bas.
- Le point de départ, puis « Remontées terrain » : liste simple avec losanges jaunes et filet à gauche, sans numéros, puis la phrase de synthèse en italique.
- Emplacement vide de l'animation « Avant » (rempli en 9.4).

**Palier 3 · Problématique et Réalisations**
- La question en citation néon jaune (avec le grand guillemet), la phrase « En filigrane » en italique.
- Deux colonnes séparées par un filet : Contraintes (C1 à C3) / Objectifs à M+2 (2 encadrés en pointillés) + mention de confidentialité.
- Réalisations : train de livraisons horizontal (voie jaune, 4 repères, livraisons 1 et 2 pleins), une ligne courte par point. Emplacement vide de l'animation « Après », puis la phrase « Chaque remontée terrain… ».

**Palier 4 · Résultats et pied de page**
- Barres objectif → réel en CSS : adoption 15 % → 22 % (jaune), NPS +5 → +2 (orange), avec repère d'objectif, puis la mention de confidentialité.
- « Ce que j'en retiens », avec « faire revenir les utilisateurs. » en gras.
- « Prochaine piste » : la question en gras, puis le texte.
- Pied de page : « ← Retour à la bibliothèque », projet précédent / suivant.

**Critères communs**
1. **Desktop :** colonne de contenu calée comme sur Connect (départ à ~30 % de la largeur), libellés de marge à gauche du texte, comme sur la maquette.
2. **Sous 768 px :** une seule colonne ; les libellés de marge passent au-dessus de leur bloc ; la fiche d'identité, la grille de la fiche produit, les deux colonnes de la Problématique et le train de livraisons s'empilent (voie verticale) ; aucun défilement horizontal.
3. **HTML sémantique :** `<section>` par partie, titres `<h1>` à `<h3>` dans l'ordre, listes en `<ul>`, chiffres lisibles par les lecteurs d'écran. Rien de décoratif lu par les lecteurs d'écran (bandeau, courbe, grands numéros : `aria-hidden`).
4. **Aucune annotation de maquette** sur le site.

**Pour tester :** comparer côte à côte avec la maquette, en 1440 px puis 375 px, après chaque palier.

---

## Story 9.4 : intégrer les animations de wireframes

**Critères d'acceptation**
1. Deux `<iframe>` : `/wireframes/wireframe-ufi-avant.html` (fin du Contexte) et `/wireframes/wireframe-ufi-apres.html` (Réalisations), avec un `title` explicite (« Animation : l'ancienne page UFI », « Animation : la nouvelle page UFI »).
2. **Même mécanisme que Connect (4.4)**, réutilisé et non copié : proportions 1200 × 692 + 44 px, `loading="lazy"`, lecture seulement quand l'animation est visible, pause quand elle sort de l'écran (`postMessage`), image finale avec « réduire les animations », lien « Voir en grand » sous 480 px.
3. Les fichiers `public/wireframes/wireframe-ufi-*.html` ne sont pas modifiés (ils écoutent déjà les messages « lecture » et « pause »).

---

## Story 9.5 : effets propres à la page

**Critères d'acceptation**
1. **Bandeau de cotation :** défilement continu et lent (≈ 40 s par tour), pause au survol, sans saut à la boucle. Avec « réduire les animations » : immobile.
2. **Courbe d'indice en fond :** elle se trace à l'arrivée sur la page (≈ 1,2 s).
3. **La question de la Problématique** s'allume (halo jaune) quand elle arrive au centre de l'écran, comme la carte question de Connect.
4. **Barres objectif → réel :** elles se remplissent à leur entrée à l'écran.
5. **Apparitions des blocs :** mêmes effets que Connect (4.5), si elles existent déjà.
6. **Avec « réduire les animations » :** tout est affiché directement, sans mouvement. Le texte est lisible même si le JavaScript ne charge pas.

---

## Message type pour Claude Code (plan mode)

```
Lis CLAUDE.md, puis docs/stories-page-indice-prix.md, section « Story 9.X ».
Références : maquettes/page-projet/maquette-projet-indice-prix.svg et fiche-projet-indice-prix.md. Réutilise le code de la page Connect (stories 4.x et 7.x) pour tout ce qui est commun.
Propose un plan court (fichiers touchés, étapes, risques), découpé en paliers testables, puis attends ma validation.
Après validation : un palier à la fois, lance npm run build, et arrête-toi avant le commit pour que je teste.
```
