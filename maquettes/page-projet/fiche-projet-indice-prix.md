# Fiche projet : Refonte de la page indice de prix (UFI)

> **Comment lire ce fichier**
> - Textes définitifs de la page, dans l'ordre de la maquette `maquette-projet-indice-prix.svg` (v6 du 15/12/2026, après cinq tours de retours de Louise).
> - DA validée : jaune soleil `#FFC46B` (couleur du vinyle « Indice de prix »), IBM Plex Mono pour les chiffres et libellés, bandeau de cotation en haut de page. Libellés de marge en majuscules mono 14 px jaunes, avec un petit trait jaune au-dessus.
> - Courbe d'indice : en fond de page, très discrète (opacité ~20 %), sous l'accroche, **sans légende** ; elle se dessine à l'arrivée.

---

## En-tête

**Surtitre :** Étude de cas · Data produit · Transport B2B

**Titre :** Refonte de la page indice de prix

**Accroche :**
Les Upply Freight Indexes suivent l'évolution des prix du transport. La page qui les présentait n'avait pas connu d'évolution produit depuis un moment, et ne répondait plus aux usages : les clients voulaient comparer, exporter et suivre leurs corridors d'un coup d'œil. J'ai piloté sa refonte, de la discovery au suivi après lancement.

**Fiche d'identité (une ligne) :**
| Entreprise | Produit | Pour | Mon rôle | Équipe |
|---|---|---|---|---|
| Upply | Smart · UFI | Chargeurs, transporteurs, cabinets de conseil | Product Manager | Produit : 1 PM (moi), 1 UX designer · Data : CDO, data scientists · Dev : 2 tech leads front |

**Bandeau de cotation (décoratif) :** valeurs d'illustration, pas de vraies données UFI.

---

## 01 · Contexte : « Une page à faire évoluer »

**Fiche produit (encadré « écran de cotation », distinct du récit)**
- Barre : UFI · Upply Freight Indexes — le produit étudié
- Titre : **Les UFI, c'est quoi ?**
- Des indices de prix par corridor de transport, pour suivre le marché et anticiper ses variations.
- Un outil de Smart, la solution d'Upply qui aide les professionnels du transport à négocier leurs prix grâce à plus de 2 milliards de données.
- Couverture : **77 indices** (60 Europe · 17 monde) · Modes : **4 modes** (route, mer, air, rail) ·Historique : **3 à 24 mois** (de données consultables) · Prévision : **6 semaines** (d'anticipation).
- Usages : revues budgétaires · négociations tarifaires · appels d'offres.

**Le point de départ.** La page UFI n'avait pas connu d'évolution produit depuis un moment. Entre-temps, les attentes des utilisateurs avaient grandi, et l'offre du marché aussi. Les retours clients et les équipes commerciales faisaient remonter les mêmes demandes.

**Remontées terrain** (liste simple, losanges jaunes, filet à gauche, sans numéros)

Titre : **Ce que clients et commerciaux nous remontaient**

Introduction : Les fonctionnalités manquantes, ou à améliorer, qui revenaient le plus souvent dans leurs retours :
- Comparer plusieurs indices à la fois, impossible jusque-là
- Voir le cours des corridors en direct, comme à la bourse
- Exporter les indices sous Excel, pour les analyser avec ses propres outils
- Modifier la base 100 en consultant un indice
- Retrouver ses corridors récurrents, sans avoir à les rechercher

*Une même attente derrière ces demandes : lire le marché plus vite.* (gardée)

**Visuel :** animation « Avant » : `wireframe-ufi-avant.html` (≈ 11 s, réalisée le 15/12). Page d'accueil en texte brut (valeurs 6 M / 12 M en noir, sans %), clic « Consulter » sur un seul indice, détail avec une seule courbe, puis recherche dans la liste déroulante aux noms longs (« [Road EMEA] Pologne (PL-30) - Allemagne (DE-4x) FTL 24t spot »…).

---

## 02 · Problématique : « Ajouter sans alourdir »

**La question :**
> Comment moderniser la page UFI et y ajouter la comparaison d'indices, sans perdre des utilisateurs habitués à l'existant ?

**En filigrane :** quelles informations afficher en première vue, pour que l'essentiel (la valeur d'un indice et sa tendance) se lise en un coup d'œil ?

**Contraintes :**
- **C1 · Des habitudes installées.** Les utilisateurs connaissaient la page : la refonte ne devait pas les perdre.
- **C2 · Ajouter sans alourdir.** La comparaison devait s'intégrer sans gêner la lecture d'un indice seul.
- **C3 · Protéger la valeur des données.** Les indices sont au cœur de l'offre : l'export est plafonné par entreprise, pour que la page reste la référence.

**Objectifs à M+2 :**
- **Adoption de la comparaison : 15 % des sessions.**
- **NPS de la page : +5 points.**

\* Chiffres modifiés par souci de confidentialité.

---

## 03 · Réalisations : « Comparer en un coup d'œil »

Le titre de section porte le mot d'ordre (« Comparer en un coup d'œil ») : pas de paragraphe d'introduction.

**Train de livraisons (refonte front, livrée en deux temps), une ligne courte par point :**
1. **Discovery · Comprendre** : besoins clients et sales ; ateliers produit, métiers, dev ; benchmark concurrentiel ; prototypes testés en clientèle.
2. **Livraison 1 · Page d'accueil** : cours de l'indice ; favoris ; base 100 modifiable.
3. **Livraison 2 · Détail et comparaison** : jusqu'à 3 indices comparés ; export Excel plafonné ; base 100 dans le détail.
4. **Suivi · Écouter** : entretiens utilisateurs ; enquête NPS dans la page.

**Visuel :** animation « Après » : `wireframe-ufi-apres.html` (≈ 14,5 s, réalisée le 15/12). Accueil avec un favori, ajout d'un 2e favori, sélection de 3 indices par case à cocher, sans pastille de couleur (« Comparer » s'active à 2), comparaison (3 courbes fines et lissées bleu, orange, violet ; base 100 changée au 01/01/2023 via un calendrier, dans le détail seulement), retour accueil et export (« 3 indices exportés en Excel · 7 exports restants ce mois-ci »). Puis : *Chaque remontée terrain a trouvé sa réponse dans la nouvelle page.*

---

## 04 · Résultats : « Adoptée, pas encore fidèle »

**Objectif → réel, à M+2 :**
- Adoption de la comparaison : 15 % → **22 %**, objectif dépassé
- NPS de la page : +5 → **+2**, en dessous de l'objectif

\* Chiffres modifiés par souci de confidentialité.

**Ce que j'en retiens :** la nouvelle page plaît, et la comparaison est adoptée. Mais la page restait consultée ponctuellement, au moment d'un budget ou d'un appel d'offres. Le prochain enjeu n'était plus l'usage, mais la fréquence :
**faire revenir les utilisateurs.** (en gras, même couleur que le texte, sans surlignage)

**Prochaine piste :**
**Et si l'utilisateur était alerté quand la tendance d'un de ses indices favoris change nettement ?**
Une alerte lui donnerait une raison de revenir en dehors des moments de budget. C'est la piste que nous voulions tester ensuite, en suivant la fréquence de visite des utilisateurs qui ont des favoris.

---

## Pied de page
- Bouton : ← Retour à la bibliothèque
- Projet précédent : ← Connect · Projet suivant : Benchmarks de masse →

---

## Animations (wireframes)
- Fichiers : `wireframe-ufi-avant.html`, `wireframe-ufi-apres.html`, à placer dans `public/wireframes/` (comme ceux de Connect).
- Générateur : `maquettes/generateurs/wireframes_ufi.py` (réutilise le moteur de `wireframes.py`, même rythme : VITESSE = 0,6). Commande : `python wireframes_ufi.py <dossier>`.
- Même intégration que Connect (story 4.4) : iframe 1200 × 692 + barre Pause, lecture / pause selon la visibilité, image finale avec « réduire les animations ».
- La maquette SVG affiche une image fixe de chaque animation (option : `python gen_projet_indices.py page.svg ecrans.svg <dossier des captures .jpg>`).

## Notes de relecture (à supprimer ensuite)

**Retours de Louise appliqués**
- 2/12 : fiche produit à part ; équipe complétée, « Quand » retiré ; base 100 livrée ; « derniers changements » retiré ; « Pourquoi deux livraisons » retiré ; libellés de marge plus visibles ; prochaine piste en texte.
- 15/12 (matin) : KPIs = adoption (15 % → 22 %) et NPS (+5 → +2) ; mention « chiffres modifiés » ; courbe d'indice en fond sans légende ; « restée figée » remplacé ; « la page » au lieu de « leur page » ; titre « Les UFI, c'est quoi ? » ; « Remontées terrain » en liste simple ; pastilles numérotées de l'animation « après » retirées.
- 15/12 (midi) : phrase d'introduction au-dessus des remontées terrain ; phrase de synthèse gardée ; « faire revenir les utilisateurs » en gras (sans surlignage) ; Réalisations allégées (paragraphe du mot d'ordre retiré, points raccourcis, « améliorations à partir des retours » retiré).

**Avis sur les KPIs :** 15 % → 22 % est crédible pour une fonction nouvelle et facultative à 2 mois. Préciser en interne de quelles sessions on parle (toutes les sessions UFI, ou celles qui ouvrent le détail d'un indice). Le couple « adoption dépassée / NPS en dessous » rend le bilan nuancé et justifie le titre « Adoptée, pas encore fidèle ».

**Confidentialité :** chiffres modifiés ; vérifier encore que le nom Upply peut apparaître.
