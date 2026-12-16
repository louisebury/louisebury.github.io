import './style.css'
import './projet.css' // styles des pages projet (US4.2)
import scene from './assets/scene-accueil.svg?raw'
import { activerEffetsDefilement, preparerSautSommaire } from './effets-defilement.js' // US4.5, story 9.5
import {
  preparerFondVinyle, changerCouleurFondVinyle, demarrerFondVinyle, arreterFondVinyle, signalerWireframeVisible,
} from './fond-vinyle.js' // Stories 7.3, 7.4 et 9.2
import { gsap } from 'gsap'
import {
  lancementPossible, lancementEnCours, jouerLancement, jouerRetour, reinitialiserLancement, passerAnimation,
  DUREE_RELAIS_MAIN,
} from './animation/lancement.js' // Stories 7.5, 7.7 et 7.8

/* ---------- Story 7.7 : réglages du retour en remontant au-delà du haut de la page projet ---------- */
const RETOUR_PAR_DEFILEMENT = false// false = ce déclenchement est coupé (« ← Bibliothèque » marche toujours)
const ATTENTE_EN_HAUT = 0.5 // secondes : la page doit être restée tout en haut depuis ce temps avant qu'on compte
const SEUIL_REMONTEE = 300 // pixels de molette vers le haut, cumulés, pour déclencher le retour
const PAUSE_REMISE_A_ZERO = 0.4 // secondes sans molette : le cumul repart de zéro (un geste = un essai)

// Insère le décor SVG directement dans la page, pour pouvoir cibler chaque calque en CSS et en JS
const decor = document.querySelector('#decor')
decor.innerHTML = scene

// Le décor est visuel, mais il contient le vinyle Connect, focusable au clavier (US4.1).
// On ne cache donc pas tout le SVG : on cache seulement ses textes décoratifs (noms d'albums).
decor.querySelector('svg').setAttribute('focusable', 'false')
decor.querySelectorAll('text').forEach((texte) => texte.setAttribute('aria-hidden', 'true'))

/* ---------------------------------------------------------
   US2 : survol des vinyles et info-bulle
   --------------------------------------------------------- */
const sceneEl = document.querySelector('.scene')
const infoBulle = document.querySelector('#info-bulle')
const infoBulleTitre = infoBulle.querySelector('.info-bulle__titre')
const vinyles = decor.querySelectorAll('.vinyle-cliquable')

const MARGE = 12 // écart minimal (en pixels) entre la bulle et le bord de la scène
const ECART = 14 // espace entre la bulle et le vinyle (la place de la flèche)
let minuteurMasquage = null

vinyles.forEach((vinyle) => {
  // La couleur du vinyle = celle de son rectangle plein (celui qui n'a pas de transparence).
  // On la range dans une variable CSS : le style.css s'en sert pour le halo.
  const rectPlein = vinyle.querySelector('rect:not([fill-opacity])')
  const couleur = rectPlein ? rectPlein.getAttribute('fill') : null
  if (couleur) vinyle.style.setProperty('--couleur-vinyle', couleur)

  vinyle.addEventListener('mouseenter', () => afficherInfoBulle(vinyle, couleur))
  vinyle.addEventListener('mouseleave', masquerInfoBulle)
})

function afficherInfoBulle(vinyle, couleur) {
  clearTimeout(minuteurMasquage) // annule un masquage en cours

  // 1. Remplir : titre et couleur du vinyle survolé
  infoBulleTitre.textContent = vinyle.dataset.titre
  if (couleur) infoBulle.style.setProperty('--couleur-vinyle', couleur)

  // 2. Rendre la bulle mesurable (sans « hidden », elle a une taille)
  infoBulle.hidden = false
  infoBulle.classList.remove('info-bulle--visible')

  // 3. Mesurer le vinyle et la bulle, par rapport à la scène
  const zoneScene = sceneEl.getBoundingClientRect()
  const zoneVinyle = vinyle.getBoundingClientRect()
  const largeurBulle = infoBulle.offsetWidth
  const hauteurBulle = infoBulle.offsetHeight
  const centreVinyle = zoneVinyle.left + zoneVinyle.width / 2 - zoneScene.left

  // 4. Horizontal : centrée sur le vinyle, puis bloquée dans les bords de la scène
  let gauche = centreVinyle - largeurBulle / 2
  gauche = Math.max(MARGE, Math.min(gauche, zoneScene.width - largeurBulle - MARGE))

  // 5. Vertical : au-dessus du vinyle, ou en dessous s'il n'y a pas la place
  let haut = zoneVinyle.top - zoneScene.top - hauteurBulle - ECART
  const dessous = haut < MARGE
  if (dessous) haut = zoneVinyle.bottom - zoneScene.top + ECART
  infoBulle.classList.toggle('info-bulle--dessous', dessous)

  infoBulle.style.left = `${gauche}px`
  infoBulle.style.top = `${haut}px`

  // 6. La flèche pointe toujours vers le centre du vinyle, même si la bulle a été décalée
  infoBulle.style.setProperty('--fleche-x', `${centreVinyle - gauche}px`)

  // 7. Faire apparaître (la lecture de offsetWidth plus haut garantit que la transition se joue)
  infoBulle.classList.add('info-bulle--visible')
}

function masquerInfoBulle() {
  infoBulle.classList.remove('info-bulle--visible')
  // On attend la fin du fondu avant de retirer complètement la bulle
  minuteurMasquage = setTimeout(() => {
    infoBulle.hidden = true
  }, 200)
}

/* ---------------------------------------------------------
   US3 : la main néon remplace le curseur au-dessus de la bibliothèque
   --------------------------------------------------------- */
const mainCurseur = document.querySelector('.main-curseur')
// Le meuble et les vinyles sont deux groupes frères dans le SVG : on surveille la zone qui couvre les deux
const zonesBibliotheque = [decor.querySelector('#meuble'), decor.querySelector('#bibliotheque-vinyles')]

// Seulement avec une vraie souris (pas sur écran tactile)
const aUneSouris = window.matchMedia('(hover: hover) and (pointer: fine)').matches

if (aUneSouris) {
  sceneEl.addEventListener('pointermove', suivreSouris)
  // Story 7.8 : pendant le lancement, la scène ne réagit plus à la souris (pointer-events: none),
  // ce qui peut déclencher un « pointerleave ». On l'ignore : la main-curseur reste à sa place
  // jusqu'à ce que la main animée prenne le relais (voir passerLeRelaisALaMainAnimee).
  sceneEl.addEventListener('pointerleave', () => {
    if (!sceneEl.classList.contains('scene--lancement')) cacherMain()
  })
  // Story 7.8 : plus de « pression » au clic sur un vinyle : la main reste immobile.
}

// Vrai si la souris est dans le rectangle qui englobe le meuble ET les vinyles.
// Un seul grand rectangle : passer d'un casier à l'autre ne fait jamais disparaître la main.
function estSurBibliotheque(x, y) {
  const rects = zonesBibliotheque.filter(Boolean).map((zone) => zone.getBoundingClientRect())
  if (rects.length === 0) return false
  const gauche = Math.min(...rects.map((r) => r.left))
  const droite = Math.max(...rects.map((r) => r.right))
  const haut = Math.min(...rects.map((r) => r.top))
  const bas = Math.max(...rects.map((r) => r.bottom))
  return x >= gauche && x <= droite && y >= haut && y <= bas
}

function suivreSouris(evenement) {
  if (evenement.pointerType !== 'mouse') return cacherMain()

  if (!estSurBibliotheque(evenement.clientX, evenement.clientY)) return cacherMain()

  // Position de la souris par rapport au coin haut-gauche de la scène
  const zoneScene = sceneEl.getBoundingClientRect()
  mainCurseur.style.setProperty('--x', `${evenement.clientX - zoneScene.left}px`)
  mainCurseur.style.setProperty('--y', `${evenement.clientY - zoneScene.top}px`)

  mainCurseur.hidden = false
  sceneEl.classList.add('scene--main-visible') // cache la flèche
}

function cacherMain() {
  clearTimeout(minuteurRelais)
  mainCurseur.hidden = true
  mainCurseur.classList.remove('main-curseur--relais')
  sceneEl.classList.remove('scene--main-visible') // la flèche revient
}

// Story 7.8 : au lancement, la main-curseur reste immobile, puis s'efface pendant que la main animée
// entre dans l'image (DUREE_RELAIS_MAIN, réglée dans lancement.js). Ensuite, on la cache pour de bon.
let minuteurRelais = null
function passerLeRelaisALaMainAnimee() {
  if (mainCurseur.hidden) return // la main n'était pas affichée (clavier, écran tactile) : rien à faire
  mainCurseur.style.setProperty('--duree-relais', `${DUREE_RELAIS_MAIN * 1000}ms`)
  mainCurseur.classList.add('main-curseur--relais') // opacité 0, en fondu (style.css)
  minuteurRelais = setTimeout(cacherMain, DUREE_RELAIS_MAIN * 1000)
}

/* ---------------------------------------------------------
   US4.1 : ouvrir une page projet, et en revenir
   Story 9.2 : le même code sert à tous les projets (Connect, Indice de prix…).
   L'adresse décide de la vue affichée :
   - …/#connect, …/#indice-prix, …/#smartscan → la page de ce projet
   - sinon                                     → l'accueil (la bibliothèque)
   --------------------------------------------------------- */

// Story 9.2 : les projets qui ont une page. Pour ajouter un projet, on ajoute son id ici,
// en respectant cette convention de noms dans index.html et dans le décor :
//   adresse …/#id · article id="id" · titre id="id-titre" · vinyle id="vinyle-id"
const PROJETS_DISPONIBLES = ['connect', 'indice-prix', 'smartscan'] // story 10.2 : + smartscan

// On range les éléments de chaque projet dans un objet : projets['connect'].titre, etc.
const projets = {}
PROJETS_DISPONIBLES.forEach((id) => {
  projets[id] = {
    article: document.getElementById(id),
    titre: document.getElementById(`${id}-titre`),
    vinyle: decor.querySelector(`#vinyle-${id}`),
  }
})

// La couleur d'un vinyle (posée plus haut dans la variable --couleur-vinyle)
function couleurDuVinyle(vinyle) {
  return vinyle ? vinyle.style.getPropertyValue('--couleur-vinyle') : null
}

const vueProjet = document.querySelector('.vue-projet')
// Deux boutons de retour par page projet : dans la barre du haut et dans le pied de page (US4.2)
const boutonsRetour = document.querySelectorAll('.bouton-retour')
// Story 9.2 : les liens de la barre du haut vers les projets (seuls ceux qui ont une adresse)
const liensBarreProjets = document.querySelectorAll('.projets__lien[href]')

const DUREE_FONDU = 250 // en millisecondes, identique à la transition du style.css
// Story 7.8 : ce qui remonte pendant l'arrivée = tous les enfants de la vue sauf le disque de fond
// (barre du haut, sommaire, article). Le fondu noir du fond, lui, apparaît sans bouger.
const contenuProjet = [...vueProjet.children].filter((element) => !element.classList.contains('fond-vinyle'))
const fonduFondProjet = vueProjet.querySelector('.fond-vinyle__fondu')
const reduireAnimations = window.matchMedia('(prefers-reduced-motion: reduce)')
// 'accueil', ou l'id du projet affiché ('connect', 'indice-prix'…). Au chargement, c'est l'accueil.
let vueActuelle = 'accueil'
let minuteurFondu = null
let retourJoue = false // story 7.7 : vrai juste après l'animation de retour (lu par afficherVue)
// Story 7.7 : retour en remontant au-delà du haut (voir surveillerRemontee)
let enHautDepuis = null // moment où la page est arrivée tout en haut (null = elle n'y est pas)
let cumulRemontee = 0 // pixels de molette vers le haut, cumulés depuis le début du geste
let derniereMolette = 0 // moment du dernier mouvement de molette

// Story 7.3 : le disque en fond de la page projet. Story 9.2 : sa couleur dépend du projet affiché,
// elle est posée par montrerProjet (voir plus bas).
preparerFondVinyle()

// 1. Le vinyle de chaque projet devient un lien utilisable au clavier
Object.entries(projets).forEach(([id, { vinyle }]) => {
  if (!vinyle) return
  vinyle.setAttribute('tabindex', '0') // Tab peut s'y arrêter
  vinyle.setAttribute('role', 'link') // annoncé comme un lien par les lecteurs d'écran
  vinyle.setAttribute('aria-label', vinyle.dataset.titre) // … avec son titre

  vinyle.addEventListener('click', () => ouvrirProjet(id))
  vinyle.addEventListener('keydown', (evenement) => {
    if (evenement.key === 'Enter') {
      // Story 7.7 : preventDefault empêche cette touche Entrée d'« appuyer » aussi
      // sur le bouton « Passer », qui reçoit le focus au début de l'animation
      evenement.preventDefault()
      ouvrirProjet(id)
    }
  })

  // Au clavier, l'info-bulle s'affiche aussi (pas lors d'un focus donné par la souris)
  vinyle.addEventListener('focus', () => {
    if (vinyle.matches(':focus-visible')) afficherInfoBulle(vinyle, couleurDuVinyle(vinyle))
  })
  vinyle.addEventListener('blur', masquerInfoBulle)
})

// Story 9.2 : prépare la vue projet pour le projet « id », qu'elle soit visible ou non :
// - seul l'article de ce projet est affiché (les autres portent « hidden ») ;
// - seul son sommaire est affiché (un projet sans sommaire n'en montre aucun) ;
// - data-projet sur la vue : le CSS s'en sert pour la couleur d'accent (barre du haut, sommaire) ;
// - la barre du haut indique le projet affiché (aria-current) ;
// - le disque de fond prend la couleur du vinyle.
function montrerProjet(id) {
  Object.entries(projets).forEach(([autreId, { article }]) => {
    if (article) article.hidden = autreId !== id
  })
  document.querySelectorAll('.sommaire[data-projet]').forEach((sommaire) => {
    sommaire.hidden = sommaire.dataset.projet !== id
  })
  vueProjet.dataset.projet = id
  liensBarreProjets.forEach((lien) => {
    if (lien.getAttribute('href') === `#${id}`) lien.setAttribute('aria-current', 'page')
    else lien.removeAttribute('aria-current')
  })
  changerCouleurFondVinyle(couleurDuVinyle(projets[id].vinyle))
}

async function ouvrirProjet(id) {
  // Story 7.5 : un clic pendant l'animation est ignoré (pas de double lancement)
  if (lancementEnCours()) return
  const { vinyle } = projets[id]
  // Story 9.2 : avant l'animation, la vue projet est prête pour CE projet :
  // c'est son article qui remonte, et le disque de fond a déjà la couleur du vinyle
  montrerProjet(id)

  // Story 7.5 : l'animation de lancement se joue d'abord (sauf avec « réduire les animations »)
  // (story 7.7 : ni sous 768 px)
  const avecLancement = lancementPossible()
  let animationPassee = false
  if (avecLancement) {
    masquerInfoBulle()
    // Efface nom, poste, consigne et bouton son, et bloque la souris sur la scène (style.css)
    sceneEl.classList.add('scene--lancement')
    passerLeRelaisALaMainAnimee() // story 7.8 : la main-curseur reste en place, puis s'efface
    activerPasser() // story 7.7
    // await : on attend la fin de l'animation (ou qu'elle soit passée) avant de passer à la suite
    // Story 7.8 : on donne à l'animation le contenu de la page projet, qu'elle fait remonter
    // pendant que le disque glisse à sa place de fond (storyboard v4, image 11)
    const resultat = await jouerLancement(decor.querySelector('svg'), vinyle, {
      contenu: contenuProjet,
      fondu: fonduFondProjet,
      superposer: superposerPageProjet,
    })
    animationPassee = resultat.passee
    desactiverPasser()
    // Story 7.7 : animation passée → simple fondu. Si la page projet était déjà superposée
    // (passée pendant l'arrivée), on la retire proprement : le fondu repart de zéro.
    if (animationPassee) {
      retirerSuperposition()
      vueProjet.hidden = true
    }
  }

  // pushState change l'adresse et crée une entrée dans l'historique (le retour navigateur marche).
  // On y note qu'on vient de l'accueil : le bouton « ← Bibliothèque » s'en servira.
  // Story 9.2 : profondeur = nombre de pages projet visitées depuis l'accueil (1 pour l'instant)
  history.pushState({ depuisAccueil: true, profondeur: 1 }, '', `#${id}`)
  // Story 7.6 : après l'animation, pas de fondu de toute la vue (le disque est déjà à sa place de fond).
  // Story 7.7 : si elle a été passée, le disque n'est pas à sa place : simple fondu.
  afficherVue({ apresLancement: avecLancement && !animationPassee })
}

/* ---------------------------------------------------------
   Story 7.7 : passer l'animation
   Pendant une animation, on peut la passer par :
   - le bouton « Passer » (souris, ou Tab puis Entrée) ;
   - la touche Échap ;
   - un clic n'importe où dans la page.
   --------------------------------------------------------- */
const boutonPasser = document.querySelector('.bouton-passer')
let minuteurEcoutePasser = null

function activerPasser() {
  boutonPasser.hidden = false
  // Le focus va sur le bouton : au clavier, Entrée suffit pour passer
  boutonPasser.focus({ preventScroll: true })
  document.addEventListener('keydown', passerAuClavier)
  // Le clic qui vient de lancer l'animation est encore en train de « remonter » la page
  // (du vinyle jusqu'au document). Si on écoutait le document tout de suite, ce même clic
  // y arriverait et passerait l'animation aussitôt. setTimeout(…, 0) attend qu'il ait fini.
  minuteurEcoutePasser = setTimeout(() => document.addEventListener('click', passerAnimation), 0)
}

function desactiverPasser() {
  clearTimeout(minuteurEcoutePasser)
  document.removeEventListener('click', passerAnimation)
  document.removeEventListener('keydown', passerAuClavier)
  boutonPasser.hidden = true
}

function passerAuClavier(evenement) {
  if (evenement.key === 'Escape') passerAnimation()
}

// Le clic sur le bouton remonte aussi jusqu'au document : passerAnimation() est alors appelée
// deux fois, mais la seconde ne fait rien (il n'y a plus d'animation en cours).
boutonPasser.addEventListener('click', passerAnimation)

/* ---------------------------------------------------------
   Story 7.7 : retour à la bibliothèque en remontant au-delà du haut de la page projet.
   Il n'existe pas d'événement « remonter plus haut que le haut » : on écoute la molette
   (et le pavé tactile, qui envoie les mêmes événements) quand la page est déjà tout en haut.
   Deux garde-fous, réglables en haut du fichier :
   - la page doit être restée en haut depuis ATTENTE_EN_HAUT secondes (l'élan d'un défilement
     rapide vers le haut ne compte pas) ;
   - les mouvements vers le haut, cumulés, doivent dépasser SEUIL_REMONTEE pixels.
   --------------------------------------------------------- */
if (RETOUR_PAR_DEFILEMENT) {
  // passive: true = on ne bloque jamais le défilement : il reste fluide
  window.addEventListener('scroll', suivreHautDePage, { passive: true })
  window.addEventListener('wheel', surveillerRemontee, { passive: true })
}

// Note le moment où la page arrive tout en haut, et oublie tout dès qu'elle en repart
function suivreHautDePage() {
  if (window.scrollY > 0) {
    enHautDepuis = null
    cumulRemontee = 0
  } else if (enHautDepuis === null) {
    enHautDepuis = performance.now()
  }
}

function surveillerRemontee(evenement) {
  if (vueActuelle === 'accueil' || lancementEnCours()) return
  if (window.scrollY > 0) return suivreHautDePage() // pas encore en haut

  const maintenant = performance.now() // en millisecondes
  if (enHautDepuis === null) enHautDepuis = maintenant
  const pause = maintenant - derniereMolette
  derniereMolette = maintenant

  // 1er garde-fou : la page n'est pas en haut depuis assez longtemps, on ne compte pas encore
  if (maintenant - enHautDepuis < ATTENTE_EN_HAUT * 1000) {
    cumulRemontee = 0
    return
  }
  // Un nouveau geste (après une pause) ou un mouvement vers le bas : on repart de zéro
  if (pause > PAUSE_REMISE_A_ZERO * 1000) cumulRemontee = 0
  if (evenement.deltaY >= 0) {
    cumulRemontee = 0
    return
  }
  // deltaY négatif = vers le haut. Certaines souris comptent en lignes (deltaMode 1) : 1 ligne ≈ 16 px
  cumulRemontee += evenement.deltaMode === 1 ? -evenement.deltaY * 16 : -evenement.deltaY

  // 2e garde-fou : le seuil est dépassé, on revient à la bibliothèque
  if (cumulRemontee >= SEUIL_REMONTEE) {
    cumulRemontee = 0
    enHautDepuis = null
    revenirALaBibliotheque()
  }
}

// 2. Boutons « ← Bibliothèque » : forEach pose le même écouteur sur chacun
boutonsRetour.forEach((bouton) => bouton.addEventListener('click', revenirALaBibliotheque))

async function revenirALaBibliotheque() {
  if (lancementEnCours()) return // une animation est déjà en cours

  // Story 7.7 : l'animation de retour se joue d'abord (sauf « réduire les animations » et sous 768 px).
  // Le bouton retour du navigateur, lui, ne passe pas par ici : il garde le simple fondu.
  if (vueActuelle !== 'accueil' && lancementPossible()) {
    fermerMenuProjets()
    const svgScene = decor.querySelector('svg')
    sceneEl.classList.add('scene--lancement') // textes de l'accueil cachés, souris bloquée sur la scène
    activerPasser()
    // Story 7.10 : on donne au retour le contenu de la page projet, qu'il fait redescendre (R1)
    // Story 9.2 : c'est le vinyle du projet affiché qui est rangé
    await jouerRetour(svgScene, projets[vueActuelle].vinyle, {
      contenu: contenuProjet,
      fondu: fonduFondProjet,
      passerSousLaPage: passerSceneSousPageProjet,
      quitterPage: montrerSceneSansFondu,
    })
    desactiverPasser()
    // Que le retour soit fini ou passé : la scène est affichée, propre, vinyle rangé
    montrerSceneSansFondu() // utile si le retour a été passé avant la bascule (sinon sans effet)
    reinitialiserLancement(svgScene)
    sceneEl.classList.remove('scene--lancement')
    retourJoue = true // afficherVue n'a plus de fondu à faire, seulement le focus
  }

  const etat = history.state
  if (etat && etat.depuisAccueil === true) {
    // On vient de l'accueil : on recule d'autant de pas qu'on a visité de pages projet
    // (story 9.2 : Connect puis Indice de prix = 2 pas), exactement comme le bouton retour du navigateur
    history.go(-Math.max(1, etat.profondeur || 1))
  } else {
    // On est arrivé directement par l'adresse (…/#connect, …/#indice-prix), éventuellement
    // en changeant de projet ensuite : reculer pourrait faire sortir du site.
    // On retire donc le #… de l'adresse, sans reculer, et on affiche l'accueil.
    history.pushState(null, '', location.pathname + location.search)
    afficherVue()
  }
}

/* ---------------------------------------------------------
   Story 9.2 : passer d'un projet à l'autre
   Liens de la barre du haut (« Connect », « Indice de prix ») et cartes du pied de page
   (« Projet suivant », « Projet précédent »). Seuls ceux qui ont une adresse (href) sont actifs.
   --------------------------------------------------------- */
document.querySelectorAll('.projets__lien[href], .projet-voisin[href]').forEach((lien) => {
  lien.addEventListener('click', (evenement) => {
    // Sans preventDefault, le navigateur changerait l'adresse lui-même, sans noter d'où l'on vient
    evenement.preventDefault()
    fermerMenuProjets()
    const id = lien.getAttribute('href').slice(1) // '#indice-prix' → 'indice-prix'
    if (!projets[id] || lancementEnCours()) return

    // C'est déjà la page affichée : on remonte simplement en haut
    if (id === vueActuelle) {
      window.scrollTo({ top: 0, behavior: modeDefilement() })
      if (projets[id].titre) projets[id].titre.focus({ preventScroll: true })
      return
    }

    // Nouvelle entrée dans l'historique : le bouton retour du navigateur ramènera au projet précédent.
    // On garde la note « depuisAccueil » et on ajoute un pas à la profondeur :
    // « ← Bibliothèque » saura de combien reculer pour revenir à l'accueil.
    const etat = history.state || {}
    history.pushState(
      { depuisAccueil: etat.depuisAccueil === true, profondeur: (etat.profondeur || 0) + 1 },
      '',
      `#${id}`
    )
    afficherVue()
  })
})

// Story 9.2 : d'une page projet à une autre (lien, ou bouton retour du navigateur).
// Fondu de la vue projet : elle s'efface, on change d'article pendant qu'elle est invisible,
// puis elle réapparaît. basculer() sait le faire avec la même vue au départ et à l'arrivée.
function changerDeProjet(id) {
  fermerMenuProjets()
  // La scène d'accueil (cachée) est remise dans son état normal : le vinyle du projet quitté
  // est dans son casier, sans trou sombre. Au retour, seul le vinyle du projet affiché sera rangé.
  reinitialiserLancement(decor.querySelector('svg'))

  basculer(vueProjet, vueProjet, false, false, false, () => {
    montrerProjet(id)
    window.scrollTo(0, 0) // le nouveau projet s'ouvre en haut
    // US4.5 : les blocs du nouvel article viennent d'apparaître : on recalcule les effets de défilement
    // (story 9.5 : la page devient visible, c'est une arrivée : la courbe d'indice se dévoile)
    activerEffetsDefilement({ pageVisible: true })
    mettreAJourSommaire()
    // Story 7.7 : la page est tout en haut, le délai avant le retour par la molette repart de zéro
    enHautDepuis = performance.now()
    cumulRemontee = 0
    if (projets[id].titre) projets[id].titre.focus({ preventScroll: true })
  })
}

// Story 7.8 : appelée par l'animation de lancement, au début de l'arrivée (image 11).
// La page projet s'affiche par-dessus la scène (projet.css, .vue-projet--superposee) :
// fond transparent, disque de fond caché (le disque de l'animation est encore là), rien de cliquable.
function superposerPageProjet() {
  poserPageProjetSurScene()
  // US4.5 : les effets de défilement démarrent dès maintenant. Sinon, à la première visite, les cartes
  // déjà visibles seraient masquées d'un coup à la fin de l'animation, puis réapparaîtraient (clignotement).
  // Story 9.5 : la page n'est pas encore entièrement visible : la courbe d'indice attend, cachée.
  activerEffetsDefilement({ pageVisible: false })
}

// Story 7.8 : la page projet passe par-dessus la scène (partagé par l'arrivée et le retour)
function poserPageProjetSurScene() {
  document.documentElement.classList.add('page-projet-superposee') // réserve la place de la barre de défilement
  vueProjet.classList.add('vue-projet--superposee')
  vueProjet.inert = true // ni clic, ni Tab, ni lecteur d'écran tant que l'animation joue
  vueProjet.hidden = false
}

// Story 7.10 : début du retour (R1), l'inverse de l'arrivée de la story 7.8.
// La scène s'affiche SOUS la page projet, qui passe par-dessus : le contenu peut redescendre
// pendant que l'animation reprend déjà sur la scène.
function passerSceneSousPageProjet() {
  const defilement = window.scrollY // de combien la page projet a défilé
  poserPageProjetSurScene()
  // La page superposée est accrochée en haut de l'écran : on la remonte d'autant,
  // pour que le contenu ne saute pas, même si on avait défilé
  vueProjet.style.top = `${-defilement}px`
  sceneEl.classList.remove('vue--effacee')
  sceneEl.hidden = false
  document.documentElement.classList.remove('mode-projet') // l'accueil ne défile pas
  window.scrollTo(0, 0)
  arreterFondVinyle()
}

// Story 7.8 : la page projet reprend sa place normale. On efface aussi les styles posés par GSAP
// (opacité, décalage) : le contenu revient à opacité 1, à sa place, quoi qu'il se soit passé.
// On peut l'appeler plusieurs fois sans risque.
function retirerSuperposition() {
  document.documentElement.classList.remove('page-projet-superposee')
  vueProjet.classList.remove('vue-projet--superposee')
  vueProjet.inert = false
  gsap.set([...contenuProjet, fonduFondProjet].filter(Boolean), { clearProps: 'opacity,transform' })
}

// Story 7.7 : appelée par l'animation de retour.
// Fin de R1 (story 7.10) : la page projet, superposée et effacée, est retirée ; seule la scène reste.
// Aussi appelée après le retour, qu'il soit fini ou passé. On peut l'appeler plusieurs fois : la deuxième ne change rien.
function montrerSceneSansFondu() {
  vueProjet.hidden = true
  retirerSuperposition() // efface aussi les styles posés par GSAP (contenu à sa place, opaque)
  vueProjet.style.top = ''
  vueProjet.classList.remove('vue-projet--arrivee', 'vue-projet--apparition')
  sceneEl.classList.remove('vue--effacee')
  sceneEl.hidden = false
  document.documentElement.classList.remove('mode-projet') // l'accueil ne défile pas
  window.scrollTo(0, 0)
  arreterFondVinyle()
}

// 3. Bouton retour / suivant du navigateur, ou adresse modifiée à la main
window.addEventListener('popstate', afficherVue)
window.addEventListener('hashchange', afficherVue)

// 4. Au chargement : si l'adresse est déjà celle d'un projet, on l'affiche tout de suite.
//    (Cet appel est tout en bas du fichier : il a besoin de tout ce qui est défini plus bas.)

function afficherVue({ instantane = false, apresLancement = false } = {}) {
  // Story 7.7 : après l'animation de retour, la scène est déjà affichée : pas de fondu.
  // (afficherVue est souvent appelée par l'événement popstate : on passe donc par une variable)
  const apresRetour = retourJoue
  retourJoue = false
  const idDemande = location.hash.slice(1) // '#indice-prix' → 'indice-prix'
  const vueVoulue = projets[idDemande] ? idDemande : 'accueil'
  if (vueVoulue === vueActuelle) return // déjà la bonne vue : rien à faire
  const vuePrecedente = vueActuelle
  vueActuelle = vueVoulue

  const versProjet = vueVoulue !== 'accueil'
  // Story 9.2 : d'un projet à un autre, la vue projet reste affichée : simple fondu
  if (versProjet && vuePrecedente !== 'accueil') return changerDeProjet(vueVoulue)

  const depart = versProjet ? sceneEl : vueProjet
  const arrivee = versProjet ? vueProjet : sceneEl

  // En quittant l'accueil, on range la main-curseur et l'info-bulle :
  // au retour, la bibliothèque est propre et la main revient dès que la souris bouge.
  if (versProjet) {
    cacherMain()
    masquerInfoBulle()
    montrerProjet(vueVoulue) // story 9.2 : le bon article, le bon sommaire, la bonne couleur
  }

  basculer(depart, arrivee, instantane, apresLancement, apresRetour, () => {
    // La page projet peut défiler, l'accueil non (voir .mode-projet dans style.css)
    document.documentElement.classList.toggle('mode-projet', versProjet)
    window.scrollTo(0, 0) // la vue s'ouvre toujours en haut
    // US4.5 : la vue projet est maintenant affichée et mesurable : on lance (ou recalcule) les effets
    if (versProjet) {
      activerEffetsDefilement({ pageVisible: true }) // story 9.5 : arrivée, la courbe d'indice se dévoile
      mettreAJourSommaire() // story 9.2 : le sommaire du projet affiché, à jour dès l'ouverture
    }
    // Story 7.3 : le disque tourne seulement quand la page projet est visible
    // (story 7.4 : le scratch au défilement démarre et s'arrête avec lui)
    if (versProjet) demarrerFondVinyle()
    else arreterFondVinyle()
    // Story 7.7 : la page projet s'ouvre tout en haut : le délai ATTENTE_EN_HAUT part de maintenant
    enHautDepuis = versProjet ? performance.now() : null
    cumulRemontee = 0

    // Story 7.5 : la scène est maintenant cachée : on la remet dans son état d'accueil
    // (caméra au large, textes visibles), pour un retour à la bibliothèque propre
    if (versProjet) {
      reinitialiserLancement(decor.querySelector('svg'))
      sceneEl.classList.remove('scene--lancement')
    }

    if (instantane) return // ouverture directe : on ne déplace pas le focus
    // Focus : sur le titre du projet à l'ouverture, sur le vinyle du projet quitté au retour
    const cible = versProjet ? projets[vueVoulue].titre : projets[vuePrecedente].vinyle
    if (cible) cible.focus({ preventScroll: true })
  })
}

// Fondu : la vue de départ s'efface, puis la vue d'arrivée apparaît.
// « ensuite » est appelé au moment où la vue d'arrivée devient visible.
function basculer(depart, arrivee, instantane, apresLancement, apresRetour, ensuite) {
  clearTimeout(minuteurFondu) // si on change d'avis en plein fondu

  // Story 7.6 : fin de l'animation de lancement. Le disque de l'animation est exactement à la place
  // du disque de fond : on échange les deux vues d'un coup (sans fondu).
  // Story 7.8 : la page projet est déjà affichée par-dessus la scène, contenu en place :
  // on retire la scène et la page projet reprend sa place normale, sans aucun mouvement visible.
  if (apresLancement) {
    depart.hidden = true
    retirerSuperposition()
    arrivee.hidden = false
    ensuite()
    return
  }

  // Story 7.7 : après l'animation de retour, la scène est déjà là : on échange simplement les vues
  if (instantane || apresRetour || reduireAnimations.matches) {
    depart.hidden = true
    depart.classList.remove('vue--effacee')
    arrivee.classList.remove('vue--effacee')
    arrivee.hidden = false
    ensuite()
    return
  }

  depart.classList.add('vue--effacee') // opacité 0, avec transition (style.css)
  minuteurFondu = setTimeout(() => {
    depart.hidden = true
    arrivee.classList.add('vue--effacee') // part de l'opacité 0…
    arrivee.hidden = false
    ensuite()
    void arrivee.offsetWidth // force le navigateur à « voir » l'opacité 0 avant de la changer
    arrivee.classList.remove('vue--effacee') // … et remonte à 1 en fondu
  }, DUREE_FONDU)
}

/* ---------------------------------------------------------
   US4.3 : barre du haut et sommaire de la page projet
   --------------------------------------------------------- */
const sommaireLiens = document.querySelectorAll('.sommaire a')
// Story 9.2 : toutes les sections et tous les pieds de page, de tous les projets.
// mettreAJourSommaire ne regarde ensuite que ceux du projet affiché.
const sectionsProjet = [...document.querySelectorAll('.projet__section')]
const piedsProjet = document.querySelectorAll('.projet__pied')
const boutonProjets = document.querySelector('.projets__bouton')
const listeProjets = document.querySelector('#liste-projets')

// Défilement en douceur, sauf si le visiteur a demandé de réduire les animations
function modeDefilement() {
  return reduireAnimations.matches ? 'auto' : 'smooth'
}

// 1. Clic dans le sommaire : on défile jusqu'au titre de la section.
//    preventDefault() empêche le navigateur de changer l'adresse (#connect-contexte…) :
//    afficherVue() croirait alors qu'on quitte la page projet.
sommaireLiens.forEach((lien) => {
  lien.addEventListener('click', (evenement) => {
    evenement.preventDefault()
    const titre = document.querySelector(lien.getAttribute('href'))
    if (!titre) return
    // Story 9.5 : les blocs de la zone d'arrivée s'affichent tout de suite (jamais de zone vide)
    preparerSautSommaire(titre)
    titre.scrollIntoView({ behavior: modeDefilement(), block: 'start' })
    // Le focus suit : au clavier, la touche Tab repart de cette section
    titre.focus({ preventScroll: true })
  })
})

// 2. Les liens de la barre vers les projets : voir « Story 9.2 : passer d'un projet à l'autre », plus haut

// 3. Section active du sommaire, avec IntersectionObserver.
//    La « zone de lecture » est une bande en haut de l'écran : de 150 px (sous les barres)
//    jusqu'à 55 % de la hauteur. La section qui la traverse est celle qu'on lit.
const sectionsVisibles = new Set()
const piedsVisibles = new Set() // story 9.2 : un pied de page par projet

const observateurSections = new IntersectionObserver(
  (entrees) => {
    entrees.forEach((entree) => {
      if (entree.isIntersecting) sectionsVisibles.add(entree.target)
      else sectionsVisibles.delete(entree.target)
    })
    mettreAJourSommaire()
  },
  { rootMargin: '-150px 0px -55% 0px' }
)
sectionsProjet.forEach((section) => observateurSections.observe(section))

// Quand le pied de page apparaît, on est tout en bas : « Résultats » s'allume,
// même si la section est trop courte pour atteindre la zone de lecture.
const observateurPieds = new IntersectionObserver((entrees) => {
  entrees.forEach((entree) => {
    if (entree.isIntersecting) piedsVisibles.add(entree.target)
    else piedsVisibles.delete(entree.target)
  })
  mettreAJourSommaire()
})
piedsProjet.forEach((pied) => observateurPieds.observe(pied))

function mettreAJourSommaire() {
  // Story 9.2 : seulement les sections, le pied et le sommaire du projet affiché
  const projet = projets[vueActuelle]
  if (!projet || !projet.article) return
  const sommaire = document.querySelector(`.sommaire[data-projet="${vueActuelle}"]`)
  const sections = sectionsProjet.filter((section) => projet.article.contains(section))
  if (!sommaire || sections.length === 0) return
  const finDePageAtteinte = piedsVisibles.has(projet.article.querySelector('.projet__pied'))

  let active = finDePageAtteinte
    ? sections[sections.length - 1]
    : sections.find((section) => sectionsVisibles.has(section)) // la 1re dans l'ordre de la page

  if (!active) {
    // Aucune section dans la zone : soit on est au-dessus de « Contexte » (sur l'en-tête),
    // et « Contexte » s'allume, comme sur la maquette ; soit on est entre deux sections,
    // et on garde celle qui était allumée.
    const auDessus = sections[0].getBoundingClientRect().top > 150
    if (!auDessus) return
    active = sections[0]
  }

  sommaire.querySelectorAll('a').forEach((lien) => {
    // Chaque section porte aria-labelledby = l'id de son titre, celui que vise le lien
    const estActif = active && lien.getAttribute('href') === '#' + active.getAttribute('aria-labelledby')
    if (estActif) lien.setAttribute('aria-current', 'true') // annoncé « actuel » par les lecteurs d'écran
    else lien.removeAttribute('aria-current')
  })
}

// 4. Menu « Projets » (écrans de moins de 1180 px)
if (boutonProjets && listeProjets) {
  boutonProjets.addEventListener('click', () => {
    const ouvert = boutonProjets.getAttribute('aria-expanded') === 'true'
    if (ouvert) fermerMenuProjets()
    else ouvrirMenuProjets()
  })

  // Échap ferme le menu et rend le focus au bouton
  document.addEventListener('keydown', (evenement) => {
    if (evenement.key === 'Escape' && menuProjetsOuvert()) {
      fermerMenuProjets()
      boutonProjets.focus()
    }
  })

  // Un clic ailleurs que dans le menu le ferme
  document.addEventListener('click', (evenement) => {
    if (menuProjetsOuvert() && !evenement.target.closest('.projets')) fermerMenuProjets()
  })
}

function menuProjetsOuvert() {
  return boutonProjets && boutonProjets.getAttribute('aria-expanded') === 'true'
}

function ouvrirMenuProjets() {
  boutonProjets.setAttribute('aria-expanded', 'true') // annoncé « développé » par les lecteurs d'écran
  listeProjets.classList.add('est-ouvert')
}

function fermerMenuProjets() {
  if (!boutonProjets) return
  boutonProjets.setAttribute('aria-expanded', 'false')
  listeProjets.classList.remove('est-ouvert')
}

/* ---------------------------------------------------------
   US4.4 : animations de wireframes (dans des iframes)
   Sert à tous les projets (Connect, indice de prix, story 9.4) : il suffit que l'iframe
   porte la classe .bloc-animation__iframe.
   Elles jouent seulement quand elles sont visibles à l'écran.
   La page envoie un message « lecture » ou « pause » à chaque iframe ;
   le fichier de l'animation l'écoute (voir public/wireframes/).
   --------------------------------------------------------- */
const iframesAnimation = document.querySelectorAll('.bloc-animation__iframe')
const iframesVisibles = new Set() // les iframes actuellement à l'écran

function envoyerEtat(iframe) {
  // Pas de « lecture » si le visiteur a demandé de réduire les animations :
  // le fichier affiche déjà son image finale.
  const message = iframesVisibles.has(iframe) && !reduireAnimations.matches ? 'lecture' : 'pause'
  // contentWindow = la fenêtre de l'iframe ; location.origin = on ne parle qu'à notre propre site
  if (iframe.contentWindow) iframe.contentWindow.postMessage(message, location.origin)
}

// L'observateur prévient quand une iframe est visible à au moins 25 %, ou ne l'est plus.
// Quand on revient à la bibliothèque, la page projet est cachée : les iframes « sortent » et se mettent en pause.
const observateurAnimations = new IntersectionObserver(
  (entrees) => {
    entrees.forEach((entree) => {
      if (entree.isIntersecting) iframesVisibles.add(entree.target)
      else iframesVisibles.delete(entree.target)
      envoyerEtat(entree.target)
    })
    // Story 7.4 : la main du scratch reste cachée tant qu'une animation est à l'écran
    signalerWireframeVisible(iframesVisibles.size > 0)
  },
  { threshold: 0.25 }
)

iframesAnimation.forEach((iframe) => {
  observateurAnimations.observe(iframe)
  // L'iframe peut finir de charger après être devenue visible : le premier message serait perdu.
  // On le renvoie donc une fois le chargement terminé.
  iframe.addEventListener('load', () => envoyerEtat(iframe))
})

/* ---------------------------------------------------------
   Au chargement (US4.1, story 9.2)
   --------------------------------------------------------- */
// On remonte toujours nous-mêmes en haut de la page affichée : le navigateur ne doit pas
// remettre de lui-même une ancienne position au bouton retour (la page sauterait).
history.scrollRestoration = 'manual'

// Si l'adresse est déjà celle d'un projet (…/#connect, …/#indice-prix), on l'affiche tout de suite.
// Cet appel est en dernier : afficherVue a besoin de tout ce qui est défini au-dessus.
afficherVue({ instantane: true })
