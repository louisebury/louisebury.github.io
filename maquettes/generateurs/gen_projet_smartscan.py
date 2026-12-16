"""Maquette SVG de la page projet « Automatisation des benchmarks de masse » (Smartscan), desktop 1440 px.
Version 2 : univers « papier listing » (feuilles zébrées à bords perforés des imprimantes des années 80).

Réutilise les briques de gen_projet_indices.py : les deux fichiers doivent être dans le même dossier.
Usage : python gen_projet_smartscan.py <page.svg> [<ecrans.svg>] [<dossier des captures .jpg>]
"""
import sys, os, base64
import gen_projet_indices as g

# ------------------------------------------------------------------ réglages
ACC = "#8B5CF6"                                   # violet du projet
NUIT, NUIT2 = "#1F1930", "#171220"                # papier listing version nuit : une ligne sur deux / fond
COL, LARGE, PAS = 740, 860, 32                    # texte / blocs larges / hauteur d'une ligne de listing
g.ACC = ACC; g.LAVANDE = g.SOLEIL                 # notes de maquette en jaune
W, X0, X1, LX = g.W, g.X0, g.X0 + LARGE, g.LX
INK, BG, ORANGE, MONO, NEON = g.INK, g.BG, g.ORANGE, g.MONO, g.NEON
rule, note = g.rule, g.note


def t(x, y, s, size=16, **kw):
    assert size >= 12, f"texte trop petit ({size}) : {s}"
    return g.t(x, y, s, size, **kw)


def para(x, y, s, size=16, width=COL, **kw):
    for a in (" ?", " :", " %", " tôt", "100 000"):      # jamais seuls à la ligne
        s = s.replace(a, a.replace(" ", "~"))
    txt, y2 = g.para(x, y, s, size, width, **kw)
    return txt.replace("~", " "), y2


def neon(x, y, s, size, color=None):
    return g.neon(x, y, s, size, color or ACC)


def sous_titre(x, y, s):
    return f'<text x="{x}" y="{y}" font-family="{NEON}" font-size="25" fill="{INK}">{g.escape(s)}</text>'


# ------------------------------------------------------------------ le papier
def papier(x, y, w, n, pas=PAS, marge=34, ident=""):
    """Feuille de listing, version nuit : zébrures, trous d'entraînement, bords détachables."""
    h = n * pas
    s = f'<g class="papier"{ident}><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{NUIT2}" stroke="{ACC}" stroke-opacity="0.22"/>'
    s += "".join(f'<rect x="{x+marge}" y="{y+i*pas}" width="{w-2*marge}" height="{pas}" fill="{NUIT}"/>' for i in range(0, n, 2))
    for cx in (x + marge / 2, x + w - marge / 2):
        s += "".join(f'<circle cx="{cx}" cy="{y+(i+.5)*pas}" r="5" fill="{BG}" stroke="{INK}" stroke-opacity="0.2"/>' for i in range(n))
    for lx in (x + marge, x + w - marge):
        s += f'<line x1="{lx}" y1="{y}" x2="{lx}" y2="{y+h}" stroke="{INK}" stroke-opacity="0.14" stroke-dasharray="2 4"/>'
    return s + "</g>"


def feuillet(x, y, w, lignes, erreurs=(), coupe=None, pas=11):
    """Petite feuille dessinée : lignes imprimées, lignes en erreur, impression interrompue."""
    h = lignes * pas + 12
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{NUIT2}" stroke="{ACC}" stroke-opacity="0.3"/>'
    for i in range(lignes):
        yy = y + 6 + i * pas
        if i in erreurs:
            s += f'<rect x="{x+8}" y="{yy}" width="{w-16}" height="{pas}" fill="{ORANGE}" fill-opacity="0.55"/>'
        elif i % 2 == 0:
            s += f'<rect x="{x+8}" y="{yy}" width="{w-16}" height="{pas}" fill="{NUIT}"/>'
        if coupe is None or i <= coupe:
            s += f'<path d="M{x+13} {yy+pas/2} h{(w-26)*(0.42+0.13*(i*7%4)):.0f} m6 0 h{w*0.1:.0f}" stroke="{INK}" stroke-width="2.4" stroke-opacity="0.6"/>'
        s += f'<circle cx="{x+4}" cy="{yy+pas/2}" r="1.5" fill="{BG}"/><circle cx="{x+w-4}" cy="{yy+pas/2}" r="1.5" fill="{BG}"/>'
    return s


# ------------------------------------------------------------------ barres fixes
def barre_haut():
    s = f'<g id="barre-haut"><rect width="{W}" height="72" fill="{BG}" fill-opacity="0.94"/>' + rule(0, 72, W, 0.3, ACC) + neon(48, 47, "Louise Bury", 26, g.PINK)
    s += f'<rect x="420" y="21" width="130" height="30" rx="15" fill="none" stroke="{INK}" stroke-opacity="0.6"/>' + t(485, 41, "← Bibliothèque", 13, weight=600, anchor="middle")
    x = 610
    for lbl, col, on in [("Connect", g.PINK, 0), ("Indice de prix", g.SOLEIL, 0), ("Benchmarks", ACC, 1), ("Checkout Picard", g.BLEU, 0), ("Me découvrir", ORANGE, 0)]:
        s += f'<circle cx="{x}" cy="36" r="5" fill="{col}" fill-opacity="{1 if on else 0.6}"/>' + t(x + 12, 41, lbl, 13.5, weight=800 if on else 600, op=1 if on else 0.65)
        x += 46 + int(len(lbl) * 7.4)
    s += f'<rect x="1300" y="21" width="96" height="30" rx="15" fill="none" stroke="{INK}" stroke-opacity="0.6"/>' + t(1348, 41, "Son coupé", 12, weight=600, anchor="middle")
    return s + "</g>"


def sommaire(active=0):
    s = f'<g id="sommaire-sections"><rect x="{X0-24}" y="73" width="{LARGE+48}" height="49" fill="{BG}" fill-opacity="0.94"/>'
    x = X0
    for i, lbl in enumerate(g.SECTIONS):
        on = i == active; w = len(lbl) * 8.8
        s += t(x, 104, lbl, 15.5, weight=800 if on else 600, op=1 if on else 0.6)
        if on: s += f'<rect x="{x}" y="114" width="{w:.0f}" height="4" fill="{ACC}"/>'
        x += w + 40
    return s + "</g>"


def section(y, nom, titre):
    """Changement de section : la pliure perforée du papier, d'un bord à l'autre de l'écran."""
    s = f'<g id="titre-{nom.lower()}"><line x1="{X0}" y1="{y}" x2="{W}" y2="{y}" stroke="{ACC}" stroke-width="5" stroke-linecap="round" stroke-dasharray="0 14"/>'
    s += t(X0, y + 58, nom, 18, weight=800, fill=ACC) + neon(X0, y + 108, titre, 46, INK)
    return s + "</g>", y + 186


def zebre(x, y, w, lignes, size=18, pad=24, haut=60):
    """Liste en bandes de listing, version nuit."""
    s = ""
    for i, l in enumerate(lignes):
        s += f'<rect x="{x}" y="{y}" width="{w}" height="{haut}" fill="{NUIT if i % 2 == 0 else NUIT2}"/><circle cx="{x+22}" cy="{y+haut/2}" r="5.5" fill="{BG}" stroke="{INK}" stroke-opacity="0.25"/>'
        s += l(x + 22 + pad, y) if callable(l) else t(x + 22 + pad, y + haut / 2 + 6, l, size, weight=600)
        y += haut
    return s, y


# ------------------------------------------------------------------ le rapport imprimé (signature de la page)
# (trajet, mode, début et fin de la fourchette du marché, prix du client, verdict). Positions fictives de 0 à 1.
ANALYSE = [("Lyon → Hambourg", "Route", .34, .60, .78, "au-dessus"), ("Shanghai → Le Havre", "Mer", .22, .58, .41, "au marché"),
           ("Paris → New York", "Air", .45, .72, .30, "en dessous"), ("Lille → Anvers", "Route", 0, 0, 0, "ligne en erreur"),
           ("Marseille → Tunis", "Mer", .30, .52, .47, "au marché"), ("Milan → Lyon", "Route", .40, .66, .86, "au-dessus"),
           ("Francfort → Dubaï", "Air", .26, .62, .55, "au marché"), ("Nantes → Bilbao", "Route", .38, .61, .24, "en dessous")]


def rapport(y):
    """Petit listing sombre : fiche d'identité (4 lignes), puis un extrait d'analyse fictif (4 lignes)."""
    nf, n = 4, 8
    s = papier(X0, y, LARGE, n, ident=' id="rapport-imprime"')
    xi = X0 + 52
    champs = [("Entreprise", ["Upply"], 104), ("Produit", ["Smart ·", "Smartscan"], 112), ("Pour", ["Chargeurs,", "transporteurs,", "cabinets de conseil"], 170),
              ("Mon rôle", ["Product Manager"], 152), ("Équipe", ["Produit : 1 PM (moi), UX design", "Data : CDO", "Dev : équipe de développement"], 230)]
    s += f'<rect x="{X0+34}" y="{y}" width="{LARGE-68}" height="{nf*PAS-8}" fill="{NUIT2}"/><g id="fiche-identite">'
    x = xi
    for nom, vals, l in champs:
        s += t(x, y + 34, nom, 13, fam=MONO, op=0.6)
        s += "".join(t(x, y + 62 + j * 22, v, 15 if nom != "Équipe" else 14, weight=800) for j, v in enumerate(vals))
        x += l
    s += "</g>"
    yl = y + nf * PAS
    s += f'<line x1="{X0}" y1="{yl-8}" x2="{X1}" y2="{yl-8}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="7 5" stroke-opacity="0.3"/>'
    xt, xm, xg, lg, xv = xi, xi + 206, xi + 286, 300, xi + 616
    yh = yl + 21
    s += t(xt, yh, "Trajet · exemple fictif", 13, fam=MONO, op=0.6) + t(xm, yh, "Mode", 13, fam=MONO, op=0.6) + t(xv, yh, "Résultat", 13, fam=MONO, op=0.6)
    s += f'<rect x="{xg}" y="{yh-9}" width="26" height="9" fill="{ACC}" fill-opacity="0.6"/>' + t(xg + 34, yh, "marché", 13, fam=MONO, op=0.6)
    s += f'<path d="M{xg+120} {yh-13} v16" stroke="{INK}" stroke-width="4"/>' + t(xg + 132, yh, "prix du client", 13, fam=MONO, op=0.6)
    for i, (tr, mo, a, b, p, v) in enumerate([ANALYSE[0], ANALYSE[3], ANALYSE[2]]):
        ly = yl + (1 + i) * PAS; by = ly + 21
        s += f'<g class="ligne-analyse" id="ligne-{i+1}">'
        if v == "ligne en erreur":
            s += f'<rect x="{X0+34}" y="{ly}" width="{LARGE-68}" height="{PAS}" fill="{ORANGE}" fill-opacity="0.38"/>' + t(xg, by, "code postal manquant, non facturée", 13.5, fam=MONO)
        else:
            s += f'<line x1="{xg}" y1="{ly+16}" x2="{xg+lg}" y2="{ly+16}" stroke="{INK}" stroke-opacity="0.25"/>'
            s += f'<rect x="{xg+a*lg:.0f}" y="{ly+9}" width="{(b-a)*lg:.0f}" height="14" fill="{ACC}" fill-opacity="0.6"/><path d="M{xg+p*lg:.0f} {ly+4} v24" stroke="{INK}" stroke-width="4"/>'
        s += t(xt, by, tr, 14, fam=MONO, op=0.9) + t(xm, by, mo, 14, fam=MONO, op=0.9) + t(xv, by, v, 14, fam=MONO, weight=600) + "</g>"
    return s, y + n * PAS


# ------------------------------------------------------------------ page
def page():
    m, b = {}, ""
    # ================= EN-TÊTE =================
    y = 176
    b += t(X0, y, "Étude de cas · Automatisation · Transport B2B", 17, weight=700, fill=ACC)
    b += neon(X0, y + 72, "Automatisation", 66, INK) + neon(X0, y + 146, "des benchmarks de masse", 66)
    s, y = para(X0, y + 200, "Smartscan compare des milliers de prix de transport au marché, à partir d'un simple fichier Excel. L'outil était puissant, "
                "mais si long à préparer que les clients revenaient peu. J'ai piloté sa refonte et l'ajout des rapports récurrents, "
                "de la discovery au suivi après lancement.", 19, 820, lh=30, op=0.92); b += s
    y += 44; m["rapport"] = y
    s, y = rapport(y); b += s

    # ================= CONTEXTE =================
    y += 110; m["ctx"] = y
    s, y = section(y, "Contexte", "Puissant, mais pénible"); b += s
    b += '<g id="fiche-produit">' + sous_titre(X0, y, "Smartscan, c'est quoi ?")
    s, ya = para(X0, y + 42, "Un benchmark compare un prix de transport à celui du marché. Smartscan le fait en masse : le client importe un fichier Excel, "
                 "l'outil analyse chaque ligne et génère un rapport.", 18, 400, lh=28, weight=700); b += s
    s, ya = para(X0, ya + 42, "Un outil de Smart, la solution d'Upply qui aide les professionnels du transport à négocier leurs prix.", 16, 400, lh=25, op=0.78); b += s
    def spec(nom, val, sous):
        return lambda x, yy: t(x - 2, yy + 36, nom, 15, op=0.7) + f'<text x="{x+74}" y="{yy+37}" font-family="{NEON}" font-size="22" fill="{INK}">{val}</text>' + t(x + 74, yy + 57, sous, 14, op=0.7)
    s, yb = zebre(X0 + 450, y - 24, 410, [spec("Volume", "100 000 lignes", "maximum par fichier"), spec("Modes", "3 modes", "route, mer, air"),
                                         spec("Données", "+ de 2 milliards", "de données de transport"), spec("Format", "Excel", "à l'import et au rapport")], haut=70); b += s
    y = max(ya, yb) + 42
    b += t(X0, y, "Ses usages :", 16, weight=800) + t(X0 + 108, y, "appels d'offres, revues budgétaires, négociations tarifaires.", 16, op=0.9) + "</g>"
    y += 78
    b += sous_titre(X0, y, "Le point de départ")
    s, y = para(X0, y + 40, "La valeur de Smartscan se révèle dans la durée, en suivant l'évolution de ses prix. Or beaucoup de clients généraient un rapport, "
                "puis ne revenaient que rarement.", 18, lh=29, op=0.92); b += s
    y += 78; m["freins"] = y
    b += sous_titre(X0, y, "Ce qui décourageait les clients")
    s, y = para(X0, y + 36, "Les retours clients et la discovery ont fait ressortir quatre freins :", 17, op=0.8); b += s
    s, y = zebre(X0, y + 24, LARGE, ["Un fichier Excel long à préparer, avec des critères stricts à respecter", "Des erreurs découvertes trop tard, une fois le rapport généré",
                                    "Une attente sans visibilité : certains croyaient à un bug et renvoyaient leur fichier", "Tout à refaire à chaque analyse, même pour suivre les mêmes lignes"]); b += s
    s, y = para(X0, y + 42, "Un même constat derrière ces freins : chaque rapport coûtait trop d'efforts pour donner envie d'en refaire un.", 18, lh=28, weight=700); b += s
    y += 80; m["avant"] = y
    b += sous_titre(X0, y, "Avant")
    s, h = g.emplacement("wireframe-smartscan-avant", X0, y + 22, LARGE, "Animation : l'ancien Smartscan", "Modèle Excel à remplir, attente sans suivi, erreurs découvertes dans le rapport"); b += s
    y += h + 130

    # ================= PROBLÉMATIQUE =================
    m["prob"] = y
    s, y = section(y, "Problématique", "Donner envie de revenir"); b += s
    y += 14
    b += '<g id="question">' + "".join(neon(X0, y + i * 54, l, 39) for i, l in enumerate(["Comment donner envie de revenir", "sur Smartscan, quand préparer une analyse", "prend déjà trop de temps ?"])) + "</g>"
    s, y = para(X0, y + 2 * 54 + 56, "En filigrane : comment s'adapter au rythme des clients qui suivent les mêmes lignes toute l'année, comme les chargeurs et les cabinets de conseil ?",
                18, lh=29, op=0.88); b += s
    y += 84; m["contr"] = y
    cw = 452; px = X0 + cw + 40; pw = LARGE - cw - 40
    b += sous_titre(X0, y, "Contraintes"); yc = y + 42
    for tt, d in [("Un outil déjà en place.", "Les clients connaissaient Smartscan : la nouvelle expérience devait se comprendre sans effort."),
                  ("Des volumes très lourds.", "Jusqu'à 100 000 lignes par fichier : la refonte ne devait pas dégrader les performances.")]:
        b += t(X0, yc, tt, 18, weight=800)
        s, yc = para(X0, yc + 28, d, 17, cw, lh=27, op=0.85); b += s
        yc += 42
    b += papier(px, y - 26, pw, 7, ident=' id="indicateur"') + f'<rect x="{px+34}" y="{y-26}" width="{pw-68}" height="{7*PAS}" fill="{NUIT2}"/>'
    b += t(px + 52, y + 12, "Indicateur suivi", 14, fam=MONO, fill=ACC) + t(px + 52, y + 32, "(jusqu'à M+6)", 14, fam=MONO, fill=INK)
    s, yk = para(px + 52, y + 68, "Le nombre de rapports récurrents programmés par les clients", 18, pw - 96, lh=25, weight=800, fill=INK); b += s
    s, yk = para(px + 52, yk + 32, "Programmer un rapport, c'est prévoir de revenir.", 15.5, pw - 96, lh=22, fill=INK); b += s
    assert yk < y - 26 + 7 * PAS - 10, "texte de l'indicateur trop long"
    y = max(yc - 42, y + 7 * PAS - 26) + 120

    # ================= RÉALISATIONS =================
    m["real"] = y
    s, y = section(y, "Réalisations", "Moins d'efforts, plus de visibilité"); b += s

    def etape(y, tag, nom, phrase):
        s = sous_titre(X0, y, nom) + t(X0, y + 27, tag, 15, weight=700, fill=ACC)
        p, y2 = para(X0 + 216, y - 2, phrase, 17, LARGE - 216, lh=27, op=0.9)
        return s + p, max(y2, y + 27)
    s, y = etape(y, "Discovery", "Comprendre", "Besoins clients et sales ; ateliers produit, métiers, dev ; étude de la concurrence ; prototypes validés en clientèle."); b += s
    y += 64; m["livr"] = y
    lw, n = 410, 9
    xr = X1 - lw
    b += '<g id="livraison-1">' + papier(X0, y + 24, lw, n) + "</g>"
    # livraison 2 : une pile de feuilles, le rapport qui revient
    b += '<g id="livraison-2">' + "".join(f'<g opacity="{o}">{papier(xr + d, y + 24 - d * 2, lw - d * 2, n)}</g>' for d, o in [(18, 0.35), (9, 0.62)])
    b += papier(xr, y + 24, lw, n) + "</g>"
    for x, tag, nom, items in [(X0, "Livraison 1", "Le rapport unique", ["Modèle Excel simplifié", "Erreurs signalées plus tôt", "Barre de progression et statuts", "Rapports triés par mode de transport", "Consommation du compte en %"]),
                               (xr, "Livraison 2", "La récurrence", ["Rapport hebdomadaire ou mensuel", "Même fichier, prix du marché à jour", "Envoi automatique par e-mail"])]:
        b += f'<rect x="{x+34}" y="{y+24}" width="{lw-68}" height="{3*PAS}" fill="{NUIT2}"/>'
        b += t(x + 52, y + 62, tag, 14, fam=MONO, fill=ACC) + f'<text x="{x+52}" y="{y+95}" font-family="{NEON}" font-size="27" fill="{INK}">{nom}</text>'
        for i, it in enumerate(items):
            b += t(x + 52, y + 24 + (3 + i) * PAS + 22, it, 16, weight=700, fill=INK)
    y += 24 + n * PAS + 68
    s, y = etape(y, "Suivi", "Écouter", "Entretiens utilisateurs ; suivi des rapports programmés."); b += s
    y += 92; m["zoom"] = y
    b += sous_titre(X0, y, "Zoom : des erreurs traitées plus tôt")
    zw = 410; ym = y
    for x, f, tt, d in [(X0, dict(erreurs=(2,), coupe=2), "Fichier en erreur", "Il est bloqué dès sa prise en charge, avec un message clair. Le client corrige et réimporte, sans attendre un rapport inutilisable."),
                        (xr, dict(erreurs=(3, 7)), "Lignes en erreur", "Le rapport sort quand même. Elles y sont signalées, leur nombre s'affiche sur la page, et elles ne sont pas facturées.")]:
        b += feuillet(x, y + 34, 104, 13, **f) + t(x + 130, y + 50, tt, 19, weight=800)
        s, ye = para(x + 130, y + 80, d, 16, zw - 130, lh=25, op=0.88); b += s
        ym = max(ym, ye, y + 34 + 155)
    y = ym + 92; m["apres"] = y
    b += sous_titre(X0, y, "Après")
    s, h = g.emplacement("wireframe-smartscan-apres", X0, y + 22, LARGE, "Animation : le nouveau Smartscan", "Erreur signalée à l'import, progression, rapport récurrent, envoi par e-mail"); b += s
    y += h + 64
    b += t(X0, y, "Le client prépare son fichier une fois. Les rapports suivants arrivent dans sa boîte mail.", 18, weight=700)
    y += 120

    # ================= RÉSULTATS =================
    m["res"] = y
    s, y = section(y, "Résultats", "La récurrence a trouvé son public"); b += s
    b += '<g id="chiffre-cle">' + neon(X0, y + 66, "75", 80) + t(X0 + 124, y + 32, "rapports récurrents programmés", 22, weight=800) + t(X0 + 124, y + 60, "par les clients, à M+6", 22, weight=800) + "</g>"
    y += 108
    b += t(X0, y, "Chiffres modifiés par souci de confidentialité.", 14, op=0.72)
    y += 86; m["retiens"] = y
    b += sous_titre(X0, y, "Ce que j'en retiens")
    s, y = para(X0, y + 40, "Automatiser répondait à un vrai besoin, celui des clients qui suivent les mêmes lignes dans le temps. Mais la récurrence n'aide pas ceux dont "
                "les lignes changent à chaque analyse. Pour eux, l'attente est mieux expliquée, pas plus courte :", 18, lh=29, op=0.92); b += s
    y += 29; b += t(X0, y, "il restait à gagner du temps de traitement.", 18, weight=800)
    y += 80
    b += sous_titre(X0, y, "Prochaine piste")
    s, y = para(X0, y + 42, "Et si un rapport volumineux était généré beaucoup plus vite ?", 20, weight=800); b += s
    s, y = para(X0, y + 36, "C'était la question à creuser ensuite avec les équipes data et dev, pour les clients qui analysent régulièrement de nouvelles lignes.", 18, lh=29, op=0.9); b += s
    y += 110

    # ================= PIED DE PAGE =================
    b += f'<line x1="{X0}" y1="{y}" x2="{W}" y2="{y}" stroke="{ACC}" stroke-width="5" stroke-linecap="round" stroke-dasharray="0 14"/>'
    y += 70
    b += f'<rect x="{X0}" y="{y-24}" width="250" height="40" rx="20" fill="none" stroke="{INK}" stroke-opacity="0.6"/>' + t(X0 + 125, y + 2, "← Retour à la bibliothèque", 14, weight=700, anchor="middle")
    for x, a, l1, l2, c in [(X1 - 230, "end", "Projet précédent", "← Indice de prix", g.SOLEIL), (X1, "end", "Projet suivant", "Checkout Picard →", g.BLEU)]:
        b += t(x, y - 12, l1, 14, op=0.7, anchor=a) + t(x, y + 13, l2, 17, weight=800, anchor=a) + f'<rect x="{x-146}" y="{y+23}" width="146" height="3" fill="{c}"/>'
    return b, y + 110, m


def annotations(m):
    n = note(LX, m["rapport"] + 10, ["Fiche d'identité + extrait d'analyse fictif", "sur un petit listing sombre. Les lignes", "s'impriment une à une à l'arrivée (1,5 s).", "Affiché entier si animations réduites."])
    n += note(LX, m["ctx"] + 30, ["Changement de section = la pliure perforée", "du papier, jusqu'au bord de l'écran."])
    n += note(LX, m["freins"] + 60, ["Mêmes lignes zébrées, version nuit."])
    n += note(LX, m["avant"] + 60, ["Animation « avant » : étape 3.", "Iframe 1200 × 692 + barre Pause."])
    n += note(LX, m["livr"] + 60, ["Livraison 1 : une feuille. Livraison 2 :", "une pile, le rapport qui revient. Au scroll,", "les feuilles de derrière glissent en place.", "Mobile : l'une sous l'autre."])
    n += note(LX, m["zoom"] + 30, ["À gauche, l'impression s'arrête à la ligne", "en erreur. À droite, elle va au bout."])
    n += note(LX, m["apres"] + 60, ["Animation « après » : étape 3."])
    n += note(LX, m["res"] + 170, ["Un seul chiffre, en grand. Il compte de", "0 à 75 à son arrivée à l'écran."])
    return n


def page_complete():
    b, H, m = page()
    return (f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{g.DEFS}<rect width="{W}" height="{H}" fill="{BG}"/>'
            + g.disque_fond(20) + f'<g id="contenu">{b}</g><g id="annotations">{annotations(m)}</g>' + sommaire(0) + barre_haut() + "</svg>")


def ecrans():
    b, H, m = page()
    vues = [(0, 0, "Arrivée : le titre et le rapport qui s'imprime"), (m["ctx"] - 170, 0, "Contexte : le produit et le point de départ"),
            (m["freins"] - 190, 0, "Contexte : les quatre freins"), (m["prob"] - 170, 1, "Problématique : la question, les contraintes, l'indicateur"),
            (m["real"] - 170, 2, "Réalisations : les deux livraisons"), (m["zoom"] - 190, 2, "Réalisations : les erreurs, puis l'animation « après »"),
            (m["res"] - 170, 3, "Résultats : 75 rapports, puis la prochaine piste")]
    VH, CAP, GAP = 900, 64, 48
    total = len(vues) * (CAP + VH + GAP)
    out = f'<rect width="{W}" height="{total}" fill="#06060A"/>'
    for i, (off, act, leg) in enumerate(vues):
        y0 = i * (CAP + VH + GAP)
        out += t(48, y0 + 40, f"Écran {i+1}", 20, weight=800, fill=ACC) + t(150, y0 + 40, leg, 18, op=0.8)
        out += (f'<svg x="0" y="{y0+CAP}" width="{W}" height="{VH}" viewBox="0 0 {W} {VH}"><rect width="{W}" height="{VH}" fill="{BG}"/>'
                + g.disque_fond(20 + i * 40) + f'<g transform="translate(0 {-off:.0f})">{b}</g>' + sommaire(act) + barre_haut() + "</svg>")
    return f'<svg width="{W}" height="{total}" viewBox="0 0 {W} {total}" xmlns="http://www.w3.org/2000/svg">{g.DEFS}{out}</svg>'


if __name__ == "__main__":
    if len(sys.argv) > 3:
        for f in ["wireframe-smartscan-avant", "wireframe-smartscan-apres"]:
            c = os.path.join(sys.argv[3], f + ".jpg")
            if os.path.exists(c):
                g.IMAGES[f] = "data:image/jpeg;base64," + base64.b64encode(open(c, "rb").read()).decode()
    open(sys.argv[1], "w", encoding="utf-8").write(page_complete())
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(ecrans())
    print("ok")
