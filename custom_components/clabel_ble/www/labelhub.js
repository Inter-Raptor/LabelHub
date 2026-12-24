(() => {
  if (customElements.get("labelhub-panel")) return;
  const pages = {
    home: ["Accueil", "home-outline"],
    stock: ["Stocks", "package-variant-closed"],
    messages: ["Messages", "message-text-outline"],
    print: ["Étiquette", "printer-outline"],
    shopping: ["Courses", "basket-outline"],
    devices: ["Appareils", "devices"],
    studio: ["Studio", "vector-square"],
    qr: ["Codes", "qrcode"],
    queue: ["File", "tray-full"],
    daily: ["Défi du jour", "puzzle-outline"],
    history: ["Historique", "history"],
    settings: ["Réglages", "tune-variant"],
  };
  const blocks = {
    alerts: "Accueil · stock à surveiller",
    latest: "Accueil · dernier message",
    pending: "Accueil · imprimante et file",
    saved: "Accueil · modèles",
    itemHistory: "Fiches · historique",
    stockTools: "Stock · imports et exports",
    prices: "Stock · valeur estimée",
    drawing: "Messages · dessin et photo",
    schedule: "Messages · envoi programmé",
    inbox: "Messages · boîte de réception",
    machine: "File · état des imprimantes",
    effects: "Étiquette · police et effets",
    photo: "Étiquette · images",
    maintenance: "Appareils · entretien",
  };
  const states = {
    waiting: "En attente",
    sent: "Envoyé",
    review: "À vérifier",
    failed: "Échec avant envoi",
    cancelled: "Annulé",
    expired: "Expiré",
    sending: "Envoi en cours",
    draft: "Suggestion",
  };
  const moves = {
    take: "Retrait",
    consume: "Consommé",
    add: "Réassort",
    discard: "Jeté",
    move: "Déplacé",
    save: "Enregistré",
    undo: "Annulé",
  };
  const esc = (s) =>
    String(s ?? "").replace(
      /[&<>"']/g,
      (x) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[x],
    );
  const icon = (i) => (i ? `<ha-icon icon="mdi:${i}"></ha-icon>` : ""),
    btn = (a, t, i = "", cl = "") =>
      `<button type="button" class="${cl}" data-a="${esc(a)}">${icon(i)}${esc(t)}</button>`;
  const ok = (a, t, i) => btn(a, t, i, "primary"),
    card = (t, s) =>
      `<section class="card">${t ? `<h2>${esc(t)}</h2>` : ""}${s}</section>`;
  const field = (key, t, val = "", type = "text", more = "") =>
    `<label>${esc(t)}<input name="${key}" type="${type}" value="${esc(val)}" ${more}></label>`;
  const check = (key, t, yes) =>
    `<label class="check"><input type="checkbox" name="${key}" ${yes ? "checked" : ""}>${esc(t)}</label>`;
  const area = (key, t, v = "") =>
    `<label>${esc(t)}<textarea name="${key}">${esc(v)}</textarea></label>`;
  const sel = (key, t, o, v) =>
    `<label>${esc(t)}<select name="${key}">${Object.entries(o)
      .map(
        ([k, n]) =>
          `<option value="${esc(k)}" ${k === String(v) ? "selected" : ""}>${esc(n)}</option>`,
      )
      .join("")}</select></label>`;
  const opt = (arr) => Object.fromEntries(arr.map((x) => [x, x])),
    map = (o, fn) =>
      Object.entries(o)
        .map(([k, v]) => fn(k, v))
        .join("");
  const date = (t) =>
      new Date(t * 1000).toLocaleString("fr-FR", {
        dateStyle: "short",
        timeStyle: "short",
      }),
    nice = (s) => (s ? s.split("-").reverse().join("/") : ""),
    empty = (t) => `<div class="empty">${esc(t)}</div>`;
  const now = () => Math.floor(Date.now() / 1000),
    names = (o) =>
      Object.fromEntries(
        Object.entries(o).map(([k, v]) => [k, v.name || v.title]),
      );
  const fonts = { Sans: "Sans", Serif: "Sérif", Mono: "Monospace" },
    styles = {
      Regular: "Normal",
      Bold: "Gras",
      Italic: "Italique",
      BoldItalic: "Gras italique",
    },
    aligns = { left: "Gauche", center: "Centre", right: "Droite" };
  const cats = {
    Congélation: ["freeze", "dlc", "target", "weight", "portions"],
    Frais: ["opened", "dlc", "target", "weight"],
    Épicerie: ["ddm", "opened", "weight"],
    "Impression 3D": ["brand", "model", "weight", "opened"],
    Électronique: ["brand", "model"],
    Électricité: ["brand", "model"],
    Entretien: ["opened", "target"],
    Prêt: ["opened", "target"],
    "Bon cadeau": ["target"],
    Câblage: ["model"],
    Autre: ["brand", "model", "target"],
  };
  const details = {
    Prêt: ["Emprunteur", "Coordonnées"],
    "Bon cadeau": ["Bénéficiaire", "Récompense"],
    Câblage: ["Départ", "Destination", "Longueur", "Section"],
    "Impression 3D": [
      "Matière",
      "Couleur",
      "Diamètre",
      "Masse initiale",
      "Buse",
      "Plateau",
    ],
    Électronique: ["Tension", "Intensité", "Valeur", "Fournisseur"],
    Électricité: ["Calibre", "Section", "Pôles", "Longueur", "Fournisseur"],
    Frais: ["Allergènes"],
    Congélation: ["Allergènes"],
    Épicerie: ["Allergènes"],
  };
  const labels = {
    freeze: "Congélation",
    dlc: "DLC d’origine",
    ddm: "DDM",
    opened: "Ouverture",
    purchase: "Achat",
    target: "Date cible",
    weight: "Poids avec unité",
    portions: "Portions",
    brand: "Marque",
    model: "Référence",
  };
  const fontControls = (v) =>
    `<div class="grid">${sel("font", "Police", fonts, v.font)}${sel("style", "Style", styles, v.style)}${sel("align", "Alignement", aligns, v.align)}${field("size", "Taille max. (points imprimante)", v.size || 50, "number", 'min="8" max="160"')}</div><div class="row">${check("underline", "Souligné", v.underline)}${check("strike", "Barré", v.strike)}${check("invert", "Inversé", v.invert)}</div>`;
  const art = `<svg aria-hidden="true" class="printer-art" viewBox="0 0 310 218" fill="none" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="frame" x2="1" y2=".38"><stop stop-color="#b6c4d6"/><stop offset=".04" stop-color="#566477"/><stop offset=".16" stop-color="#121921"/><stop offset=".29" stop-color="#738096"/><stop offset=".48" stop-color="#242b35"/><stop offset=".84" stop-color="#495366"/><stop offset=".99" stop-color="#131a26"/></linearGradient>
<linearGradient id="face" x2=".28" y2="1"><stop stop-color="#10151c"/><stop offset=".58" stop-color="#434d5d"/><stop offset=".8" stop-color="#252c38"/><stop offset="1" stop-color="#121822"/></linearGradient>
<linearGradient id="glass" x2=".83" y2="1"><stop stop-color="#101622"/><stop offset=".27" stop-color="#1b222d"/><stop offset=".49" stop-color="#424955"/><stop offset=".54" stop-color="#282f3a"/><stop offset=".94" stop-color="#05080e"/></linearGradient>
<linearGradient id="paper" x2="0" y2="1"><stop stop-color="#adb8ca"/><stop offset=".18" stop-color="#fbfdff"/><stop offset=".62" stop-color="#d8e2ef"/><stop offset="1" stop-color="#f8fbff"/></linearGradient>
<radialGradient id="led"><stop stop-color="#13caff"/><stop offset="1" stop-color="#147bff" stop-opacity="0"/></radialGradient>
<radialGradient id="base"><stop stop-color="#000" stop-opacity=".85"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
</defs>
<ellipse cx="149" cy="188" rx="136" ry="20" fill="url(#base)"/>
<g transform="rotate(-6 150 107)">
<path d="M66 57Q68 16 114 14L183 17Q220 20 224 54L237 159Q240 190 210 194L109 198Q65 197 64 163Z" fill="url(#frame)" stroke="#8193ac"/>
<path d="M79 61Q80 17 123 17L186 19Q218 20 224 59L235 159Q236 189 210 191L121 191Q92 190 90 166Z" fill="url(#face)" stroke="#657283"/>
<path d="M88 60Q88 22 121 22H185Q214 23 218 55L225 112H94Z" fill="#060a11" stroke="#7d8897"/>
<path d="M92 59Q92 26 122 26H184Q210 26 214 55L219 99H97Z" fill="url(#glass)" stroke="#333b48"/>
<path d="M95 60Q94 29 123 28H183Q207 29 211 54" stroke="#adbac7" opacity=".55"/>
<rect x="96" y="98" width="130" height="13" rx="5" fill="#04070b" stroke="#101720"/>
<path d="M95 116Q106 171 130 172H201Q222 171 228 117" stroke="#627082"/>
<path d="M108 106H211L221 156L210 161H122Z" fill="#030610" opacity=".32"/>
<path d="M109 105H211Q212 130 242 145H140Q110 135 109 105Z" fill="url(#paper)"/>
<g transform="matrix(1 0 .58 1 124 114)" stroke="#142337"><path stroke-width="14" stroke-dasharray="2 2 3 1 1 2 1 2 4 2 2 2 1 1 2 3 4 1 2 2 1 2 3 3" d="M0 7H77"/><path d="M1 18H76M1 21H49"/></g>
<ellipse cx="164" cy="159" rx="28" ry="10" fill="url(#led)" opacity=".72"/>
<rect x="152" y="157" width="24" height="4" rx="2" fill="#049aff"/><rect x="154" y="158" width="20" height="1.7" rx=".8" fill="#94eeff"/>
</g></svg>
`;
  class Hub extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this.cfg = {};
      this.s = {};
      this.undo = [];
      this.redo = [];
    }
    setConfig(c) {
      this.cfg = c;
      this.emb = true;
      this.page = c.module || "home";
      if (this.db) this.paint();
    }
    static getStubConfig() {
      return { module: "home" };
    }
    get hass() {
      return this.h;
    }
    getCardSize() {
      return 5;
    }
    set hass(h) {
      this.h = h;
      if (this.isConnected && !this.ready) this.init();
    }
    connectedCallback() {
      if (this.h && !this.ready) this.init();
    }
    disconnectedCallback() {
      clearInterval(this.timer);
      clearTimeout(this.pTimer);
      this.ready = false;
    }
    $(q) {
      return this.shadowRoot.querySelector(q);
    }
    v(k) {
      const n = this.$(`[name="${k}"]`);
      return n?.type === "checkbox" ? n.checked : (n?.value ?? "");
    }
    form(q = "main") {
      return Object.fromEntries(
        [...this.$(q).querySelectorAll("[name]")].map((e) => [
          e.name,
          e.type === "checkbox" ? e.checked : e.value,
        ]),
      );
    }
    api(op, data = {}) {
      return this.h.callWS({ type: "clabel_ble/hub", op, data });
    }
    async init() {
      this.ready = true;
      this.shadowRoot.innerHTML =
        '<link rel="stylesheet" href="/clabel_ble_assets/style.css?v=070"><div class="host">Ouverture de LabelHub…</div><dialog></dialog>';
      if (!this.bound) {
        this.bound = true;
        this.shadowRoot.addEventListener("click", (e) => {
          const el = e.target.closest("[data-a]");
          if (!el || this.busy) return;
          this.command(el.dataset.a, el).catch((err) => this.error(err));
        });
        this.shadowRoot.addEventListener("change", (e) =>
          this.changed(e).catch((err) => this.error(err)),
        );
        this.shadowRoot.addEventListener("input", (e) => this.input(e));
      }
      try {
        await this.sync();
        this.page =
          this.cfg.module ||
          (this.visible.includes(this.pref.start) ||
          this.custom.some((b) => b.id === this.pref.start)
            ? this.pref.start
            : "home");
        if (this.cfg.place) this.s.place = this.cfg.place;
        if (!this.emb) {
          const p = new URLSearchParams(location.search);
          for (const k of ["item", "place", "device", "message", "defi"])
            if (p.has(k)) {
              this.openLink(k, p.get(k));
              break;
            }
        }
        this.paint();
        this.timer = setInterval(() => this.poll().catch(() => {}), 20000);
      } catch (e) {
        this.$(".host").innerHTML = card(
          "LabelHub",
          esc(e.message || e) + btn("reload", "Réessayer"),
        );
      }
    }
    async poll() {
      const page = this.page;
      if (this.busy || this.$("dialog").open || document.hidden) return;
      if (page !== "queue" && (this.$(".bar .status") || this.$(".station"))) {
        const devices = await this.api("signals");
        if (this.busy || page !== this.page) return;
        this.db.devices = devices;
        const el = this.$(".bar .status");
        if (el) el.outerHTML = this.status();
        const station = this.$(".station .grow small");
        if (station)
          station.textContent = devices[this.pid]
            ? devices[this.pid].seen
              ? "Signal Bluetooth détecté"
              : "Aucun signal récent"
            : "Sans imprimante";
      }
      if (page === "daily" && !this.s.day && this.$("#dailyPreview")) {
        const today = await this.api("today");
        if (
          this.page === page &&
          !this.s.day &&
          this.v("gameDate") === this.db.today &&
          today !== this.db.today
        ) {
          this.db.today = today;
          this.$('[name="gameDate"]').value = today;
          await this.showDaily();
        }
        return;
      }
      if (
        !["queue", "home", "history", "messages"].includes(page) &&
        !this.custom.some((b) => b.id === page)
      )
        return;
      const rev = await this.api("revision");
      if (rev === this.db.revision && page !== "queue") return;
      const fresh = await this.api("view");
      if (this.busy || page !== this.page || this.$("dialog").open) return;
      if (page === "messages") {
        this.db = fresh;
        const list = this.$("#inbox");
        if (list)
          list.innerHTML =
            fresh.messages.map((m) => this.msg(m)).join("") ||
            empty("Aucun message pour le moment.");
      } else {
        this.db = fresh;
        this.paint();
      }
    }
    async sync() {
      this.db = await this.api("view");
      this.pref = this.db.prefs;
      this.custom = this.pref.boards || [];
      Object.assign(fonts, this.db.fonts || {});
      this.order = [
        ...new Set([...(this.pref.order || []), ...this.db.modules]),
      ].filter((k) => this.db.modules.includes(k));
      this.visible = this.order.filter(
        (k) =>
          !(
            this.pref.hidden || ["devices", "studio", "qr", "history"]
          ).includes(k),
      );
      this.pid = this.db.devices[this.pid]
        ? this.pid
        : this.db.devices[this.pref.printer]
          ? this.pref.printer
          : Object.keys(this.db.devices)[0] || "";
      this.rollId = this.db.rolls[this.rollId]
        ? this.rollId
        : this.db.printers[this.pid]?.roll || "default";
      this.roll = this.db.rolls[this.rollId] || this.db.rolls.default;
    }
    get base() {
      return this.db.base || location.origin;
    }
    openLink(k, id) {
      if (k === "defi" && /^[0-9]{8}[qsgmcwxf][0-9]{0,6}$/.test(id)) {
        this.page = "daily";
        this.s = {
          day: id.slice(0, 4) + "-" + id.slice(4, 6) + "-" + id.slice(6, 8),
          kind: id[8],
          variant: Number(id.slice(9) || 0),
          qrMode: "link",
          answer: true,
        };
      }
      if (k === "item" && this.db.items[id]) {
        this.page = "detail";
        this.s = { id };
      }
      if (k === "place" && this.db.places[id]) {
        this.page = "stock";
        this.s = { place: id };
      }
      if (k === "device" && /^[a-z0-9_-]+$/i.test(id)) {
        this.page = "devices";
        this.s = { id };
      }
      if (k === "message") {
        this.page = "messages";
        this.s = { id };
      }
    }
    toast(t) {
      this.$(".toast")?.remove();
      const el = document.createElement("div");
      el.className = "toast";
      el.textContent = t;
      (this.$("dialog")?.open ? this.$("dialog") : this.shadowRoot).append(el);
      setTimeout(() => el.remove(), 5500);
    }
    error(e) {
      this.busy = false;
      this.toast(e.message || String(e));
    }
    go(page, s = {}) {
      this.$("dialog").close();
      this.page = page;
      this.s = s;
      this.drawn = null;
      this.photo = null;
      this.paint();
      this.$(".page")?.scrollTo(0, 0);
    }
    async save(op, d, page = this.page, s = this.s) {
      this.busy = true;
      try {
        const r = await this.api(op, d);
        if (op === "prefs" && d.printer) {
          this.pid = d.printer;
          this.rollId = null;
        }
        await this.sync();
        this.go(page, s);
        this.toast(
          r.queued
            ? `${r.queued} demande${r.queued > 1 ? "s" : ""} dans la file`
            : "Enregistré",
        );
        return r;
      } finally {
        this.busy = false;
      }
    }
    heading(t, extra = "") {
      return `<div class="between title"><h1>${esc(t)}</h1>${extra}</div>`;
    }
    nav(k) {
      return btn(
        "go:" + k,
        pages[k][0],
        pages[k][1],
        this.page === k ? "active" : "",
      );
    }
    status() {
      const d = this.db.devices[this.pid];
      return `<span class="pill status" role="status" title="${esc(d?.title || "Sans imprimante")} · ${d?.seen ? "Détectée" : "Aucun signal récent"}"><i class="dot ${d?.seen ? "" : "off"}"></i>${esc(d?.title || "Sans imprimante")} · ${d?.seen ? "détectée" : d ? "non détectée" : "local"}</span>`;
    }
    paint() {
      const d = this.db,
        p = this.page;
      const module =
        { detail: "stock", edit: "stock", places: "stock", inbox: "messages" }[
          p
        ] || p;
      const board = this.custom.find((b) => b.id === p);
      const permitted =
        ["home", "settings"].includes(p) || d.modules.includes(module);
      const target = this.$(".host");
      if (!target) return;
      let body = board
        ? this.boardView(board)
        : permitted &&
            Object.hasOwn(pages, module) &&
            typeof this[p] === "function"
          ? this.quick
            ? this.viewCard()
            : this[p]()
          : empty("Module désactivé dans les réglages du foyer.");
      const back = this.emb ? this.cfg.module || "home" : "home";
      target.innerHTML = `<div class="${this.emb ? "embed" : "page"} ${!this.toolbar && this.pref.compact ? "compact" : ""}">
 ${this.emb ? "" : `<div class="bar"><header><div class="row brand">${btn("menu", "", "menu", "bare")}<i>${icon("label-outline")}</i><span>Label<b>Hub</b></span></div><div class="row">${this.status()}${btn("refresh", "", "refresh", "bare")}${btn("go:settings", "", "tune-variant", "bare")}</div></header></div>`}
 <div class="shell">${this.emb ? (this.toolbar ? this.toolbar() : `<div class="between">${btn("go:" + back, this.cfg.title || "LabelHub", "label-outline", "bare")}${btn("refresh", "", "refresh", "bare")}</div>`) : `<nav aria-label="Pages de LabelHub">${this.nav("home")}${this.custom.map((b) => btn("go:" + b.id, b.name, "view-dashboard-outline", p === b.id ? "active" : "")).join("")}${this.visible.map((k) => this.nav(k)).join("")}</nav>`}
 <main>${body}</main></div></div>`;
      for (const n of this.shadowRoot.querySelectorAll("[data-block]"))
        if (!this.section(n.dataset.block)) n.hidden = true;
      if (this.$("#dailyPreview")) this.showDaily().catch((e) => this.error(e));
      if (this.$("#draw")) this.bindDraw();
      if (this.$(".stage")) this.bindStage();
      if (this.$("#studioPreview")) this.previewStage();
      if (this.$("#stockList")) this.listStock();
      if (this.$("#devList")) this.listDevices();
      if (this.$("#shoppingList")) this.loadList().catch((e) => this.error(e));
      let active = this.$("nav .active");
      if (active) active.setAttribute("aria-current", "page");
      if (active)
        active.parentNode.scrollLeft = Math.max(
          0,
          active.offsetLeft - active.parentNode.clientWidth / 2,
        );
      this.shadowRoot
        .querySelectorAll("button:not([aria-label])")
        .forEach((el) => {
          if (!el.textContent.trim())
            el.setAttribute(
              "aria-label",
              {
                menu: "Menu",
                delMsg: "Supprimer le message",
                remsg: "Imprimer le message",
                refresh: "Actualiser",
                "go:settings": "Réglages",
                up: "Monter",
                down: "Descendre",
                close: "Fermer",
              }[el.dataset.a] || el.dataset.a.split(":")[0],
            );
        });
    }
    station(n) {
      const dev = this.db.devices[this.pid],
        cfg = this.db.printers[this.pid] || {},
        roll = this.db.rolls[cfg.roll || "default"] || this.db.rolls.default;
      return `<button type="button" class="station" data-a="go:queue"><i>${icon("printer-outline")}</i><span class="grow"><b>${esc(dev?.title || "Impressions")}</b><small>${dev ? (dev.seen ? "Signal Bluetooth détecté" : "Aucun signal récent") : "Sans imprimante"}</small></span>
      ${dev ? `<span class="paperinfo"><small>Rouleau</small><b>${esc(roll.width)}${roll.shape === "continuous" ? " mm · continu" : " × " + esc(roll.height) + " mm"}</b></span>` : ""}
      <span class="jobsinfo"><small>File d’impression</small><b>${n ? n + " à suivre" : "File vide"}</b></span>${icon("chevron-right")}</button>`;
    }
    home() {
      const d = this.db,
        a = Object.values(d.items).filter((v) => v.qty > 0),
        pending = d.jobs.filter((j) =>
          ["waiting", "review", "draft", "failed", "sending"].includes(
            j.status,
          ),
        ).length;
      const fav = this.pref.favorites || [
        "stock",
        "messages",
        "print",
        "shopping",
      ];
      const hints = {
        stock: `${a.length} référence${a.length <= 1 ? "" : "s"} active${a.length <= 1 ? "" : "s"}`,
        print: "Texte, photo ou note",
        messages: `${d.messages.length} mot${d.messages.length <= 1 ? "" : "s"} du foyer`,
        shopping: "Listes Home Assistant",
        qr: "QR et Code 128",
        devices: "Fiches et entretien",
        studio: "Composer un modèle",
        queue: `${pending} à suivre`,
        history: "Mouvements et envois",
        daily: "Logique, sudoku et labyrinthe",
      };
      const tiles = this.visible
        .filter((k) => fav.includes(k))
        .map(
          (k) =>
            `<button class="tile" data-a="go:${k}"><i>${icon(pages[k][1])}</i><em>${icon("arrow-top-right")}</em><span><b>${pages[k][0]}</b><small>${hints[k]}</small></span></button>`,
        )
        .join("");
      const alerts = a.filter((v) => this.warn(v));
      return `<div class="hero between"><div><small>${icon("calendar-blank-outline")}${esc(new Date().toLocaleDateString("fr-FR", { weekday: "long", day: "numeric", month: "long" }))}</small><h1>${esc(this.pref.welcome || "Bonjour " + (this.h.user.name || "").split(" ")[0])}</h1><div class="actions">${this.visible.includes("stock") ? ok("new", "Ajouter au stock", "plus") : ""}${this.visible.includes("messages") ? btn("go:messages", "Écrire un mot", "pencil-outline") : ""}${!this.visible.includes("stock") && !this.visible.includes("messages") ? btn("go:settings", "Personnaliser", "tune") : ""}</div></div>${art}</div>
 ${tiles ? `<div class="between quick"><h2>Accès rapide</h2>${btn("go:settings", "Personnaliser", "tune", "bare chip")}</div><div class="tiles">${tiles}</div>` : ""}
 ${this.visible.includes("queue") && this.section("pending") ? this.station(pending) : ""}
 ${
   this.section("alerts") && this.visible.includes("stock") && alerts.length
     ? card(
         "À surveiller",
         alerts
           .slice(0, 6)
           .map((v) => this.stockRow(v))
           .join(""),
       )
     : ""
 }
 ${this.section("latest") && this.visible.includes("messages") && d.messages.length ? card("Dernier message", this.msg(d.messages[0])) : ""}

 ${
   this.section("saved") &&
   this.visible.includes("studio") &&
   Object.keys(d.templates).length
     ? card(
         "Mes modèles",
         map(d.templates, (k, t) => btn("use:" + k, t.name, "label-outline")),
       )
     : ""
 }`;
    }
    section(k) {
      return !(this.pref.sections || []).includes(k);
    }
    printerControls() {
      return `<div class="grid">${sel("printer", "Imprimante", this.pid ? names(this.db.devices) : { "": "Non configurée" }, this.pid)}${sel("roll", "Rouleau", names(this.db.rolls), this.rollId)}${field("copies", "Exemplaires", 1, "number", 'min="1" max="20"')}</div>`;
    }
    opts() {
      return {
        printer: this.v("printer") || this.pid,
        copies: Number(this.v("copies") || 1),
        base: this.base,
      };
    }
    async proof(
      spec,
      module = "print",
      title = "Étiquette",
      action = "enqueue",
      data = {},
    ) {
      const png = await this.api("preview", spec);
      this.request = {
        action,
        data: { ...this.opts(), ...data, title, module, spec },
      };
      this.dialog(
        "Aperçu",
        `<div class="board"><img alt="Rendu thermique" class="proof" src="data:image/png;base64,${png}"></div><p>${esc(title)} · ${spec.roll?.width || 50} × ${spec.roll?.height || 30} mm</p>
 <small>Test graphique CT221B · Vérifiez le rouleau avant l’envoi. Un grand motif peut prendre plus d’une minute.</small><div class="actions">${ok("confirmPrint", "Imprimer × " + this.request.data.copies, "printer")}${action === "enqueue" ? btn("draft", "Garder en suggestion") : ""}${btn("close", "Retour")}</div>`,
      );
    }
    dialog(t, body) {
      let el = this.$("dialog");
      el.innerHTML =
        `<div class="between"><h2>${esc(t)}</h2>${btn("close", "", "close", "bare")}</div>` +
        body;
      if (!el.open) el.showModal();
    }
    warn(v) {
      return (
        (v.threshold && v.qty <= v.threshold ? "Stock bas" : []).toString() ||
        (["dlc", "target"].some(
          (k) =>
            v[k] &&
            v[k] <=
              new Date(Date.parse(this.db.today) + 259200000)
                .toISOString()
                .slice(0, 10),
        )
          ? "Date proche ou passée"
          : "")
      );
    }
    stockRow(v) {
      let w = this.warn(v);
      return `<button type="button" class="item" data-a="item:${v.id}">${v.photo?.startsWith("data:image/") ? `<img src="${esc(v.photo)}" alt="">` : ""}<div class="grow">${esc(v.name)}<small>${esc(this.db.places[v.place])} · ${esc(v.category)} ${v.dlc ? " · DLC " + nice(v.dlc) : ""}</small>${w ? `<span class="pill warm">${w}</span>` : ""}</div><span class="pill">${v.qty} ${esc(v.unit)}</span></button>`;
    }
    stock() {
      const s = this.s;
      return (
        this.heading("Mes stocks", ok("new", "Ajouter", "plus")) +
        card(
          "",
          `<div class="row">${field("search", "Rechercher", s.q || "", "search", 'placeholder="Nom, code, référence…"')}${btn("scan", "Scanner", "qrcode-scan")}</div>
 <div class="row">${btn("go:places", "Emplacements", "map-marker-outline", "chip")}${btn("inventory", "Liste", "printer-outline", "chip")}</div><details><summary>Filtres et outils <span id="filterState" class="pill"></span></summary><div class="grid">${sel("place", "Emplacement", { "": "Tous", ...this.db.places }, s.place ?? this.pref.filters?.place)}${sel("cat", "Catégorie", { "": "Toutes", ...opt(Object.keys(cats)) }, s.cat)}${sel("mode", "Afficher", { live: "En stock", warn: "À surveiller", archive: "Épuisés", all: "Tout" }, s.mode)}</div>
 <div data-block="stockTools"><div class="actions">${btn("csv", "CSV", "download")}${btn("csvImport", "Importer", "upload")}${btn("pinFilter", "Mémoriser ce lieu", "pin-outline")}</div></div></details>`,
        ) +
        card("", `<div id="stockList"></div>`)
      );
    }
    listStock() {
      const s = (this.s = {
        q: this.v("search"),
        place: this.v("place"),
        cat: this.v("cat"),
        mode: this.v("mode"),
      });
      this.filtered = Object.values(this.db.items)
        .filter(
          (v) =>
            (!s.place || v.place === s.place) &&
            (!s.cat || v.category === s.cat) &&
            (s.mode === "all" ||
              (s.mode === "archive"
                ? !v.qty
                : s.mode === "warn"
                  ? this.warn(v)
                  : v.qty)) &&
            Object.entries(v)
              .filter(([k]) => k !== "photo")
              .map(([, v]) => v)
              .join(" ")
              .toLowerCase()
              .includes(s.q.toLowerCase()),
        )
        .sort((a, b) => a.name.localeCompare(b.name, "fr"));
      this.$("#filterState").textContent = [
        this.db.places[s.place] || "Tous",
        s.cat,
        { warn: "À surveiller", archive: "Épuisés", all: "Tout" }[s.mode],
      ]
        .filter(Boolean)
        .join(" · ");
      this.$("#stockList").innerHTML =
        `<div class="between"><h2>${this.filtered.length} référence${this.filtered.length > 1 ? "s" : ""}</h2><small ${this.section("prices") ? "" : "hidden"}>Valeur estimée · ${this.filtered.reduce((s, v) => s + v.qty * (Number(v.price) || 0), 0).toLocaleString("fr-FR", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} €</small></div>` +
        (this.filtered.map((v) => this.stockRow(v)).join("") ||
          empty("Aucun article dans cette sélection."));
    }
    places() {
      return (
        this.heading("Emplacements", btn("go:stock", "Stocks", "arrow-left")) +
        card(
          "Nouveau lieu",
          field(
            "placeName",
            "Nom ou chemin",
            "",
            "text",
            'placeholder="Congélateur / Tiroir 1"',
          ) + ok("addPlace", "Créer"),
        ) +
        card(
          "",
          map(
            this.db.places,
            (k, n) =>
              `<div class="item"><div><b>${esc(n)}</b><small>${k}</small></div><div class="row">${btn("place:" + k, "Ouvrir")}${btn("placeqr:" + k, "", "qrcode")}${btn("rename:" + k, "", "pencil")}${btn("delPlace:" + k, "", "delete-outline")}</div></div>`,
          ),
        )
      );
    }
    catFor(key) {
      const n = (this.db.places[key] || "").toLowerCase();
      return n.includes("cong")
        ? "Congélation"
        : n.includes("frig")
          ? "Frais"
          : n.includes("3d")
            ? "Impression 3D"
            : n.includes("électron")
              ? "Électronique"
              : n.includes("placard")
                ? "Épicerie"
                : "Autre";
    }
    edit() {
      const v = this.s.row || {},
        place =
          v.place ||
          this.s.place ||
          this.pref.defaultPlace ||
          Object.keys(this.db.places)[0],
        cat = v.category || this.s.cat || this.catFor(place);
      return (
        this.heading(
          v.id ? "Modifier la fiche" : "Nouveau produit",
          btn("go:stock", "Retour", "arrow-left"),
        ) +
        `<div class="split"><div>` +
        card(
          "Produit",
          field("name", "Nom du produit", v.name) +
            `<div class="two">${sel("place", "Emplacement", this.db.places, place)}${sel("category", "Type de fiche", opt(Object.keys(cats)), cat)}${field("qty", "Quantité par fiche", v.qty ?? 1, "number", 'min="0" step="any"')}${field("unit", "Unité", v.unit || "pièce")}</div>` +
            (!v.id
              ? field(
                  "portions_count",
                  "Fiches individuelles avec QR distincts",
                  1,
                  "number",
                  'min="1" max="20"',
                )
              : "") +
            `<div id="special">${this.special(cat, v)}</div>`,
        ) +
        `</div><div>` +
        card(
          "Suivi",
          `<div class="two">${field("threshold", "Seuil de stock bas", v.threshold || 0, "number", 'step="any"')}${field("price", "Prix unitaire (€)", v.price, "number", 'step="any"')}</div>${field("barcode", "Code-barres", v.barcode)}${btn("scanCode", "Scanner", "barcode-scan")}${field("purchase", "Achat", v.purchase, "date")}${field("link", "Notice / lien", v.link)}${area("notes", "Notes", v.notes)}
 ${field("photo", "Photo", "", "file", 'accept="image/*"')}<small id="photoState">${v.photo ? "Photo enregistrée" : ""}</small>`,
        ) +
        card(
          "Validation",
          `<p class="hint">Une fiche par sachet, ou une seule fiche avec une quantité pour un tiroir.</p><div class="actions">${ok("saveItem", "Enregistrer", "check")}${btn("savePrint", "Enregistrer et imprimer", "printer")}</div>`,
        ) +
        `</div></div>`
      );
    }
    special(cat, v) {
      let x = {};
      try {
        x = JSON.parse(v.details || "{}");
      } catch {}
      return `<div class="grid">${(cats[cat] || []).map((k) => field(k, labels[k], v[k] ?? (k === "freeze" ? this.db.today : ""), ["freeze", "dlc", "target", "opened", "ddm"].includes(k) ? "date" : "text")).join("")}${(details[cat] || []).map((t, i) => field("extra" + i, t, x[t])).join("")}</div>`;
    }
    detail() {
      const v = this.db.items[this.s.id];
      if (!v) return empty("Produit inconnu.");
      let extras = {};
      try {
        extras = JSON.parse(v.details || "{}");
      } catch {}
      return (
        this.heading(v.name, btn("go:stock", "Stocks", "arrow-left")) +
        `<div class="split"><div>` +
        card(
          this.db.places[v.place],
          `<span class="pill">${esc(v.category)}</span><h1>${v.qty} ${esc(v.unit)}</h1>
 ${v.photo?.startsWith("data:image/") ? `<img width="150" src="${esc(v.photo)}" alt="">` : ""}
 ${map(labels, (k, n) => (v[k] ? `<p>${n} · <b>${esc(/^\d{4}-/.test(v[k]) ? nice(v[k]) : v[k])}</b></p>` : ""))}
 ${map(extras, (k, n) => (n ? `<div>${esc(k)} · ${esc(n)}</div>` : ""))}<p>${esc(v.notes)}</p><p>${esc(v.barcode)}</p>${v.link?.match(/^https?:\/\//) ? `<a href="${esc(v.link)}" target="_blank" rel="noopener">Ouvrir le lien</a>` : ""}<small>Référence · ${v.id}</small>
 <div class="actions">${btn("edit", "Modifier", "pencil")}${btn("duplicate", "Dupliquer", "content-copy")}${btn("itemPrint", "Étiquette QR", "printer")}</div>`,
        ) +
        `</div><div>` +
        card(
          "Mouvement",
          field("amount", "Quantité", 1, "number", 'step="any" min="0"') +
            `<div class="row">${btn("take", "Retirer", "minus")}${btn("add", "Ajouter", "plus")}</div><div class="actions">${ok("consume", "Tout consommer")}${btn("discard", "Jeter", "", "danger")}</div>
 ${sel("newPlace", "Nouvel emplacement", this.db.places, v.place)}${btn("move", "Déplacer", "arrow-right")}<div class="actions">${btn("undoItem", "Annuler le dernier changement", "undo")}${this.visible.includes("shopping") ? btn("toList", "Aux courses", "basket-outline") : ""}</div>`,
        ) +
        (this.section("itemHistory")
          ? card("Derniers mouvements", this.events(v.id))
          : "") +
        `</div></div>`
      );
    }
    events(id) {
      return (
        this.db.events
          .filter((e) => !id || id === e.id)
          .slice(0, id ? 6 : 120)
          .map(
            (e) =>
              `<div class="item"><div>${esc(e.name)} · ${moves[e.op]}<small>${date(e.at)} · ${esc(e.user)}</small></div><b>${e.qty}</b></div>`,
          )
          .join("") || empty("Pas encore de mouvement.")
      );
    }

    msg(m) {
      return `<div class="item"><div><b>${esc(m.sender)} → ${esc(m.to)}</b><small>${date(m.due || m.at)}</small><p style="white-space:pre-wrap">${esc(m.text)}</p>${m.drawing?.startsWith("data:image/") ? `<img src="${esc(m.drawing)}" style="width:100%;height:auto">` : ""}<small>Lu par ${esc(m.read.join(", ") || "—")}</small><div class="row">${btn("read:" + m.id, "Lu", "check", "chip")}${btn("reply:" + m.id, "Répondre", "", "chip")}${btn("remsg:" + m.id, "", "printer", "chip")}${m.author === this.h.user.id || this.h.user.is_admin ? btn("delMsg:" + m.id, "", "delete-outline", "chip") : ""}</div></div></div>`;
    }
    messages() {
      return (
        this.heading(
          "Messages du foyer",
          btn("refresh", "Actualiser", "refresh"),
        ) +
        `<div class="split"><div>` +
        card(
          "Un petit mot",
          `<p class="hint">Espace partagé. Tous les membres autorisés peuvent lire ces messages.</p>${field("to", "Pour", this.s.to || "Foyer")}${area("text", "Message")}<div data-block="schedule">${field("date", "Publication et impression programmées", "", "datetime-local")}</div>
 <details data-block="drawing"><summary>Dessin ou photo</summary><canvas id="draw" width="600" height="230"></canvas>${btn("clear", "Effacer")}${field("drawing", "Photo", "", "file", 'accept="image/*"')}</details>
 <div class="actions">${ok("msg", "Publier", "send-outline")}${btn("msgPrint", "Publier et imprimer", "printer")}</div>`,
        ) +
        `</div>` +
        (this.section("inbox")
          ? card(
              "Boîte de réception",
              '<div id="inbox">' +
                (this.db.messages.map((m) => this.msg(m)).join("") ||
                  empty("Aucun message pour le moment.")) +
                "</div>",
            )
          : "") +
        `</div>`
      );
    }
    bindDraw() {
      const a = this.$("#draw"),
        g = a.getContext("2d");
      g.lineWidth = 5;
      g.lineCap = "round";
      let pen = false;
      const point = (e) => {
        let b = a.getBoundingClientRect();
        return [
          ((e.clientX - b.x) * a.width) / b.width,
          ((e.clientY - b.y) * a.height) / b.height,
        ];
      };
      a.onpointerdown = (e) => {
        pen = true;
        a.setPointerCapture(e.pointerId);
        g.beginPath();
        g.moveTo(...point(e));
      };
      a.onpointermove = (e) => {
        if (pen) {
          g.lineTo(...point(e));
          g.stroke();
        }
      };
      a.onpointerup = a.onpointercancel = () => {
        pen = false;
        this.drawn = a.toDataURL();
      };
    }
    print() {
      return (
        this.heading("Étiquette rapide") +
        `<div class="split">` +
        card(
          "Contenu",
          area("text", "Texte libre", this.s.text || "") +
            (this.section("effects")
              ? fontControls({ align: "center", style: "Bold" })
              : "") +
            `<details data-block="photo"><summary>Image ou photo</summary>${field("picture", "Choisir une image", "", "file", 'accept="image/*"')}${check("dither", "Tramage photo", true)}${field("threshold", "Seuil sans tramage", 145, "range", 'min="1" max="254"')}<small id="photoState"></small></details>`,
        ) +
        card(
          "Sortie",
          this.printerControls() +
            `<div class="actions">${ok("printProof", "Aperçu graphique", "eye-outline")}${btn("native", "Texte simple", "printer")}</div><p class="hint">Texte simple · mode testé, 48 caractères maximum, accents simplifiés. Le rendu graphique permet plusieurs lignes et des images.</p>`,
        ) +
        `</div>`
      );
    }
    qr() {
      return (
        this.heading("Codes et liens") +
        `<div class="split">` +
        card(
          "Données",
          sel(
            "codeType",
            "Format",
            {
              qr: "QR · texte ou URL",
              wifi: "QR · Wi-Fi WPA",
              gps: "QR · coordonnées",
              phone: "QR · téléphone",
              barcode: "Code 128",
            },
            "qr",
          ) +
            area("value", "Contenu, coordonnées ou nom du Wi-Fi") +
            `<div id="wifi" hidden>${field("password", "Mot de passe", "", "password")}<small>La clé est lisible sur le QR et dans la file partagée. Réservez ce mode à un réseau invité.</small></div>` +
            field("text", "Légende facultative"),
        ) +
        card(
          "Sortie",
          this.printerControls() + ok("codeProof", "Aperçu", "qrcode"),
        ) +
        `</div>`
      );
    }
    todoOptions() {
      return Object.fromEntries(
        Object.entries(this.h.states)
          .filter(([k]) => k.startsWith("todo."))
          .map(([k, v]) => [k, v.attributes.friendly_name || k]),
      );
    }
    shopping() {
      return (
        this.heading("Courses", btn("refresh", "Actualiser", "refresh")) +
        card(
          "",
          sel(
            "todo",
            "Liste Home Assistant",
            this.todoOptions(),
            this.s.todo || this.pref.filters?.todo,
          ) +
            `<div class="row">${field("newTodo", "Nouvel article", this.s.text || "")}${ok("addTodo", "Ajouter", "plus")}</div><div id="shoppingList">Chargement…</div><div class="actions">${btn("allTodo", "Tout cocher")}${btn("noneTodo", "Tout décocher")}${btn("pinTodo", "Liste favorite", "pin-outline")}</div>`,
        ) +
        card(
          "Ticket",
          this.printerControls() +
            `<small>La sélection sert à l’impression. Les articles restent dans Home Assistant.</small><div class="actions">${ok("ticket", "Imprimer la sélection", "receipt-text-outline")}</div>`,
        )
      );
    }
    async loadList() {
      let id = this.v("todo");
      if (!id) {
        this.$("#shoppingList").innerHTML = empty(
          "Ajoutez une liste de tâches dans Home Assistant.",
        );
        return;
      }
      const res = await this.h.callWS({
        type: "call_service",
        domain: "todo",
        service: "get_items",
        target: { entity_id: id },
        service_data: { status: ["needs_action"] },
        return_response: true,
      });
      if (this.v("todo") !== id) return;
      this.todos = res.response[id].items;
      this.$("#shoppingList").innerHTML =
        this.todos.map((v, i) => check("todo" + i, v.summary, true)).join("") ||
        empty("La liste est vide.");
    }
    devices() {
      const dev = this.h.devices?.[this.s.id];
      if (dev) {
        let list = Object.values(this.h.entities || {}).filter(
          (e) => e.device_id === dev.id && this.h.states[e.entity_id],
        );
        const link = "/config/devices/device/" + encodeURIComponent(dev.id);
        return (
          this.heading(
            dev.name_by_user || dev.name || "Appareil",
            btn("go:devices", "Tous les appareils", "arrow-left"),
          ) +
          card(
            "Passeport",
            `<p>${esc(dev.manufacturer)} · ${esc(dev.model)}</p><p>${esc(this.h.areas?.[dev.area_id]?.name)}</p><small>${esc(dev.serial_number)} ${esc(dev.hw_version)}</small><div class="actions">${ok("devQR", "Étiquette QR", "qrcode")}<a href="${link}">Fiche Home Assistant</a></div>`,
          ) +
          card(
            "État des entités",
            list
              .map(
                ({ entity_id: k }) =>
                  `<div class="item"><div>${esc(this.h.states[k].attributes.friendly_name || k)}<small>${esc(k)}</small></div>${esc(this.h.states[k].state)} ${esc(this.h.states[k].attributes.unit_of_measurement)}</div>`,
              )
              .join("") || empty("Aucune entité accessible"),
          ) +
          (this.section("maintenance")
            ? card(
                "Entretien",
                field("operation", "Intervention") +
                  field("next", "Prochaine échéance", "", "date") +
                  btn("service", "Enregistrer", "check") +
                  (this.db.maintenance?.[dev.id] || [])
                    .map(
                      (r) =>
                        `<p>${date(r.at)} · ${esc(r.text)} · ${nice(r.next)}</p>`,
                    )
                    .join(""),
              )
            : "")
        );
      }
      return (
        this.heading("Appareils du foyer") +
        card(
          "Zigbee, ESPHome et autres intégrations",
          field("devSearch", "Rechercher un appareil", "", "search") +
            '<div id="devList"></div>',
        )
      );
    }
    listDevices() {
      const q = this.v("devSearch").toLowerCase();
      this.$("#devList").innerHTML =
        Object.values(this.h.devices || {})
          .filter((v) => v.name || v.name_by_user)
          .sort((a, b) =>
            (a.name_by_user || a.name).localeCompare(b.name_by_user || b.name),
          )
          .filter((v) =>
            [
              v.name,
              v.name_by_user,
              v.model,
              v.manufacturer,
              this.h.areas?.[v.area_id]?.name,
            ]
              .join(" ")
              .toLowerCase()
              .includes(q),
          )
          .slice(0, 120)
          .map(
            (v) =>
              `<button class="item" data-a="dev:${esc(v.id)}"><div>${esc(v.name_by_user || v.name)}<small>${esc(v.manufacturer)} · ${esc(v.model)} · ${esc(this.h.areas?.[v.area_id]?.name)}</small></div>${icon("chevron-right")}</button>`,
          )
          .join("") || empty("Aucun appareil accessible.");
    }
    jobs(done) {
      return (
        this.db.jobs
          .slice()
          .reverse()
          .filter(
            (j) => done === ["sent", "cancelled", "expired"].includes(j.status),
          )
          .map(
            (
              j,
            ) => `<div class="item"><div><div class="between"><b>${esc(j.title)}</b><span class="pill ${j.error ? "warm" : ""}">${states[j.status]}</span></div><small>${date(j.at)} · ${esc(this.db.devices[j.printer]?.title)} ${j.due > now() ? " · prévu le " + date(j.due) : ""}</small><p>${esc(j.error)}</p><div class="row">
 ${btn("proof:" + j.id, "Aperçu", "", "chip")}${this.h.user.is_admin && this.db.printers[j.printer]?.paused && ["waiting", "failed"].includes(j.status) && j.due <= now() && j.expires > now() ? btn("single:" + j.id, "Imprimer seulement celle-ci", "printer-outline", "chip") : ""}${done ? btn("copy:" + j.id, "Réimprimer", "", "chip") : ["draft", "failed", "review"].includes(j.status) ? btn("retry:" + j.id, j.status === "draft" ? "Valider" : "Relancer", "", "chip") : ""}
 ${j.status !== "sending" ? btn((done ? "delete:" : "cancel:") + j.id, done ? "Effacer" : "Annuler", "", "chip") : ""}</div></div></div>`,
          )
          .join("") ||
        empty(done ? "Aucun envoi terminé." : "Aucune demande en attente.")
      );
    }
    queue() {
      return (
        this.heading(
          "File d’impression",
          btn("refresh", "Actualiser", "refresh"),
        ) +
        (this.section("machine")
          ? card("Imprimantes", this.printerInfo())
          : "") +
        card("En cours et suggestions", this.jobs(false))
      );
    }
    printerInfo(single = false) {
      return (
        map(this.db.devices, (k, v) => {
          if (single && this.pid && this.pid !== k) return "";
          const c = this.db.printers[k] || {},
            r = this.db.rolls[c.roll || "default"] || this.db.rolls.default,
            jobs = this.db.jobs.filter((j) => j.printer === k),
            count = (...keys) =>
              jobs.filter((j) => keys.includes(j.status)).length,
            level =
              v.rssi == null || !v.seen
                ? 0
                : v.rssi >= -60
                  ? 4
                  : v.rssi >= -72
                    ? 3
                    : v.rssi >= -82
                      ? 2
                      : 1,
            age =
              v.age == null
                ? "Aucune annonce"
                : v.age < 60
                  ? `Il y a ${v.age} s`
                  : v.age < 3600
                    ? `Il y a ${Math.floor(v.age / 60)} min`
                    : date(now() - v.age),
            metric = (l, x) => `<div><small>${l}</small><b>${esc(x)}</b></div>`;
          return `<section class="health">
        <div class="between"><strong>${esc(v.title)}</strong><span class="pill ${v.seen || v.busy ? "" : "warm"}">${v.busy ? "Transmission en cours" : v.seen ? "Détectée" : "Non détectée"}</span></div>
        <div class="radio"><span aria-hidden="true">${[1, 2, 3, 4].map((i) => `<i class="${i <= level ? "lit" : ""}"></i>`).join("")}</span>${v.rssi == null ? "Signal inconnu" : (v.seen ? "" : "Dernier signal · ") + esc(v.rssi) + " dBm"}<small>${age}</small></div>
        <div class="readings">${metric("Rouleau configuré", r.width + " × " + r.height + " mm")}${metric("Stock estimé", c.total ? c.remaining + " / " + c.total : "Non renseigné")}
        ${metric("Dernier envoi", c.last ? date(c.last) : "Aucun")}${metric("Envois via la file", c.count || 0)}
        ${metric("En attente", count("waiting", "draft"))}${metric("À vérifier", count("review", "failed"))}</div>
        ${c.total ? `<progress aria-label="Reste estimé" max="${+c.total}" value="${+c.remaining}"></progress>` : ""}
        <div><b>${c.paused ? "File en pause" : count("waiting") && c.auto && !v.seen ? "En attente du signal Bluetooth" : count("waiting") && c.retry_at > now() ? "Nouvel essai à partir de " + date(c.retry_at) : v.busy ? "Envoi en cours" : "File active"}</b><small>${esc(c.route === "local" ? "Bluetooth local" : c.route?.startsWith("proxy:") ? "Proxy · " + (c.routeName || c.route.slice(6)) : "Connexion automatique")}</small></div>
        ${this.h.user.is_admin ? `<div class="actions">${btn((c.paused ? "resume:" : "pause:") + k, c.paused ? "Reprendre la file" : "Mettre en pause", c.paused ? "play" : "pause")}${!c.paused && c.retry_at > now() && count("waiting") ? btn("now:" + k, "Réessayer maintenant", "refresh") : ""}${btn("configure:" + k, "Connexion", "cog-outline")}</div>` : ""}
        ${c.paused ? "<small>Les demandes restent dans la file jusqu’à expiration. Vérifiez le papier avant de relancer. Les envois directs restent disponibles.</small>" : ""}
        <small>BLE local prioritaire · ${c.prefer ? "Oui" : "Non"} · Relance avant envoi · ${c.auto ? "Oui" : "Non"}</small>
        <small>Le compteur suit la file LabelHub. La sortie papier et le niveau de batterie ne sont pas mesurés.</small>
        </section>`;
        }) || empty("Aucune CT221B configurée.")
      );
    }
    history() {
      return (
        this.heading("Historique") +
        `<div class="split">${card("Impressions", this.jobs(true))}${card("Stock", this.events())}</div>`
      );
    }
    boardView(b) {
      const d = this.db,
        place = d.places[b.place],
        rows = Object.values(d.items).filter(
          (v) => v.qty && (!place || v.place === b.place),
        );
      const available = (k) => d.modules.includes(k);
      const widgets = {
        stock: () =>
          card(
            place || "Stock",
            `<div class="between">${btn("place:" + (b.place || ""), "Voir tout", "package-variant-closed")}${ok("boardNew:" + (b.place || ""), "Ajouter", "plus")}</div>` +
              rows
                .slice(0, 5)
                .map((v) => this.stockRow(v))
                .join(""),
          ),
        messages: () =>
          card(
            "Messages",
            btn("boardMsg", "Écrire à " + (b.to || "la famille"), "pencil") +
              (d.messages
                .slice(0, 2)
                .map((m) => this.msg(m))
                .join("") || empty("Aucun nouveau message.")),
          ),
        queue: () =>
          card(
            "Imprimante",
            this.printerInfo() + btn("go:queue", "Voir la file"),
          ),
        history: () => card("Activité", this.events()),
        studio: () =>
          card(
            "Modèles",
            map(d.templates, (k, t) =>
              btn("use:" + k, t.name, "label-outline"),
            ) + btn("go:studio", "Ouvrir le studio", "vector-square"),
          ),
      };
      return (
        this.heading(
          b.name,
          btn("boardEdit:" + b.id, "Personnaliser", "tune"),
        ) +
        '<div class="two">' +
        b.modules
          .filter(available)
          .map((k) =>
            widgets[k]
              ? widgets[k]()
              : card(pages[k][0], btn("go:" + k, "Ouvrir", pages[k][1])),
          )
          .join("") +
        "</div>"
      );
    }
    deckYaml() {
      return `type: custom:labelhub-${this.v("card") || "stock"}\nformat: ${this.v("cardFormat") || "normal"}\ntheme: ${this.v("cardTheme") || "marine"}\nlook: ${this.v("cardLook") || "soft"}`;
    }
    settings() {
      let p = this.pref,
        d = this.db,
        admin = this.h.user.is_admin;
      const personal = card(
        "Mon accueil",
        field("welcome", "Titre de votre accueil", p.welcome || "") +
          sel(
            "start",
            "Page de démarrage",
            {
              ...Object.fromEntries(
                ["home", ...this.order].map((k) => [k, pages[k][0]]),
              ),
              ...Object.fromEntries(this.custom.map((b) => [b.id, b.name])),
            },
            p.start,
          ) +
          check("compact", "Mode compact", p.compact) +
          sel(
            "defaultPlace",
            "Lieu à l’ajout",
            { "": "Premier emplacement", ...d.places },
            p.defaultPlace,
          ) +
          sel(
            "defaultPrinter",
            "Imprimante préférée",
            names(d.devices),
            this.pid,
          ) +
          `<p class="hint">Menu = page visible. Accueil = raccourci. Les flèches changent l’ordre des deux.</p><div id="sort">` +
          this.order
            .map(
              (k) =>
                `<div data-mod="${k}" class="item"><div><b>${pages[k][0]}</b><div class="row">${check("vis" + k, "Menu", this.visible.includes(k))}${check("fav" + k, "Accueil", (p.favorites || ["stock", "messages", "print", "shopping"]).includes(k))}</div></div>${btn("up", "", "arrow-up", "bare")}${btn("down", "", "arrow-down", "bare")}</div>`,
            )
            .join("") +
          `</div>
 <h3>Personnaliser les pages</h3>${map(blocks, (k, t) => check("show" + k, t, this.section(k)))}
 <div class="actions">${ok("savePref", "Enregistrer mon affichage")}${btn("presetStock", "Profil stock")}${btn("presetMsg", "Profil messages")}${btn("allModules", "Tout afficher")}</div>`,
      );
      const global = admin
        ? card(
            "Fonctions du foyer",
            `<p class="hint">Réservé aux administrateurs. Désactiver conserve les données. Le partage donne aux comptes locaux et distants connectés l’accès au contenu commun.</p><div class="grid">${map(pages, (k, v) => (["home", "settings"].includes(k) ? "" : check("mod" + k, v[0], d.modules.includes(k))))}</div>
 ${check("share", "Partager avec tous les comptes HA du foyer", !d.admins_only)}${field("base", "Adresse stable pour les QR", d.base || location.origin)}<small>Utilisez une adresse accessible depuis le téléphone, sans jeton.</small>
 ${check("alerts", "Notifier indisponibilité, erreur ou rouleau bas", d.alerts)}${field("period", "Absence Bluetooth (minutes)", d.period, "number")}${check("low", "Alertes de stock et de dates", d.low)}${ok("saveSettings", "Appliquer au foyer")}`,
          )
        : "";
      return (
        this.heading("Réglages", btn("go:home", "Accueil", "home-outline")) +
        `<div class="split"><div>${card("Mes pages", this.custom.map((b) => btn("boardEdit:" + b.id, b.name, "pencil")).join("") + btn("boardEdit", "Créer une page", "plus") + '<p class="hint">Exemple · une page Cuisine avec les produits du congélateur et les courses, une page Atelier avec vos composants.</p>')}${personal}</div><div>${global}
 ${card("Imprimantes", this.printerInfo() + (admin ? map(d.devices, (k, v) => btn("configure:" + k, v.title, "cog-outline")) : ""))}
 ${card("Rouleaux", map(d.rolls, (k, r) => `<div class="item"><div>${esc(r.name)}<small>${r.width} × ${r.height} mm · ${esc(r.shape)}</small></div>${admin ? btn("rollEdit:" + k, "Modifier") : ""}</div>`) + (admin ? btn("rollEdit", "Nouveau format", "plus") : ""))}
 ${card("Cartes Lovelace", sel("card", "Carte", Object.fromEntries(Object.entries(catalog).map(([k, v]) => [k, v[1]])), "stock") + sel("cardFormat", "Format", formats, "normal") + sel("cardTheme", "Thème", themes, "marine") + sel("cardLook", "Finition", looks, "soft") + '<pre id="yaml" class="mono">type: custom:labelhub-stock\nformat: normal\ntheme: marine\nlook: soft</pre><small>Copiez ce YAML dans une carte manuelle ou recherchez LabelHub dans le sélecteur de cartes.</small>')}
 ${card("Sauvegarde", `<p class="hint">Utilisez les sauvegardes complètes Home Assistant pour conserver les données locales. L’export ci-dessous contient les fiches du stock.</p>${btn("export", "Exporter en JSON", "download")}<p><small>LabelHub · 0.7.0 bêta · impression CT221B</small></p>`)}
 </div></div>`
      );
    }

    studio() {
      const ed =
        this.design ||
        (this.design = {
          name: "Nouveau modèle",
          roll: { ...this.roll },
          layers: [],
        });
      const r = ed.roll,
        L = ed.layers,
        i = this.selected ?? 0,
        a = L[i];
      const kinds = {
        text: "Texte",
        qr: "QR",
        barcode: "Code 128",
        image: "Image",
        frame: "Cadre",
        circle: "Ellipse",
        line: "Trait",
      };
      return (
        this.heading("Studio", btn("blank", "Nouveau modèle", "plus")) +
        card(
          "",
          `<div class="row">${sel("model", "Mes modèles", { "": "Choisir…", ...names(this.db.templates) }, ed.id)}${btn("loadModel", "Ouvrir")}${btn("useModel", "Remplir et imprimer", "printer")}${btn("importModel", "Importer")}${btn("exportModel", "Exporter")}${btn("delModel", "Supprimer")}</div>`,
        ) +
        `<div class="split"><div class="sticky">` +
        card(
          "",
          `<div class="between"><b>${r.width} × ${r.height} mm</b><div class="row">${btn("undo", "", "undo")}${btn("redo", "", "redo")}</div></div>
 <div class="board"><div class="stage" style="aspect-ratio:${+r.width}/${+r.height};max-width:${Math.min(600, (400 * r.width) / r.height)}px"><img id="studioPreview" alt="">${L.map((v, j) => `<div class="handle ${j === i ? "selected" : ""}" data-index="${j}" style="left:${(100 * v.x) / r.width}%;top:${(100 * v.y) / r.height}%;width:${(100 * v.w) / r.width}%;height:${(100 * v.h) / r.height}%">${j === i && !v.lock ? '<div class="grip"></div>' : ""}</div>`).join("")}</div></div>
 <p id="stageError" class="hint"></p><div class="row">${map(kinds, (k, n) => btn("layer:" + k, n, "plus", "chip"))}</div>
 ${field("designName", "Nom du modèle", ed.name)}${sel("designRoll", "Charger un format", { "": r.name || "Format enregistré", ...names(this.db.rolls) })}
 <div class="actions">${ok("saveModel", "Enregistrer", "content-save-outline")}${btn("saveCopy", "Nouvelle copie")}${btn("proofModel", "Aperçu", "eye-outline")}</div>`,
        ) +
        `</div><div>` +
        card(
          "Calques",
          L.map((v, j) =>
            btn(
              "select:" + j,
              j + 1 + " · " + kinds[v.kind] + (v.lock ? " 🔒" : ""),
              "",
              j === i ? "active" : "",
            ),
          ).join("") || empty("Ajoutez un texte ou une image."),
        ) +
        (a
          ? card(
              "Propriétés",
              `<div id="props">
 ${["text", "qr", "barcode"].includes(a.kind) ? area("text", "Contenu", a.text) : ""}
 ${a.kind === "text" ? fontControls(a) : ""}
 ${a.kind === "image" ? check("dither", "Tramage", a.dither) + field("threshold", "Seuil", a.threshold || 150, "range", 'min="1" max="254"') : ""}
 <div class="two">${map({ x: "X", y: "Y", w: "Largeur", h: "Hauteur" }, (k, t) => field(k, t + " (mm)", a[k], "number", 'step="0.5"'))}</div>
 ${sel("angle", "Rotation", { 0: "0°", 90: "90°", 180: "180°", 270: "270°" }, a.angle)}${check("lock", "Verrouiller le déplacement", a.lock)}</div>
 <div class="row">${btn("center", "Centrer")}${btn("raise", "Avancer")}${btn("lower", "Reculer")}${btn("cloneLayer", "Dupliquer")}${btn("removeLayer", "Supprimer")}</div>
 <p class="hint">Déplacez les éléments au doigt. Le point orange règle leur taille. Utilisez {{produit}}, {{date}}, {{heure}} ou {{sensor.mon_capteur}} dans un texte ou un QR.</p>`,
            )
          : "") +
        `</div></div>`
      );
    }
    snap() {
      this.undo.push(JSON.stringify(this.design));
      if (this.undo.length > 30) this.undo.shift();
      this.redo = [];
    }
    bindStage() {
      const g = this.$(".stage"),
        ed = this.design,
        r = ed.roll;
      g.onpointerdown = (e) => {
        let b = e.target.closest(".handle");
        if (!b) return;
        e.preventDefault();
        let j = +b.dataset.index,
          l = ed.layers[j];
        this.selected = j;
        if (l.lock) {
          this.paint();
          return;
        }
        this.snap();
        g.setPointerCapture(e.pointerId);
        let sx = e.clientX,
          sy = e.clientY,
          a = { ...l },
          resize = e.target.classList.contains("grip");
        const clamp = (v, lo, hi) =>
          Math.min(hi, Math.max(lo, Math.round(v * 2) / 2));
        g.onpointermove = (ev) => {
          let dx = ((ev.clientX - sx) * r.width) / g.clientWidth,
            dy = ((ev.clientY - sy) * r.height) / g.clientHeight;
          if (resize) {
            l.w = clamp(+a.w + dx, 1, r.width - l.x);
            l.h = clamp(+a.h + dy, 1, r.height - l.y);
          } else {
            l.x = clamp(+a.x + dx, 0, r.width - l.w);
            l.y = clamp(+a.y + dy, 0, r.height - l.h);
          }
          Object.assign(b.style, {
            left: (100 * l.x) / r.width + "%",
            top: (100 * l.y) / r.height + "%",
            width: (100 * l.w) / r.width + "%",
            height: (100 * l.h) / r.height + "%",
          });
          this.previewStage();
        };
        g.onpointerup = g.onpointercancel = () => {
          g.onpointermove = null;
          this.paint();
        };
      };
    }
    values(t) {
      const cur = new Date(),
        vals = {
          date: this.db.today,
          heure: cur.toLocaleTimeString("fr-FR", {
            hour: "2-digit",
            minute: "2-digit",
          }),
        };
      for (let a of t.layers)
        for (let m of (a.text || "").matchAll(/\{\{\s*([\w.]+)\s*\}\}/g)) {
          if (!Object.hasOwn(vals, m[1]))
            vals[m[1]] = this.h.states[m[1]]?.state || "";
        }
      return vals;
    }
    filled(t, vals) {
      return {
        ...t,
        layers: t.layers.map((a) => ({
          ...a,
          text: (a.text || "").replace(/\{\{\s*([\w.]+)\s*\}\}/g, (_, k) =>
            Object.hasOwn(vals, k) ? vals[k] : k,
          ),
        })),
      };
    }
    previewStage() {
      clearTimeout(this.pTimer);
      const img = this.$("#studioPreview");
      if (!this.design.layers.length) return;
      const seq = (this.seq = (this.seq || 0) + 1);
      this.pTimer = setTimeout(async () => {
        try {
          let png = await this.api("preview", this.design);
          if (seq === this.seq && img.isConnected) {
            img.src = "data:image/png;base64," + png;
            this.$("#stageError").textContent = "";
          }
        } catch (e) {
          if (img.isConnected)
            this.$("#stageError").textContent = e.message || String(e);
        }
      }, 200);
    }
    download(name, data, type = "application/json") {
      const a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([data], { type }));
      a.download = name;
      a.click();
      setTimeout(() => URL.revokeObjectURL(a.href), 5000);
    }
    file(accept, cb) {
      const i = document.createElement("input");
      i.type = "file";
      i.accept = accept;
      i.onchange = () => {
        if (i.files[0])
          Promise.resolve(cb(i.files[0])).catch((e) => this.error(e));
      };
      i.click();
    }
    async image(f, max = 550) {
      const im = await createImageBitmap(f);
      const canvas = document.createElement("canvas"),
        s = Math.min(1, max / Math.max(im.width, im.height));
      canvas.width = im.width * s;
      canvas.height = im.height * s;
      const g = canvas.getContext("2d");
      g.fillStyle = "white";
      g.fillRect(0, 0, canvas.width, canvas.height);
      g.drawImage(im, 0, 0, canvas.width, canvas.height);
      im.close();
      return canvas.toDataURL("image/jpeg", 0.78);
    }
    input(e) {
      let k = e.target.name;
      if (k === "search") this.listStock();
      if (k === "devSearch") this.listDevices();
      if (k === "designName") this.design.name = e.target.value;
      if (e.target.closest("#props")) {
        let a = this.design.layers[this.selected ?? 0];
        if (!this.typing) {
          this.snap();
          this.typing = true;
        }
        const v = this.v(k);
        a[k] = ["x", "y", "w", "h", "size", "angle", "threshold"].includes(k)
          ? +v
          : v;
        this.previewStage();
      }
    }
    daily() {
      const g = this.db.daily || {},
        s = this.s,
        kinds = {
          mix: "En alternance",
          q: "Question de logique",
          s: "Sudoku 6 × 6",
          g: "Sudoku 9 × 9",
          m: "Labyrinthe",
          c: "Mots croisés 5 × 5",
          x: "Mots croisés 9 × 9",
          w: "Mots mêlés 7 × 7",
          f: "Mots mêlés 9 × 9",
        },
        printers = this.pid
          ? names(this.db.devices)
          : { "": "Aucune imprimante" };
      const play = card(
        "Mon défi",
        `<div class="grid">${sel("gameKind", "Jeu", kinds, s.kind || g.kind || "mix")}${field("gameDate", "Date", s.day || this.db.today, "date")}</div>
      ${sel("gameQr", "Contenu du QR", qrModes, s.qrMode || "text")}
      <div id="dailyPreview" aria-live="polite">Préparation du défi…</div>
      ${sel("gamePrinter", "Imprimante du défi", printers, this.pid)}`,
      );
      const schedule = this.h.user.is_admin
        ? card(
            "Rendez-vous du foyer",
            `
      ${sel("gameMode", "Chaque jour sélectionné", { off: "Désactivé", draft: "Préparer dans la file pour validation", waiting: "Imprimer automatiquement" }, g.mode || "off")}
      <div class="grid">${sel("planKind", "Jeu programmé", kinds, g.kind || "mix")}${field("planTime", "Heure locale", g.time || "07:30", "time")}</div>
      <div class="row" style="flex-wrap:wrap">${["Lun", "Mar", "Mer", "Jeu", "Ven", "Sam", "Dim"].map((x, i) => check("dow" + i, x, (g.days || [0, 1, 2, 3, 4, 5, 6]).includes(i))).join("")}</div>
      ${sel("planQr", "QR du rendez-vous", qrModes, g.qr_mode || (g.kind ? "link" : "text"))}
      ${sel("planPrinter", "Imprimante du foyer", printers, g.printer || this.pid)}
      <p class="hint">Un seul défi programmé par jour. Le premier part au prochain créneau. Modifier le programme annule le défi automatique encore en attente.</p>
      ${ok("planDaily", "Enregistrer le programme", "calendar-check-outline")}`,
          )
        : "";
      return (
        this.heading("Défi du jour") +
        `<div class="two"><div>${play}</div><div>${schedule}${card("Sur le papier", '<p>Utilise un rouleau de 50 mm de large. Mots croisés et mots mêlés tiennent sur 50 × 30 mm, indices et QR compris.</p><p class="hint">Scanne le QR avec un téléphone connecté à Home Assistant pour retrouver la correction. Les lettres ne portent pas d’accents.</p>')}</div></div>`
      );
    }
    async showDaily() {
      const n = this.$("#dailyPreview"),
        seq = (this.dailySeq = (this.dailySeq || 0) + 1),
        answer = !!this.s.answer,
        printer = this.v("gamePrinter");
      n.textContent = "Préparation…";
      this.game = null;
      let t;
      try {
        t = await this.api("challenge", {
          variant: this.s.variant || 0,
          qr_mode: this.v("gameQr") || "text",
          day: this.v("gameDate"),
          kind: this.v("gameKind"),
          printer,
          base: this.base,
          answer,
        });
      } catch (e) {
        if (seq === this.dailySeq) n.textContent = e.message || String(e);
        return;
      }
      if (seq !== this.dailySeq || !n.isConnected) return;
      this.game = { t, printer, answer };
      n.innerHTML = `<h3>${esc(t.title)}${t.variant ? " · n° " + t.variant : ""}${answer ? " · Correction" : ""}</h3>
      <img alt="Étiquette du défi" style="display:block;width:100%;max-width:440px;margin:auto;border:1px solid #9cadb766;border-radius:8px" src="${esc(t.spec.layers[0].src)}">
      <p>${esc(t.prompt)}</p>${answer && t.answer ? `<p><b>${esc(t.answer)}</b> · ${esc(t.why)}</p>` : ""}
      <div class="actions">${!answer && printer ? ok("gamePrint", "Imprimer ce défi", "printer-outline") + btn("gameFresh", "Imprimer un autre défi", "shuffle-variant") : ""}${btn("gameAnswer", answer ? "Masquer la solution" : "Voir la solution", "eye-outline")}${t.variant || this.v("gameDate") !== this.db.today ? btn("gameToday", "Défi du jour", "calendar-today") : ""}</div>`;
    }
    async changed(e) {
      if (
        ["gameKind", "gameDate", "gamePrinter", "gameQr"].includes(
          e.target.name,
        )
      ) {
        if (["gameKind", "gameDate"].includes(e.target.name))
          this.s.variant = 0;
        this.s.qrMode = this.v("gameQr");
        Object.assign(this.s, {
          answer: false,
          kind: this.v("gameKind"),
          day:
            this.v("gameDate") === this.db.today && !this.s.variant
              ? undefined
              : this.v("gameDate"),
        });
        return this.showDaily();
      }
      let k = e.target.name,
        v = this.v(k);
      this.typing = false;
      if (e.target.closest("#props")) {
        this.input(e);
        this.typing = false;
        if (["x", "y", "w", "h"].includes(k)) {
          const x = this.$(".stage"),
            r = this.design.roll,
            a = this.design.layers[this.selected ?? 0],
            b = x.querySelector(".selected");
          Object.assign(b.style, {
            left: (a.x * 100) / r.width + "%",
            top: (a.y * 100) / r.height + "%",
            width: (a.w * 100) / r.width + "%",
            height: (a.h * 100) / r.height + "%",
          });
        }
      }
      if (k === "paperPreset" && v) {
        const [width, height, shape] = v.split("-");
        for (const [name, value] of Object.entries({
          width,
          height,
          shape,
          name:
            shape === "round"
              ? "Rond Ø " + width + " mm"
              : width + " × " + height + " mm",
        }))
          this.$(`dialog [name="${name}"]`).value = value;
        return;
      }
      if (k === "printer") {
        this.pid = v;
        this.rollId = this.db.printers[v]?.roll || "default";
        this.roll = this.db.rolls[this.rollId];
        this.$("[name=roll]").value = this.rollId;
      }
      if (k === "roll") {
        this.rollId = v;
        this.roll = this.db.rolls[v];
      }
      if (k === "designRoll" && v) {
        this.snap();
        this.design.roll = { ...this.db.rolls[v] };
        this.paint();
      }
      if (k === "codeType") this.$("#wifi").hidden = v !== "wifi";
      if (["card", "cardFormat", "cardTheme", "cardLook"].includes(k))
        this.$("#yaml").textContent = this.deckYaml();
      if (k === "todo") {
        this.s.todo = v;
        await this.loadList();
      }
      if (k === "category") {
        this.$("#special").innerHTML = this.special(v, {});
      }
      if (k === "place" && this.page === "edit" && !this.s.row?.id) {
        this.$("[name=category]").value = this.catFor(v);
        this.$("#special").innerHTML = this.special(this.catFor(v), {});
      }
      if (["place", "cat", "mode"].includes(k) && this.page === "stock")
        this.listStock();
      if (["photo", "picture", "drawing"].includes(k) && e.target.files[0]) {
        const data = await this.image(
          e.target.files[0],
          k === "photo" ? 270 : 530,
        );
        if (k === "drawing") {
          this.drawn = data;
          const image = new Image();
          image.onload = () =>
            this.$("#draw")?.getContext("2d").drawImage(image, 0, 0, 600, 230);
          image.src = data;
        } else {
          this.photo = data;
          this.$("#photoState").textContent = "Image prête";
        }
      }
    }
    photoSpec(text, src, style = {}) {
      const r = this.roll,
        w = r.width - 2,
        h = r.height - 2,
        y = text ? Math.floor(h * 0.55) : h;
      return src
        ? {
            roll: r,
            layers: [
              {
                kind: "image",
                src,
                x: 1,
                y: 1,
                w,
                h: y,
                dither: style.dither ?? true,
                threshold: style.threshold || 150,
              },
              ...(text
                ? [
                    {
                      ...style,
                      kind: "text",
                      x: 1,
                      y: y + 1,
                      w,
                      h: h - y,
                      text,
                      align: "center",
                    },
                  ]
                : []),
            ],
          }
        : { ...style, roll: r, text };
    }
    async scan(code) {
      const apply = (value) => {
        let s = value.trim();
        if (code) {
          this.$("[name=barcode]").value = s;
          return;
        }
        try {
          const p = new URL(s).searchParams;
          for (const k of ["item", "place", "device", "message", "defi"])
            if (p.has(k)) {
              this.openLink(k, p.get(k));
              this.paint();
              return;
            }
        } catch {}
        const it = Object.values(this.db.items).find(
          (v) => v.barcode === s || v.id === s,
        );
        if (it) this.go("detail", { id: it.id });
        else if (this.db.places[s]) this.go("stock", { place: s });
        else if (s) this.go("edit", { row: { barcode: s } });
      };
      if (!("BarcodeDetector" in window) && code) {
        const s = prompt(
          "Saisir le code-barres (lecteur non disponible sur ce navigateur)",
        );
        if (s) apply(s);
        return;
      }
      this.file("image/*", async (f) => {
        let img = await createImageBitmap(f);
        let value;
        try {
          if ("BarcodeDetector" in window)
            value = (await new BarcodeDetector().detect(img))[0]?.rawValue;
        } catch {}
        if (!value) {
          await import("/clabel_ble_assets/jsqr.js");
          const c = document.createElement("canvas"),
            s = Math.min(1, 1500 / Math.max(img.width, img.height));
          c.width = img.width * s;
          c.height = img.height * s;
          const ctx = c.getContext("2d");
          ctx.drawImage(img, 0, 0, c.width, c.height);
          value = window.jsQR(
            ctx.getImageData(0, 0, c.width, c.height).data,
            c.width,
            c.height,
          )?.data;
        }
        img.close();
        if (!value) throw Error("Aucun code lisible.");
        apply(value);
      });
    }

    async command(action, el) {
      const [a, k] = action.split(":"),
        d = this.db,
        s = this.s,
        v = d?.items[s.id],
        f = this.$("main") ? this.form() : {},
        p = this.pref,
        ed = this.design,
        i = this.selected ?? 0;
      if (a === "gameToday") {
        this.db.today = await this.api("today");
        this.$('[name="gameDate"]').value = this.db.today;
        Object.assign(s, { variant: 0, day: undefined, answer: false });
        return this.showDaily();
      }
      if (a === "gameFresh" && this.game && !this.game.answer && !this.busy) {
        this.busy = true;
        const day = this.v("gameDate"),
          kind = this.v("gameKind"),
          qrMode = this.v("gameQr"),
          seq = this.dailySeq;
        try {
          const r = await this.api("fresh_game", {
            day,
            kind,
            qr_mode: qrMode,
            printer: this.game.printer,
            base: this.base,
          });
          if (seq === this.dailySeq && this.$("#dailyPreview")) {
            Object.assign(s, {
              variant: r.variant,
              day,
              kind,
              qrMode,
              answer: false,
            });
            await this.showDaily();
          }
          this.toast("Défi n° " + r.variant + " ajouté à la file");
        } finally {
          this.busy = false;
        }
        return;
      }
      if (a === "gameAnswer") {
        s.answer = !s.answer;
        return this.showDaily();
      }
      if (a === "gamePrint" && this.game && !this.game.answer && !this.busy) {
        const { printer, t } = this.game;
        this.busy = true;
        try {
          await this.api("enqueue", {
            module: "daily",
            printer,
            spec: t.spec,
            title: t.title,
          });
          this.toast("Défi ajouté à la file");
        } finally {
          this.busy = false;
        }
        return;
      }
      if (a === "planDaily")
        return this.save(
          "daily_settings",
          {
            mode: f.gameMode,
            time: f.planTime,
            kind: f.planKind,
            qr_mode: f.planQr,
            printer: f.planPrinter,
            days: [0, 1, 2, 3, 4, 5, 6].filter((i) => f["dow" + i]),
            base: this.base,
          },
          "daily",
          {},
        );
      if (a === "menu")
        return this.dispatchEvent(
          new CustomEvent("hass-toggle-menu", {
            bubbles: true,
            composed: true,
          }),
        );
      if (a === "reload") {
        this.ready = false;
        return this.init();
      }
      if (a === "go") {
        if (k === "stock" && this.cfg.place)
          return this.go(k, { place: this.cfg.place });
        if (!this.emb && location.search)
          history.replaceState(null, "", location.pathname);
        return this.go(k);
      }
      if (a === "close") return this.$("dialog").close();
      if (a === "refresh") {
        await this.sync();
        this.paint();
        return;
      }
      if (a === "new") return this.go("edit", { place: s.place, cat: s.cat });
      if (a === "item") return this.go("detail", { id: k });
      if (a === "edit" || a === "duplicate")
        return this.go("edit", {
          row: a === "edit" ? v : { ...v, id: "", qty: v.qty || 1 },
        });
      if (a === "scan" || a === "scanCode") return this.scan(a === "scanCode");
      if (a === "addPlace") return this.save("place", { name: f.placeName });
      if (a === "place") return this.go("stock", { place: k });
      if (a === "rename") {
        let name = prompt("Nom du lieu", d.places[k]);
        if (name) return this.save("place", { id: k, name });
        return;
      }
      if (a === "placeqr")
        return this.proof(
          {
            text: d.places[k],
            qr: this.base + "/labelhub?place=" + k,
            roll: this.roll,
          },
          "stock",
          d.places[k],
        );
      if (a === "delPlace" && confirm("Supprimer ce lieu vide ?"))
        return this.save("delete", { id: k, table: "places" });
      if (a === "saveItem" || a === "savePrint") {
        const detail = Object.fromEntries(
          (details[f.category] || []).map((t, j) => [t, f["extra" + j]]),
        );
        const r = await this.save(
          "save",
          {
            ...this.opts(),
            ...f,
            photo: this.photo || s.row?.photo || "",
            details: JSON.stringify(detail),
            id: s.row?.id || "",
            version: s.row?.id ? s.row.version : undefined,
            print_label: a === "savePrint",
          },
          "stock",
          { place: f.place },
        );
        return;
      }
      if (a === "itemPrint") {
        const text = [
          v.name,
          v.weight,
          ...["freeze", "dlc", "target"]
            .filter((t) => v[t])
            .map(
              (t) =>
                ({ freeze: "Cong.", dlc: "DLC", target: "Cible" })[t] +
                " " +
                nice(v[t]).slice(0, -4) +
                v[t].slice(2, 4),
            ),
          d.places[v.place],
        ]
          .filter(Boolean)
          .join("\n");
        return this.proof(
          {
            text,
            qr: this.base + "/labelhub?item=" + v.id,
            style: "Bold",
            roll: this.roll,
          },
          "stock",
          v.name,
        );
      }
      if (
        ["take", "add", "consume", "discard", "move", "undoItem"].includes(a)
      ) {
        if (
          !confirm(
            `${v.name} · ${{ take: "Retirer " + f.amount, add: "Ajouter " + f.amount, consume: "Tout consommer", discard: "Jeter tout le stock", move: "Déplacer vers " + d.places[f.newPlace], undoItem: "Annuler le dernier changement" }[a]} ?`,
          )
        )
          return;
        return this.save(a === "undoItem" ? "undo" : a, {
          id: v.id,
          version: v.version,
          amount: f.amount,
          place: f.newPlace,
        });
      }
      if (a === "toList") return this.go("shopping", { text: v.name });
      if (a === "inventory" || a === "ticket") {
        const lines =
          a === "ticket"
            ? (this.todos || [])
                .filter((v, j) => f["todo" + j])
                .map((t) => "[ ] " + t.summary)
            : this.filtered.map((t) => t.qty + " " + t.unit + " " + t.name);
        if (!lines.length) throw Error("Sélection vide");
        const n = Math.max(1, Math.floor((this.roll.height - 2) / 4)),
          total = Math.ceil(lines.length / n);
        if (
          !confirm(
            "Imprimer " +
              total +
              " ticket(s) sur le rouleau " +
              this.roll.name +
              " ?",
          )
        )
          return;
        const specs = [];
        for (let j = 0; j < lines.length; j += n) {
          let part = lines.slice(j, j + n);
          specs.push({
            text: part.join("\n"),
            roll:
              this.roll.shape === "continuous"
                ? { ...this.roll, height: Math.max(10, part.length * 4 + 2) }
                : this.roll,
          });
        }
        return this.save(
          "batch",
          {
            ...this.opts(),
            specs,
            title: a === "ticket" ? "Courses" : "Inventaire",
            module: a === "ticket" ? "shopping" : "stock",
          },
          this.emb
            ? this.cfg.module || "home"
            : this.visible.includes("queue")
              ? "queue"
              : "home",
          {},
        );
      }
      if (a === "csv") {
        const table = [
          "name",
          "qty",
          "unit",
          "place",
          "category",
          "threshold",
          "freeze",
          "dlc",
          "target",
          "barcode",
          "price",
          "notes",
        ];
        const cell = (x) =>
          '"' +
          String(x ?? "")
            .replace(/^[=+@-]/, "'$&")
            .replaceAll('"', '""') +
          '"';
        return this.download(
          "stock.csv",
          "\ufeff" +
            [
              table.join(";"),
              ...this.filtered.map((row) =>
                table.map((t) => cell(row[t])).join(";"),
              ),
            ].join("\r\n"),
          "text/csv",
        );
      }
      if (a === "csvImport")
        return this.file(".csv", async (file) => {
          if (file.size > 500000) throw Error("CSV supérieur à 500 Ko");
          if (confirm("Ajouter les lignes de ce fichier sans dédoublonnage ?"))
            await this.save("import", { csv: await file.text() });
        });
      if (a === "export")
        return this.download(
          "LabelHub-stock.json",
          JSON.stringify({ places: d.places, items: d.items }, null, 2),
        );
      if (a === "pinFilter" || a === "pinTodo")
        return this.save("prefs", {
          ...p,
          filters: {
            ...p.filters,
            ...(a === "pinTodo" ? { todo: f.todo } : { place: f.place }),
          },
        });
      if (a === "clear") {
        this.drawn = null;
        this.$("#draw").getContext("2d").clearRect(0, 0, 600, 230);
        return;
      }
      if (a === "msg" || a === "msgPrint") {
        const due = f.date ? Math.floor(Date.parse(f.date) / 1000) : 0;
        const data = {
          text: f.text || (this.drawn ? "Dessin" : ""),
          to: f.to,
          due,
          drawing: this.drawn || "",
          print_label: a === "msgPrint",
        };
        if (a === "msg") return this.save("message", data, "messages", {});
        return this.proof(
          this.photoSpec(f.text + "\n— " + this.h.user.name, this.drawn),
          "messages",
          "Message",
          "message",
          data,
        );
      }
      if (a === "read") return this.save("read", { id: k });
      if (a === "reply")
        return this.go("messages", {
          to: d.messages.find((m) => m.id === k).sender,
        });
      if (
        a === "delMsg" &&
        confirm(
          "Supprimer ce message ? Annulez séparément les impressions programmées.",
        )
      )
        return this.save("delete", { id: k, table: "messages" });
      if (a === "remsg") {
        const m = d.messages.find((m) => m.id === k);
        return this.proof(
          this.photoSpec(m.text + "\n— " + m.sender, m.drawing),
          "messages",
          "Message",
        );
      }
      if (a === "printProof")
        return this.proof(
          this.photoSpec(f.text, this.photo, f),
          "print",
          "Texte libre",
        );
      if (
        a === "native" &&
        confirm("Envoyer le texte simple sans image ni mise en page ?")
      )
        return this.save(
          "enqueue",
          {
            ...this.opts(),
            spec: { native: true, text: f.text },
            title: "Texte simple",
          },
          this.emb
            ? this.cfg.module || "home"
            : this.visible.includes("queue")
              ? "queue"
              : "home",
          {},
        );
      if (a === "codeProof") {
        const safe = (x) => x.replace(/[\\;,:"]/g, "\\$&");
        let qr = f.value,
          roll = this.roll;
        if (f.codeType === "wifi")
          qr = `WIFI:T:WPA;S:${safe(qr)};P:${safe(f.password)};;`;
        if (f.codeType === "gps") qr = "geo:" + qr;
        if (f.codeType === "phone") qr = "tel:" + qr;
        const spec =
          f.codeType === "barcode"
            ? {
                roll,
                layers: [
                  {
                    x: 1,
                    y: 1,
                    w: roll.width - 2,
                    h: roll.height - 7,
                    kind: "barcode",
                    text: qr,
                  },
                  {
                    x: 1,
                    y: roll.height - 6,
                    w: roll.width - 2,
                    h: 5,
                    text: f.text || qr,
                    align: "center",
                  },
                ],
              }
            : { text: f.text, qr, roll };
        return this.proof(spec, "qr", "Code");
      }
      if (a === "confirmPrint" || a === "draft") {
        const req = this.request;
        return this.save(
          a === "draft" ? "suggest" : req.action,
          req.data,
          this.emb
            ? this.cfg.module || "home"
            : this.visible.includes("queue")
              ? "queue"
              : "home",
          {},
        );
      }
      if (a === "addTodo") {
        if (!f.todo || !f.newTodo.trim())
          throw Error("Sélectionnez une liste et un article");
        await this.h.callService(
          "todo",
          "add_item",
          { item: f.newTodo },
          { entity_id: f.todo },
        );
        this.go("shopping", { todo: f.todo });
        return;
      }
      if (["allTodo", "noneTodo"].includes(a)) {
        this.shadowRoot
          .querySelectorAll("#shoppingList input")
          .forEach((e) => (e.checked = a === "allTodo"));
        return;
      }
      if (a === "dev") return this.go("devices", { id: k });
      if (a === "service")
        return this.save("maintenance", {
          id: s.id,
          text: f.operation,
          next: f.next,
        });
      if (a === "devQR") {
        const dev = this.h.devices[s.id],
          name = dev.name_by_user || dev.name;
        return this.proof(
          {
            text: [name, dev.model, this.h.areas?.[dev.area_id]?.name]
              .filter(Boolean)
              .join("\n"),
            qr: this.base + "/labelhub?device=" + dev.id,
            roll: this.roll,
          },
          "devices",
          name,
        );
      }
      if (a === "proof") {
        let png = await this.api("proof", { id: k });
        return this.dialog(
          "Étiquette",
          png
            ? `<div class="board"><img class="proof" src="data:image/png;base64,${png}"></div>`
            : "Mode texte simple · aperçu indisponible",
        );
      }
      if (
        ["copy", "retry", "cancel", "delete"].includes(a) &&
        confirm(
          ["copy", "retry"].includes(a)
            ? "Vérifiez le papier. Confirmer un nouvel envoi ?"
            : "Confirmer cette action ?",
        )
      )
        return this.save("job", { id: k, action: a });
      if (a === "boardNew") return this.go("edit", { place: k });
      if (a === "boardMsg")
        return this.go("messages", {
          to: this.custom.find((b) => b.id === this.page)?.to,
        });
      if (a === "boardEdit") {
        const b = this.custom.find((x) => x.id === k) || {
          name: "",
          modules: ["stock", "messages"],
        };
        return this.dialog(
          "Ma page",
          field("boardName", "Nom de la page", b.name) +
            sel(
              "boardPlace",
              "Stock à afficher",
              { "": "Tous les lieux", ...d.places },
              b.place,
            ) +
            field("boardTo", "Destinataire favori", b.to) +
            this.order
              .map((m) =>
                check("board" + m, pages[m][0], b.modules.includes(m)),
              )
              .join("") +
            ok("boardSave:" + (k || ""), "Enregistrer") +
            (k
              ? btn("boardRemove:" + k, "Supprimer la page", "", "danger")
              : ""),
        );
      }
      if (a === "boardSave" || a === "boardRemove") {
        const x = this.form("dialog"),
          id = k || "b" + Date.now(),
          boards = this.custom.filter((b) => b.id !== id);
        if (a === "boardSave") {
          const mods = this.order.filter((m) => x["board" + m]);
          if (!x.boardName.trim() || !mods.length)
            throw Error("Indiquez un nom et au moins un module.");
          boards.push({
            id,
            name: x.boardName.trim(),
            place: x.boardPlace,
            to: x.boardTo,
            modules: mods,
          });
        } else if (!confirm("Supprimer uniquement cette page ?")) return;
        return this.save(
          "prefs",
          { ...p, boards },
          a === "boardSave" ? id : "settings",
          {},
        );
      }
      if (a === "up" || a === "down") {
        const n = el.closest("[data-mod]");
        if (a === "up") n.previousElementSibling?.before(n);
        else n.nextElementSibling?.after(n);
        return;
      }
      if (a === "allModules")
        return this.save(
          "prefs",
          {
            ...p,
            hidden: [],
            sections: [],
            favorites: this.order,
            start: "home",
          },
          "home",
          {},
        );
      if (a === "presetStock" || a === "presetMsg") {
        const q =
          a === "presetStock"
            ? ["stock", "shopping", "queue"]
            : ["messages", "print", "queue"];
        if (!d.modules.includes(q[0]))
          throw Error("Activez cette fonction pour le foyer.");
        return this.save(
          "prefs",
          {
            ...p,
            start: q[0],
            hidden: this.order.filter((key) => !q.includes(key)),
            order: [...q, ...this.order.filter((t) => !q.includes(t))],
            favorites: q,
          },
          q[0],
          {},
        );
      }
      if (a === "savePref") {
        const order = [...this.shadowRoot.querySelectorAll("[data-mod]")].map(
            (e) => e.dataset.mod,
          ),
          hidden = order.filter((x) => !f["vis" + x]);
        return this.save("prefs", {
          ...p,
          start: hidden.includes(f.start) ? "home" : f.start,
          order,
          hidden,
          favorites: order.filter((x) => f["fav" + x]),
          sections: Object.keys(blocks).filter((x) => !f["show" + x]),
          welcome: f.welcome,
          compact: f.compact,
          printer: f.defaultPrinter,
          defaultPlace: f.defaultPlace,
        });
      }
      if (a === "saveSettings") {
        if (
          f.share &&
          d.admins_only &&
          !confirm(
            "Chaque compte Home Assistant pourra consulter et modifier le stock, lire les messages et lancer des impressions. Continuer ?",
          )
        )
          return;
        return this.save("settings", {
          ...f,
          admins_only: !f.share,
          modules: Object.keys(pages).filter((x) => f["mod" + x]),
        });
      }
      if (a === "single") {
        const job = d.jobs.find((j) => j.id === k);
        if (
          !this.busy &&
          job &&
          confirm(
            "Envoyer seulement cette étiquette et laisser la file en pause ?",
          )
        )
          return this.save("single", { id: k, printer: job.printer });
        return;
      }
      if (["pause", "resume", "now"].includes(a)) {
        if (
          !this.busy &&
          (a === "pause" ||
            confirm(
              "Toutes les étiquettes en attente pourront partir. Continuer ?",
            ))
        )
          return this.save("spool", { id: k, action: a });
        return;
      }
      if (a === "configure") {
        const routes = await this.api("routes");
        const c = d.printers[k] || {};
        return this.dialog(
          d.devices[k].title,
          sel(
            "route",
            "Connexion Bluetooth",
            {
              ...routes,
              ...(c.route && !routes[c.route]
                ? { [c.route]: "Indisponible · " + c.route }
                : {}),
            },
            c.route || "auto",
          ) +
            "<small>Changer de connexion suspend la file. Les relais ESPHome actifs apparaissent ici. Le réglage BlueZ concerne le Bluetooth local.</small>" +
            sel("rollKey", "Rouleau utilisé", names(d.rolls), c.roll) +
            check("prefer", "Privilégier le BLE local (BlueZ)", c.prefer) +
            check(
              "auto",
              "Réessayer les échecs avant envoi jusqu’à expiration",
              c.auto,
            ) +
            field(
              "total",
              "Capacité du rouleau (0 pour ignorer)",
              c.total || 0,
              "number",
            ) +
            field(
              "remaining",
              "Quantité restante",
              c.remaining || 0,
              "number",
            ) +
            ok("deviceSave:" + k, "Enregistrer"),
        );
      }
      if (a === "deviceSave") {
        const x = this.form("dialog");
        this.rollId = x.rollKey;
        return this.save("device_settings", { ...x, id: k, roll: x.rollKey });
      }
      if (a === "rollEdit") {
        const r = d.rolls[k] || {};
        return this.dialog(
          "Format",
          sel(
            "paperPreset",
            "Dimensions rapides",
            {
              "": "Personnalisées",
              "50-30-rect": "50 × 30 · Jeux et QR",
              "40-30-rect": "40 × 30 · Placard",
              "30-20-rect": "30 × 20 · Petits objets",
              "50-50-rect": "50 × 50 · Grandes étiquettes",
              "40-40-round": "Rond Ø 40 · Bocaux",
            },
            "",
          ) +
            '<p class="hint">CT221B · 203 dpi. Choisir du thermique direct prédécoupé avec espace entre les étiquettes. Vérifier la largeur du support, le diamètre du rouleau et son espacement réel. Le papier continu est déconseillé.</p>' +
            field("name", "Nom", r.name) +
            sel(
              "shape",
              "Forme",
              {
                rect: "Rectangle",
                round: "Ronde",
                oval: "Ovale",
                ...(r.shape === "continuous"
                  ? {
                      continuous:
                        "Ancien format continu · non pris en charge par la CT221B",
                    }
                  : {}),
              },
              r.shape,
            ) +
            `<div class="two">${field("width", "Largeur (20–50 mm)", r.width || 50, "number")}${field("height", "Hauteur (10–160 mm)", r.height || 30, "number")}${field("gap", "Espacement (mm)", r.gap ?? 2, "number")}${field("margin", "Marge auto (mm)", r.margin ?? 1, "number")}${field("dx", "Décalage X (points)", r.dx || 0, "number")}${field("dy", "Décalage Y (points)", r.dy || 0, "number")}</div>` +
            check("flip", "Rotation de 180°", r.flip) +
            ok("rollSave:" + (k || ""), "Enregistrer") +
            (k && k !== "default" ? btn("rollDel:" + k, "Supprimer") : ""),
        );
      }
      if (a === "rollSave")
        return this.save("roll", { ...this.form("dialog"), id: k });
      if (a === "rollDel" && confirm("Supprimer ce format ?"))
        return this.save("delete", { id: k, table: "rolls" });
      if (a === "blank" || a === "loadModel") {
        if (a === "loadModel" && !f.model)
          throw Error("Sélectionnez un modèle");
        this.design =
          a === "blank" ? null : structuredClone(d.templates[f.model]);
        this.undo = [];
        this.redo = [];
        this.selected = 0;
        this.paint();
        return;
      }
      if (a === "layer") {
        const add = (src) => {
          this.snap();
          let w = +ed.roll.width - 2,
            h = +ed.roll.height - 2,
            n = Math.min(w, h, 22);
          ed.layers.push({
            kind: k,
            x: 1,
            y: 1,
            w: ["qr", "circle"].includes(k) ? n : w,
            h:
              k === "text"
                ? Math.min(7, h)
                : k === "line"
                  ? 1
                  : k === "barcode"
                    ? Math.min(10, h)
                    : ["qr", "circle"].includes(k)
                      ? n
                      : h,
            text:
              k === "text"
                ? "Votre texte"
                : k === "barcode"
                  ? "123456"
                  : "LabelHub",
            src,
            angle: 0,
            size: 36,
            dither: true,
          });
          this.selected = ed.layers.length - 1;
          this.paint();
        };
        return k === "image"
          ? this.file("image/*", async (file) => add(await this.image(file)))
          : add();
      }
      if (a === "select") {
        this.selected = +k;
        this.paint();
        return;
      }
      if (["undo", "redo"].includes(a)) {
        let stack = a === "undo" ? this.undo : this.redo;
        if (!stack.length) return;
        (a === "undo" ? this.redo : this.undo).push(JSON.stringify(ed));
        this.design = JSON.parse(stack.pop());
        this.selected = 0;
        this.paint();
        return;
      }
      if (
        ["raise", "lower", "removeLayer", "cloneLayer", "center"].includes(a)
      ) {
        this.snap();
        const l = ed.layers[i];
        if (a === "center") {
          l.x = (ed.roll.width - l.w) / 2;
          l.y = (ed.roll.height - l.h) / 2;
        } else if (a === "cloneLayer") {
          ed.layers.push({ ...l });
          this.selected = ed.layers.length - 1;
        } else {
          ed.layers.splice(i, 1);
          if (a !== "removeLayer") {
            this.selected = Math.max(
              0,
              Math.min(ed.layers.length, i + (a === "raise" ? 1 : -1)),
            );
            ed.layers.splice(this.selected, 0, l);
          } else this.selected = 0;
        }
        this.paint();
        return;
      }
      if (a === "saveModel" || a === "saveCopy") {
        const r = await this.save("save_template", {
          ...ed,
          id: a === "saveCopy" ? "" : ed.id,
        });
        ed.id = r.id;
        this.paint();
        return;
      }
      if (a === "importModel")
        return this.file(".json", async (file) => {
          if (file.size > 750000) throw Error("Fichier trop volumineux");
          const x = JSON.parse(await file.text());
          delete x.id;
          if (!x.roll || !Array.isArray(x.layers))
            throw Error("Modèle invalide");
          await this.api("preview", x);
          this.design = x;
          this.selected = 0;
          this.go("studio");
        });
      if (a === "exportModel")
        return this.download("modele-labelhub.json", JSON.stringify(ed));
      if (a === "delModel" && f.model && confirm("Supprimer ce modèle ?")) {
        this.design = null;
        return this.save("delete", { table: "templates", id: f.model });
      }
      if (["use", "useModel", "proofModel"].includes(a)) {
        this.t = a === "proofModel" ? ed : d.templates[k || f.model];
        if (!this.t) throw Error("Choisissez un modèle");
        const vals = this.values(this.t);
        this.keys = Object.keys(vals).filter((x) =>
          this.t.layers.some((l) => l.text?.includes(x)),
        );
        this.dialog(
          "Remplir le modèle",
          this.keys.map((x, j) => field("var" + j, x, vals[x])).join("") +
            field("n", "Exemplaires", 1, "number") +
            ok("applyModel", "Voir le résultat"),
        );
        return;
      }
      if (a === "applyModel") {
        const x = this.form("dialog");
        let t = this.filled(
          this.t,
          Object.fromEntries(this.keys.map((key, j) => [key, x["var" + j]])),
        );
        return this.proof(t, "studio", t.name, "enqueue", { copies: +x.n });
      }
    }
  }
  customElements.define("labelhub-panel", Hub);
  customElements.define("labelhub-card", class extends Hub {});
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "labelhub-card",
    name: "LabelHub",
    description: "Un module ou votre accueil personnalisé",
  });
  const formats = {
    compact: "Compact",
    normal: "Normal",
    wide: "Large",
    tall: "Haut",
    strip: "Bandeau",
  };
  const themes = {
    marine: "Bleu marine",
    black: "Noir graphite",
    rose: "Rose poudré",
    forest: "Forêt",
    plum: "Prune",
    paper: "Papier clair",
    ha: "Home Assistant",
  };
  const looks = { soft: "Arrondi", line: "Minimal", frame: "Encadré" };
  const qrModes = {
    text: "Solution en texte · hors ligne",
    link: "Correction dans Home Assistant",
  };
  const games = {
    mix: "En alternance",
    s: "Sudoku 6 × 6",
    g: "Sudoku 9 × 9",
    m: "Labyrinthe",
    c: "Mots croisés 5 × 5",
    x: "Mots croisés 9 × 9",
    w: "Mots mêlés 7 × 7",
    f: "Mots mêlés 9 × 9",
    q: "Question de logique",
  };
  const extras = {
    love: ["messages", "Entre nous", "heart-outline", "rose"],
    sudoku: ["daily", "Sudoku", "grid", "marine", "s"],
    crossword: ["daily", "Mots croisés", "grid", "marine", "c"],
    wordsearch: [
      "daily",
      "Mots mêlés",
      "format-letter-case-upper",
      "forest",
      "w",
    ],
    printer: ["queue", "Imprimante", "printer-outline", "black"],
    maze: ["daily", "Labyrinthe", "routes", "forest", "m"],
    logic: ["daily", "Question du jour", "lightbulb-outline", "plum", "q"],
  };
  const catalog = {
    ...Object.fromEntries(
      Object.entries(pages).map(([k, [t, i]]) => [k, [k, t, i, "marine"]]),
    ),
    ...extras,
  };
  function preset(k) {
    const [module, title, , theme, game] = catalog[k];
    return {
      module,
      title,
      theme,
      format: "normal",
      look: "soft",
      game: game || "mix",
    };
  }
  const choice = (obj, v, f) => (Object.hasOwn(obj, v) ? v : f);
  class Deck extends Hub {
    static getStubConfig() {
      return preset(this.key);
    }
    static getConfigElement() {
      const editor = document.createElement("labelhub-visual-editor");
      editor.key = this.key;
      return editor;
    }
    setConfig(c) {
      this.key = this.constructor.key;
      const def = preset(this.key);
      this.s = {};
      const cfg = {
        ...def,
        ...c,
        module: def.module,
        format: choice(formats, c.format, "normal"),
        theme: choice(themes, c.theme, def.theme),
        look: choice(looks, c.look, "soft"),
      };
      this.pid = cfg.printer || "";
      if (this.db) this.syncPrinter(cfg);
      super.setConfig(cfg);
    }
    syncPrinter(c) {
      this.pid = this.db.devices[c.printer]
        ? c.printer
        : this.db.devices[this.pid]
          ? this.pid
          : Object.keys(this.db.devices)[0] || "";
      this.rollId = this.db.printers[this.pid]?.roll || "default";
      this.roll = this.db.rolls[this.rollId] || this.db.rolls.default;
    }
    getCardSize() {
      return (
        { compact: 3, normal: 6, wide: 5, tall: 9, strip: 3 }[
          this.cfg.format
        ] || 5
      );
    }
    getGridOptions() {
      return {
        columns:
          { compact: 6, tall: 6, normal: 9, wide: 12, strip: 12 }[
            this.cfg.format
          ] || 12,
        min_columns: 3,
      };
    }
    get quick() {
      return this.page === this.cfg.module && !this.s.full && !this.s.id;
    }
    get limit() {
      return Math.min(
        20,
        Math.max(
          1,
          parseInt(this.cfg.limit) ||
            { compact: 2, strip: 1, normal: 4, wide: 5, tall: 8 }[
              this.cfg.format
            ],
        ),
      );
    }
    get tiny() {
      return ["compact", "strip"].includes(this.cfg.format);
    }
    paint() {
      if (!this.db || !this.$(".host")) return;
      const c = this.cfg;
      this.$(".host").className =
        `host deck theme-${c.theme} format-${c.format} look-${c.look}`;
      if (c.place && this.page === "stock" && !this.s.place)
        this.s.place = c.place;
      super.paint();
    }
    toolbar() {
      const c = this.cfg,
        full = !this.quick;
      return `<div class="deckhead"><i>${icon(catalog[this.key][2])}</i><strong>${esc(c.title || catalog[this.key][1])}</strong>
  ${!this.tiny ? btn("refresh", "", "refresh", "bare") : ""}<button type="button" class="bare" aria-label="${full ? "Retour à la carte" : "Ouvrir le module"}" title="${full ? "Retour à la carte" : "Ouvrir le module"}" data-a="${full ? "deckBack" : "deckOpen"}">${icon(full ? "arrow-left" : "arrow-expand")}</button></div>`;
    }
    async poll() {
      if (!this.quick) return super.poll();
      if (
        document.hidden ||
        this.busy ||
        this.$("dialog")?.open ||
        !this.isConnected
      )
        return;
      const page = this.page;
      if (page === "daily") return super.poll();
      if (["settings", "qr", "print", "shopping", "devices"].includes(page))
        return;
      if (page !== "queue" && (await this.api("revision")) === this.db.revision)
        return;
      const db = await this.api("view");
      if (
        page !== this.page ||
        !this.quick ||
        this.busy ||
        this.$("dialog").open
      )
        return;
      const changed =
        this.db.modules.includes(page) !== db.modules.includes(page);
      this.db = db;
      if (changed) {
        this.paint();
        return;
      }
      if (page === "messages") {
        const el = this.$("#notes");
        if (el) el.innerHTML = this.notes();
      } else this.paint();
    }
    notes() {
      const rows = this.db.messages.slice(0, this.limit);
      return (
        rows
          .map(
            (m) =>
              `<article class="note"><small>${esc(m.sender)} → ${esc(m.to)} · ${date(m.due || m.at)}</small><p>${esc(m.text)}</p>${m.drawing?.startsWith("data:image/") ? `<img src="${esc(m.drawing)}" alt="Dessin ou photo">` : ""}<div class="row">${btn("reply:" + m.id, "Répondre", "reply-outline", "chip")}${btn("read:" + m.id, m.read.includes(this.h.user.name) ? "Déjà lu" : "Lu", "check", "chip")}${btn("remsg:" + m.id, "", "printer-outline", "chip")}</div></article>`,
          )
          .join("") || `<p class="hint">Aucun mot pour le moment.</p>`
      );
    }
    viewCard() {
      const c = this.cfg,
        d = this.db,
        tiny = this.tiny,
        limit = this.limit;
      let left = "",
        right = "";
      switch (this.page) {
        case "home":
          left = `<div class="jump">${this.visible.map((k) => btn("go:" + k, pages[k][0], pages[k][1])).join("")}</div>`;
          if (!tiny) right = this.printerInfo();
          break;
        case "stock": {
          const place = c.place || this.s.place;
          const rows = Object.values(d.items)
            .filter((v) => v.qty > 0 && (!place || v.place === place))
            .sort(
              (a, b) =>
                Number(!!this.warn(b)) - Number(!!this.warn(a)) ||
                (a.dlc || "9999").localeCompare(b.dlc || "9999") ||
                a.name.localeCompare(b.name, "fr"),
            );
          left = `<div class="meter"><b>${rows.length}</b> référence${rows.length > 1 ? "s" : ""} en stock</div><div class="row">${ok("new", "Ajouter", "plus")}${btn("scan", "Scanner", "qrcode-scan")}</div>`;
          right =
            rows
              .slice(0, limit)
              .map(
                (v) =>
                  `<div class="stockline"><button data-a="item:${esc(v.id)}"><span>${esc(v.name)}<small>${esc(this.warn(v) || nice(v.dlc) || d.places[v.place])}</small></span><b>${esc(v.qty)} ${esc(v.unit)}</b></button><button class="chip" data-a="quickTake:${esc(v.id)}" aria-label="Retirer une unité de ${esc(v.name)}">${icon("minus")}</button></div>`,
              )
              .join("") || '<p class="hint">Aucun produit ici.</p>';
          if (rows.length > limit)
            right += btn(
              "deckOpen",
              "Voir les " + rows.length + " références",
              "chevron-right",
              "bare chip",
            );
          break;
        }
        case "messages":
          left =
            field("to", "Pour", this.s.to || c.recipient || "Foyer") +
            area("text", this.key === "love" ? "Ton petit mot" : "Message") +
            (this.key === "love"
              ? `<div class="row affection">${btn("tender:0", "Je t’aime", "heart-outline", "chip")}${btn("tender:1", "Bisous", "", "chip")}${btn("tender:2", "Café ?", "", "chip")}</div>`
              : "") +
            `<div class="row">${ok("msg", "Envoyer", this.key === "love" ? "heart-outline" : "send-outline")}${btn("msgPrint", "Imprimer et publier", "printer-outline")}</div><small>Visible par le foyer autorisé.</small>`;
          right = `<div id="notes">${this.notes()}</div>`;
          break;
        case "daily":
          left =
            sel("gameKind", "Jeu", games, this.s.kind || c.game) +
            field("gameDate", "Date", this.s.day || d.today, "date") +
            sel("gameQr", "Contenu du QR", qrModes, this.s.qrMode || "text") +
            sel(
              "gamePrinter",
              "Imprimante",
              this.pid ? names(d.devices) : { "": "Aucune" },
              this.pid,
            );
          if (tiny)
            left = `<details><summary>Choisir le jeu et la date</summary>${left}</details>`;
          right =
            '<div id="dailyPreview" aria-live="polite">Préparation…</div>';
          break;
        case "print":
          left = area("text", "Texte à imprimer", c.text || "");
          right = `<div class="row">${ok("printProof", "Aperçu", "eye-outline")}${btn("native", "Texte simple", "printer")}</div>`;
          break;
        case "qr":
          left = area("value", "Texte ou lien", c.text || "");
          right =
            field("text", "Légende") + ok("codeProof", "Aperçu QR", "qrcode");
          break;
        case "shopping":
          left =
            sel(
              "todo",
              "Liste",
              this.todoOptions(),
              this.s.todo || c.todo || this.pref.filters?.todo,
            ) +
            field("newTodo", "Nouvel article") +
            btn("addTodo", "Ajouter", "plus");
          right =
            '<div id="shoppingList" class="scroller"></div>' +
            ok("ticket", "Imprimer la sélection", "printer");
          break;
        case "queue":
          if (this.key === "printer") {
            left = this.printerInfo(true);
            break;
          }
          left = this.printerInfo();
          right = `<div class="scroller">${this.jobs(false)}</div>`;
          break;
        case "devices":
          left = field("devSearch", "Nom, modèle ou pièce");
          right = '<div id="devList" class="scroller"></div>';
          break;
        case "studio":
          left = `<div class="jump">${map(d.templates, (id, t) => btn("use:" + id, t.name, "label-outline")) || empty("Aucun modèle enregistré.")}</div>`;
          right = btn("deckOpen", "Ouvrir le studio", "vector-square");
          break;
        case "history":
          left = `<h3>Impressions</h3><div class="scroller">${this.jobs(true)}</div>`;
          right = `<h3>Stock</h3><div class="scroller">${this.events()}</div>`;
          break;
        case "settings":
          left = btn("deckOpen", "Personnaliser LabelHub", "tune");
          right = this.printerInfo();
          break;
      }
      return `<div class="deckgrid"><div>${left}</div><div>${right}</div></div>`;
    }
    async command(action, el) {
      if (action.startsWith("tender:")) {
        const area = this.$("[name=text]");
        area.value +=
          (area.value ? " " : "") +
          ["Je t’aime fort !", "Plein de bisous !", "Un café tous les deux ?"][
            Number(action.split(":")[1])
          ];
        area.focus();
        return;
      }
      if (action === "deckBack") return this.go(this.cfg.module);
      if (action === "deckOpen")
        return this.go(this.cfg.module, { full: true, place: this.cfg.place });
      if (action.startsWith("quickTake:")) {
        const v = this.db.items[action.slice(10)];
        if (!v || v.qty <= 0) return;
        const amount = Math.min(v.qty, 1);
        if (confirm(`Retirer ${amount} ${v.unit} de « ${v.name} » ?`))
          return this.save(
            "take",
            { id: v.id, version: v.version, amount },
            "stock",
            {},
          );
        return;
      }
      if (action.startsWith("reply:") && this.quick) {
        const m = this.db.messages.find((m) => m.id === action.slice(6));
        if (m) {
          this.$("[name=to]").value = m.sender;
          this.$("[name=text]").focus();
        }
        return;
      }
      if (action.startsWith("read:") && this.quick) {
        await this.api("read", { id: action.slice(5) });
        await this.poll();
        return;
      }
      return super.command(action, el);
    }
  }
  class VisualEditor extends HTMLElement {
    constructor() {
      super();
      this.attachShadow({ mode: "open" });
      this.shadowRoot.addEventListener("change", (e) => {
        const f = e.target;
        if (!f.name) return;
        const config = {
          ...this.config,
          [f.name]:
            f.name === "limit"
              ? Math.max(1, Math.min(20, Number(f.value) || 1))
              : f.value,
        };
        if (!f.value) delete config[f.name];
        this.config = config;
        this.dispatchEvent(
          new CustomEvent("config-changed", {
            detail: { config },
            bubbles: true,
            composed: true,
          }),
        );
      });
    }
    set hass(h) {
      this.h = h;
      if (!this.loading) {
        this.loading = true;
        h.callWS({ type: "clabel_ble/hub", op: "view", data: {} })
          .then((d) => {
            this.db = d;
            this.render();
          })
          .catch(() => {});
      }
    }
    setConfig(c) {
      this.config = c;
      this.render();
    }
    render() {
      if (!this.config) return;
      const k = this.key || this.config.type.split("labelhub-")[1],
        c = { ...preset(k), ...this.config },
        m = catalog[k][0];
      this.shadowRoot.innerHTML = `<style>:host{display:block;color:var(--primary-text-color);font:14px/1.45 system-ui}label{display:grid;gap:6px;min-width:0;margin:12px 0}input,select{box-sizing:border-box;width:100%;min-height:44px;background:var(--card-background-color,#142236);color:inherit;border:1px solid var(--divider-color,#567);padding:10px;border-radius:10px;font:inherit}p{color:var(--secondary-text-color)} </style>
  ${field("title", "Titre", c.title)}${sel("format", "Format", formats, c.format)}${sel("theme", "Thème", themes, c.theme)}${sel("look", "Finition", looks, c.look)}
  ${["stock", "messages"].includes(m) ? field("limit", "Lignes visibles · automatique si vide", c.limit || "", "number", 'min="1" max="20"') : ""}
  ${m === "stock" ? sel("place", "Emplacement", { "": "Tous les emplacements", ...this.db?.places }, c.place) : ""}
  ${m === "messages" ? field("recipient", "Destinataire par défaut", c.recipient || "Foyer") + "<p>Les messages restent visibles par les membres du foyer autorisés.</p>" : ""}
  ${m === "daily" ? sel("game", "Jeu initial", games, c.game) : ""}
  ${
    m === "shopping"
      ? sel(
          "todo",
          "Liste de courses",
          {
            "": "Par défaut",
            ...Object.fromEntries(
              Object.entries(this.h?.states || {})
                .filter(([id]) => id.startsWith("todo."))
                .map(([id, e]) => [id, e.attributes.friendly_name || id]),
            ),
          },
          c.todo,
        )
      : ""
  }
  ${["qr", "print"].includes(m) ? field("text", "Contenu initial", c.text) : ""}
  ${sel("printer", "Imprimante par défaut", { "": "Préférence personnelle", ...names(this.db?.devices || {}) }, c.printer)}
  <p>Le format adapte le contenu à la largeur disponible. Utilisez la mise en page du tableau de bord pour redimensionner son emplacement.</p>`;
    }
  }
  customElements.define("labelhub-visual-editor", VisualEditor);
  for (const [key, [module, title, i]] of Object.entries(catalog)) {
    const type = "labelhub-" + key;
    customElements.define(
      type,
      class extends Deck {
        static key = key;
      },
    );
    window.customCards.push({
      type,
      name: "LabelHub · " + title,
      description: "Carte personnalisable · " + title,
      preview: false,
    });
  }
})();
