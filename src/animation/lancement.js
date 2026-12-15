/* ---------------------------------------------------------
   Story 7.5 : animation de lancement, partie 1 (vue de face)
   Référence : maquettes/animation/storyboard-lancement-vinyle.svg, images 1 à 4.

   Au clic sur un vinyle, une timeline GSAP joue la séquence, puis main.js
   affiche la page projet par son fondu habituel.

   Palier 2 : la main droite pince la tranche et la tire hors du casier (trou sombre).
   (Les paliers 1, 3 et 4 de la 7.5, sortie du disque de face et demi-tour, sont remplacés par la story 7.9.)

   Story 7.6 : animation de lancement, partie 2 (vue de dessus), storyboard images 5 à 10.
   Palier 1 : bras au repos (le raccord en fondu est remplacé par la bascule de la story 7.9).
   Palier 2 : pose du disque (l'ombre se resserre, les mains s'ouvrent), la main droite amène le bras sur le disque.
   Palier 3 : l'index appuie sur 33 (le bouton s'allume), le disque tourne, les mains sortent par le bas.
   Palier 4 : le disque grossit et glisse jusqu'à la place mesurée du disque de fond (fond-vinyle.js),
              le décor s'efface ; main.js échange alors la scène contre la page projet, sans fondu.
   Story 7.8 (storyboard v4, image 11) : pendant ce palier 4, la page projet est posée par-dessus la scène
              et son contenu remonte de 40 px en apparaissant (DUREE_MONTEE_CONTENU, DECALAGE_CONTENU).

   Story 7.9 (storyboard v4, option B) : la caméra suit le vinyle jusqu'à la platine, puis bascule en vue de dessus.
   Palier 1 : la montée (CADRE_MONTEE) ; la tranche devient la pochette, qui grossit, pincée par la main droite.
              Elle remplace, à l'aller, l'ancienne sortie du disque de face et le demi-tour (story 7.5, paliers 3 et 4).
   Palier 2 : la bascule par pliage (commencerBascule, dessinerBascule, finirBascule), sans fondu.
              Elle remplace, à l'aller, l'ancien raccord en fondu (story 7.6, palier 1).
   Palier 3 : en vue de dessus, la main gauche tient la pochette, la main droite sort le disque (sans demi-tour) ;
              la pochette est posée à gauche, les deux mains tiennent le disque, puis la pose de la 7.6 s'enchaîne.

   Story 7.7 : passer l'animation (passerAnimation) et animation de retour (jouerRetour), storyboard R1 à R5.
   Le retour a sa propre timeline ; il réutilise les éléments, les poses et les cadres de l'aller (preparerScene).
   R1 : le contenu s'efface ; on rebascule sur la scène, en vue de dessus, et le disque rétrécit jusqu'au plateau.
   R2 : la main droite ramène le bras au repos, le bouton 33 s'éteint, le disque s'arrête.
   R3 : les deux mains soulèvent le disque, puis on revient en vue de face.
   R4 : le disque rentre dans sa pochette, tenue par la main gauche.
   R5 : la pochette redevient la tranche, poussée dans le casier ; la caméra recule jusqu'à l'accueil.

   Story 7.10 (storyboard v4, R1 à R5) : le retour refait le chemin de l'aller de la 7.9 à l'envers, sans fondu.
   Palier 1 : R1, le contenu redescend (l'arrivée de la 7.8 à l'envers) ; la main droite remet le bras au repos,
              puis soulève le disque. R2, en vue de dessus : la main gauche apporte la pochette posée à sa place
              « tenue », la main droite glisse le disque dedans puis pince la pochette, la main gauche s'en va.
   Palier 2 : R3, le pliage à l'envers (commencerRepli, dessinerBascule, finirRepli), puis recadrage invisible
              à l'envers sur le cadre « montée ». La découpe a un 2e morceau (decoupeBas) : poser ou retirer
              la découpe ne fait plus sauter le bas de l'image (à l'aller non plus).
   Palier 3 : R4, la caméra redescend vers la bibliothèque, la pochette redevient la tranche ; l'index la pousse
              dans le casier pendant que la caméra recule jusqu'à l'accueil. R5 : la main s'en va par le bas.
   --------------------------------------------------------- */
import { gsap } from 'gsap'
import { insererElement } from './elements.js'
import { appliquerPose, melangerPoses } from './main-articulee.js'
import { mesurerDisqueDeFond, calerRotationFondVinyle, lireRotationFondVinyle } from '../fond-vinyle.js'

/* ---------- Réglages : modifiez ces valeurs pour changer le rythme ---------- */
// Durées en secondes (storyboard v4). Aller complet : environ 4,4 s
// (prise 0,5 + montée 0,45 + bascule 0,45 + sortie 0,5 + pochette 0,25 = 2,15 s, puis la suite de la story 7.6 : 2,25 s)
const DUREE_PRISE = 0.5 // image 1 → 2 : zoom vers la bibliothèque, la main pince et tire la tranche
const DUREE_MONTEE = 0.45 // story 7.9, image 3 : la caméra monte avec la main, la tranche devient la pochette
const DUREE_BASCULE = 0.45 // story 7.9, image 4 : pliage de la vue de face vers la vue de dessus
const DUREE_SORTIE = 0.5 // story 7.9, image 5 : la main gauche prend la pochette, la main droite sort le disque
const PART_PRISE_SORTIE = 0.4 // part de DUREE_SORTIE où les mains prennent place ; le reste = le disque glisse dehors
const DUREE_POCHETTE_POSEE = 0.25 // story 7.9, image 6 : la pochette est posée à gauche, les deux mains tiennent le disque
const PART_POCHETTE_MAIN = 0.6 // part de DUREE_POCHETTE_POSEE où la main gauche pose la pochette ; le reste = elle revient au disque
const ASSOMBRISSEMENT_FACE = 0.55 // la façade s'assombrit en s'éloignant (0 = pas du tout, 1 = noir)
const ASSOMBRISSEMENT_DESSUS = 0.45 // le dessus du meuble, sombre au début, s'éclaire en s'ouvrant
// Story 7.6, durées du storyboard v4 (pose 0,35 / bras 0,5 / 33 0,3 / mains 0,4 / page projet 0,7 s)
const DUREE_POSE = 0.35 // image 5 → 6 : le disque se pose, les mains s'ouvrent
const DUREE_BRAS = 0.5 // image 6 → 7 : la main droite amène le bras sur le disque
const DUREE_33 = 0.3 // image 7 → 8 : l'index appuie sur 33, le disque se met à tourner
const DUREE_MAINS = 0.4 // image 8 → 9 : les mains sortent par le bas
const CHEVAUCHEMENT_MAINS = 0 // les mains commencent à sortir avant la fin de l'étape « 33 » (0 = juste après, comme le storyboard v4)
const DUREE_ARRIVEE = 0.7 // image 9 → 10 : le disque grossit et glisse à sa place de fond
// Story 7.8 (storyboard v4, image 11) : pendant l'arrivée, le contenu de la page projet remonte en apparaissant
const DUREE_MONTEE_CONTENU = 0.7 // durée de la remontée (même départ que le disque)
const DECALAGE_CONTENU = 40 // en pixels : le contenu part de 40 px plus bas que sa place
// Story 7.10 : le retour v4 (storyboard v4, R1 à R5), le chemin de l'aller à l'envers. Retour complet ≈ 2,15 s
const DUREE_R1 = 0.35 // fin de lecture : le contenu redescend ; la main droite remet le bras au repos, puis soulève le disque
const PART_R1_DISQUE = 0.5 // part de R1 où le disque revient sur le plateau (le contenu, lui, descend pendant tout R1)
const PART_R1_BRAS = 0.6 // part de R1 où la main droite ramène le bras (approche + rotation) ; le reste = elle soulève le disque
const DUREE_R2 = 0.5 // le disque rentre dans la pochette, en vue de dessus
const PART_R2_PRISE = 0.25 // part de R2 où la main gauche va prendre la pochette posée…
const PART_R2_APPORT = 0.3 // … puis l'apporte à sa place « tenue »…
const PART_R2_GLISSE = 0.25 // … puis la main droite glisse le disque dedans ; le reste = elle pince la pochette, la main gauche s'en va
const DUREE_R3 = 0.45 // bascule en vue de face : le pliage de l'aller à l'envers (même durée que DUREE_BASCULE)
const DUREE_R4 = 0.55 // rangement et dézoom : la pochette redevient la tranche, l'index la pousse dans le casier
const PART_R4_DESCENTE = 0.45 // part de R4 où la caméra redescend et la pochette redevient la tranche ; le reste = la poussée
const PART_R4_POINTE = 0.4 // part de la poussée où la main passe de « pince » à « pointe » ; le reste = la tranche rentre
const DUREE_R5 = 0.3 // la main s'en va par le bas : la bibliothèque est là, vinyle rangé
// PROVISOIRE (story 7.10, paliers 1 à 3) : le retour se fige à la fin de cette image, pour l'observer.
// « Passer », Échap ou un clic ramènent alors à la bibliothèque. null = le retour se joue jusqu'au bout.
const ARRET_RETOUR = null
const RALENTI = 1 // 1 = vitesse normale ; 0.25 = 4 fois plus lent (pratique pour observer)

// Cadres de la caméra = le viewBox du SVG de la scène : [x, y, largeur, hauteur]
// Ils ont tous le rapport 1,6 de la scène (1440 / 900) : le zoom ne déforme rien.
const CADRE_ACCUEIL = [0, 0, 1440, 900]
const CADRE_PRISE = [250, 370, 600, 375]
const CADRE_SORTIE = [380, 330, 560, 350]
const CADRE_DEMI_TOUR = [575, 330, 330, 206]
// Story 7.9 : le cadre « montée » (storyboard v4, image 3). La platine y a la même largeur à l'écran
// que dans la vue de dessus, et le bord avant du meuble (y = 540) est à 65 % de la hauteur.
const CADRE_MONTEE = [485, 349, 470, 294]
// Story 7.6 : le cadre de la vue de dessus, en coordonnées de vue-dessus.svg (storyboard, images 5 à 9)
const CADRE_DESSUS = [80, 40, 1360, 850]

// Image 2 : la prise de la tranche
const PART_APPROCHE = 0.6 // part de DUREE_PRISE où la main arrive et se ferme ; le reste = le tirage
const TIRAGE = 46 // de combien la tranche monte hors du casier (storyboard : y 570 → 524)
const DEPART_MAIN = 150 // la main droite arrive d'en bas : elle part 150 unités plus bas que sa place

// Story 7.9, image 3 (montée) : la pochette tenue, en PIXELS de l'écran (1440 × 900), recopiée de storyboard_v4.py.
// C'est le point d'ancrage de la bascule : la pochette restera à cette place et à cette taille à l'écran.
const ECRAN_POCHETTE = { cx: 560, cy: 380, cote: 586 }
// La main droite pince le bord droit de la pochette : 4 unités à droite du bord, 18 % du côté au-dessus du centre
const MAIN_POCHETTE_MONTEE = { ecart: 4, hauteur: 0.18, echelle: 0.26, angle: -75 }

// Story 7.6, image 7 : le bras de lecture
const PART_APPROCHE_BRAS = 0.35 // part de DUREE_BRAS où la main va pincer la tête du bras ; le reste = la rotation

/* ---------- Le reste du fichier n'a pas besoin d'être modifié ---------- */
// Story 7.8 : temps (en secondes) que met la main animée à entrer dans l'image.
// main.js s'en sert pour effacer la main-curseur au même rythme (elle « passe le relais »).
export const DUREE_RELAIS_MAIN = (DUREE_PRISE * PART_APPROCHE) / RALENTI
const SVG = 'http://www.w3.org/2000/svg'
const PIVOT_MAIN = '110 130' // point autour duquel une main tourne (voir poses-main.json)

// Placement de la main droite par rapport au coin haut-gauche de la tranche, recopié du storyboard (image 2) :
// la main est à (440.9, 496.3) quand la tranche est à (444, 524), réduite à 30 %, penchée de -10°.
const MAIN_PINCE = { dx: -3.1, dy: -27.7, echelle: 0.3, angle: -10 }
// Story 7.10, R4 (storyboard v4) : l'index pousse la tranche dans le casier. Le bout de l'index est à 2 unités
// du bord gauche et 6 sous le haut de la tranche ; main réduite à 30 %, penchée de -6°.
const INDEX_SUR_TRANCHE = { dx: 2, dy: 6 }
const MAIN_POUSSE = { echelle: 0.3, angle: -6 }
const PRISE_POINTE = { x: 80.9, y: 26.1 } // bout de l'index en pose « pointe » (mains.py, point_prise)

// Images 3 et 4 de l'ancien storyboard (vue de face). Depuis la story 7.9, elles ne servent plus qu'au retour
// (R3 à R5), jusqu'à la story 7.10. De même pour CADRE_SORTIE et DISQUE_RENTRE.
// Image 3, recopiée du storyboard (coordonnées de la scène)
const IMAGE_3 = {
  pochette: { x: 470, y: 360, l: 104, h: 104 }, // de face, carrée
  disque: { cx: 574, cy: 412, rayon: 48 }, // à moitié sorti, vers la droite
  // Main gauche : c'est une main droite retournée (miroir autour de la ligne verticale x = miroir)
  mainGauche: { miroir: 476, x: 459.9, y: 368.6, echelle: 0.27, angle: -60 },
  mainDroite: { x: 601, y: 383.2, echelle: 0.27, angle: -70 },
}
// Image 4, recopiée du storyboard : la pochette est posée contre la platine,
// le disque est tenu par les deux mains, une de chaque côté
const IMAGE_4 = {
  pochette: { x: 560, y: 452, l: 64, h: 64, angle: -6, opacite: 0.95 },
  disque: { cx: 720, cy: 430, rayon: 54 },
  mainGauche: { miroir: 678, x: 660.4, y: 398.1, echelle: 0.25, angle: -70 },
  mainDroite: { x: 744.4, y: 402.1, echelle: 0.25, angle: -70 },
}
// Au début de la sortie, le disque est caché dans la pochette : son centre est celui de la pochette
const DISQUE_RENTRE = { cx: IMAGE_3.pochette.x + IMAGE_3.pochette.l / 2, cy: IMAGE_3.disque.cy }
const RAYON_DISQUE_SVG = 196 // rayon du disque dans disque.svg
const COTE_POCHETTE_SVG = 200 // côté de la pochette dans pochette.svg

/* Story 7.6 : la vue de dessus.
   On ne bouge pas la caméra : la vue de dessus est réduite et posée dans le cadre de l'image 4.
   Les valeurs ci-dessous sont recopiées du storyboard, en coordonnées de vue-dessus.svg ;
   les fonctions versSceneX / versSceneY les convertissent en coordonnées de la scène. */
const K_DESSUS = CADRE_DEMI_TOUR[2] / CADRE_DESSUS[2] // 330 / 1360 : 1 unité de la vue de dessus = 0,24 unité de la scène
const versSceneX = (x) => CADRE_DEMI_TOUR[0] + (x - CADRE_DESSUS[0]) * K_DESSUS
const versSceneY = (y) => CADRE_DEMI_TOUR[1] + (y - CADRE_DESSUS[1]) * K_DESSUS
// Une main du storyboard (vue de dessus) → la même main en coordonnées de la scène
const mainVersScene = ({ x, y, echelle, angle, miroir }) => ({
  x: versSceneX(x),
  y: versSceneY(y),
  echelle: echelle * K_DESSUS,
  angle,
  ...(miroir === undefined ? {} : { miroir: versSceneX(miroir) }), // seulement pour une main gauche
})
// Image 6 : le disque est posé sur le plateau, les mains ouvertes s'écartent
const IMAGE_6 = {
  disque: { cx: 720, cy: 450, rayon: 227.5 },
  mainGauche: { miroir: 452.5, x: 407.3, y: 491.7, echelle: 0.72, angle: -55 },
  mainDroite: { x: 942.3, y: 481.7, echelle: 0.72, angle: -55 },
}
// L'ombre du disque, décalée vers le bas à droite : loin quand le disque est en l'air (image 5),
// resserrée quand il est posé (image 6). dx, dy en unités de la vue de dessus ; taille = part du rayon du disque.
const OMBRE_EN_L_AIR = { dx: 40, dy: 60, taille: 0.89, opacite: 0.5 }
const OMBRE_POSEE = { dx: 6, dy: 8, taille: 1, opacite: 0.4 }
const FLOU_OMBRE = 14 // flou de l'ombre (unités de la vue de dessus)
// Le bras de lecture : pivot et tête (cellule), en coordonnées de la platine (vue-dessus.svg)
const PLATINE = { x: 420, y: 175, echelle: 1.25 } // place de la platine dans la vue de dessus
const PIVOT_BRAS = { x: 480, y: 86 }
const TETE_BRAS = { x: 352, y: 303 } // centre de la cellule, quand le bras est à 0°
const ANGLE_BRAS_REPOS = -30
const ANGLE_BRAS_POSE = 0
// La main droite qui pince la tête du bras (image 7 : échelle 0,7, penchée de -10° quand le bras est à 0°).
// Elle tourne avec le bras : son angle = ANGLE_MAIN_BRAS + l'angle du bras.
const ECHELLE_MAIN_BRAS = 0.7
const ANGLE_MAIN_BRAS = -10
const PRISE_PINCE = { x: 38.9, y: 112.9 } // point entre l'index et le pouce en pose « pince » (mains.py, point_prise)
// Image 8 : l'index de la main droite appuie sur « 33 » (bout de l'index sur le bouton, en 976, 656)
const IMAGE_8_MAIN_DROITE = { x: 934.9, y: 636.7, echelle: 0.62, angle: -8 }
const PART_APPROCHE_33 = 0.6 // part de DUREE_33 où la main va jusqu'au bouton ; l'appui a lieu à la fin de cette part
const BOUTON_33 = { cx: 445, cy: 388, halo: 27.2 } // centre du bouton et rayon du halo, en coordonnées de la platine
const COULEUR_BOUTON = '#FF4FA0' // le bouton allumé (rose, comme le néon de la platine)
const DEMARRAGE_DISQUE = 0.4 // secondes pour que le disque atteigne sa vitesse (comme une vraie platine)
const DUREE_TOUR = 1.8 // secondes pour un tour (33 tours par minute), comme le disque de fond (fond-vinyle.js)
// Image 9 : les mains sortent par le bas (le storyboard les montre à mi-chemin, à moitié effacées)
const IMAGE_9 = {
  mainGauche: { miroir: 360, x: 277.3, y: 739.7, echelle: 0.7, angle: 20 },
  mainDroite: { x: 1017.3, y: 729.7, echelle: 0.7, angle: 20 },
}
const DESCENTE_MAINS = 250 // les mains finissent 250 unités (vue de dessus) plus bas que l'image 9 : hors du cadre
// Le disque posé sur le plateau (image 6), en coordonnées de la scène
const DISQUE_POSE = {
  cx: versSceneX(IMAGE_6.disque.cx),
  cy: versSceneY(IMAGE_6.disque.cy),
  rayon: IMAGE_6.disque.rayon * K_DESSUS,
}
// Une main de l'image 9, descendue hors du cadre et effacée (fin de l'aller, début du retour)
const mainHorsCadre = (image) => ({ ...mainVersScene({ ...image, y: image.y + DESCENTE_MAINS }), opacite: 0 })

// Place une main pour que son point de prise tombe sur (px, py). Par défaut, pose « pince » (entre l'index et le pouce).
// Même calcul que main() dans storyboard.py : la main tourne autour de son point (110, 130), puis on la décale.
function mainSurPoint(px, py, echelle, angle, prise = PRISE_PINCE) {
  const m = (angle * Math.PI) / 180
  const dx = prise.x - 110
  const dy = prise.y - 130
  const priseX = 110 + dx * Math.cos(m) - dy * Math.sin(m)
  const priseY = 130 + dx * Math.sin(m) + dy * Math.cos(m)
  return { x: px - echelle * priseX, y: py - echelle * priseY, echelle, angle }
}

// Story 7.9 : la pochette et la main de l'image « montée », converties des pixels de l'écran en coordonnées de la scène.
// Dans le cadre « montée », 1 unité de la scène = 1440 / 470 ≈ 3,06 pixels de l'écran.
const K_MONTEE = 1440 / CADRE_MONTEE[2]
const COTE_POCHETTE_MONTEE = ECRAN_POCHETTE.cote / K_MONTEE
const POCHETTE_MONTEE = {
  x: CADRE_MONTEE[0] + ECRAN_POCHETTE.cx / K_MONTEE - COTE_POCHETTE_MONTEE / 2,
  y: CADRE_MONTEE[1] + ECRAN_POCHETTE.cy / K_MONTEE - COTE_POCHETTE_MONTEE / 2,
  l: COTE_POCHETTE_MONTEE,
  h: COTE_POCHETTE_MONTEE,
}
const MAIN_DROITE_MONTEE = mainSurPoint(
  POCHETTE_MONTEE.x + POCHETTE_MONTEE.l + MAIN_POCHETTE_MONTEE.ecart,
  POCHETTE_MONTEE.y + POCHETTE_MONTEE.h * (0.5 - MAIN_POCHETTE_MONTEE.hauteur),
  MAIN_POCHETTE_MONTEE.echelle,
  MAIN_POCHETTE_MONTEE.angle
)

/* Story 7.9, image 4 : la bascule par pliage (option A, « recadrage invisible »).
   Au premier instant de la bascule, la caméra saute du cadre « montée » au cadre « demi-tour »
   (celui où la vue de dessus est placée depuis la 7.6), et la vue de face est agrandie d'autant :
   à l'écran, rien ne bouge. RECADRAGE est cette correction : elle amène le cadre « montée » sur le cadre « demi-tour ». */
const K_RECADRAGE = CADRE_DEMI_TOUR[2] / CADRE_MONTEE[2] // 330 / 470
const versDemiTourX = (x) => CADRE_DEMI_TOUR[0] + (x - CADRE_MONTEE[0]) * K_RECADRAGE
const versDemiTourY = (y) => CADRE_DEMI_TOUR[1] + (y - CADRE_MONTEE[1]) * K_RECADRAGE
// Story 7.10 : le même calcul à l'envers (cadre « demi-tour » → cadre « montée »), pour la fin du repli
const versMonteeX = (x) => CADRE_MONTEE[0] + (x - CADRE_DEMI_TOUR[0]) / K_RECADRAGE
const versMonteeY = (y) => CADRE_MONTEE[1] + (y - CADRE_DEMI_TOUR[1]) / K_RECADRAGE
const RECADRAGE = `translate(${CADRE_DEMI_TOUR[0]} ${CADRE_DEMI_TOUR[1]}) scale(${K_RECADRAGE}) translate(${-CADRE_MONTEE[0]} ${-CADRE_MONTEE[1]})`
// Le pivot du pliage = le bord avant du dessus du meuble : y = 540 de face, y = 830 dans vue-dessus.svg.
const BORD_FACE = 540
const BORD_DESSUS = 830
const DEBORD_DESSUS = 8 // on garde 8 unités sous le bord de la vue de dessus : la lueur de son néon lavande
// Où est le pivot dans la scène (caméra sur le cadre « demi-tour ») au début et à la fin du pliage.
// Au début, c'est le bord vu de face (≈ 65 % de la hauteur de l'écran) ; à la fin, le bord vu de dessus (≈ 93 %).
const PIVOT_DEPART = versDemiTourY(BORD_FACE)
const PIVOT_ARRIVEE = versSceneY(BORD_DESSUS)
// Story 7.10 : la pochette et la main droite qui la pince, telles qu'au début de la bascule de l'aller
// (celles de la montée, converties par le recadrage). Le retour les y ramène à la fin de R2, avant de replier.
const POCHETTE_BASCULE = {
  x: versDemiTourX(POCHETTE_MONTEE.x),
  y: versDemiTourY(POCHETTE_MONTEE.y),
  l: POCHETTE_MONTEE.l * K_RECADRAGE,
  h: POCHETTE_MONTEE.h * K_RECADRAGE,
}
const MAIN_DROITE_BASCULE = {
  x: versDemiTourX(MAIN_DROITE_MONTEE.x),
  y: versDemiTourY(MAIN_DROITE_MONTEE.y),
  echelle: MAIN_DROITE_MONTEE.echelle * K_RECADRAGE,
  angle: MAIN_DROITE_MONTEE.angle,
}

/* Story 7.9, images 5 et 6 : la sortie du disque et la pochette posée, en vue de dessus.
   Valeurs recopiées de storyboard_v4.py (f_ouverture) et storyboard.py (f_dessus_tenu), en coordonnées de vue-dessus.svg ;
   mainTient les convertit en coordonnées de la scène. */
const PRISE_TIENT = { x: 83.7, y: 97.6 } // point entre le majeur et le pouce en pose « tient » (mains.py, point_prise)
const MAIN_TIENT = { echelle: 0.75, angle: -70 }
// Une main en pose « tient », dont le point de prise tombe sur (px, py) de la vue de dessus.
// Une main gauche = une main droite retournée autour de la ligne verticale qui passe par ce point.
const mainTient = (px, py, gauche = false) =>
  mainVersScene({
    ...mainSurPoint(px, py, MAIN_TIENT.echelle, MAIN_TIENT.angle, PRISE_TIENT),
    ...(gauche ? { miroir: px } : {}),
  })
// La pochette tenue, à la fin de la bascule (même place à l'écran que pendant la montée)
const K_ECRAN_DESSUS = 1440 / CADRE_DESSUS[2] // pixels de l'écran par unité de la vue de dessus
const POCHETTE_TENUE = {
  cx: CADRE_DESSUS[0] + ECRAN_POCHETTE.cx / K_ECRAN_DESSUS,
  cy: CADRE_DESSUS[1] + ECRAN_POCHETTE.cy / K_ECRAN_DESSUS,
  cote: ECRAN_POCHETTE.cote / K_ECRAN_DESSUS,
}
const RAYON_DISQUE_TENU = IMAGE_6.disque.rayon * 1.12 // en l'air, le disque paraît 12 % plus grand que posé
const SORTIE_DISQUE = 0.42 // de combien le disque sort de la pochette, en part du côté de la pochette
// Image 5 : main gauche sur le bord gauche de la pochette ; main droite sur le bord droit du disque
const IMAGE_5_SORTIE = {
  mainGauche: mainTient(POCHETTE_TENUE.cx - POCHETTE_TENUE.cote / 2 - 6, POCHETTE_TENUE.cy + 30, true),
  // le disque encore dans la pochette, puis sorti vers la droite
  disqueDedans: { cx: POCHETTE_TENUE.cx, cy: POCHETTE_TENUE.cy },
  disqueSorti: { cx: POCHETTE_TENUE.cx + SORTIE_DISQUE * POCHETTE_TENUE.cote, cy: POCHETTE_TENUE.cy },
}
const mainDroiteSurDisque = ({ cx, cy }) => mainTient(cx + RAYON_DISQUE_TENU - 6, cy + 30)
// La main gauche arrive d'en bas à gauche : elle part de 80 unités plus loin, transparente
const DEPART_MAIN_GAUCHE = { ...mainTient(POCHETTE_TENUE.cx - POCHETTE_TENUE.cote / 2 - 66, POCHETTE_TENUE.cy + 110, true), opacite: 0 }
// Image 6 : la pochette posée à gauche (comme #pochette-posee dans vue-dessus.svg : carré de 300, penché de -10°)
const POCHETTE_POSEE = { x: 40, y: 420, cote: 300, angle: -10 }
// La même, en coordonnées de la scène (la « boîte » de la pochette mobile) : l'aller l'y pose, le retour l'y reprend
const POCHETTE_POSEE_SCENE = {
  x: versSceneX(POCHETTE_POSEE.x),
  y: versSceneY(POCHETTE_POSEE.y),
  l: POCHETTE_POSEE.cote * K_DESSUS,
  h: POCHETTE_POSEE.cote * K_DESSUS,
  angle: POCHETTE_POSEE.angle,
}
// La main gauche, au moment où elle lâche la pochette : sur son bord gauche (tourné de -10° avec elle)
const MAIN_GAUCHE_POCHETTE_POSEE = (() => {
  const a = (POCHETTE_POSEE.angle * Math.PI) / 180
  const centreX = POCHETTE_POSEE.x + POCHETTE_POSEE.cote / 2
  const centreY = POCHETTE_POSEE.y + POCHETTE_POSEE.cote / 2
  const dx = -POCHETTE_POSEE.cote / 2 // le milieu du bord gauche, avant rotation
  return mainTient(centreX + dx * Math.cos(a) - 6, centreY + dx * Math.sin(a) + 30, true)
})()
// Image 6 (storyboard : f_dessus_tenu) : le disque au-dessus du plateau, tenu par les deux mains
const IMAGE_6_TENU = {
  disque: { cx: 720, cy: 440 },
  mainGauche: mainTient(720 - RAYON_DISQUE_TENU + 4, 470, true),
  mainDroite: mainTient(720 + RAYON_DISQUE_TENU - 4, 480),
}
// Un disque de la vue de dessus (centre) → le même en coordonnées de la scène, avec le rayon « en l'air »
const disqueTenuVersScene = ({ cx, cy }) => ({ cx: versSceneX(cx), cy: versSceneY(cy), rayon: RAYON_DISQUE_TENU * K_DESSUS })

const reduireAnimations = window.matchMedia('(prefers-reduced-motion: reduce)')
const ecranLarge = window.matchMedia('(min-width: 768px)') // story 7.7 : sous 768 px, pas d'animation
let timeline = null // l'animation en cours (null = aucune)
let terminerAnimation = null // story 7.7 : la fonction qui tient la promesse de l'animation en cours
let calque = null // le groupe <g> qui contient tout ce que l'animation ajoute à la scène
let vinyleCache = null // le vinyle d'origine, caché pendant l'animation
let rotationDisque = null // story 7.6 : la fonction qui fait tourner l'étiquette à chaque image (null = arrêtée)
let transformsFace = null // story 7.9 : les éléments du décor pliés par la bascule, avec leur transform d'origine

// Vrai si l'animation peut se jouer (sinon main.js fait un simple fondu)
// (story 7.7 : ni avec « réduire les animations », ni sur un écran de moins de 768 px)
export function lancementPossible() {
  return !reduireAnimations.matches && ecranLarge.matches
}

/**
 * Story 7.7 : « Passer ». Arrête l'animation en cours et la déclare finie tout de suite.
 * La promesse de jouerLancement est tenue avec { passee: true } : main.js affiche alors
 * la page projet par un simple fondu (le disque de fond tourne déjà, il n'y a rien à raccorder).
 * Le décor de l'animation est nettoyé ensuite par reinitialiserLancement, comme d'habitude.
 * Appeler cette fonction sans animation en cours ne fait rien.
 */
export function passerAnimation() {
  if (!timeline) return
  timeline.kill() // la timeline s'arrête net, sans jouer la suite
  timeline = null
  const terminer = terminerAnimation
  terminerAnimation = null
  if (terminer) terminer({ passee: true })
}

// Vrai pendant l'animation : main.js ignore alors les nouveaux clics
export function lancementEnCours() {
  return timeline !== null
}

// Transforme un tableau [x, y, l, h] en objet que GSAP sait animer
const enObjet = ([x, y, largeur, hauteur]) => ({ x, y, largeur, hauteur })

// Crée un élément SVG avec ses attributs, par exemple creer('rect', { x: 0, y: 0 })
function creer(nom, attributs = {}) {
  const element = document.createElementNS(SVG, nom)
  Object.entries(attributs).forEach(([cle, valeur]) => element.setAttribute(cle, valeur))
  return element
}

/**
 * Une main « en deux couches » : le dos (paume + 4 doigts) et le pouce, séparés.
 * On peut ainsi glisser un objet entre les deux : doigts derrière, pouce devant.
 * On colle main.svg, on garde ses deux groupes « main-tenue », et on jette le reste.
 * Chaque couche est enveloppée dans un <g> qu'on déplace avec un transform.
 */
function creerMainEnDeuxCouches(prefixe) {
  const svg = insererElement('main', calque, prefixe)
  const couches = ['main-tenue-arriere', 'main-tenue-pouce'].map((nom) => {
    const enveloppe = creer('g', { class: 'main-lancement' })
    enveloppe.append(svg.querySelector(`#${prefixe}-${nom}`)) // déplace le groupe hors du <svg>
    return enveloppe
  })
  svg.remove()
  return { dos: couches[0], pouce: couches[1] }
}

// Colle pochette.svg ou disque.svg dans un <g> qu'on pourra déplacer et agrandir
function creerElementMobile(nom, prefixe) {
  const svg = insererElement(nom, calque, prefixe)
  svg.setAttribute('overflow', 'visible') // le contour du bord ne doit pas être coupé
  const enveloppe = creer('g')
  enveloppe.append(svg)
  return enveloppe
}

// Copie de la tranche du vinyle, sans ses halos ni ses attributs de lien : elle peut bouger librement
function copierTranche(vinyle) {
  const tranche = vinyle.cloneNode(true)
  ;['id', 'class', 'tabindex', 'role', 'aria-label', 'style'].forEach((nom) => tranche.removeAttribute(nom))
  // Les halos = les rectangles colorés transparents ; on garde le rectangle plein et le reflet blanc
  tranche.querySelectorAll('rect[fill-opacity]').forEach((rect) => {
    if (rect.getAttribute('fill').toUpperCase() !== '#FFFFFF') rect.remove()
  })
  return tranche
}

/**
 * Prépare tout ce que les animations ajoutent à la scène (aller et retour) :
 * mains, disque, tranche, pochette, vue de dessus, bras, bouton 33, ombre, voile.
 * Renvoie les éléments, les nombres que GSAP anime et les fonctions qui les recopient dans le dessin.
 * - svgScene : le <svg> du décor de l'accueil
 * - vinyle : le groupe .vinyle-cliquable (sa tranche donne la position et la couleur)
 */
function preparerScene(svgScene, vinyle) {
  /* ====== 1. Préparer les éléments ====== */
  calque = creer('g', { id: 'calque-lancement', 'aria-hidden': 'true', 'pointer-events': 'none' })
  // La couleur du vinyle cliqué : pochette et étiquette du disque la lisent dans --couleur-vinyle
  calque.style.setProperty('--couleur-vinyle', vinyle.style.getPropertyValue('--couleur-vinyle'))
  svgScene.append(calque) // en dernier dans la scène : par-dessus le décor

  // La tranche d'origine : son rectangle plein donne la position et la taille
  const plein = vinyle.querySelector('rect:not([fill-opacity])')
  const tx = Number(plein.getAttribute('x'))
  const ty = Number(plein.getAttribute('y'))
  const tl = Number(plein.getAttribute('width'))
  const th = Number(plein.getAttribute('height'))

  const trou = creer('rect', { x: tx, y: ty, width: tl, height: th, fill: '#0B0814' }) // couleur du storyboard
  const mainGauche = creerMainEnDeuxCouches('main-gauche')
  const mainDroite = creerMainEnDeuxCouches('main-droite')
  const disque = creerElementMobile('disque', 'disque-lancement')
  const tranche = copierTranche(vinyle)
  const pochette = creerElementMobile('pochette', 'pochette-lancement')

  // Story 7.6 : la vue de dessus, cachée jusqu'au raccord.
  // On ne déplace pas la caméra (le décor de la bibliothèque sauterait pendant le fondu) :
  // c'est la vue de dessus qu'on place pour que son cadre remplisse exactement le cadre actuel.
  // translate(-80 -40) amène le coin du cadre en (0, 0), scale le réduit, translate(575 330) le pose.
  const placementDessus = `translate(${CADRE_DEMI_TOUR[0]} ${CADRE_DEMI_TOUR[1]}) scale(${K_DESSUS}) translate(${-CADRE_DESSUS[0]} ${-CADRE_DESSUS[1]})`
  const vueDessus = creer('g', { transform: placementDessus, opacity: 0 })
  calque.append(vueDessus)
  insererElement('vue-dessus', vueDessus, 'vue-dessus')

  // Le bras de lecture doit passer AU-DESSUS du disque posé : on le sort de la vue de dessus
  // et on le met dans son propre calque, placé de la même façon.
  const calqueBras = creer('g', { transform: placementDessus, opacity: 0 })
  calqueBras.append(vueDessus.querySelector('#vue-dessus-bras-platine-place'))
  const bras = calqueBras.querySelector('#vue-dessus-bras-platine')

  // Le bouton « 33 » (1er rectangle du sélecteur) et son halo, ajouté dans la platine, éteint au départ
  const bouton33 = vueDessus.querySelector('#vue-dessus-selecteur-rpm rect')
  const haloBouton = creer('circle', {
    cx: BOUTON_33.cx,
    cy: BOUTON_33.cy,
    r: BOUTON_33.halo,
    fill: 'none',
    stroke: COULEUR_BOUTON,
    'stroke-width': 2.4,
    opacity: 0,
  })
  vueDessus.querySelector('#vue-dessus-platine-dessus').append(haloBouton)

  // L'ombre du disque : un cercle noir flouté (le flou est un « filtre » SVG, défini une fois dans <defs>)
  const defs = creer('defs')
  const filtre = creer('filter', { id: 'flou-ombre-lancement', x: '-30%', y: '-30%', width: '160%', height: '160%' })
  filtre.append(creer('feGaussianBlur', { stdDeviation: FLOU_OMBRE * K_DESSUS }))
  defs.append(filtre)
  const ombre = creer('circle', { fill: '#000', filter: 'url(#flou-ombre-lancement)', opacity: 0 })

  // Story 7.9 : les calques de la bascule.
  // 1. Le trou du casier fait partie de la vue de face : il est rangé avec un voile noir (la façade qui s'assombrit),
  //    dans un groupe qui se plie comme le décor. Le voile couvre tout ce qui est sous le bord (y > 540).
  const ombreFace = creer('rect', { x: -20000, y: BORD_FACE, width: 40000, height: 20000, fill: '#000', opacity: 0 })
  const pliFace = creer('g')
  pliFace.append(trou, ombreFace)
  // 2. Pendant le pliage, la vue de dessus ne montre que ce qui est au-dessus de son bord (y ≤ 830) :
  //    une « découpe » (clipPath), dans les coordonnées de vue-dessus.svg, qu'on n'active que pendant la bascule.
  const decoupe = creer('clipPath', { id: 'decoupe-bascule', clipPathUnits: 'userSpaceOnUse' })
  decoupe.append(creer('rect', { x: -20000, y: -20000, width: 40000, height: 20000 + BORD_DESSUS + DEBORD_DESSUS }))
  // Story 7.10 : un 2e morceau de découpe, SOUS la façade repliée (voir dessinerBascule). Vue de dessus entière
  // (pli = 1), il rejoint le 1er : rien n'est découpé, donc pas de saut quand la découpe est posée ou retirée.
  const decoupeBas = creer('rect', { x: -20000, y: 20000, width: 40000, height: 20000 })
  decoupe.append(decoupeBas)
  defs.append(decoupe)
  // 3. Un voile noir sur le dessus du meuble : sombre au début du pliage, il s'éclaire en s'ouvrant
  const ombreDessus = creer('rect', { x: -20000, y: -20000, width: 40000, height: 20000 + BORD_DESSUS, fill: '#000', opacity: 0 })
  vueDessus.append(ombreDessus)

  // Palier 4 : un voile de la couleur du fond de la page, très grand (il déborde de tous les côtés),
  // qui recouvre peu à peu le décor. À la fin, seul le disque reste visible, comme sur la page projet.
  const voile = creer('rect', { x: -20000, y: -20000, width: 40000, height: 40000, opacity: 0 })
  voile.style.fill = 'var(--fond, #0B0B12)'

  // Ordre d'empilement, du fond vers l'avant :
  // trou, vue de dessus, ombre, voile, doigts des deux mains, disque, bras de lecture, tranche et pochette, pouces des deux mains.
  // Les doigts passent donc derrière la pochette et le disque, les pouces devant.
  // La vue de dessus est sous les mains et le disque : ils restent visibles pendant le raccord.
  calque.append(defs, pliFace, vueDessus, ombre, voile, mainGauche.dos, mainDroite.dos, disque, calqueBras, tranche, pochette, mainGauche.pouce, mainDroite.pouce)

  // Le vrai vinyle est caché : c'est la copie qui bouge (il est réaffiché à la remise à zéro)
  vinyleCache = vinyle
  vinyle.style.visibility = 'hidden'

  /* ====== 2. Ce que GSAP anime : de simples nombres, recopiés dans le dessin à chaque image ====== */
  // La caméra
  const camera = enObjet(CADRE_ACCUEIL)
  const dessinerCamera = () =>
    svgScene.setAttribute('viewBox', `${camera.x} ${camera.y} ${camera.largeur} ${camera.hauteur}`)

  // La « boîte » de la tranche puis de la pochette : position, taille, et fondu de l'une vers l'autre.
  // La tranche (vue de profil) s'élargit en pochette (vue de face) : on croirait qu'elle pivote.
  // fondu : 0 = tranche, 1 = pochette ; angle : inclinaison en degrés, autour du centre de la boîte
  const boite = { x: tx, y: ty, l: tl, h: th, fondu: 0, angle: 0, opacite: 1 }
  const dessinerBoite = () => {
    const rotation = `rotate(${boite.angle} ${boite.x + boite.l / 2} ${boite.y + boite.h / 2}) `
    // La tranche est étirée pour remplir la boîte, puis s'efface vite (dans le premier tiers du fondu)
    tranche.setAttribute('transform', `${rotation}translate(${boite.x} ${boite.y}) scale(${boite.l / tl} ${boite.h / th}) translate(${-tx} ${-ty})`)
    tranche.setAttribute('opacity', Math.max(0, 1 - boite.fondu * 3))
    pochette.setAttribute('transform', `${rotation}translate(${boite.x} ${boite.y}) scale(${boite.l / COTE_POCHETTE_SVG} ${boite.h / COTE_POCHETTE_SVG})`)
    pochette.setAttribute('opacity', boite.fondu * boite.opacite)
  }

  // Le disque : son centre et son rayon (caché tant qu'il est dans la pochette)
  const rond = { cx: DISQUE_RENTRE.cx, cy: DISQUE_RENTRE.cy, rayon: IMAGE_3.disque.rayon, opacite: 0 }
  const dessinerDisque = () => {
    const echelle = rond.rayon / RAYON_DISQUE_SVG
    // disque.svg a son centre en (200, 200) : on le ramène en (0, 0), on le réduit, puis on le place
    disque.setAttribute('transform', `translate(${rond.cx} ${rond.cy}) scale(${echelle}) translate(-200 -200)`)
    disque.setAttribute('opacity', rond.opacite)
    // Story 7.6 : l'ombre suit le disque (décalage en unités de la vue de dessus, converti pour la scène)
    ombre.setAttribute('cx', rond.cx + ombreDisque.dx * K_DESSUS)
    ombre.setAttribute('cy', rond.cy + ombreDisque.dy * K_DESSUS)
    ombre.setAttribute('r', rond.rayon * ombreDisque.taille)
    ombre.setAttribute('opacity', ombreDisque.opacite * ombreDisque.visible)
  }
  // visible : 0 = cachée (vue de face), 1 = visible (vue de dessus)
  const ombreDisque = { ...OMBRE_EN_L_AIR, visible: 0 }

  // Story 7.6 : le bras de lecture tourne autour de son pivot (coordonnées de la platine)
  const brasLecture = { angle: ANGLE_BRAS_REPOS }
  const dessinerBras = () => bras.setAttribute('transform', `rotate(${brasLecture.angle} ${PIVOT_BRAS.x} ${PIVOT_BRAS.y})`)

  // Où doit être la main droite pour pincer la tête du bras, quand le bras est à « angle » ?
  // 1. On calcule où est la tête (rotation autour du pivot, puis place de la platine, puis conversion en scène).
  // 2. On place la main pour que son point de prise (entre index et pouce) tombe sur la tête (même calcul que mains.py).
  function mainSurTeteBras(angle) {
    const a = (angle * Math.PI) / 180
    const dx = TETE_BRAS.x - PIVOT_BRAS.x
    const dy = TETE_BRAS.y - PIVOT_BRAS.y
    const teteX = versSceneX(PLATINE.x + PLATINE.echelle * (PIVOT_BRAS.x + dx * Math.cos(a) - dy * Math.sin(a)))
    const teteY = versSceneY(PLATINE.y + PLATINE.echelle * (PIVOT_BRAS.y + dx * Math.sin(a) + dy * Math.cos(a)))
    return mainSurPoint(teteX, teteY, ECHELLE_MAIN_BRAS * K_DESSUS, ANGLE_MAIN_BRAS + angle)
  }

  /* Story 7.9 : la bascule par pliage.
     Tout se passe dans les coordonnées de la scène, caméra sur le cadre « demi-tour ».
     pli = 0 : vue de face seule ; pli = 1 : vue de dessus seule. */
  const pli = { avance: 0 }
  // Le décor de face = tous les éléments de la scène, sauf <defs> et le calque de l'animation
  const decorFace = () => Array.from(svgScene.children).filter((el) => el.tagName !== 'defs' && el !== calque)

  const dessinerBascule = () => {
    const e = pli.avance
    const pivot = PIVOT_DEPART + (PIVOT_ARRIVEE - PIVOT_DEPART) * e // le pivot descend à l'écran
    // La vue de face s'écrase vers le pivot (hauteur × (1 - e)), en restant accrochée au pivot.
    // Lu de droite à gauche : recadrage, puis pivot ramené en 0, écrasement, puis pivot posé à sa place.
    const pliageFace = `translate(0 ${pivot}) scale(1 ${1 - e}) translate(0 ${-PIVOT_DEPART}) ${RECADRAGE}`
    transformsFace.forEach(({ element, origine }) =>
      element.setAttribute('transform', origine ? `${pliageFace} ${origine}` : pliageFace)
    )
    pliFace.setAttribute('transform', pliageFace)
    ombreFace.setAttribute('opacity', ASSOMBRISSEMENT_FACE * e)
    // La vue de dessus s'ouvre depuis le pivot (hauteur × e)
    const pliageDessus = `translate(0 ${pivot}) scale(1 ${e}) translate(0 ${-PIVOT_ARRIVEE}) ${placementDessus}`
    vueDessus.setAttribute('transform', pliageDessus)
    calqueBras.setAttribute('transform', pliageDessus)
    ombreDessus.setAttribute('opacity', ASSOMBRISSEMENT_DESSUS * (1 - e))
    // Story 7.10 : sous la façade repliée, la vue de dessus reste visible (2e morceau de la découpe).
    // La façade (bord y = 540 → bas de la scène, y = 900) occupe à l'écran, sous le pivot, une hauteur
    // de 360 × K_RECADRAGE × (1 - e). On cherche à quel y de vue-dessus.svg tombe le bas de la façade :
    // à e = 1, c'est le bord lui-même (la découpe ne coupe plus rien) ; plus e baisse, plus il descend, vite hors de l'écran.
    const basFace = (CADRE_ACCUEIL[3] - BORD_FACE) * K_RECADRAGE * (1 - e)
    decoupeBas.setAttribute('y', e > 0.001 ? BORD_DESSUS + basFace / (e * K_DESSUS) : 20000)
  }
  // Le décor de face se prépare à être plié, la vue de dessus devient visible, découpée
  // (partagé par l'aller et par le retour, qui replie)
  const preparerPliage = () => {
    // On note la forme d'origine de chaque élément du décor, pour la lui rendre à la fin (rendreFormeFace)
    transformsFace = decorFace().map((element) => ({
      element,
      origine: element.getAttribute('transform'),
    }))
    // La pochette posée de vue-dessus.svg est cachée : c'est la pochette mobile qui est posée ou reprise
    vueDessus.querySelector('#vue-dessus-pochette-posee').setAttribute('opacity', 0)
    ;[vueDessus, calqueBras].forEach((element) => {
      element.setAttribute('opacity', 1)
      element.setAttribute('clip-path', 'url(#decoupe-bascule)')
    })
  }
  // Premier instant de la bascule : le recadrage invisible
  const commencerBascule = () => {
    // La caméra saute sur le cadre « demi-tour » ; pochette et main sont converties : à l'écran, rien ne bouge
    Object.assign(camera, enObjet(CADRE_DEMI_TOUR))
    dessinerCamera()
    Object.assign(boite, {
      x: versDemiTourX(boite.x),
      y: versDemiTourY(boite.y),
      l: boite.l * K_RECADRAGE,
      h: boite.h * K_RECADRAGE,
    })
    dessinerBoite()
    Object.assign(droite, { x: versDemiTourX(droite.x), y: versDemiTourY(droite.y), echelle: droite.echelle * K_RECADRAGE })
    dessinerMain(droite)
    preparerPliage()
    pli.avance = 0
    dessinerBascule()
  }

  /* Story 7.10, R3 : le pliage à l'envers. Le dessus se referme vers le bord, la façade se redresse. */
  // Premier instant : vue de dessus entière (pli = 1), découpe posée. Grâce à decoupeBas, rien ne change à l'écran.
  const commencerRepli = () => {
    preparerPliage()
    pli.avance = 1
    dessinerBascule()
  }
  // Dernier instant (pli = 0) : la vue de face est entière, agrandie par RECADRAGE sous la caméra « demi-tour ».
  // Recadrage invisible à l'envers, tout dans la même image (le navigateur ne dessine qu'après) :
  // la caméra revient sur le cadre « montée », le décor reprend sa forme d'origine, pochette et main sont reconverties.
  const finirRepli = () => {
    ;[vueDessus, calqueBras].forEach((element) => {
      element.removeAttribute('clip-path')
      element.setAttribute('transform', placementDessus)
      element.setAttribute('opacity', 0)
    })
    ombreDessus.setAttribute('opacity', 0)
    rendreFormeFace()
    pliFace.removeAttribute('transform')
    ombreFace.setAttribute('opacity', 0)
    Object.assign(camera, enObjet(CADRE_MONTEE))
    dessinerCamera()
    Object.assign(boite, {
      x: versMonteeX(boite.x),
      y: versMonteeY(boite.y),
      l: boite.l / K_RECADRAGE,
      h: boite.h / K_RECADRAGE,
    })
    dessinerBoite()
    Object.assign(droite, { x: versMonteeX(droite.x), y: versMonteeY(droite.y), echelle: droite.echelle / K_RECADRAGE })
    dessinerMain(droite)
  }
  // Fin du pliage : la vue de dessus est entière, on retire la découpe
  const finirBascule = () => {
    ;[vueDessus, calqueBras].forEach((element) => {
      element.removeAttribute('clip-path')
      element.setAttribute('transform', placementDessus)
    })
    ombreDessus.setAttribute('opacity', 0)
  }

  // Les mains : position, taille, angle, pose et opacité
  const droite = {
    couches: mainDroite,
    miroir: null, // null = pas retournée
    x: tx + MAIN_PINCE.dx,
    y: ty + MAIN_PINCE.dy + DEPART_MAIN, // en bas, sous le casier
    echelle: MAIN_PINCE.echelle,
    angle: MAIN_PINCE.angle,
    opacite: 0,
    pose: 'ouverte',
  }
  const gauche = {
    couches: mainGauche,
    ...IMAGE_3.mainGauche,
    x: IMAGE_3.mainGauche.x + 70, // miroir : +70 la place 70 unités plus à GAUCHE à l'écran
    y: IMAGE_3.mainGauche.y + 30,
    opacite: 0,
    pose: 'ouverte',
  }

  // Story 7.6 : la rotation de l'étiquette du disque (vitesse 1 = 1 tour en DUREE_TOUR).
  // À chaque image, gsap.ticker appelle tournerEtiquette, qui ajoute à l'angle le chemin parcouru depuis l'image précédente.
  const etiquette = disque.querySelector('#disque-lancement-etiquette')
  const platine = { vitesse: 0, angle: 0 }
  const dessinerEtiquette = () => etiquette.setAttribute('transform', `rotate(${platine.angle % 360} 0 0)`) // angle qui augmente = sens horaire
  const tournerEtiquette = (temps, ecartMs) => {
    // ecartMs = millisecondes depuis l'image précédente ; × RALENTI pour suivre le ralenti de la timeline
    platine.angle += (360 / DUREE_TOUR) * platine.vitesse * (ecartMs / 1000) * RALENTI
    dessinerEtiquette()
  }
  const lancerRotation = () => {
    rotationDisque = tournerEtiquette
    gsap.ticker.add(rotationDisque)
  }

  return {
    tx, ty, tl, th,
    mainGauche, mainDroite, disque, vueDessus, calqueBras, bouton33, haloBouton, voile, trou,
    camera, dessinerCamera, boite, dessinerBoite, rond, dessinerDisque, ombreDisque,
    brasLecture, dessinerBras, mainSurTeteBras, droite, gauche,
    platine, dessinerEtiquette, lancerRotation,
    pli, dessinerBascule, commencerBascule, finirBascule, commencerRepli, finirRepli,
  }
}

// Crée la timeline de l'animation (aller ou retour) ; à la fin, la promesse est tenue avec { passee: false }
function creerTimeline(terminer) {
  timeline = gsap.timeline({
    onComplete: () => {
      timeline = null
      terminerAnimation = null
      terminer({ passee: false })
    },
  })
  timeline.timeScale(RALENTI) // ralentit (ou accélère) toute la séquence d'un coup
  return timeline
}

// Petits raccourcis : « bouger » anime une main, « poser » change sa pose en douceur.
// Le dernier argument = le moment (en secondes) où le mouvement commence.
function outilsMains(tl) {
  const bouger = (main, valeurs, duree, debut, ease = 'power2.inOut') =>
    tl.to(main, { ...valeurs, duration: duree, ease, onUpdate: () => dessinerMain(main) }, debut)
  const poser = (main, versPose, duree, debut) => {
    const avance = { t: 0 }
    let depart // la pose au moment où le changement commence
    tl.to(
      avance,
      {
        t: 1,
        duration: duree,
        ease: 'sine.inOut',
        onStart: () => (depart = main.pose),
        onUpdate: () => {
          main.pose = melangerPoses(depart, versPose, avance.t)
          dessinerMain(main)
        },
      },
      debut
    )
  }
  return { bouger, poser }
}

/**
 * Joue l'animation de lancement pour le vinyle cliqué.
 * - svgScene : le <svg> du décor de l'accueil
 * - vinyle : le groupe .vinyle-cliquable cliqué (sa tranche donne la position et la couleur)
 * Renvoie une promesse, tenue quand l'animation est finie : { passee: false },
 * ou { passee: true } si le visiteur l'a passée (story 7.7).
 */
export function jouerLancement(svgScene, vinyle, { contenu = [], fondu = null, superposer = null } = {}) {
  return new Promise((terminer) => {
    terminerAnimation = terminer // story 7.7 : passerAnimation() pourra la tenir plus tôt
    const {
      tx, ty,
      mainGauche, mainDroite, disque, vueDessus, calqueBras, bouton33, haloBouton, voile,
      camera, dessinerCamera, boite, dessinerBoite, rond, dessinerDisque, ombreDisque,
      brasLecture, dessinerBras, mainSurTeteBras, droite, gauche,
      platine: platineEnMarche, lancerRotation,
      pli, dessinerBascule, commencerBascule, finirBascule,
    } = preparerScene(svgScene, vinyle)

    /* ====== La timeline ====== */
    creerTimeline(terminer)
    const { bouger, poser } = outilsMains(timeline)

    // Repères de temps (en secondes) : chaque étape commence où la précédente finit
    const debutMontee = DUREE_PRISE
    const dureeApproche = DUREE_PRISE * PART_APPROCHE
    const dureeTirage = DUREE_PRISE - dureeApproche

    // --- Caméra : un seul mouvement, dans un seul sens ---
    // Ça démarre doucement (sine.in) vers la bibliothèque, puis monte avec la main et freine à l'arrivée (sine.out).
    timeline
      .to(camera, { ...enObjet(CADRE_PRISE), duration: DUREE_PRISE, ease: 'sine.in', onUpdate: dessinerCamera }, 0)
      .to(camera, { ...enObjet(CADRE_MONTEE), duration: DUREE_MONTEE, ease: 'sine.out', onUpdate: dessinerCamera }, debutMontee)

    // --- Image 2 : la main droite monte jusqu'à la tranche en se fermant (ouverte → pince)… ---
    bouger(droite, { y: ty + MAIN_PINCE.dy, opacite: 1 }, dureeApproche, 0, 'power2.out')
    poser(droite, 'pince', dureeApproche, 0)
    // … puis tire la tranche vers le haut : main et tranche montent ensemble
    bouger(droite, { y: ty + MAIN_PINCE.dy - TIRAGE }, dureeTirage, dureeApproche)
    timeline.to(boite, { y: ty - TIRAGE, duration: dureeTirage, ease: 'power2.inOut', onUpdate: dessinerBoite }, dureeApproche)

    // --- Story 7.9, image 3 : la montée vers la platine ---
    // En montant avec la caméra, le vinyle se tourne vers nous : la tranche (vue de profil) s'élargit
    // et devient la pochette (vue de face), qui grossit. La main droite la garde pincée par son bord droit.
    timeline.to(boite, { ...POCHETTE_MONTEE, fondu: 1, angle: 0, duration: DUREE_MONTEE, ease: 'power2.inOut', onUpdate: dessinerBoite }, debutMontee)
    bouger(droite, MAIN_DROITE_MONTEE, DUREE_MONTEE, debutMontee)
    const finMontee = debutMontee + DUREE_MONTEE

    // --- Story 7.9, image 4 : la bascule par pliage, sans fondu ---
    // 1er instant : recadrage invisible (la caméra passe sur le cadre « demi-tour », rien ne bouge à l'écran).
    // Puis la façade s'écrase vers le bord du meuble pendant que le dessus s'ouvre depuis ce bord.
    // La pochette tenue et la main ne bougent pas : elles sont hors des deux calques pliés.
    const debutBascule = finMontee
    timeline.call(commencerBascule, null, debutBascule)
    timeline.to(pli, { avance: 1, duration: DUREE_BASCULE, ease: 'power2.inOut', onUpdate: dessinerBascule, onComplete: finirBascule }, debutBascule)
    const finBascule = debutBascule + DUREE_BASCULE

    // --- Story 7.9, image 5 : sortie du disque, en vue de dessus ---
    const debutSortie = finBascule
    const dureePriseSortie = DUREE_SORTIE * PART_PRISE_SORTIE
    const dureeGlisse = DUREE_SORTIE - dureePriseSortie
    const debutGlisse = debutSortie + dureePriseSortie
    // 1. La main gauche arrive d'en bas à gauche et tient le bord gauche de la pochette (doigts derrière, pouce devant).
    //    Le disque est prêt, caché sous la pochette (il est dessous dans l'ordre d'empilement).
    timeline.set(gauche, { ...DEPART_MAIN_GAUCHE, pose: 'ouverte', onComplete: () => dessinerMain(gauche) }, debutSortie)
    timeline.set(rond, { ...disqueTenuVersScene(IMAGE_5_SORTIE.disqueDedans), opacite: 1, onComplete: dessinerDisque }, debutSortie)
    bouger(gauche, { ...IMAGE_5_SORTIE.mainGauche, opacite: 1 }, dureePriseSortie, debutSortie, 'power2.out')
    poser(gauche, 'tient', dureePriseSortie, debutSortie)
    //    La main droite lâche le bord de la pochette et va tenir le bord du disque, encore dedans
    bouger(droite, mainDroiteSurDisque(IMAGE_5_SORTIE.disqueDedans), dureePriseSortie, debutSortie)
    poser(droite, 'tient', dureePriseSortie, debutSortie)
    // 2. La main droite sort le disque vers la droite ; son ombre apparaît sur le meuble
    timeline.to(rond, { ...disqueTenuVersScene(IMAGE_5_SORTIE.disqueSorti), duration: dureeGlisse, ease: 'power2.inOut', onUpdate: dessinerDisque }, debutGlisse)
    timeline.to(ombreDisque, { visible: 1, duration: dureeGlisse, ease: 'none', onUpdate: dessinerDisque }, debutGlisse)
    bouger(droite, mainDroiteSurDisque(IMAGE_5_SORTIE.disqueSorti), dureeGlisse, debutGlisse)

    // --- Story 7.9, image 6 : la pochette est posée à gauche, les deux mains tiennent le disque ---
    const debutPochette = debutSortie + DUREE_SORTIE
    const dureePochetteMain = DUREE_POCHETTE_POSEE * PART_POCHETTE_MAIN
    // 1. La main gauche pose la pochette à la place de celle de vue-dessus.svg (plus petite, penchée de -10°)…
    timeline.to(
      boite,
      {
        ...POCHETTE_POSEE_SCENE,
        duration: dureePochetteMain,
        ease: 'power2.inOut',
        onUpdate: dessinerBoite,
      },
      debutPochette
    )
    bouger(gauche, MAIN_GAUCHE_POCHETTE_POSEE, dureePochetteMain, debutPochette)
    // … puis la pochette tenue laisse sa place à celle de la vue de dessus (même dessin, même place)
    const pochettePosee = vueDessus.querySelector('#vue-dessus-pochette-posee')
    timeline.call(
      () => {
        pochettePosee.setAttribute('opacity', 1)
        boite.opacite = 0
        dessinerBoite()
      },
      null,
      debutPochette + dureePochetteMain
    )
    // 2. … et revient tenir le bord gauche du disque
    bouger(gauche, IMAGE_6_TENU.mainGauche, DUREE_POCHETTE_POSEE - dureePochetteMain, debutPochette + dureePochetteMain)
    // Pendant ce temps, la main droite amène le disque au-dessus du plateau
    timeline.to(rond, { ...disqueTenuVersScene(IMAGE_6_TENU.disque), duration: DUREE_POCHETTE_POSEE, ease: 'power2.inOut', onUpdate: dessinerDisque }, debutPochette)
    bouger(droite, IMAGE_6_TENU.mainDroite, DUREE_POCHETTE_POSEE, debutPochette)

    // --- Story 7.6, image 6 : pose du disque ---
    // Le disque glisse au centre du plateau et l'ombre se resserre sous lui : il « descend ».
    // Les mains l'accompagnent, puis s'ouvrent (tient → ouverte) dans la 2e moitié : elles le lâchent.
    const debutPose = debutPochette + DUREE_POCHETTE_POSEE
    timeline.to(rond, { ...DISQUE_POSE, duration: DUREE_POSE, ease: 'power2.inOut', onUpdate: dessinerDisque }, debutPose)
    timeline.to(ombreDisque, { ...OMBRE_POSEE, duration: DUREE_POSE, ease: 'power2.in', onUpdate: dessinerDisque }, debutPose)
    bouger(gauche, mainVersScene(IMAGE_6.mainGauche), DUREE_POSE, debutPose)
    bouger(droite, mainVersScene(IMAGE_6.mainDroite), DUREE_POSE, debutPose)
    poser(gauche, 'ouverte', DUREE_POSE / 2, debutPose + DUREE_POSE / 2)
    poser(droite, 'ouverte', DUREE_POSE / 2, debutPose + DUREE_POSE / 2)
    // Le disque est posé : les doigts ne sont plus dessous. On passe les mains au premier plan,
    // au-dessus du disque et du bras (la main droite va pincer le bras).
    const debutBras = debutPose + DUREE_POSE
    timeline.call(() => calqueBras.after(mainGauche.dos, mainDroite.dos), null, debutBras)

    // --- Story 7.6, image 7 : la main droite amène le bras sur le disque ---
    // 1. Elle va pincer la tête du bras, au repos…
    const dureeApprocheBras = DUREE_BRAS * PART_APPROCHE_BRAS
    const dureeRotationBras = DUREE_BRAS - dureeApprocheBras
    bouger(droite, mainSurTeteBras(ANGLE_BRAS_REPOS), dureeApprocheBras, debutBras, 'power2.out')
    poser(droite, 'pince', dureeApprocheBras, debutBras)
    // 2. … puis le fait pivoter jusqu'au bord du disque : à chaque image, la main suit la tête du bras.
    timeline.to(
      brasLecture,
      {
        angle: ANGLE_BRAS_POSE,
        duration: dureeRotationBras,
        ease: 'power1.inOut',
        onUpdate: () => {
          dessinerBras()
          Object.assign(droite, mainSurTeteBras(brasLecture.angle))
          dessinerMain(droite)
        },
      },
      debutBras + dureeApprocheBras
    )

    // --- Story 7.6, image 8 : l'index appuie sur « 33 », le disque se met à tourner ---
    // 1. La main droite lâche le bras et va jusqu'au bouton en tendant l'index (pince → pointe)
    const debut33 = debutBras + DUREE_BRAS
    const dureeApproche33 = DUREE_33 * PART_APPROCHE_33
    const appui33 = debut33 + dureeApproche33 // le moment où l'index touche le bouton
    bouger(droite, mainVersScene(IMAGE_8_MAIN_DROITE), dureeApproche33, debut33)
    poser(droite, 'pointe', dureeApproche33, debut33)
    // 2. Le bouton s'allume, très vite (comme une lampe), avec son halo
    timeline.to(bouton33, { attr: { fill: COULEUR_BOUTON }, duration: 0.08, ease: 'none' }, appui33)
    timeline.to(haloBouton, { attr: { opacity: 0.8 }, duration: 0.08, ease: 'none' }, appui33)
    // 3. Le disque démarre : sa vitesse passe de 0 à 1 (1 = 1 tour en DUREE_TOUR), puis il tourne sans s'arrêter.
    //    (la rotation elle-même est préparée dans preparerScene)
    timeline.call(lancerRotation, null, appui33)
    timeline.to(platineEnMarche, { vitesse: 1, duration: DEMARRAGE_DISQUE, ease: 'power1.in' }, appui33)

    // --- Story 7.6, image 9 : les mains sortent par le bas ---
    // Elles partent un peu avant la fin de l'étape « 33 » (CHEVAUCHEMENT_MAINS), en s'ouvrant et en s'effaçant.
    const debutMains = debut33 + DUREE_33 - CHEVAUCHEMENT_MAINS
    bouger(gauche, mainHorsCadre(IMAGE_9.mainGauche), DUREE_MAINS, debutMains, 'power2.in')
    bouger(droite, mainHorsCadre(IMAGE_9.mainDroite), DUREE_MAINS, debutMains, 'power2.in')
    poser(droite, 'ouverte', DUREE_MAINS / 2, debutMains)

    // --- Story 7.6, image 10 : le disque grossit et glisse jusqu'à sa place de fond ---
    // La place d'arrivée est mesurée au dernier moment (onStart) : si la fenêtre a changé de taille
    // pendant l'animation, on vise quand même la bonne place.
    const debutArrivee = debutMains + DUREE_MAINS
    const finArrivee = debutArrivee + Math.max(DUREE_ARRIVEE, DUREE_MONTEE_CONTENU)

    // --- Story 7.8, image 11 : en même temps, le contenu de la page projet remonte en apparaissant ---
    // main.js affiche la page projet par-dessus la scène (superposer), puis GSAP fait passer le contenu
    // de « 40 px plus bas, transparent » à « à sa place, opaque ». Le fondu noir du fond apparaît sans bouger.
    // Ces lignes sont placées avant celles du disque : à la même seconde, GSAP les joue d'abord,
    // donc la page projet est déjà là quand on mesure la place du disque de fond.
    // immediateRender: false = rien ne change avant que ce moment de la timeline soit atteint.
    if (superposer) timeline.call(superposer, null, debutArrivee)
    if (contenu.length > 0) {
      timeline.fromTo(
        contenu,
        { opacity: 0, y: DECALAGE_CONTENU },
        { opacity: 1, y: 0, duration: DUREE_MONTEE_CONTENU, ease: 'power2.out', immediateRender: false },
        debutArrivee
      )
    }
    if (fondu) {
      timeline.fromTo(
        fondu,
        { opacity: 0 },
        { opacity: 1, duration: DUREE_MONTEE_CONTENU, ease: 'none', immediateRender: false },
        debutArrivee
      )
    }

    const arrivee = { t: 0 }
    let depart = null // le disque au début de l'arrivée
    let cible = null // le disque de fond, converti en coordonnées de la scène
    timeline.to(
      arrivee,
      {
        t: 1,
        duration: DUREE_ARRIVEE,
        ease: 'power2.inOut',
        onStart: () => {
          depart = { cx: rond.cx, cy: rond.cy, rayon: rond.rayon, opacite: rond.opacite }
          const fond = mesurerDisqueDeFond()
          if (!fond) {
            cible = depart // pas de disque de fond : le disque reste où il est
            return
          }
          // Pixels de l'écran → coordonnées de la scène : getScreenCTM donne la conversion scène → écran
          // (elle tient compte de la caméra) ; inverse() donne la conversion dans l'autre sens.
          const versScene = svgScene.getScreenCTM().inverse()
          const centre = new DOMPoint(fond.x, fond.y).matrixTransform(versScene)
          cible = { cx: centre.x, cy: centre.y, rayon: fond.rayon * versScene.a, opacite: fond.opacite }
        },
        onUpdate: () => {
          // Chaque valeur va de « depart » à « cible » ; gsap.utils.interpolate fait ce calcul
          Object.assign(rond, gsap.utils.interpolate(depart, cible, arrivee.t))
          dessinerDisque()
        },
      },
      debutArrivee
    )
    // Le décor s'efface sous le voile ; le bras, qui est au-dessus du disque, s'efface aussi
    timeline.to(voile, { opacity: 1, duration: DUREE_ARRIVEE, ease: 'power1.in' }, debutArrivee)
    timeline.to(calqueBras, { opacity: 0, duration: DUREE_ARRIVEE / 2, ease: 'none' }, debutArrivee)
    // Tout dernier instant : l'étiquette du disque de fond prend l'angle de celle de l'animation.
    // main.js fait l'échange juste après, avant que le navigateur ne redessine : la rotation continue sans à-coup.
    // (story 7.8 : « tout dernier instant » = la fin du disque ou du contenu, selon ce qui finit en dernier)
    timeline.call(() => calerRotationFondVinyle(platineEnMarche.angle), null, finArrivee)

    // Première image : tout est en place avant que l'animation ne démarre
    dessinerBoite()
    dessinerDisque()
    dessinerMain(droite)
    dessinerMain(gauche)
  })
}

/**
 * Story 7.10 : joue l'animation de retour v4 (storyboard v4, R1 à R5), de la page projet vers la bibliothèque.
 * Le chemin de l'aller de la 7.9, à l'envers : mêmes éléments, mêmes positions, sans fondu entre les vues.
 * - svgScene : le <svg> du décor de l'accueil (encore caché au départ)
 * - vinyle : le vinyle à ranger (sa tranche donne la position et la couleur)
 * - contenu, fondu : le contenu de la page projet et son fondu noir, que R1 fait redescendre et effacer
 * - passerSousLaPage : fonction de main.js qui affiche la scène sous la page projet (superposée)
 * - quitterPage : fonction de main.js qui retire la page projet, une fois effacée
 * Renvoie une promesse, tenue quand l'animation est finie : { passee: false },
 * ou { passee: true } si le visiteur l'a passée.
 */
export function jouerRetour(svgScene, vinyle, { contenu = [], fondu = null, passerSousLaPage, quitterPage }) {
  return new Promise((terminer) => {
    terminerAnimation = terminer // passerAnimation() pourra la tenir plus tôt
    const {
      mainDroite, disque, vueDessus, calqueBras, bouton33, haloBouton, voile,
      camera, dessinerCamera, boite, dessinerBoite, rond, dessinerDisque, ombreDisque,
      brasLecture, dessinerBras, mainSurTeteBras, droite, gauche,
      platine, dessinerEtiquette, lancerRotation,
      pli, dessinerBascule, commencerRepli, finirRepli,
      tx, ty, tl, th,
    } = preparerScene(svgScene, vinyle)
    // R4 : la main droite, bout de l'index sur le haut de la tranche (dont le haut est à « haut »)
    const mainIndexSurTranche = (haut) =>
      mainSurPoint(tx + INDEX_SUR_TRANCHE.dx, haut + INDEX_SUR_TRANCHE.dy, MAIN_POUSSE.echelle, MAIN_POUSSE.angle, PRISE_POINTE)

    /* ====== 1. État de départ : la fin de l'aller ====== */
    // (preparerScene a caché le vrai vinyle : le trou sombre du casier est là, invisible tant qu'on est en vue de dessus)
    // Vue de dessus visible, sous le voile ; le bras est posé sur le disque, mais caché (il apparaîtra en R1)
    vueDessus.setAttribute('opacity', 1)
    voile.setAttribute('opacity', 1)
    brasLecture.angle = ANGLE_BRAS_POSE
    dessinerBras()
    // Le bouton 33 est allumé ; on garde sa couleur éteinte pour R1
    const couleurBoutonEteint = bouton33.getAttribute('fill')
    bouton33.setAttribute('fill', COULEUR_BOUTON)
    haloBouton.setAttribute('opacity', 0.8)
    // Le disque est posé (ombre resserrée)
    Object.assign(ombreDisque, OMBRE_POSEE, { visible: 1 })
    // La pochette posée à gauche est celle de vue-dessus.svg. La pochette mobile attend, invisible, à la même place :
    // elle prendra le relais quand la main gauche la saisira (R2).
    Object.assign(boite, POCHETTE_POSEE_SCENE, { fondu: 1, opacite: 0 })
    // Les mains attendent hors du cadre : la droite en bas (là où elle est sortie à l'aller), la gauche en bas à gauche.
    // La main droite passe au premier plan (au-dessus du disque et du bras) : elle va pincer le bras.
    Object.assign(droite, mainHorsCadre(IMAGE_9.mainDroite), { pose: 'ouverte' })
    Object.assign(gauche, DEPART_MAIN_GAUCHE, { pose: 'ouverte' })
    calqueBras.after(mainDroite.dos)

    /* ====== 2. La timeline ====== */
    creerTimeline(terminer)
    const { bouger, poser } = outilsMains(timeline)

    // --- R1, 1er instant : la scène passe sous la page projet ---
    // Le disque de l'animation prend exactement la place, la taille et l'angle du disque de fond (comme à la fin de l'aller).
    timeline.call(
      () => {
        const fond = mesurerDisqueDeFond() // mesuré tant que la page projet est encore affichée normalement
        platine.angle = lireRotationFondVinyle()
        platine.vitesse = 1
        passerSousLaPage()
        Object.assign(camera, enObjet(CADRE_DEMI_TOUR))
        dessinerCamera()
        if (fond) {
          // Pixels de l'écran → coordonnées de la scène (même calcul qu'à la fin de l'aller)
          const versScene = svgScene.getScreenCTM().inverse()
          const centre = new DOMPoint(fond.x, fond.y).matrixTransform(versScene)
          Object.assign(rond, { cx: centre.x, cy: centre.y, rayon: fond.rayon * versScene.a, opacite: fond.opacite })
        } else {
          Object.assign(rond, DISQUE_POSE, { opacite: 1 })
        }
        dessinerDisque()
        dessinerEtiquette()
        lancerRotation()
      },
      null,
      0
    )

    // --- R1 : le contenu redescend en s'effaçant (l'arrivée de la story 7.8, à l'envers) ---
    // Le fondu noir du fond s'efface sans bouger. À la fin de R1, la page projet (vide) est retirée.
    if (contenu.length > 0) {
      timeline.to(contenu, { opacity: 0, y: DECALAGE_CONTENU, duration: DUREE_R1, ease: 'power2.in' }, 0)
    }
    if (fondu) timeline.to(fondu, { opacity: 0, duration: DUREE_R1, ease: 'none' }, 0)
    timeline.call(quitterPage, null, DUREE_R1)

    // --- R1 : en même temps, le disque rétrécit jusqu'au plateau, le voile se lève, le bras réapparaît ---
    const dureeDisqueR1 = DUREE_R1 * PART_R1_DISQUE
    timeline.to(rond, { ...DISQUE_POSE, opacite: 1, duration: dureeDisqueR1, ease: 'power2.inOut', onUpdate: dessinerDisque }, 0)
    timeline.to(voile, { opacity: 0, duration: dureeDisqueR1, ease: 'power1.out' }, 0)
    timeline.to(calqueBras, { opacity: 1, duration: dureeDisqueR1, ease: 'none' }, 0)

    // --- R1 : la main droite remet le bras au repos (l'image 7 de l'aller, à l'envers) ---
    // 1. Elle va pincer la tête du bras, posé sur le disque…
    const dureeBras = DUREE_R1 * PART_R1_BRAS
    const dureeApprocheBras = dureeBras * PART_APPROCHE_BRAS
    const dureeRotationBras = dureeBras - dureeApprocheBras
    bouger(droite, { ...mainSurTeteBras(ANGLE_BRAS_POSE), opacite: 1 }, dureeApprocheBras, 0, 'power2.out')
    poser(droite, 'pince', dureeApprocheBras, 0)
    // 2. … puis le ramène au repos : à chaque image, la main suit la tête du bras.
    //    Le bouton 33 s'éteint et le disque s'arrête.
    timeline.to(
      brasLecture,
      {
        angle: ANGLE_BRAS_REPOS,
        duration: dureeRotationBras,
        ease: 'power1.inOut',
        onUpdate: () => {
          dessinerBras()
          Object.assign(droite, mainSurTeteBras(brasLecture.angle))
          dessinerMain(droite)
        },
      },
      dureeApprocheBras
    )
    timeline.to(bouton33, { attr: { fill: couleurBoutonEteint }, duration: 0.08, ease: 'none' }, dureeApprocheBras)
    timeline.to(haloBouton, { attr: { opacity: 0 }, duration: 0.08, ease: 'none' }, dureeApprocheBras)
    timeline.to(platine, { vitesse: 0, duration: dureeRotationBras, ease: 'power1.out' }, dureeApprocheBras)

    // --- R1, fin : la main droite soulève le disque ---
    // Les doigts repassent derrière le disque (pouce devant), comme quand il était tenu à l'aller.
    // 1. La main lâche le bras et va tenir le bord droit du disque (pince → tient)…
    const debutLevee = dureeBras
    const dureePriseDisque = (DUREE_R1 - dureeBras) / 2
    const debutSoulever = debutLevee + dureePriseDisque
    const dureeSoulever = DUREE_R1 - debutSoulever
    timeline.call(() => disque.before(mainDroite.dos), null, debutLevee)
    bouger(droite, mainDroiteSurDisque(IMAGE_6.disque), dureePriseDisque, debutLevee)
    poser(droite, 'tient', dureePriseDisque, debutLevee)
    // 2. … et le soulève : il grossit un peu (il est plus près de nous) et va là où il était sorti de la pochette à l'aller.
    //    L'ombre s'écarte : il est en l'air.
    const disqueSorti = disqueTenuVersScene(IMAGE_5_SORTIE.disqueSorti)
    timeline.to(rond, { ...disqueSorti, duration: dureeSoulever, ease: 'power2.inOut', onUpdate: dessinerDisque }, debutSoulever)
    timeline.to(ombreDisque, { ...OMBRE_EN_L_AIR, duration: dureeSoulever, ease: 'power2.out', onUpdate: dessinerDisque }, debutSoulever)
    bouger(droite, mainDroiteSurDisque(IMAGE_5_SORTIE.disqueSorti), dureeSoulever, debutSoulever)

    // --- R2 : le disque rentre dans la pochette, en vue de dessus (images 6 et 5 de l'aller, à l'envers) ---
    const debutR2 = DUREE_R1
    const dureePrise = DUREE_R2 * PART_R2_PRISE
    const dureeApport = DUREE_R2 * PART_R2_APPORT
    const dureeGlisse = DUREE_R2 * PART_R2_GLISSE
    const dureePince = DUREE_R2 - dureePrise - dureeApport - dureeGlisse
    const debutApport = debutR2 + dureePrise
    const debutGlisse = debutApport + dureeApport
    const debutPince = debutGlisse + dureeGlisse
    // 1. La main gauche arrive d'en bas à gauche et saisit la pochette posée (ouverte → tient)…
    bouger(gauche, { ...MAIN_GAUCHE_POCHETTE_POSEE, opacite: 1 }, dureePrise, debutR2, 'power2.out')
    poser(gauche, 'tient', dureePrise, debutR2)
    //    … la pochette de vue-dessus.svg laisse sa place à la pochette mobile (même dessin, même place)…
    const pochettePosee = vueDessus.querySelector('#vue-dessus-pochette-posee')
    timeline.call(
      () => {
        pochettePosee.setAttribute('opacity', 0)
        boite.opacite = 1
        dessinerBoite()
      },
      null,
      debutApport
    )
    // 2. … et l'apporte à sa place « tenue » : celle où la bascule l'a laissée à l'aller (redressée, plus grande)
    timeline.to(boite, { ...POCHETTE_BASCULE, angle: 0, duration: dureeApport, ease: 'power2.inOut', onUpdate: dessinerBoite }, debutApport)
    bouger(gauche, IMAGE_5_SORTIE.mainGauche, dureeApport, debutApport)
    // 3. La main droite glisse le disque dans la pochette (il passe dessous dans l'ordre d'empilement) ; son ombre disparaît
    timeline.to(rond, { ...disqueTenuVersScene(IMAGE_5_SORTIE.disqueDedans), duration: dureeGlisse, ease: 'power2.inOut', onUpdate: dessinerDisque }, debutGlisse)
    timeline.to(ombreDisque, { visible: 0, duration: dureeGlisse, ease: 'none', onUpdate: dessinerDisque }, debutGlisse)
    bouger(droite, mainDroiteSurDisque(IMAGE_5_SORTIE.disqueDedans), dureeGlisse, debutGlisse)
    timeline.set(rond, { opacite: 0, onComplete: dessinerDisque }, debutPince) // rangé : on le cache pour la suite
    // 4. La main droite pince le bord droit de la pochette (tient → pince), comme au début de la bascule à l'aller ;
    //    la main gauche lâche la pochette et s'en va en bas à gauche
    bouger(droite, MAIN_DROITE_BASCULE, dureePince, debutPince)
    poser(droite, 'pince', dureePince, debutPince)
    bouger(gauche, DEPART_MAIN_GAUCHE, dureePince, debutPince, 'power2.in')
    poser(gauche, 'ouverte', dureePince, debutPince)
    const finR2 = debutR2 + DUREE_R2

    // --- R3 : la bascule en vue de face (le pliage de l'aller, à l'envers) ---
    // Le dessus se referme vers le bord du meuble pendant que la façade se redresse et s'éclaire.
    // La pochette et la main droite ne bougent pas : elles sont hors des deux calques pliés.
    // fromTo + immediateRender: false : le pli part de 1 au bon moment, pas avant.
    // À la fin (onComplete), recadrage invisible à l'envers : la caméra revient sur le cadre « montée ».
    timeline.call(commencerRepli, null, finR2)
    timeline.fromTo(
      pli,
      { avance: 1 },
      { avance: 0, duration: DUREE_R3, ease: 'power2.inOut', immediateRender: false, onUpdate: dessinerBascule, onComplete: finirRepli },
      finR2
    )
    const finR3 = finR2 + DUREE_R3

    // --- R4 : rangement et dézoom (la prise et la montée de l'aller, à l'envers) ---
    const dureeDescente = DUREE_R4 * PART_R4_DESCENTE
    const debutPoussee = finR3 + dureeDescente
    const dureePoussee = DUREE_R4 - dureeDescente
    const dureePointe = dureePoussee * PART_R4_POINTE
    const finR4 = finR3 + DUREE_R4
    // Caméra : un seul mouvement, dans un seul sens (l'aller à l'envers) : elle redescend vers la bibliothèque
    // en accélérant (sine.in), puis recule jusqu'à l'accueil en freinant (sine.out).
    timeline
      .to(camera, { ...enObjet(CADRE_PRISE), duration: dureeDescente, ease: 'sine.in', onUpdate: dessinerCamera }, finR3)
      .to(camera, { ...enObjet(CADRE_ACCUEIL), duration: dureePoussee, ease: 'sine.out', onUpdate: dessinerCamera }, debutPoussee)
    // 1. En descendant, la pochette redevient la tranche en rapetissant, à sa place « tirée » au-dessus du casier ;
    //    la main droite la garde pincée (la place de l'image 2 de l'aller)
    timeline.to(boite, { x: tx, y: ty - TIRAGE, l: tl, h: th, fondu: 0, angle: 0, duration: dureeDescente, ease: 'power2.inOut', onUpdate: dessinerBoite }, finR3)
    bouger(droite, { x: tx + MAIN_PINCE.dx, y: ty + MAIN_PINCE.dy - TIRAGE, echelle: MAIN_PINCE.echelle, angle: MAIN_PINCE.angle }, dureeDescente, finR3)
    // 2. La main lâche la tranche et pose le bout de l'index sur son haut (pince → pointe)…
    bouger(droite, mainIndexSurTranche(ty - TIRAGE), dureePointe, debutPoussee)
    poser(droite, 'pointe', dureePointe, debutPoussee)
    // 3. … puis la pousse dans le casier : main et tranche descendent ensemble, la tranche retrouve sa place exacte
    const debutRangement = debutPoussee + dureePointe
    const dureeRangement = dureePoussee - dureePointe
    timeline.to(boite, { y: ty, duration: dureeRangement, ease: 'power2.inOut', onUpdate: dessinerBoite }, debutRangement)
    bouger(droite, mainIndexSurTranche(ty), dureeRangement, debutRangement)

    // --- R5 : la main s'en va par le bas en s'effaçant ; la bibliothèque est là, vinyle rangé ---
    // Ensuite (fin de la timeline), main.js retire le calque : la vraie tranche remplace sa copie, à la même place.
    // La main-curseur revient dès que la souris bouge, le focus va sur le vinyle (main.js, afficherVue).
    bouger(droite, { y: mainIndexSurTranche(ty).y + DEPART_MAIN, opacite: 0 }, DUREE_R5, finR4, 'power2.in')
    const finR5 = finR4 + DUREE_R5

    // PROVISOIRE (story 7.10, paliers 1 à 3) : le retour se fige à la fin de l'image ARRET_RETOUR.
    // addPause met la timeline en pause à ce moment ; le repère vide placé juste après l'empêche de se terminer.
    const finsImages = { R2: finR2, R3: finR3, R4: finR4, R5: finR5 }
    if (ARRET_RETOUR in finsImages) {
      timeline.addPause(finsImages[ARRET_RETOUR])
      timeline.set({}, {}, finsImages[ARRET_RETOUR] + 0.1)
    }

    // Première image (la scène est encore cachée : seul compte l'état de départ des nombres)
    dessinerBoite()
    dessinerMain(droite)
    dessinerMain(gauche)
  })
}

// Story 7.9 : le décor de face retrouve sa forme d'avant la bascule
// (fin du repli de la story 7.10, ou remise à zéro). On peut l'appeler plusieurs fois.
function rendreFormeFace() {
  if (transformsFace) {
    transformsFace.forEach(({ element, origine }) => {
      if (origine === null) element.removeAttribute('transform')
      else element.setAttribute('transform', origine)
    })
  }
  transformsFace = null
}

// Redessine une main à partir de ses nombres (position, taille, angle, pose, opacité)
function dessinerMain(main) {
  // Une main gauche = une main droite retournée autour de la ligne verticale x = miroir
  const retournement = main.miroir === null ? '' : `translate(${main.miroir} 0) scale(-1 1) translate(${-main.miroir} 0) `
  const transform = `${retournement}translate(${main.x} ${main.y}) scale(${main.echelle}) rotate(${main.angle} ${PIVOT_MAIN})`
  ;[main.couches.dos, main.couches.pouce].forEach((couche) => {
    couche.setAttribute('transform', transform)
    couche.setAttribute('opacity', main.opacite)
    appliquerPose(couche, main.pose)
  })
}

/**
 * Remet la scène dans son état d'accueil (appelé quand la scène est cachée,
 * pour que le retour à la bibliothèque soit propre).
 */
export function reinitialiserLancement(svgScene) {
  if (timeline) timeline.kill()
  timeline = null
  terminerAnimation = null
  if (rotationDisque) gsap.ticker.remove(rotationDisque) // story 7.6 : le disque de l'animation arrête de tourner
  rotationDisque = null
  if (calque) calque.remove()
  calque = null
  if (vinyleCache) vinyleCache.style.visibility = ''
  vinyleCache = null
  rendreFormeFace()
  svgScene.setAttribute('viewBox', CADRE_ACCUEIL.join(' '))
}
