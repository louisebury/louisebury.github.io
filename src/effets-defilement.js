/* ---------------------------------------------------------
   US4.5 : effets au défilement sur les pages projet (GSAP ScrollTrigger)
   Story 9.5 : le même code sert à tous les projets, réglé par une fiche par projet (REGLAGES).
   - les blocs apparaissent en fondu avec une petite montée, une seule fois ;
   - la question s'allume quand elle arrive au centre de l'écran ;
   - les barres « objectif → réel » se remplissent à leur arrivée ;
   - (indice de prix) la courbe d'en-tête se dévoile à chaque arrivée sur la page,
     le bandeau de cotation défile en continu.
   Règle d'or : sans JavaScript, ou avec « réduire les animations », tout est affiché.
   Rien n'est caché en CSS seul : c'est ce fichier qui masque les blocs, juste avant de les animer.
   --------------------------------------------------------- */
import { gsap } from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

const reduireAnimations = window.matchMedia('(prefers-reduced-motion: reduce)')

// Une fiche par projet (clé = id de l'<article>). Tous les sélecteurs sont cherchés DANS l'article.
const REGLAGES = {
  connect: {
    blocs: '.projet__section .carte, .projet__section .cadre-neon, .projet__section .bloc-animation',
    question: { selecteur: '.carte-question', classe: 'carte-question--allumee' },
    barres: { zone: '.indicateurs', barre: '.barre', classe: 'barre--remplie' },
  },
  'indice-prix': {
    // Pas les iframes (.ip-bloc--dessus), ni le bandeau, ni l'en-tête de page, ni les titres de section
    blocs: '.ip-ufi, .ip-bloc:not(.ip-bloc--dessus), .ip-probleme, .ip-duo, .ip-train, .ip-resultats',
    // Sans JavaScript, la question est allumée dans le HTML : on l'éteint au départ
    question: { selecteur: '.ip-question', classe: 'ip-question--allumee', eteindreAuDepart: true },
    barres: { zone: '.ip-resultats', barre: '.ip-barre', classe: 'ip-barre--remplie' },
    courbe: '.courbe-indice',
    bandeau: '.cotation',
    protegerSommaire: true, // un saut par le sommaire affiche tout de suite les blocs d'arrivée
  },
}

let coupe = false // vrai si le visiteur a demandé moins d'animations pendant la visite
let pret = false // le plugin est enregistré
// Un article → ce qu'on a créé pour lui (créé une seule fois, à sa première ouverture)
const effets = new Map()

/**
 * Appelée par main.js à chaque ouverture d'une page projet, une fois l'article affiché.
 * pageVisible : false pendant l'animation de lancement (la page se superpose à la scène),
 * true quand la page est vraiment là. C'est ce moment-là qui compte comme « arrivée ».
 */
export function activerEffetsDefilement({ pageVisible = false } = {}) {
  if (reduireAnimations.matches || coupe) return
  const article = document.querySelector('.projet:not([hidden])')
  const reglages = article && REGLAGES[article.id]
  if (!reglages) return

  if (!pret) {
    pret = true
    gsap.registerPlugin(ScrollTrigger)
    // Cette classe « autorise » le CSS de Connect à préparer ses effets (barres vides, voir projet.css)
    document.documentElement.classList.add('effets-defilement')
    // Les polices Google arrivent parfois après : elles changent la hauteur des textes, on recalcule
    document.fonts.ready.then(() => ScrollTrigger.refresh())
  }

  // Les déclencheurs des autres articles (cachés) sont mis en veille : un élément caché n'a pas
  // de position, ils se déclencheraient au hasard. Ceux de l'article affiché sont réveillés.
  ScrollTrigger.getAll().forEach((declencheur) => {
    if (article.contains(declencheur.trigger)) declencheur.enable(false, false)
    else declencheur.disable(false)
  })

  let effetsArticle = effets.get(article)
  if (!effetsArticle) {
    effetsArticle = creerEffets(article, reglages)
    effets.set(article, effetsArticle)
  }

  // La page vient de (re)devenir visible : les positions mémorisées sont fausses, on les recalcule
  ScrollTrigger.refresh()

  if (effetsArticle.courbe) jouerCourbe(effetsArticle.courbe, pageVisible)
}

// Crée, une seule fois par article, tous les effets décrits dans sa fiche
function creerEffets(article, reglages) {
  if (reglages.barres) article.classList.add('projet--effets') // autorise les barres vides (projet.css)
  const blocs = creerFonduDesBlocs(article, reglages.blocs)
  creerHaloQuestion(article, reglages.question)
  creerRemplissageBarres(article, reglages.barres)
  const courbe = reglages.courbe ? article.querySelector(reglages.courbe) : null
  const bandeau = reglages.bandeau ? demarrerBandeau(article.querySelector(reglages.bandeau)) : null
  return { blocs, courbe, bandeau, reglages }
}

// 1. Fondu + petite montée des blocs, au premier passage seulement
function creerFonduDesBlocs(article, selecteur) {
  const blocs = gsap.utils.toArray(article.querySelectorAll(selecteur))

  // On masque juste avant d'animer. Opacité seulement (pas « visibility ») :
  // un lecteur d'écran lit tout le texte, même avant l'apparition.
  gsap.set(blocs, { opacity: 0, y: 24 })

  // batch() regroupe les blocs qui entrent à l'écran en même temps, pour les faire apparaître en cascade
  ScrollTrigger.batch(blocs, {
    start: 'top 90%', // quand le haut du bloc atteint 90 % de la hauteur de l'écran
    once: true, // une seule fois : remonter puis redescendre ne rejoue rien
    onEnter: (lot) =>
      gsap.to(lot, { opacity: 1, y: 0, duration: 0.6, ease: 'power2.out', stagger: 0.08, overwrite: true }),
  })
  return blocs
}

// 2. La question s'allume (halo) quand son centre atteint le centre de l'écran
function creerHaloQuestion(article, reglage) {
  const question = reglage && article.querySelector(reglage.selecteur)
  if (!question) return
  if (reglage.eteindreAuDepart) question.classList.remove(reglage.classe)
  ScrollTrigger.create({
    trigger: question,
    start: 'center center',
    once: true,
    onEnter: () => question.classList.add(reglage.classe), // le halo est une transition CSS
  })
}

// 3. Les barres se remplissent quand leur bloc entre à l'écran.
//    Le remplissage est un ::before, que GSAP ne peut pas cibler : on ajoute une classe, le CSS anime.
function creerRemplissageBarres(article, reglage) {
  const zone = reglage && article.querySelector(reglage.zone)
  if (!zone) return
  ScrollTrigger.create({
    trigger: zone,
    start: 'top 75%',
    once: true,
    onEnter: () => zone.querySelectorAll(reglage.barre).forEach((barre) => barre.classList.add(reglage.classe)),
  })
}

// 4. Story 9.5 : la courbe se dévoile de gauche à droite (clip-path rogne sans déformer).
//    Page pas encore visible (lancement) : on la cache seulement. Page visible : elle se dévoile.
//    Elle ne rejoue qu'à une nouvelle arrivée : défiler dans la page ne rappelle pas cette fonction.
function jouerCourbe(courbe, pageVisible) {
  const cachee = { clipPath: 'inset(0% 100% 0% 0%)' }
  if (!pageVisible) {
    gsap.killTweensOf(courbe)
    gsap.set(courbe, cachee)
    return
  }
  gsap.fromTo(courbe, cachee, {
    clipPath: 'inset(0% 0% 0% 0%)',
    duration: 1.2,
    ease: 'power1.inOut',
    overwrite: true, // une arrivée pendant le dévoilement précédent repart de zéro, sans doublon
    clearProps: 'clipPath', // à la fin, plus aucun style posé : la courbe est entière
  })
}

// 5. Story 9.5 : le bandeau de cotation défile (animation CSS, voir projet.css).
//    Pause quand il est hors de l'écran (ou caché) et quand l'onglet est masqué.
function demarrerBandeau(bandeau) {
  if (!bandeau) return null
  let aLEcran = false
  const mettreAJour = () => bandeau.classList.toggle('cotation--en-pause', !aLEcran || document.hidden)
  new IntersectionObserver(([entree]) => {
    aLEcran = entree.isIntersecting
    mettreAJour()
  }).observe(bandeau)
  document.addEventListener('visibilitychange', mettreAJour)
  mettreAJour() // en pause jusqu'au premier avis de l'observateur
  bandeau.classList.add('cotation--defile')
  return bandeau
}

/**
 * Story 9.5 : appelée par main.js juste avant un saut par le sommaire.
 * Les blocs qui seront à l'écran à l'arrivée (ou dépassés) s'affichent tout de suite, sans fondu :
 * on ne voit jamais de zone vide. Seulement pour les projets qui le demandent (protegerSommaire).
 */
export function preparerSautSommaire(titre) {
  const article = titre.closest('.projet')
  const effetsArticle = effets.get(article)
  if (!effetsArticle || !effetsArticle.reglages.protegerSommaire || coupe) return
  // Positions mesurées depuis le haut de l'écran actuel : tout ce qui commence avant
  // « titre visé + une hauteur d'écran » sera visible à l'arrivée, ou déjà dépassé
  const limite = titre.getBoundingClientRect().top + window.innerHeight
  effetsArticle.blocs.forEach((bloc) => {
    if (bloc.getBoundingClientRect().top < limite) {
      gsap.killTweensOf(bloc)
      gsap.set(bloc, { opacity: 1, y: 0 })
    }
  })
}

// Si le visiteur active « réduire les animations » pendant sa visite : on coupe tout et on affiche tout
reduireAnimations.addEventListener('change', () => {
  if (!reduireAnimations.matches || coupe || effets.size === 0) return
  coupe = true
  ScrollTrigger.getAll().forEach((declencheur) => declencheur.kill())
  effets.forEach(({ blocs, courbe, bandeau, reglages }, article) => {
    gsap.killTweensOf(blocs)
    gsap.set(blocs, { clearProps: 'opacity,transform' }) // retire les styles ajoutés par GSAP
    if (reglages.question?.eteindreAuDepart) {
      article.querySelector(reglages.question.selecteur)?.classList.add(reglages.question.classe)
    }
    article.classList.remove('projet--effets') // les barres redeviennent pleines
    if (courbe) {
      gsap.killTweensOf(courbe)
      gsap.set(courbe, { clearProps: 'clipPath' })
    }
    if (bandeau) bandeau.classList.remove('cotation--defile')
  })
  document.documentElement.classList.remove('effets-defilement') // les barres de Connect redeviennent pleines
})
