"""Storyboard v4 de l'animation de lancement (option B, 16/11/2026).

Changements par rapport à la v3 :
- de face, la main sort seulement le vinyle du casier, puis le monte vers la platine (la caméra suit) ;
- la caméra bascule de la vue de face à la vue de dessus par un « pliage », sans fondu ;
- tout le reste se passe en vue de dessus : ouverture de la pochette, sortie du disque, pose ;
- à l'arrivée, le contenu de la page projet remonte en glissant pendant que le disque glisse en fond ;
- le retour suit le même chemin à l'envers.

Usage : python storyboard_v4.py <dossier scene> <dossier de sortie>
"""
import sys, os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import storyboard as S  # noqa: E402  (réutilise dessins, mains, scène, mise en page)
from storyboard import (T, SCENE_BODY, SX, SY, PLX, PLY, COL, INK, BG, SURF, PINK, SOLEIL, LAV,  # noqa: E402
                        tenue, main, disque, pochette, tranche, fleche, ombre, top, platine_dessus, bras,
                        TOP_X, TOP_Y, TOP_S, DCX, DCY, DR, cadre, legende, frise_temps, page_vinyle, DEFS,
                        VB_ACCUEIL, VB_PRISE, VB_DESSUS)

# ------------------------------------------------------------------ cadrages
# Cadre « montée » : même échelle de platine à l'écran que la vue de dessus (≈ 51 % de la largeur),
# le bord avant du dessus du meuble (y = 540) à 65 % de la hauteur.
VB_MONTEE = (485, 349, 470, 294)
BORD_FACE = 540     # bord avant du dessus du meuble, vue de face (coordonnées scène)
BORD_DESSUS = 830   # même bord, vue de dessus (coordonnées vue-dessus)
K_FACE = 1440 / VB_MONTEE[2]     # unités scène de face -> pixels écran (cadre 1440 x 900)
K_DESSUS = 1440 / VB_DESSUS[2]   # unités vue de dessus -> pixels écran

# La pochette tenue reste à la même place à l'écran pendant toute la bascule : c'est le point d'ancrage.
ECRAN_POCHETTE = (560, 380)          # centre, en pixels écran (1440 x 900)
W_ECRAN = 586                        # côté de la pochette à l'écran


def ecran_vers_face(x, y):
    return VB_MONTEE[0] + x / K_FACE, VB_MONTEE[1] + y / K_FACE


def ecran_vers_dessus(x, y):
    return VB_DESSUS[0] + x / K_DESSUS, VB_DESSUS[1] + y / K_DESSUS


TROU = f'<rect x="{SX-8}" y="{SY}" width="16" height="96" fill="#0B0814"/>'


def pochette_tenue(cx, cy, w, s_main, avec_disque=0):
    """Pochette vue de face, tenue par la main droite (pince sur le bord droit).
    avec_disque > 0 : le disque dépasse à droite de cette fraction du rayon."""
    x, y = cx - w / 2, cy - w / 2
    d, p = tenue((x + w + 4, cy - w * 0.18), "pince", s_main, rot=-75)
    disk = disque(cx + avec_disque * w * 0.46, cy, w * 0.46) if avec_disque else ""
    return d + disk + pochette(x, y, w) + p


# ------------------------------------------------------------------ images clés (aller)
def f_trajet():
    b = SCENE_BODY + f'<rect x="-400" y="-100" width="2300" height="1100" fill="{BG}" fill-opacity="0.45"/>'
    for vb, lab in [(VB_PRISE, "2"), (VB_MONTEE, "3")]:
        b += f'<rect x="{vb[0]}" y="{vb[1]}" width="{vb[2]}" height="{vb[3]}" fill="none" stroke="{SOLEIL}" stroke-width="3" stroke-dasharray="10 6"/>'
        b += f'<circle cx="{vb[0]+18}" cy="{vb[1]+18}" r="14" fill="{SOLEIL}"/>' + T(vb[0] + 18, vb[1] + 24, lab, 16, BG, 800, "middle")
    fx, fy = ecran_vers_face(*ECRAN_POCHETTE)
    b += fleche(f"M{SX} {SY+40} C{SX-10} {SY-90} {fx-120} {fy-10} {fx-30} {fy}", PINK, 4)
    b += f'<circle cx="{SX}" cy="{SY+40}" r="8" fill="{PINK}"/>'
    b += f'<path d="M380 {BORD_FACE} H1060" stroke="{SOLEIL}" stroke-width="4"/>'
    b += T(1070, BORD_FACE + 6, "charnière de la bascule", 18, SOLEIL, 700)
    b += T(fx + 60, fy - 110, "puis la caméra bascule", 20, PINK, 700) + T(fx + 60, fy - 84, "en vue de dessus (pliage)", 20, PINK, 700)
    return VB_ACCUEIL, b


def f_montee():
    fx, fy = ecran_vers_face(*ECRAN_POCHETTE)
    w = W_ECRAN / K_FACE
    b = SCENE_BODY + TROU
    # trajet du vinyle : de la tranche (de profil) à la pochette (de face), qui grossit en montant vers la caméra
    b += f'<rect x="{SX-8}" y="{SY-90}" width="16" height="96" rx="2.5" fill="{COL}" opacity="0.35"/>'
    b += f'<rect x="{SX+40}" y="{SY-150}" width="60" height="96" rx="3" fill="{COL}" opacity="0.35" transform="rotate(-8 {SX+70} {SY-102})"/>'
    b += fleche(f"M{SX+10} {SY-100} Q{SX+60} {fy-40} {fx-w/2-14} {fy-10}", LAV, 2)
    b += pochette_tenue(fx, fy, w, 0.26)
    # la caméra monte
    b += fleche(f"M{VB_MONTEE[0]+30} {VB_MONTEE[1]+250} V{VB_MONTEE[1]+150}", SOLEIL, 3)
    b += T(VB_MONTEE[0] + 44, VB_MONTEE[1] + 210, "caméra", 11, SOLEIL, 800)
    return VB_MONTEE, b


def scene_bascule(t, retour=False):
    """Image intermédiaire de la bascule (t = 0 : vue de face, t = 1 : vue de dessus), en pixels écran 1440 x 900.
    Pliage autour du bord avant du dessus du meuble : la façade s'écrase vers le bas, le dessus s'ouvre vers le haut."""
    pivot = 900 * (0.65 + (0.92 - 0.65) * t)
    sy_face, sy_dessus = 1 - t, t
    b = f'<defs><clipPath id="clipHaut{int(t*100)}"><rect x="0" y="-10" width="1440" height="{pivot+10:.1f}"/></clipPath>'
    b += f'<clipPath id="clipBas{int(t*100)}"><rect x="0" y="{pivot:.1f}" width="1440" height="{900-pivot+10:.1f}"/></clipPath></defs>'
    # vue de face : toute la vue s'écrase vers la charnière (le haut monte, la façade descend)
    face = SCENE_BODY + TROU
    ox, oy = VB_MONTEE[0], BORD_FACE
    b += (f'<g transform="translate(0 {pivot:.1f}) scale({K_FACE:.4f} {K_FACE*max(sy_face,0.001):.4f}) translate({-ox} {-oy})">{face}</g>'
          f'<rect x="0" y="{pivot:.1f}" width="1440" height="{900-pivot:.1f}" fill="#000" fill-opacity="{0.55*t:.2f}"/>')
    # vue de dessus : s'ouvre depuis le bord (opaque, elle recouvre la vue de face au-dessus du bord)
    dessus = top(platine_dessus(-30) + f'<g transform="translate({TOP_X} {TOP_Y}) scale({TOP_S})">{bras(-30)}</g>')
    b += (f'<g clip-path="url(#clipHaut{int(t*100)})"><g transform="translate({-VB_DESSUS[0]*K_DESSUS:.1f} {pivot:.1f}) scale({K_DESSUS:.4f} {K_DESSUS*max(sy_dessus,0.001):.4f}) translate(0 {-BORD_DESSUS})">{dessus}</g>'
          f'<rect x="0" y="0" width="1440" height="{pivot:.1f}" fill="#000" fill-opacity="{0.45*(1-t):.2f}"/></g>')
    # charnière
    b += f'<path d="M0 {pivot:.1f} H1440" stroke="{SOLEIL}" stroke-width="5" stroke-dasharray="16 10"/>'
    # pochette tenue : immobile à l'écran
    cx, cy = ECRAN_POCHETTE
    b += pochette_tenue(cx, cy, W_ECRAN, 0.8)
    # flèches
    if not retour:
        b += fleche(f"M120 {pivot+40:.0f} V{pivot+150:.0f}", SOLEIL, 6) + fleche(f"M120 {pivot-40:.0f} V{pivot-170:.0f}", SOLEIL, 6)
        b += T(150, pivot + 110, "la façade s'écrase", 30, SOLEIL, 800) + T(150, pivot - 100, "le dessus s'ouvre", 30, SOLEIL, 800)
    else:
        b += fleche(f"M120 {pivot+150:.0f} V{pivot+40:.0f}", SOLEIL, 6) + fleche(f"M120 {pivot-170:.0f} V{pivot-40:.0f}", SOLEIL, 6)
        b += T(150, pivot + 110, "la façade revient", 30, SOLEIL, 800) + T(150, pivot - 100, "le dessus se referme", 30, SOLEIL, 800)
    return (0, 0, 1440, 900), b


def f_bascule():
    return scene_bascule(0.5)


def f_ouverture(retour=False):
    cx, cy = ecran_vers_dessus(*ECRAN_POCHETTE)
    w = W_ECRAN / K_DESSUS
    r = DR * 1.12
    x, y = cx - w / 2, cy - w / 2
    sortie = 0.42 if not retour else 0.3
    dcx = cx + sortie * w
    dg, pg = tenue((x - 6, cy + 30), "tient", 0.75, rot=-70, gauche=True)
    dd, pd = tenue((dcx + r - 6, cy + 30), "tient", 0.75, rot=-70)
    b = top(platine_dessus(-30) + f'<g transform="translate({TOP_X} {TOP_Y}) scale({TOP_S})">{bras(-30)}</g>'
            + ombre(cx + 40, cy + 40, w / 2, 40, 50, 0.45)
            + dg + dd + disque(dcx, cy, r, angle=25) + pochette(x, y, w) + pg + pd)
    if not retour:
        b += fleche(f"M{dcx+r+40} {cy-r+10} h140", LAV, 4)
    else:
        b += fleche(f"M{dcx+r+180} {cy-r+10} h-140", LAV, 4)
    return VB_DESSUS, b


def f_projet():
    vb, b = VB_ACCUEIL, page_vinyle("A", "lecture")
    b += f'<rect x="400" y="150" width="840" height="660" rx="18" fill="none" stroke="{SOLEIL}" stroke-width="3" stroke-dasharray="12 8"/>'
    b += fleche("M370 620 V420", SOLEIL, 6) + fleche("M1270 620 V420", SOLEIL, 6)
    b += f'<rect x="400" y="836" width="840" height="48" rx="24" fill="{BG}" fill-opacity="0.9" stroke="{SOLEIL}" stroke-width="2"/>'
    b += T(820, 868, "Le contenu remonte en glissant et apparaît, pendant le zoom du disque", 22, SOLEIL, 800, "middle")
    return vb, b


# ------------------------------------------------------------------ images clés (retour)
def r_rentre():
    return f_ouverture(retour=True)


def r_bascule():
    return scene_bascule(0.5, retour=True)


def r_descente():
    b = SCENE_BODY + TROU + tranche(SX, SY - 40)
    b += main((SX + 2, SY - 34), "pointe", 0.3, rot=-6)
    b += fleche(f"M{SX+30} {SY-60} V{SY-6}", LAV)
    fx, fy = ecran_vers_face(*ECRAN_POCHETTE)
    b += f'<rect x="{fx-40}" y="{fy-40}" width="80" height="80" rx="3" fill="{COL}" opacity="0.3"/>'
    b += fleche(f"M{fx-50} {fy+10} Q{SX+80} {fy+20} {SX+20} {SY-60}", LAV, 2)
    return (150, 220, 1140, 712), b


# ------------------------------------------------------------------ séquence et durées
ALLER = [
    (f_trajet, "Plan d'ensemble", "", ["Un seul trajet, sans fondu : la caméra suit le vinyle du casier", "jusqu'à la platine, puis bascule en vue de dessus."]),
    (S.f_accueil, "1 · Clic sur le vinyle", "0 s", ["La main-curseur reste immobile au clic, puis disparaît.", "Les mains animées prennent le relais."]),
    (S.f_prise, "2 · La main prend le vinyle", "0 → 0,5 s", ["Zoom vers la bibliothèque. La main droite pince la tranche", "et tire le vinyle hors du casier (trou sombre)."]),
    (f_montee, "3 · Montée vers la platine (nouveau)", "0,5 → 0,95 s", ["La caméra monte avec la main. En montant, le vinyle se tourne", "vers la caméra : la tranche devient la pochette, qui grossit."]),
    (f_bascule, "4 · Bascule en vue de dessus (nouveau)", "0,95 → 1,4 s", ["Pliage autour du bord du meuble : la façade s'écrase vers le bas,", "le dessus s'ouvre vers le haut. La pochette ne bouge pas à l'écran."]),
    (f_ouverture, "5 · Sortie du disque, vue de dessus (nouveau)", "1,4 → 1,9 s", ["Main gauche : tient la pochette. Main droite : sort le disque.", "Plus de demi-tour : le disque sort déjà face visible."]),
    (S.f_dessus_tenu, "6 · Pochette posée, disque au-dessus du plateau", "1,9 → 2,15 s", ["La main gauche pose la pochette à gauche, puis revient", "tenir le disque avec la main droite."]),
    (S.f_pose, "7 · Pose du disque", "2,15 → 2,5 s", ["Le disque descend (l'ombre se resserre), les mains s'ouvrent."]),
    (S.f_bras, "8 · Bras de lecture", "2,5 → 3,0 s", ["La main droite pince la tête du bras et le pivote", "de -30° jusqu'au bord du disque."]),
    (S.f_33, "9 · 33 tours", "3,0 → 3,3 s", ["L'index appuie sur « 33 » : le bouton s'allume.", "Le disque commence à tourner."]),
    (S.f_lecture, "10 · Les mains s'en vont", "3,3 → 3,7 s", ["Les mains sortent par le bas pendant que le disque", "prend sa vitesse."]),
    (f_projet, "11 · La page projet s'affiche", "3,7 → 4,4 s", ["Le disque grossit et glisse en fond, le décor s'efface.", "En même temps, le contenu remonte en glissant (nouveau)."]),
]
RETOUR = [
    (S.r_reprise, "R1 · Fin de lecture", "0 → 0,35 s", ["Le contenu redescend en s'effaçant. La main droite remet", "le bras au repos, la main gauche saisit le disque."]),
    (r_rentre, "R2 · Le disque rentre dans la pochette", "0,35 → 0,85 s", ["Vue de dessus. Main gauche : reprend la pochette.", "Main droite : glisse le disque dedans."]),
    (r_bascule, "R3 · Bascule en vue de face", "0,85 → 1,3 s", ["Le même pliage, à l'envers : le dessus se referme,", "la façade revient. La pochette ne bouge pas à l'écran."]),
    (r_descente, "R4 · Rangement et dézoom", "1,3 → 1,85 s", ["La pochette redevient une tranche en descendant ;", "l'index la pousse dans le casier. La caméra recule."]),
    (S.r_accueil, "R5 · Bibliothèque", "1,85 → 2,15 s", ["Les mains disparaissent, la main-curseur revient.", "Le vinyle est rangé à sa place."]),
]
FRISE_ALLER = [("prise", 0.5), ("montée", 0.45), ("bascule", 0.45), ("sortie", 0.5), ("pochette", 0.25), ("pose", 0.35),
               ("bras", 0.5), ("33", 0.3), ("mains", 0.4), ("page projet", 0.7)]
FRISE_RETOUR = [("R1", 0.35), ("R2", 0.5), ("R3", 0.45), ("R4", 0.55), ("R5", 0.3)]


def carte_bascule(x, y, w, h):
    lignes = [
        ("Deux calques, un pivot", "La vue de face et la vue de dessus sont deux calques. Le pivot est le bord avant"),
        ("", "du dessus du meuble : y = 540 de face, y = 830 dans vue-dessus.svg."),
        ("Pliage (2D, simple)", "Façade : scaleY 1 → 0, ancrée sur le pivot. Dessus : scaleY 0 → 1, ancré sur le pivot."),
        ("", "Le pivot descend de 65 % à 92 % de la hauteur de l'écran (la caméra monte)."),
        ("", "La façade s'assombrit en s'éloignant. Courbe : power2.inOut. Aucun fondu."),
        ("Point d'ancrage", "La pochette tenue garde sa place et sa taille à l'écran pendant toute la bascule."),
        ("Échelle", "Cadre « montée » 485 349 470 294 : la platine a la même largeur à l'écran"),
        ("", "que dans la vue de dessus, donc rien ne saute au début ni à la fin du pliage."),
        ("Si le pliage 2D ne suffit pas", "Variante 3D : les deux calques dans des <div> HTML, rotationX avec perspective"),
        ("", "(effet cube). Plus réaliste, plus de travail. À tester seulement si besoin."),
    ]
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{SURF}" stroke="{SOLEIL}" stroke-opacity="0.6"/>'
    s += T(x + 30, y + 46, "Comment faire la bascule (pour Claude Code)", 22, SOLEIL, 800)
    yy = y + 92
    for k, v in lignes:
        if k:
            yy += 12
            s += T(x + 30, yy, k, 16, INK, 800)
            yy += 22
        s += T(x + 30, yy, v, 14.5, INK, 400, op=0.78)
        yy += 22
    return s


def storyboard():
    W = 1600; X1, X2 = 60, 820; PW, PH = 720, 450; ROW = PH + 140
    out = ""
    y = 80
    out += T(60, y, "Animation de lancement d'un vinyle · storyboard v4 (option B)", 36, PINK, 400, fam="Tilt Neon")
    out += T(60, y + 36, "De face : seulement la prise du vinyle. La caméra suit, bascule en vue de dessus par un pliage (sans fondu), puis tout se passe au-dessus de la platine.", 16, INK, 400, op=0.75)
    y += 90
    tot_a = sum(d for _, d in FRISE_ALLER); tot_r = sum(d for _, d in FRISE_RETOUR)
    out += frise_temps(60, y, 1480, FRISE_ALLER, tot_a, f"ALLER : ENVIRON {tot_a:.1f} SECONDES".replace(".", ","))
    y += 110
    out += frise_temps(60, y, 1480 * tot_r / tot_a, FRISE_RETOUR, tot_r, f"RETOUR : ENVIRON {tot_r:.2f} SECONDES".replace(".", ","))
    y += 120
    out += T(60, y, "ALLER", 18, SOLEIL, 800, ls=4); y += 50
    for i, (fn, titre, temps, lignes) in enumerate(ALLER):
        x = X1 if i % 2 == 0 else X2
        vb, body = fn()
        out += legende(x, y, titre, temps, lignes) + cadre(vb, body, x, y + 70, PW, PH)
        if i % 2 == 1 or i == len(ALLER) - 1:
            y += ROW
    out += carte_bascule(60, y, 1480, 530)
    y += 600
    out += T(60, y, "RETOUR", 18, SOLEIL, 800, ls=4); y += 50
    for i, (fn, titre, temps, lignes) in enumerate(RETOUR):
        x = X1 if i % 2 == 0 else X2
        vb, body = fn()
        out += legende(x, y, titre, temps, lignes) + cadre(vb, body, x, y + 70, PW, PH)
        if i % 2 == 1 or i == len(RETOUR) - 1:
            y += ROW
    x = X2; yy = y - ROW + 70
    regles = [("Clic ou Échap pendant l'aller", "L'animation saute à la fin : page projet affichée, disque en lecture."),
              ("Clic pendant le retour", "La bibliothèque s'affiche directement, vinyle rangé."),
              ("Jamais de fondu entre les vues", "La caméra suit le vinyle ; seuls les cas ci-dessous gardent un fondu."),
              ("Fondu simple", "« Réduire les animations », mobile, arrivée directe sur #connect, retour navigateur."),
              ("Main-curseur", "Elle reste immobile au moment du clic (pas de rebond)."),
              ("Bouton « Passer »", "Visible et accessible au clavier pendant toute l'animation.")]
    out += f'<rect x="{x}" y="{yy}" width="{PW}" height="{PH}" rx="12" fill="{SURF}" stroke="{LAV}" stroke-opacity="0.5"/>'
    out += T(x + 30, yy + 46, "Règles", 22, LAV, 800)
    for i, (k, v) in enumerate(regles):
        out += T(x + 30, yy + 96 + i * 58, k, 16, INK, 800) + T(x + 30, yy + 118 + i * 58, v, 14.5, INK, 400, op=0.75)
    H = y + 40
    return (f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">'
            f'<style>@import url(\'https://fonts.googleapis.com/css2?family=Tilt+Neon&amp;family=Nunito:wght@400;700;800&amp;display=swap\');</style>'
            f'{DEFS}<rect width="{W}" height="{H}" fill="#07070C"/>{out}</svg>')


def sequence_bascule(n=5):
    """Planche annexe : la bascule en n images (pour régler le pliage)."""
    W, PW, PH = 1600, 288, 180
    o = T(60, 70, "La bascule image par image (0 % → 100 %)", 28, SOLEIL, 400, fam="Tilt Neon")
    for i in range(n):
        t = i / (n - 1)
        vb, b = scene_bascule(t) if 0 < t < 1 else (scene_bascule(0.001) if t == 0 else scene_bascule(0.999))
        x = 60 + i * (PW + 10)
        o += T(x, 120, f"{int(t*100)} %", 16, INK, 800) + cadre(vb, b, x, 135, PW, PH)
    H = 135 + PH + 40
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{DEFS}<rect width="{W}" height="{H}" fill="#07070C"/>{o}</svg>'


if __name__ == "__main__":
    out = sys.argv[2]
    open(f"{out}/storyboard-lancement-vinyle-v4.svg", "w", encoding="utf-8").write(storyboard())
    open(f"{out}/bascule-image-par-image.svg", "w", encoding="utf-8").write(sequence_bascule())
    print("storyboard v4 ok")
