"""Rahmbare Passepartout-Ansichten aus Skizzenbuch-Doppelseiten.
Aufruf: python3 -I passepartout.py <quellordner> <zielordner>
"""
import sys, json, numpy as np
from PIL import Image, ImageFilter, ImageDraw

SRC, OUT = sys.argv[1], sys.argv[2]

# Rahmensorten: (Name, Grundfarbe, Maserungsstärke, Profilbreite in mm)
FRAMES = {
    "eiche-natur":  ("Eiche natur",   (176, 138, 92),  30, 22),
    "nussbaum":     ("Nussbaum",      (92, 62, 42),    22, 22),
    "ahorn-hell":   ("Ahorn hell",    (222, 200, 164), 14, 20),
    "schwarz-matt": ("Holz schwarz matt", (30, 29, 28), 5, 18),
    "weiss":        ("Holz weiß lasiert", (236, 232, 224), 8, 20),
}

# Blatt je Doppelseite: Fenster (x0,y0,x1,y1) im Originalfoto, ohne Spirale und Blattkante
PIECES = [
    dict(src="skb-b02.jpg", box=(728, 122, 1298, 958), frame="eiche-natur", slug="01-zwei-koepfe-liegend",
         title="Liegender Kopf in Moosgrün und Rostrot",
         desc="Matthias Jaeger, Skizzenbuch 2005–2007, rechte Seite: zwei liegende Köpfe, Aquarell über Bleistift, in Moosgrün, Rostrot und Kobaltblau gefasst. Datiert „Mi 20–22“, aus dem Kurs Portraitzeichnen.",
         keys=["Matthias Jaeger", "Skizzenbuch", "Aquarell", "Bleistift", "Portrait", "Kopf", "Neubrandenburg", "Mecklenburg", "Zeichnung", "Passepartout"]),
    dict(src="skb-b03.jpg", box=(58, 128, 598, 940), frame="nussbaum", slug="02-profil-gruen-altrosa",
         title="Profil in Grün und Altrosa",
         desc="Matthias Jaeger, Skizzenbuch 2005–2007, linke Seite: Frauenprofil, breitflächig laviert in Olivgrün, Ocker und Altrosa über Bleistiftvorzeichnung.",
         keys=["Matthias Jaeger", "Skizzenbuch", "Aquarell", "Profil", "Frauenbildnis", "Portrait", "Lavierung", "Zeichnung", "Passepartout"]),
    dict(src="skb-b04.jpg", box=(52, 122, 604, 945), frame="ahorn-hell", slug="03-gesicht-blau-rose",
         title="Gesicht zwischen Blau und Rosé",
         desc="Matthias Jaeger, Skizzenbuch 2005–2007, linke Seite: frontales Frauengesicht in Bleistift, gerahmt von einer blauen und einer roséfarbenen Aquarellbahn. Signiert und datiert 2007.",
         keys=["Matthias Jaeger", "Skizzenbuch", "Aquarell", "Bleistift", "Gesicht", "Portrait", "2007", "Zeichnung", "Passepartout"]),
    dict(src="skb-b06.jpg", box=(716, 118, 1296, 958), frame="schwarz-matt", slug="04-kopf-mit-zigarette",
         title="Kopf mit Zigarette",
         desc="Matthias Jaeger, Skizzenbuch 2005–2007, rechte Seite: ein Kopf mit Zigarette, in wenigen Sekunden mit schwarzem Stift gesetzt, daneben handschriftliche Notizen.",
         keys=["Matthias Jaeger", "Skizzenbuch", "Schnellskizze", "Kopf", "Raucher", "Portrait", "Zeichnung", "Passepartout"]),
    dict(src="skb-b08.jpg", box=(62, 122, 628, 944), frame="weiss", slug="05-fenster-mit-pflanzen",
         title="Fenster mit Zimmerpflanzen",
         desc="Matthias Jaeger, Skizzenbuch 2005–2007, linke Seite: ein Fenster mit Töpfen und Zimmerpflanzen, präzise in Bleistift gebaut. Datiert 28.9.2005.",
         keys=["Matthias Jaeger", "Skizzenbuch", "Bleistift", "Fenster", "Interieur", "Zimmerpflanzen", "2005", "Zeichnung", "Passepartout"]),
]

PX_MM = 4.0  # Darstellungsmaßstab: 4 px pro mm


def wood(w, h, base, strength, vertical, seed):
    rng = np.random.default_rng(seed)
    L, C = (h, w) if vertical else (w, h)  # L: entlang der Maserung
    across = np.arange(C)[:, None]
    along = np.arange(L)[None, :]
    wobble = np.cumsum(rng.normal(0, 0.15, C))[:, None]
    g = np.sin((across + wobble + 6 * np.sin(along / 180.0 + rng.uniform(0, 6))) / rng.uniform(2.5, 4.0))
    g += 0.5 * np.sin(across / 11.0 + along / 400.0)
    g += rng.normal(0, 0.35, (C, L))
    g = (g - g.min()) / (g.max() - g.min()) - 0.5
    arr = np.clip(np.array(base)[None, None, :] + g[..., None] * strength, 0, 255).astype(np.uint8)
    if vertical:  # (quer=w, längs=h) -> (h, w)
        arr = arr.transpose(1, 0, 2)
    return Image.fromarray(np.ascontiguousarray(arr)).filter(ImageFilter.GaussianBlur(0.6))


def build(p, i):
    page = Image.open(f"{SRC}/{p['src']}").convert("RGB").crop(p["box"])
    # Bild auf Darstellungsgröße: Bildfenster 150 mm breit
    win_w = int(150 * PX_MM)
    win_h = round(win_w * page.height / page.width)
    art = page.resize((win_w, win_h), Image.LANCZOS)

    side, top, bottom = int(60 * PX_MM), int(60 * PX_MM), int(70 * PX_MM)  # unten etwas schwerer
    mw, mh = win_w + 2 * side, win_h + top + bottom
    mat = Image.new("RGB", (mw, mh), (246, 243, 236))
    # leichte Kartonstruktur
    n = np.random.default_rng(i).normal(0, 2.2, (mh, mw, 1))
    mat = Image.fromarray(np.clip(np.asarray(mat, float) + n, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(mat)
    bev = 6  # sichtbarer Schrägschnitt (weißer Kern)
    d.rectangle([side - bev, top - bev, side + win_w + bev - 1, top + win_h + bev - 1], fill=(252, 251, 248))
    # Schatten des Passepartouts auf das Blatt (oben/links)
    sh = Image.new("L", (win_w, win_h), 0)
    sd = ImageDraw.Draw(sh)
    for k in range(10):
        sd.rectangle([0, 0, win_w - 1, k], fill=int(60 * (1 - k / 10)))
        sd.rectangle([0, 0, k, win_h - 1], fill=int(40 * (1 - k / 10)))
    art = Image.composite(Image.new("RGB", art.size, (0, 0, 0)), art, sh)
    mat.paste(art, (side, top))

    name, base, strength, prof_mm = FRAMES[p["frame"]]
    fw = int(prof_mm * PX_MM)
    W, H = mw + 2 * fw, mh + 2 * fw
    framed = Image.new("RGB", (W, H))
    horiz = wood(W, fw, base, strength, False, i * 10 + 1)
    vert = wood(fw, H, base, strength, True, i * 10 + 2)
    # Gehrungen: Masken für die vier Leisten
    for poly, tex, pos in [
        ([(0, 0), (W, 0), (W - fw, fw), (fw, fw)], horiz, (0, 0)),
        ([(fw, H - fw), (W - fw, H - fw), (W, H), (0, H)], horiz.transpose(Image.FLIP_TOP_BOTTOM), (0, H - fw)),
        ([(0, 0), (fw, fw), (fw, H - fw), (0, H)], vert, (0, 0)),
        ([(W, 0), (W, H), (W - fw, H - fw), (W - fw, fw)], vert.transpose(Image.FLIP_LEFT_RIGHT), (W - fw, 0)),
    ]:
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).polygon(poly, fill=255)
        layer = Image.new("RGB", (W, H))
        layer.paste(tex, pos)
        framed.paste(layer, (0, 0), m)
    # Profilschattierung: außen dunkler, innen Lichtkante
    shade = Image.new("L", (W, H), 0)
    sdr = ImageDraw.Draw(shade)
    for k in range(fw):
        t = k / fw
        v = int(70 * (1 - t) ** 2) if t < 0.7 else int(40 * (t - 0.7) / 0.3)
        sdr.rectangle([k, k, W - 1 - k, H - 1 - k], outline=v)
    framed = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), framed, shade)
    framed.paste(mat, (fw, fw))
    # Schatten der Rahmeninnenkante auf das Passepartout
    s2 = Image.new("L", (mw, mh), 0)
    s2d = ImageDraw.Draw(s2)
    for k in range(14):
        s2d.rectangle([k, k, mw - 1 - k, mh - 1 - k], outline=int(55 * (1 - k / 14) ** 2))
    inner = framed.crop((fw, fw, fw + mw, fw + mh))
    framed.paste(Image.composite(Image.new("RGB", (mw, mh), (0, 0, 0)), inner, s2), (fw, fw))

    # Wand mit Schlagschatten
    pad = int(45 * PX_MM)
    wall = Image.new("RGB", (W + 2 * pad, H + 2 * pad), (232, 229, 223))
    shadow = Image.new("L", wall.size, 0)
    ImageDraw.Draw(shadow).rectangle([pad + 14, pad + 26, pad + W + 14, pad + H + 26], fill=120)
    shadow = shadow.filter(ImageFilter.GaussianBlur(28))
    wall = Image.composite(Image.new("RGB", wall.size, (90, 85, 78)), wall, shadow)
    wall.paste(framed, (pad, pad))

    outer_mm = (round(W / PX_MM), round(H / PX_MM))
    meta = dict(
        datei=f"skb-pp-{p['slug']}.jpg", titel=p["title"], beschreibung=p["desc"], stichworte=p["keys"],
        rahmen=name, profilbreite_mm=prof_mm,
        bildfenster_mm=[150, round(win_h / PX_MM)],
        passepartout_mm=[round(mw / PX_MM), round(mh / PX_MM)],
        aussenmass_mm=list(outer_mm), quelle=f"img/skizzenbuecher/{p['src']}",
        kuenstler="Matthias Jaeger (1945–2014)", rechte="Hellwart Jaeger Stiftung",
    )
    xmp = xmp_packet(meta)
    exif = Image.Exif()
    exif[0x010E] = f"{p['title']} — {p['desc']}"   # ImageDescription
    exif[0x013B] = "Matthias Jaeger"                 # Artist
    exif[0x8298] = "© Hellwart Jaeger Stiftung"      # Copyright
    wall.save(f"{OUT}/{meta['datei']}", quality=90, exif=exif, xmp=xmp.encode("utf-8"))
    return meta


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def xmp_packet(m):
    keys = "".join(f"<rdf:li>{esc(k)}</rdf:li>" for k in m["stichworte"])
    return f"""<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?>
<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{esc(m['titel'])}</rdf:li></rdf:Alt></dc:title>
<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{esc(m['beschreibung'])} Rahmen: {esc(m['rahmen'])}, Passepartout cremeweiß.</rdf:li></rdf:Alt></dc:description>
<dc:creator><rdf:Seq><rdf:li>Matthias Jaeger</rdf:li></rdf:Seq></dc:creator>
<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">© Hellwart Jaeger Stiftung</rdf:li></rdf:Alt></dc:rights>
<dc:subject><rdf:Bag>{keys}</rdf:Bag></dc:subject>
</rdf:Description></rdf:RDF></x:xmpmeta>
<?xpacket end="w"?>"""


if __name__ == "__main__":
    metas = [build(p, i) for i, p in enumerate(PIECES)]
    json.dump(metas, open(f"{OUT}/metadaten.json", "w"), ensure_ascii=False, indent=2)
    for m in metas:
        print(m["datei"], m["rahmen"], m["aussenmass_mm"])
