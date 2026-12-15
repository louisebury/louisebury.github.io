# User stories : animation du vinyle (lancement, disque en fond, scratch, retour)

Mis à jour le 16/11/2026. La technique est validée : **SVG + GSAP**, sans Lottie.

Ces stories remplacent les anciennes 7.2 et 8.1 de docs/stories-page-projet.md.

## Ordre de réalisation

| # | Story | Version |
|---|---|---|
| 7.1 ✅ | Storyboard et éléments dessinés (fait avec Claude, hors Claude Code) | — |
| 7.2 ✅ | Préparer les fichiers : platine vide, nouvelle main-curseur, éléments de l'animation | MVP |
| 7.3 ✅ | Le disque en fond de la page projet (fixe, atténué, qui tourne) | MVP |
| 7.4 ⚠️ | Le scratch au défilement (main en fond) : réaction du disque livrée, main de scratch à revoir | V2 |
| 7.5 ✅ | Animation de lancement, partie 1 : zoom, prise du vinyle, sortie de la pochette, demi-tour | V2 |
| 7.6 ✅ | Animation de lancement, partie 2 : vue de dessus, pose, bras, 33 tours, arrivée sur la page projet | V2 |
| 7.7 ✅ | Animation de retour, interruptions, bouton « Passer », mobile | V2 |
| 7.8 ✅ | Ajustements rapides : contenu qui remonte à l'arrivée, main-curseur immobile au clic | V2 |
| 7.9 ✅ | Nouvelle transition : la caméra suit le vinyle jusqu'à la platine, puis bascule en vue de dessus par pliage (option B) | V2 |
| 7.10 | Retour en v4 (pliage à l'envers) | V2 |

Une story = une session Claude Code, puis `/clear`. Claude présente un plan court et attend la validation avant d'exécuter (voir CLAUDE.md). On ne passe à la suivante qu'après le test dans le navigateur et le commit.

## Fichiers de référence

| Fichier | Où | Rôle |
|---|---|---|
| storyboard-lancement-vinyle.svg | maquettes/animation/ | Images clés, durées, cadrages (viewBox), règles d'interruption |
| page-projet-vinyle.svg | maquettes/animation/ | Disque en fond (option A), 4 états du scratch, couches, règles |
| elements-animation-vinyle.svg | maquettes/animation/ | Planche des éléments, poses de main, gestuelle |
| mains.py | maquettes/animation/ | Calcul exact des poses de main (référence pour le portage en JavaScript) |
| vue-dessus.svg | src/assets/animation/ | Dessus du meuble : décor, platine, bras (#bras-platine, pivot 480 86 en coordonnées platine), pochette posée |
| disque.svg | src/assets/animation/ | Disque et #etiquette, couleur = `var(--couleur-vinyle)` |
| pochette.svg | src/assets/animation/ | Pochette, couleur = `var(--couleur-vinyle)` |
| main.svg | src/assets/animation/ | Main articulée : #main-complete, et #main-tenue (arrière + pouce devant) |
| poses-main.json | src/assets/animation/ | Les 5 poses (pince, tient, ouverte, pointe, scratch) |
| main-pointe.svg | src/assets/ (remplace l'ancien) | Nouvelle main-curseur : bout de l'index à 37,9 % / 13,9 % du fichier |

**Comment fonctionne la main articulée.**
- Les doigts sont dans des `<defs>` (`.doigt`, avec leur `.phalange`).
- Des `<use>` superposés dessinent le halo, le néon, le trait foncé et le remplissage. Il suffit donc de modifier les doigts dans les `<defs>` : tous les calques suivent.
- Une pose intermédiaire = un mélange linéaire des valeurs de deux poses (voir `melange()` dans mains.py). GSAP anime un nombre de 0 à 1 et recalcule la pose à chaque image.

---

## Story 7.2 : préparer les fichiers

**En tant que** développeuse, **je veux** les bons fichiers en place, **afin de** construire l'animation sur des bases propres.

**Critères d'acceptation**
1. Dans src/assets/scene-accueil.svg, le groupe `#vinyle-platine` est remplacé par un plateau vide :
   ```
   <g id="plateau-vide"><ellipse cx="700" cy="494" rx="84" ry="15" fill="#1F1F29" stroke="#F5F3FF" stroke-opacity="0.25" stroke-width="1.5"/><circle cx="700" cy="494" r="1.6" fill="#F5F3FF"/></g>
   ```
2. La nouvelle src/assets/main-pointe.svg est utilisée par la main-curseur. Le décalage du bout de l'index est mis à jour (37,9 % / 13,9 %), et le clic tombe exactement sous le doigt.
3. Les fichiers de src/assets/animation/ sont présents. Un petit module `src/animation/elements.js` sait les insérer dans la page (import `?raw`, comme la scène), sans les afficher pour l'instant.
4. Le module `src/animation/main-articulee.js` reprend la logique de mains.py en JavaScript :
   - `appliquerPose(elementMain, pose)` ;
   - `melangerPoses(poseA, poseB, t)`.

   Une page de test temporaire affiche les 5 poses, et une transition « tient → ouverte » animée par GSAP en boucle.
5. Rien ne change pour le visiteur, en dehors de la platine vide et de la nouvelle main-curseur.

**Pour tester :** l'accueil s'affiche avec la platine vide, et la main-curseur clique au bon endroit. La page de test montre des mains souples, sans trait parasite.

---

## Story 7.3 : le disque en fond de la page projet

**En tant que** visiteur, **je veux** voir le vinyle du projet tourner en fond, **afin de** sentir que « j'écoute » ce projet pendant que je le lis.

**Référence :** page-projet-vinyle.svg, image « 1 · Lecture » et carte « Les couches ».

**Critères d'acceptation**
1. **Le disque :** un demi-disque en gros plan, à gauche, en `position: fixed` derrière le contenu (`z-index` négatif ou couche dédiée).
   - Il est centré à environ 4 % de la largeur et à mi-hauteur, avec un rayon d'environ 0,42 × la largeur de l'écran.
   - Son opacité est de 60 %.
2. **Le fondu noir** passe par-dessus le disque, sous le contenu : un dégradé de gauche à droite et un en haut et en bas, comme sur la maquette. Le disque doit rester discret.
3. **L'étiquette prend la couleur du projet** (`--couleur-vinyle`, rose pour Connect).
4. **Le disque tourne en continu, dans le sens horaire**, à environ 1 tour en 1,8 s (33 tours).
5. **Le contenu est décalé à gauche et chevauche le disque.** La colonne commence à environ 30 % de la largeur, comme sur la maquette. Le sommaire suit le même décalage.
6. **Le disque ne capte aucun clic** (`pointer-events: none`) et n'est pas lu par les lecteurs d'écran (`aria-hidden`).
7. **Avec « réduire les animations »**, le disque est immobile.
8. **Sous 768 px**, le disque est plus petit, encore plus atténué et centré en fond, et le contenu reprend toute la largeur.
9. Le disque n'apparaît que sur la page projet, jamais sur l'accueil.

---

## Story 7.4 : le scratch au défilement

> **Statut : à revoir.**
> - **Livré :** la réaction du disque au défilement. Il tourne dans le sens horaire quand on descend, anti-horaire quand on remonte, à une vitesse proportionnelle au défilement (bornée), puis reprend doucement sa rotation normale 0,6 s après l'arrêt. Pas de réaction sous 768 px ni avec « réduire les animations ».
> - **Mis de côté :** la main de scratch. Le code est conservé mais désactivé par l'interrupteur `MAIN_SCRATCH_ACTIVE` (en haut de `src/fond-vinyle.js`, `false` par défaut). Dernier état complet de l'option A : commit `7b40788`.
> - **Pour la reprise :** les critères ci-dessous (option A, « un seul passage ») servent de base.

**En tant que** visiteur, **je veux** voir une main scratcher le disque quand je fais défiler la page, **afin de** vivre l'ambiance DJ sans être gêné dans ma lecture.

**Référence :** page-projet-vinyle.svg, états 2, 3 et 4.

**Critères d'acceptation**
1. **La main fait partie du fond.** Elle est placée entre le disque et le fondu noir, donc atténuée comme le disque. Elle est posée en bas à gauche, sur la partie visible du disque, en pose « scratch » avec l'effet de pression.
2. **Défilement vers le bas :** la main apparaît (en 0,15 s) et le disque tourne dans le sens horaire, à une vitesse proportionnelle à la vitesse de défilement (`ScrollTrigger` et sa propriété de vélocité, ou équivalent proposé dans le plan).

   **2 bis. La main fait un seul passage (option A).**
   - Au début d'un défilement, la main apparaît en haut de la partie visible du disque.
   - Elle est accrochée au disque (même centre, même angle) et descend avec lui jusqu'en bas de la partie visible.
   - Arrivée en bas, elle se détend (« scratch → ouverte ») et disparaît. Elle ne revient pas tant que le défilement continue.
   - Elle ne réapparaît qu'au prochain défilement, après un arrêt.
   - Si le défilement s'arrête avant qu'elle n'arrive en bas, elle disparaît sur place après 0,6 s.
3. **Défilement vers le haut :** sens anti-horaire. Même passage en sens inverse : la main apparaît en bas de la partie visible et remonte jusqu'en haut, puis disparaît.
4. **Arrêt :** 0,6 s après le dernier mouvement, si la main est encore sur le disque, elle se détend (passage « scratch → ouverte ») et disparaît sur place. Le disque reprend doucement sa rotation normale.
5. **Pendant qu'une animation de wireframe est visible à l'écran**, la main n'apparaît pas.
6. **Avec « réduire les animations » et sous 768 px**, il n'y a pas de main.
7. Le défilement reste fluide, sans saccade visible.
8. **Plan B :** si ce comportement ne convient pas au test, on retire la main ; le disque garde sa réaction au défilement et la story est notée « à revoir ».

---

## Story 7.5 : animation de lancement, partie 1 (vue de face)

**En tant que** visiteur, **je veux** voir une main prendre le vinyle que j'ai choisi et le sortir de sa pochette, **afin de** comprendre que je lance ce projet comme on lance un disque.

**Référence :** storyboard, images 1 à 4, avec leurs durées et leurs cadres (viewBox).

**Critères d'acceptation**
1. **Au clic sur un vinyle**, une timeline GSAP démarre (sauf dans les cas prévus en 7.7). La main-curseur se cache.
2. **La caméra** est le `viewBox` du SVG de la scène, animé dans un seul sens, sans aller-retour. Cadres de référence (x, y, largeur, hauteur) :
   - accueil 0 0 1440 900 ;
   - prise 250 370 600 375 ;
   - sortie 380 330 560 350 ;
   - demi-tour 575 330 330 206.
3. **Les gestes :**
   1. La main droite pince la tranche du vinyle cliqué et la tire hors du casier. Le casier montre un trou sombre.
   2. La tranche devient la pochette, vue de face. La main gauche apparaît et tient la pochette, doigts derrière et pouce devant.
   3. La main droite sort le disque.
   4. Le disque fait un demi-tour sur lui-même en 0,3 s (aplatissement horizontal), tenu par les deux mains.
4. **La couleur de la pochette, de la tranche et de l'étiquette** est celle du vinyle cliqué (`--couleur-vinyle`).
5. **Les mains passent d'une pose à l'autre en continu** (module de 7.2), jamais par saut brusque.
6. **Durée de cette partie : environ 1,2 s.** Pour cette story, la timeline se termine sur l'image 4, puis la page projet s'affiche par un fondu (la suite arrive en 7.6).

---

## Story 7.6 : animation de lancement, partie 2 (vue de dessus)

**Référence :** storyboard, images 5 à 10.

**Critères d'acceptation**
1. **Le raccord :** à la fin de la partie 1, on bascule sur vue-dessus.svg. Le disque garde sa place et sa taille à l'écran pendant la bascule (0,2 s), pour que la coupure ne se voie pas.
2. **La vue de dessus** montre le décor : la platine, la pochette posée, l'ampli, le casque et la plante. Le bras de lecture est visible dès la première image, au repos.
3. **L'enchaînement :**
   1. pose du disque (l'ombre se resserre, les mains passent de « tient » à « ouverte ») ;
   2. la main droite pince la tête du bras et le fait pivoter de -30° à 0° (pivot 480 86, en coordonnées de la platine) ;
   3. l'index appuie sur 33 : le bouton s'allume ;
   4. le disque tourne ;
   5. les mains sortent par le bas.
4. **L'arrivée sur la page projet :** le disque grossit et glisse vers sa place de fond (7.3), le décor s'efface, puis le contenu apparaît par-dessus. Le disque de l'animation et celui du fond se confondent, sans saut.
5. **Durée totale de l'aller : environ 3 s**, avec les durées du storyboard.
6. À la fin, le focus clavier est placé sur le titre du projet (comme en 4.1).

---

## Story 7.7 : retour, interruptions, bouton « Passer », mobile

**Critères d'acceptation**
1. **Le retour (≈ 1,8 s, images R1 à R5 du storyboard)** se joue au clic sur « ← Bibliothèque », et quand on remonte tout en haut de la page projet au-delà du haut.
   1. Le contenu s'efface.
   2. Le bras revient au repos.
   3. Les mains soulèvent le disque.
   4. Le disque rentre dans sa pochette.
   5. La tranche est poussée dans le casier, et la caméra recule jusqu'à l'accueil.
2. **Un clic n'importe où pendant l'aller** saute à la fin : page projet affichée, disque en fond qui tourne.
3. **Un clic pendant le retour** affiche directement la bibliothèque, vinyle rangé.
4. **Un bouton « Passer »** est visible pendant toute l'animation, accessible au clavier (Tab, Entrée, Échap).
5. **Pas d'animation, mais un simple fondu,** dans ces cas :
   - « réduire les animations » activé ;
   - arrivée directe sur `#connect` ;
   - bouton retour du navigateur ;
   - mobile (sous 768 px).
6. **La même timeline sert pour les 7 vinyles.** Seuls la couleur et la position de la tranche changent. Ces deux valeurs sont lues sur le vinyle cliqué.
7. Le focus clavier revient sur le vinyle au retour (comme en 4.1).

**Précisions validées (16/11/2026)**
- **Technique du retour : option A**, une timeline de retour dédiée (pas l'aller joué à l'envers). Elle réutilise les éléments, les poses et les cadres de caméra de l'aller.
- **Durées du retour :** en constantes en haut de `src/animation/lancement.js`. Même rythme que l'aller, environ 2,5 s maximum.
- **Le clic qui lance l'animation ne compte pas comme un clic « Passer ».** L'écoute des clics sur toute la page ne commence qu'une fois ce clic terminé. De même, la touche Entrée qui ouvre un vinyle n'active pas le bouton « Passer ».
- **Bouton retour du navigateur :** simple fondu. **« ← Bibliothèque » :** animation de retour.
- **Retour en remontant au-delà du haut de la page projet.** Il ne se déclenche que si deux conditions sont réunies :
  - la page est restée tout en haut depuis au moins 0,5 s avant qu'on commence à compter ;
  - le mouvement vers le haut, cumulé, dépasse un seuil.

  Ces deux réglages sont des constantes. Un interrupteur `RETOUR_PAR_DEFILEMENT` (`true` / `false`) permet de couper ce déclenchement.
- **Découpage :**
  - **Partie 1** (interruptions, bouton « Passer », fondus sur mobile et avec « réduire les animations ») ;
  - **Partie 2** (animation de retour R1 à R5, et retour par le défilement).

**Partie 1 : livré**
- Le bouton « Passer » (néon lavande, en bas à droite) est visible pendant l'animation et reçoit le focus. On passe l'animation avec ce bouton (clic ou Entrée), avec Échap, ou par un clic n'importe où. La page projet s'affiche alors par un simple fondu, avec le disque de fond qui tourne.
- Sous 768 px, pas d'animation : simple fondu.

**Partie 2 : livré**
- **« ← Bibliothèque » joue le retour, environ 2,45 s.** Les durées `DUREE_RETOUR_…` sont en haut de `src/animation/lancement.js`.
  - **R1 :** le contenu s'efface, la vue de dessus revient et le disque rétrécit jusqu'au plateau. Le disque garde l'angle du disque de fond.
  - **R2 :** la main droite ramène le bras au repos, le bouton 33 s'éteint et le disque s'arrête.
  - **R3 :** les deux mains soulèvent le disque, puis la vue de face revient.
  - **R4 :** le disque rentre dans la pochette, tenue par la main gauche.
  - **R5 :** la pochette redevient la tranche, poussée dans le casier, et la caméra recule jusqu'à l'accueil.
- **L'aller et le retour partagent la préparation des éléments** (`preparerScene` dans `lancement.js`). Chacun a sa propre timeline.
- **Un clic pendant le retour** (bouton « Passer », Échap ou clic n'importe où) affiche directement la bibliothèque, vinyle rangé. Le focus revient sur le vinyle.
- **Retour en remontant au-delà du haut.** Les réglages sont en haut de `src/main.js` :
  - `RETOUR_PAR_DEFILEMENT` : l'interrupteur ;
  - `ATTENTE_EN_HAUT` : 0,5 s ;
  - `SEUIL_REMONTEE` : 300 px.

  Le cumul repart de zéro après 0,4 s sans molette (`PAUSE_REMISE_A_ZERO`). Ce déclenchement écoute la molette et le pavé tactile, pas les écrans tactiles.

---

## Story 7.8 : ajustements rapides

1. **Le contenu remonte en glissant à l'arrivée.** Pendant que le disque grossit et glisse vers sa place de fond (fin de l'animation de lancement), le contenu de la page projet part d'environ 40 px plus bas, transparent, et remonte à sa place en apparaissant. La durée et le décalage sont des constantes en haut de `lancement.js`. Référence : `maquettes/animation/storyboard-lancement-vinyle-v4.svg`, image 11.
2. **La main-curseur reste immobile au clic.** Au clic sur un vinyle, elle ne fait plus d'aller-retour vers le haut. Elle reste à sa place, puis disparaît quand les mains animées prennent le relais.

**Précisions validées (16/11/2026)**
- **Option A** : pendant l'arrivée, la page projet est posée par-dessus la scène, et le contenu monte dans la même timeline que le disque.
- **Saut de la barre de défilement** : `scrollbar-gutter: stable` sur `html`.

**Livré**
- **Le contenu remonte pendant l'arrivée.**
  - Au début de l'arrivée, `main.js` pose la page projet par-dessus la scène (`.vue-projet--superposee` dans `projet.css`) : fond transparent, disque de fond caché, rien de cliquable.
  - La timeline fait remonter le contenu (barre du haut, sommaire, article) de 40 px, de transparent à opaque. Le fondu noir du fond apparaît en même temps, sans bouger.
  - Réglages en haut de `src/animation/lancement.js` : `DUREE_MONTEE_CONTENU` (0,4 s) et `DECALAGE_CONTENU` (40 px).
  - À la fin, la scène est retirée et la page reprend sa place normale. Les styles posés par GSAP sont effacés : le contenu est à opacité 1, à sa place, même si l'animation a été passée (bouton « Passer », Échap, clic).
  - Les effets de défilement (US4.5) démarrent dès la superposition, pour éviter un clignotement des cartes à la première visite.
- **Barre de défilement** : `scrollbar-gutter: stable` sur `html`, seulement en vue projet et pendant la superposition. Pas sur l'accueil : il ne défile pas, et une bande vide apparaîtrait à droite de la scène.
- **Main-curseur.**
  - L'effet de « pression » au clic est supprimé.
  - Au lancement, la main reste immobile, puis s'efface en fondu pendant que la main animée entre dans l'image (`DUREE_RELAIS_MAIN`, calculée dans `lancement.js`).
  - La flèche du navigateur ne réapparaît qu'après ce fondu.

---

## Story 7.9 : nouvelle transition, la caméra suit le vinyle (option B)

**Référence :** `maquettes/animation/storyboard-lancement-vinyle-v4.svg` (images 1 à 6, et carte « Comment faire la bascule ») et `maquettes/animation/bascule-image-par-image.svg`. Générateur : `maquettes/generateurs/storyboard_v4.py` (valeurs exactes des cadres et des positions).

De face, la main sort seulement le vinyle du casier. La caméra suit jusqu'à la platine, puis passe par-dessus le meuble jusqu'à la vue de dessus. Aucun fondu entre les deux vues. Tout le reste se passe en vue de dessus.

**Critères d'acceptation**
1. **Prise (inchangée) :** la main droite pince la tranche et la tire hors du casier (trou sombre).
2. **Montée :** la caméra monte avec la main jusqu'au cadre `485 349 470 294`. En montant, le vinyle se tourne vers la caméra : la tranche devient la pochette, qui grossit.
3. **Bascule par pliage, sans fondu :**
   - deux calques (vue de face, vue de dessus) ;
   - pivot = bord avant du dessus du meuble (y = 540 de face, y = 830 dans `vue-dessus.svg`) ;
   - la vue de face s'écrase vers le pivot (scaleY 1 → 0), la vue de dessus s'ouvre depuis le pivot (scaleY 0 → 1) ;
   - le pivot descend de 65 % à 92 % de la hauteur de l'écran ;
   - la façade s'assombrit en s'éloignant ; courbe `power2.inOut` ;
   - la pochette tenue garde sa place et sa taille à l'écran pendant toute la bascule.

   Si le pliage 2D ne convainc pas : variante 3D (deux `div`, `rotationX` avec perspective), à proposer avant de la coder.
4. **Sortie du disque en vue de dessus :** la main gauche tient la pochette, la main droite sort le disque. Plus de demi-tour.
5. **La pochette est posée à gauche,** les deux mains tiennent le disque au-dessus du plateau, puis la suite de la 7.6 s'enchaîne (pose, bras, 33 tours, mains, arrivée).
6. **Durées de départ, en constantes :** prise 0,5 s, montée 0,45 s, bascule 0,45 s, sortie 0,5 s, pochette posée 0,25 s, puis les durées actuelles de la 7.6. Aller total ≈ 4,4 s.
7. **Le code devenu inutile** (pochette de face tenue par la main gauche, demi-tour, raccord) est retiré.

**Précisions validées (16/11/2026)**
- **Option A, recadrage invisible :** au premier instant de la bascule, la caméra passe du cadre « montée » au cadre « demi-tour » (où la vue de dessus est déjà placée depuis la 7.6), et la vue de face est agrandie d'autant. Rien ne bouge à l'écran ; la suite de la 7.6 et le retour ne changent pas.
- **Retour :** on retire seulement le code qui ne sert qu'à l'aller. Le retour garde son chemin actuel jusqu'à la story 7.10.
- **Durées :** on garde les durées actuelles de la 7.6 ; réglage au palier 4.
- **Découpage :** palier 1 (montée), palier 2 (bascule), palier 3 (sortie du disque, pochette posée, enchaînement, nettoyage), palier 4 (durées, « Passer », Échap, « réduire les animations »).
- **Pliage 2D retenu.** La variante 3D (calques HTML, `rotateX` avec perspective) a été essayée, puis retirée.

**Livré**
- **Montée :** la caméra va du cadre « prise » au cadre « montée » (`CADRE_MONTEE`). La tranche s'élargit en pochette, pincée par la main droite. La place de la pochette à l'écran est réglée en pixels (`ECRAN_POCHETTE` : centre 560 × 380, côté 586).
- **Bascule par pliage 2D, sans fondu** (`commencerBascule`, `dessinerBascule`, `finirBascule`) :
  - 1er instant : recadrage invisible (caméra sur le cadre « demi-tour », vue de face agrandie d'autant) ;
  - la façade (décor et trou du casier) s'écrase vers le bord du meuble et s'assombrit ; le dessus s'ouvre depuis ce bord, découpé au-dessus de lui, et s'éclaire ;
  - le bord descend d'environ 65 % à 93 % de la hauteur de l'écran (93 % = place exacte du bord dans `vue-dessus.svg`, pour éviter un saut à la fin) ;
  - la pochette tenue et la main ne bougent pas à l'écran ;
  - le décor de face retrouve sa forme à la remise à zéro (`reinitialiserLancement`), y compris quand l'animation est passée.
- **Sortie du disque en vue de dessus :** la main gauche arrive et tient la pochette, la main droite sort le disque vers la droite (sans demi-tour) ; l'ombre du disque apparaît.
- **Pochette posée :** la main gauche pose la pochette à la place de `#pochette-posee` (cachée jusque-là), puis revient tenir le disque, que la main droite amène au-dessus du plateau. La pose de la 7.6 s'enchaîne.
- **Réglages** en haut de `src/animation/lancement.js` : `DUREE_MONTEE` 0,45, `DUREE_BASCULE` 0,45, `DUREE_SORTIE` 0,5 (`PART_PRISE_SORTIE`), `DUREE_POCHETTE_POSEE` 0,25 (`PART_POCHETTE_MAIN`), `ASSOMBRISSEMENT_FACE`, `ASSOMBRISSEMENT_DESSUS`. Fin de l'aller aux durées du storyboard v4 : `DUREE_POSE` 0,35, `DUREE_BRAS` 0,5, `DUREE_33` 0,3, `DUREE_MAINS` 0,4 (`CHEVAUCHEMENT_MAINS` 0), `DUREE_ARRIVEE` et `DUREE_MONTEE_CONTENU` 0,7. **Aller complet ≈ 4,4 s.**
- **Code retiré :** à l'aller, la sortie du disque de face, la main gauche qui tient la pochette de face, le demi-tour et le raccord en fondu. Les images 3 et 4 de face, `CADRE_SORTIE` et `DISQUE_RENTRE` restent pour le retour, jusqu'à la story 7.10.
- **Inchangé :** « Passer », Échap et clic pendant l'aller sautent à la page projet ; avec « réduire les animations » ou sous 768 px, simple fondu.

---

## Story 7.10 : retour en v4 (pliage à l'envers)

**Référence :** `maquettes/animation/storyboard-lancement-vinyle-v4.svg`, images R1 à R5 (générateur : `maquettes/generateurs/storyboard_v4.py`).

Le retour refait le chemin de l'aller de la 7.9 à l'envers, sans fondu entre les vues.

**Critères d'acceptation**
1. **R1, fin de lecture (≈ 0,35 s) :** le contenu redescend en s'effaçant ; la main droite remet le bras au repos, puis soulève le disque.
2. **R2, le disque rentre dans la pochette (≈ 0,5 s) :** en vue de dessus, la main gauche apporte la pochette posée à sa place « tenue » ; la main droite glisse le disque dedans, puis pince le bord droit de la pochette ; la main gauche s'en va. Pas de passage du disque d'une main à l'autre.
3. **R3, bascule en vue de face (≈ 0,45 s) :** le même pliage qu'à l'aller, à l'envers : le dessus se referme, la façade revient. La pochette ne bouge pas à l'écran.
4. **R4, rangement et dézoom (≈ 0,55 s) :** la caméra redescend ; la pochette redevient une tranche en rapetissant ; l'index la pousse dans le casier ; la caméra recule jusqu'à l'accueil.
5. **R5, bibliothèque (≈ 0,3 s) :** les mains ont disparu, la main-curseur est revenue. Le focus clavier est sur le vinyle.
6. **Déclenchement :** par « ← Bibliothèque », et en remontant au-delà du haut de la page (`RETOUR_PAR_DEFILEMENT`). Durées en constantes, à caler sur le rythme de l'aller (retour ≈ 2,15 s).
7. **Recadrage invisible** de la 7.9 réutilisé, à l'envers.
8. **« Passer », Échap et clic pendant le retour :** la bibliothèque s'affiche directement, vinyle rangé.
9. **Nettoyage :** une fois le retour v4 validé, le code v3 restant (pochette de face tenue par la main gauche, fondu vers la vue de face) est retiré.

**Découpage en paliers**
- **Palier 1 :** R1 et R2 (vue de dessus), arrêt sur la pochette tenue avec le disque rangé.
- **Palier 2 :** R3, le pliage à l'envers, arrêt sur le cadre « montée ».
- **Palier 3 :** R4 et R5, retour à la bibliothèque, focus sur le vinyle.
- **Palier 4 :** suppression du code v3 restant ; vérification de « Passer », Échap, clic, retour par défilement et « réduire les animations ».

Le retour réutilise au maximum le code de l'aller (pliage, recadrage, positions) plutôt que de le dupliquer.

**Précisions validées (16/11/2026)**
- **Option A :** le contenu redescend par GSAP, dans la timeline du retour (l'arrivée de la 7.8 à l'envers).
- **Pas de passage du disque d'une main à l'autre :** la main droite le soulève (R1), le glisse dans la pochette, puis pince la pochette (R2).

**Livré (palier 1)**
- **R1 :** au premier instant, la scène s'affiche sous la page projet, qui passe par-dessus (`passerSceneSousPageProjet` dans `main.js`, qui garde le contenu à sa place même si on avait défilé). Le contenu redescend de 40 px en s'effaçant, le fondu noir s'efface ; pendant ce temps, le disque revient sur le plateau, la main droite remet le bras au repos (bouton 33 éteint, disque arrêté), puis soulève le disque.
- **R2 :** la main gauche saisit la pochette posée et l'apporte à sa place « tenue » ; la main droite glisse le disque dedans, puis pince le bord droit de la pochette (pose du début de la bascule) ; la main gauche s'en va.
- **Réglages** en haut de `src/animation/lancement.js` : `DUREE_R1` 0,35 (`PART_R1_DISQUE`, `PART_R1_BRAS`), `DUREE_R2` 0,5 (`PART_R2_PRISE`, `PART_R2_APPORT`, `PART_R2_GLISSE`).
- **Provisoire :** `ARRET_RETOUR = 'R2'` fige le retour à la fin de R2 ; « Passer », Échap ou un clic ramènent à la bibliothèque.
- **Positions partagées avec l'aller :** `POCHETTE_POSEE_SCENE`, `POCHETTE_BASCULE`, `MAIN_DROITE_BASCULE`.

**Livré (palier 2)**
- **R3 :** le pliage de l'aller, à l'envers. Le dessus se referme vers le bord du meuble, la façade se redresse et s'éclaire ; la pochette et la main droite ne bougent pas à l'écran. La même fonction de dessin (`dessinerBascule`) sert dans les deux sens.
- **Recadrage invisible à l'envers :** à la fin de R3, dans la même image, la caméra revient sur le cadre « montée », le décor de face reprend sa forme d'origine, la pochette et la main sont reconverties (`finirRepli`, `versMonteeX`, `versMonteeY`).
- **Pas de saut d'image :** la découpe de la vue de dessus a un 2e morceau, sous la façade repliée (`decoupeBas`). Vue de dessus entière, rien n'est découpé : poser la découpe au début de R3, ou la retirer à la fin de la bascule de l'aller, ne change plus rien à l'écran. L'aller en profite aussi.
- **Code partagé :** `preparerPliage` (aller et retour), `rendreFormeFace` (fin du repli et remise à zéro).
- **Réglage :** `DUREE_R3` 0,45 s, en haut de `src/animation/lancement.js`.
- **Provisoire :** `ARRET_RETOUR = 'R3'` fige le retour sur la pochette tenue, en vue de face (cadre « montée ») ; « Passer », Échap ou un clic ramènent à la bibliothèque.

**Livré (palier 3)**
- **R4, rangement et dézoom :** la caméra redescend vers la bibliothèque (cadre « prise »), puis recule jusqu'à l'accueil, en un seul mouvement (l'aller à l'envers). En descendant, la pochette redevient la tranche en rapetissant, pincée par la main droite, au-dessus du casier. La main passe en pose « pointe », pose le bout de l'index sur le haut de la tranche et la pousse dans le casier (storyboard v4, R4).
- **R5 :** la main s'en va par le bas en s'effaçant. À la fin, la copie de la tranche est exactement à la place du vrai vinyle : main.js retire le calque sans saut. La main-curseur revient dès que la souris bouge ; le focus est sur le vinyle (inchangé).
- **Réglages** en haut de `src/animation/lancement.js` : `DUREE_R4` 0,55 (`PART_R4_DESCENTE`, `PART_R4_POINTE`), `DUREE_R5` 0,3 ; position de l'index : `INDEX_SUR_TRANCHE`, `MAIN_POUSSE`. **Retour complet ≈ 2,15 s.**
- **Arrêt provisoire retiré :** `ARRET_RETOUR = null`, le retour se joue jusqu'au bout.

**Livré (palier 4)**
- **Code v3 retiré :** images 3 et 4 de face (`IMAGE_3`, `IMAGE_4`), `CADRE_SORTIE`, `DISQUE_RENTRE`, et le mécanisme d'arrêt provisoire (`ARRET_RETOUR`). Les valeurs de départ de la main gauche et du disque reprennent celles de la v4 (`DEPART_MAIN_GAUCHE`, disque caché dans la pochette tenue).
- **« Passer », Échap, clic pendant le retour :** la bibliothèque s'affiche directement, vinyle rangé ; la remise à zéro rend aussi sa forme au décor plié (passer en plein R3 laisse une scène propre).
- **« Réduire les animations » et écran de moins de 768 px :** pas de retour animé, simple fondu (inchangé).
- **Retour en remontant au-delà du haut :** désactivé à la demande (15/12/2026), `RETOUR_PAR_DEFILEMENT = false` dans `src/main.js`. Seuls « ← Bibliothèque » et le bouton retour du navigateur ramènent à la bibliothèque.

---

## Message type pour Claude Code

```
Lis CLAUDE.md, puis docs/stories-animation-vinyle.md, section « Story 7.X ».
Références : maquettes/animation/ (storyboard, page projet, éléments, mains.py) et src/assets/animation/.
Propose un plan court (fichiers touchés, étapes, risques) et, pour toute décision technique importante,
2 ou 3 options avec ta recommandation. Attends ma validation.
Si la story est longue, propose de la découper en parties (une partie = un test et un commit).
Après validation : exécute, mets à jour la story dans ce fichier, lance npm run build,
et arrête-toi avant le commit pour que je teste.
```
