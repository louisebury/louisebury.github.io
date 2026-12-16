# Fiche projet : Automatisation des benchmarks de masse (Smartscan)

> **Comment lire ce fichier**
> - Textes de la page, dans l'ordre d'affichage. Version 3 du 16/12/2026 (retours de Louise appliqués).
> - Même squelette que `fiche-projet-indice-prix.md`. Couleur : violet (celle du vinyle « Automatisation des benchmarks de masse »).
> - Les points à confirmer sont regroupés à la fin, pas dans les textes.

---

## En-tête

**Surtitre :** Étude de cas · Automatisation · Transport B2B

**Titre :** Automatisation des benchmarks de masse

**Accroche :**
Smartscan compare des milliers de prix de transport au marché, à partir d'un simple fichier Excel. L'outil était puissant, mais si long à préparer que les clients revenaient peu. J'ai piloté sa refonte et l'ajout des rapports récurrents, de la discovery au suivi après lancement.

**Fiche d'identité (une ligne) :**
| Entreprise | Produit | Pour | Mon rôle | Équipe |
|---|---|---|---|---|
| Upply | Smart · Smartscan | Chargeurs, transporteurs, cabinets de conseil | Product Manager | Produit : 1 PM (moi), UX design · Data : CDO · Dev : équipe de développement |

---

## 01 · Contexte : « Puissant, mais pénible »

**Fiche produit (encadré, distinct du récit)**
- Barre : Smartscan · Benchmarks de masse — le produit étudié
- Titre : **Smartscan, c'est quoi ?**
- Un benchmark compare un prix de transport à celui du marché. Smartscan le fait en masse : le client importe un fichier Excel, l'outil analyse chaque ligne et génère un rapport.
- Un outil de Smart, la solution d'Upply qui aide les professionnels du transport à négocier leurs prix.
- Volume : **100 000 lignes** (maximum par fichier) · Modes : **3 modes** (route, mer, air) · Données : **+ de 2 milliards** (de données de transport) · Format : **Excel** (à l'import et au rapport)
- Usages : appels d'offres · revues budgétaires · négociations tarifaires.

**Le point de départ.** La valeur de Smartscan se révèle dans la durée, en suivant l'évolution de ses prix. Or beaucoup de clients généraient un rapport, puis ne revenaient que rarement.

**Remontées terrain** (liste simple, losanges, filet à gauche, sans numéros)

Titre : **Ce qui décourageait les clients**

Introduction : Les retours clients et la discovery ont fait ressortir quatre freins :
- Un fichier Excel long à préparer, avec des critères stricts à respecter
- Des erreurs découvertes trop tard, une fois le rapport généré
- Une attente sans visibilité : certains croyaient à un bug et renvoyaient leur fichier
- Tout à refaire à chaque analyse, même pour suivre les mêmes lignes

*Un même constat derrière ces freins : chaque rapport coûtait trop d'efforts pour donner envie d'en refaire un.*

**Visuel :** animation « Avant ».

---

## 02 · Problématique : « Donner envie de revenir »

**La question :**
> Comment donner envie de revenir sur Smartscan, quand préparer une analyse prend déjà trop de temps ?

**En filigrane :** comment s'adapter au rythme des clients qui suivent les mêmes lignes toute l'année, comme les chargeurs et les cabinets de conseil ?

**Contraintes :**
- **C1 · Un outil déjà en place.** Les clients connaissaient Smartscan : la nouvelle expérience devait se comprendre sans effort.
- **C2 · Des volumes très lourds.** Jusqu'à 100 000 lignes par fichier : la refonte ne devait pas dégrader les performances.

**Indicateur suivi (jusqu'à M+6) :**
- **Le nombre de rapports récurrents programmés** par les clients : programmer un rapport, c'est prévoir de revenir.

---

## 03 · Réalisations : « Moins d'efforts, plus de visibilité »

**Train de livraisons (une ligne courte par point) :**
1. **Discovery · Comprendre** : besoins clients et sales ; ateliers produit, métiers, dev ; étude de la concurrence ; prototypes validés en clientèle.
2. **Livraison 1 · Le rapport unique** : modèle Excel simplifié ; erreurs signalées plus tôt ; barre de progression et statuts ; rapports triés par mode de transport ; consommation du compte en %.
3. **Livraison 2 · La récurrence** : rapport hebdomadaire ou mensuel ; même fichier, prix du marché à jour ; envoi automatique par e-mail.
4. **Suivi · Écouter** : entretiens utilisateurs ; suivi des rapports programmés.

**Zoom : des erreurs traitées plus tôt**
- **Fichier en erreur :** il est bloqué dès sa prise en charge, avec un message clair. Le client corrige et réimporte, sans attendre un rapport inutilisable.
- **Lignes en erreur :** le rapport sort quand même. Elles y sont signalées, leur nombre s'affiche sur la page, et elles ne sont pas facturées.

**Visuel :** animation « Après ». Puis : *Le client prépare son fichier une fois. Les rapports suivants arrivent dans sa boîte mail.*

---

## 04 · Résultats : « La récurrence a trouvé son public »

**À M+6** (grand chiffre seul, sans barre ni objectif) :
- **75** rapports récurrents programmés par les clients

\* Chiffres modifiés par souci de confidentialité.

**Ce que j'en retiens :** automatiser répondait à un vrai besoin, celui des clients qui suivent les mêmes lignes dans le temps. Mais la récurrence n'aide pas ceux dont les lignes changent à chaque analyse. Pour eux, l'attente est mieux expliquée, pas plus courte :
**il restait à gagner du temps de traitement.** (en gras, même couleur que le texte)

**Prochaine piste :**
**Et si un rapport volumineux était généré beaucoup plus vite ?**
C'était la question à creuser ensuite avec les équipes data et dev, pour les clients qui analysent régulièrement de nouvelles lignes.

---

## Pied de page
- Bouton : ← Retour à la bibliothèque
- Projet précédent : ← Indice de prix · Projet suivant : Checkout Picard →

---

## Animations (wireframes validés le 16/12/2026)
- `wireframe-smartscan-avant.html` (~8 s) : consultation (1 500 000 lignes consommées, 3 icônes de mode non animées, liste de rapports), clic sur « Créer un nouveau rapport » → page dédiée (templates Road EU / Road EMEA / Air / Sea, import), retour, rapport en attente en gris italique.
- `wireframe-smartscan-apres.html` (~18 s) : accueil (50 % de lignes consommées, 3 icônes de mode avec nombre, Search à gauche du CTA, colonnes Récurrence et Statut), chevron → rapports enfants (dont un « Planifié »), tiroir « Créer un rapport » (templates, import avec contrôle du fichier, récurrence hebdomadaire jeudi 08h00, envoi par mail), rapport « En cours » avec barre de progression jusqu'à 78 %.
- Pied de page discret (filet corail, texte gris). Bouton Télécharger : pastille avec texte (avant), icône seule (après). Générateur : `wireframes_smartscan.py`.

## Maquette (v3 « papier listing sombre » du 16/12/2026, validée)
- Fichiers : `maquette-projet-smartscan.svg` (page entière), `ecrans-projet-smartscan.svg` (écran par écran), générateur `gen_projet_smartscan.py` (à placer à côté de `gen_projet_indices.py`, dont il réutilise les briques).
- Libellés toujours au-dessus des blocs, texte sur 740 px, blocs larges et animations sur 860 px, 12 px minimum.
- Louise veut un décor différent de la page UFI, qui ne ressemble pas aux sites « vibe codés ». La v1 (bandeau, numéros au trait, libellés en capitales, cadres pointillés) est abandonnée.
- Univers : papier listing des imprimantes des années 80 (feuilles zébrées à bords perforés), **uniquement en version nuit** (`#171220` / `#1F1930`, liseré violet léger). Louise n'a pas aimé le papier clair ni le gros rapport simulé : retirés le 16/12. IBM Plex Mono seulement sur les listings.
- Éléments : petit listing sombre en haut (fiche d'identité sur 4 lignes + extrait d'analyse fictif de 4 lignes, option que Louise a acceptée si petit et sombre), pliure perforée entre les sections, livraison 1 = une feuille, livraison 2 = une pile, deux feuillets pour les cas d'erreur. Résultats : le « 75 » seul, sans feuilles.
- Couleur validée : violet `#8B5CF6`.

---

## Notes de relecture (à supprimer ensuite)

**Confirmé par Louise (16/12) :** les deux cas d'erreurs, le contenu de la livraison 1, l'équipe. Indicateur « lignes analysées » retiré : seul reste le nombre de rapports récurrents programmés (75 affichés, chiffre modifié ; total toutes entreprises et tous utilisateurs confondus). Pas d'objectif affiché : aucun n'avait été fixé avant le lancement.

**Confidentialité :** le lien entre abonnement et volume de lignes n'est pas publié (décision du 16/12). Les 100 000 lignes et les modes figurent sur le site public d'Upply.
