# Rubrique « Une Église Un Village by Drone 64/40 »
# Chargé par gen.py (exec dans son espace de noms) : utilise page(), esc(), DEPTS, by_slug, etc.
# Données : eglises.json  ·  Images : /img/eglises/<fichier>.webp + <fichier>-800.webp

from eglises_geo import EGL_DEPTS
EGL_PATH = '/une-eglise-un-village/'
def egl_dep_url(d): return EGL_PATH + DEPTS[d][0]
def egl_geo_meta(place, lat, lon):
    return (f'<meta name="geo.region" content="FR-NAQ"><meta name="geo.placename" content="{esc(place)}">'
            f'<meta name="geo.position" content="{lat:.4f};{lon:.4f}"><meta name="ICBM" content="{lat:.4f}, {lon:.4f}">\n')
def egl_city_ld(slug):
    c = by_slug.get(slug)
    if not c: return None
    return {"@type": "City", "name": c['nom'], "geo": {"@type": "GeoCoordinates", "latitude": c['lat'], "longitude": c['lon']}}
EGL_NAME = 'Une Église Un Village'
EGL_BRAND = 'Une Église Un Village by Drone 64/40'
EGLISES = json.load(open('eglises.json')) if os.path.exists('eglises.json') else []
IMG_SITEMAP = []  # (chemin de page, [(url image, titre, légende)])

def egl_commune(e): return by_slug.get(e.get('commune'), {})
def egl_dep(e): return e.get('dep') or egl_commune(e).get('dep', '40')
def egl_ville(e): return e.get('ville') or egl_commune(e).get('nom', '')
def egl_url(e): return f"{EGL_PATH}{e['slug']}"
def egl_titre(e): return e.get('nom') or f"Église de {egl_ville(e)}"

def egl_pic(p, alt, eager=False, sizes='(max-width:800px) 100vw, 50vw'):
    f = p['fichier']
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    wh = f' width="{p["w"]}" height="{p["h"]}"' if p.get('w') else ''
    return f'<img src="/img/eglises/{f}-800.webp" srcset="/img/eglises/{f}-800.webp 800w, /img/eglises/{f}.webp 1600w" sizes="{sizes}" alt="{esc(alt)}"{wh} {load}>'

def egl_alt(e, p, i):
    if p.get('alt'): return p['alt']
    vue = 'vue du ciel par drone' if p.get('type', 'drone') == 'drone' else 'photographiée au sol'
    dname = DEPTS[egl_dep(e)][1]
    if i: vue = ['intérieur et lumière des vitraux', 'détail du chœur', 'vue de la nef', 'détail du patrimoine'][(i - 1) % 4]
    return f"{egl_titre(e)} à {egl_ville(e)} ({dname}), {vue}"

def egl_credit(p):
    return 'Drone 64-40' if p.get('type', 'drone') == 'drone' else 'Regards 64/40'

def egl_imageobj(e, p, i, url):
    img = SITE + f"/img/eglises/{p['fichier']}.webp"
    o = {"@type": "ImageObject", "contentUrl": img, "url": img, "name": egl_alt(e, p, i),
         "caption": p.get('legende') or egl_alt(e, p, i),
         "creator": {"@type": "Person", "name": "Nicolas Desperiers"},
         "creditText": f"{egl_credit(p)} · {EGL_NAME}", "copyrightHolder": {"@id": SITE + "/#entreprise"},
         "copyrightNotice": f"© Nicolas Desperiers · {egl_credit(p)}", "license": SITE + "/mentions-legales",
         "acquireLicensePage": SITE + "/contact", "contentLocation": {"@type": "Place", "name": f"{egl_ville(e)}, {DEPTS[egl_dep(e)][1]}"},
         "representativeOfPage": i == 0}
    if p.get('w'): o.update(width=p['w'], height=p['h'])
    if p.get('date'): o['dateCreated'] = p['date']
    return o

def egl_card(e):
    p = e['photos'][0]
    dname = DEPTS[egl_dep(e)][1]
    return (f'<a class="egl-card" href="{egl_url(e)}"><figure>{egl_pic(p, egl_alt(e, p, 0), sizes="(max-width:640px) 100vw, 33vw")}'
            f'<figcaption><strong>{esc(egl_ville(e))}</strong><span>{esc(egl_titre(e))} · {dname}</span></figcaption></figure></a>')

EGL_CSS = '''<style>
.egl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
.egl-card{display:block;text-decoration:none;color:inherit}
.egl-card figure{margin:0;position:relative;overflow:hidden;background:var(--line);aspect-ratio:4/3}
.egl-card img{width:100%;height:100%;object-fit:cover;transition:transform .5s}
.egl-card:hover img{transform:scale(1.04)}
.egl-card figcaption{position:absolute;inset:auto 0 0 0;padding:28px 14px 12px;background:linear-gradient(transparent,rgba(0,0,0,.75));color:#fff}
.egl-card strong{display:block;font-size:1.15rem}.egl-card span{font-size:.85rem;opacity:.85}
.egl-photos{display:grid;gap:14px}.egl-photos figure{margin:0}.egl-photos img{display:block;max-width:100%;max-height:85vh;width:auto;height:auto;margin:0 auto}
.egl-photos figcaption{font-size:.85rem;opacity:.75;margin-top:6px}
.egl-dep{margin-top:44px}.egl-dep h2{font-size:clamp(1.6rem,3vw,2.1rem);margin-bottom:16px}
</style>'''

def egl_hero(items, h1, intro, e0=None):
    if e0:
        p = e0['photos'][0]
        img = egl_pic(p, egl_alt(e0, p, 0), eager=True, sizes='100vw')
    else:
        img = pic('coulisses-tournage-eglise', "Tournage d'une église de village par Drone 64-40", eager=True, sizes='100vw')
    return f'<section class="phero">{img}<div class="wrap">{crumbs_html(items)}<h1>{h1}</h1><p class="intro">{intro}</p></div></section>'

def build_eglises():
    hub = [('Accueil', '/'), (EGL_NAME, EGL_PATH)]
    by_dep = {}
    for e in EGLISES:
        if e.get('photos') and not e['slug'].startswith('_'): by_dep.setdefault(egl_dep(e), []).append(e)
    for d in by_dep: by_dep[d].sort(key=lambda e: egl_ville(e))
    order = [d for d in DEPTS if d in by_dep]
    nb_e = sum(len(v) for v in by_dep.values())

    # ---- page d'accueil de la rubrique
    blocks = ''.join(f'<div class="egl-dep"><h2 id="d-{d}">Églises {prep(d)} {DEPTS[d][1]}</h2>'
                     f'<div class="egl-grid">{"".join(egl_card(e) for e in by_dep[d])}</div></div>' for d in order)
    chips = '<ul class="chips">' + ''.join(f'<li><a href="#d-{d}">{DEPTS[d][1]}</a></li>' for d in order) + '</ul>'
    intro = ("Le patrimoine religieux de nos villages, photographié au sol et filmé vu du ciel. "
             "Une église, un village : un inventaire photo des clochers des Landes, du Pays basque, du Béarn et de toute la Nouvelle-Aquitaine.")
    body = EGL_CSS + egl_hub_hero(hub, intro) + f'''
<section aria-labelledby="h-proj"><div class="wrap split"><div class="prose"><span class="eyebrow">{EGL_BRAND}</span>
<h2 id="h-proj" style="margin:12px 0 18px">Photographier le patrimoine des villages</h2>
<p>Dans chaque village du Sud-Ouest, l'église est le repère : le clocher qu'on voit de loin, la place, les fêtes, les mariages. <strong>Une Église Un Village</strong> est mon projet de photographie du patrimoine : je photographie ces églises au sol, sous la signature Regards 64/40, et vues du ciel au drone avec Drone 64-40.</p>
<p>Chaque église a sa page, avec ses photos, sa commune et quelques repères d'histoire. La collection s'enrichit au fil de mes déplacements dans les Landes, les Pyrénées-Atlantiques et la Nouvelle-Aquitaine.</p></div>
<aside class="sheet"><h2>La collection</h2><dl><dt>Départements</dt><dd>{", ".join(DEPTS[d][1] for d in order) or "Landes, Pyrénées-Atlantiques"}</dd>
<dt>Photos au sol</dt><dd>Regards 64/40</dd><dt>Vues aériennes</dt><dd>Drone 64-40, télépilote certifié EU</dd><dt>Utiliser une photo</dt><dd><a href="/contact">Licence sur demande</a></dd></dl></aside></div></section>
<section class="tight" aria-labelledby="h-col"><div class="wrap"><div class="sec-head"><span class="eyebrow">Galerie</span><h2 id="h-col">Les églises photographiées</h2>{chips}</div>
{blocks or '<p>Les premières églises arrivent très bientôt.</p>'}</div></section>
{egl_regions_html()}
{egl_gallery()}
<section class="tight" aria-labelledby="h-com"><div class="wrap"><div class="sec-head"><span class="eyebrow">Mairies, paroisses, associations</span><h2 id="h-com">Faire photographier votre église</h2>
<p class="lede">Bulletin municipal, panneau patrimoine, office de tourisme, restauration ou anniversaire de la paroisse : je réalise des photos et des vidéos aériennes de votre église, avec les autorisations de vol nécessaires. Devis gratuit sous 24 h.</p></div>
<p class="ctas"><a class="btn" href="#contact">Demander un devis</a><a class="btn ghost" href="/drone-collectivites">Drone pour les collectivités</a></p></div></section>
{contact_block()}'''
    coll = {"@type": "CollectionPage", "name": EGL_BRAND, "url": SITE + EGL_PATH, "about": "Patrimoine religieux des villages de Nouvelle-Aquitaine",
            "author": {"@type": "Person", "name": "Nicolas Desperiers"}, "publisher": {"@id": SITE + "/#entreprise"},
            "spatialCoverage": [{"@type": "AdministrativeArea", "name": "Nouvelle-Aquitaine"}] + [x for x in (egl_city_ld(v['villes'][0]) for v in EGL_DEPTS.values()) if x],
            "hasPart": [{"@type": "WebPage", "name": f"{egl_titre(e)} · {egl_ville(e)}", "url": SITE + egl_url(e)} for d in order for e in by_dep[d]]}
    page(EGL_PATH, 'Photographe patrimoine en Nouvelle-Aquitaine : églises | Une Église Un Village',
         "Photos d'églises et de cathédrales en Nouvelle-Aquitaine : Landes, Pays basque, Béarn, Bordeaux, Pau, Bayonne… Patrimoine religieux au sol et vu du ciel, par Une Église Un Village.",
         body, cur=EGL_PATH, prio='0.8', schema=[crumbs_ld(hub), coll], img='og-drone-64-40.jpg', preload=egl_geo_meta('Nouvelle-Aquitaine', 44.84, -0.58))
    build_egl_depts(by_dep)

    # ---- une page par église
    for d in order:
        for e in by_dep[d]:
            dslug, dname, _ = DEPTS[d]
            c, ville, titre, url = egl_commune(e), egl_ville(e), egl_titre(e), egl_url(e)
            short = titre if ville in titre else f'{titre} · {ville}'
            items = hub + [(dname, egl_dep_url(d)), (short, url)]
            h1 = f'{esc(titre[:-len(ville)])}<em>{esc(ville)}</em>' if titre.endswith(ville) else f'{esc(titre)} <em>· {esc(ville)}</em>'
            photos = e['photos']
            figs = ''.join(f'<figure>{egl_pic(p, egl_alt(e, p, i), sizes="(max-width:900px) 100vw, 900px")}'
                           f'<figcaption>{esc(p.get("legende") or egl_alt(e, p, i))} · © {egl_credit(p)}</figcaption></figure>' for i, p in enumerate(photos[1:], 1))
            hist = ''.join(f'<p>{esc(x)}</p>' for x in (e.get('histoire') or []))
            if not hist:
                hist = f'<p>{esc(titre)} se dresse au cœur de {esc(ville)}, {prep(d)} {dname}. Repère du village depuis des générations, elle fait partie du patrimoine que je photographie pour {EGL_NAME}, au sol et vue du ciel.</p>'
            sheet = f'''<aside class="sheet"><h2>Fiche patrimoine</h2><dl><dt>Édifice</dt><dd>{esc(titre)}</dd><dt>Commune</dt><dd>{esc(ville)}{f" ({c['cp']})" if c.get('cp') else ''}</dd>
<dt>Département</dt><dd><a href="{egl_dep_url(d)}">{dname} ({d})</a></dd>{f'<dt>Vocable</dt><dd>{esc(e["vocable"])}</dd>' if e.get('vocable') else ''}{f'<dt>Époque</dt><dd>{esc(e["epoque"])}</dd>' if e.get('epoque') else ''}{f'<dt>Protection</dt><dd>{esc(e["protection"])}</dd>' if e.get('protection') else ''}
<dt>Photographe</dt><dd>Nicolas Desperiers</dd><dt>Utiliser une photo</dt><dd><a href="/contact">Licence sur demande</a></dd></dl></aside>'''
            near = sorted([x for x in EGLISES if x is not e and x.get('photos') and not x['slug'].startswith('_')], key=lambda x: km((egl_lat(e), egl_lon(e)), (egl_lat(x), egl_lon(x))))[:6]
            near_html = f'<section class="tight" aria-labelledby="h-near"><div class="wrap"><div class="sec-head"><span class="eyebrow">{EGL_NAME}</span><h2 id="h-near" style="font-size:clamp(1.8rem,3.5vw,2.4rem)">D\'autres églises à découvrir</h2></div><div class="egl-grid">{"".join(egl_card(x) for x in near)}</div><p class="ctas" style="margin-top:24px"><a class="btn ghost" href="{EGL_PATH}">Toute la collection</a></p></div></section>' if near else ''
            commune_link = f'<p>Besoin d\'images de la commune ? <a href="/drone-{c["slug"]}">Photographe, vidéaste et drone à {esc(ville)}</a>.</p>' if c else ''
            p0 = photos[0]
            body = EGL_CSS + egl_page_hero(e, items, h1, esc(e.get('accroche') or f"{titre if ville in titre else titre + ', ' + ville} ({dname}) : photos du patrimoine, au sol et vues du ciel par drone. Une Église Un Village by Drone 64/40.")) + f'''
<section aria-labelledby="h-hist"><div class="wrap split"><div class="prose"><span class="eyebrow">Patrimoine · {dname}</span><h2 id="h-hist" style="margin:12px 0 18px">L'église de {esc(ville)}</h2>{hist}{commune_link}</div>{sheet}</div></section>
{f'<section class="tight" aria-labelledby="h-ph"><div class="wrap" style="max-width:960px"><div class="sec-head"><span class="eyebrow">Photos</span><h2 id="h-ph" style="font-size:clamp(1.8rem,3.5vw,2.4rem)">{esc(titre)} en images</h2></div><div class="egl-photos">{figs}</div></div></section>' if figs else ''}
{near_html}{contact_block(ville)}'''
            church = {"@type": "Church", "name": f"{titre} ({ville})", "url": SITE + url,
                      "address": {"@type": "PostalAddress", "addressLocality": ville, "addressRegion": dname, "addressCountry": "FR", **({"postalCode": c['cp']} if c.get('cp') else {})},
                      "geo": {"@type": "GeoCoordinates", "latitude": egl_lat(e), "longitude": egl_lon(e)},
                      "image": [egl_imageobj(e, p, i, url) for i, p in enumerate(photos)]}
            tw = titre if ville in titre else f"{titre} à {ville}"
            title = f"{tw} ({d}) · photo patrimoine | {EGL_NAME}"
            if len(title) > 70: title = f"{tw} ({d}) · photo patrimoine"
            desc = f"{tw}, {dname} : photos du patrimoine religieux au sol et vues du ciel par drone. {EGL_BRAND}."
            church["containedInPlace"] = {"@type": "AdministrativeArea", "name": dname, "containedInPlace": {"@type": "AdministrativeArea", "name": "Nouvelle-Aquitaine"}}
            church["hasMap"] = f"https://www.google.com/maps/search/?api=1&query={egl_lat(e)},{egl_lon(e)}"
            page(url, title, desc, body, cur=EGL_PATH, prio='0.6', img=f"eglises/{p0['fichier']}.webp", schema=[crumbs_ld(items), church],
                 preload=egl_geo_meta(f"{ville}, {dname}", egl_lat(e), egl_lon(e)))
            IMG_SITEMAP.append((url, [(SITE + f"/img/eglises/{p['fichier']}.webp", egl_alt(e, p, i)) for i, p in enumerate(photos)]))

def egl_lat(e): return e.get('lat') or egl_commune(e).get('lat', BASE[0])
def egl_lon(e): return e.get('lon') or egl_commune(e).get('lon', BASE[1])
def egl_for_commune(slug): return [e for e in EGLISES if e.get('commune') == slug and e.get('photos')]

GAL_ALTS = ["Chœur et vitraux d'une église de village du Sud-Ouest", "Nef d'une église de village, lumière des vitraux",
            "Retable et chapelle d'une église du Sud-Ouest", "Intérieur d'une église de village de Nouvelle-Aquitaine"]
def egl_gallery():
    g = next((e for e in EGLISES if e['slug'] == '_galerie'), None)
    if not g or not g.get('photos'): return ''
    figs = ''.join(f'<figure>{egl_pic(p, p.get("alt") or GAL_ALTS[i % len(GAL_ALTS)], sizes="(max-width:640px) 100vw, 33vw")}</figure>' for i, p in enumerate(g['photos']))
    return (f'<section class="tight" aria-labelledby="h-fil"><div class="wrap"><div class="sec-head"><span class="eyebrow">Galerie</span><h2 id="h-fil">Au fil des villages</h2>'
            f'<p class="lede">Chœurs, nefs, retables, crèches et lumières de vitraux : d\'autres églises photographiées au fil de mes déplacements, dans les Landes, au Pays basque et en Béarn.</p></div>'
            f'<div class="pgrid">{figs}</div></div></section>')


def build_image_sitemap():
    if not IMG_SITEMAP: return
    x = ''.join(f'<url><loc>{SITE}{u}</loc>' + ''.join(f'<image:image><image:loc>{esc(i)}</image:loc></image:image>' for i, _ in imgs) + '</url>' for u, imgs in IMG_SITEMAP)
    open(OUT + '/sitemap-images.xml', 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">' + x + '</urlset>\n')

def egl_band():
    return (f'<section class="tight" aria-labelledby="h-eglb"><div class="wrap"><div class="sec-head"><span class="eyebrow">Projet patrimoine</span>'
            f'<h2 id="h-eglb" style="font-size:clamp(1.8rem,3.5vw,2.4rem)">{EGL_BRAND}</h2><p class="lede">Les églises de nos villages photographiées au sol et vues du ciel, '
            f'des Landes au Pays basque. Une collection de photos patrimoine qui grandit à chaque déplacement.</p></div>'
            f'<p class="ctas"><a class="btn" href="{EGL_PATH}">Voir les églises</a></p></div></section>')

# ---- ouverture immersive : le mur s'éclaire, puis les couleurs du vitrail s'allument
EGL_HERO_IMG = 'vitrail-eglise-landes-une-eglise-un-village'
EGL_IMM = '''<style>
@property --r{syntax:'<percentage>';inherits:true;initial-value:0%}
.egl-imm{position:relative;height:100vh;height:100svh;min-height:560px;overflow:hidden;background:#0b0907;color:#fff;--r:0%;--k:0}
.egl-imm .bg{position:absolute;inset:-40px;background-size:cover;background-position:center;filter:blur(38px) brightness(calc(.14 + var(--k)*.12)) saturate(calc(var(--k)*.8));transform:scale(1.1)}
.egl-imm .stage{position:absolute;top:0;bottom:0;left:50%;height:100%;aspect-ratio:2/3;transform:translateX(-50%) scale(calc(1.06 - var(--k)*.06));transform-origin:51% 52%}
.egl-imm .stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 50%}
.egl-imm .base{filter:grayscale(1) sepia(.75) brightness(calc(.25 + var(--w,0)*.8)) contrast(1.05)}
.egl-imm .col{-webkit-mask-image:radial-gradient(ellipse 60% 75% at 51% 52%,#000 calc(var(--r) - 22%),transparent var(--r));mask-image:radial-gradient(ellipse 60% 75% at 51% 52%,#000 calc(var(--r) - 22%),transparent var(--r))}
.egl-imm .glow{position:absolute;left:51%;top:52%;width:70%;aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(circle,rgba(120,170,255,.35),rgba(255,180,90,.12) 45%,transparent 70%);mix-blend-mode:screen;opacity:calc(var(--k)*.9);pointer-events:none}
.egl-imm .stage::after{content:"";position:absolute;inset:0;box-shadow:inset 0 0 120px 60px #0b0907;pointer-events:none}
.egl-imm .txt{position:absolute;inset:auto 0 0 0;padding:0 0 clamp(28px,6vh,64px);z-index:2;background:linear-gradient(transparent,rgba(11,9,7,.85) 55%)}
.egl-imm .txt .wrap>*{opacity:var(--t,0);transform:translateY(calc((1 - var(--t,0))*14px));transition:opacity .9s,transform .9s}
.egl-imm .logo{width:clamp(150px,18vw,230px);height:auto;display:block;margin-bottom:10px}
.egl-imm h1{color:#fff}.egl-imm .intro{max-width:46ch;color:rgba(255,255,255,.86)}
.egl-imm .crumbs a,.egl-imm .crumbs li{color:rgba(255,255,255,.7)}
.egl-imm .cue{position:absolute;right:24px;bottom:22px;z-index:3;font:600 .7rem/1 var(--mono,monospace);letter-spacing:.2em;color:rgba(255,255,255,.7);text-decoration:none}
.egl-imm .credit{position:absolute;right:24px;top:84px;z-index:3;font-size:.72rem;color:rgba(255,255,255,.55)}
@media (min-width:1000px){.egl-imm .txt{inset:0 auto 0 0;width:min(46vw,620px);display:flex;align-items:center;padding:0;background:linear-gradient(90deg,rgba(11,9,7,.88) 55%,transparent)}
 .egl-imm .stage{left:62%}}
@media (max-width:999px){.egl-imm .stage{left:0;right:0;bottom:34%;width:100%;aspect-ratio:auto;transform:none}.egl-imm .stage img{object-position:50% 46%}.egl-imm .stage::after{box-shadow:inset 0 -60px 60px -10px #0b0907}.egl-imm .logo{width:120px}.egl-imm .txt{background:linear-gradient(transparent,#0b0907 18%)}.egl-imm .txt .wrap{padding-top:24px}}
@media (prefers-reduced-motion:reduce){.egl-imm{--r:185%;--k:1;--t:1;--w:1}}
</style>'''
EGL_IMM_JS = '''<script>(()=>{const s=document.querySelector('[data-egl]');if(!s)return;
if(matchMedia('(prefers-reduced-motion: reduce)').matches){s.style.setProperty('--t',1);return}
const T=6200,t0=performance.now();let done=false;
const ease=x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2;
function f(now){const time=Math.min(1,(now-t0)/T),sc=Math.min(1,scrollY/(innerHeight*.6));
 const w=Math.max(ease(Math.min(1,time/.28)),sc),p=Math.max(ease(Math.max(0,(time-.3)/.7)),sc);
 s.style.setProperty('--w',w.toFixed(3));
 s.style.setProperty('--r',(p*185).toFixed(1)+'%');s.style.setProperty('--k',p.toFixed(3));
 if(time>.4)s.style.setProperty('--t',1);
 if(p<1)requestAnimationFrame(f);else done=true}
requestAnimationFrame(f);addEventListener('scroll',()=>{if(done)return},{passive:true})})()</script>'''

def egl_imm_hero(items, h1, intro, src_s, src_l, ws, wl, alt, logo=True, credit='© Regards 64/40'):
    imgs = f'srcset="{src_s} {ws}w, {src_l} {wl}w" sizes="(min-width:1000px) 67vh, 100vw" src="{src_s}"'
    lg = f'<img class="logo" src="/img/une-eglise-un-village-logo-blanc.png" alt="Logo Une Église Un Village by Drone 64/40" width="854" height="738">' if logo else ''
    return (EGL_IMM + f'<section class="egl-imm" data-egl aria-label="{EGL_NAME}"><div class="bg" style="background-image:url({src_s})"></div>'
            f'<div class="stage"><img class="base" {imgs} alt="" aria-hidden="true" fetchpriority="high"><img class="col" {imgs} alt="{esc(alt)}"><span class="glow"></span></div>'
            f'<div class="txt"><div class="wrap">{lg}{crumbs_html(items)}<h1>{h1}</h1><p class="intro">{intro}</p></div></div>'
            f'<span class="credit">{credit}</span><a class="cue" href="#h-hist">DESCENDRE</a></section>' + EGL_IMM_JS)

EGL_SCROLL = '''<style>
.egl-scr{--ink:#0d0201;position:relative;height:300vh;padding:0;background:var(--ink);color:#fff;--p:0}
.egl-scr .pin{position:sticky;top:0;height:100vh;height:100svh;min-height:560px;overflow:hidden}
.egl-scr .bg{position:absolute;inset:-40px;background-size:cover;background-position:center;filter:blur(40px) brightness(.32);transform:scale(1.1)}
.egl-scr .stage{position:absolute;top:0;bottom:0;left:calc(50% + var(--t,0)*12%);aspect-ratio:2/3;transform:translateX(-50%) scale(calc(1.08 - var(--p)*.08));transform-origin:50% 72%}
.egl-scr .stage img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.egl-scr .on{-webkit-mask-image:radial-gradient(ellipse 34% 52% at 51% 74%,#000 calc(var(--p)*190% - 30%),transparent calc(var(--p)*190%));mask-image:radial-gradient(ellipse 34% 52% at 51% 74%,#000 calc(var(--p)*190% - 30%),transparent calc(var(--p)*190%))}
.egl-scr .glow{position:absolute;left:54%;top:70%;width:80%;aspect-ratio:1;transform:translate(-50%,-50%);border-radius:50%;background:radial-gradient(circle,rgba(255,200,120,.32),rgba(255,140,60,.1) 45%,transparent 70%);mix-blend-mode:screen;opacity:calc(var(--p)*1);pointer-events:none}
.egl-scr .stage::after{content:"";position:absolute;inset:0;box-shadow:inset 0 0 110px 50px var(--ink,#0d0201);pointer-events:none}
.egl-scr .txt{position:absolute;inset:0 auto 0 0;width:min(46vw,620px);display:flex;align-items:center;z-index:2;background:linear-gradient(90deg,rgba(13,2,1,.9) 55%,transparent);background:none;pointer-events:none}
.egl-scr .txt::before{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(90deg,var(--ink) 55%,transparent);opacity:var(--t,0)}
.egl-scr .txt .wrap>:not(.logo){opacity:var(--t,0);transform:translateY(calc((1 - var(--t,0))*24px))}
.egl-scr.done .txt{pointer-events:auto}
.egl-scr .logo{width:clamp(150px,18vw,230px);height:auto;display:block;margin-bottom:10px}
.egl-scr h1{color:#fff}.egl-scr .intro{max-width:46ch;color:rgba(255,255,255,.86)}
.egl-scr .crumbs a,.egl-scr .crumbs li{color:rgba(255,255,255,.7)}
.egl-scr .hint{position:absolute;left:50%;bottom:22px;transform:translateX(-50%);z-index:3;font:600 .7rem/1 var(--mono,monospace);letter-spacing:.22em;color:rgba(255,255,255,.75);opacity:calc(1 - var(--p)*2.5);text-align:center}
.egl-scr .hint::after{content:"";display:block;width:1px;height:34px;margin:10px auto 0;background:linear-gradient(#fff,transparent);animation:eglh 1.6s infinite}
@keyframes eglh{0%{transform:scaleY(0);transform-origin:top}50%{transform:scaleY(1);transform-origin:top}51%{transform-origin:bottom}100%{transform:scaleY(0);transform-origin:bottom}}
.egl-scr .logo-m{display:none}
.egl-scr .credit{opacity:var(--t,0);position:absolute;right:24px;top:84px;z-index:3;font-size:.72rem;color:rgba(255,255,255,.55)}
@media (max-width:999px){.egl-scr .stage{left:0;right:0;bottom:calc(var(--t,0)*36%);width:100%;aspect-ratio:auto;transform:scale(calc(1.08 - var(--p)*.08))}.egl-scr .stage img{object-position:50% 62%}
 .egl-scr .stage::after{box-shadow:inset 0 -60px 60px -10px var(--ink,#0d0201)}.egl-scr .txt{inset:auto 0 0 0;width:auto;display:block;padding:20px 0 70px}.egl-scr .txt::before{background:linear-gradient(transparent,var(--ink) 14%)}.egl-scr .txt .logo{display:none}.egl-scr .logo-m{display:block;position:absolute;top:84px;left:50%;transform:translateX(-50%);width:150px;height:auto;z-index:3;filter:drop-shadow(0 2px 12px rgba(0,0,0,.6))}.egl-scr .logo{width:110px}}
@media (prefers-reduced-motion:reduce){.egl-scr{height:auto;--p:1;--t:1}.egl-scr .pin{position:relative}}
</style>'''
EGL_SCROLL_JS = '''<script>(()=>{const s=document.querySelector('[data-egl-scroll]');if(!s||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
let q=false;const f=()=>{q=false;const r=s.getBoundingClientRect(),h=s.offsetHeight-innerHeight;
const x=Math.min(1,Math.max(0,-r.top/(h*.9))),p=Math.min(1,x/.7),t=Math.min(1,Math.max(0,(x-.72)/.25));s.style.setProperty('--p',p.toFixed(3));s.style.setProperty('--t',t.toFixed(3));s.classList.toggle('done',t>.5)};
addEventListener('scroll',()=>{if(!q){q=true;requestAnimationFrame(f)}},{passive:true});addEventListener('resize',f);f()})()</script>'''

def egl_hub_hero(items, intro):
    a = "Vitrail en losanges d'une église romane, la lumière colorée se pose sur le mur de pierre, photo Une Église Un Village"
    on, off = '/img/eglises/vitrail-lumiere-une-eglise-un-village', '/img/eglises/vitrail-eteint-une-eglise-un-village'
    ss = lambda b: f'srcset="{b}-1100.webp 733w, {b}.webp 1400w" sizes="(min-width:1000px) 67vh, 100vw" src="{b}-1100.webp"'
    return (EGL_SCROLL + f'<section class="egl-scr" data-egl-scroll aria-label="{EGL_NAME}"><div class="pin">'
            f'<div class="stage"><img {ss(off)} alt="" aria-hidden="true" fetchpriority="high"><img class="on" {ss(on)} alt="{esc(a)}"><span class="glow"></span></div>'
            f'<div class="txt"><div class="wrap"><img class="logo" src="/img/une-eglise-un-village-logo-blanc.png" alt="Logo Une Église Un Village by Drone 64/40" width="854" height="738">'
            f'{crumbs_html(items)}<h1>Une Église <em>Un Village</em></h1><p class="intro">{intro}</p></div></div>'
            f'<img class="logo-m" src="/img/une-eglise-un-village-logo-blanc.png" alt="" aria-hidden="true" width="854" height="738"><span class="credit">© Regards 64/40</span><span class="hint" aria-hidden="true">FAITES DÉFILER</span></div></section>' + EGL_SCROLL_JS)

def egl_page_hero(e, items, h1, intro):
    return egl_static_hero(e, items, h1, intro)
    p = e['photos'][0]; f = f"/img/eglises/{p['fichier']}"
    return egl_imm_hero(items, h1, intro, f + '-800.webp', f + '.webp', 800, 1600, egl_alt(e, p, 0), logo=False, credit='© ' + egl_credit(p))

def egl_static_hero(e, items, h1, intro):
    p = e['photos'][0]; f = f"/img/eglises/{p['fichier']}"
    imgs = f'srcset="{f}-800.webp 800w, {f}.webp 1600w" sizes="(min-width:1000px) 67vh, 100vw" src="{f}-800.webp"'
    return (EGL_SCROLL + f'<section class="egl-scr" style="height:auto;--p:1;--t:1"><div class="pin" style="position:relative"><div class="bg" style="background-image:url({f}-800.webp)"></div>'
            f'<div class="stage"><img {imgs} alt="{esc(egl_alt(e, p, 0))}" fetchpriority="high"></div>'
            f'<div class="txt"><div class="wrap">{crumbs_html(items)}<h1>{h1}</h1><p class="intro">{intro}</p></div></div>'
            f'<span class="credit">© {egl_credit(p)}</span></div></section>')

def egl_home_block():
    a = "Vitrail en losanges d'une église romane qui s'allume sur un mur de pierre, Une Église Un Village by Drone 64/40"
    on, off = '/img/eglises/vitrail-lumiere-une-eglise-un-village', '/img/eglises/vitrail-eteint-une-eglise-un-village'
    ss = lambda b: f'srcset="{b}-1100.webp 733w, {b}.webp 1400w" sizes="(min-width:1000px) 67vh, 100vw" src="{b}-1100.webp" loading="lazy" decoding="async"'
    return (EGL_SCROLL + f'<section class="egl-scr" data-egl-scroll aria-labelledby="h-egl-home"><div class="pin">'
            f'<div class="stage"><img {ss(off)} alt="" aria-hidden="true"><img class="on" {ss(on)} alt="{esc(a)}"><span class="glow"></span></div>'
            f'<div class="txt"><div class="wrap"><img class="logo" src="/img/une-eglise-un-village-logo-blanc.png" alt="Logo Une Église Un Village by Drone 64/40" width="854" height="738" loading="lazy">'
            f'<span class="eyebrow" style="color:rgba(255,255,255,.7)">Projet patrimoine</span><h2 id="h-egl-home" style="color:#fff;margin:10px 0 14px">Une Église <em>Un Village</em></h2>'
            f'<p class="intro">Les églises de nos villages photographiées au sol et vues du ciel, des Landes au Pays basque et jusqu\'à Bordeaux. Une collection de photos patrimoine qui grandit à chaque déplacement.</p>'
            f'<p class="ctas" style="margin-top:20px"><a class="btn" href="{EGL_PATH}">Découvrir les églises</a></p></div></div>'
            f'<img class="logo-m" src="/img/une-eglise-un-village-logo-blanc.png" alt="" aria-hidden="true" width="854" height="738" loading="lazy">'
            f'<span class="credit">© Regards 64/40</span><span class="hint" aria-hidden="true">FAITES DÉFILER</span></div></section>' + EGL_SCROLL_JS)


def egl_regions_html():
    cards = ''.join(f'<a class="sector" href="{egl_dep_url(d)}"><strong>{DEPTS[d][1]}</strong><span>{esc(", ".join(by_slug[v]["nom"] for v in g["villes"][:4] if v in by_slug))}…</span></a>' for d, g in EGL_DEPTS.items())
    big = [g['villes'][0] for g in EGL_DEPTS.values()] + ['biarritz', 'saint-jean-de-luz', 'arcachon', 'saint-emilion', 'sarlat', 'cognac', 'royan', 'dax']
    chips = '<ul class="chips">' + ''.join(f'<li><a href="/drone-{v}">{esc(by_slug[v]["nom"])}</a></li>' for v in big if v in by_slug) + '</ul>'
    return (f'<section class="band" aria-labelledby="h-reg-na"><div class="wrap"><div class="sec-head"><span class="eyebrow">Photographe patrimoine en Nouvelle-Aquitaine</span>'
            f'<h2 id="h-reg-na">Partout en Nouvelle-Aquitaine</h2><p class="lede">Basé à Cauneille, dans les Landes, je photographie églises, cathédrales et abbayes dans les douze départements de la région, au sol et par drone.</p></div>'
            f'<div class="sectors">{cards}</div><p class="zlab" style="margin-top:28px">Dans les grandes villes</p>{chips}</div></section>')

def egl_simple_hero(items, h1, intro, f, w_s, w_l, alt, credit):
    imgs = f'srcset="{f}-{w_s}.webp {w_s}w, {f}.webp {w_l}w" sizes="(min-width:1000px) 67vh, 100vw" src="{f}-{w_s}.webp"'
    return (EGL_SCROLL + f'<section class="egl-scr" style="height:auto;--p:1;--t:1"><div class="pin" style="position:relative"><div class="bg" style="background-image:url({f}-{w_s}.webp)"></div>'
            f'<div class="stage"><img {imgs} alt="{esc(alt)}" fetchpriority="high"></div>'
            f'<div class="txt"><div class="wrap">{crumbs_html(items)}<h1>{h1}</h1><p class="intro">{intro}</p></div></div>'
            f'<span class="credit">{credit}</span></div></section>')

def build_egl_depts(by_dep):
    for d, g in EGL_DEPTS.items():
        dslug, dname, _ = DEPTS[d]
        url = egl_dep_url(d); pre = prep(d)
        items = [('Accueil', '/'), (EGL_NAME, EGL_PATH), (dname, url)]
        es = by_dep.get(d, [])
        if es:
            p = es[0]['photos'][0]; hero = egl_simple_hero(items, f'Photographe patrimoine <em>{pre} {dname}</em>', '', f"/img/eglises/{p['fichier']}", 800, 1600, egl_alt(es[0], p, 0), '© ' + egl_credit(p))
        else:
            hero = egl_simple_hero(items, f'Photographe patrimoine <em>{pre} {dname}</em>', '', '/img/eglises/vitrail-lumiere-une-eglise-un-village', 1100, 1400, "Vitrail d'une église romane, Une Église Un Village", '© Regards 64/40')
        intro = f"Églises, cathédrales et abbayes {pre} {dname} : photos du patrimoine au sol et vues du ciel par drone. {EGL_BRAND}."
        hero = hero.replace('<p class="intro"></p>', f'<p class="intro">{esc(intro)}</p>')
        villes = [by_slug[v] for v in g['villes'] if v in by_slug]
        seen = set()
        def mon_li(n, c):
            ce = egl_for_commune(c) if c else []
            if ce and c not in seen:
                seen.add(c); return f'<li><a href="{egl_url(ce[0])}">{esc(n)} · photos</a></li>'
            return f'<li><a href="/drone-{c}">{esc(n)}</a></li>' if c in by_slug else f'<li><span>{esc(n)}</span></li>'
        mon = '<ul class="chips">' + ''.join(mon_li(n, c) for n, c in g['monuments']) + '</ul>'
        vchips = '<ul class="chips">' + ''.join(f'<li><a href="/drone-{v["slug"]}">{esc(v["nom"])}</a></li>' for v in villes) + f'<li><a class="all" href="/zones/{dslug}">Toutes les communes {pre} {dname} →</a></li></ul>'
        cards = (f'<div class="egl-grid">{"".join(egl_card(e) for e in es)}</div>' if es else
                 f'<p>Les premières églises {pre} {dname} arrivent dans la collection. Votre église n\'y est pas encore ? <a href="#contact">Proposez-la moi</a>.</p>')
        others = ''.join(f'<li><a href="{egl_dep_url(o)}">{DEPTS[o][1]}</a></li>' for o in EGL_DEPTS if o != d)
        faq = [(f"Photographiez-vous les églises {pre} {dname} ?", f"Oui. Je photographie le patrimoine religieux {pre} {dname} au sol, en lumière naturelle, et vu du ciel avec un drone déclaré, de {villes[0]['nom']} aux plus petits villages."),
               ("Une mairie ou une paroisse peut-elle commander des photos ?", "Oui : bulletin municipal, panneau patrimoine, office de tourisme, restauration ou anniversaire de la paroisse. Je vous envoie un devis sous 24 h, avec les droits d'utilisation précisés."),
               ("Peut-on utiliser une photo de la collection ?", "Oui, sur demande. Chaque photo est signée Regards 64/40 ou Drone 64-40 et peut faire l'objet d'une licence d'utilisation.")]
        body = EGL_CSS + hero + f'''
<section aria-labelledby="h-intro"><div class="wrap split"><div class="prose"><span class="eyebrow">{EGL_NAME} · {dname}</span><h2 id="h-intro" style="margin:12px 0 18px">Le patrimoine religieux {pre} {dname}</h2>
<p>{esc(g["txt"])}</p><h3 style="font-size:1.2rem;margin:22px 0 12px">Monuments à photographier</h3>{mon}</div>
<aside class="sheet"><h2>{dname}</h2><dl><dt>Région</dt><dd>Nouvelle-Aquitaine</dd><dt>Grandes villes</dt><dd>{esc(", ".join(v["nom"] for v in villes[:4]))}</dd><dt>Photos au sol</dt><dd>Regards 64/40</dd><dt>Vues aériennes</dt><dd>Drone 64-40, télépilote certifié EU</dd><dt>Devis</dt><dd>Gratuit, réponse sous 24 h</dd></dl></aside></div></section>
<section class="tight" aria-labelledby="h-egl-d"><div class="wrap"><div class="sec-head"><span class="eyebrow">La collection</span><h2 id="h-egl-d" style="font-size:clamp(1.8rem,3.5vw,2.4rem)">Églises photographiées {pre} {dname}</h2></div>{cards}</div></section>
<section class="tight" aria-labelledby="h-villes"><div class="wrap"><div class="sec-head"><span class="eyebrow">Zone d\'intervention</span><h2 id="h-villes" style="font-size:clamp(1.8rem,3.5vw,2.4rem)">Photographe patrimoine dans les villes {pre} {dname}</h2></div>{vchips}</div></section>
<section class="tight" aria-labelledby="h-autres"><div class="wrap"><div class="sec-head"><span class="eyebrow">Nouvelle-Aquitaine</span><h2 id="h-autres" style="font-size:clamp(1.8rem,3.5vw,2.4rem)">Les autres départements</h2></div><ul class="chips">{others}<li><a class="all" href="{EGL_PATH}">Toute la collection →</a></li></ul></div></section>
{faq_html(faq, f"Questions sur le patrimoine {pre} {dname}")}{contact_block()}'''
        main = villes[0]
        svc = {"@type": "Service", "name": f"Photographe patrimoine {pre} {dname}", "serviceType": ["Photographie du patrimoine", "Prise de vue aérienne par drone"],
               "provider": {"@id": SITE + "/#entreprise"},
               "areaServed": [{"@type": "AdministrativeArea", "name": dname, "containedInPlace": {"@type": "AdministrativeArea", "name": "Nouvelle-Aquitaine"}}] + [x for x in (egl_city_ld(v['slug']) for v in villes) if x]}
        coll = {"@type": "CollectionPage", "name": f"{EGL_NAME} · {dname}", "url": SITE + url, "isPartOf": {"@type": "CollectionPage", "url": SITE + EGL_PATH},
                "hasPart": [{"@type": "WebPage", "url": SITE + egl_url(e), "name": egl_titre(e)} for e in es]}
        title = f"Photographe patrimoine {pre} {dname} : églises et monuments | {EGL_NAME}"
        if len(title) > 75: title = f"Photographe patrimoine {pre} {dname} | {EGL_NAME}"
        desc = f"Photos d'églises, cathédrales et abbayes {pre} {dname} ({', '.join(v['nom'] for v in villes[:3])}…), au sol et par drone. {EGL_BRAND}."
        page(url, title, desc, body, cur=EGL_PATH, prio='0.7', schema=[crumbs_ld(items), coll, svc, faq_ld(faq)],
             preload=egl_geo_meta(f"{main['nom']}, {dname}", main['lat'], main['lon']))

EGL_MON_BY_CITY = {}
for _d, _g in EGL_DEPTS.items():
    for _n, _c in _g['monuments']:
        if _c: EGL_MON_BY_CITY.setdefault(_c, []).append((_n, _d))
for _d, _g in EGL_DEPTS.items():
    for _v in _g['villes']: EGL_MON_BY_CITY.setdefault(_v, [])
