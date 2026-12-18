"""Rahmbare Passepartout-Ansichten aus Skizzenbuch-Doppelseiten, gerahmt nach HALBE-Sortiment,
mit Galerieschild (grüner Punkt = verfügbar, roter Punkt = verkauft).

Aufruf:  python3 -I werkzeuge/passepartout-skizzenbuecher.py img/skizzenbuecher img/passepartout-skizzenbuecher
Verkauft-Status ändern: in PIECES "verkauft": True setzen und neu erzeugen.
"""
import sys, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
PX = 6.0  # px pro mm (ergibt ca. 3000 px Bildhöhe, scharf auch auf 4K)

# HALBE Alu-Oberflächen (laut halbe-rahmen.de, Profil- und Farbübersicht)
FINISH = {
    "edelstahl": "Edelstahl gebürstet",
    "chrom":     "Chrom glänzend",
    "schwarz":   "Schwarz matt",
    "grau":      "Mittelgrau matt",
    "silber":    "Silber matt",
}
# Sichtbreite des Profils in der Darstellung (mm, angenähert)
PROFILE_MM = {"Alu 8": 8, "Alu 12": 12, "Alu 14": 14, "Alu 18": 18}

PIECES = [
    # Nr, Quelle, Fenster im Foto (ohne Spirale/Blattkante), Drehung, Rahmen
    dict(nr=1, src="skb-b02.jpg", box=(728, 122, 1298, 958), rot=0, modell="Classic", profil="Alu 14", finish="edelstahl",
         slug="zwei-koepfe-liegend", title="Liegender Kopf in Moosgrün und Rostrot", technik="Aquarell über Bleistift",
         desc="Rechte Seite: zwei liegende Köpfe, Aquarell über Bleistift, in Moosgrün, Rostrot und Kobaltblau gefasst. Aus dem Kurs Portraitzeichnen.",
         keys=["Aquarell", "Bleistift", "Portrait", "Kopf", "Portraitzeichnen"]),
    dict(nr=2, src="skb-b03.jpg", box=(58, 128, 598, 940), rot=0, modell="Classic", profil="Alu 14", finish="grau",
         slug="profil-gruen-altrosa", title="Profil in Grün und Altrosa", technik="Aquarell über Bleistift",
         desc="Linke Seite: Frauenprofil, breitflächig laviert in Olivgrün, Ocker und Altrosa über Bleistiftvorzeichnung.",
         keys=["Aquarell", "Profil", "Frauenbildnis", "Portrait", "Lavierung"]),
    dict(nr=3, src="skb-b04.jpg", box=(52, 122, 604, 945), rot=0, modell="Classic", profil="Alu 14", finish="chrom",
         slug="gesicht-blau-rose", title="Gesicht zwischen Blau und Rosé", technik="Bleistift und Aquarell",
         desc="Linke Seite: frontales Frauengesicht in Bleistift, gerahmt von einer blauen und einer roséfarbenen Aquarellbahn. Datiert 2007.",
         keys=["Aquarell", "Bleistift", "Gesicht", "Portrait", "2007"]),
    dict(nr=4, src="skb-b06.jpg", box=(716, 118, 1296, 958), rot=0, modell="Classic", profil="Alu 14", finish="schwarz",
         slug="kopf-mit-zigarette", title="Kopf mit Zigarette", technik="Schwarzer Stift und Farbstift",
         desc="Rechte Seite: ein Kopf mit Zigarette, in wenigen Sekunden mit schwarzem Stift gesetzt, daneben handschriftliche Notizen.",
         keys=["Schnellskizze", "Kopf", "Raucher", "Portrait"]),
    dict(nr=5, src="skb-b08.jpg", box=(62, 122, 628, 944), rot=0, modell="Distance 20", profil="Alu 18", finish="schwarz",
         slug="fenster-mit-pflanzen", title="Fenster mit Zimmerpflanzen", technik="Bleistift",
         desc="Linke Seite: ein Fenster mit Töpfen und Zimmerpflanzen, präzise in Bleistift gebaut. Datiert 28.9.2005.",
         keys=["Bleistift", "Fenster", "Interieur", "Zimmerpflanzen", "2005"]),
    dict(nr=6, src="skb-b05.jpg", box=(712, 122, 1296, 955), rot=0, modell="Classic", profil="Alu 14", finish="edelstahl",
         slug="lesendes-kind", title="Lesendes Kind", technik="Kohle und Rötel",
         desc="Rechte Seite: ein lesendes Kind, in Kohle über orangefarbener Rötelschraffur; darüber die Notiz „Schwanenpflege“.",
         keys=["Kohle", "Rötel", "Kind", "Lesen", "Figur"]),
    dict(nr=7, src="skb-b07.jpg", box=(738, 132, 1308, 945), rot=0, modell="Distance 20", profil="Alu 18", finish="schwarz",
         slug="figur-und-pflanze", title="Figur und Pflanze", technik="Bleistift",
         desc="Rechte Seite: eine stehende Figur hinter einer Zimmerpflanze, rasch in Bleistift umrissen; Bewegung statt fertiges Bild.",
         keys=["Bleistift", "Figur", "Bewegung", "Pflanze"]),
    dict(nr=8, src="skb-b09.jpg", box=(712, 122, 1296, 955), rot=0, modell="Classic", profil="Alu 14", finish="chrom",
         slug="das-skizzenbuch-als-fixpunkt", title="Das Skizzenbuch als Fixpunkt", technik="Kugelschreiber",
         desc="Rechte Seite: eine Seite über das Sehen selbst — Formen, Winkel, Überschneidungen, Proportionen, Perspektiven — und die Anweisung, Szenen zu suchen, die den eigenen Fotografien entsprechen.",
         keys=["Handschrift", "Notizen", "Kunsttheorie", "Wahrnehmung", "Perspektive"]),
    dict(nr=9, src="skb-b10.jpg", box=(34, 122, 616, 955), rot=0, modell="Classic", profil="Alu 14", finish="grau",
         slug="rio-kyoto-agenda-21", title="Rio, Kyoto, Agenda 21", technik="Bleistift und Kugelschreiber",
         desc="Linke Seite: dieselbe Hand, die Köpfe zeichnet, sortiert hier Konferenzen und Begriffe — Rio 1992, Kyoto, Weltklima, Umweltbildung. Das Skizzenbuch ist auch ein Denkbuch.",
         keys=["Handschrift", "Notizen", "Umweltbildung", "Agenda 21", "Kyoto"]),
    dict(nr=10, src="skb-b11.jpg", box=(790, 100, 1365, 935), rot=-90, modell="Classic", profil="Alu 8", finish="edelstahl",
         slug="kalender-quergelegt", title="Kalender, quergelegt", technik="Kugelschreiber",
         desc="Rechte Seite, gedreht: ein selbstgezeichnetes Monatsraster mit Terminen und Notizen, im Buch quer notiert.",
         keys=["Handschrift", "Kalender", "Raster", "Notizen"]),
]
for p in PIECES:
    p.setdefault("verkauft", False)

COMMON_KEYS = ["Matthias Jaeger", "Skizzenbuch", "Zeichnung", "Passepartout", "Neubrandenburg", "Mecklenburg",
               "Hellwart Jaeger Stiftung", "HALBE Rahmen"]

MAT = (240, 236, 226)        # Museumskarton Naturweiß (angenähert)
MAT_CORE = (250, 248, 242)
WALL = (208, 201, 188)          # Grau-Chamois
WALL_SHADOW = (88, 82, 72)
FONT = "/usr/share/fonts/truetype/dejavu/"


# ---------- Rahmenprofil ----------

def profile_curve(finish, n):
    """Helligkeit (0..255) quer über die Profilbreite, außen -> innen."""
    t = np.linspace(0, 1, n)
    if finish == "chrom":
        v = 150 + 95 * np.exp(-((t - 0.28) / 0.10) ** 2) - 70 * np.exp(-((t - 0.62) / 0.14) ** 2) + 60 * np.exp(-((t - 0.88) / 0.05) ** 2)
        v[:2] = 90
        return np.stack([v, v, v * 1.02], 1)
    if finish == "edelstahl":
        v = 168 + 18 * np.cos((t - 0.35) * 3.0)
        v[:2] = 120
        return np.stack([v, v * 1.0, v * 1.02], 1)
    if finish == "schwarz":
        v = 30 + 6 * np.sin(t * np.pi)
        v[-2:] = 52
        v[:1] = 18
        return np.stack([v, v, v], 1)
    if finish == "grau":
        v = 112 + 10 * np.sin(t * np.pi)
        v[-2:] = 132
        v[:1] = 80
        return np.stack([v, v * 1.0, v * 1.03], 1)
    v = 192 + 12 * np.sin(t * np.pi)  # silber matt
    v[:1] = 150
    return np.stack([v, v, v], 1)


def strip(finish, length, width, seed):
    """Profilleiste horizontal: (width, length, 3), Zeile 0 = Außenkante."""
    c = profile_curve(finish, width)[:, None, :]
    arr = np.repeat(c, length, 1).astype(float)
    rng = np.random.default_rng(seed)
    if finish == "edelstahl":  # Bürststrich entlang der Leiste
        streak = rng.normal(0, 1, (width, length // 40 + 2))
        streak = np.array(Image.fromarray(streak.astype(np.float32)).resize((length, width), Image.BILINEAR))
        arr += streak[..., None] * 9 + rng.normal(0, 3, (width, length, 1))
    elif finish in ("schwarz", "grau", "silber"):
        arr += rng.normal(0, 1.6, (width, length, 1))
    elif finish == "chrom":  # leichte Spiegelung der Umgebung
        arr += (np.sin(np.linspace(0, 7, length))[None, :, None] * 10)
    return arr


def frame_img(W, H, fw, finish, seed):
    out = np.zeros((H, W, 3))
    mask_any = np.zeros((H, W), bool)
    light = {"top": 1.07, "left": 1.02, "right": 0.95, "bottom": 0.88}
    yy, xx = np.mgrid[0:H, 0:W]
    for side in ("top", "bottom", "left", "right"):
        if side in ("top", "bottom"):
            s = strip(finish, W, fw, seed + len(side))
            if side == "bottom":
                s = s[::-1]
            band = np.zeros((H, W, 3))
            if side == "top":
                band[:fw] = s
                m = (yy < fw) & (xx >= yy) & (W - 1 - xx >= yy)
            else:
                band[H - fw:] = s
                d = H - 1 - yy
                m = (d < fw) & (xx >= d) & (W - 1 - xx >= d)
        else:
            s = strip(finish, H, fw, seed + 7 * len(side)).transpose(1, 0, 2)
            if side == "right":
                s = s[:, ::-1]
            band = np.zeros((H, W, 3))
            if side == "left":
                band[:, :fw] = s
                m = (xx < fw) & (yy > xx) & (H - 1 - yy > xx)
            else:
                band[:, W - fw:] = s
                d = W - 1 - xx
                m = (d < fw) & (yy > d) & (H - 1 - yy > d)
        m &= ~mask_any
        out[m] = band[m] * light[side]
        mask_any |= m
    # feine Gehrungslinie
    img = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    for a, b in [((0, 0), (fw, fw)), ((W - 1, 0), (W - 1 - fw, fw)), ((0, H - 1), (fw, H - 1 - fw)), ((W - 1, H - 1), (W - 1 - fw, H - 1 - fw))]:
        d.line([a, b], fill=(0, 0, 0) if finish != "schwarz" else (60, 60, 60), width=1)
    return img


# ---------- Passepartout ----------

def mat_img(art, landscape, seed):
    gw, gh = (400, 300) if landscape else (300, 400)  # HALBE Normformat 30 x 40 cm (Glasmaß)
    MW, MH = int(gw * PX), int(gh * PX)
    if landscape:
        wh = int(170 * PX); ww = round(wh * art.width / art.height)
    else:
        ww = int(165 * PX); wh = round(ww * art.height / art.width)
    art = art.resize((ww, wh), Image.LANCZOS)
    left = (MW - ww) // 2
    top = int((MH - wh) * 0.44)  # optische Mitte: unten etwas mehr Rand
    n = np.random.default_rng(seed).normal(0, 1.8, (MH, MW, 1))
    mat = Image.fromarray(np.clip(np.array(MAT, float)[None, None] + n, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(mat)
    bev = 8  # sichtbarer Schrägschnitt bei 3 mm Karton
    d.rectangle([left - bev, top - bev, left + ww + bev - 1, top + wh + bev - 1], fill=MAT_CORE)
    # Schrägschnitt oben/links etwas heller, unten/rechts etwas dunkler
    d.polygon([(left + ww + bev - 1, top - bev), (left + ww + bev - 1, top + wh + bev - 1), (left + ww, top + wh), (left + ww, top)], fill=(236, 233, 226))
    d.polygon([(left - bev, top + wh + bev - 1), (left + ww + bev - 1, top + wh + bev - 1), (left + ww, top + wh), (left, top + wh)], fill=(230, 227, 220))
    sh = Image.new("L", art.size, 0)
    sd = ImageDraw.Draw(sh)
    for k in range(12):
        sd.rectangle([0, k, ww - 1, k], fill=int(55 * (1 - k / 12)))
        sd.rectangle([k, 0, k, wh - 1], fill=int(40 * (1 - k / 12)))
    art = Image.composite(Image.new("RGB", art.size, 0), art, sh)
    mat.paste(art, (left, top))
    return mat, (gw, gh)


def inner_shadow(img, depth_px, strength):
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for k in range(depth_px):
        a = int(strength * (1 - k / depth_px) ** 2)
        d.line([(k, k), (w - 1 - k, k)], fill=a)          # oben
        d.line([(k, k), (k, h - 1 - k)], fill=int(a * 0.8))  # links
        d.line([(w - 1 - k, k), (w - 1 - k, h - 1 - k)], fill=int(a * 0.35))
        d.line([(k, h - 1 - k), (w - 1 - k, h - 1 - k)], fill=int(a * 0.25))
    return Image.composite(Image.new("RGB", (w, h), 0), img, m)


def glass_sheen(img):
    w, h = img.size
    yy, xx = np.mgrid[0:h, 0:w]
    band = np.exp(-(((xx / w) + (yy / h) * 0.6 - 0.55) / 0.18) ** 2) * 10
    a = np.asarray(img, float) + band[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


# ---------- Galerieschild ----------

def label_img(p, rahmen_txt, size_txt):
    F = PX / 4  # Schriftgrößen sind für 4 px/mm gesetzt
    z = lambda v: int(round(v * F))
    w, h = int(110 * PX), int(64 * PX)
    card = Image.new("RGB", (w, h), (252, 251, 248))
    d = ImageDraw.Draw(card)
    f_b = ImageFont.truetype(FONT + "DejaVuSans-Bold.ttf", z(21))
    f_i = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf", z(24))
    f_r = ImageFont.truetype(FONT + "DejaVuSans.ttf", z(14))
    x, y = z(22), z(20)
    d.text((x, y), "Matthias Jaeger", font=f_b, fill=(25, 25, 25)); y += z(26)
    d.text((x, y), "1945 – 2014", font=f_r, fill=(90, 90, 90)); y += z(30)
    y = wrap(d, p["title"], f_i, x, y, w - 2 * x, (25, 25, 25), z(27)) + z(6)
    for line in (f"{p['technik']} auf Papier", "Skizzenbuch, 2005–2007", rahmen_txt, size_txt):
        y = wrap(d, line, f_r, x, y, w - 2 * x - z(30), (70, 70, 70), z(19))
    d.text((x, h - z(30)), f"SKB-{p['nr']:02d}", font=f_r, fill=(120, 120, 120))
    r = z(11)
    cx, cy = w - z(30), h - z(24)
    col = (196, 30, 36) if p["verkauft"] else (34, 150, 70)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.ellipse([cx - r + z(4), cy - r + z(3), cx - r + z(10), cy - r + z(8)], fill=tuple(min(255, c + 70) for c in col))
    d.rectangle([0, 0, w - 1, h - 1], outline=(215, 212, 205), width=max(1, z(1)))
    return card


def _exists(path):
    try:
        open(path).close(); return True
    except OSError:
        return False


def wrap(d, text, font, x, y, maxw, fill, lh):
    words, line = text.split(), ""
    for wd in words:
        t = (line + " " + wd).strip()
        if d.textlength(t, font=font) > maxw and line:
            d.text((x, y), line, font=font, fill=fill); y += lh; line = wd
        else:
            line = t
    if line:
        d.text((x, y), line, font=font, fill=fill); y += lh
    return y


# ---------- Zusammenbau ----------

def build(p):
    page = Image.open(f"{SRC}/{p['src']}").convert("RGB").crop(p["box"])
    if p["rot"]:
        page = page.rotate(p["rot"], expand=True)
    landscape = page.width > page.height
    mat, (gw, gh) = mat_img(page, landscape, p["nr"])
    distance = p["modell"].startswith("Distance")
    fw = int(PROFILE_MM[p["profil"]] * PX)
    gap = int(6 * PX) if distance else 0  # sichtbare Distanzleiste
    if distance:
        inner = Image.new("RGB", (mat.width + 2 * gap, mat.height + 2 * gap), (216, 212, 203))
        inner.paste(inner_shadow(mat, int(10 * PX), 120), (gap, gap))
        inner = inner_shadow(inner, int(5 * PX), 150)
    else:
        inner = inner_shadow(mat, int(4 * PX), 70)
    inner = glass_sheen(inner)
    W, H = inner.width + 2 * fw, inner.height + 2 * fw
    fr = frame_img(W, H, fw, p["finish"], p["nr"] * 13)
    fr.paste(inner, (fw, fw))

    out_w, out_h = round(W / PX), round(H / PX)
    rahmen_txt = f"HALBE {p['modell']} · {p['profil']} · {FINISH[p['finish']]}"
    size_txt = f"Passepartout Museumskarton · {gw // 10} × {gh // 10} cm"
    lab = label_img(p, rahmen_txt, size_txt)

    # Schild rechts neben dem Rahmen, unten bündig: der Rahmen füllt so ~92 % der Bildhöhe
    pad_y, pad_l, gap_l, pad_r = int(18 * PX), int(28 * PX), int(26 * PX), int(28 * PX)
    wall = Image.new("RGB", (pad_l + W + gap_l + lab.width + pad_r, H + 2 * pad_y), WALL)
    depth = int((6.5 if p["profil"] == "Alu 18" or distance else 4) * PX)
    sh = Image.new("L", wall.size, 0)
    ImageDraw.Draw(sh).rectangle([pad_l + depth // 3, pad_y + depth, pad_l + W + depth // 3, pad_y + H + depth], fill=125)
    wall = Image.composite(Image.new("RGB", wall.size, WALL_SHADOW), wall, sh.filter(ImageFilter.GaussianBlur(6.5 * PX)))
    wall.paste(fr, (pad_l, pad_y))
    lx, ly = pad_l + W + gap_l, pad_y + H - lab.height
    ls = Image.new("L", wall.size, 0)
    ImageDraw.Draw(ls).rectangle([lx + int(0.5 * PX), ly + PX, lx + lab.width + int(0.5 * PX), ly + lab.height + PX], fill=70)
    wall = Image.composite(Image.new("RGB", wall.size, WALL_SHADOW), wall, ls.filter(ImageFilter.GaussianBlur(1.3 * PX)))
    wall.paste(lab, (lx, ly))

    fname = f"skb-pp-{p['nr']:02d}-{p['slug']}.jpg"
    keys = COMMON_KEYS + p["keys"] + [FINISH[p["finish"]], p["modell"].split()[0]]
    desc = (f"Matthias Jaeger, Skizzenbuch 2005–2007. {p['desc']} {p['technik']} auf Papier. "
            f"Gerahmt: {rahmen_txt}, Passepartout Museumskarton Naturweiß 3 mm, Glasmaß {gw/10:.0f} × {gh/10:.0f} cm.")
    meta = dict(nr=f"SKB-{p['nr']:02d}", datei=fname, titel=f"{p['title']} – Matthias Jaeger", werktitel=p["title"],
                beschreibung=desc, stichworte=keys, technik=p["technik"], rahmen=rahmen_txt,
                halbe=dict(modell=p["modell"], profil=p["profil"], farbe=FINISH[p["finish"]],
                           glasmass_mm=[gw * 10 // 10, gh], passepartout="Museumskarton Naturweiß, 3 mm"),
                aussenmass_cm=[out_w / 10, out_h / 10], verkauft=p["verkauft"],
                status="verkauft (roter Punkt)" if p["verkauft"] else "verfügbar (grüner Punkt)",
                quelle=f"img/skizzenbuecher/{p['src']}", kuenstler="Matthias Jaeger (1945–2014)",
                rechte="© Hellwart Jaeger Stiftung")
    exif = Image.Exif()
    exif[0x010E] = desc
    exif[0x013B] = "Matthias Jaeger"
    exif[0x8298] = "© Hellwart Jaeger Stiftung"
    wall.save(f"{OUT}/{fname}", quality=90, exif=exif, xmp=xmp_packet(meta).encode("utf-8"))
    return meta


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def xmp_packet(m):
    keys = "".join(f"<rdf:li>{esc(k)}</rdf:li>" for k in m["stichworte"])
    return f"""<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/">
<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{esc(m['titel'])}</rdf:li></rdf:Alt></dc:title>
<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{esc(m['beschreibung'])}</rdf:li></rdf:Alt></dc:description>
<dc:creator><rdf:Seq><rdf:li>Matthias Jaeger</rdf:li></rdf:Seq></dc:creator>
<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">{esc(m['rechte'])}</rdf:li></rdf:Alt></dc:rights>
<dc:subject><rdf:Bag>{keys}</rdf:Bag></dc:subject>
<photoshop:Headline>{esc(m['werktitel'])}</photoshop:Headline>
</rdf:Description></rdf:RDF></x:xmpmeta>
<?xpacket end="w"?>"""


if __name__ == "__main__":
    only = set(sys.argv[3:])
    metas = [build(p) for p in PIECES if not only or str(p["nr"]) in only]
    if not only:
        json.dump(metas, open(f"{OUT}/metadaten.json", "w"), ensure_ascii=False, indent=2)
    for m in metas:
        print(m["datei"], "|", m["rahmen"], "|", m["aussenmass_cm"], "|", m["status"])
