#!/usr/bin/env python3
"""Importe les photos d'églises pour la rubrique « Une Église Un Village ».

Usage : python3 eglises_import.py DOSSIER_PHOTOS
DOSSIER_PHOTOS contient un sous-dossier par église, nommé avec la commune (ex. « Pouillon »,
« Saint-Jean-de-Luz »). Chaque photo est convertie en WebP 1600 px + 800 px dans ../img/eglises/,
avec les métadonnées d'auteur (XMP/IPTC lues par Google Images), puis ajoutée à eglises.json.
Les textes déjà saisis dans eglises.json sont conservés.
"""
import json, os, re, sys, unicodedata
from PIL import Image, ImageOps, ExifTags

SRC = sys.argv[1]
OUTD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img', 'eglises')
os.makedirs(OUTD, exist_ok=True)
cities = json.load(open('cities.json'))
DEPN = {'40': 'Landes', '64': 'Pyrénées-Atlantiques', '33': 'Gironde', '24': 'Dordogne', '47': 'Lot-et-Garonne', '17': 'Charente-Maritime',
        '16': 'Charente', '19': 'Corrèze', '23': 'Creuse', '79': 'Deux-Sèvres', '86': 'Vienne', '87': 'Haute-Vienne', '85': 'Vendée'}
EXT = ('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.webp', '.heic', '.dng')

def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    s = re.sub(r'^(eglise|église)\s+(de|d\'|du|des)?\s*', '', s)
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

IDX = {}
for c in cities:
    for k in (c['slug'], norm(c['nom'])): IDX.setdefault(k, c)

def find_city(name):
    n = norm(name)
    m = re.search(r'-(\d{2})$', n)  # « pouillon-40 » pour lever une ambiguïté
    if m and n in IDX: return IDX[n]
    return IDX.get(n) or IDX.get(n.replace('-sur-', '-')) or next((c for c in cities if norm(c['nom']).startswith(n)), None)

def xmp(title, credit, place):
    esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;').replace('"', '&quot;')
    return f'''<?xpacket begin="\ufeff" id="W5M0MpCehiHzreSzNTczkc9d"?><x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/" xmlns:xmpRights="http://ns.adobe.com/xap/1.0/rights/" xmlns:plus="http://ns.useplus.org/ldf/xmp/1.0/"
 photoshop:Credit="{esc(credit)} · Une Église Un Village" photoshop:City="{esc(place)}" photoshop:Country="France" xmpRights:Marked="True" xmpRights:WebStatement="https://drone6440.fr/mentions-legales" plus:Licensor="https://drone6440.fr/contact">
<dc:creator><rdf:Seq><rdf:li>Nicolas Desperiers</rdf:li></rdf:Seq></dc:creator>
<dc:rights><rdf:Alt><rdf:li xml:lang="x-default">© Nicolas Desperiers · {esc(credit)}</rdf:li></rdf:Alt></dc:rights>
<dc:title><rdf:Alt><rdf:li xml:lang="x-default">{esc(title)}</rdf:li></rdf:Alt></dc:title>
<dc:description><rdf:Alt><rdf:li xml:lang="x-default">{esc(title)}</rdf:li></rdf:Alt></dc:description>
</rdf:Description></rdf:RDF></x:xmpmeta><?xpacket end="w"?>'''.encode('utf-8')

def gps(exif):
    try:
        g = exif.get_ifd(0x8825)
        if not g: return None
        f = lambda v: float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
        lat, lon = f(g[2]) * (-1 if g[1] == 'S' else 1), f(g[4]) * (-1 if g[3] == 'W' else 1)
        return round(lat, 5), round(lon, 5)
    except Exception: return None

try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError: pass

data = json.load(open('eglises.json')) if os.path.exists('eglises.json') else []
by = {e['slug']: e for e in data}
report = []
for folder in sorted(os.listdir(SRC)):
    fp = os.path.join(SRC, folder)
    if not os.path.isdir(fp) or folder.startswith('.'): continue
    files = sorted(f for f in os.listdir(fp) if f.lower().endswith(EXT) and not f.startswith('.'))
    if not files: continue
    gal = folder == '_galerie'
    c = None if gal else find_city(folder)
    ville = c['nom'] if c else folder.strip()
    dep = c['dep'] if c else '40'
    slug = '_galerie' if gal else 'eglise-' + (c['slug'] if c else norm(folder))
    e = by.get(slug) or {'slug': slug, 'commune': c['slug'] if c else None, 'ville': None if c else ville, 'dep': None if c else dep, 'nom': None, 'histoire': [], 'photos': []}
    e = {k: v for k, v in e.items() if v is not None or k in ('nom',)}
    known = {p.get('source') for p in e['photos']}
    n = len(e['photos'])
    for f in files:
        if f in known: continue
        try: im = Image.open(os.path.join(fp, f))
        except Exception as ex:
            report.append(f'  ! illisible : {folder}/{f} ({ex})'); continue
        exif = im.getexif()
        make = str(exif.get(0x010F, '')).upper()
        kind = 'drone' if any(m in make for m in ('DJI', 'HASSELBLAD', 'AUTEL', 'PARROT', 'SKYDIO')) else 'sol'
        date = str(exif.get(0x0132, '') or '')[:10].replace(':', '-') or None
        g = gps(exif) if kind == 'drone' else None
        im = ImageOps.exif_transpose(im).convert('RGB')
        n += 1
        name = f"eglise-village-sud-ouest-photo-{n}" if gal else f"{slug}-{norm(DEPN[dep])}-{'drone' if kind == 'drone' else 'photo'}-{n}"
        title = "Église de village du Sud-Ouest, Une Église Un Village" if gal else f"{e.get('nom') or 'Église de ' + ville} à {ville} ({DEPN[dep]})"
        credit = 'Drone 64-40' if kind == 'drone' else 'Regards 64/40'
        for w, suf in ((1600, ''), (800, '-800')):
            r = im.copy(); r.thumbnail((w, w * 2))
            r.save(os.path.join(OUTD, name + suf + '.webp'), 'WEBP', quality=82, method=4, xmp=xmp(title, credit, ville))
        big = im.copy(); big.thumbnail((1600, 3200))
        p = {'fichier': name, 'source': f, 'type': kind, 'w': big.width, 'h': big.height}
        if date and date[:4].isdigit(): p['date'] = date
        e['photos'].append(p)
        if g and not e.get('lat'): e['lat'], e['lon'] = g
    by[slug] = e
    report.append(f"{'OK' if c else '?? commune non reconnue'} · {folder} → {slug} ({len(e['photos'])} photos)")

json.dump(list(by.values()), open('eglises.json', 'w'), ensure_ascii=False, indent=1)
print('\n'.join(report)); print(len(by), 'églises dans eglises.json')
