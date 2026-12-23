"""Local 203 dpi rendering. All input is rendered, never evaluated as TSPL."""

import base64
import io
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import qrcode
from barcode import Code128

ROOT = Path(__file__).parent / "fonts"
CUSTOM = {}


def find_fonts(folder):
    """Only configured local font files. Never accept a path over the API."""
    CUSTOM.clear()
    if folder.is_dir():
        for path in sorted(folder.iterdir())[:50]:
            if (
                path.is_file()
                and not path.is_symlink()
                and path.suffix.lower() in (".ttf", ".otf")
                and path.stat().st_size < 12000000
            ):
                try:
                    ImageFont.truetype(str(path), 16)
                except OSError:
                    continue
                CUSTOM["local_" + path.stem] = path
    font.cache_clear()
    return {k: v.stem for k, v in CUSTOM.items()}


def number(value, low, high):
    n = int(value)
    if not low <= n <= high:
        raise ValueError(f"Valeur attendue entre {low} et {high}")
    return n


@lru_cache(maxsize=256)
def font(family, style, px):
    if family in CUSTOM:
        return ImageFont.truetype(str(CUSTOM[family]), px)
    if family not in ("Sans", "Serif", "Mono"):
        family = "Sans"
    if style not in ("Regular", "Bold", "Italic", "BoldItalic"):
        style = "Regular"
    return ImageFont.truetype(str(ROOT / f"Liberation{family}-{style}.ttf"), px)


def pic(src):
    if (
        not isinstance(src, str)
        or not src.startswith("data:image/")
        or len(src) > 600000
    ):
        raise ValueError("Image trop volumineuse ou invalide")
    with Image.open(
        io.BytesIO(base64.b64decode(src.split(",", 1)[1], validate=True)),
        formats=["PNG", "JPEG"],
    ) as im:
        if im.width * im.height > 3000000:
            raise ValueError("Image limitée à 3 mégapixels")
        fg = im.convert("RGBA")
        bg = Image.new("RGBA", fg.size, "white")
        bg.alpha_composite(fg)
        return bg.convert("L")


def block(item, w, h):
    im = Image.new("L", (w, h), 255)
    d = ImageDraw.Draw(im)
    kind = item.get("kind", "text")
    text = str(item.get("text", ""))
    if len(text) > 1500:
        raise ValueError("Texte trop long")
    if kind == "qr":
        if not text.strip() or len(text.encode()) > 500:
            raise ValueError("Contenu QR vide ou trop long")
        qr = qrcode.QRCode(box_size=1, border=4)
        qr.add_data(text)
        qr.make(fit=True)
        a = qr.make_image().convert("L")
        scale = min(w, h) // a.width
        if scale < 3:
            raise ValueError(
                "QR trop dense. Agrandissez le QR ou raccourcissez son contenu."
            )
        side = a.width * scale
        im.paste(
            a.resize((side, side), Image.Resampling.NEAREST),
            ((w - side) // 2, (h - side) // 2),
        )
    elif kind == "barcode":
        if not text or not text.isascii() or not text.isprintable():
            raise ValueError("Code 128 attendu en caractères ASCII")
        bits = "0" * 10 + Code128(text).build()[0] + "0" * 10
        scale = w // len(bits)
        if scale < 1:
            raise ValueError("Code-barres trop long")
        for i, b in enumerate(bits):
            x = (w - scale * len(bits)) // 2 + i * scale
            if b == "1":
                d.rectangle((x, 0, x + scale - 1, h - 1), fill=0)
    elif kind == "image":
        a = ImageOps.contain(pic(item["src"]), (w, h))
        a = ImageOps.autocontrast(a)
        if item.get("dither"):
            a = a.convert("1").convert("L")
        else:
            t = number(item.get("threshold", 150), 1, 254)
            a = a.point(lambda v: 255 if v > t else 0)
        im.paste(a, ((w - a.width) // 2, (h - a.height) // 2))
    elif kind in ("frame", "circle", "line"):
        if kind == "line":
            d.rectangle((0, 0, w - 1, h - 1), fill=0)
        else:
            (d.ellipse if kind == "circle" else d.rectangle)(
                (0, 0, w - 1, h - 1), outline=0, width=2
            )
            im.putalpha(ImageOps.invert(im))
    elif kind == "text" and text:
        if len(text.splitlines()) > 60:
            raise ValueError("Trop de lignes")
        align = item.get("align", "left")
        if align not in ("left", "center", "right"):
            raise ValueError("Alignement invalide")
        for px in range(min(h, number(item.get("size", 64), 8, 160)), 7, -1):
            f = font(item.get("font", "Sans"), item.get("style", "Regular"), px)
            x, y, r, b = d.multiline_textbbox(
                (0, 0), text, font=f, align=align, spacing=2
            )
            if r - x <= w and b - y <= h:
                break
        else:
            raise ValueError("Texte trop long pour cette zone")
        left = {"left": 0, "center": (w - r + x) // 2, "right": w - r + x}[align]
        d.multiline_text(
            (left - x, (h - b + y) // 2 - y),
            text,
            font=f,
            fill=0,
            align=align,
            spacing=2,
        )
        if item.get("underline"):
            d.line((left, h - 1, left + r - x, h - 1), fill=0, width=2)
        if item.get("strike"):
            d.line((left, h // 2, left + r - x, h // 2), fill=0, width=2)
    if item.get("invert") and im.mode == "L":
        im = ImageOps.invert(im)
    return im


def render(spec):
    roll = spec.get("roll", {})
    mm = number(roll.get("width", 50), 20, 50)
    mh = number(roll.get("height", 30), 10, 160)
    w, h = mm * 8, mh * 8
    gap = number(roll.get("gap", 2), 0, 8)
    if roll.get("shape") == "continuous":
        gap = 0
    m = number(roll.get("margin", 1), 0, 4) * 8
    canvas = Image.new("L", (w, h), 255)
    layers = spec.get("layers", [])
    if layers and any(
        x.get("kind")
        not in ("text", "image", "frame", "circle", "line", "qr", "barcode")
        for x in layers
    ):
        raise ValueError("Élément graphique inconnu")
    if not layers:
        text = str(spec.get("text", ""))
        qr = spec.get("qr", "")
        side = (
            min(w - 2 * m, h - 2 * m, int((w - 2 * m) * 0.55) if text else w - 2 * m)
            if qr
            else 0
        )
        if qr:
            a = block({"kind": "qr", "text": qr}, side, side)
            canvas.paste(
                a, (w - m - side if text else (w - side) // 2, (h - side) // 2)
            )
        if text:
            tw = w - 2 * m - side
            canvas.paste(block({**spec, "kind": "text"}, tw, h - 2 * m), (m, m))
    if len(layers) > 24:
        raise ValueError("24 éléments maximum")
    for item in layers:
        x, y, bw, bh = [round(float(item[k]) * 8) for k in ("x", "y", "w", "h")]
        if min(x, y) < 0 or min(bw, bh) < 1 or x + bw > w or y + bh > h:
            raise ValueError("Un élément dépasse de l’étiquette")
        angle = int(item.get("angle", 0))
        if angle not in (0, 90, 180, 270):
            raise ValueError("Rotation invalide")
        a = block(item, *((bh, bw) if angle % 180 else (bw, bh)))
        if angle:
            a = a.rotate(-angle, expand=True)
        canvas.paste(a, (x, y), a.getchannel("A") if a.mode == "LA" else None)
    if roll.get("shape") in ("round", "oval"):
        mask = Image.new("L", (w, h))
        ImageDraw.Draw(mask).ellipse((0, 0, w - 1, h - 1), fill=255)
        canvas = Image.composite(canvas, Image.new("L", (w, h), 255), mask)
    if roll.get("flip"):
        canvas = canvas.rotate(180)
    if roll.get("dx") or roll.get("dy"):
        moved = Image.new("L", (w, h), 255)
        moved.paste(
            canvas,
            (number(roll.get("dx", 0), -32, 32), number(roll.get("dy", 0), -32, 32)),
        )
        canvas = moved
    mono = canvas.point(lambda p: 255 if p >= 155 else 0, "1")
    if mono.getextrema() == (255, 255):
        raise ValueError("Étiquette vide")
    png = io.BytesIO()
    mono.save(png, "PNG")
    # 1 bit per pixel, white = 1. Crop blank rows and whole blank bytes.
    l, t, r, b = ImageOps.invert(mono.convert("L")).getbbox()
    l = l // 8 * 8
    r = ((r + 7) // 8) * 8
    cropped = mono.crop((l, t, r, b))
    head = f"SIZE {mm} mm,{mh} mm\r\nGAP {gap} mm,0 mm\r\nCLS\r\nBITMAP {l},{t},{(r - l) // 8},{b - t},0,"
    job = head.encode("ascii") + cropped.tobytes() + b"\r\nPRINT 1,1\r\n"
    return {
        "png": base64.b64encode(png.getvalue()).decode(),
        "payload": base64.b64encode(job).decode(),
    }
