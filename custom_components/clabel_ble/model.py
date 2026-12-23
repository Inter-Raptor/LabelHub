"""Household data. Only plain JSON is persisted."""

import re
import math
import uuid
import time
from datetime import date

MODULES = [
    "stock",
    "messages",
    "print",
    "shopping",
    "devices",
    "studio",
    "qr",
    "queue",
    "history",
    "daily",
]
ROLL = {
    "name": "Standard",
    "width": 50,
    "height": 30,
    "gap": 2,
    "margin": 1,
    "shape": "rect",
}
LOCATIONS = [
    "Congélateur",
    "Réfrigérateur",
    "Placard",
    "Atelier",
    "Électronique",
    "Impression 3D",
]


def uid():
    return uuid.uuid4().hex[:16]


def now():
    return int(time.time())


def starter():
    cards = {}
    for key, title, line1, line2 in [
        ("repas", "Plat préparé", "{{plat}}", "{{date}} · {{portions}} portions"),
        ("composant", "Composant", "{{reference}}", "{{valeur}} · {{tiroir}}"),
        ("cable", "Repérage de câble", "{{numero}}", "{{depart}} → {{arrivee}}"),
        ("maintenance", "Entretien", "{{appareil}}", "{{date}} · {{operation}}"),
        ("cadeau", "Bon cadeau", "Pour {{nom}}", "{{cadeau}}"),
        ("note", "Petit mot", "{{message}}", "{{signature}} · {{heure}}"),
    ]:
        cards[key] = {
            "name": title,
            "id": key,
            "roll": ROLL.copy(),
            "layers": [
                dict(
                    kind="text",
                    x=2,
                    y=3,
                    w=46,
                    h=13,
                    text=line1,
                    align="center",
                    style="Bold",
                    size=56,
                ),
                dict(kind="line", x=5, y=17, w=40, h=0.5, text=""),
                dict(
                    kind="text",
                    x=2,
                    y=19,
                    w=46,
                    h=8,
                    text=line2,
                    align="center",
                    size=34,
                ),
            ],
        }
    return cards


def initial():
    return dict(
        items={},
        places={uid(): v for v in LOCATIONS},
        events=[],
        jobs=[],
        messages=[],
        templates=starter(),
        prefs={},
        rolls={"default": ROLL},
        printers={},
        admins_only=True,
        modules=MODULES.copy(),
        daily={},
        base="",
        revision=0,
        period=10,
        alerts=False,
        low=False,
    )


def qty(value):
    n = round(float(value), 4)
    if not math.isfinite(n) or not 0 <= n <= 100000000:
        raise ValueError("Quantité incorrecte")
    return n


def label(s):
    v = str(s).strip()
    if not v or len(v) > 120:
        raise ValueError("Nom obligatoire (120 caractères maximum)")
    return v


def change(db, op, d, user, today):
    key = d.get("id", "")
    old = db["items"].get(key)
    if key and old is None:
        raise ValueError("Article inconnu")
    if old and d.get("version", old["version"]) != old["version"]:
        raise ValueError("Fiche modifiée sur un autre écran. Actualisez.")
    item = dict(
        old
        or {
            "qty": 1,
            "threshold": 0,
            "created": today,
            "category": "Autre",
            "unit": "pièce",
            "version": 0,
        }
    )
    if op == "save":
        for k in (
            "name",
            "unit",
            "category",
            "place",
            "freeze",
            "dlc",
            "target",
            "opened",
            "weight",
            "notes",
            "barcode",
            "model",
            "brand",
            "price",
            "details",
            "photo",
            "portions",
            "purchase",
            "link",
            "ddm",
        ):
            if k in d:
                s = str(d[k]).strip()
                if len(s) > (160000 if k == "photo" else 1400):
                    raise ValueError("Champ trop long")
                if k in ("freeze", "dlc", "target", "opened", "purchase", "ddm") and s:
                    date.fromisoformat(s)
                item[k] = s
        item["name"] = label(item.get("name", ""))
        for k in ("qty", "threshold"):
            item[k] = qty(d.get(k, item[k]))
        if not old and not item["qty"]:
            raise ValueError("Quantité initiale nulle")
    elif not old:
        raise ValueError("Sélectionnez un article")
    elif op in ("take", "add"):
        n = qty(d.get("amount", 1))
        if not n:
            raise ValueError("Quantité nulle")
        item["qty"] = qty(item["qty"] + (n if op == "add" else -n))
    elif op in ("discard", "consume"):
        item["qty"] = 0
    elif op == "move":
        item["place"] = d["place"]
    elif op == "undo":
        ev = next((e for e in db["events"] if e["id"] == key), None)
        if not ev or not ev["before"]:
            raise ValueError("Pas de modification à annuler")
        item = {**ev["before"], "photo": old.get("photo", "")}
    else:
        raise ValueError("Opération inconnue")
    if item.get("place") not in db["places"]:
        raise ValueError("Choisissez un emplacement")
    key = key or uid()
    item.update(id=key, version=(old or {}).get("version", 0) + 1)
    db["items"][key] = item
    db["events"].insert(
        0,
        dict(
            id=key,
            at=now(),
            op=op,
            user=user,
            name=item["name"],
            qty=item["qty"],
            before={k: v for k, v in (old or {}).items() if k != "photo"},
        ),
    )
    del db["events"][500:]
    return item


def stock_spec(db, key, base):
    item = db["items"][key]
    lines = [item["name"]]
    if item.get("weight"):
        lines.append(item["weight"])
    for k, t in (("freeze", "Cong."), ("dlc", "DLC"), ("target", "Cible")):
        if item.get(k):
            lines.append(t + " " + date.fromisoformat(item[k]).strftime("%d/%m/%y"))
    lines.append(db["places"][item["place"]])
    return {
        "text": "\n".join(lines),
        "qr": base.rstrip("/") + "/labelhub?item=" + key,
        "style": "Bold",
    }


def replace_vars(template, variables):
    def sub(v):
        return re.sub(
            r"\{\{\s*([\w.]+)\s*\}\}", lambda m: str(variables.get(m[1], m[0])), v
        )

    return {
        **template,
        "layers": [{**x, "text": sub(x.get("text", ""))} for x in template["layers"]],
    }
