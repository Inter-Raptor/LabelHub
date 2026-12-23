"""Reproducible, offline challenges. Printed identifiers use the v1 rules."""

import base64
import io
import random
from datetime import date
from functools import lru_cache
from hashlib import sha256
from itertools import pairwise

from PIL import Image, ImageDraw

from .render import block, font, number
from .words import cross9, crossword, puzzle, search

TITLES = {
    "q": "Question du jour",
    "s": "Sudoku 6 × 6",
    "g": "Sudoku 9 × 9",
    "m": "Labyrinthe",
    "c": "Mots croisés",
    "x": "Mots croisés 9 × 9",
    "f": "Mots mêlés 9 × 9",
    "w": "Mots mêlés",
}
OPTIONS = ("mix", "q", "s", "g", "m", "c", "w", "x", "f")
START = date(2026, 1, 1)


def resolve(day, kind):
    if kind not in OPTIONS:
        raise ValueError("Format de défi inconnu")
    return (
        ("q", "s", "w", "m", "c", "g", "x", "f")[((day - START).days) % 8]
        if kind == "mix"
        else kind
    )


def question(day):
    # Rotate through the families independently of weekdays or the mix cycle.
    idx = (day - START).days
    r = random.Random("question-v1-" + day.isoformat())
    n = r.randint(5, 14)
    b = r.randint(3, 8)
    d = r.randint(2, 7)
    a = n + b
    h = r.randint(1, 11)
    minute = r.choice([5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55])
    angle = abs(60 * h - 11 * minute) / 2
    k = r.randint(3, 7)
    side = k + 2
    p = 2**k - r.randint(2, 2 ** (k - 1) - 1)
    w = r.randint(12, 30)
    length = r.randint(40, 100)
    speed = r.randint(3, 7)
    v = 18 * speed
    z = r.randint(4, 11)
    total = n * (n + 1) // 2
    cases = [
        (
            f"Un cube de {side} petits cubes par arête est peint sur ses six faces, puis découpé. Combien de petits cubes ont exactement deux faces peintes ?",
            12 * k,
            f"Les 12 arêtes ont chacune {k} cubes hors sommets. Les sommets ont trois faces peintes.",
        ),
        (
            f"À {h} h {minute:02d}, quel est le plus petit angle en degrés entre les deux aiguilles d’une horloge ?",
            min(angle, 360 - angle),
            f"La petite aiguille avance de 0,5° par minute, la grande de 6°. Leur écart vaut {angle:g}°. On garde le plus petit des deux angles.",
        ),
        (
            f"Un train de {length} m roule à {v} km/h. Il met {w} s pour franchir entièrement un pont. Quelle est la longueur du pont en mètres ?",
            5 * speed * w - length,
            f"À {5 * speed} m/s, le train parcourt {5 * speed * w} m. Retire les {length} m du train.",
        ),
        (
            f"On numérote les pages de 1 à {100 + n * 11}. Combien de chiffres faut-il écrire au total ?",
            9 + 180 + (1 + n * 11) * 3,
            f"Il y a 9 numéros à un chiffre, 90 à deux chiffres et {1 + n * 11} à trois chiffres.",
        ),
        (
            f"Parmi {p} pièces, une seule est plus lourde. Quel est le nombre minimal de pesées pour la trouver à coup sûr avec une balance à deux plateaux ?",
            next(i for i in range(1, 10) if 3**i >= p),
            "Trois résultats sont possibles par pesée. Répartis les pièces en trois groupes aussi égaux que possible et compare les deux groupes de même taille.",
        ),
        (
            f"Dans un tournoi de {n + 1} équipes, chacune affronte toutes les autres une seule fois. Combien de matchs faut-il organiser ?",
            total,
            f"On compte {n + 1} × {n} rencontres puis on divise par deux pour ne pas compter le match retour.",
        ),
        (
            f"Deux pompes remplissent un bassin en {3 * b} et {6 * b} minutes séparément, à débit constant. Combien de minutes leur faut-il ensemble ?",
            2 * b,
            f"En {6 * b} minutes, les deux pompes rempliraient trois bassins. Un bassin prend donc {2 * b} minutes.",
        ),
        (
            f"Je pense à deux entiers positifs. Leur somme vaut {2 * n + b} et leur produit vaut {n * a}. Quel est le carré de leur différence ?",
            b * b,
            f"Utilise (x − y)² = (x + y)² − 4xy. Les nombres sont {n} et {a}.",
        ),
        (
            f"Sur une grille de {d} rangées de {b} cases, combien de rectangles peut-on tracer le long des lignes, carrés compris ?",
            d * (d + 1) * b * (b + 1) // 4,
            f"Choisis deux lignes parmi {d + 1}, puis deux colonnes parmi {b + 1}. Multiplie ces deux nombres de possibilités.",
        ),
        (
            f"Un cadenas a {b} touches. Combien de codes à {min(b, 4)} chiffres distincts sont possibles si l’ordre compte et que chaque touche représente un chiffre ?",
            b * (b - 1) * (b - 2) * max(1, b - 3),
            "Pour chaque position, enlève une possibilité déjà utilisée. Multiplie les nombres de choix restants.",
        ),
        (
            f"Je monte un escalier de {n} marches par bonds de 1 ou 2. Combien de suites de bonds différentes permettent d’arriver exactement en haut ?",
            stairs(n),
            "Chaque suite finit par un pas de 1 ou de 2. Additionne les deux résultats précédents en commençant par 1 et 2.",
        ),
        (
            f"Un produit à 100 € augmente de {z * 5} %, puis baisse de {z * 5} %. Combien de centimes a-t-il perdus par rapport au prix initial ?",
            (z * 5) ** 2,
            "Les facteurs se multiplient. (1 + t)(1 − t) = 1 − t². En centimes, la perte vaut le carré du pourcentage.",
        ),
        (
            f"Combien de diagonales possède un polygone convexe à {n + 4} sommets ?",
            (n + 4) * (n + 1) // 2,
            f"Chaque sommet peut en rejoindre {n + 1} par une diagonale. Divise par deux pour compter chaque segment une seule fois.",
        ),
    ]
    text, answer, why = cases[idx % len(cases)]
    return text, f"{answer:g}".replace(".", ","), why


def stairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def solutions(cells, n):
    """Count up to two completions by branching on the most constrained cell."""
    height = n // 3
    rows = [0] * n
    cols = [0] * n
    boxes = [0] * n
    empty = []
    for j, value in enumerate(cells):
        y, x = divmod(j, n)
        box = (y // height) * height + x // 3
        if not value:
            empty.append((y, x, box))
            continue
        bit = 1 << (value - 1)
        if bit & (rows[y] | cols[x] | boxes[box]):
            return 0
        rows[y] |= bit
        cols[x] |= bit
        boxes[box] |= bit

    def search():
        if not empty:
            return 1
        best = n + 1
        for i, (y, x, b) in enumerate(empty):
            m = ((1 << n) - 1) & ~(rows[y] | cols[x] | boxes[b])
            if not m:
                return 0
            if m.bit_count() < best:
                best, choice, mask = m.bit_count(), i, m
                if best == 1:
                    break
        y, x, b = empty.pop(choice)
        count = 0
        while mask and count < 2:
            bit = mask & -mask
            mask -= bit
            rows[y] |= bit
            cols[x] |= bit
            boxes[b] |= bit
            count += search()
            rows[y] ^= bit
            cols[x] ^= bit
            boxes[b] ^= bit
        empty.append((y, x, b))
        return min(2, count)

    return search()


@lru_cache(maxsize=60)
def sudoku(day, n):
    rng = random.Random("sudoku-v1-" + str(day) + str(n))
    height = n // 3

    def shuffle(k):
        return rng.sample(range(k), k)

    rows = [i * height + j for i in shuffle(3) for j in shuffle(height)]
    cols = [i * 3 + j for i in shuffle(height) for j in shuffle(3)]
    digits = shuffle(n)
    full = tuple(digits[(3 * y + y // height + x) % n] + 1 for y in rows for x in cols)
    game = list(full)
    for i in shuffle(n * n):
        game[i] = 0
        if solutions(game, n) != 1:
            game[i] = full[i]
        if game.count(0) >= (21 if n == 6 else 50):
            break
    return tuple(game), full


def grid(day, n, answer):
    puzzle, full = sudoku(day, n)
    step = 216 // n
    im = Image.new("L", (219, 219), 255)
    draw = ImageDraw.Draw(im)
    for i in range(n + 1):
        p = i * step + 1
        draw.line((p, 1, p, 217), 0, 3 if i % 3 == 0 else 1)
        draw.line((1, p, 217, p), 0, 3 if i % (n // 3) == 0 else 1)
    for j, v in enumerate(full if answer else puzzle):
        if not v:
            continue
        y, x = divmod(j, n)
        draw.text(
            (x * step + step // 2 + 1, y * step + step // 2),
            str(v),
            font=font("Sans", "Bold" if puzzle[j] else "Regular", step * 3 // 4),
            anchor="mm",
            fill=0,
        )
    return im


def maze(day, answer, moves=False):
    r = random.Random("maze-v1-" + str(day))
    im = Image.new("L", (219, 219), 0)
    draw = ImageDraw.Draw(im)

    def center(p):
        return tuple(10 + 18 * x for x in p)

    path = [(0, 0)]
    visited = set(path)
    while path:
        x, y = path[-1]
        if (x, y) == (11, 11):
            solution = list(path)
        opts = [
            p
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
            if min(p) >= 0 and max(p) < 12 and p not in visited
        ]
        if not opts:
            path.pop()
            continue
        p = r.choice(opts)
        draw.line((center((x, y)), center(p)), 255, 15)
        draw.rectangle((x * 18 + 3, y * 18 + 3, x * 18 + 17, y * 18 + 17), 255)
        draw.rectangle(
            (p[0] * 18 + 3, p[1] * 18 + 3, p[0] * 18 + 17, p[1] * 18 + 17), 255
        )
        visited.add(p)
        path.append(p)
    if moves:
        return "".join(
            {(1, 0): "D", (-1, 0): "G", (0, 1): "B", (0, -1): "H"}[(u - x, v - y)]
            for (x, y), (u, v) in pairwise(solution)
        )
    draw.line((0, 10, 10, 10), 255, 15)
    draw.line((208, 208, 218, 208), 255, 15)
    if answer:
        draw.line([center(p) for p in solution], 0, 3)
    return im


def wrap(text, w, h):
    for px in range(26, 13, -1):
        f = font("Sans", "Bold", px)
        lines = [""]
        for word in text.split():
            test = (lines[-1] + " " + word).strip()
            if f.getlength(test) > w:
                lines.append(word)
            else:
                lines[-1] = test
        if len(lines) * (px + 3) <= h:
            return "\n".join(lines), px
    raise ValueError("Question trop longue")


def solution_text(day, kind):
    if kind == "q":
        return "REPONSE : " + question(day)[1]
    if kind == "m":
        return "CHEMIN " + maze(day, False, True)
    if kind in ("x", "c"):
        words = cross9(day) if kind == "x" else crossword(day)[1]
        return "\n".join(f"{i} {w}" for i, w in enumerate(words, 1))
    if kind in ("w", "f"):
        _, words, paths = search(day, 9 if kind == "f" else 7)

        def point(p):
            return chr(65 + p[0]) + str(p[1] + 1)

        return "\n".join(
            f"{word} {point(line[0])}-{point(line[-1])}"
            for word, line in zip(words, paths)
        )
    n = 6 if kind == "s" else 9
    digits = "".join(map(str, sudoku(day, n)[1]))
    return "\n".join(digits[i : i + n] for i in range(0, n * n, n))


def ticket(day, kind, base, roll, answer=False, qr_mode="link", variant=0):
    """Keep the original day seed for previously printed tickets."""
    printed = day
    variant = number(variant, 0, 999999)
    kind = resolve(day, kind)
    if variant:
        day = date.fromordinal(
            1 + (day.toordinal() - 1 + 8191 * variant) % date.max.toordinal()
        )
    if qr_mode not in ("link", "text"):
        raise ValueError("Mode QR inconnu")
    mm = number(roll["width"], 50, 50)
    mh = number(roll["height"], 30, 160)
    if roll.get("shape") not in ("rect", "continuous"):
        raise ValueError(
            "Choisissez un rouleau rectangulaire 50 × 30 mm ou continu de 50 mm."
        )
    if roll.get("shape") == "continuous":
        mh = 30
    w, h = 8 * mm, 8 * mh
    img = Image.new("L", (w, h), 255)
    top = (h - 240) // 2
    link = (
        solution_text(day, kind)
        if qr_mode == "text"
        else f"{base}/labelhub?defi={printed:%Y%m%d}{kind}"
        + (str(variant) if variant else "")
    )
    qr = block({"kind": "qr", "text": link}, 156, 156)
    img.paste(qr, (237, top + 74))

    def caption(x, y, width, height, text, size=18, align="center", style="Bold"):
        img.paste(
            block(dict(text=text, size=size, align=align, style=style), width, height),
            (x, top + y),
        )

    caption(235, 12, 160, 20, printed.strftime("%d/%m/%Y"), 17)
    caption(235, 41, 160, 22, "Correction" if answer else "Voir la solution", 17)
    text = reason = value = ""
    if kind in ("c", "w", "x", "f"):
        sheet, text, value = puzzle(day, kind, answer, link, printed)
        img.paste(sheet, (0, top))
    elif kind == "q":
        prompt, value, reason = question(day)
        caption(10, 9, 214, 21, "DÉFI  /  LOGIQUE", 17, "left")
        text = prompt
        lines, size = wrap(prompt, 215, 145)
        caption(10, 34, 217, 146, lines, size, "left")
        caption(
            10,
            192,
            218,
            36,
            ("Réponse : " + value) if answer else "Réponse : ................",
            19,
            "left",
        )
    elif kind == "m":
        text = "Entre en haut à gauche et sors en bas à droite. D droite, G gauche, H haut, B bas."
        img.paste(maze(day, answer), (9, top + 10))
    else:
        n = 6 if kind == "s" else 9
        text = f"Place les chiffres de 1 à {n} une seule fois par ligne, colonne et bloc de {n // 3} × 3 cases."
        img.paste(grid(day, n, answer), (9, top + 10))
    stream = io.BytesIO()
    img.save(stream, "PNG")
    src = "data:image/png;base64," + base64.b64encode(stream.getvalue()).decode()
    spec = {
        "roll": {**roll, "height": mh, "dx": 0, "dy": 0},
        "layers": [
            {
                "kind": "image",
                "x": 0,
                "y": 0,
                "w": mm,
                "h": mh,
                "src": src,
                "threshold": 150,
            }
        ],
    }
    return dict(
        spec=spec,
        kind=kind,
        title=TITLES[kind],
        prompt=text,
        answer=value if answer else "",
        why=reason if answer else "",
        url=link,
        variant=variant,
        qr_mode=qr_mode,
        signature=sha256(
            text.encode()
            if kind == "q"
            else solution_text(day, kind).encode()
            if kind in ("c", "x")
            else img.crop(
                (21, top + 43, 210, top + 232)
                if kind in ("w", "f")
                else (9, top + 10, 228, top + 229)
            ).tobytes()
        ).hexdigest(),
    )


def due(cfg, local):
    if (
        cfg.get("mode") not in ("waiting", "draft")
        or local.weekday() not in cfg["days"]
    ):
        return False
    day = local.date().isoformat()
    at = day + "T" + cfg["time"]
    return (
        cfg.get("last") != day
        and at > cfg["created"]
        and 0 <= local.hour * 60 + local.minute - cfg["minute"] < 15
    )
