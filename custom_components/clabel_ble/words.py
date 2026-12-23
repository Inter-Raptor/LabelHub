"""Small French puzzles for a 400 × 240 dot label. Keep the v1 lexicon stable for old QR codes."""

import random
from functools import lru_cache

from PIL import Image, ImageDraw

from .render import block, font

# Five uppercase letters, without accents. Keep definitions short for thermal printing.
WORDS = dict(
    line.split(":")
    for line in """ARBRE:Tronc et cime
AVION:Engin à ailes
AIGLE:Grand rapace
AILES:Pour voler
ALGUE:Végétal marin
ANCRE:Retient le navire
AVRIL:Mois des farces
BALAI:Chasse la poussière
BARBE:Poils au menton
BALLE:Au tennis
BAGUE:Bijou au doigt
BICHE:Mère du faon
BIJOU:Parure
BOITE:Avec couvercle
BOTTE:Chaussure haute
BOULE:À la pétanque
BULLE:Sphère de savon
BRUME:Brouillard léger
CABLE:Fil électrique
CADRE:Entoure la photo
CARTE:Pour se repérer
CERFS:Rois des forêts
CHIEN:Aboie
COEUR:Bat en nous
CORDE:Pour sauter
COUDE:Plie le bras
CRAIE:Écrit au tableau
DENTS:Mordent
DOIGT:Porte une bague
DOSER:Mesurer la quantité
DRONE:Vole sans pilote
ECOLE:Lieu des cours
ECRAN:Affiche une image
ENCRE:Liquide du stylo
EPAIS:Contraire de fin
EPINE:La rose en a
ETAGE:Niveau de maison
ETOLE:Longue écharpe
FLEUR:Dans un bouquet
FORET:Lieu boisé
FRAIS:Un peu froid
FUSEE:Va dans l’espace
GANTS:Habillent les mains
GIVRE:Gel sur les vitres
GLACE:Eau solide
GRUES:Engins de levage
HERBE:Pelouse
HIBOU:Rapace nocturne
HOTTE:Sac du père Noël
HUILE:Dans la vinaigrette
JAUNE:Couleur du citron
JUPON:Sous une jupe
LAMPE:Éclaire
LAPIN:A de longues oreilles
LIVRE:Auteur et pages
LOUPE:Grossit les détails
LUTIN:Aide du père Noël
MAGIE:Art des illusions
METAL:Fer ou cuivre
MIEUX:Contraire de pire
MONDE:La planète entière
MOULE:Coquillage noir
NEIGE:Tombe en flocons
NUAGE:Flotte dans le ciel
OCEAN:Atlantique ou Indien
OMBRE:Te suit au soleil
ORAGE:Éclairs et tonnerre
OURSE:Mère de l’ourson
PAINS:Baguettes et miches
PANDA:Amateur de bambou
PECHE:Fruit à noyau
PIANO:Touches et pédales
PISTE:Pour le ski
PLAGE:Sable et parasols
PLUIE:Tombe en gouttes
PLUME:Habille l’oiseau
POIRE:Fruit du poirier
POMME:Fruit du pommier
PORTE:S’ouvre à clé
POULE:Pond des œufs
PRISE:Accueille la fiche
RADIO:S’écoute en voiture
REINE:Porte une couronne
ROBOT:Automate
ROUGE:Couleur du coquelicot
ROUTE:Voie pour voitures
SABLE:Grains de plage
SAPIN:Arbre de Noël
SAVON:Fait mousser
SERRE:Abri pour plantes
SIGNE:Du zodiaque
SINGE:Primate
SOUPE:Potage
STYLO:Pour écrire
SUCRE:Adoucit le café
TABLE:Meuble du repas
TASSE:Pour le café
TAUPE:Creuse des galeries
TERRE:Notre planète
TIGRE:Félin rayé
TISSU:Fait de fils
TRAIN:Sur des rails
USINE:Lieu de production
VACHE:Donne du lait
VAGUE:Déferle sur la plage
VERRE:Pour boire
VIGNE:Donne du raisin
VITRE:Dans une fenêtre
VOILE:Prend le vent
ZEBRE:Équidé rayé""".splitlines()
)


@lru_cache(maxsize=60)
def crossword(day):
    rng = random.Random("croises-v1-" + day.isoformat())
    for vertical in rng.sample(list(WORDS), len(WORDS)):
        for col in rng.sample([1, 2, 3], 3):
            used = [vertical]
            for letter in vertical[::2]:
                choices = [w for w in WORDS if w[col] == letter and w not in used]
                if not choices:
                    break
                used.append(rng.choice(choices))
            if len(used) == 4:
                return col, tuple(used[1:] + used[:1])
    raise ValueError("Grille indisponible")


DIRECTIONS = ((1, 0), (0, 1), (1, 1), (-1, 1))


def path(x, y, dx, dy):
    return tuple((x + i * dx, y + i * dy) for i in range(5))


LINES = tuple(
    path(x, y, dx, dy)
    for dx, dy in DIRECTIONS
    for x in range(7)
    for y in range(7)
    if 0 <= x + 4 * dx < 7 and 0 <= y + 4 * dy < 7
)


LINES9 = tuple(
    path(x, y, dx, dy)
    for dx, dy in DIRECTIONS
    for x in range(9)
    for y in range(9)
    if 0 <= x + 4 * dx < 9 and 0 <= y + 4 * dy < 9
)


@lru_cache(maxsize=60)
def search(day, n=7):
    lines, total = (LINES, 4) if n == 7 else (LINES9, 6)
    rng = random.Random("meles-v1-" + day.isoformat())
    for _ in range(100):
        targets = rng.sample(list(WORDS), total)
        tiles = {}
        paths = []
        for word, (dx, dy) in zip(
            targets,
            rng.sample(DIRECTIONS, 4)
            + [rng.choice(DIRECTIONS) for _ in range(total - 4)],
        ):
            options = [
                line
                for line in lines
                if line[1] == (line[0][0] + dx, line[0][1] + dy)
                and all(tiles.get(p, c) == c for c, p in zip(word, line))
            ]
            if not options:
                break
            line = rng.choice(options)
            paths.append(line)
            tiles.update(zip(line, word))
        if len(paths) != total:
            continue
        for y in range(n):
            for x in range(n):
                tiles.setdefault((x, y), rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
        candidates = ["".join(tiles[p] for p in line) for line in lines]
        if all(candidates.count(w) + candidates.count(w[::-1]) == 1 for w in targets):
            return tiles, tuple(targets), tuple(paths)
    raise ValueError("Grille indisponible")


STARTS = ((0, 0), (0, 2), (2, 4), (4, 6), (4, 8), (2, 0), (6, 4))


@lru_cache(maxsize=60)
def cross9(day):
    rng = random.Random("croises9-v1-" + day.isoformat())
    for _ in range(500):
        lft, right = rng.sample(list(WORDS), 2)
        bridges = [
            w
            for w in WORDS
            if w[0] == lft[-1] and w[-1] == right[0] and w not in (lft, right)
        ]
        if not bridges:
            continue
        bridge = rng.choice(bridges)
        used = [lft, right, bridge]
        for ch in (lft[0], lft[2], right[2], right[4]):
            choices = [w for w in WORDS if w[2] == ch and w not in used]
            if not choices:
                break
            used.append(rng.choice(choices))
        else:
            return (*used[3:5], bridge, *used[5:], lft, right)
    raise ValueError("Grille indisponible")


def puzzle(day, kind, answer, link, printed=None):
    im = Image.new("L", (400, 240), 255)
    draw = ImageDraw.Draw(im)

    def label(x, y, w, h, t):
        im.paste(block(dict(text=t, size=18, style="Bold", align="left"), w, h), (x, y))

    im.paste(block(dict(kind="qr", text=link), 150, 150), (241, 87))
    if kind != "x":
        label(
            10,
            5,
            205,
            20,
            ("MOTS CROISÉS" if kind == "c" else "MOTS MÊLÉS")
            + "  "
            + (printed or day).strftime("%d/%m"),
        )
    if kind == "x":
        words = cross9(day)
        cells = {}
        for i, ((x, y), word) in enumerate(zip(STARTS, words)):
            cells.update(zip(path(x, y, int(i < 5), int(i >= 5)), word))
        for (x, y), letter in cells.items():
            a, b = 9 + x * 21, 6 + y * 21
            draw.rectangle((a, b, a + 21, b + 21), outline=0, width=2)
            if answer:
                draw.text(
                    (a + 11, b + 11),
                    letter,
                    font=font("Sans", "Bold", 16),
                    anchor="mm",
                    fill=0,
                )
            elif (x, y) in STARTS:
                draw.text(
                    (a + 3, b + 2),
                    str(STARTS.index((x, y)) + 1),
                    font=font("Sans", "Bold", 10),
                    fill=0,
                )
        clues = [f"{i} {WORDS[w]}" for i, w in enumerate(words, 1)]
        for i, t in enumerate(clues):
            if i < 5:
                label(206, 5 + 16 * i, 188, 16, t)
            else:
                label(9, 201 + 16 * (i - 5), 222, 16, t)
        prompt = (
            "1 à 5 horizontalement, 6 et 7 verticalement. Sans accents. "
            + " · ".join(clues)
        )
        solution = " · ".join(f"{i} {w}" for i, w in enumerate(words, 1))
    elif kind == "c":
        col, words = crossword(day)
        for y in range(5):
            for x in range(5):
                a, b = 10 + 40 * x, 31 + 40 * y
                if y % 2 and x != col:
                    draw.rectangle((a, b, a + 40, b + 40), fill=0)
                    continue
                draw.rectangle((a, b, a + 40, b + 40), outline=0, width=2)
                if x == 0 or (x == col and y == 0):
                    draw.text(
                        (a + 3, b + 1),
                        str(4 if x else y // 2 + 1),
                        font=font("Sans", "Bold", 12),
                        fill=0,
                    )
                if answer:
                    letter = words[3][y] if y % 2 else words[y // 2][x]
                    draw.text(
                        (a + 21, b + 21),
                        letter,
                        font=font("Sans", "Bold", 25),
                        anchor="mm",
                        fill=0,
                    )
        clues = [f"{i} {WORDS[w]}" for i, w in enumerate(words, 1)]
        for i, t in enumerate(clues):
            label(217, 8 + 20 * i, 174, 19, t)
        prompt = "1 à 3 horizontalement, 4 verticalement. Sans accents. " + " · ".join(
            clues
        )
        solution = " · ".join(f"{i} {w}" for i, w in enumerate(words, 1))
    else:
        step = 21 if kind == "f" else 27
        # Same coordinates as the plain-text answer in the QR.
        for i in range(9 if kind == "f" else 7):
            draw.text(
                (21 + i * step + step // 2, 33),
                chr(65 + i),
                font=font("Sans", "Bold", 12),
                fill=0,
                anchor="mm",
            )
            draw.text(
                (11, 43 + i * step + step // 2),
                str(i + 1),
                font=font("Sans", "Bold", 12),
                fill=0,
                anchor="mm",
            )
        draw.line((19, 40, 210, 40), fill=0)
        draw.line((19, 40, 19, 232), fill=0)
        tiles, words, paths = search(day, 9 if kind == "f" else 7)
        selected = set(p for line in paths for p in line)
        for (x, y), letter in tiles.items():
            a, b = 21 + step * x, 43 + step * y
            marked = answer and (x, y) in selected
            if marked:
                draw.rectangle((a, b, a + step - 1, b + step - 1), fill=0)
            draw.text(
                (a + step // 2, b + step // 2),
                letter,
                font=font("Sans", "Bold", step - 4),
                anchor="mm",
                fill=255 if marked else 0,
            )
        for i, w in enumerate(sorted(words)):
            label(215 + 89 * (i % 2), 10 + 25 * (i // 2), 85, 23, w)
        if kind == "w":
            label(215, 60, 176, 24, "4 mots à trouver")
        prompt = (
            (
                "Colonnes A à I, lignes 1 à 9. "
                if kind == "f"
                else "Colonnes A à G, lignes 1 à 7. "
            )
            + "Cherche vers la droite, le bas et les deux diagonales descendantes. "
            + " · ".join(sorted(words))
        )
        solution = " · ".join(
            f"{w} : {chr(65 + line[0][0])}{line[0][1] + 1} → {chr(65 + line[-1][0])}{line[-1][1] + 1}"
            for w, line in zip(words, paths)
        )
    return im, prompt, solution
