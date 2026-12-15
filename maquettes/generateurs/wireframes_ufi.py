"""Animations des wireframes UFI (avant / après) : pages HTML autonomes.
Même moteur, même format (fenêtre 1200 x 692) et même rythme que les wireframes Connect (VITESSE = 0.6).

Usage : python wireframes_ufi.py <dossier de sortie>
"""
import json, random, sys
from html import escape

import wireframes as W
from wireframes import (T, R, G, POS, TL, HTML, fenetre, toast, curseur, corps,
                        CORAL, CORAL_L, DARKT, MUTED, LINE, BGAPP, WHITE, GREEN, GREEN_L, BLUE, BLUE_L, GREY_L,
                        WX, WY, WW, WH, HY, BY)

ORANGE = "#F2994A"; VIOLET = "#9B51E0"; ROUGE = "#E5484D"; BLEU_B = "#D6E6FB"
COULEURS = [BLUE, ORANGE, VIOLET]


# ---------------------------------------------------------------- en-tête de l'application Smart (avant et après)
def entete_smart():
    s = R(WX, HY, WW, 56, WHITE, rx=0) + f'<line x1="{WX}" y1="{HY+56}" x2="{WX+WW}" y2="{HY+56}" stroke="{LINE}"/>'
    s += T(WX + 28, HY + 36, "upply", 24, CORAL, 800)
    s += T(WX + 140, HY + 34, "SMART", 12.5, CORAL, 800, ls=0.5) + f'<path d="M{WX+190} {HY+27} l4 4 l4 -4" fill="none" stroke="{CORAL}" stroke-width="1.5"/>'
    s += R(WX + 138, HY + 41, 64, 2.5, CORAL, rx=1)
    s += T(WX + 232, HY + 34, "Connect", 12.5, DARKT, 600) + f'<path d="M{WX+290} {HY+27} l4 4 l4 -4" fill="none" stroke="{DARKT}" stroke-width="1.5"/>'
    s += T(WX + WW - 170, HY + 34, "Market Insights", 12, DARKT, 600, "end")
    for i in range(3):
        s += f'<circle cx="{WX+WW-140+i*30}" cy="{HY+29}" r="7" fill="none" stroke="{DARKT}" stroke-width="1.4"/>'
    return s


# ---------------------------------------------------------------- petits éléments
def courbe(x, y, w, h, seed, n=70, amp=0.5, tend=0.0, depart=0.55):
    rnd = random.Random(seed)
    v, pts = depart, []
    for i in range(n):
        v += (rnd.random() - 0.5) * 0.07 * amp * 2 + tend
        v = min(max(v, 0.08), 0.92)
        pts.append((x + w * i / (n - 1), y + h * (1 - v)))
    return pts


def lisser(pts, k=3):
    out = []
    for i in range(len(pts)):
        a, b = max(0, i - k), min(len(pts), i + k + 1)
        out.append((pts[i][0], sum(p[1] for p in pts[a:b]) / (b - a)))
    return out


def chemin(pts):
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts)


def sparkline(x, y, w, h, seed, c):
    pts = courbe(x, y, w, h, seed, 24, 1.2)
    return f'<path d="{chemin(pts)}" fill="none" stroke="{c}" stroke-width="1.4"/>'


def icone_export(x, y, lab, c=CORAL):
    return (f'<path d="M{x} {y+3} a3 3 0 0 1 3 -3 H{x+20} L{x+28} {y+8} V{y+33} a3 3 0 0 1 -3 3 H{x+3} a3 3 0 0 1 -3 -3 Z" fill="{WHITE}" stroke="{c}" stroke-width="1.6"/>'
            f'<path d="M{x+20} {y} V{y+8} H{x+28}" fill="none" stroke="{c}" stroke-width="1.6"/>'
            + R(x - 4, y + 17, 30, 13, c, rx=2) + T(x + 11, y + 27, lab, 8.5, WHITE, 800, "middle"))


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


def mode(x, y, m, c=CORAL):
    s = R(x, y, 32, 30, "#FCEDEB", rx=6)
    if m == "camion":
        return s + camion(x + 4, y + 8, c)
    if m == "bateau":
        return s + bateau(x + 4, y + 8, c)
    return s + avion(x + 3, y + 7, c)


def etoile(cx, cy, r, plein, id=None):
    import math
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    i = f' id="{id}"' if id else ""
    return f'<polygon{i} points="{" ".join(pts)}" fill="{"#F5B700" if plein else WHITE}" stroke="{"#F5B700" if plein else "#B5B9C1"}" stroke-width="1.4"/>'


def bouton_periodes(x, y, actif="12 M", prefixe=""):
    s = ""
    for lab in ["3 M", "6 M", "12 M", "24 M", "YTD", "TOUT"]:
        w = 46 if len(lab) < 4 else 52
        on = lab == actif
        s += R(x, y, w, 28, DARKT if on else WHITE, None if on else LINE, rx=4) + T(x + w / 2, y + 18, lab, 10.5, WHITE if on else DARKT, 700, "middle")
        x += w + 8
    return s


# ======================================================================== AVANT
CORRIDORS_AVANT = [("Asie - Amérique du Nord", "Spot", "+0,95 %", "-1,96 %", "bateau"),
                   ("Allemagne - Espagne", "Contract", "+1,12 %", "+2,40 %", "camion"),
                   ("Pologne - Allemagne", "Spot", "-0,84 %", "-3,10 %", "camion"),
                   ("Europe - Amérique du Nord", "Contract", "+0,31 %", "+0,58 %", "avion"),
                   ("Europe - Asie", "Spot", "-2,05 %", "+4,72 %", "bateau"),
                   ("Intra Espagne", "Contract", "+0,12 %", "-0,46 %", "camion"),
                   ("Asie - Europe", "Spot", "+0,66 %", "+1,03 %", "avion")]

NOMS_LONGS = ["[Sea freight] Asie - Amérique du Nord Côte Ouest (FEU 40' std, spot)",
              "[Sea freight] Asie du Sud-Est - Europe du Nord via Suez (TEU 20', contract)",
              "[Road EMEA] Pologne (PL-30) - Allemagne (DE-4x) FTL 24t spot",
              "[Road EMEA] Espagne (ES-08/ES-28) - Allemagne Sud (DE-8x) FTL contract",
              "[Air freight] Europe (FRA/CDG/AMS) - Amérique du Nord (ORD) GCR >1000 kg",
              "[Rail] France (FR-69) - Italie (IT-20) intermodal UTI 45' contract",
              "[Road EMEA] Benelux (BE/NL/LU) - France Nord (FR-59/62) LTL groupage"]


def champ_corridor(x, y, w, texte, id):
    s = T(x, y - 8, "Rechercher un corridor", 10.5, MUTED, 700)
    s += R(x, y, w, 34, WHITE, LINE, rx=4)
    tw = min(w - 40, len(texte) * 6.0 + 40)
    s += R(x + 8, y + 7, tw, 20, WHITE, CORAL, rx=10, sw=1.2, id=f"{id}-chip")
    s += T(x + 18, y + 21, texte, 10.5, CORAL, 700, id=f"{id}-chip-t")
    s += T(x + tw - 4, y + 21, "×", 12, CORAL, 800)
    s += f'<path d="M{x+w-24} {y+14} l6 6 l6 -6" fill="none" stroke="{CORAL}" stroke-width="1.6"/>'
    POS[id] = (x + w - 18, y + 17)
    return s


def ecran_avant_accueil():
    s = T(WX + 40, BY + 48, "Freight Index (UFI)", 24, DARKT, 800)
    s += R(WX + 40, BY + 58, 60, 3, CORAL, rx=1.5)
    px, py, pw = WX + 40, BY + 76, WW - 80
    s += R(px, py, pw, 500, WHITE, LINE, rx=4)
    s += T(px + 24, py + 30, "Rechercher un corridor", 10.5, MUTED, 700)
    s += R(px + 24, py + 38, 460, 34, WHITE, LINE, rx=4) + T(px + 36, py + 60, "Sélectionnez un corridor", 12, "#B5B9C1")
    s += f'<path d="M{px+460} {py+52} l6 6 l6 -6" fill="none" stroke="{CORAL}" stroke-width="1.6"/>'
    s += icone_export(px + pw - 86, py + 36, "PDF") + icone_export(px + pw - 46, py + 36, "XLS")
    # tableau : une liste à consulter une ligne à la fois (pas de courbe, pas de sélection)
    hy = py + 92
    for c, dx in [("Corridor", 70), ("Type", 330), ("6 M", 560), ("12 M", 700)]:
        s += T(px + dx, hy + 20, c, 11.5, DARKT, 800)
    for i, (nom, typ, m6, m12, md) in enumerate(CORRIDORS_AVANT):
        y = hy + 40 + i * 50
        s += R(px + 14, y, pw - 28, 42, WHITE, "#D5D8DE", rx=4)
        s += mode(px + 24, y + 6, md)
        s += T(px + 70, y + 26, nom, 13, DARKT, 600)
        ok = typ == "Spot"
        s += R(px + 330, y + 11, 66 if ok else 74, 20, BLUE_L if ok else "#F1E7FC", rx=10) + T(px + 330 + (33 if ok else 37), y + 25, typ, 10.5, BLUE if ok else VIOLET, 700, "middle")
        s += T(px + 560, y + 26, m6.replace(" %", ""), 12.5, DARKT) + T(px + 700, y + 26, m12.replace(" %", ""), 12.5, DARKT)
        s += R(px + pw - 150, y + 8, 104, 26, CORAL, rx=13, id=f"av-consulter-{i}") + T(px + pw - 98, y + 25.5, "Consulter", 12, WHITE, 800, "middle")
        POS[f"av-consulter-{i}"] = (px + pw - 98, y + 21)
    return G(corps(s, "s-av-accueil"), id="s-av-accueil", hidden=True)


def ecran_avant_detail():
    s = T(WX + 40, BY + 48, "Freight Index (UFI)", 24, DARKT, 800)
    s += R(WX + 40, BY + 58, 60, 3, CORAL, rx=1.5)
    px, py, pw = WX + 40, BY + 76, WW - 80
    s += R(px, py, pw, 510, WHITE, LINE, rx=4)
    s += champ_corridor(px + 24, py + 38, 540, NOMS_LONGS[0], "av-champ")
    s += bouton_periodes(px + 590, py + 41)
    s += icone_export(px + pw - 86, py + 34, "PDF") + icone_export(px + pw - 46, py + 34, "XLS")
    # graphique
    gx, gy, gw, gh = px + 60, py + 100, pw - 100, 300
    for k in range(6):
        yy = gy + k * gh / 5
        s += f'<line x1="{gx}" y1="{yy:.0f}" x2="{gx+gw}" y2="{yy:.0f}" stroke="{LINE}"/>' + T(gx - 10, yy + 4, str(130 - k * 10), 9.5, MUTED, 400, "end")
    mois = ["mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc.", "janv.", "févr.", "mars", "avr."]
    for k, m in enumerate(mois):
        s += T(gx + k * gw / 13, gy + gh + 18, m, 9.5, MUTED, 400, "middle")
    fx = gx + gw * 0.86
    s += f'<line x1="{fx:.0f}" y1="{gy}" x2="{fx:.0f}" y2="{gy+gh}" stroke="#C9CCD3" stroke-dasharray="3 3"/>'
    for k, seed in enumerate([3, 11]):
        pts = courbe(gx, gy, gw * 0.86, gh, seed, 60, 1.3, 0.0, 0.7 if k == 0 else 0.45)
        last = pts[-1]
        prev = [(fx + (gx + gw - fx) * j / 6, last[1] + (random.Random(seed + j).random() - 0.5) * 30) for j in range(7)]
        prev[0] = last
        band = chemin([(a, b - 18) for a, b in prev]) + " L" + " L".join(f"{a:.1f} {b+18:.1f}" for a, b in reversed(prev)) + " Z"
        g = (f'<path d="{band}" fill="{BLEU_B}" fill-opacity="0.7"/><path d="{chemin(pts)}" fill="none" stroke="{BLUE}" stroke-width="2.4"/>'
             f'<path d="{chemin(prev)}" fill="none" stroke="{BLUE}" stroke-width="2.4" stroke-dasharray="2 5" stroke-linecap="round"/>')
        s += G(g, id=f"av-courbe-{k}", hidden=k == 1)
    s += R(gx, gy + gh + 34, 14, 6, BLUE, rx=1) + T(gx + 22, gy + gh + 40, NOMS_LONGS[0], 10.5, DARKT, 700, id="av-legende")
    s += T(gx + 22, gy + gh + 58, "— Freight Index (UFI)     ••• Prévisions", 10, MUTED)
    # liste déroulante : noms longs, peu lisibles
    dx, dy, dw = px + 24, py + 76, 640
    d = R(dx, dy, dw, 7 * 34 + 10, WHITE, LINE, rx=4, extra='filter="url(#ombre)"')
    for i, nom in enumerate(NOMS_LONGS):
        y = dy + 5 + i * 34
        d += R(dx + 4, y, dw - 22, 32, WHITE, rx=2, id=f"av-dd-{i}")
        d += T(dx + 14, y + 21, nom, 11.5, DARKT, 400)
        POS[f"av-dd-{i}"] = (dx + 200, y + 16)
    d += R(dx + dw - 12, dy + 8, 5, 90, "#C9CCD3", rx=2.5)
    s += G(d, id="av-dd", hidden=True)
    return G(corps(s, "s-av-detail"), id="s-av-detail", hidden=True)


def frise_avant():
    tl = W._frise_base()
    tl.screen("s-av-accueil")
    tl.wait(0.6)
    # on parcourt la liste : du texte brut, rien à sélectionner
    tl.move((WX + 400, BY + 220), 0.8); tl.wait(0.3)
    tl.move((WX + 400, BY + 420), 0.9); tl.wait(0.5)
    # un seul indice à la fois : « Consulter »
    tl.move("av-consulter-0", 0.8); tl.set("av-consulter-0", "fill", "#D9443C"); tl.wait(0.3)
    tl.click()
    tl.screen("s-av-detail")
    tl.wait(1.6)
    tl.move((WX + 700, BY + 300), 0.8); tl.wait(0.8)
    # changer de corridor : la liste déroulante, le seul moyen de rechercher
    tl.move("av-champ", 0.8); tl.click()
    tl.show("av-dd"); tl.wait(0.6)
    for i in [1, 3, 2, 4]:
        tl.move(POS[f"av-dd-{i}"], 0.55)
        tl.set(f"av-dd-{i}", "fill", GREY_L); tl.wait(0.6); tl.set(f"av-dd-{i}", "fill", WHITE)
    tl.move("av-dd-2", 0.5); tl.set("av-dd-2", "fill", GREY_L); tl.wait(0.4); tl.click()
    tl.hide("av-dd")
    tl.set("av-champ-chip-t", "text", NOMS_LONGS[2]); tl.set("av-legende", "text", NOMS_LONGS[2])
    tl.hide("av-courbe-0"); tl.show("av-courbe-1")
    tl.wait(2.4)
    return tl


# ======================================================================== APRÈS
LIGNES = [("Allemagne - France", "Contract", "camion", "128,64", "+1,7 %", "+2,7 %", "+0,95 %", "-1,96 %", True),
          ("Allemagne - Espagne", "Contract", "camion", "134,98", "+2,1 %", "+2,7 %", "+0,95 %", "-1,96 %", False),
          ("Europe - Asie", "Full", "bateau", "145,00", "-15,5 %", "+2,7 %", "+0,95 %", "-1,96 %", False),
          ("Intra Espagne", "Contract", "camion", "135,42", "-3,7 %", "+2,7 %", "+0,95 %", "+3,04 %", False),
          ("France - Italie", "Contract", "camion", "111,42", "+2,7 %", "+1,56 %", "+2,58 %", "+0,40 %", False),
          ("Pologne - Allemagne", "Spot", "camion", "117,16", "+7,0 %", "+1,48 %", "-0,62 %", "+5,37 %", False)]
SELECTION = [0, 1, 2]     # les 3 indices comparés


def ecran_apres_accueil():
    s = ""
    # bandeau d'en-tête de page : carte titre + recherche
    px, pw = WX + 40, WW - 80
    s += R(px, BY + 22, pw, 118, WHITE, LINE, rx=10)
    s += T(px + 36, BY + 58, "Upply Freight Index (UFI)", 19, DARKT, 800)
    s += T(px + 36, BY + 81, "Comment fonctionnent les Upply Freight Index ?", 12, MUTED) + T(px + 326, BY + 81, "Consulter nos méthodologies", 12, CORAL, 700)
    s += R(px + 36, BY + 96, 260, 28, WHITE, LINE, rx=4) + T(px + 48, BY + 114, "Nom de l'indice", 11.5, "#B5B9C1")
    s += f'<circle cx="{px+278}" cy="{BY+109}" r="5" fill="none" stroke="{MUTED}" stroke-width="1.3"/>'
    # actions, bien à l'intérieur de l'encart
    s += T(px + pw - 296, BY + 115, "", 11.5, MUTED, 700, "end", id="ap-compteur")
    s += R(px + pw - 280, BY + 92, 110, 34, WHITE, CORAL, rx=17, sw=1.4) + T(px + pw - 225, BY + 113.5, "Exporter", 12.5, CORAL, 800, "middle")
    POS["ap-exporter"] = (px + pw - 225, BY + 109)
    s += R(px + pw - 156, BY + 92, 120, 34, GREY_L, rx=17, id="ap-comparer-bg") + T(px + pw - 96, BY + 113.5, "Comparer", 12.5, "#B5B9C1", 800, "middle", id="ap-comparer-t")
    POS["ap-comparer"] = (px + pw - 96, BY + 109)
    # tableau
    ty = BY + 156
    s += R(px, ty, pw, 460, WHITE, LINE, rx=10)
    head = [("", 20), ("Type", 52), ("Nom de l'indice", 110), ("Valeur", 330), ("12 derniers mois", 450), ("3 M", 690), ("6 M", 790), ("12 M", 890), ("Favori", 1010)]
    for c, dx in head:
        s += T(px + dx, ty + 30, c, 11, MUTED, 800)
    s += f'<line x1="{px}" y1="{ty+44}" x2="{px+pw}" y2="{ty+44}" stroke="{LINE}"/>'
    for i, (nom, typ, ico, val, var, m3, m6, m12, fav) in enumerate(LIGNES):
        y = ty + 44 + i * 66
        s += R(px + 1, y + 1, pw - 2, 64, WHITE, rx=0, id=f"ap-ligne-{i}")
        s += R(px + 20, y + 25, 16, 16, WHITE, "#B5B9C1", rx=3, sw=1.4, id=f"ap-cb-{i}")
        s += G(R(px + 20, y + 25, 16, 16, CORAL, rx=3) + f'<path d="M{px+24} {y+33} l3 3 l6 -7" stroke="{WHITE}" stroke-width="2" fill="none" stroke-linecap="round"/>', id=f"ap-cb-{i}-ok", hidden=True)
        POS[f"ap-cb-{i}"] = (px + 28, y + 33)
        s += R(px + 50, y + 18, 32, 30, "#FCEDEB", rx=6) + (camion(px + 54, y + 26, CORAL) if ico == "camion" else bateau(px + 54, y + 26, CORAL))
        s += T(px + 110, y + 30, nom, 13.5, DARKT, 800) + T(px + 110, y + 48, typ, 11, MUTED)
        s += T(px + 330, y + 30, val, 13.5, DARKT, 800)
        cv = GREEN if var.startswith("+") else ROUGE
        s += T(px + 330, y + 48, ("▲ " if var.startswith("+") else "▼ ") + var.lstrip("+-"), 10.5, cv, 700)
        s += sparkline(px + 450, y + 18, 200, 30, 40 + i, CORAL)
        for dx, v in [(690, m3), (790, m6), (890, m12)]:
            s += T(px + dx, y + 38, v, 12.5, GREEN if v.startswith("+") else ROUGE, 700)
        s += etoile(px + 1030, y + 33, 10, fav, id=f"ap-fav-{i}")
        POS[f"ap-fav-{i}"] = (px + 1030, y + 33)
        s += f'<line x1="{px+16}" y1="{y+65}" x2="{px+pw-16}" y2="{y+65}" stroke="{LINE}"/>'
    return G(corps(s, "s-ap-accueil"), id="s-ap-accueil", hidden=True)


def ecran_apres_comparaison():
    s = ""
    px, pw = WX + 30, WW - 60
    s += R(px, BY + 16, pw, 56, WHITE, rx=0)
    s += R(px + 14, BY + 30, 60, 28, WHITE, CORAL, rx=4, sw=1.2) + T(px + 44, BY + 48.5, "Retour", 11.5, CORAL, 700, "middle")
    POS["ap-retour"] = (px + 44, BY + 44)
    x = px + 96
    for k, i in enumerate(SELECTION):
        nom, typ = LIGNES[i][0], LIGNES[i][1]
        w = len(nom) * 7.2 + 64
        c = COULEURS[k]
        s += R(x, BY + 24, w, 40, WHITE, c, rx=20, sw=1) + (camion(x + 12, BY + 38, c) if LIGNES[i][2] == "camion" else bateau(x + 10, BY + 36, c))
        s += T(x + 44, BY + 41, nom, 12, c, 800) + T(x + 44, BY + 56, typ, 10, MUTED)
        x += w + 12
    # colonne de gauche
    lx, ly = px, BY + 92
    s += T(lx, ly, "Référence base 100", 11.5, DARKT, 700)
    s += R(lx, ly + 8, 220, 30, WHITE, LINE, rx=4) + T(lx + 12, ly + 28, "01/01/2017", 12, DARKT, 600, id="ap-base100")
    s += f'<rect x="{lx+196}" y="{ly+16}" width="14" height="13" rx="2" fill="none" stroke="{MUTED}" stroke-width="1.2"/>'
    POS["ap-base100"] = (lx + 80, ly + 23)
    POS["ap-cal-btn"] = (lx + 203, ly + 23)
    s += R(lx, ly + 54, 220, 150, WHITE, LINE, rx=6) + T(lx + 14, ly + 80, "Évolutions en bref", 13, DARKT, 700)
    vals = [("sur 3 mois", ["+2,7 %", "+1,9 %", "-15,8 %"]), ("sur 6 mois", ["+0,9 %", "+3,1 %", "-19,0 %"]), ("sur 12 mois", ["-1,9 %", "+4,4 %", "-30,3 %"])]
    for r_, (lab, vs) in enumerate(vals):
        yy = ly + 110 + r_ * 30
        s += T(lx + 14, yy, lab, 11, DARKT)
        for k, v in enumerate(vs):
            s += T(lx + 96 + k * 42, yy, v, 10, COULEURS[k], 800)
    s += R(lx, ly + 216, 220, 80, WHITE, LINE, rx=6) + T(lx + 14, ly + 242, "Prévisions", 13, DARKT, 700)
    s += T(lx + 14, ly + 272, "à 6 semaines", 11, DARKT)
    for k, v in enumerate(["+8,9 %", "+2,1 %", "-4,0 %"]):
        s += T(lx + 96 + k * 42, ly + 272, v, 10, COULEURS[k], 800)
    # graphique
    gx0, gy0, gw0, gh0 = px + 240, BY + 92, pw - 240, 470
    s += T(gx0, gy0, "Dernière mise à jour : 10/01/2024", 11.5, DARKT, 700)
    s += R(gx0, gy0 + 10, gw0, gh0, WHITE, LINE, rx=6)
    s += T(gx0 + 18, gy0 + 42, "Évolution détaillée", 16, DARKT, 600)
    s += bouton_periodes(gx0 + gw0 - 360, gy0 + 22)
    gx, gy, gw, gh = gx0 + 50, gy0 + 70, gw0 - 80, 320
    for k in range(6):
        yy = gy + k * gh / 5
        s += f'<line x1="{gx}" y1="{yy:.0f}" x2="{gx+gw}" y2="{yy:.0f}" stroke="{LINE}"/>'
    fx = gx + gw * 0.84
    s += f'<line x1="{fx:.0f}" y1="{gy}" x2="{fx:.0f}" y2="{gy+gh}" stroke="#C9CCD3" stroke-dasharray="3 3"/>'
    for jeu, (seeds, departs) in enumerate([([21, 22, 23], [0.75, 0.5, 0.3]), ([31, 32, 33], [0.5, 0.5, 0.5])]):
        g = ""
        for k in range(3):
            pts = lisser(courbe(gx, gy, gw * 0.84, gh, seeds[k], 60, 0.9, (0.002, -0.001, 0.0)[k], departs[k]), 2)
            last = pts[-1]
            prev = [(fx + (gx + gw - fx) * j / 6, last[1] + (random.Random(seeds[k] * 7 + j).random() - 0.5) * 24) for j in range(7)]
            prev[0] = last
            if k == 0:
                band = chemin([(a, b - 16) for a, b in prev]) + " L" + " L".join(f"{a:.1f} {b+16:.1f}" for a, b in reversed(prev)) + " Z"
                g += f'<g id="ap-band{jeu}" opacity="{0 if jeu == 0 else 1}"><path d="{band}" fill="{BLEU_B}" fill-opacity="0.4"/></g>'
            g += f'<path id="ap-c{jeu}-{k}" d="{chemin(pts)}" fill="none" stroke="{COULEURS[k]}" stroke-opacity="0.75" stroke-width="1.6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{1 if jeu == 0 else 0}"/>'
            prevs = f'<path d="{chemin(prev)}" fill="none" stroke="{COULEURS[k]}" stroke-opacity="0.65" stroke-width="1.5" stroke-dasharray="2 4" stroke-linecap="round"/>'
            g += f'<g id="ap-prev{jeu}-{k}" opacity="{0 if jeu == 0 else 1}">{prevs}</g>' 
        s += f'<g id="ap-jeu-{jeu}" opacity="{1 if jeu == 0 else 0}">{g}</g>'
    if True:
        s += f'<line x1="{gx}" y1="{gy+gh*0.5:.0f}" x2="{gx+gw}" y2="{gy+gh*0.5:.0f}" stroke="{DARKT}" stroke-opacity="0.35" stroke-dasharray="5 4"/>'
        s += T(gx - 8, gy + gh * 0.5 + 4, "100", 10, DARKT, 700, "end")
    ly2 = gy + gh + 30
    x = gx
    for k, i in enumerate(SELECTION):
        s += R(x, ly2 - 6, 14, 6, COULEURS[k], rx=1) + T(x + 20, ly2, LIGNES[i][0], 10.5, DARKT, 700)
        x += len(LIGNES[i][0]) * 6.6 + 50
    # calendrier de la base 100 (caché au départ)
    cx0, cy0 = lx, ly + 44
    c = R(cx0, cy0, 230, 214, WHITE, LINE, rx=8, extra='filter="url(#ombre)"')
    c += T(cx0 + 16, cy0 + 26, "‹", 15, MUTED, 700) + T(cx0 + 115, cy0 + 26, "janvier 2023", 12.5, DARKT, 800, "middle") + T(cx0 + 212, cy0 + 26, "›", 15, MUTED, 700, "end")
    for j, d in enumerate("LMMJVSD"):
        c += T(cx0 + 22 + j * 31, cy0 + 50, d, 10, MUTED, 700, "middle")
    jour = 1
    for sem in range(5):
        for j in range(7):
            if sem == 0 and j < 6:
                continue
            if jour > 31:
                break
            x_, y_ = cx0 + 22 + j * 31, cy0 + 74 + sem * 28
            if jour == 1:
                c += f'<circle id="ap-cal-1" cx="{x_}" cy="{y_-4}" r="11" fill="{WHITE}"/>'
                POS["ap-cal-1"] = (x_, y_ - 4)
            c += T(x_, y_, str(jour), 11, DARKT, 600, "middle", id="ap-cal-1-t" if jour == 1 else None)
            jour += 1
    s += G(c, id="ap-cal", hidden=True)
    return G(corps(s, "s-ap-comp"), id="s-ap-comp", hidden=True)


def frise_apres():
    tl = W._frise_base()
    for jeu in (0, 1):
        tl.track(f"jeu-{jeu}", f"ap-jeu-{jeu}", "op", 1 if jeu == 0 else 0)
        for k in range(3):
            if jeu == 0:
                tl.track(f"c{k}", f"ap-c0-{k}", "dash", 1)
                tl.track(f"p{k}", f"ap-prev0-{k}", "op", 0)
        if jeu == 0:
            tl.track("band", "ap-band0", "op", 0)
    tl.screen("s-ap-accueil")
    tl.wait(0.6)
    # favoris : un indice déjà suivi, on en ajoute un second
    tl.move((WX + 600, BY + 260), 0.8); tl.wait(0.4)
    tl.move("ap-fav-1", 0.8); tl.click()
    tl.set("ap-fav-1", "fill", "#F5B700"); tl.set("ap-fav-1", "stroke", "#F5B700")
    tl.toast("Ajouté à vos favoris"); tl.wait(1.8)
    # sélection de 3 indices à comparer
    for n, i in enumerate(SELECTION):
        tl.move(f"ap-cb-{i}", 0.6 if n else 0.8); tl.click()
        tl.show(f"ap-cb-{i}-ok"); tl.set(f"ap-ligne-{i}", "fill", "#FFF7F6")
        tl.set("ap-compteur", "text", f"{n+1} indice{'s' if n else ''} sélectionné{'s' if n else ''}")
        if n == 1:
            tl.set("ap-comparer-bg", "fill", CORAL); tl.set("ap-comparer-t", "fill", WHITE)
        tl.wait(0.25)
    tl.move("ap-comparer", 0.8); tl.click()
    tl.screen("s-ap-comp")
    tl.wait(0.3)
    for k in range(3):
        tl.anim(f"c{k}", 0, 1.4, at=tl.t + k * 0.25 * tl.k)
        tl.anim(f"p{k}", 1, 0.3, at=tl.t + (1.4 + k * 0.25) * tl.k)
    tl.anim("band", 1, 0.3, at=tl.t + 1.4 * tl.k)
    tl.wait(2.2)
    # base 100 : on change la date de référence, les courbes se recalent
    tl.move("ap-cal-btn", 0.9); tl.click()
    tl.show("ap-cal"); tl.wait(0.5)
    tl.move("ap-cal-1", 0.6); tl.set("ap-cal-1", "fill", CORAL); tl.set("ap-cal-1-t", "fill", WHITE); tl.wait(0.2); tl.click()
    tl.hide("ap-cal"); tl.set("ap-base100", "text", "01/01/2023")
    tl.anim("jeu-0", 0, 0.5); tl.anim("jeu-1", 1, 0.5); tl.wait(0.6)
    tl.toast("Base 100 au 01/01/2023 : les 3 indices sont recalés"); tl.wait(1.8)
    # retour à l'accueil, la sélection est conservée : export
    tl.move("ap-retour", 0.9); tl.click()
    tl.screen("s-ap-accueil")
    tl.wait(0.6)
    tl.move("ap-exporter", 0.9); tl.click()
    tl.toast("3 indices exportés en Excel · 7 exports restants ce mois-ci"); tl.wait(2.6)
    # Le message reste affiché au moins 1,92 s (voir toast()) : plus longtemps que l'attente ci-dessus.
    # On attend donc qu'il ait fini de s'effacer, pour que l'image finale (« réduire les animations »)
    # montre la page sans ce message par-dessus le tableau.
    fin_message = max(t for t, _ in tl.tracks["toast"]["keys"])
    tl.t = max(tl.t, fin_message)
    return tl


VARIANTES = {
    "ufi-avant": dict(titre="Ancienne page UFI : consulter un indice, puis en chercher un autre",
                      ecrans=lambda: ecran_avant_accueil() + ecran_avant_detail(),
                      heads=lambda: {"s-av-accueil": entete_smart(), "s-av-detail": entete_smart()},
                      frise=frise_avant),
    "ufi-apres": dict(titre="Nouvelle page UFI : favoris, comparaison de 3 indices, base 100, export",
                      ecrans=lambda: ecran_apres_accueil() + ecran_apres_comparaison(),
                      heads=lambda: {"s-ap-accueil": entete_smart(), "s-ap-comp": entete_smart()},
                      frise=frise_apres),
}


def page(kind):
    W.VARIANTES = VARIANTES          # on réutilise la mise en page et le lecteur de wireframes.py
    return W.page(kind)


if __name__ == "__main__":
    dossier = sys.argv[1]
    for kind in VARIANTES:
        with open(f"{dossier}/wireframe-{kind}.html", "w", encoding="utf-8") as f:
            f.write(page(kind))
        print("ok", kind)
