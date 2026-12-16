#!/usr/bin/env python3
"""Svenske guidesider (vingpt.no/sv/<guide>/) bygget fra Sverige-katalogen. 11.12.2026.

Hvorfor: Sverige-appen ses nesten ikke (16 visninger i App Store på ti dager). Disse sidene
svarer på det svensker faktisk søker etter («vin till julbord», «bästa bubbel till nyår»), med
ekte viner fra Systembolagets faste sortiment rangert etter betyg, og peker til appen.

    python3 guider.py /Applications/vingpt/VinGPT/Resources-SE/catalog.sqlite
    python3 bygg.py          # sitemap + llms.txt tar med guidene (leser guider.json)

Regler: katalogen åpnes KUN lesende. Kilden til betygene navngis aldri («tusentals vindrickare»).
Bare fast sortiment (finns i de flesta butiker eller kan beställas dit). Minst 300 betyg.
Måttfull ton: ingen oppfordring til å drikke mer, ingen «billigst per liter».
"""
import datetime as dt, html, json, sqlite3, sys
from pathlib import Path

ROT = Path(__file__).parent
DOM = "https://vingpt.no"
MERKE = json.loads((ROT / "ikoner.json").read_text())["merke"]
SE_APP = "https://apps.apple.com/se/app/id6821568888?pt=129246957&ct=guide-{slug}&mt=8"
SE_PLAY = "https://play.google.com/store/apps/details?id=se.vingpt.app&referrer=utm_source%3Dguide-{slug}"
MIN_ANTALL = 300
MÅNED = ["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"]

GRUNN = "buyable=1 AND selection='Fast sortiment' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75"

# Hver guide: slug, tittel, beskrivelse, ingress, seksjoner (overskrift, SQL-vilkår, maks), FAQ.
GUIDER = [
  dict(slug="nyar", kort="Bubbel till nyår",
       tittel="Bästa bubbel till nyår på Systembolaget – rankat efter betyg",
       beskr="Champagne, cava, prosecco och crémant i Systembolagets fasta sortiment, rankade efter betyg från tusentals vindrickare.",
       h1="Bästa bubbel till nyår på Systembolaget",
       ingress="Mousserande viner i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare. Fast sortiment finns i många butiker och kan beställas till din butik.",
       seksjoner=[("Champagne under 600 kr", "category='musserende_vin' AND district='Champagne' AND price <= 600", 8),
                  ("Bubbel under 150 kr – cava, prosecco och crémant", "category='musserende_vin' AND (district IS NULL OR district!='Champagne') AND price <= 150", 8),
                  ("Alkoholfritt bubbel", "category='alkoholfritt' AND (name LIKE '%parkling%' OR name LIKE '%pumante%' OR name LIKE '%ousser%' OR name LIKE '%Brut%' OR name LIKE '%Cava%')", 5, 100)],
       faq=[("Vilken champagne är bäst på Systembolaget?", "Bland champagnerna under 600 kr i Systembolagets fasta sortiment ligger {topp:Champagne under 600 kr} högst i betyg just nu. Listan ovan visar fler, med pris och antal betyg."),
            ("Finns det bra bubbel under 150 kr?", "Ja. Cava, prosecco och crémant ger mycket för pengarna. Högst betyg under 150 kr har just nu {topp:Bubbel under 150 kr – cava, prosecco och crémant}."),
            ("Finns det bra alkoholfritt bubbel?", "Ja. Bland de alkoholfria mousserande vinerna i 75 cl i fasta sortimentet har {topp:Alkoholfritt bubbel} högst betyg just nu. I appen slår du på Alkoholfritt i avancerad sökning och ser allt din butik har."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="julbord", kort="Vin till julbordet",
       tittel="Vin till julbord och julskinka – bäst betyg på Systembolaget",
       beskr="Röda och vita viner till julbord och julskinka: Systembolagets förslag till buffémat och fläsk, rankade efter betyg från tusentals vindrickare.",
       h1="Vin till julbordet och julskinkan",
       ingress="Ett julbord har många smaker på en gång – sill, lax, skinka, köttbullar. Då passar ett mångsidigt vin med frukt och frisk syra. Systembolaget har ingen egen kategori för julbord; listorna här bygger på vinerna de anger passar till buffémat (många rätter samtidigt) och till fläsk (julskinkan), rankade efter betyg.",
       seksjoner=[("Rött till julbordet (buffémat)", "category='rødvin' AND pairings LIKE '%Y%' AND price <= 200", 6),
                  ("Vitt till julbordet (buffémat)", "category='hvitvin' AND pairings LIKE '%Y%' AND price <= 200", 6),
                  ("Rött till julskinkan (fläsk)", "category='rødvin' AND pairings LIKE '%Q%' AND price <= 200", 6),
                  ("Vitt till julskinkan (fläsk)", "category='hvitvin' AND pairings LIKE '%Q%' AND price <= 200", 6)],
       faq=[("Vilket vin passar till julbord?", "Ett mångsidigt vin med frukt och frisk syra klarar flest rätter, till exempel en lätt, fruktig röd eller en torr vit. Bland vinerna Systembolaget anger till buffémat har {topp:Rött till julbordet (buffémat)} (rött) och {topp:Vitt till julbordet (buffémat)} (vitt) högst betyg just nu."),
            ("Vilket vin passar till julskinka?", "Skinkan är fet och salt – frukt och syra lyfter den. Bland vinerna Systembolaget anger till fläsk har {topp:Rött till julskinkan (fläsk)} (rött) och {topp:Vitt till julskinkan (fläsk)} (vitt) högst betyg just nu."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="vin-till-lax", kort="Vin till lax",
       tittel="Vin till lax och fisk – bäst betyg på Systembolaget",
       beskr="Vita och rosa viner som passar till lax och fisk, rankade efter betyg från tusentals vindrickare. Systembolagets fasta sortiment.",
       h1="Vin till lax och fisk",
       ingress="Fisk har en delikat smak – frisk syra och lite tanniner passar bäst. Här är vinerna Systembolaget anger passar till fisk, rankade efter betyg.",
       seksjoner=[("Vitt till lax och fisk", "category='hvitvin' AND pairings LIKE '%C%' AND price <= 200", 10),
                  ("Rosé till lax", "category='rosévin' AND pairings LIKE '%C%' AND price <= 200", 5)],
       faq=[("Vilket vin passar till lax?", "Ett friskt vitt vin – chardonnay, riesling eller sauvignon blanc – eller en torr rosé. Högst betyg just nu: {topp:Vitt till lax och fisk}."),
            ("Kan man dricka rött vin till lax?", "Ja, om det är lätt och har lite tanniner, till exempel pinot noir. Kraftiga röda viner gör fisken metallisk."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="vin-till-alg", kort="Vin till älg och vilt",
       tittel="Vin till älg och vilt – bäst betyg på Systembolaget",
       beskr="Röda viner till älg, hjort och annat vilt, rankade efter betyg från tusentals vindrickare. Systembolagets fasta sortiment.",
       h1="Vin till älg och vilt",
       ingress="Älg och hjort är magert och kraftigt – mörk frukt och fyllighet passar. Här är vinerna Systembolaget anger passar till vilt, rankade efter betyg.",
       seksjoner=[("Rött till älg och vilt", "category='rødvin' AND (pairings LIKE '%H%' OR pairings LIKE '%G%') AND price <= 250", 10)],
       faq=[("Vilket vin passar till älg?", "Ett fylligt rött vin med mörk frukt, till exempel från Rhône, Piemonte eller Rioja. Högst betyg just nu: {topp:Rött till älg och vilt}."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="basta-roda-vinet-under-150", kort="Bästa röda under 150 kr",
       tittel="Bästa röda vinet under 150 kr på Systembolaget",
       beskr="De röda vinerna under 150 kr i Systembolagets fasta sortiment med högst betyg från tusentals vindrickare.",
       h1="Bästa röda vinet under 150 kr",
       ingress="De röda vinerna under 150 kr i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare.",
       seksjoner=[("Rött under 150 kr", "category='rødvin' AND price <= 150", 12)],
       faq=[("Vilket är det bästa röda vinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Rött under 150 kr}. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="basta-vita-vinet-under-150", kort="Bästa vita under 150 kr",
       tittel="Bästa vita vinet under 150 kr på Systembolaget",
       beskr="De vita vinerna under 150 kr i Systembolagets fasta sortiment med högst betyg från tusentals vindrickare.",
       h1="Bästa vita vinet under 150 kr",
       ingress="De vita vinerna under 150 kr i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare.",
       seksjoner=[("Vitt under 150 kr", "category='hvitvin' AND price <= 150", 12)],
       faq=[("Vilket är det bästa vita vinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Vitt under 150 kr}. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
]


def hent(db, vilkår, maks, minst=MIN_ANTALL):
    # Samme sortering som appen (`Catalog.ratingUttrykk`): årgangens betyg når minst 100 står bak det.
    vis = "CASE WHEN vivino_aargang_antall >= 100 THEN vivino_aargang_rating ELSE vivino_rating END"
    ant = "CASE WHEN vivino_aargang_antall >= 100 THEN vivino_aargang_antall ELSE vivino_count END"
    rader = db.execute(f"""SELECT name, producer, price, year, country, district, {vis}, {ant}, url
        FROM products WHERE {GRUNN} AND {vilkår} AND {ant} >= ?
        ORDER BY {vis} DESC, {ant} DESC, name, code""", (minst, minst)).fetchall()
    ut, sett = [], set()
    for r in rader:
        if r[0] in sett:
            continue
        sett.add(r[0])
        ut.append(r)
        if len(ut) == maks:
            break
    return ut


def kr(p):
    return f"{p:.0f} kr" if p == int(p) else f"{p:.2f} kr".replace(".", ",")


def betyg(b):
    return f"{b:.1f}".replace(".", ",")


def side(g, data, dato):
    e = html.escape
    slug = g["slug"]
    url = f"{DOM}/sv/{slug}/"
    app, play = SE_APP.format(slug=slug), SE_PLAY.format(slug=slug)
    def topp(navn):
        v = data.get(navn) or []
        return f"{v[0][0]} ({kr(v[0][2])})" if v else "–"
    import re
    faq = [(q, re.sub(r"\{topp:([^}]*)\}", lambda m: topp(m.group(1)), a)) for q, a in g["faq"]]
    deler, liste = [], []
    for navn, *_ in g["seksjoner"]:
        viner = data.get(navn) or []
        if len(viner) < 3:      # for tynt til en liste; kan fortsatt nevnes i et svar ({topp:…})
            continue
        rader = []
        for i, (n, prod, pris, år, land, distr, b, ant, lenke) in enumerate(viner, 1):
            opphav = ", ".join(x for x in (land, distr) if x)
            årtekst = f" {år}" if år else ""
            antall = f"{ant:,}".replace(",", "\u202f")
            under = " · ".join(x for x in (opphav, f"{antall} betyg") if x)
            rader.append(f'<li><span class="nr">{i}</span><div><a href="{e(lenke)}" rel="nofollow">{e(n)}</a>{e(årtekst)}'
                         f'<small>{e(under)}</small></div>'
                         f'<span class="tall"><b>{betyg(b)}</b><span>{kr(pris)}</span></span></li>')
            liste.append({"@type": "ListItem", "position": len(liste) + 1, "name": n + årtekst, "url": lenke})
        deler.append(f'<h2>{e(navn)}</h2>\n<ol class="vinlista">\n' + "\n".join(rader) + "\n</ol>")
    andre = " · ".join(f'<a href="../{x["slug"]}/">{e(x["kort"])}</a>' for x in GUIDER if x["slug"] != slug)
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "inLanguage": "sv", "url": url,
         "dateModified": dato.isoformat(), "description": g["beskr"], "publisher": {"@id": f"{DOM}/#utgiver"},
         "about": {"@type": "MobileApplication", "@id": f"{DOM}/sv/#app", "name": "VinGPT"}},
        {"@context": "https://schema.org", "@type": "ItemList", "name": g["h1"], "itemListElement": liste},
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": "sv",
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "VinGPT", "item": f"{DOM}/sv/"},
            {"@type": "ListItem", "position": 2, "name": g["kort"], "item": url}]},
    ]
    ldtekst = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    faqtekst = "".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>\n" for q, a in faq)
    datotekst = f"{dato.day} {MÅNED[dato.month - 1]} {dato.year}"
    return f"""<!doctype html>
<html lang="sv">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(g['tittel'])}</title>
<meta name="description" content="{e(g['beskr'])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(g['tittel'])}">
<meta property="og:description" content="{e(g['beskr'])}">
<meta property="og:image" content="{DOM}/bilder/sv/kort.jpg">
<meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="sv_SE">
<meta property="og:site_name" content="VinGPT">
<meta name="apple-itunes-app" content="app-id=6821568888, affiliate-data=pt=129246957&ct=guide-{slug}">
<meta name="theme-color" content="#150709">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="../../felles.css?v=20261126">
<style>
.guide h1 {{ font-size:clamp(1.9rem,4vw,2.7rem); color:#fff; margin:.2em 0 .3em; }}
.guide .ingress {{ text-align:left; margin:0 0 1em; }}
.vinlista {{ list-style:none; padding:0; margin:0 0 2em; }}
.vinlista li {{ display:grid; grid-template-columns:1.6em 1fr auto; gap:12px; align-items:center; padding:12px 0; border-bottom:1px solid rgba(255,255,255,.08); }}
.vinlista .nr {{ color:var(--dempet); font-weight:600; }}
.vinlista a {{ color:#fff; text-decoration:none; font-weight:600; }}
.vinlista a:hover {{ color:var(--gull); }}
.vinlista small {{ display:block; color:var(--dempet); font-size:.82rem; font-weight:400; }}
.vinlista .tall {{ text-align:right; white-space:nowrap; }}
.vinlista .tall b {{ display:block; color:var(--gull); font-size:1.15rem; }}
.vinlista .tall span {{ color:var(--tekst); font-size:.95rem; }}
.guide .tilapp {{ margin:0 0 1.6em; }}
.guide .ruta {{ background:var(--flate, rgba(255,255,255,.04)); border-radius:14px; padding:20px 22px; margin:2em 0; }}
.guide .andre {{ color:var(--dempet); font-size:.95rem; }}
</style>
<script src="/besok.js" defer></script>
{ldtekst}</head>
<body>
<main class="guide">
<div class="topp">
<a class="merke" href="../">{MERKE}<span class="merkenavn">VinGPT</span></a>
<nav><a href="../">Om appen</a></nav>
</div>

<h1>{e(g['h1'])}</h1>
<p class="ingress">{e(g['ingress'])}</p>
<p class="krav">Priser och betyg uppdaterade {datotekst}. Minst {MIN_ANTALL} betyg per vin. Alla viner i 75 cl.</p>
<p class="tilapp"><a href="#app">Se vilka av vinerna din egen butik har i lager →</a></p>

{chr(10).join(deler)}

<div class="ruta" id="app">
<h2>Finns det i lager i din butik?</h2>
<p>Listorna gäller hela Sveriges sortiment. I appen VinGPT väljer du din egen Systembolagsbutik och ser vinerna som finns i lager just där, rankade på samma sätt. Du kan också fråga sommeliern, till exempel ”bubbel till nyår under 200 kr”.</p>
<div class="knapper"><a class="appstore" href="{e(app)}">Hämta i App Store</a><a class="appstore play" href="{e(play)}">Hämta på Google Play</a></div>
</div>

<section class="faq">
<h2>Vanliga frågor</h2>
{faqtekst}</section>

<p class="andre">Fler guider: {andre}</p>

<footer>
<a href="../">VinGPT för Sverige</a> · <a href="../integritet/">Integritetspolicy</a><br>
VinGPT är oberoende av Systembolaget och säljer inte alkohol. Betygen kommer från tusentals vanliga vindrickare, inte från en enskild recensent.
</footer>
</main>
</body>
</html>
"""


def main():
    if len(sys.argv) != 2:
        sys.exit("bruk: python3 guider.py <sti til Sverige-katalogen>")
    db = sqlite3.connect(f"file:{Path(sys.argv[1]).resolve()}?mode=ro", uri=True)
    bygget = (db.execute("SELECT value FROM meta WHERE key='built_at'").fetchone() or [None])[0]
    dato = dt.date.fromisoformat(bygget[:10]) if bygget else dt.date.today()
    oversikt = []
    for g in GUIDER:
        data = {s[0]: hent(db, *s[1:]) for s in g["seksjoner"]}
        ut = ROT / "sv" / g["slug"] / "index.html"
        ut.parent.mkdir(parents=True, exist_ok=True)
        ut.write_text(side(g, data, dato))
        print("skrev", ut.relative_to(ROT), {k: len(v) for k, v in data.items()})
        oversikt.append({"sti": f"sv/{g['slug']}/", "kort": g["kort"], "tittel": g["tittel"]})
    (ROT / "guider.json").write_text(json.dumps(oversikt, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
