"""Animations des wireframes Smartscan (avant / après) : pages HTML autonomes.

Même format que les wireframes Connect et UFI : fenêtre 1200 x 692 + barre Pause (44 px), lecture / pause
selon la visibilité (message « lecture » / « pause »), image finale avec « réduire les animations ».
Ce fichier embarque son propre petit moteur : il n'a pas besoin de wireframes.py.

Usage : python wireframes_smartscan.py <dossier de sortie>
Réglage : K = vitesse globale (1.0 = rythme de base, 0.8 = plus rapide, 1.2 = plus lent).
"""
import json, sys
from html import escape

K = 0.6

# ------------------------------------------------------------------ charte Upply simplifiée
CORAL = "#EF5B4E"; CORAL_D = "#D9443C"; CORAL_L = "#FCEDEB"
DARKT = "#1F2430"; MUTED = "#6B7280"; LINE = "#E3E5E9"; BGAPP = "#F5F6F8"; WHITE = "#FFFFFF"
GREEN = "#1F9D55"; GREEN_L = "#E2F5E9"; GREY_L = "#EEF0F3"; BLUE = "#2F6FE4"; BLUE_L = "#E4EEFD"; GRIS_T = "#B5B9C1"
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"
CW, CH, BAR = 1200, 692, 44          # fenêtre, barre de lecture
HY, BY = 36, 92                      # barre de fenêtre (36), en-tête Smart (56) : le corps commence à y = 92
INIT, POS = {}, {}                   # valeurs initiales des éléments animés, positions nommées du curseur


# ------------------------------------------------------------------ primitives SVG
def T(x, y, s, size=12, fill=DARKT, weight=400, anchor="start", id=None, italic=False):
    a = f' id="{id}"' if id else ""
    if id:
        INIT[f"{id}|text"] = s; INIT[f"{id}|fill"] = fill
    st = ' font-style="italic"' if italic else ""
    return (f'<text{a} x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}"{st} '
            f'fill="{fill}" text-anchor="{anchor}">{escape(s)}</text>')


def R(x, y, w, h, fill=None, stroke=None, rx=0, sw=1, id=None, extra="", dash=None):
    a = f' id="{id}"' if id else ""
    if id:
        INIT[f"{id}|w"] = w; INIT[f"{id}|fill"] = fill or "none"; INIT[f"{id}|stroke"] = stroke or "none"
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect{a} x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill or "none"}" '
            f'stroke="{stroke or "none"}" stroke-width="{sw}"{d} {extra}/>')


def G(c, id=None, hidden=False, at=None, flip=False):
    a = ""
    if id:
        a += f' id="{id}"'; INIT[f"{id}|op"] = 0 if hidden else 1
    if hidden:
        a += ' opacity="0"'
    if at:
        a += f' transform="translate({at[0]} {at[1]}){" scale(1 -1)" if flip else ""}"'
        if id:
            INIT[f"{id}|tx"] = at[0]; INIT[f"{id}|ty"] = at[1]
    return f"<g{a}>{c}</g>"


def lignes(x, y, textes, lh=18, **kw):
    return "".join(T(x, y + i * lh, t, **kw) for i, t in enumerate(textes))


# ------------------------------------------------------------------ icônes
def camion(x, y, c=MUTED):
    return (f'<g fill="none" stroke="{c}" stroke-width="1.3" stroke-linejoin="round"><rect x="{x}" y="{y}" width="16" height="10" rx="1.5"/>'
            f'<path d="M{x+16} {y+3} H{x+21} L{x+24} {y+7} V{y+10} H{x+16}"/><circle cx="{x+5}" cy="{y+12}" r="2" fill="{WHITE}"/><circle cx="{x+20}" cy="{y+12}" r="2" fill="{WHITE}"/></g>')


def bateau(x, y, c=MUTED):
    return f'<g fill="none" stroke="{c}" stroke-width="1.3" stroke-linejoin="round"><path d="M{x} {y+7} H{x+24} L{x+20} {y+13} H{x+4} Z"/><path d="M{x+7} {y+7} V{y} H{x+15} V{y+7}"/></g>'


def avion(x, y, c=MUTED):
    return (f'<g fill="none" stroke="{c}" stroke-width="1.3" stroke-linejoin="round">'
            f'<path d="M{x} {y+7} H{x+22} Q{x+26} {y+7} {x+26} {y+9} Q{x+26} {y+11} {x+22} {y+11} H{x} Z"/>'
            f'<path d="M{x+9} {y+7} L{x+14} {y-1} H{x+17} L{x+15} {y+7}"/><path d="M{x+9} {y+11} L{x+14} {y+17} H{x+17} L{x+15} {y+11}"/>'
            f'<path d="M{x+1} {y+7} L{x-1} {y+2} H{x+2} L{x+5} {y+7}"/></g>')


ICONES = {"camion": camion, "bateau": bateau, "avion": avion}


def tuile_mode(x, y, m, c=CORAL, fond=CORAL_L):
    return R(x, y, 32, 30, fond, rx=6) + ICONES[m](x + 4 if m != "avion" else x + 3, y + 8 if m != "avion" else y + 7, c)


def enveloppe(x, y, c=CORAL):
    return (f'<rect x="{x}" y="{y}" width="20" height="14" rx="2.5" fill="none" stroke="{c}" stroke-width="1.5"/>'
            f'<path d="M{x+1.5} {y+2} L{x+10} {y+8.5} L{x+18.5} {y+2}" fill="none" stroke="{c}" stroke-width="1.5" stroke-linejoin="round"/>')


def coche(x, y, c=WHITE):
    return f'<path d="M{x+4} {y+9} l3.5 3.5 l7 -8" fill="none" stroke="{c}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'


def case(x, y, id=None, cochee=False):
    """Case à cocher 18 x 18. Si id : la coche est un groupe animable (id + '-ok')."""
    s = R(x, y, 18, 18, WHITE, GRIS_T, rx=3, sw=1.4)
    ok = R(x, y, 18, 18, CORAL, rx=3) + coche(x, y)
    return s + (G(ok, id=f"{id}-ok", hidden=not cochee) if id else (ok if cochee else ""))


# ------------------------------------------------------------------ cadre de la fenêtre et en-tête Smart
def barre_fenetre():
    s = R(0, 0, CW, HY, "#E8EAEE")
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        s += f'<circle cx="{22+i*20}" cy="{HY/2}" r="6" fill="{c}"/>'
    return s + R(330, 8, 540, 20, WHITE, rx=10) + T(600, 22.5, "app.upply.com/smart/smartscan", 11, MUTED, 500, "middle")


def entete():
    s = R(0, HY, CW, 56, WHITE) + f'<line x1="0" y1="{HY+56}" x2="{CW}" y2="{HY+56}" stroke="{LINE}"/>'
    s += T(28, HY + 36, "upply", 24, CORAL, 800)
    s += T(140, HY + 34, "SMART", 12.5, CORAL, 800) + f'<path d="M190 {HY+27} l4 4 l4 -4" fill="none" stroke="{CORAL}" stroke-width="1.5"/>' + R(138, HY + 41, 64, 2.5, CORAL, rx=1)
    s += T(232, HY + 34, "Connect", 12.5, DARKT, 600) + f'<path d="M290 {HY+27} l4 4 l4 -4" fill="none" stroke="{DARKT}" stroke-width="1.5"/>'
    s += T(CW - 28, HY + 34, "Market Insights", 12, DARKT, 600, "end")
    return s


def ecran(contenu, id):
    return G(contenu, id=id, hidden=True)


# ======================================================================== éléments communs de page
def tuile_filtre(x, y, w, m, n, lab):
    ic = f'<g transform="translate({x+14} {y+(17 if m!="avion" else 18)}) scale(1.3)">{ICONES[m](0, 0, CORAL)}</g>'
    return R(x, y, w, 54, "#EDEEF1", rx=8) + ic + T(x + 62, y + 24, n, 16, DARKT, 800) + T(x + 62, y + 41, lab, 10.5, MUTED, 700)


def trois_modes(x, y, vals, labs):
    s = ""
    for i, (m, n, lab) in enumerate(zip(["avion", "bateau", "camion"], vals, labs)):
        s += tuile_filtre(x + i * 160, y, 150, m, n, lab)
    return s


def dl(x, y, icone=False):
    if icone:
        return (f'<circle cx="{x+14}" cy="{y+14}" r="14" fill="{CORAL_L}"/><path d="M{x+14} {y+8} v9 m-4 -3.5 l4 4 l4 -4 M{x+9} {y+20} h10" fill="none" stroke="{CORAL}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    return R(x, y + 2, 92, 24, CORAL_L, rx=12) + T(x + 46, y + 18, "Télécharger", 12, CORAL, 600, "middle")


def mail_tile(x, y, s=34):
    cx, cy = x + s / 2, y + s / 2
    return (f'<circle cx="{cx}" cy="{cy}" r="{s/2}" fill="{CORAL_L}"/>'
            f'<rect x="{cx-9}" y="{cy-6.5}" width="18" height="13" rx="2.5" fill="none" stroke="{CORAL}" stroke-width="1.6"/>'
            f'<path d="M{cx-8.5} {cy-5} L{cx} {cy+1.5} L{cx+8.5} {cy-5}" fill="none" stroke="{CORAL}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')


def mail_row(y, id=None):
    return case(28, y + 8, id=id, cochee=id is None) + mail_tile(58, y) + lignes(102, y + 14, ["Souhaitez-vous recevoir", "le rapport par mail ?"], lh=17, size=13, fill=DARKT, weight=600)


# ======================================================================== AVANT
PX, PW = 40, 1120
BASE = [("FR_Road_rapport_9809787", "1 543", "25/02/2024", "camion"), ("DE_Air_rapport_1204", "8 200", "22/02/2024", "avion"),
        ("FR_Road_rapport_9887", "30 000", "25/01/2024", "camion"), ("ES_Sea_rapport_5531", "12 750", "12/02/2024", "bateau"),
        ("IT_Road_rapport_3320", "4 120", "07/02/2024", "camion"), ("FR_Road_rapport_9887", "76 000", "18/01/2024", "camion"),
        ("BE_Sea_rapport_7710", "56 400", "19/01/2024", "bateau"), ("NL_Road_rapport_6405", "2 980", "11/01/2024", "camion")]


def av_accueil(id, nouvelle):
    s = R(PX, BY + 16, PW, 512, WHITE, LINE, rx=10)
    s += T(PX + 32, BY + 58, "Mes rapports", 20, DARKT, 800) + T(PX + 32, BY + 84, "1 500 000 lignes consommées", 14, MUTED, 600)
    s += trois_modes(PX + PW - 20 - 470, BY + 30, ["1", "2", "6"], ["AÉRIEN", "MARITIME", "ROUTIER"])
    s += R(PX + PW - 240, BY + 100, 220, 40, WHITE, CORAL, rx=3, sw=1.2, id=f"{id}-btn")
    s += T(PX + PW - 130, BY + 125.5, "Créer un nouveau rapport", 12.5, CORAL, 800, "middle")
    POS["av-creer"] = (PX + PW - 130, BY + 120)
    for c, dx in [("Mode", 34), ("Nom du rapport", 110), ("Nombre de lignes", 480), ("Date", 690)]:
        s += T(PX + dx, BY + 176, c, 12, DARKT, 800)
    rows = list(BASE)[:5]
    if nouvelle:
        rows = [("FR_Road_rapport_9810432", "12 480", None, "camion")] + rows[:4]
    for i, (nom, nb, date, m) in enumerate(rows):
        y = BY + 192 + i * 58
        cours = date is None
        s += R(PX + 24, y, PW - 48, 44, WHITE if i % 2 == 0 else "#FAFAFB", "#D5D8DE", rx=3)
        s += tuile_mode(PX + 36, y + 7, m, "#F3B7B2" if cours else CORAL)
        c = GRIS_T if cours else DARKT
        s += T(PX + 110, y + 27, nom, 13, c, 400, italic=cours) + T(PX + 520, y + 27, nb, 13, c, 400, "middle", italic=cours)
        if not cours:
            s += T(PX + 690, y + 27, date, 13, DARKT) + dl(PX + 846, y + 8)
        else:
            POS["av-ligne-cours"] = (PX + 330, y + 22)
    return ecran(s, id)


def illustration(x, y, w, h):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#gCiel)"/>'
    s += f'<circle cx="{x+w*0.72}" cy="{y+h*0.80}" r="56" fill="#FFD9A0" fill-opacity="0.9"/>'
    s += f'<rect x="{x}" y="{y+h*0.87}" width="{w}" height="{h*0.13}" fill="#2B2F3B"/><rect x="{x}" y="{y+h*0.87}" width="{w}" height="3" fill="#FFB36B" fill-opacity="0.8"/>'
    s += "".join(f'<rect x="{x+20+i*92}" y="{y+h*0.95}" width="52" height="4" fill="#EF5B4E" fill-opacity="0.8"/>' for i in range(5))
    s += (f'<g transform="translate({x+70} {y+h*0.88}) scale(0.8)"><path d="M0 0 Q0 -22 40 -24 L230 -24 Q290 -22 300 0 Q290 20 230 22 L40 22 Q0 20 0 0 Z" fill="#F4F5F7"/>'
          '<path d="M40 -22 L20 -80 L58 -80 L100 -24 Z" fill="#E1E4EA"/><path d="M150 10 L215 54 L242 54 L205 8 Z" fill="#C3C9D3"/>'
          '<ellipse cx="190" cy="34" rx="22" ry="10" fill="#A4ABB8"/><rect x="50" y="-3" width="210" height="4" fill="#EF5B4E"/>'
          + "".join(f'<circle cx="{82+i*16}" cy="-12" r="2.6" fill="#3A4153"/>' for i in range(10)) + "</g>")
    return s


def av_creation():
    py, h, lw = BY + 16, 512, 420
    cx = PX + lw + (PW - lw) / 2
    s = f'<clipPath id="avpnl"><rect x="{PX}" y="{py}" width="{PW}" height="{h}" rx="16"/></clipPath>'
    c = illustration(PX, py, lw, h) + f'<rect x="{PX}" y="{py}" width="{lw}" height="230" fill="#0E1424" fill-opacity="0.35"/>'
    c += f'<rect x="{PX+lw}" y="{py}" width="{PW-lw}" height="{h}" fill="url(#gPage)"/>'
    c += T(PX + lw / 2, py + 62, "Sélectionner un template", 20, WHITE, 800, "middle") + T(PX + lw / 2, py + 86, "Téléchargez le modèle de votre mode de transport", 12.5, "#E8EAF0", 500, "middle")
    for i, (nom, m) in enumerate([("Road EU", "camion"), ("Road EMEA", "camion"), ("Air", "avion"), ("Sea", "bateau")]):
        y = py + 116 + i * 66
        x = PX + (lw - 300) / 2
        c += R(x, y, 300, 54, WHITE, rx=12, id=f"av-tpl-{i}", extra='filter="url(#ombre2)"') + tuile_mode(x + 12, y + 12, m)
        c += T(x + 58, y + 32, nom, 14.5, DARKT, 700)
        c += f'<circle cx="{x+268}" cy="{y+27}" r="14" fill="{CORAL_L}"/><path d="M{x+268} {y+21} v10 m-4 -3.5 l4 4 l4 -4" fill="none" stroke="{CORAL}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
        POS[f"av-tpl-{i}"] = (x + 150, y + 27)
    c += T(cx, py + 96, "Générer un rapport", 26, DARKT, 800, "middle") + T(cx, py + 122, "Importez votre fichier Excel complété", 13.5, MUTED, 400, "middle")
    c += R(cx - 210, py + 150, 420, 240, "#FFF5F3", CORAL, rx=18, sw=1.6, dash="7 6", id="av-drop")
    c += f'<circle cx="{cx}" cy="{py+232}" r="38" fill="{CORAL_L}"/>'
    c += G(f'<path d="M0 -16 V12 M-11 2 L0 14 L11 2" fill="none" stroke="{CORAL}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>', id="av-fleche", at=(cx, py + 232))
    c += G(R(-16, -22, 32, 42, WHITE, CORAL, rx=4, sw=2) + R(-9, -8, 18, 3, CORAL_L) + R(-9, -1, 18, 3, CORAL_L) + R(-9, 6, 12, 3, CORAL_L), id="av-fichier", hidden=True, at=(cx, py + 232))
    c += T(cx, py + 316, "Importer le fichier", 17, DARKT, 800, "middle", id="av-drop-t") + T(cx, py + 340, "ou glissez-déposez · .xlsx", 12.5, MUTED, 400, "middle")
    POS["av-drop"] = (cx, py + 268)
    c += R(cx - 110, py + 424, 220, 50, CORAL, rx=25, id="av-creer2") + T(cx, py + 454, "Créer", 15.5, WHITE, 800, "middle")
    POS["av-creer2"] = (cx, py + 449)
    s += f'<g clip-path="url(#avpnl)">{c}</g>' + R(PX, py, PW, h, None, LINE, rx=16)
    return ecran(s, "s-av-creation")


# ======================================================================== APRÈS
def ap_haut(pfx):
    px, pw = PX, PW
    s = R(px, BY + 16, pw, 512, WHITE, LINE, rx=10)
    s += T(px + 32, BY + 60, "50 000 lignes / 100 000 lignes", 15, DARKT, 800) + T(px + 32, BY + 82, "50 % de lignes consommées", 12.5, MUTED)
    s += R(px + 32, BY + 92, 220, 7, LINE, rx=3.5) + R(px + 32, BY + 92, 110, 7, CORAL, rx=3.5)
    s += T(px + 32, BY + 126, "Voir le détail de consommation ici", 12.5, CORAL, 800)
    POS["ap-conso"] = (px + 130, BY + 78)
    s += trois_modes(px + pw - 20 - 470, BY + 30, ["2", "3", "13"], ["AIR", "SEA", "ROAD"])
    s += R(px + pw - 420, BY + 100, 160, 36, GREY_L, LINE, rx=4) + T(px + pw - 408, BY + 123, "Search", 11.5, GRIS_T)
    s += R(px + pw - 248, BY + 100, 228, 36, WHITE, CORAL, rx=3, sw=1.2, id=f"{pfx}-btn") + T(px + pw - 134, BY + 123.5, "Créer un nouveau rapport", 12.5, CORAL, 800, "middle")
    POS[f"{pfx}-creer"] = (px + pw - 134, BY + 118)
    for c, dx in [("Mode", 34), ("Nom du rapport", 96), ("Récurrence", 330), ("Statut", 436), ("Nombre de lignes", 560), ("Date", 700)]:
        s += T(px + dx, BY + 178, c, 12, DARKT, 800)
    return s


def chevron(x, y, flip=False, id=None):
    return G(f'<path d="M-9 -4.5 L0 4.5 L9 -4.5" fill="none" stroke="{CORAL}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>', id=id, at=(x, y), flip=flip)


def pastille(x, y, kind):
    fond, c, w, lab = {"ok": (GREEN_L, GREEN, 78, "Available"), "plan": (GREY_L, MUTED, 72, "Planifié"), "cours": (BLUE_L, BLUE, 70, "En cours")}[kind]
    return R(x, y - 11, w, 22, fond, rx=11) + T(x + w / 2, y + 4, lab, 11, c, 800, "middle")


def ligne_ap(y, nom, rec, kind, nb, date, chev=None, h=44, indent=0, fond=WHITE, pct=False, m="camion"):
    x0 = PX + 14 + indent
    gris = kind == "plan"
    s = R(x0, y, PW - 28 - indent, h, fond, "#D5D8DE", rx=3)
    s += tuile_mode(x0 + 20, y + (h - 30) / 2, m, "#F3B7B2" if gris else CORAL)
    yc = y + h / 2 + 5
    c = GRIS_T if gris else DARKT
    s += T(PX + 96 + indent, yc, nom, 13, c, 600) + T(PX + 330, yc, rec, 13, c)
    s += pastille(PX + 436, y + h / 2, kind) + T(PX + 625, yc, nb, 13, c, 400, "middle") + T(PX + 700, yc, date, 13, c)
    if kind == "ok":
        s += dl(PX + 846, y + (h - 28) / 2, icone=True)
    if pct:
        s += R(PX + 850, y + h / 2 - 3, 110, 6, LINE, rx=3) + R(PX + 850, y + h / 2 - 3, 13.2, 6, CORAL, rx=3, id="ap-prog") + T(PX + 972, yc, "12%", 12.5, DARKT, 800, id="ap-pct")
    if chev:
        s += chevron(PX + 1040, y + h / 2, flip=(chev == "haut"), id="ap-chev0" if chev in ("bas0", "haut") else None)
        if chev in ("bas0", "haut"):
            POS["ap-chev0"] = (PX + 1040, y + h / 2)
    return s


Y0 = BY + 190
BASE_AP = [("FR_Road_rapport_87", "Hebdo.", "1 543", "25/02/2024", "bas0", "camion"), ("DE_Air_rapport_1204", "–", "8 200", "22/02/2024", None, "avion"),
           ("FR_Road_rapport_9887", "Mens.", "30 000", "18/01/2024", "bas", "camion"), ("ES_Sea_rapport_5531", "–", "12 750", "12/02/2024", None, "bateau"),
           ("IT_Road_rapport_3320", "–", "4 120", "07/02/2024", None, "camion"), ("FR_Road_rapport_9887", "–", "30 000", "25/01/2024", None, "camion"),
           ("BE_Sea_rapport_7710", "Mens.", "56 400", "19/01/2024", "bas", "bateau"), ("NL_Road_rapport_6405", "–", "2 980", "11/01/2024", None, "camion")]


def liste_ap(sup=None, ouvert=False, cours=False):
    s, y = "", Y0
    rows = list(BASE_AP)[:5]
    if cours:
        s += ligne_ap(y, "Appel_offres_Route_2024", "Hebdo.", "cours", "12 480", "26/02/2024", chev="bas", pct=True)
        POS["ap-ligne-cours"] = (PX + 500, y + 22); y += 58
        rows = rows[:4]
    for i, (nom, rec, nb, d, ch, m) in enumerate(rows):
        if y > 540:
            break
        if ouvert and i == 0:
            s += ligne_ap(y, nom, rec, "ok", nb, d, chev="haut", m=m)
            kids = [("plan", "03/03/2024"), ("ok", "25/02/2024"), ("ok", "18/02/2024")]
            s += f'<line x1="{PX+44}" y1="{y+44}" x2="{PX+44}" y2="{y+44+2*40+18}" stroke="{CORAL}" stroke-opacity="0.5" stroke-width="1.5"/>'
            for j, (k, dd) in enumerate(kids):
                yk = y + 48 + j * 40
                s += f'<line x1="{PX+44}" y1="{yk+18}" x2="{PX+54}" y2="{yk+18}" stroke="{CORAL}" stroke-opacity="0.5" stroke-width="1.5"/>'
                s += ligne_ap(yk, nom, rec, k, nb, dd, h=36, indent=56, fond="#FAFAFB")
            y += 48 + 3 * 40 + 8
        else:
            s += ligne_ap(y, nom, rec, "ok", nb, d, chev=ch if not (ouvert and i == 0) else None, m=m); y += 58
    return s


def ap_accueil():
    return ecran(ap_haut("ap") + liste_ap(), "s-ap-accueil")


def ap_enfants():
    return ecran(ap_haut("ae") + liste_ap(ouvert=True), "s-ap-enfants")


def ap_cours():
    return ecran(ap_haut("ac") + liste_ap(cours=True), "s-ap-cours")


# ------------------------------------------------------------------ le tiroir « Créer un rapport »
DX = 800


def bouton(x, y, w, h, texte, id=None, plein=True, taille=14):
    return (R(x, y, w, h, CORAL if plein else WHITE, CORAL, rx=h / 2, sw=1.4, id=id)
            + T(x + w / 2, y + h / 2 + taille * 0.35, texte, taille, WHITE if plein else CORAL, 800, "middle"))


def tiroir():
    b = BY
    s = R(0, b, 400, 600, WHITE, extra='filter="url(#ombre)"')
    s += T(28, b + 46, "Créer un rapport", 21, DARKT, 800) + T(28, b + 70, "Comparez vos prix au marché", 13, MUTED, 400, id="d-sub") + T(372, b + 40, "×", 24, MUTED, 400, "end")
    s += R(0, b + 100, 400, 1, LINE) + R(0, b + 168, 400, 1, LINE)
    seg = T(115, b + 153, "Importer un fichier", 12.5, MUTED, 700, "middle", id="d-t1") + T(285, b + 153, "Télécharger un template", 12.5, CORAL, 800, "middle", id="d-t2")
    seg += G(R(0, 0, 170, 3, CORAL, rx=1.5), id="d-pill", at=(200, b + 166))
    s += G(seg, id="d-tabs")
    POS["d-tab-imp"] = (DX + 115, b + 148)
    # étape 2 : fil d'étapes
    st = f'<circle cx="44" cy="{b+148}" r="12" fill="{GREEN}"/>' + coche(35.5, b + 139.5, WHITE).replace('stroke-width="2.2"', 'stroke-width="2"')
    st += T(66, b + 153, "Fichier importé", 12.5, GREEN, 700) + R(176, b + 147, 60, 2, LINE) + R(176, b + 147, 60, 2, GREEN)
    st += f'<circle cx="256" cy="{b+148}" r="12" fill="{CORAL}"/>' + T(256, b + 153, "2", 12.5, WHITE, 800, "middle") + T(278, b + 153, "Récurrence", 12.5, CORAL, 800)
    s += G(st, id="d-step", hidden=True)
    # état A : templates
    a = ""
    for i, (nom, m, desc) in enumerate([("Sea Freight", "bateau", "Fret maritime"), ("Road EMEA", "camion", "Transport routier Europe et Moyen-Orient"),
                                        ("North American Road", "camion", "Transport routier Amérique du Nord"), ("Air Freight", "avion", "Fret aérien")]):
        y = b + 190 + i * 70
        a += R(28, y, 344, 60, WHITE, LINE, rx=12, extra='filter="url(#ombre2)"') + tuile_mode(42, y + 15, m)
        a += T(90, y + 26, nom, 13.5, DARKT, 700) + T(90, y + 44, desc, 11.5, MUTED, 400)
        a += f'<circle cx="344" cy="{y+30}" r="14" fill="{CORAL_L}"/><path d="M344 {y+24} v10 m-4 -3.5 l4 4 l4 -4" fill="none" stroke="{CORAL}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>'
    a += R(28, b + 484, 344, 80, BLUE_L, rx=12) + f'<circle cx="56" cy="{b+524}" r="13" fill="{BLUE}"/>' + T(56, b + 529, "i", 14, WHITE, 800, "middle")
    a += lignes(82, b + 516, ["Chaque template contient un exemple", "pré-rempli de votre mode de transport."], lh=18, size=12.5, fill=BLUE, weight=600)
    s += G(a, id="d-tpl")
    # état B : import du fichier
    i_ = lignes(28, b + 204, ["Fichier Excel (.xlsx), 100 000 lignes maximum.", "Utilisez le template du mode de transport concerné."], lh=19, size=12, fill=MUTED)
    i_ += G(R(28, b + 236, 344, 50, "#FFF5F3", CORAL, rx=12, sw=1.4, dash="6 5") + T(200, b + 266, "Importer le fichier", 14, CORAL, 800, "middle"), id="d-btn")
    POS["d-import-btn"] = (DX + 200, b + 261)
    fich = R(28, b + 236, 344, 50, CORAL_L, CORAL, rx=12, sw=1.2) + R(44, b + 246, 22, 30, WHITE, CORAL, rx=2, sw=1.4) + R(49, b + 254, 12, 2.5, CORAL) + R(49, b + 260, 12, 2.5, CORAL)
    fich += T(78, b + 266, "appel_offres_road.xlsx", 13.5, DARKT, 700) + T(356, b + 266, "2,3 Mo", 12, MUTED, 400, "end")
    i_ += G(fich, id="d-file", hidden=True)
    ctl = T(28, b + 312, "Contrôle du fichier en cours…", 12, MUTED, 600, id="d-ctl") + R(28, b + 322, 344, 6, LINE, rx=3) + R(28, b + 322, 0, 6, CORAL, rx=3, id="d-prog")
    i_ += G(ctl, id="d-ctlg", hidden=True)
    i_ += T(28, b + 358, "Nom du rapport", 11.5, MUTED, 700) + R(28, b + 366, 344, 42, WHITE, LINE, rx=8) + T(42, b + 392, "Nom du fichier", 13.5, GRIS_T, 400, id="d-nom")
    POS["d-nom"] = (DX + 200, b + 387)
    i_ += case(28, b + 428, id="d-chk-rec") + T(58, b + 442, "Je souhaite une récurrence", 13.5, DARKT, 600)
    POS["d-chk-rec"] = (DX + 37, b + 437)
    i_ += mail_row(b + 468)
    s += G(i_, id="d-imp", hidden=True)
    # état C : paramétrer la récurrence
    c = T(28, b + 204, "Fréquence", 11.5, MUTED, 700)
    for k, lab in enumerate(["Hebdomadaire", "Mensuelle"]):
        c += f'<circle cx="37" cy="{b+228+k*32}" r="9" fill="{WHITE}" stroke="{GRIS_T}" stroke-width="1.5"/>' + T(56, b + 233 + k * 32, lab, 13.5, DARKT, 600)
    c += G(f'<circle cx="37" cy="{b+228}" r="5" fill="{CORAL}"/>', id="d-dot-h", hidden=True)
    POS["d-radio-hebdo"] = (DX + 37, b + 228)
    jours = T(28, b + 292, "Jour de génération", 11.5, MUTED, 700)
    for k, jr in enumerate("LMMJVSD"):
        cx = 44 + k * 46
        jours += (f'<circle id="d-day-{k}-c" cx="{cx}" cy="{b+318}" r="16" fill="{WHITE}" stroke="{GRIS_T}" stroke-width="1.4"/>' + T(cx, b + 323, jr, 13, DARKT, 700, "middle", id=f"d-day-{k}-t"))
        INIT[f"d-day-{k}-c|fill"] = WHITE; INIT[f"d-day-{k}-c|stroke"] = GRIS_T
    POS["d-day-j"] = (DX + 44 + 3 * 46, b + 318)
    c += G(jours, id="d-days", hidden=True)
    c += T(28, b + 372, "Horaire", 11.5, MUTED, 700) + R(28, b + 380, 344, 40, WHITE, LINE, rx=8) + T(42, b + 405, "Sélectionner une heure", 13.5, GRIS_T, 400, id="d-heure-t")
    c += f'<path d="M346 {b+397} l6 6 l6 -6" fill="none" stroke="{CORAL}" stroke-width="1.6"/>'
    POS["d-heure"] = (DX + 200, b + 400)
    info = R(28, b + 436, 344, 48, BLUE_L, rx=10) + f'<circle cx="52" cy="{b+460}" r="10" fill="{BLUE}"/>' + T(52, b + 465, "i", 13, WHITE, 800, "middle")
    info += lignes(74, b + 456, ["Vos rapports se généreront", "tous les jeudis à 08h00"], lh=17, size=13, fill=BLUE, weight=700)
    c += G(info, id="d-info", hidden=True)
    c += mail_row(b + 494)
    liste = R(28, b + 426, 344, 3 * 34 + 8, WHITE, LINE, rx=8, extra='filter="url(#ombre2)"')
    for k, h in enumerate(["07:00", "08:00", "09:00"]):
        liste += R(32, b + 430 + k * 34, 336, 32, WHITE, rx=4, id=f"d-h-{k}") + T(46, b + 451 + k * 34, h, 13.5, DARKT, 600)
    POS["d-h-08"] = (DX + 120, b + 430 + 34 + 16)
    c += G(liste, id="d-list", hidden=True)
    s += G(c, id="d-rec", hidden=True)
    # état D : confirmation
    ok = f'<circle cx="200" cy="{b+230}" r="48" fill="{GREEN_L}"/><circle cx="200" cy="{b+230}" r="34" fill="{GREEN}"/>' + coche(182, b + 218, WHITE).replace('stroke-width="2.2"', 'stroke-width="3.4"').replace("l3.5 3.5 l7 -8", "l4.5 4.5 l9 -10")
    ok += lignes(200, b + 320, ["Votre rapport est en cours", "de traitement !"], lh=28, size=20, fill=DARKT, weight=800, anchor="middle")
    ok += lignes(200, b + 388, ["Vos rapports se généreront", "tous les jeudis à 08h00."], lh=21, size=13.5, fill=MUTED, anchor="middle")
    ok += bouton(80, b + 520, 240, 46, "Fermer", id="d-fermer", plein=False)
    POS["d-fermer"] = (DX + 200, b + 543)
    s += G(ok, id="d-ok", hidden=True)
    s += G(bouton(28, b + 546, 344, 44, "Confirmer", id="d-confirm"), id="d-cta", hidden=True)
    POS["d-confirm"] = (DX + 200, b + 568)
    return G(R(0, BY, CW, 600, "#101828"), id="ap-dim", hidden=True) + G(s, id="ap-drawer", at=(1200, 0))


def pied():
    y = CH - 56
    s = R(0, y, CW, 56, WHITE) + R(0, y, CW, 1, CORAL, extra='opacity="0.55"') + T(40, y + 34, "upply", 16, GRIS_T, 400)
    for i, t in enumerate(["Mentions légales", "Confidentialité", "Conditions d'utilisation", "Contact"]):
        s += T(300 + i * 170, y + 33, t, 12, GRIS_T, 400)
    return s + T(CW - 40, y + 33, "© Upply 2024", 12, GRIS_T, 400, "end")


# ------------------------------------------------------------------ éléments communs : message, ondulation du clic, curseur
def calques():
    toast = G(R(-230, -22, 460, 44, "#1F2430", rx=22) + T(0, 5, "", 13.5, WHITE, 700, "middle", id="toast-t"), id="toast", hidden=True, at=(600, 650))
    rip = G(f'<circle r="18" fill="{CORAL}" fill-opacity="0.35" stroke="{CORAL}" stroke-width="1.5"/>', id="rip", hidden=True, at=(0, 0))
    cur = G('<path d="M0 0 L0 17 L4.4 13.2 L7.2 19.6 L9.6 18.6 L6.8 12.2 L12.6 12.2 Z" fill="#111" stroke="#fff" stroke-width="1.2" stroke-linejoin="round"/>', id="cur", at=(640, 430))
    return toast + rip + cur


DEFS = f"""<defs><clipPath id="win"><rect width="{CW}" height="{CH}" rx="10"/></clipPath>
<filter id="ombre" x="-20%" y="-5%" width="140%" height="110%"><feDropShadow dx="-6" dy="0" stdDeviation="8" flood-color="#101828" flood-opacity="0.22"/></filter>
<linearGradient id="gCor" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E8473F"/><stop offset="1" stop-color="#F58A6E"/></linearGradient><linearGradient id="gPage" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#FDECE8"/></linearGradient><filter id="ombre2" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#101828" flood-opacity="0.14"/></filter><linearGradient id="gCiel" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1D2B4F"/><stop offset="0.5" stop-color="#E8864A"/><stop offset="0.58" stop-color="#F7B267"/></linearGradient></defs>"""


# ------------------------------------------------------------------ la frise temporelle
DEF = {"op": 1, "tx": 0, "ty": 0, "sx": 1, "sy": 1}


class TL:
    def __init__(s, start):
        s.t, s.tr, s.lastv, s.cur, s.pos, s.end = 0.0, {}, {}, None, start, 0.0

    def _last(s, id, p):
        k = f"{id}|{p}"
        return s.lastv.get(k, INIT.get(k, DEF.get(p)))

    def _add(s, id, p, e):
        s.tr.setdefault(f"{id}|{p}", []).append(e); s.end = max(s.end, e[0] + e[3])

    def set(s, id, p, v, at=None):
        t = s.t if at is None else at
        s._add(id, p, [round(t, 3), "s", v, 0]); s.lastv[f"{id}|{p}"] = v

    def tw(s, id, p, to, dur, at=None):
        t = s.t if at is None else at
        d = dur * K
        s._add(id, p, [round(t, 3), "t", to, round(d, 3), s._last(id, p)]); s.lastv[f"{id}|{p}"] = to

    def show(s, id, dur=0.25, at=None):
        s.tw(id, "op", 1, dur, at)

    def hide(s, id, dur=0.25, at=None):
        s.tw(id, "op", 0, dur, at)

    def wait(s, d):
        s.t += d * K

    def screen(s, new, dur=0.22):
        if s.cur is None:
            s.set(new, "op", 1)
        else:
            s.hide(s.cur, dur); s.show(new, dur)
        s.cur = new

    def swap(s, a, b, dur=0.22):
        s.hide(a, dur); s.show(b, dur)

    def move(s, cible, dur):
        x, y = POS[cible] if isinstance(cible, str) else cible
        s.tw("cur", "tx", x, dur); s.tw("cur", "ty", y, dur)
        s.t += dur * K; s.pos = (x, y)

    def click(s):
        x, y = s.pos
        s.set("rip", "tx", x); s.set("rip", "ty", y); s.set("rip", "op", 0.9); s.set("rip", "sx", 0.3); s.set("rip", "sy", 0.3)
        s.tw("rip", "op", 0, 0.45); s.tw("rip", "sx", 1.5, 0.45); s.tw("rip", "sy", 1.5, 0.45)
        for p in ("sx", "sy"):
            s.tw("cur", p, 0.82, 0.08); s.tw("cur", p, 1, 0.14, at=s.t + 0.08 * K)
        s.t += 0.32 * K

    def toast(s, texte, tenue=1.9):
        s.set("toast-t", "text", texte)
        s.tw("toast", "op", 1, 0.25)
        s.tw("toast", "op", 0, 0.3, at=s.t + (0.25 + tenue) * K)

    def sortie(s):
        s.t = max(s.t, s.end)          # attend la fin de tout (message effacé, tiroir fermé) : image finale propre
        for k in s.tr:
            s.tr[k].sort(key=lambda e: e[0])
        return round(s.t + 0.25, 2)


# ------------------------------------------------------------------ AVANT : consulter, importer, attendre
def frise_avant():
    tl = TL((640, 430))
    tl.screen("s-av-accueil")
    tl.wait(0.4)
    tl.move((560, 400), 0.7); tl.move("av-creer", 0.7); tl.set("s-av-accueil-btn", "fill", CORAL_L); tl.click()
    tl.screen("s-av-creation"); tl.wait(0.8)
    tl.move("av-tpl-1", 0.7); tl.set("av-tpl-1", "fill", CORAL_L); tl.click()
    tl.toast("Template Road EMEA téléchargé", 1.0); tl.wait(1.2)
    tl.move("av-drop", 0.7); tl.click()
    tl.set("av-drop-t", "text", "appel_offres_road.xlsx"); tl.swap("av-fleche", "av-fichier", 0.15); tl.wait(0.7)
    tl.move("av-creer2", 0.7); tl.set("av-creer2", "fill", CORAL_D); tl.click()
    tl.screen("s-av-accueil2"); tl.wait(0.7)
    tl.move("av-ligne-cours", 0.7); tl.wait(3.0)
    return tl


# ------------------------------------------------------------------ APRÈS : enfants, tiroir, récurrence, progression
def frise_apres():
    tl = TL((640, 430))
    tl.screen("s-ap-accueil")
    tl.wait(0.4)
    tl.move("ap-conso", 0.7); tl.wait(0.5)
    tl.move("ap-chev0", 0.7); tl.click()
    tl.screen("s-ap-enfants"); tl.wait(1.8)
    tl.click(); tl.screen("s-ap-accueil"); tl.wait(0.4)
    tl.move("ap-creer", 0.8); tl.set("ap-btn", "fill", CORAL_L); tl.click()
    tl.tw("ap-dim", "op", 0.3, 0.3); tl.tw("ap-drawer", "tx", DX, 0.4); tl.wait(1.2)
    tl.move("d-tab-imp", 0.6); tl.click()
    tl.set("d-t1", "fill", CORAL); tl.set("d-t2", "fill", MUTED); tl.tw("d-pill", "tx", 30, 0.25)
    tl.swap("d-tpl", "d-imp", 0.2); tl.show("d-cta"); tl.wait(0.4)
    tl.move("d-import-btn", 0.6); tl.click(); tl.swap("d-btn", "d-file", 0.15); tl.show("d-ctlg"); tl.wait(0.2)
    tl.tw("d-prog", "w", 344, 1.0); tl.wait(1.05)
    tl.set("d-ctl", "text", "✓ Fichier conforme · 12 480 lignes"); tl.set("d-ctl", "fill", GREEN); tl.wait(0.4)
    tl.move("d-nom", 0.6); tl.click()
    for dt, txt in [(0.0, "Appel_"), (0.2, "Appel_offres_"), (0.4, "Appel_offres_Route_2024")]:
        tl.set("d-nom", "text", txt, at=tl.t + dt * K)
    tl.set("d-nom", "fill", DARKT); tl.wait(0.7)
    tl.move("d-chk-rec", 0.6); tl.click(); tl.show("d-chk-rec-ok", 0.1); tl.wait(0.4)
    tl.move("d-confirm", 0.6); tl.click()
    tl.swap("d-imp", "d-rec"); tl.hide("d-tabs"); tl.show("d-step"); tl.set("d-sub", "text", "Appel_offres_Route_2024"); tl.wait(0.4)
    tl.move("d-radio-hebdo", 0.6); tl.click(); tl.show("d-dot-h", 0.1); tl.show("d-days"); tl.wait(0.4)
    tl.move("d-day-j", 0.5); tl.click()
    tl.set("d-day-3-c", "fill", CORAL); tl.set("d-day-3-c", "stroke", CORAL); tl.set("d-day-3-t", "fill", WHITE); tl.wait(0.4)
    tl.move("d-heure", 0.5); tl.click(); tl.show("d-list", 0.15); tl.wait(0.4)
    tl.move("d-h-08", 0.4); tl.set("d-h-1", "fill", GREY_L); tl.wait(0.2); tl.click()
    tl.hide("d-list", 0.15); tl.set("d-heure-t", "text", "08:00"); tl.set("d-heure-t", "fill", DARKT); tl.wait(0.3)
    tl.show("d-info"); tl.wait(1.0)
    tl.move("d-confirm", 0.6); tl.click()
    tl.swap("d-rec", "d-ok"); tl.hide("d-cta"); tl.hide("d-step"); tl.wait(1.5)
    tl.move("d-fermer", 0.6); tl.click()
    tl.tw("ap-drawer", "tx", 1200, 0.35); tl.tw("ap-dim", "op", 0, 0.35); tl.screen("s-ap-cours", 0.3); tl.wait(0.5)
    tl.move("ap-ligne-cours", 0.7)
    t0 = tl.t
    tl.tw("ap-prog", "w", 85.8, 2.4, at=t0)
    for dt, pct in [(0.6, 31), (1.2, 52), (1.8, 68), (2.3, 78)]:
        tl.set("ap-pct", "text", f"{pct}%", at=t0 + dt * K)
    tl.wait(3.0)
    return tl


VARIANTES = {
    "smartscan-avant": dict(titre="Ancien Smartscan : consulter les rapports, importer un fichier, attendre sans suivi",
                            ecrans=lambda: av_accueil("s-av-accueil", False) + av_creation() + av_accueil("s-av-accueil2", True),
                            frise=frise_avant, fixe=lambda: ""),
    "smartscan-apres": dict(titre="Nouveau Smartscan : rapports récurrents, création dans un tiroir, suivi de la progression",
                            ecrans=lambda: ap_accueil() + ap_enfants() + ap_cours() + tiroir(),
                            frise=frise_apres, fixe=lambda: ""),
}

# ------------------------------------------------------------------ la page HTML (SVG + lecteur)
HTML = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%%TITRE%%</title>
<style>
html,body{margin:0;height:100%;background:#0B0B12;overflow:hidden}
#app{display:flex;flex-direction:column;height:100vh}
svg{flex:1 1 0;min-height:0;width:100%;display:block}
#bar{height:5.98vh;min-height:26px;display:flex;align-items:center;gap:1.6vh;padding:0 1.6vh;box-sizing:border-box;font-family:Inter,Arial,sans-serif}
#pp{font:inherit;font-size:max(11px,2.2vh);color:#F5F3FF;background:transparent;border:1px solid rgba(245,243,255,.45);border-radius:999px;padding:.4vh 1.8vh;cursor:pointer;display:flex;gap:.8vh;align-items:center}
#pp:hover,#pp:focus-visible{border-color:#F5F3FF;outline:none}
#track{flex:1;height:.9vh;min-height:4px;background:rgba(245,243,255,.14);border-radius:99px;cursor:pointer;overflow:hidden}
#fill{height:100%;width:0;background:linear-gradient(90deg,#FFC46B,#FF4FA0,#B23FE0)}
</style></head><body>
<div id="app">
<svg viewBox="0 0 1200 692" preserveAspectRatio="xMidYMid meet" role="img" aria-label="%%TITRE%%">
%%SVG%%
</svg>
<div id="bar"><button id="pp" type="button" aria-label="Lecture ou pause"><span id="ppi">❚❚</span><span id="ppt">Pause</span></button><div id="track" aria-hidden="true"><div id="fill"></div></div></div>
</div>
<script>
const TR=%%TR%%, INIT=%%INIT%%, END=%%END%%, HOLD=2.2;
const DEF={op:1,tx:0,ty:0,sx:1,sy:1}, $=id=>document.getElementById(id), EL={};
for(const k in TR){const id=k.split('|')[0];EL[id]=$(id);}
const ease=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function val(k,t){const p0=k.split('|')[1];let v=(k in INIT)?INIT[k]:DEF[p0];
  for(const e of TR[k]){if(e[0]>t)break;
    if(e[1]==='s')v=e[2];
    else{const p=e[3]>0?Math.min(1,(t-e[0])/e[3]):1;v=(typeof e[2]==='number')?e[4]+(e[2]-e[4])*ease(p):e[2];}}
  return v;}
function draw(t){const tf={};
  for(const k in TR){const [id,p]=k.split('|'),el=EL[id];if(!el)continue;const v=val(k,t);
    if(p==='op')el.setAttribute('opacity',v);
    else if(p==='text')el.textContent=v;
    else if(p==='fill'||p==='stroke')el.setAttribute(p,v);
    else if(p==='w')el.setAttribute('width',v);
    else(tf[id]=tf[id]||{})[p]=v;}
  for(const id in tf){const o=tf[id],g=p=>(p in o)?o[p]:((id+'|'+p) in INIT?INIT[id+'|'+p]:DEF[p]);
    EL[id].setAttribute('transform','translate('+g('tx')+' '+g('ty')+') scale('+g('sx')+' '+g('sy')+')');}
  $('fill').style.width=(Math.min(t,END)/END*100)+'%';}
const RM=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
let t=0,playing=!RM,last=null,dirty=true;
function setPlaying(p){playing=p;last=null;$('ppt').textContent=p?'Pause':'Lecture';$('ppi').textContent=p?'❚❚':'▶';}
function frame(ts){
  if(playing){if(last!==null)t+=(ts-last)/1000;last=ts;if(t>END+HOLD)t=0;draw(Math.min(t,END));}
  else if(dirty){draw(Math.min(t,END));dirty=false;}
  requestAnimationFrame(frame);}
$('pp').addEventListener('click',()=>setPlaying(!playing));
$('track').addEventListener('click',e=>{const r=e.currentTarget.getBoundingClientRect();t=Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*END;last=null;dirty=true;});
addEventListener('message',e=>{let d=e.data;if(d&&typeof d==='object')d=d.type||d.action||d.message||d.etat||'';
  d=String(d).toLowerCase();
  if(d==='lecture'||d==='play'){if(!RM)setPlaying(true);}else if(d==='pause'||d==='stop')setPlaying(false);});
window.seek=s=>{t=s;dirty=true;};window.setPlaying=setPlaying;window.END=END;
if(RM){t=END;setPlaying(false);}
requestAnimationFrame(frame);
</script></body></html>
"""


def page(kind):
    INIT.clear(); POS.clear()
    v = VARIANTES[kind]
    ecrans = v["ecrans"]()
    calq = calques()
    tl = v["frise"]()
    fin = tl.sortie()
    svg = (DEFS + f'<g clip-path="url(#win)">' + R(0, 0, CW, CH, BGAPP) + pied() + ecrans + entete() + barre_fenetre() + calq + "</g>")
    # contrôle : chaque élément animé existe, chaque position nommée existe
    for k in tl.tr:
        assert f'id="{k.split("|")[0]}"' in svg, f"élément introuvable : {k}"
    vus = {k: v_ for k, v_ in INIT.items() if k.split("|")[0] in {x.split("|")[0] for x in tl.tr}}
    html = (HTML.replace("%%TITRE%%", escape(v["titre"], quote=True)).replace("%%SVG%%", svg)
            .replace("%%TR%%", json.dumps(tl.tr, ensure_ascii=False, separators=(",", ":")))
            .replace("%%INIT%%", json.dumps(vus, ensure_ascii=False, separators=(",", ":")))
            .replace("%%END%%", str(fin)))
    return html, fin


if __name__ == "__main__":
    dossier = sys.argv[1]
    for kind in VARIANTES:
        html, fin = page(kind)
        with open(f"{dossier}/wireframe-{kind}.html", "w", encoding="utf-8") as f:
            f.write(html)
        print("ok", kind, f"{fin:.1f} s")
