"""One local, authenticated household workspace and print spool."""

import asyncio
import base64
import csv
import io
import logging
from copy import deepcopy
from datetime import date, time, timedelta
from pathlib import Path
from time import monotonic
from urllib.parse import urlsplit

import voluptuous as vol
from homeassistant.components import (
    bluetooth,
    frontend,
    panel_custom,
    persistent_notification,
)
from homeassistant.components import websocket_api as ws
from homeassistant.components.http import StaticPathConfig
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.util import dt

from . import DOMAIN, ConfigEntryState, HomeAssistantError, NotSent, send_bytes
from .challenge import OPTIONS, due, ticket
from .model import (
    MODULES,
    ROLL,
    change,
    initial,
    label,
    now,
    replace_vars,
    stock_spec,
    uid,
)
from .protocol import encode
from .render import find_fonts, number, render
from .routes import find_path, options

_LOG = logging.getLogger(__name__)
ACTIVE = ("waiting", "sending", "review", "draft", "failed")
ACTIONS = {
    "add_product": "save",
    "consume": "take",
    "restock": "add",
    "move_product": "move",
    "remove_product": "discard",
    "print_product": "product",
    "print_location": "location",
    "print_template": "template",
    "print_stock": "inventory",
    "send_message": "message",
    "queue_label": "enqueue",
    "suggest_label": "suggest",
}


def origin(value):
    u = urlsplit(str(value))
    if (
        u.scheme not in ("http", "https")
        or not u.hostname
        or u.username
        or u.password
        or u.query
        or u.fragment
    ):
        raise ValueError("Adresse Home Assistant attendue avec http:// ou https://")
    return str(value).rstrip("/")


class Hub:
    def __init__(self, hass):
        self.hass = hass
        self.storage = Store(hass, 1, "clabel_ble.labelhub", private=True)
        self.lock = asyncio.Lock()
        self.workers = set()
        self.absent = {}
        self.started = now()

    async def load(self):
        self.fonts = await self.hass.async_add_executor_job(
            find_fonts, Path(self.hass.config.path("labelhub_fonts"))
        )
        saved = await self.storage.async_load() or {}
        self.db = {**initial(), **saved}
        if saved and "daily" not in saved and "daily" not in self.db["modules"]:
            self.db["modules"].append("daily")
        migrating = not self.db.get("spool_version")
        self.db["spool_version"] = 1
        for j in self.db["jobs"]:
            if (
                migrating
                and j["status"] == "waiting"
                and j["due"] <= now() < j["expires"]
            ):
                self.db["printers"].setdefault(j["printer"], {})["paused"] = True
            if j["status"] == "sending":
                self.db["printers"].setdefault(j["printer"], {})["paused"] = True
                j.update(
                    status="review",
                    error="Redémarrage pendant un envoi. Vérifier le papier.",
                )
        await self.storage.async_save(self.db)

    def entries(self):
        return {
            e.entry_id: e
            for e in self.hass.config_entries.async_entries(DOMAIN)
            if e.state is ConfigEntryState.LOADED and e.unique_id != "offline"
        }

    def signal(self, e):
        info = bluetooth.async_last_service_info(
            self.hass, e.unique_id, connectable=True
        )
        age = max(0, int(monotonic() - info.time)) if info else None
        route = self.db["printers"].get(e.entry_id, {}).get("route", "auto")
        rssi = info.rssi if info else None
        if route != "auto":
            path = find_path(self.hass, e.unique_id, route)
            rssi = path.advertisement.rssi if path else None
            if not path:
                age = None
            else:
                stamp = getattr(path.scanner, "discovered_device_timestamps", {}).get(
                    e.unique_id
                )
                if stamp:
                    age = max(0, int(monotonic() - stamp))
        return dict(
            title=e.title,
            busy=e.runtime_data.locked(),
            age=age,
            rssi=rssi,
            seen=age is not None and age < 60,
        )

    def view(self, user):
        db = self.db
        return {
            "fonts": getattr(self, "fonts", {}),
            **{
                k: v
                for k, v in db.items()
                if k
                not in (
                    "prefs",
                    "jobs",
                    "events",
                    "messages",
                    "recent_games",
                    "game_index",
                )
            },
            "revision": self.revision(),
            "jobs": [
                {k: v for k, v in j.items() if k not in ("payload", "png")}
                for j in db["jobs"]
            ],
            "events": [
                {k: v for k, v in e.items() if k != "before"}
                for e in db["events"][:120]
            ],
            "messages": [
                m
                for m in db["messages"]
                if not m.get("due") or m["due"] <= now() or m["author"] == user
            ],
            "prefs": db["prefs"].get(user, {}),
            "devices": {k: self.signal(e) for k, e in self.entries().items()},
            "today": dt.now().date().isoformat(),
        }

    def revision(self):
        scheduled = sum(1 for m in self.db["messages"] if 0 < m.get("due", 0) <= now())
        return f"{self.db['revision']}-{scheduled}"

    async def commit(self, db):
        db["revision"] += 1
        await self.storage.async_save(deepcopy(db))
        self.db = db

    def game_roll(self, pid):
        key = self.db["printers"].get(pid, {}).get("roll", "default")
        return self.db["rolls"].get(key, ROLL)

    async def act(self, op, d, user, author, admin, *, internal=False):
        if self.db["admins_only"] and not admin:
            raise ValueError(
                "Accès réservé aux administrateurs. Activez le partage du foyer."
            )
        if op == "routes":
            if not admin:
                raise ValueError("Administrateur requis")
            return options(self.hass)
        if op == "signals":
            return {k: self.signal(e) for k, e in self.entries().items()}
        if op == "today":
            return dt.now().date().isoformat()
        if op == "revision":
            return self.revision()
        if op == "view":
            return self.view(user)
        if op == "challenge":
            if "daily" not in self.db["modules"]:
                raise ValueError("Défis désactivés")
            answer = bool(d.get("answer"))
            return await self.hass.async_add_executor_job(
                ticket,
                date.fromisoformat(d["day"]),
                d["kind"],
                origin(self.db["base"] or d["base"])
                if d.get("qr_mode") != "text"
                else "",
                ROLL if answer else self.game_roll(d.get("printer")),
                answer,
                d.get("qr_mode", "link"),
                d.get("variant", 0),
            )
        if op == "preview":
            return (await self.hass.async_add_executor_job(render, d))["png"]
        if op == "proof":
            return next(j.get("png") for j in self.db["jobs"] if j["id"] == d["id"])
        async with self.lock:
            db = deepcopy(self.db)
            key = d.get("id", "")
            if key and (
                not isinstance(key, str)
                or not key.isascii()
                or not key.replace("_", "").replace("-", "").isalnum()
                or key in ("__proto__", "constructor", "prototype")
            ):
                raise ValueError("Identifiant invalide")
            today = dt.now().date().isoformat()
            result = {}
            mods = db["modules"]

            def require(mod):
                if mod not in mods:
                    raise ValueError("Module désactivé dans les réglages du foyer")

            def base():
                return origin(db["base"] or d.get("base", ""))

            async def submit(spec, title, mode="waiting", module="print"):
                require(module)
                entries = self.entries()
                pid = d.get("printer") or (
                    next(iter(entries)) if len(entries) == 1 else ""
                )
                if pid not in entries:
                    raise ValueError(
                        "Choisissez une imprimante connectée à Home Assistant"
                    )
                copies = number(d.get("copies", 1), 1, 20)
                if sum(j["status"] in ACTIVE for j in db["jobs"]) + copies > 80:
                    raise ValueError("File pleine. Annulez les demandes inutiles.")
                cfg = db["printers"].get(pid, {})
                if spec.get("native"):
                    data = {
                        "payload": base64.b64encode(encode(spec["text"])).decode(),
                        "png": "",
                    }
                else:
                    roll = spec.get("roll") or db["rolls"].get(
                        cfg.get("roll", "default"), ROLL
                    )
                    data = await self.hass.async_add_executor_job(
                        render, {**spec, "roll": roll}
                    )
                due = max(now(), int(d.get("due", 0)))
                for _ in range(copies):
                    db["jobs"].append(
                        dict(
                            id=uid(),
                            printer=pid,
                            title=str(title)[:80],
                            at=now(),
                            due=due,
                            expires=due + number(d.get("ttl", 1440), 1, 43200) * 60,
                            status=mode,
                            author=user,
                            module=module,
                            prefer_override=d.get("prefer_ble"),
                            **data,
                        )
                    )
                result["queued"] = result.get("queued", 0) + copies

            def cancel_daily():
                for j in db["jobs"]:
                    if j.get("automatic") and j["status"] in ("draft", "waiting"):
                        j["status"] = "cancelled"

            if op == "fresh_game":
                require("daily")
                d = {**d, "copies": 1, "due": 0}
                qr_mode = d.get("qr_mode", "text")
                args = (
                    ticket,
                    date.fromisoformat(d["day"]),
                    d["kind"],
                    base() if qr_mode == "link" else "",
                    self.game_roll(d["printer"]),
                    False,
                    qr_mode,
                )
                default = await self.hass.async_add_executor_job(*args)
                recent = db.setdefault("recent_games", {}).setdefault(
                    default["kind"], []
                )
                index = db.get("game_index", 0)
                for _ in range(32):
                    index = index % 999999 + 1
                    t = await self.hass.async_add_executor_job(*args, index)
                    if (
                        t["signature"] != default["signature"]
                        and t["signature"] not in recent
                    ):
                        break
                else:
                    raise ValueError("Aucune grille inédite trouvée. Changez de jeu.")
                await submit(
                    t["spec"], t["title"] + " · n° " + str(index), "waiting", "daily"
                )
                recent.append(t["signature"])
                del recent[: -(16 if t["kind"] == "q" else 128)]
                result["variant"] = db["game_index"] = index
            elif op == "daily_settings":
                require("daily")
                if not admin:
                    raise ValueError("Administrateur requis")
                mode = d["mode"]
                if mode not in ("off", "draft", "waiting"):
                    raise ValueError("Mode inconnu")
                if mode == "off":
                    db["daily"]["mode"] = "off"
                else:
                    if mode == "draft":
                        require("queue")
                    at = time.fromisoformat(d["time"])
                    days = sorted(set(number(x, 0, 6) for x in d["days"]))
                    if (
                        not days
                        or d["kind"] not in OPTIONS
                        or d["printer"] not in self.entries()
                    ):
                        raise ValueError(
                            "Choisissez au moins un jour, un jeu et une imprimante"
                        )
                    local = dt.now()
                    await self.hass.async_add_executor_job(
                        ticket,
                        local.date(),
                        d["kind"],
                        base() if d.get("qr_mode") != "text" else "",
                        self.game_roll(d["printer"]),
                        False,
                        d.get("qr_mode", "link"),
                    )
                    db["daily"] = dict(
                        mode=mode,
                        days=days,
                        kind=d["kind"],
                        printer=d["printer"],
                        base=base() if d.get("qr_mode") != "text" else "",
                        qr_mode=d.get("qr_mode", "link"),
                        time=at.strftime("%H:%M"),
                        minute=at.hour * 60 + at.minute,
                        created=local.strftime("%Y-%m-%dT%H:%M"),
                        last=db["daily"].get("last"),
                    )
                cancel_daily()
            elif op == "_auto":
                if not internal:
                    raise ValueError("Interne")
                cfg = db["daily"]
                local = dt.now()
                if "daily" not in mods or not due(cfg, local):
                    return {}
                d = {
                    "printer": cfg["printer"],
                    "ttl": max(1, 1440 - local.hour * 60 - local.minute),
                }
                cancel_daily()
                cfg["last"] = local.date().isoformat()
                try:
                    t = await self.hass.async_add_executor_job(
                        ticket,
                        local.date(),
                        cfg["kind"],
                        origin(db["base"] or cfg["base"])
                        if cfg.get("qr_mode") != "text"
                        else "",
                        self.game_roll(d["printer"]),
                        False,
                        cfg.get("qr_mode", "link"),
                    )
                    await submit(
                        t["spec"],
                        t["title"] + " · " + local.strftime("%d/%m"),
                        cfg["mode"],
                        "daily",
                    )
                    db["jobs"][-1]["automatic"] = True
                except Exception as exc:
                    persistent_notification.async_create(
                        self.hass,
                        "Défi ignoré. " + str(exc),
                        "LabelHub",
                        "clabel_daily",
                    )
            elif op == "prefs":
                for k in ("order", "hidden", "favorites", "sections"):
                    if not isinstance(d.get(k, []), list) or not all(
                        isinstance(m, str) for m in d.get(k, [])
                    ):
                        raise ValueError("Menu invalide")
                for board in d.get("boards", []):
                    if (
                        not board["id"].startswith("b")
                        or not board["id"][1:].isdigit()
                        or not all(m in MODULES for m in board["modules"])
                    ):
                        raise ValueError("Page invalide")
                db["prefs"][user] = {
                    k: v
                    for k, v in d.items()
                    if k
                    in (
                        "order",
                        "start",
                        "favorites",
                        "hidden",
                        "compact",
                        "sections",
                        "printer",
                        "defaultPlace",
                        "filters",
                        "boards",
                        "welcome",
                        "columns",
                        "presets",
                    )
                }
            elif op == "settings":
                if not admin:
                    raise ValueError("Administrateur requis")
                db.update(
                    modules=[m for m in MODULES if m in d["modules"]],
                    admins_only=bool(d["admins_only"]),
                    base=origin(d["base"]) if d.get("base") else "",
                    alerts=bool(d.get("alerts")),
                    low=bool(d.get("low")),
                    period=number(d.get("period", 10), 1, 1440),
                )
                if "daily" not in db["modules"] or (
                    "queue" not in db["modules"] and db["daily"].get("mode") == "draft"
                ):
                    db["daily"]["mode"] = "off"
                    cancel_daily()
            elif op == "single":
                pid = d["printer"]
                if not admin or pid not in self.entries():
                    raise ValueError("Imprimante ou droit manquant")
                if not db["printers"].get(pid, {}).get("paused") or pid in self.workers:
                    raise ValueError("Suspendez la file et attendez la fin de l’envoi")
                if not any(
                    j["id"] == key
                    and j["printer"] == pid
                    and j["status"] in ("waiting", "failed")
                    and j["module"] in mods
                    and j["due"] <= now() < j["expires"]
                    for j in db["jobs"]
                ):
                    raise ValueError("Demande non disponible. Actualisez la file.")
                self.workers.add(pid)
                self.hass.async_create_task(
                    self.run(pid, self.entries()[pid], single=key)
                )
                return {}
            elif op == "spool":
                if not admin or key not in self.entries():
                    raise ValueError("Imprimante ou droit manquant")
                cfg = db["printers"].setdefault(key, {})
                action = d["action"]
                if action in ("resume", "now") and key in self.workers:
                    raise ValueError("Transmission en cours")
                if action == "pause":
                    cfg["paused"] = True
                elif action in ("resume", "now"):
                    if action == "now" and cfg.get("paused"):
                        raise ValueError("File suspendue")
                    cfg.update(paused=False, retry_at=0, failures=0)
                else:
                    raise ValueError("Commande inconnue")
            elif op == "device_settings":
                if not admin or key not in self.entries():
                    raise ValueError("Imprimante ou droit manquant")
                cfg = db["printers"].setdefault(key, {})
                old = cfg.get("route", "auto")
                route = d.get("route", old)
                if route != old:
                    if route not in options(self.hass):
                        raise ValueError("Connexion indisponible")
                    if any(
                        j["printer"] == key and j["status"] == "sending"
                        for j in db["jobs"]
                    ):
                        raise ValueError("Attendez la fin de l’envoi")
                    cfg.update(
                        paused=True,
                        route=route,
                        routeName=options(self.hass)[route].removeprefix("Proxy · "),
                        retry_at=0,
                        failures=0,
                    )
                cfg.update(
                    warned=False,
                    prefer=bool(d.get("prefer")),
                    auto=bool(d.get("auto")),
                    roll=d["roll"],
                    remaining=number(d["remaining"], 0, 100000),
                    total=number(d["total"], 0, 100000),
                )
            elif op == "place":
                require("stock")
                k = key or uid()
                db["places"][k] = label(d["name"])
                result["id"] = k
            elif op == "roll":
                if not admin:
                    raise ValueError("Administrateur requis")
                k = key or uid()
                await self.hass.async_add_executor_job(
                    render, {"roll": d, "text": "OK"}
                )
                for prop, default in (
                    ("width", 50),
                    ("height", 30),
                    ("margin", 1),
                    ("gap", 2),
                    ("dx", 0),
                    ("dy", 0),
                ):
                    d[prop] = int(d.get(prop, default))
                d["name"] = label(d["name"])
                db["rolls"][k] = d
                result["id"] = k
            elif op == "save_template":
                require("studio")
                k = key or uid()
                if not d.get("roll"):
                    raise ValueError("Rouleau manquant")
                if not d.get("layers"):
                    raise ValueError("Ajoutez au moins un élément")
                if len(str(d)) > 750000:
                    raise ValueError("Modèle trop lourd")
                await self.hass.async_add_executor_job(render, d)
                for layer in d["layers"]:
                    for prop in ("x", "y", "w", "h"):
                        layer[prop] = float(layer[prop])
                db["templates"][k] = {**d, "id": k, "name": label(d["name"])}
                result["id"] = k
            elif op == "delete":
                table = d["table"]
                if table not in ("places", "rolls", "templates", "messages"):
                    raise ValueError("Table invalide")
                if table == "places" and any(
                    v["place"] == key for v in db["items"].values()
                ):
                    raise ValueError("Emplacement utilisé, y compris dans les archives")
                if table == "rolls" and (
                    not admin
                    or key == "default"
                    or any(c.get("roll") == key for c in db["printers"].values())
                ):
                    raise ValueError("Profil protégé ou utilisé")
                if table == "messages":
                    db[table] = [
                        m
                        for m in db[table]
                        if m["id"] != key or (m["author"] != user and not admin)
                    ]
                else:
                    db[table].pop(key, None)
            elif op in ("save", "take", "add", "consume", "discard", "move", "undo"):
                require("stock")
                ids = []
                if d.get("freeze") == "today":
                    d["freeze"] = today
                if "quantity" in d:
                    d["qty"] = d["quantity"]
                if "freeze_date" in d:
                    d["freeze"] = (
                        today if d["freeze_date"] == "today" else d["freeze_date"]
                    )
                if d.get("location") and not d.get("place"):
                    d["place"] = next(
                        (k for k, v in db["places"].items() if v == d["location"]),
                        d["location"],
                    )
                for _ in range(
                    number(d.get("portions_count", 1), 1, 20)
                    if not key and op == "save"
                    else 1
                ):
                    row = change(db, op, d, author, today)
                    ids.append(row["id"])
                    if d.get("print_label"):
                        await submit(
                            stock_spec(db, row["id"], base()),
                            row["name"],
                            module="stock",
                        )
                result.update(id=ids[0], ids=ids)
            elif op == "maintenance":
                require("devices")
                db.setdefault("maintenance", {}).setdefault(key, []).insert(
                    0, dict(at=now(), text=label(d["text"]), next=d.get("next", ""))
                )
                del db["maintenance"][key][100:]
            elif op == "batch":
                if (
                    d.get("module") not in ("stock", "shopping")
                    or not 1 <= len(d["specs"]) <= 50
                ):
                    raise ValueError("Lot de 1 à 50 tickets attendu")
                for spec in d["specs"]:
                    await submit(spec, d["title"], module=d["module"])
            elif op == "import":
                require("stock")
                if len(d["csv"]) > 500000:
                    raise ValueError("CSV trop grand")
                rows = list(
                    csv.DictReader(
                        io.StringIO(d["csv"].lstrip("\ufeff")), delimiter=";"
                    )
                )
                if not 1 <= len(rows) <= 500:
                    raise ValueError("1 à 500 lignes attendues")
                for r in rows:
                    r.pop("id", None)
                    if r.get("place") not in db["places"]:
                        r["place"] = next(
                            (i for i, n in db["places"].items() if n == r.get("place")),
                            None,
                        )
                    change(db, "save", r, author, today)
            elif op == "product":
                await submit(
                    stock_spec(db, key, base()),
                    db["items"][key]["name"],
                    module="stock",
                )
            elif op == "location":
                await submit(
                    dict(text=db["places"][key], qr=base() + "/labelhub?place=" + key),
                    db["places"][key],
                    module="stock",
                )
            elif op == "inventory":
                rows = [
                    f"{v['qty']:g} {v['unit']} {v['name']}"
                    for v in db["items"].values()
                    if v["qty"] and (not key or v["place"] == key)
                ]
                if not rows:
                    raise ValueError("Stock vide")
                for i in range(0, len(rows), 7):
                    await submit(
                        dict(text="\n".join(rows[i : i + 7])),
                        "Inventaire",
                        module="stock",
                    )
            elif op == "message":
                require("messages")
                text = str(d.get("text", "")).strip()
                if not text or len(text) > 800:
                    raise ValueError("Message de 1 à 800 caractères")
                msg = dict(
                    id=uid(),
                    author=user,
                    sender=author,
                    to=str(d.get("to", "Foyer"))[:70],
                    text=text,
                    at=now(),
                    due=int(d.get("due", 0)),
                    read=[],
                    drawing=d.get("drawing", ""),
                )
                if len(msg["drawing"]) > 300000:
                    raise ValueError("Dessin trop lourd")
                db["messages"].insert(0, msg)
                del db["messages"][100:]
                if d.get("print_label"):
                    await submit(
                        d.get("spec") or {"text": text + "\n— " + author},
                        "Message · " + author,
                        module="messages",
                    )
                result["id"] = msg["id"]
            elif op == "read":
                m = next(m for m in db["messages"] if m["id"] == key)
                if author not in m["read"]:
                    m["read"].append(author)
            elif op == "template":
                require("studio")
                t = db["templates"].get(key) or next(
                    (
                        v
                        for v in db["templates"].values()
                        if v["name"] == d.get("template")
                    ),
                    None,
                )
                if not t:
                    raise ValueError("Modèle introuvable")
                await submit(
                    replace_vars(
                        t,
                        {
                            "date": today,
                            "heure": dt.now().strftime("%H:%M"),
                            **d.get("variables", {}),
                        },
                    ),
                    t["name"],
                    module="studio",
                )
            elif op in ("enqueue", "suggest"):
                await submit(
                    d.get("spec") or d,
                    d.get("title", "Étiquette"),
                    "draft" if op == "suggest" else "waiting",
                    d.get("module", "print"),
                )
            elif op == "job":
                job = next(j for j in db["jobs"] if j["id"] == key)
                if job["status"] == "sending":
                    raise ValueError("Transfert en cours")
                action = d["action"]
                if action == "delete":
                    db["jobs"].remove(job)
                elif action == "cancel":
                    job["status"] = "cancelled"
                elif action in ("retry", "copy"):
                    if action == "retry" and job["status"] not in (
                        "review",
                        "failed",
                        "draft",
                    ):
                        raise ValueError("État modifié. Actualisez la file.")
                    require(job["module"])
                    if action == "copy":
                        if len(db["jobs"]) >= 200:
                            raise ValueError("File pleine")
                        job = {**job, "id": uid(), "at": now()}
                        db["jobs"].append(job)
                    job.update(
                        status="waiting", due=now(), expires=now() + 86400, error=""
                    )
                else:
                    raise ValueError("Commande invalide")
            else:
                raise ValueError("Action inconnue")
            if len(db["jobs"]) > 170:
                db["jobs"] = [
                    j
                    for j in db["jobs"]
                    if j["status"] in ACTIVE or j in db["jobs"][-60:]
                ]
            await self.commit(db)
        self.kick()
        if op in (
            "message",
            "read",
            "maintenance",
            "save",
            "take",
            "add",
            "consume",
            "discard",
            "move",
            "undo",
        ):
            self.hass.bus.async_fire(
                "labelhub_change", {"action": op, "id": result.get("id", key)}
            )
        return result

    def kick(self):
        for pid, entry in self.entries().items():
            cfg = self.db["printers"].get(pid, {})
            if (
                pid in self.workers
                or cfg.get("paused")
                or cfg.get("retry_at", 0) > now()
            ):
                continue
            if any(
                j["printer"] == pid
                and j["status"] == "waiting"
                and j["due"] <= now()
                and j["module"] in self.db["modules"]
                for j in self.db["jobs"]
            ):
                self.workers.add(pid)
                self.hass.async_create_task(self.run(pid, entry))

    async def run(self, pid, entry, single=None):
        try:
            while pid in self.entries():
                async with self.lock:
                    db = deepcopy(self.db)
                    cfg = db["printers"].setdefault(pid, {})
                    if not single and (
                        cfg.get("paused") or cfg.get("retry_at", 0) > now()
                    ):
                        return
                    job = next(
                        (
                            j
                            for j in db["jobs"]
                            if j["printer"] == pid
                            and (single is None or single == j["id"])
                            and (
                                j["status"] == "waiting"
                                or (single and j["status"] == "failed")
                            )
                            and j["due"] <= now()
                            and j["module"] in db["modules"]
                        ),
                        None,
                    )
                    if not job:
                        return
                    if job["expires"] <= now():
                        job["status"] = "expired"
                        await self.commit(db)
                        continue
                    if entry and entry.runtime_data.locked():
                        return
                    if (
                        not single
                        and cfg.get("auto")
                        and self.signal(entry).get("seen") is False
                    ):
                        if not cfg.get("offline"):
                            cfg["offline"] = True
                            await self.commit(db)
                        return
                    cfg["offline"] = False
                    job["status"] = "sending"
                    await self.commit(db)
                error = ""
                try:
                    await send_bytes(
                        self.hass,
                        entry,
                        base64.b64decode(job["payload"]),
                        job.get("prefer_override"),
                    )
                    status = "sent"
                except NotSent as e:
                    error = str(e)
                    status = (
                        "waiting"
                        if self.db["printers"].get(pid, {}).get("auto")
                        else "failed"
                    )
                except Exception as e:
                    status = "review"
                    error = str(e) or type(e).__name__
                async with self.lock:
                    db = deepcopy(self.db)
                    j = next(j for j in db["jobs"] if j["id"] == job["id"])
                    j.update(status=status, error=error)
                    c = db["printers"].setdefault(pid, {})
                    if status in ("waiting", "failed"):
                        # All jobs share this radio. Back off once for the printer,
                        # never try the next 20 jobs against an unavailable device.
                        c["failures"] = min(4, c.get("failures", 0) + 1)
                        c["retry_at"] = now() + (30, 60, 120, 240)[c["failures"] - 1]
                    if status == "review":
                        c["paused"] = True
                    if status == "sent":
                        c.update(retry_at=0, failures=0, offline=False)
                        c.update(
                            last=now(),
                            count=c.get("count", 0) + 1,
                            remaining=max(0, c.get("remaining", 0) - 1),
                        )
                    done = [j for j in db["jobs"] if j["status"] not in ACTIVE]
                    db["jobs"] = [
                        j
                        for j in db["jobs"]
                        if j["status"] in ACTIVE or j in done[-60:]
                    ]
                    await self.commit(db)
                self.hass.bus.async_fire(
                    "clabel_ble_job",
                    {"id": job["id"], "printer": pid, "status": status},
                )
                if error:
                    if db["alerts"]:
                        persistent_notification.async_create(
                            self.hass,
                            error,
                            "LabelHub · " + entry.title,
                            "clabel_" + pid,
                        )
                    return
                if db["alerts"]:
                    persistent_notification.async_dismiss(self.hass, "clabel_" + pid)
                if single:
                    return
                await asyncio.sleep(2)
        finally:
            self.workers.discard(pid)

    async def tick(self, _):
        if due(self.db["daily"], dt.now()):
            await self.act("_auto", {}, "ha", "LabelHub", True, internal=True)
        async with self.lock:
            db = None
            for index, j in enumerate(self.db["jobs"]):
                if j["status"] == "waiting" and j["expires"] <= now():
                    if db is None:
                        db = deepcopy(self.db)
                    db["jobs"][index]["status"] = "expired"
            for pid, e in self.entries().items():
                c = self.db["printers"].get(pid, {})
                if c.get("failures") or c.get("offline"):
                    offline = self.signal(e).get("seen") is False
                    if offline != bool(c.get("offline")):
                        if db is None:
                            db = deepcopy(self.db)
                        updated = db["printers"][pid]
                        updated["offline"] = offline
                        if not offline:
                            updated.update(retry_at=0, failures=0)
            if db is not None:
                await self.commit(db)
        self.kick()
        for pid, e in self.entries().items():
            info = self.signal(e)
            if info["seen"]:
                if self.absent.pop(pid, False):
                    persistent_notification.async_dismiss(
                        self.hass, "clabel_off_" + pid
                    )
            elif (
                self.db["alerts"]
                and now() - self.started > self.db["period"] * 60
                and (info["age"] is None or info["age"] >= self.db["period"] * 60)
                and not self.absent.get(pid)
            ):
                persistent_notification.async_create(
                    self.hass,
                    "Aucune annonce Bluetooth récente. Vérifiez la veille et la portée.",
                    e.title,
                    "clabel_off_" + pid,
                )
                self.absent[pid] = True
            c = self.db["printers"].get(pid, {})
            if (
                self.db["alerts"]
                and c.get("total")
                and c.get("remaining", 0) <= c["total"] * 0.1
                and not c.get("warned")
            ):
                persistent_notification.async_create(
                    self.hass,
                    "Moins de 10 % du rouleau estimé.",
                    e.title,
                    "clabel_roll_" + pid,
                )
                c["warned"] = True
        for m in self.db["messages"]:
            if m.get("due") and 0 <= now() - m["due"] < 30:
                self.hass.bus.async_fire("labelhub_message_due", {"id": m["id"]})
        if self.db["low"] and "stock" in self.db["modules"]:
            limit = (dt.now().date() + timedelta(days=3)).isoformat()
            names = [
                v["name"]
                for v in self.db["items"].values()
                if (v["threshold"] and v["qty"] <= v["threshold"])
                or (
                    v["qty"]
                    and any(v.get(k) and v[k] <= limit for k in ("target", "dlc"))
                )
            ]
            for device, records in self.db.get("maintenance", {}).items():
                if records and records[0]["next"] and records[0]["next"] <= limit:
                    names.append("Entretien · " + records[0]["text"])
            if names != getattr(self, "last_low", []):
                self.last_low = names
                if names:
                    persistent_notification.async_create(
                        self.hass,
                        "Stock bas ou échéance dans 3 jours ou moins · "
                        + ", ".join(names[:30]),
                        "LabelHub",
                        "clabel_stock",
                    )
                else:
                    persistent_notification.async_dismiss(self.hass, "clabel_stock")


@ws.websocket_command(
    {
        "type": "clabel_ble/hub",
        vol.Required("op"): str,
        vol.Optional("data", default=dict): dict,
    }
)
@ws.async_response
async def command(hass, connection, msg):
    u = connection.user
    try:
        result = await hass.data[DOMAIN].act(
            msg["op"], msg["data"], u.id, u.name or "Utilisateur", u.is_admin
        )
        connection.send_result(msg["id"], result)
    except Exception as e:
        connection.send_error(msg["id"], "labelhub_error", str(e) or type(e).__name__)


async def install(hass):
    hub = Hub(hass)
    await hub.load()
    url = "/clabel_ble_assets/labelhub.js?v=070"
    await hass.http.async_register_static_paths(
        [
            StaticPathConfig(
                "/clabel_ble_assets", str(Path(__file__).parent / "www"), False
            )
        ]
    )
    frontend.add_extra_js_url(hass, url)
    await panel_custom.async_register_panel(
        hass,
        "labelhub",
        "labelhub-panel",
        sidebar_title="LabelHub",
        sidebar_icon="mdi:label-multiple",
        module_url=url,
    )
    hass.data[DOMAIN] = hub
    ws.async_register_command(hass, command)

    async def handle(call):
        user = (
            await hass.auth.async_get_user(call.context.user_id)
            if call.context.user_id
            else None
        )
        try:
            result = await hub.act(
                ACTIONS[call.service],
                dict(call.data),
                user.id if user else "ha",
                (user.name if user else "Home Assistant"),
                user.is_admin if user else not call.context.user_id,
            )
            hass.bus.async_fire(
                "clabel_ble_updated", {"action": call.service, **result}
            )
        except Exception as e:
            raise HomeAssistantError(str(e) or type(e).__name__) from e

    for name in ACTIONS:
        hass.services.async_register(DOMAIN, name, handle)
    async_track_time_interval(hass, hub.tick, timedelta(seconds=30))
