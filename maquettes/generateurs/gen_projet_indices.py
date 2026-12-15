"""Maquette SVG de la page projet « Refonte de la page indice de prix » (desktop 1440 px).

Même gabarit de site que Connect (barre du haut, sommaire, demi-disque en fond à gauche, contenu décalé),
mais une mise en page éditoriale propre au sujet : bandeau de cotation, courbe d'indice, numéros de section,
tableau « demande → décision », train de livraisons, objectifs vs réel.

Usage : python gen_projet_indices.py <page.svg> [<ecrans.svg>]
"""
import sys, math, random
from html import escape

INK = "#F5F3FF"; BG = "#0B0B12"; SURF = "#17171F"
PINK = "#FF4FA0"; SOLEIL = "#FFC46B"; BLEU = "#3B82F6"; VIOLET = "#8B5CF6"
VNEON = "#B23FE0"; ORANGE = "#FB8C80"; LAVANDE = "#C084FC"; DARK = "#2A0E5A"; VERT = "#5EEAD4"
ACC = SOLEIL                      # couleur du vinyle « Indice de prix »
BODY = "Nunito, Inter, sans-serif"; NEON = "'Tilt Neon', Nunito, sans-serif"; MONO = "'IBM Plex Mono', 'DejaVu Sans Mono', monospace"

W = 1440
X0, X1 = 430, 1290                # colonne de contenu (même départ que la page Connect, option A)
LBL = X0                          # colonne des libellés (marge éditoriale)
MX, MW = 620, X1 - 620            # colonne principale
LX = 40                           # annotations de maquette (zone du disque)

DEFS = f"""<defs>
<style>@import url('https://fonts.googleapis.com/css2?family=Tilt+Neon&amp;family=Nunito:wght@400;600;700;800&amp;family=IBM+Plex+Mono:wght@400;500;600&amp;display=swap');</style>
<linearGradient id="gFondPage" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0B0B12"/><stop offset="0.5" stop-color="#110D17"/><stop offset="1" stop-color="#0B0B12"/></linearGradient>
<linearGradient id="gFonduDisque" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BG}" stop-opacity="0.15"/><stop offset="0.22" stop-color="{BG}" stop-opacity="0.35"/><stop offset="0.42" stop-color="{BG}" stop-opacity="0.85"/><stop offset="0.6" stop-color="{BG}" stop-opacity="0.97"/></linearGradient>
<linearGradient id="gFonduHB" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG}" stop-opacity="0.6"/><stop offset="0.25" stop-color="{BG}" stop-opacity="0"/><stop offset="0.8" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity="0.7"/></linearGradient>
<linearGradient id="gCourbe" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{ACC}" stop-opacity="0.15"/><stop offset="0.5" stop-color="{ACC}"/><stop offset="1" stop-color="{ORANGE}"/></linearGradient>
<linearGradient id="gAire" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{ACC}" stop-opacity="0.18"/><stop offset="1" stop-color="{ACC}" stop-opacity="0"/></linearGradient>
<linearGradient id="gTicker" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{BG}"/><stop offset="0.06" stop-color="{BG}" stop-opacity="0"/><stop offset="0.94" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient>
</defs>"""


# ------------------------------------------------------------------ primitives
def t(x, y, s, size=16, fam=BODY, weight=400, fill=INK, op=1.0, anchor="start", ls=0, italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}"{st} '
            f'fill="{fill}" fill-opacity="{op}" text-anchor="{anchor}" letter-spacing="{ls}">{escape(s)}</text>')


def wrap(s, size, width, k=0.53):
    mc = max(8, int(width / (size * k)))
    out, cur = [], ""
    for w in s.split():
        if len(cur) + len(w) + 1 > mc and cur:
            out.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + ([cur] if cur else [])


def para(x, y, s, size=16, width=MW, lh=None, k=None, **kw):
    lh = lh or round(size * 1.55)
    k = k or (0.56 if kw.get("weight", 400) >= 700 else 0.53)
    if kw.get("fam") == MONO:
        k = 0.62
    ls = wrap(s, size, width, k)
    return "".join(t(x, y + i * lh, l, size, **kw) for i, l in enumerate(ls)), y + (len(ls) - 1) * lh


def neon(x, y, s, size, color=ACC, anchor="start"):
    b = f'x="{x}" y="{y}" font-family="{NEON}" font-size="{size}" text-anchor="{anchor}"'
    s = escape(s)
    return (f'<g><text {b} fill="none" stroke="{color}" stroke-opacity="0.22" stroke-width="{size*0.2:.1f}" stroke-linejoin="round">{s}</text>'
            f'<text {b} fill="{color}">{s}</text>'
            f'<text {b} fill="none" stroke="#FFFFFF" stroke-opacity="0.5" stroke-width="{max(size*0.02,0.6):.1f}">{s}</text></g>')


def rule(x1, y, x2, op=0.16, color=INK, w=1, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color}" stroke-opacity="{op}" stroke-width="{w}"{d}/>'


def note(x, y, lines, w=350):
    h = 34 + len(lines) * 20
    s = f'<g class="annotation"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{LAVANDE}" fill-opacity="0.06" stroke="{LAVANDE}" stroke-opacity="0.7" stroke-dasharray="5 4"/>'
    s += t(x + 14, y + 22, "✎ NOTE DE MAQUETTE", 10.5, weight=800, fill=LAVANDE, ls=2)
    for i, l in enumerate(lines):
        s += t(x + 14, y + 43 + i * 20, l, 13, fill=LAVANDE, op=0.95)
    return s + "</g>"


def verif(x, y, label="à vérifier"):
    """Pastille de relecture (n'apparaît pas sur le site)."""
    w = len(label) * 6.6 + 16
    return (f'<g class="annotation"><rect x="{x}" y="{y-13}" width="{w:.0f}" height="18" rx="9" fill="{LAVANDE}" fill-opacity="0.12" stroke="{LAVANDE}" stroke-opacity="0.8" stroke-dasharray="3 2"/>'
            + t(x + w / 2, y, label, 10.5, weight=800, fill=LAVANDE, anchor="middle") + "</g>")


def etoiles(w, h, n, seed=11):
    rnd = random.Random(seed)
    return '<g id="etoiles">' + "".join(
        f'<circle cx="{rnd.random()*w:.0f}" cy="{rnd.random()*h:.0f}" r="{0.5+rnd.random():.1f}" fill="{INK}" fill-opacity="{0.08+rnd.random()*0.25:.2f}"/>'
        for _ in range(n)) + "</g>"


# ------------------------------------------------------------------ fond : demi-disque (option A, couleur du vinyle)
def disque_fond(angle=0):
    cx, cy, r = 60, 470, 600
    g = "".join(f'<circle cx="{cx}" cy="{cy}" r="{r*k:.0f}" fill="none" stroke="#33334A" stroke-width="2"/>' for k in (0.5, 0.58, 0.66, 0.74, 0.82, 0.9))
    lr = r * 0.33
    s = f'<g id="vinyle-fond" opacity="0.6"><circle cx="{cx}" cy="{cy}" r="{r}" fill="#0E0E16" stroke="{ACC}" stroke-opacity="0.85" stroke-width="8"/>{g}'
    s += (f'<g id="etiquette" transform="rotate({angle} {cx} {cy})"><circle cx="{cx}" cy="{cy}" r="{lr:.0f}" fill="{ACC}"/>'
          f'<path d="M{cx-lr*0.7:.0f} {cy+lr*0.15:.0f} H{cx+lr*0.7:.0f} M{cx-lr*0.55:.0f} {cy+lr*0.4:.0f} H{cx+lr*0.55:.0f}" stroke="{DARK}" stroke-opacity="0.5" stroke-width="10"/>'
          f'<path d="M{cx-lr*0.5:.0f} {cy-lr*0.35:.0f} H{cx+lr*0.5:.0f}" stroke="{DARK}" stroke-width="15" stroke-linecap="round"/></g>')
    s += f'<circle cx="{cx}" cy="{cy}" r="18" fill="{INK}"/></g>'
    s += f'<rect x="-300" y="0" width="1740" height="900" fill="url(#gFonduDisque)"/><rect x="-300" y="0" width="1740" height="900" fill="url(#gFonduHB)"/>'
    return s


# ------------------------------------------------------------------ barres fixes (identiques à Connect, projet actif = Indice de prix)
SECTIONS = ["Contexte", "Problématique", "Réalisations", "Résultats"]


def barre_haut():
    s = f'<g id="barre-haut"><rect x="0" y="0" width="{W}" height="72" fill="{BG}" fill-opacity="0.94"/>'
    s += rule(0, 72, W, 0.3, ACC)
    s += neon(48, 47, "Louise Bury", 26, PINK)
    s += f'<rect x="420" y="21" width="130" height="30" rx="15" fill="none" stroke="{INK}" stroke-opacity="0.6"/>' + t(485, 41, "← Bibliothèque", 13, weight=600, anchor="middle")
    x = 590
    for lbl, col, on in [("Connect", PINK, False), ("Indice de prix", SOLEIL, True), ("Benchmarks", BLEU, False),
                         ("Checkout Picard", VNEON, False), ("Expériences", ORANGE, False), ("Formations", VIOLET, False), ("Contact", INK, False)]:
        s += f'<circle cx="{x}" cy="36" r="5" fill="{col}" fill-opacity="{1 if on else 0.5}"/>' + t(x + 11, 40, lbl, 12, weight=800 if on else 600, op=1 if on else 0.55)
        x += 30 + int(len(lbl) * 7)
    s += f'<rect x="1300" y="21" width="96" height="30" rx="15" fill="none" stroke="{INK}" stroke-opacity="0.6"/>' + t(1348, 41, "Son coupé", 12, weight=600, anchor="middle")
    return s + "</g>"


def sommaire(active=0):
    """Sommaire fixe, réinterprété : index numérotés au lieu de pastilles."""
    s = f'<g id="sommaire-sections"><rect x="{X0-24}" y="84" width="{X1-X0+48}" height="44" fill="{BG}" fill-opacity="0.92"/>'
    s += rule(X0 - 24, 128, X1 + 24, 0.12)
    x = X0
    for i, lbl in enumerate(SECTIONS):
        on = i == active
        s += t(x, 112, f"0{i+1}", 12, fam=MONO, weight=600, fill=ACC if on else INK, op=1 if on else 0.45)
        s += t(x + 26, 112, lbl, 15, weight=800 if on else 600, op=1 if on else 0.6)
        w = 26 + len(lbl) * 8.4
        if on:
            s += f'<rect x="{x}" y="124" width="{w:.0f}" height="4" fill="{ACC}"/>'
        x += w + 44
    s += t(X1, 112, "Lecture · 4 min", 12, fam=MONO, op=0.45, anchor="end")
    return s + "</g>"


# ------------------------------------------------------------------ bandeau de cotation (signature du projet)
TICKER = [("Route · FR → DE", "104,2", +1.8), ("Maritime · Asie → Europe", "96,7", -0.6), ("Aérien · Europe → US", "112,9", +2.4),
          ("Ferroviaire · FR → IT", "101,3", +0.3), ("Route · FR → ES", "99,1", -1.1), ("Route · BE → NL", "103,6", +0.9)]


def bandeau(y, decal=0):
    s = f'<g id="bandeau-cotation"><rect x="0" y="{y}" width="{W}" height="34" fill="#0F0C14"/>'
    s += rule(0, y, W, 0.1) + rule(0, y + 34, W, 0.1)
    x = 24 - decal
    for k in range(3):
        for nom, val, var in TICKER:
            col = VERT if var >= 0 else PINK
            fl = "▲" if var >= 0 else "▼"
            s += t(x, y + 22, nom, 12.5, fam=MONO, op=0.6)
            x += len(nom) * 7.8 + 12
            s += t(x, y + 22, val, 12.5, fam=MONO, weight=600)
            x += 46
            s += t(x, y + 22, f"{fl} {abs(var):.1f} %".replace(".", ","), 12.5, fam=MONO, weight=600, fill=col)
            x += 80
            s += f'<circle cx="{x-16}" cy="{y+17}" r="2" fill="{INK}" fill-opacity="0.3"/>'
    s += f'<rect x="0" y="{y}" width="{W}" height="34" fill="url(#gTicker)"/>'
    return s + "</g>"


# ------------------------------------------------------------------ courbe d'indice (en-tête)
def courbe(x, y, w, h):
    rnd = random.Random(5)
    n = 60; pts = []
    v = 0.55
    for i in range(n):
        v += (rnd.random() - 0.47) * 0.09
        if i > 38: v += 0.012
        v = min(max(v, 0.12), 0.95)
        pts.append((x + w * i / (n - 1), y + h * (1 - v)))
    d = "M" + " L".join(f"{px:.1f} {py:.1f}" for px, py in pts)
    s = f'<g id="courbe-indice"><path d="{d} L{x+w} {y+h} L{x} {y+h} Z" fill="url(#gAire)"/>'
    base = y + h * 0.45
    s += rule(x, base, x + w, 0.25, INK, 1, "4 6")
    s += f'<path d="{d}" fill="none" stroke="url(#gCourbe)" stroke-width="2.5" stroke-linejoin="round"/>'
    s += f'<path d="{d}" fill="none" stroke="{ACC}" stroke-opacity="0.15" stroke-width="10" stroke-linejoin="round"/>'
    return s + "</g>"
    for i, lab in [(6, "avant"), (21, "discovery"), (35, "livraison 1"), (48, "livraison 2"), (59, "M+2")]:
        px, py = pts[i]
        s += f'<line x1="{px:.0f}" y1="{py:.0f}" x2="{px:.0f}" y2="{y+h+6}" stroke="{INK}" stroke-opacity="0.18"/>'
        s += f'<circle cx="{px:.0f}" cy="{py:.0f}" r="3.5" fill="{BG}" stroke="{ACC}" stroke-width="1.5"/>'
        s += t(px, y + h + 22, lab, 11, fam=MONO, op=0.55, anchor="middle")
    return s + "</g>"


# ------------------------------------------------------------------ en-tête de section
def titre_section(y, num, nom, sous):
    s = f'<g id="titre-{nom.lower()}">'
    s += rule(X0, y, X1, 0.5, ACC, 1)
    s += (f'<text x="{X0-6}" y="{y+108}" font-family="{NEON}" font-size="120" fill="none" stroke="{ACC}" stroke-opacity="0.55" stroke-width="1.5">{num}</text>')
    s += t(MX, y + 46, nom.upper(), 13, fam=MONO, weight=600, fill=ACC, ls=4)
    s += neon(MX, y + 96, sous, 36, INK)
    return s + "</g>", y + 150


def marge(y, lignes, color=INK):
    """Libellé dans la colonne de gauche (marge éditoriale)."""
    s = f'<rect x="{LBL}" y="{y-28}" width="28" height="3" fill="{ACC}"/>'
    return s + "".join(t(LBL, y + i * 21, l.upper(), 14, fam=MONO, weight=600, fill=ACC, ls=1) for i, l in enumerate(lignes))


# ------------------------------------------------------------------ emplacements des animations
SLOTS = []
CTRL = 44


IMAGES = {}   # fichier -> image (data URI) d'une image de l'animation, si on l'a capturée


def emplacement(fichier, x, y, w, titre, legende):
    h = round(w * 692 / 1200 + CTRL)
    SLOTS.append((fichier, x, y, w, h))
    if fichier in IMAGES:
        cid = "clip-" + fichier
        return (f'<g class="emplacement-animation" id="anim-{fichier}"><clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/></clipPath>'
                f'<image href="{IMAGES[fichier]}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" clip-path="url(#{cid})"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" stroke="{INK}" stroke-opacity="0.15"/></g>'), h
    s = f'<g class="emplacement-animation" id="anim-{fichier}">'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{BG}" stroke="{BLEU}" stroke-opacity="0.7" stroke-width="1.5" stroke-dasharray="7 6"/>'
    s += f'<rect x="{x+12}" y="{y+12}" width="{w-24}" height="{h-CTRL-12}" rx="4" fill="#F4F5F7" fill-opacity="0.9"/>'
    cy = y + (h - CTRL) / 2
    s += f'<circle cx="{x+w/2}" cy="{cy}" r="26" fill="{BLEU}" fill-opacity="0.25" stroke="{BLEU}"/><path d="M{x+w/2-8} {cy-12} l20 12 l-20 12 z" fill="{BLEU}"/>'
    s += t(x + w / 2, cy + 52, titre, 15, weight=800, fill=BLEU, anchor="middle")
    s += t(x + w / 2, cy + 74, legende, 13, fill="#4B5563", anchor="middle")
    return s + "</g>", h


# ------------------------------------------------------------------ page
def page():
    SLOTS.clear()
    m = {}
    b = ""
    # ================= EN-TÊTE =================
    y = 218
    b += t(X0, y, "ÉTUDE DE CAS · DATA PRODUIT · TRANSPORT B2B", 13, fam=MONO, weight=600, fill=ACC, ls=3)
    b += neon(X0, y + 74, "Refonte de la page", 60, INK)
    b += neon(X0, y + 146, "indice de prix", 60, ACC)
    # accroche (la courbe d'indice passe en fond de page, sans légende)
    s, ya = para(X0, y + 210, "Les Upply Freight Indexes suivent l'évolution des prix du transport. La page qui les présentait "
                 "n'avait pas connu d'évolution produit depuis un moment, et ne répondait plus aux usages : les clients voulaient comparer, "
                 "exporter et suivre leurs corridors d'un coup d'œil. J'ai piloté sa refonte, de la discovery au suivi après lancement.", 19, 700, lh=30, op=0.92)
    b += s
    y = ya + 70
    # fiche d'identité : une ligne « spec sheet », pas de cartes
    b += rule(X0, y, X1, 0.25)
    champs = [("ENTREPRISE", "Upply"), ("PRODUIT", "Smart · UFI"), ("POUR", "Chargeurs, transporteurs,", "cabinets de conseil"),
              ("MON RÔLE", "Product Manager"),
              ("ÉQUIPE", "Produit : 1 PM (moi), 1 UX designer", "Data : CDO, data scientists", "Dev : 2 tech leads front")]
    larg = [104, 112, 200, 146, 298]
    for i, ch in enumerate(champs):
        x = X0 + sum(larg[:i])
        if i: b += f'<line x1="{x-12:.0f}" y1="{y+14}" x2="{x-12:.0f}" y2="{y+108}" stroke="{INK}" stroke-opacity="0.12"/>'
        b += t(x, y + 30, ch[0], 11, fam=MONO, weight=600, op=0.5, ls=2)
        for j, v in enumerate(ch[1:]):
            if ch[0] == "ÉQUIPE":
                k, v2 = v.split(" : ")
                b += t(x, y + 56 + j * 22, k.upper(), 10.5, fam=MONO, weight=600, fill=ACC, ls=1)
                b += t(x + 66, y + 56 + j * 22, v2, 14.5, weight=700, op=0.95)
            else:
                b += t(x, y + 56 + j * 20, v, 15, weight=700, op=0.95)
    y += 122
    b += rule(X0, y, X1, 0.25)
    m["entete_fin"] = y

    # ================= 01 CONTEXTE =================
    y += 110
    m["ctx"] = y
    s, y = titre_section(y, "01", "Contexte", "Une page à faire évoluer")
    b += s
    # ---- fiche produit : un « objet » à part, façon terminal de cotation
    px0, pw, ph = X0, X1 - X0, 420
    py = y - 10
    b += '<g id="fiche-produit">'
    b += f'<rect x="{px0}" y="{py}" width="{pw}" height="{ph}" fill="#14111B"/>'
    b += f'<rect x="{px0}" y="{py}" width="{pw}" height="40" fill="#1C1724"/><rect x="{px0}" y="{py}" width="{pw}" height="3" fill="{ACC}"/>'
    b += t(px0 + 24, py + 27, "UFI · UPPLY FREIGHT INDEXES", 13, fam=MONO, weight=600, fill=ACC, ls=2)
    b += f'<circle cx="{X1-178}" cy="{py+22}" r="4" fill="{VERT}"/>' + t(X1 - 24, py + 27, "LE PRODUIT ÉTUDIÉ", 11, fam=MONO, weight=600, op=0.55, ls=1.5, anchor="end")
    for cx_, cy_, dx, dy in [(px0, py + ph, 1, -1), (px0 + pw, py + ph, -1, -1)]:
        b += f'<path d="M{cx_} {cy_+dy*18} V{cy_} H{cx_+dx*18}" fill="none" stroke="{ACC}" stroke-width="2"/>'
    # la question qui annonce le produit
    b += neon(px0 + 24, py + 92, "Les UFI, c'est quoi ?", 32, INK)
    # texte à gauche
    s, yt = para(px0 + 24, py + 140, "Des indices de prix par corridor de transport, pour suivre le marché et anticiper ses variations.", 17, 330, lh=27, weight=700)
    b += s
    s, yt = para(px0 + 24, yt + 38, "Un outil de Smart, la solution d'Upply qui aide les professionnels du transport à négocier leurs prix grâce à plus de 2 milliards de données.", 14.5, 330, lh=23, op=0.72)
    b += s
    # grille de données à droite
    gx, gy, gw = px0 + 400, py + 124, (pw - 424) / 2
    b += f'<line x1="{gx-24}" y1="{py+120}" x2="{gx-24}" y2="{py+ph-84}" stroke="{INK}" stroke-opacity="0.12"/>'
    for i, (lab, val, sous) in enumerate([("COUVERTURE", "77 indices", "60 Europe · 17 monde"), ("MODES", "4 modes", "route, mer, air, rail"),
                                         ("HISTORIQUE", "3 à 24 mois", "de données consultables"), ("PRÉVISION", "6 semaines", "d'anticipation")]):
        x = gx + (i % 2) * gw; yy = gy + (i // 2) * 84
        b += t(x, yy + 14, lab, 10.5, fam=MONO, weight=600, op=0.5, ls=1.5)
        b += t(x, yy + 46, val, 27, fam=NEON, fill=ACC)
        b += t(x, yy + 68, sous, 12.5, fam=MONO, op=0.65)
    # usages
    uy = py + ph - 44
    b += rule(px0 + 24, uy - 28, px0 + pw - 24, 0.1)
    b += t(px0 + 24, uy + 4, "USAGES", 10.5, fam=MONO, weight=600, op=0.5, ls=1.5)
    x = px0 + 110
    for u in ["revues budgétaires", "négociations tarifaires", "appels d'offres"]:
        uw = len(u) * 8.2 + 26
        b += f'<rect x="{x}" y="{uy-14}" width="{uw:.0f}" height="26" fill="none" stroke="{ACC}" stroke-opacity="0.45"/>'
        b += t(x + 13, uy + 4, u, 13, fam=MONO)
        x += uw + 12
    b += "</g>"
    y = py + ph + 84
    # point de départ
    b += marge(y, ["LE POINT DE", "DÉPART"], ACC)
    s, y2 = para(MX, y, "La page UFI n'avait pas connu d'évolution produit depuis un moment. Entre-temps, les attentes des utilisateurs avaient grandi, "
                 "et l'offre du marché aussi. Les retours clients et les équipes commerciales faisaient remonter les mêmes demandes.", 17, MW, lh=28, op=0.9)
    b += s
    y = y2 + 64
    # ---- remontées terrain : une liste simple, sans numéros ni tableau
    b += marge(y + 4, ["REMONTÉES", "TERRAIN"], ACC)
    b += t(MX, y + 4, "Ce que clients et commerciaux nous remontaient", 22, weight=800)
    s, y = para(MX, y + 40, "Les fonctionnalités manquantes, ou à améliorer, qui revenaient le plus souvent dans leurs retours :", 16, MW, lh=25, op=0.75)
    b += s
    y += 30
    besoins = ["Comparer plusieurs indices à la fois, impossible jusque-là",
               "Voir le cours des corridors en direct, comme à la bourse",
               "Exporter les indices sous Excel, pour les analyser avec ses propres outils",
               "Modifier la base 100 en consultant un indice",
               "Retrouver ses corridors récurrents, sans avoir à les rechercher"]
    y0 = y
    yy = y + 8
    for txt in besoins:
        b += f'<rect x="{MX+28}" y="{yy+4}" width="8" height="8" fill="{ACC}" transform="rotate(45 {MX+32} {yy+8})"/>'
        s, yy = para(MX + 56, yy + 14, txt, 18, MW - 80, lh=26, weight=600)
        b += s
        yy += 32
    b += f'<rect x="{MX}" y="{y0}" width="3" height="{yy-y0-14}" fill="{ACC}"/>'
    s, yy = para(MX + 28, yy + 14, "Une même attente derrière ces demandes : lire le marché plus vite.", 16, MW - 40, lh=24, op=0.65, italic=True)
    b += s
    m["tableau_fin"] = yy
    y = yy + 70
    # ---- AVANT
    b += marge(y + 10, ["AVANT"], ACC)
    s, h = emplacement("wireframe-ufi-avant", MX, y, MW, "Animation : l'ancienne page UFI",
                       "Recherche d'un indice, détail figé, pas de comparaison ni d'export")
    b += s
    m["avant"] = y
    y += h + 120

    # ================= 02 PROBLÉMATIQUE =================
    m["prob"] = y
    s, y = titre_section(y, "02", "Problématique", "Ajouter sans alourdir")
    b += s
    # la question, en citation
    b += f'<text x="{MX-8}" y="{y+64}" font-family="{NEON}" font-size="120" fill="{ACC}" fill-opacity="0.35">«</text>'
    q = ["Comment moderniser la page UFI", "et y ajouter la comparaison d'indices,", "sans perdre des utilisateurs", "habitués à l'existant ?"]
    for i, l in enumerate(q):
        b += neon(MX + 62, y + 36 + i * 46, l, 30, ACC)
    y += 36 + 3 * 46 + 46
    s, y = para(MX + 62, y, "Et, en filigrane : quelles informations afficher en première vue, pour que l'essentiel "
                "(la valeur d'un indice et sa tendance) se lise en un coup d'œil ?", 17, MW - 62, lh=28, op=0.85, italic=True)
    b += s
    y += 80
    # contraintes et indicateurs : deux colonnes séparées par un filet
    b += marge(y, ["CONTRAINTES"], ACC)
    cx2 = MX + MW / 2 + 20
    b += f'<line x1="{cx2-24}" y1="{y-20}" x2="{cx2-24}" y2="{y+330}" stroke="{INK}" stroke-opacity="0.12"/>'
    yc = y
    for i, (tt, d) in enumerate([("Des habitudes installées", "Les utilisateurs connaissaient la page : la refonte ne devait pas les perdre."),
                                 ("Ajouter sans alourdir", "La comparaison devait s'intégrer sans gêner la lecture d'un indice seul."),
                                 ("Protéger la valeur des données", "Les indices sont au cœur de l'offre : l'export est plafonné par entreprise, pour que la page reste la référence.")]):
        b += t(MX, yc, f"C{i+1}", 13, fam=MONO, weight=600, fill=ACC)
        b += t(MX + 36, yc, tt, 16, weight=800)
        s, yc = para(MX + 36, yc + 24, d, 14.5, MW / 2 - 70, lh=22, op=0.8)
        b += s
        yc += 40
    yi = y
    b += f'<rect x="{cx2}" y="{yi-28}" width="28" height="3" fill="{ACC}"/>'
    b += t(cx2, yi, "OBJECTIFS À M+2", 14, fam=MONO, weight=600, fill=ACC, ls=1)
    yi += 26
    for nom, obj, unite in [("Adoption de la comparaison", "15 %", "des sessions"),
                            ("NPS de la page", "+5", "points")]:
        b += f'<rect x="{cx2}" y="{yi}" width="{MW/2-20:.0f}" height="86" fill="none" stroke="{ACC}" stroke-opacity="0.5" stroke-dasharray="2 4"/>'
        b += t(cx2 + 18, yi + 28, nom, 15, weight=800)
        b += t(cx2 + 18, yi + 68, obj, 32, fam=NEON, fill=ACC)
        b += t(cx2 + 30 + len(obj) * 18, yi + 66, unite, 12.5, fam=MONO, op=0.65)
        yi += 98
    b += t(cx2, yi + 4, "* Chiffres modifiés par souci de confidentialité.", 12, fam=MONO, op=0.55)
    y = max(yc, yi) + 120

    # ================= 03 RÉALISATIONS =================
    m["real"] = y
    s, y = titre_section(y, "03", "Réalisations", "Comparer en un coup d'œil")
    b += s
    # le mot d'ordre est déjà le titre de section : on passe directement au train de livraisons
    y += 30
    # train de livraisons : 4 wagons sur une voie, une ligne courte par point
    etapes = [("DISCOVERY", "Comprendre", ["Besoins clients et sales", "Ateliers produit, métiers, dev",
                                            "Benchmark concurrentiel", "Prototypes testés en clientèle"]),
              ("LIVRAISON 1", "Page d'accueil", ["Cours de l'indice", "Favoris", "Base 100 modifiable"]),
              ("LIVRAISON 2", "Détail et comparaison", ["Jusqu'à 3 indices comparés", "Export Excel plafonné", "Base 100 dans le détail"]),
              ("SUIVI", "Écouter", ["Entretiens utilisateurs", "Enquête NPS dans la page"])]
    ew = (X1 - X0) / 4
    voie = y + 10
    b += rule(X0, voie, X1, 0.5, ACC, 2)
    yb_max = voie
    for i, (tag, tt, items) in enumerate(etapes):
        x = X0 + i * ew
        b += f'<rect x="{x}" y="{voie-7}" width="14" height="14" fill="{ACC if i in (1, 2) else BG}" stroke="{ACC}" stroke-width="2"/>'
        b += t(x, voie + 36, tag, 11.5, fam=MONO, weight=600, fill=ACC, ls=1.5)
        b += t(x, voie + 60, tt, 17, weight=800)
        yy = voie + 88
        for it in items:
            b += f'<rect x="{x}" y="{yy-8}" width="5" height="5" fill="{ACC}"/>'
            b += t(x + 14, yy, it, 14, op=0.82)
            yy += 24
        yb_max = max(yb_max, yy)
    b += t(X0 + ew * 1.5 - 12, voie - 18, "refonte front, livrée en deux temps", 11.5, fam=MONO, op=0.6, anchor="middle")
    y = yb_max + 50
    # ---- APRÈS
    b += marge(y + 10, ["APRÈS"], ACC)
    s, h = emplacement("wireframe-ufi-apres", MX, y, MW, "Animation : la nouvelle page UFI",
                       "Cours, favoris, base 100, comparaison de 3 indices, export")
    b += s
    m["apres"] = y
    y += h + 30
    s, y = para(MX, y, "Chaque remontée terrain a trouvé sa réponse dans la nouvelle page.", 13, MW, lh=20, fam=MONO, op=0.6)
    b += s
    y += 130

    # ================= 04 RÉSULTATS =================
    m["res"] = y
    s, y = titre_section(y, "04", "Résultats", "Adoptée, pas encore fidèle")
    b += s
    b += t(MX, y, "OBJECTIF → RÉEL · À M+2", 11, fam=MONO, weight=600, op=0.55, ls=1.5)
    y += 40
    yres = y
    for nom, obj, reel, txt, ok, maxi, fmt in [("Adoption de la comparaison", 15, 22, "objectif dépassé", True, 30, "{} %"),
                                               ("NPS de la page", 5, 2, "en dessous de l'objectif", False, 6, "+{}")]:
        col = ACC if ok else ORANGE
        b += t(MX, y, nom, 17, weight=800)
        b += t(X1, y, txt, 13, fam=MONO, fill=LAVANDE if reel is None else col, anchor="end", weight=800 if reel is None else 400)
        y += 22
        echelle = MW / maxi
        b += f'<rect x="{MX}" y="{y}" width="{MW}" height="10" fill="{INK}" fill-opacity="0.06"/>'
        if reel is not None:
            b += f'<rect x="{MX}" y="{y}" width="{echelle*reel:.0f}" height="10" fill="{col}"/>'
            b += t(MX + echelle * reel + 8, y + 9, fmt.format(reel), 15, fam=MONO, weight=600, fill=col)
        ox = MX + echelle * obj
        b += f'<line x1="{ox:.0f}" y1="{y-8}" x2="{ox:.0f}" y2="{y+18}" stroke="{INK}" stroke-width="2"/>'
        b += t(ox, y + 36, "objectif " + fmt.format(obj), 11.5, fam=MONO, op=0.7, anchor="middle")
        y += 78
    b += t(MX, y - 14, "* Chiffres modifiés par souci de confidentialité.", 12, fam=MONO, op=0.55)
    y += 50
    # ce que j'en retiens
    b += marge(y, ["CE QUE J'EN", "RETIENS"], ACC)
    s, y = para(MX, y, "La nouvelle page plaît, et la comparaison est adoptée. Mais la page restait consultée ponctuellement, "
                "au moment d'un budget ou d'un appel d'offres. Le prochain enjeu n'était plus l'usage, mais la fréquence :", 17, MW, lh=28, op=0.92)
    b += s
    # la phrase clé, en surbrillance
    y += 28
    b += t(MX, y, "faire revenir les utilisateurs.", 17, weight=800)
    y += 70
    # prochaine piste : en texte, comme la page Connect
    b += marge(y, ["PROCHAINE PISTE"], ACC)
    s, y = para(MX, y, "Et si l'utilisateur était alerté quand la tendance d'un de ses indices favoris change nettement ?", 20, MW, lh=30, weight=800)
    b += s
    s, y = para(MX, y + 40, "Une alerte lui donnerait une raison de revenir en dehors des moments de budget. C'est la piste "
                "que nous voulions tester ensuite, en suivant la fréquence de visite des utilisateurs qui ont des favoris.", 17, MW, lh=28, op=0.9)
    b += s
    y += 140

    # ================= PIED DE PAGE =================
    b += rule(X0, y, X1, 0.3)
    y += 56
    b += f'<rect x="{X0}" y="{y-24}" width="250" height="40" rx="20" fill="none" stroke="{INK}" stroke-opacity="0.6"/>' + t(X0 + 125, y + 2, "← Retour à la bibliothèque", 14, weight=700, anchor="middle")
    b += t(X1 - 330, y - 8, "PROJET PRÉCÉDENT", 10.5, fam=MONO, weight=600, op=0.5, ls=1.5) + t(X1 - 330, y + 14, "← Connect", 16, weight=800)
    b += t(X1, y - 8, "PROJET SUIVANT", 10.5, fam=MONO, weight=600, op=0.5, ls=1.5, anchor="end") + t(X1, y + 14, "Benchmarks de masse →", 16, weight=800, anchor="end")
    y += 110
    return b, y, m


def annotations(m):
    n = note(LX, 160, ["Le bandeau de cotation défile en continu", "(lent, 40 s par tour), pause au survol.",
                       "Valeurs d'illustration, pas de vraies", "données UFI. Masqué avec « réduire", "les animations » (affiché fixe)."])
    n += note(LX, 330, ["Courbe d'indice en fond, très discrète,", "sans légende : elle se dessine à", "l'arrivée (tracé progressif, 1,2 s)."])
    n += note(LX, m["entete_fin"] - 40, ["Fiche d'identité en une ligne : pas de cartes.", "Pastilles lavande = à relire, jamais sur le site."])
    n += note(LX, m["ctx"] + 120, ["Fiche produit : un objet à part, façon", "écran de cotation (fond plus clair, filet", "jaune, coins). On sait que c'est le produit",
                                   "étudié, pas le récit. Mobile : la grille", "passe sur une colonne."])
    n += note(LX, m["tableau_fin"] - 300, ["Remontées terrain : une liste simple,", "losanges jaunes et filet à gauche,", "sans numéros ni tableau."])
    n += note(LX, m["avant"] + 60, ["Animation « avant » (iframe 1200 × 692", "+ barre Pause) : wireframe-ufi-avant.html.", "Ici, une image fixe de l'animation."])
    n += note(LX, m["prob"] + 160, ["La question s'allume au passage", "(halo jaune), comme la carte question", "de la page Connect."])
    n += note(LX, m["real"] + 300, ["Train de livraisons : les 4 étapes sur une", "voie horizontale. Mobile : la voie devient", "verticale. Les wagons pleins = livraisons."])
    n += note(LX, m["apres"] + 60, ["Animation « après » : wireframe-ufi-apres.html", "(même format). Ici, une image fixe."])
    n += note(LX, m["res"] + 180, ["Barres objectif → réel remplies au scroll.", "L'écart NPS reste visible : un bilan", "honnête rend le reste plus crédible."])
    return n


def page_complete():
    b, H, m = page()
    body = (f'<rect width="{W}" height="{H}" fill="url(#gFondPage)"/>' + etoiles(W, H, 220)
            + disque_fond(20) + f'<g id="courbe-fond" opacity="0.22">{courbe(0, 560, W, 240)}</g>' + f'<g id="contenu">{b}</g>' + f'<g id="annotations">{annotations(m)}</g>'
            + bandeau(136) + sommaire(0) + barre_haut())
    return f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">{DEFS}{body}</svg>'


def ecrans():
    b, H, m = page()
    vues = [(0, 0, "Arrivée : titre, courbe d'indice, fiche d'identité"),
            (m["ctx"] - 190, 0, "Contexte : le produit et ses chiffres"),
            (m["tableau_fin"] - 560, 0, "Le signal terrain : 6 demandes, 4 livrées, 2 reportées"),
            (m["prob"] - 190, 1, "Problématique : la question, les contraintes, les objectifs"),
            (m["real"] - 190, 2, "Réalisations : le train de livraisons"),
            (m["res"] - 190, 3, "Résultats : objectif → réel, puis la prochaine hypothèse")]
    VH, CAP, GAP = 900, 64, 48
    total = len(vues) * (CAP + VH + GAP)
    out = f'<rect width="{W}" height="{total}" fill="#06060A"/>'
    for i, (off, active, leg) in enumerate(vues):
        y0 = i * (CAP + VH + GAP)
        out += t(48, y0 + 40, f"Écran {i+1}", 20, weight=800, fill=ACC) + t(150, y0 + 40, leg, 18, op=0.8)
        out += (f'<svg x="0" y="{y0+CAP}" width="{W}" height="{VH}" viewBox="0 0 {W} {VH}">'
                f'<rect width="{W}" height="{VH}" fill="url(#gFondPage)"/>' + etoiles(W, VH, 80, seed=3)
                + disque_fond(20 + i * 40) + f'<g transform="translate(0 {-off})"><g opacity="0.22">{courbe(0, 560, W, 240)}</g>{b}</g>'
                + bandeau(136, i * 90) + sommaire(active) + barre_haut() + '</svg>')
        out += f'<rect x="0.5" y="{y0+CAP+0.5}" width="{W-1}" height="{VH-1}" fill="none" stroke="{INK}" stroke-opacity="0.2"/>'
    return f'<svg width="{W}" height="{total}" viewBox="0 0 {W} {total}" xmlns="http://www.w3.org/2000/svg">{DEFS}{out}</svg>'


if __name__ == "__main__":
    if len(sys.argv) > 3:   # dossier contenant wireframe-ufi-avant.jpg / wireframe-ufi-apres.jpg
        import base64, os
        for f in ["wireframe-ufi-avant", "wireframe-ufi-apres"]:
            chemin = os.path.join(sys.argv[3], f + ".jpg")
            if os.path.exists(chemin):
                IMAGES[f] = "data:image/jpeg;base64," + base64.b64encode(open(chemin, "rb").read()).decode()
    open(sys.argv[1], "w", encoding="utf-8").write(page_complete())
    if len(sys.argv) > 2:
        open(sys.argv[2], "w", encoding="utf-8").write(ecrans())
    print("ok")
