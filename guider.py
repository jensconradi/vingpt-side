#!/usr/bin/env python3
"""Guidesider: svenske (vingpt.no/sv/<guide>/, 11.12.2026) og norske (vingpt.no/<guide>/, 16.12.2026),
bygget fra hvert lands katalog.

Hvorfor: Sverige-appen ses nesten ikke (16 visninger i App Store på ti dager). Disse sidene
svarer på det svensker faktisk søker etter («vin till julbord», «bästa bubbel till nyår»), med
ekte viner fra Systembolagets faste sortiment rangert etter betyg, og peker til appen.

    python3 guider.py                         # begge markeder fra de bundlede katalogene
    python3 guider.py no [sti/til/catalog.sqlite]
    python3 guider.py sv [sti/til/catalog.sqlite]
    python3 bygg.py          # forsider, sitemap + llms.txt tar med guidene (leser guider.json)

Regler: katalogen åpnes KUN lesende. Kilden til betygene navngis aldri («tusentals vindrickare»).
Bare fast sortiment (Sverige: «Fast sortiment»; Norge: «Basisutvalget», som polet har i de fleste
butikker eller kan bestille dit). Minst 300 vurderinger. Måtehold: ingen oppfordring til å drikke mer,
ingen «billigst per liter»; på norsk heller ingen «tilbud/kupp/billig» (alkoholreklameforbudet).
Oppfriskning: se docs i hovedrepoet (ukentlig kjøring etter katalogbyggene er IKKE koblet på ennå).
"""
import datetime as dt, html, json, sqlite3, sys
from pathlib import Path

ROT = Path(__file__).parent
DOM = "https://vingpt.no"
MERKE = json.loads((ROT / "ikoner.json").read_text())["merke"]

MIN_ANTALL = 300

# Per marked: katalog, grunnvilkår, tekster og lenker. Svensk output skal ikke endres av norsk støtte.
MARKED = {
  "sv": dict(
    kat="/Applications/vingpt/VinGPT/Resources-SE/catalog.sqlite", pre="sv/", lang="sv", locale="sv_SE", css="../../felles.css?v=20261126",
    grunn="buyable=1 AND selection='Fast sortiment' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75",
    app="https://apps.apple.com/se/app/id6821568888?pt=129246957&ct=guide-{slug}&mt=8", appid="6821568888",
    play="https://play.google.com/store/apps/details?id=se.vingpt.app&referrer=utm_source%3Dguide-{slug}",
    og="/bilder/sv/kort.jpg", appnode="/sv/#app", rot="/sv/", personvern=("integritet", "Integritetspolicy"),
    måneder=["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"],
    dato="{d} {m} {y}", vurd="betyg", krone="sv", urlpre="",
    kilde="Alla viner på sidan kommer från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt och som du kan köpa i butik eller beställa till din butik.",
    om="Om appen", krav="Priser och betyg uppdaterade {dato}. Minst {min} betyg per vin. Alle viner i 75 cl.".replace("Alle", "Alla"),
    tilapp="Se vilka av vinerna din egen butik har i lager →",
    boks_h="Finns det i lager i din butik?",
    boks_p="Listorna gäller hela Systembolagets fasta sortiment. I appen VinGPT väljer du din egen Systembolagsbutik och ser vinerna som finns i lager just där, rankade på samma sätt. Du kan också fråga sommeliern, till exempel ”bubbel till nyår under 200 kr”.",
    appknapp="Hämta i App Store", playknapp="Hämta på Google Play", faq_h="Vanliga frågor", fler="Fler guider",
    bunn_rot="VinGPT för Sverige",
    bunn_tekst="VinGPT är oberoende av Systembolaget och säljer inte alkohol. Betygen kommer från tusentals vanliga vindrickare, inte från en enskild recensent.",
    mer="", guider=None),
  "no": dict(
    kat="/Applications/vingpt/VinGPT/Resources/catalog.sqlite", pre="", lang="nb", locale="nb_NO", css="../felles.css?v=20261216",
    grunn="buyable=1 AND selection='Basisutvalget' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75",
    app="https://apps.apple.com/no/app/id6796675360?pt=129246957&ct=guide-{slug}&mt=8", appid="6796675360",
    play="https://play.google.com/store/apps/details?id=no.vingpt.app&referrer=utm_source%3Dguide-{slug}",
    og="/godvin/kort.jpg", appnode="/#app", rot="/", personvern=("personvern", "Personvernerklæring"),
    måneder=["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "desember"],
    dato="{d}. {m} {y}", vurd="vurderinger", krone="no", urlpre="https://www.vinmonopolet.no",
    kilde="Alle vinene på siden er fra Vinmonopolets basisutvalg – vinene polet fører fast, og som du kan kjøpe i butikk eller bestille til din butikk.",
    om="Om appen", krav="Sist oppdatert {dato}. Minst {min} vurderinger per vin. Alle viner i 75 cl.",
    tilapp="Se hva som står på hylla i din butikk i VinGPT →",
    boks_h="Se hva som står på hylla i din butikk",
    boks_p="Listene gjelder hele Vinmonopolets basisutvalg. I appen VinGPT velger du din egen Vinmonopol-butikk og ser vinene som står på hylla akkurat der, rangert på samme måte. Du kan også spørre sommelieren, for eksempel «rødvin til lam under 300 kr».",
    appknapp="Hent i App Store", playknapp="Hent på Google Play", faq_h="Vanlige spørsmål", fler="Flere guider",
    bunn_rot="VinGPT for Norge",
    bunn_tekst="VinGPT er uavhengig av Vinmonopolet og selger ikke alkohol. Vurderingene kommer fra tusenvis av vanlige vinelskere, ikke fra en enkelt anmelder.",
    mer="", guider=None),
}

# Hver guide: slug, tittel, beskrivelse, ingress, seksjoner (overskrift, SQL-vilkår, maks), FAQ.
# Valgfritt: lenker = {seksjonsoverskrift: slug} gir «Se hele guiden» under seksjonen (oversiktssider).
GUIDER_SV = [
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
       beskr="De röda vinerna under 150 kr i Systembolagets fasta sortiment med högst betyg från tusentals vindrickare. Uppdateras varje vecka, med pris och antal betyg.",
       h1="Bästa röda vinet under 150 kr",
       ingress="De röda vinerna under 150 kr i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare.",
       seksjoner=[("Rött under 150 kr", "category='rødvin' AND price <= 150", 12)],
       faq=[("Vilket är det bästa röda vinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Rött under 150 kr}. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="basta-vita-vinet-under-150", kort="Bästa vita under 150 kr",
       tittel="Bästa vita vinet under 150 kr på Systembolaget",
       beskr="De vita vinerna under 150 kr i Systembolagets fasta sortiment med högst betyg från tusentals vindrickare. Uppdateras varje vecka, med pris och antal betyg.",
       h1="Bästa vita vinet under 150 kr",
       ingress="De vita vinerna under 150 kr i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare.",
       seksjoner=[("Vitt under 150 kr", "category='hvitvin' AND price <= 150", 12)],
       faq=[("Vilket är det bästa vita vinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Vitt under 150 kr}. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
]

def _druer(*d):
    return "(" + " OR ".join(f"grapes LIKE '%{x}%'" for x in d) + ")"

BUTIKK_FAQ_NO = ("Hvordan vet jeg om butikken min har vinen?", "I appen VinGPT velger du din egen Vinmonopol-butikk og ser hvilke av vinene som står på hylla der, rangert etter vurdering.")
BASIS_NO = "Listene gjelder Vinmonopolets basisutvalg, som de fleste butikker har eller kan bestille til butikken."

GUIDER_NO = [
  dict(slug="vin-til-ribbe", kort="Vin til ribbe",
       tittel="Vin til ribbe – best vurderte i Vinmonopolets basisutvalg",
       beskr="Rødvin og riesling til ribbe fra Vinmonopolets basisutvalg. Hvitvin med frisk syre og litt sødme passer til fett, surkål og svor. Rangert etter vurderinger.",
       h1="Vin til ribbe",
       ingress="Ribbe er fett og salt, ofte med surkål og rødkål ved siden av. Da passer en vin med god frukt og frisk syre. Hvitvin til ribbe kan høres rart ut, men er et klassisk valg: en riesling med frisk syre og gjerne litt sødme skjærer gjennom fettet og møter det søtsure i surkål og rødkål. Vinmonopolet har ingen egen kategori for ribbe. Rødvinene her er dem polet oppgir passer til «ribbe og svin» (matkode Q i katalogen). Hvitvinene er valgt på druer og stil: riesling, gewürztraminer, pinot gris og chenin blanc med frisk syre. Begge listene er rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til ribbe under 250 kr", "category='rødvin' AND pairings LIKE '%Q%' AND price <= 250", 8),
                  ("Riesling og annen aromatisk hvitvin til ribbe under 250 kr", "category='hvitvin' AND " + _druer("Riesling","Gew%rztraminer","Pinot Gris","Chenin") + " AND friskhet >= 7 AND price <= 250", 10)],
       faq=[("Hvilken vin passer til ribbe?", "Ribba er fet og salt, så frukt og frisk syre løfter den. En fruktig rødvin med moderate tanniner, eller en riesling med frisk syre og gjerne litt sødme, fungerer for de fleste. Høyest vurdering akkurat nå har {topp:Rødvin til ribbe under 250 kr} (rød) og {topp:Riesling og annen aromatisk hvitvin til ribbe under 250 kr} (hvit)."),
            ("Kan man drikke hvitvin til ribbe?", "Ja. Hvitvin er et klassisk valg til ribbe. Frisk syre skjærer gjennom fettet og den sprø svoren, og en riesling med litt sødme passer godt til surkål, rødkål og medisterkaker. Velg riesling, gewürztraminer eller pinot gris framfor eikelagret chardonnay. På tyske etiketter betyr «feinherb» eller «Kabinett» ofte at vinen har litt sødme."),
            ("Hva bygger listene på?", "Rødvinene er dem Vinmonopolet merker med «ribbe og svin». Hvitvinene er valgt på druene riesling, gewürztraminer, pinot gris og chenin blanc med frisk syre (friskhet 7 eller høyere), fordi polets matkode også tar med hvitviner som passer dårligere, som eikelagret chardonnay. Alle er fra basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-pinnekjott", kort="Vin til pinnekjøtt",
       tittel="Vin til pinnekjøtt – best vurderte i Vinmonopolets basisutvalg",
       beskr="Rødvin til pinnekjøtt: vinene Vinmonopolet selv oppgir passer til lam og pinnekjøtt, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til pinnekjøtt",
       ingress="Pinnekjøtt er salt og fett, ofte med kålrotstappe og poteter. Frukt og frisk syre balanserer. Vinmonopolet har én felles matkode for «lam og pinnekjøtt» (F i katalogen), og det er den listene her bygger på, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til pinnekjøtt under 200 kr", "category='rødvin' AND pairings LIKE '%F%' AND price <= 200", 8),
                  ("Rødvin til pinnekjøtt, 200 til 350 kr", "category='rødvin' AND pairings LIKE '%F%' AND price > 200 AND price <= 350", 8)],
       faq=[("Hvilken vin passer til pinnekjøtt?", "Salt og fett kjøtt tåler en rødvin med frisk frukt, god syre og ikke for mye tannin. Blant vinene polet oppgir til lam og pinnekjøtt har {topp:Rødvin til pinnekjøtt under 200 kr} høyest vurdering under 200 kr, og {topp:Rødvin til pinnekjøtt, 200 til 350 kr} i prisklassen 200 til 350 kr."),
            ("Hva bygger listene på?", "Vinmonopolet har ikke en egen kategori for pinnekjøtt. Listene viser rødvinene som er merket «lam og pinnekjøtt», i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-lam", kort="Vin til lam",
       tittel="Vin til lam – best vurderte i Vinmonopolets basisutvalg",
       beskr="Rødvin til lam: vinene Vinmonopolet selv oppgir passer til lam og pinnekjøtt, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til lam",
       ingress="Lam er mørt og smakfullt, og passer til rødvin med moden frukt og litt struktur. Vinmonopolet har én felles matkode for «lam og pinnekjøtt» (F i katalogen), og det er den listene her bygger på, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til lam under 300 kr", "category='rødvin' AND pairings LIKE '%F%' AND price <= 300", 8),
                  ("Rødvin til lam, 300 til 600 kr", "category='rødvin' AND pairings LIKE '%F%' AND price > 300 AND price <= 600", 8)],
       faq=[("Hvilken vin passer til lam?", "Rødvin med moden frukt og moderate tanniner, for eksempel fra Rhône, Rioja eller Toscana, passer til de fleste lamretter. Høyest vurdering blant vinene polet oppgir til lam har {topp:Rødvin til lam under 300 kr} under 300 kr, og {topp:Rødvin til lam, 300 til 600 kr} mellom 300 og 600 kr."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til, og har én felles kategori for lam og pinnekjøtt. Listene viser rødvinene med den kategorien, i basisutvalget, i 75 cl og med minst 300 vurderinger."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-torsk-og-fisk", kort="Vin til torsk og fisk",
       tittel="Vin til torsk og fisk – best vurderte i Vinmonopolets basisutvalg",
       beskr="Hvitvin og rosé til torsk, skrei og annen fisk: vinene Vinmonopolet selv oppgir passer til fisk, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til torsk og fisk",
       ingress="Torsk og skrei har mild, delikat smak. Frisk syre og lite tannin passer best. Vinmonopolet har ingen egen kategori for torsk; listene her bygger på vinene polet oppgir passer til «fisk» (matkode C i katalogen), rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Hvitvin til torsk og fisk under 250 kr", "category='hvitvin' AND pairings LIKE '%C%' AND price <= 250", 10),
                  ("Rosé til fisk under 250 kr", "category='rosévin' AND pairings LIKE '%C%' AND price <= 250", 5)],
       faq=[("Hvilken vin passer til torsk?", "En frisk, tørr hvitvin, for eksempel chardonnay, riesling eller sauvignon blanc, passer til de fleste torskeretter. Høyest vurdering blant vinene polet oppgir til fisk har {topp:Hvitvin til torsk og fisk under 250 kr} akkurat nå."),
            ("Passer rødvin til fisk?", "Ja, hvis den er lett og har lite tannin, som pinot noir. Kraftig rødvin kan gi fisken en metallisk smak."),
            BUTIKK_FAQ_NO]),
  dict(slug="bobler-til-nyttarsaften", kort="Bobler til nyttårsaften",
       tittel="Bobler til nyttårsaften – best vurderte på Vinmonopolet",
       beskr="Champagne, cava, prosecco og crémant i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Bobler til nyttårsaften",
       ingress="Musserende viner i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vinelskere. Det finnes både champagne og bobler under 200 kr, som cava, prosecco og crémant. " + BASIS_NO,
       seksjoner=[("Champagne under 600 kr", "category='musserende_vin' AND district='Champagne' AND price <= 600", 8),
                  ("Bobler under 200 kr: cava, prosecco og crémant", "category='musserende_vin' AND (district IS NULL OR district!='Champagne') AND price <= 200", 8)],
       faq=[("Hvilken champagne har høyest vurdering i basisutvalget?", "Blant champagnene under 600 kr i basisutvalget har {topp:Champagne under 600 kr} høyest vurdering akkurat nå. Listen over viser flere, med pris og antall vurderinger."),
            ("Finnes det gode bobler under 200 kr?", "Ja. Cava, prosecco og crémant gir musserende vin i en lavere prisklasse. Høyest vurdering under 200 kr har {topp:Bobler under 200 kr: cava, prosecco og crémant} akkurat nå."),
            ("Hva er forskjellen på champagne og cava?", "Champagne kommer fra Champagne i Frankrike, cava fra Spania og prosecco fra Nord-Italia. Stilen varierer, så vurderingene i listen er en god pekepinn."),
            BUTIKK_FAQ_NO]),
  dict(slug="best-vurderte-rodvin-under-200", kort="Rødvin under 200 kr",
       tittel="Best vurderte rødvin under 200 kr i Vinmonopolets basisutvalg",
       beskr="Rødvinene under 200 kr i Vinmonopolets basisutvalg med høyest vurdering fra tusenvis av vinelskere. Oppdatert hver uke, med pris og antall vurderinger.",
       h1="Best vurderte rødvin under 200 kr",
       ingress="Rødvinene under 200 kr i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vanlige vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin under 200 kr", "category='rødvin' AND price <= 200", 12)],
       faq=[("Hvilken rødvin under 200 kr har høyest vurdering?", "I basisutvalget har {topp:Rødvin under 200 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            BUTIKK_FAQ_NO]),
  dict(slug="best-vurderte-hvitvin-under-200", kort="Hvitvin under 200 kr",
       tittel="Best vurderte hvitvin under 200 kr i Vinmonopolets basisutvalg",
       beskr="Hvitvinene under 200 kr i Vinmonopolets basisutvalg med høyest vurdering fra tusenvis av vinelskere. Oppdatert hver uke, med pris og antall vurderinger.",
       h1="Best vurderte hvitvin under 200 kr",
       ingress="Hvitvinene under 200 kr i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vanlige vinelskere. " + BASIS_NO,
       seksjoner=[("Hvitvin under 200 kr", "category='hvitvin' AND price <= 200", 12)],
       faq=[("Hvilken hvitvin under 200 kr har høyest vurdering?", "I basisutvalget har {topp:Hvitvin under 200 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            BUTIKK_FAQ_NO]),
]

GUIDER_NO += [
  dict(slug="vin-til-julemat", kort="Vin til julemat",
       tittel="Vin til julemat: ribbe, pinnekjøtt, fisk og kalkun",
       beskr="Vin til ribbe, pinnekjøtt, torsk og kalkun: vinene Vinmonopolet oppgir passer til retten, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til julemat",
       ingress="Julebordet har mange retter, og vinen bør passe til den du skal spise. Vinmonopolet har ingen egen kategori for jul; listene her bygger på vinene polet oppgir passer til hver rett (ribbe og svin, lam og pinnekjøtt, fisk, lyst kjøtt), rangert etter vurderinger fra tusenvis av vinelskere. Under er de fem høyest vurderte per rett, med lenke til hele guiden. " + BASIS_NO,
       seksjoner=[("Ribbe: rødvin under 250 kr", "category='rødvin' AND pairings LIKE '%Q%' AND price <= 250", 5),
                  ("Pinnekjøtt: rødvin under 300 kr", "category='rødvin' AND pairings LIKE '%F%' AND price <= 300", 5),
                  ("Torsk og fisk: hvitvin under 250 kr", "category='hvitvin' AND pairings LIKE '%C%' AND price <= 250", 5),
                  ("Kalkun og lyst kjøtt: hvitvin under 250 kr", "category='hvitvin' AND pairings LIKE '%D%' AND price <= 250", 5),
                  ("Kalkun og lyst kjøtt: rødvin under 250 kr", "category='rødvin' AND pairings LIKE '%D%' AND price <= 250", 5)],
       lenker={"Ribbe: rødvin under 250 kr": "vin-til-ribbe", "Pinnekjøtt: rødvin under 300 kr": "vin-til-pinnekjott",
               "Torsk og fisk: hvitvin under 250 kr": "vin-til-torsk-og-fisk"},
       faq=[("Hvilken vin passer til julemat?", "Det kommer an på retten. Til fet og salt mat som ribbe og pinnekjøtt passer frukt og frisk syre. Til fisk passer en frisk, tørr hvitvin. Se listene over for hver rett."),
            ("Hvilken vin passer til lutefisk?", "Vinmonopolet har ingen matkode for lutefisk, så vi har ingen egen liste. Listen for torsk og fisk (hvitvin med frisk syre) er det nærmeste i katalogen."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Listene viser vinene merket med rettens kategori, i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-laks", kort="Vin til laks",
       tittel="Vin til laks – best vurderte i Vinmonopolets basisutvalg",
       beskr="Hvitvin, bobler og lett rødvin til laks og ørret: vinene Vinmonopolet selv oppgir passer til fisk, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til laks",
       ingress="Laks er fet fisk med mild smak, og tåler både frisk hvitvin, bobler og en lett rødvin. Vinmonopolet har ingen egen kategori for laks; listene her bygger på vinene polet oppgir passer til «fisk» (matkode C i katalogen), rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Hvitvin til laks under 200 kr", "category='hvitvin' AND pairings LIKE '%C%' AND price <= 200", 8),
                  ("Bobler til laks under 300 kr", "category='musserende_vin' AND pairings LIKE '%C%' AND price <= 300", 8),
                  ("Lett rødvin til laks", "category='rødvin' AND pairings LIKE '%C%' AND price <= 350", 5)],
       faq=[("Hvilken vin passer til laks?", "En frisk, tørr hvitvin som chardonnay eller riesling, eller musserende vin. Høyest vurdering under 200 kr blant vinene polet oppgir til fisk har {topp:Hvitvin til laks under 200 kr}."),
            ("Kan man ha rødvin til laks?", "Ja, hvis den er lett og har lite tannin, som pinot noir. Høyest vurdering blant røde viner polet oppgir til fisk har {topp:Lett rødvin til laks}."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-elg-og-vilt", kort="Vin til elg og vilt",
       tittel="Vin til elg og vilt – best vurderte i Vinmonopolets basisutvalg",
       beskr="Rødvin til elg, hjort og annet vilt: vinene Vinmonopolet selv oppgir passer til vilt, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til elg og vilt",
       ingress="Elg og hjort er magert og kraftig kjøtt. Mørk frukt og fylde passer. Vinmonopolet oppgir hvilke viner som passer til storvilt (H) og småvilt (G); listene her bygger på begge kodene, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til elg og vilt under 300 kr", "category='rødvin' AND (pairings LIKE '%H%' OR pairings LIKE '%G%') AND price <= 300", 10),
                  ("Rødvin til elg og vilt, 300 til 600 kr", "category='rødvin' AND (pairings LIKE '%H%' OR pairings LIKE '%G%') AND price > 300 AND price <= 600", 8)],
       faq=[("Hvilken vin passer til elg?", "En fyldig rødvin med mørk frukt, for eksempel fra Rhône, Piemonte eller Rioja. Høyest vurdering under 300 kr har {topp:Rødvin til elg og vilt under 300 kr}."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Listene viser rødvinene merket «storvilt» eller «småvilt», i basisutvalget, i 75 cl og med minst 300 vurderinger."),
            BUTIKK_FAQ_NO]),
]

GUIDER_NO += [
  dict(slug="vin-til-biff-og-storfe", kort="Vin til biff og storfe",
       tittel="Vin til biff og storfe – best vurderte på Vinmonopolet",
       beskr="Rødvin til biff, entrecôte og annet storfe: vinene Vinmonopolet selv oppgir passer til storfe, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til biff og storfe",
       ingress="Biff, entrecôte og indrefilet har mye smak og tåler en rødvin med fylde og tanniner. Vinmonopolet har ingen egen kategori for biff; listene her bygger på vinene polet oppgir passer til «storfe» (matkode E i katalogen), rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til biff og storfe under 200 kr", "category='rødvin' AND pairings LIKE '%E%' AND price <= 200", 10),
                  ("Rødvin til biff og storfe, 200 til 300 kr", "category='rødvin' AND pairings LIKE '%E%' AND price > 200 AND price <= 300", 10)],
       faq=[("Hvilken vin passer til biff?", "En fyldig rødvin med moden frukt og tydelige tanniner, for eksempel fra Bordeaux, Rioja eller Sør-Afrika, passer til de fleste biffretter. Høyest vurdering blant vinene polet oppgir til storfe har {topp:Rødvin til biff og storfe under 200 kr} under 200 kr, og {topp:Rødvin til biff og storfe, 200 til 300 kr} mellom 200 og 300 kr."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Listene viser rødvinene som er merket «storfe», i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-skalldyr-og-reker", kort="Vin til skalldyr og reker",
       tittel="Vin til skalldyr og reker – best vurderte på Vinmonopolet",
       beskr="Hvitvin og bobler til reker, krabbe og hummer: vinene Vinmonopolet oppgir passer til skalldyr, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til skalldyr og reker",
       ingress="Reker, krabbe og hummer har søt, delikat smak. Frisk syre og lite eikepreg passer best. Vinmonopolet har ingen egen kategori for reker; listene her bygger på vinene polet oppgir passer til «skalldyr» (matkode B i katalogen), rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Hvitvin til skalldyr og reker under 250 kr", "category='hvitvin' AND pairings LIKE '%B%' AND price <= 250", 10),
                  ("Bobler til skalldyr og reker under 400 kr", "category='musserende_vin' AND pairings LIKE '%B%' AND price <= 400", 8)],
       faq=[("Hvilken vin passer til reker?", "En frisk, tørr hvitvin, for eksempel sauvignon blanc, albariño eller chablis, passer til de fleste skalldyr. Høyest vurdering blant vinene polet oppgir til skalldyr har {topp:Hvitvin til skalldyr og reker under 250 kr} under 250 kr."),
            ("Passer musserende vin til skalldyr?", "Ja, syre og bobler løfter skalldyr. Høyest vurdering blant de musserende vinene polet oppgir til skalldyr har {topp:Bobler til skalldyr og reker under 400 kr}."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Listene viser vinene som er merket «skalldyr», i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-kylling-og-kalkun", kort="Vin til kylling og kalkun",
       tittel="Vin til kylling og kalkun – best vurderte på Vinmonopolet",
       beskr="Hvitvin og rødvin til kylling og kalkun: vinene Vinmonopolet selv oppgir passer til lyst kjøtt, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til kylling og kalkun",
       ingress="Kylling og kalkun har mild smak og passer til både hvitvin og lett til middels rødvin. Vinmonopolet har ingen egen kategori for kylling; listene her bygger på vinene polet oppgir passer til «lyst kjøtt» (matkode D i katalogen, som også omfatter kalv), rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til kylling og kalkun under 250 kr", "category='rødvin' AND pairings LIKE '%D%' AND price <= 250", 10),
                  ("Hvitvin til kylling og kalkun under 250 kr", "category='hvitvin' AND pairings LIKE '%D%' AND price <= 250", 10)],
       faq=[("Hvilken vin passer til kylling?", "En rund hvitvin som chardonnay, eller en lett rødvin som pinot noir, passer til de fleste kyllingretter. Høyest vurdering blant vinene polet oppgir til lyst kjøtt har {topp:Hvitvin til kylling og kalkun under 250 kr} (hvit) og {topp:Rødvin til kylling og kalkun under 250 kr} (rød) under 250 kr."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Matkoden omfatter kylling, kalkun og annet lyst kjøtt. Listene viser vinene med den kategorien, i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
]


# Retter uten matkode hos polet: lister på druer og stil (ikke polets matkode). Si det rett ut i ingressen.
UTEN_KODE = "Vinmonopolet har ingen matkode for {rett}. Listene her bygger derfor ikke på polets matkoder, men på druer og stil som ofte anbefales til {rett}: {regel}, rangert etter vurderinger fra tusenvis av vinelskere. "

GUIDER_NO += [
  dict(slug="vin-til-taco", kort="Vin til taco",
       tittel="Vin til taco – best vurderte i Vinmonopolets basisutvalg",
       beskr="Fruktig rødvin, rosé og riesling med litt søthet til taco, rangert etter vurderinger fra tusenvis av vinelskere. Valgt på druer og stil, ikke på polets matkoder.",
       h1="Vin til taco",
       ingress="Taco er krydret og saftig, og en fruktig rødvin med myke tanniner tåler krydderet best. " + UTEN_KODE.format(rett="taco", regel="fruktige rødviner med middels fylde og myke tanniner, rosé, og riesling med litt restsødme") + BASIS_NO,
       seksjoner=[("Rødvin til taco under 250 kr", "category='rødvin' AND fylde BETWEEN 5 AND 9 AND garvestoffer BETWEEN 1 AND 6 AND price <= 250", 10),
                  ("Rosé til taco under 250 kr", "category='rosévin' AND price <= 250", 10),
                  ("Riesling med litt søthet til taco under 250 kr", "category='hvitvin' AND grapes LIKE '%Riesling%' AND sodme >= 3 AND price <= 250", 10)],
       faq=[("Hvilken vin passer til taco?", "Taco har krydder, fett og ofte litt hete. Da passer fruktig rødvin med lite tannin, rosé, eller en riesling med litt søthet. Høyest vurdering i listene har {topp:Rødvin til taco under 250 kr} (rød), {topp:Rosé til taco under 250 kr} (rosé) og {topp:Riesling med litt søthet til taco under 250 kr} (hvit)."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for taco. Rødvinene er valgt på smak, med fylde 5 til 9 og garvestoffer 6 eller lavere (de samme smaksområdene som sommelieren i appen bruker til taco). Rosé er alle rosévin, og hvitvinene er riesling med sødme 3 eller høyere. Alle er i basisutvalget, i 75 cl og har minst 300 vurderinger, sortert etter vurdering. Valget av stil er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-pizza", kort="Vin til pizza",
       tittel="Vin til pizza – best vurderte i Vinmonopolets basisutvalg",
       beskr="Italiensk rødvin til pizza – sangiovese, barbera, montepulciano og primitivo – fra Vinmonopolets basisutvalg, rangert etter vurderinger fra vinelskere.",
       h1="Vin til pizza",
       ingress="Pizza har tomat og ost, og en saftig rødvin med frisk syre holder følge. " + UTEN_KODE.format(rett="pizza", regel="italienske rødviner på druer som sangiovese, barbera, montepulciano, nero d'avola og primitivo, med frisk syre til tomat og ost") + BASIS_NO,
       seksjoner=[("Italiensk rødvin til pizza under 150 kr", "category='rødvin' AND country='Italia' AND " + _druer("Sangiovese","Barbera","Montepulciano","Nero d%Avola","Primitivo") + " AND fylde BETWEEN 5 AND 8 AND friskhet >= 7 AND garvestoffer BETWEEN 3 AND 8 AND price <= 150", 10),
                  ("Italiensk rødvin til pizza, 150 til 250 kr", "category='rødvin' AND country='Italia' AND " + _druer("Sangiovese","Barbera","Montepulciano","Nero d%Avola","Primitivo") + " AND fylde BETWEEN 5 AND 8 AND friskhet >= 7 AND garvestoffer BETWEEN 3 AND 8 AND price > 150 AND price <= 250", 10)],
       faq=[("Hvilken vin passer til pizza?", "Tomat og ost tåler en rødvin med frisk syre og moden frukt. Italienske druer som sangiovese (blant annet chianti) og barbera er et vanlig valg. Høyest vurdering har {topp:Italiensk rødvin til pizza under 150 kr} under 150 kr, og {topp:Italiensk rødvin til pizza, 150 til 250 kr} mellom 150 og 250 kr."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for pizza. Listene viser italienske rødviner laget på sangiovese, barbera, montepulciano, nero d'avola eller primitivo, med fylde 5 til 8, friskhet 7 eller høyere og garvestoffer 3 til 8 (de samme smaksområdene som sommelieren i appen bruker til pizza), i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Druevalget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-sushi", kort="Vin til sushi",
       tittel="Vin til sushi – best vurderte i Vinmonopolets basisutvalg",
       beskr="Frisk hvitvin og musserende vin til sushi, rangert etter vurderinger fra tusenvis av vinelskere. Valgt på stil, ikke på polets matkoder.",
       h1="Vin til sushi",
       ingress=UTEN_KODE.format(rett="sushi", regel="friske, lette hvitviner med lite alkohol, og tørre musserende viner") + BASIS_NO,
       seksjoner=[("Frisk hvitvin til sushi under 250 kr", "category='hvitvin' AND friskhet >= 8 AND fylde <= 6 AND alkohol <= 12.5 AND price <= 250", 10),
                  ("Musserende vin til sushi under 300 kr", "category='musserende_vin' AND sodme <= 2 AND price <= 300", 10)],
       faq=[("Hvilken vin passer til sushi?", "Sushi er mildt og delikat, ofte med soyasaus og wasabi. Frisk syre, lite tannin og lite eikepreg passer. Høyest vurdering har {topp:Frisk hvitvin til sushi under 250 kr} (hvit) og {topp:Musserende vin til sushi under 300 kr} (musserende)."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for sushi. Hvitvinene har friskhet 8 eller høyere, fylde 6 eller lavere og alkohol til og med 12,5 prosent i polets egen smaksbeskrivelse. De musserende har sødme 2 eller lavere. Alle er i basisutvalget, i 75 cl og har minst 300 vurderinger, sortert etter vurdering. Stilvalget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-burger", kort="Vin til burger",
       tittel="Vin til burger – best vurderte i Vinmonopolets basisutvalg",
       beskr="Fyldig, fruktig rødvin til burger, rangert etter vurderinger fra tusenvis av vinelskere. Valgt på druer og stil, ikke på polets matkoder.",
       h1="Vin til burger",
       ingress="Burger har røyk, fett og stekeskorpe, og en fyldig, fruktig rødvin står imot. " + UTEN_KODE.format(rett="burger", regel="fyldige, fruktige rødviner på druer som zinfandel/primitivo, malbec, syrah/shiraz, cabernet sauvignon og tempranillo") + BASIS_NO,
       seksjoner=[("Rødvin til burger under 200 kr", "category='rødvin' AND " + _druer("Zinfandel","Primitivo","Malbec","Syrah","Shiraz","Cabernet Sauvignon","Tempranillo") + " AND fylde >= 8 AND price <= 200", 10),
                  ("Rødvin til burger, 200 til 350 kr", "category='rødvin' AND " + _druer("Zinfandel","Primitivo","Malbec","Syrah","Shiraz","Cabernet Sauvignon","Tempranillo") + " AND fylde >= 8 AND price > 200 AND price <= 350", 10)],
       faq=[("Hvilken vin passer til burger?", "Grillet kjøtt, ost og saus tåler en fyldig rødvin med moden frukt. Høyest vurdering har {topp:Rødvin til burger under 200 kr} under 200 kr, og {topp:Rødvin til burger, 200 til 350 kr} mellom 200 og 350 kr."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for burger. Listene viser rødviner på druene zinfandel/primitivo, malbec, syrah/shiraz, cabernet sauvignon og tempranillo med fylde 8 eller høyere (samme smaksområde som sommelieren i appen bruker til grillmat), i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Druevalget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-krydret-mat", kort="Vin til thai og indisk mat",
       tittel="Vin til thai og krydret mat – best vurderte på polet",
       beskr="Riesling, gewürztraminer og pinot gris med litt søthet til thai, indisk og annen krydret mat, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til krydret mat",
       ingress="Krydret mat vil ha frisk syre og gjerne litt sødme, og lite tannin og alkohol. " + UTEN_KODE.format(rett="thai og indisk mat", regel="aromatiske hvitviner med litt restsødme på druene riesling, gewürztraminer og pinot gris, som balanserer chili og krydder") + BASIS_NO,
       seksjoner=[("Hvitvin med litt søthet til krydret mat under 250 kr", "category='hvitvin' AND " + _druer("Riesling","Gew%rztraminer","Pinot Gris") + " AND friskhet >= 7 AND sodme >= 3 AND price <= 250", 12)],
       faq=[("Hvilken vin passer til thai og indisk mat?", "Chili og krydder fungerer best med en vin som har litt søthet, frisk syre og lite alkohol og tannin. Riesling, gewürztraminer og pinot gris er vanlige valg. Høyest vurdering i listen har {topp:Hvitvin med litt søthet til krydret mat under 250 kr}."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for thai eller indisk mat. Listen viser hvitviner på riesling, gewürztraminer eller pinot gris med friskhet 7 eller høyere (samme smaksområde som sommelieren i appen bruker til krydret mat) og sødme 3 eller høyere, i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Stilvalget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-tapas", kort="Vin til tapas",
       tittel="Vin til tapas – best vurderte i Vinmonopolets basisutvalg",
       beskr="Spansk rødvin og cava til tapas, rangert etter vurderinger fra tusenvis av vinelskere. Valgt på land og druer, ikke på polets matkoder.",
       h1="Vin til tapas",
       ingress=UTEN_KODE.format(rett="tapas", regel="spanske viner: rødvin på tempranillo og garnacha, og cava") + BASIS_NO,
       seksjoner=[("Spansk rødvin til tapas under 200 kr", "country='Spania' AND category='rødvin' AND " + _druer("Tempranillo","Garnacha","Grenache") + " AND price <= 200", 10),
                  ("Cava og spansk musserende til tapas under 300 kr", "country='Spania' AND category='musserende_vin' AND price <= 300", 10)],
       faq=[("Hvilken vin passer til tapas?", "Tapas er mange små retter, ofte med skinke, ost, oliven og stekt mat. Spansk rødvin på tempranillo eller garnacha og tørr cava passer bredt. Høyest vurdering har {topp:Spansk rødvin til tapas under 200 kr} (rød) og {topp:Cava og spansk musserende til tapas under 300 kr} (musserende)."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for tapas. Listene viser spanske rødviner på tempranillo eller garnacha og spanske musserende viner, i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Valget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
]

GUIDER_NO.insert(0, GUIDER_NO.pop(next(i for i, g in enumerate(GUIDER_NO) if g["slug"] == "vin-til-julemat")))   # oversikten først
MARKED["sv"]["guider"] = GUIDER_SV
MARKED["no"]["guider"] = GUIDER_NO


def hent(db, m, vilkår, maks, minst=MIN_ANTALL):
    # Samme sortering som appen (`Catalog.ratingUttrykk`): årgangens betyg når minst 100 står bak det.
    vis = "CASE WHEN vivino_aargang_antall >= 100 THEN vivino_aargang_rating ELSE vivino_rating END"
    ant = "CASE WHEN vivino_aargang_antall >= 100 THEN vivino_aargang_antall ELSE vivino_count END"
    rader = db.execute(f"""SELECT name, producer, price, year, country, district, {vis}, {ant}, url
        FROM products WHERE {m['grunn']} AND {vilkår} AND {ant} >= ?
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


def kr(p, m):
    if m["krone"] == "no":      # «kr 189,90» som hos polet
        return f"kr {p:.2f}".replace(".", ",")
    return f"{p:.0f} kr" if p == int(p) else f"{p:.2f} kr".replace(".", ",")


def betyg(b):
    return f"{b:.1f}".replace(".", ",")


def side(g, data, dato, m, alle):
    import re
    e = html.escape
    slug = g["slug"]
    url = f"{DOM}/{m['pre']}{slug}/"
    app, play = m["app"].format(slug=slug), m["play"].format(slug=slug)
    def topp(navn):
        v = data.get(navn) or []
        return f"{v[0][0]} ({kr(v[0][2], m)})" if v else "–"
    faq = [(q, re.sub(r"\{topp:([^}]*)\}", lambda mm: topp(mm.group(1)), a)) for q, a in g["faq"]]
    deler, liste = [], []
    for navn, *_ in g["seksjoner"]:
        viner = data.get(navn) or []
        if len(viner) < 3:      # for tynt til en liste; kan fortsatt nevnes i et svar ({topp:…})
            continue
        rader = []
        for i, (n, prod, pris, år, land, distr, b, ant, lenke) in enumerate(viner, 1):
            opphav = ", ".join(x for x in (land, distr) if x)
            årtekst = f" {år}" if år and not (m["lang"] == "nb" and str(år) in n) else ""   # polet har årgangen i navnet
            antall = f"{ant:,}".replace(",", " ")
            under = " · ".join(x for x in (opphav, f"{antall} {m['vurd']}") if x)
            lenke = m["urlpre"] + lenke if lenke and lenke.startswith("/") else lenke
            rader.append(f'<li><span class="nr">{i}</span><div><a href="{e(lenke)}" rel="nofollow">{e(n)}</a>{e(årtekst)}'
                         f'<small>{e(under)}</small></div>'
                         f'<span class="tall"><b>{betyg(b)}</b><span>{kr(pris, m)}</span></span></li>')
            liste.append({"@type": "ListItem", "position": len(liste) + 1, "name": n + årtekst, "url": lenke})
        mer = ""
        if g.get("lenker", {}).get(navn):
            ml = next(x for x in alle if x["slug"] == g["lenker"][navn])
            mer = f'\n<p class="mer"><a href="../{ml["slug"]}/">Se hele guiden: {e(ml["kort"])} →</a></p>'
        deler.append(f'<h2>{e(navn)}</h2>\n<ol class="vinlista">\n' + "\n".join(rader) + "\n</ol>" + mer)
    andre = " · ".join(f'<a href="../{x["slug"]}/">{e(x["kort"])}</a>' for x in alle if x["slug"] != slug)
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "inLanguage": m["lang"], "url": url,
         "dateModified": dato.isoformat(), "description": g["beskr"], "publisher": {"@id": f"{DOM}/#utgiver"},
         "about": {"@type": "MobileApplication", "@id": f"{DOM}{m['appnode']}", "name": "VinGPT"}},
        {"@context": "https://schema.org", "@type": "ItemList", "name": g["h1"], "itemListElement": liste},
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": m["lang"],
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "VinGPT", "item": f"{DOM}{m['rot']}"},
            {"@type": "ListItem", "position": 2, "name": g["kort"], "item": url}]},
    ]
    ldtekst = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    faqtekst = "".join(f"<h3>{e(q)}</h3>\n<p>{e(a)}</p>\n" for q, a in faq)
    datotekst = m["dato"].format(d=dato.day, m=m["måneder"][dato.month - 1], y=dato.year)
    krav = m["krav"].format(dato=datotekst, min=MIN_ANTALL)
    pv, pvtekst = m["personvern"]
    mercss = ".guide .mer { margin:-1.2em 0 2em; }\n" if g.get("lenker") else ""
    return f"""<!doctype html>
<html lang="{m['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(g['tittel'])}</title>
<meta name="description" content="{e(g['beskr'])}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(g['tittel'])}">
<meta property="og:description" content="{e(g['beskr'])}">
<meta property="og:image" content="{DOM}{m['og']}">
<meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{m['locale']}">
<meta property="og:site_name" content="VinGPT">
<meta name="apple-itunes-app" content="app-id={m['appid']}, affiliate-data=pt=129246957&ct=guide-{slug}">
<meta name="theme-color" content="#150709">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="{m['css']}">
<style>
.guide h1 {{ font-size:clamp(1.9rem,4vw,2.7rem); color:#fff; margin:.2em 0 .3em; }}
.guide .ingress {{ text-align:left; margin:0 0 1em; }}
.guide .kilde {{ text-align:left; margin:0 0 1em; padding:10px 14px; border-left:3px solid var(--gull); background:rgba(255,255,255,.04); border-radius:6px; font-weight:600; }}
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
{mercss}</style>
<script src="/besok.js" defer></script>
{ldtekst}</head>
<body>
<main class="guide">
<div class="topp">
<a class="merke" href="../">{MERKE}<span class="merkenavn">VinGPT</span></a>
<nav><a href="../">{m['om']}</a></nav>
</div>

<h1>{e(g['h1'])}</h1>
<p class="kilde">{e(m['kilde'])}</p>
<p class="ingress">{e(g['ingress'])}</p>
<p class="krav">{krav}</p>
<p class="tilapp"><a href="#app">{m['tilapp']}</a></p>

{chr(10).join(deler)}

<div class="ruta" id="app">
<h2>{m['boks_h']}</h2>
<p>{m['boks_p']}</p>
<div class="knapper"><a class="appstore" href="{e(app)}">{m['appknapp']}</a><a class="appstore play" href="{e(play)}">{m['playknapp']}</a></div>
</div>

<section class="faq">
<h2>{m['faq_h']}</h2>
{faqtekst}</section>

<p class="andre">{m['fler']}: {andre}</p>

<footer>
<a href="../">{m['bunn_rot']}</a> · <a href="../{pv}/">{pvtekst}</a><br>
{m['bunn_tekst']}
</footer>
</main>
</body>
</html>
"""


def bygg_marked(kode, kat):
    m = MARKED[kode]
    db = sqlite3.connect(f"file:{Path(kat or m['kat']).resolve()}?mode=ro", uri=True)
    bygget = (db.execute("SELECT value FROM meta WHERE key='built_at'").fetchone() or [None])[0]
    dato = dt.date.fromisoformat(bygget[:10]) if bygget else dt.date.today()
    oversikt = []
    for g in m["guider"]:
        data = {s[0]: hent(db, m, *s[1:]) for s in g["seksjoner"]}
        ut = ROT / m["pre"] / g["slug"] / "index.html"
        ut.parent.mkdir(parents=True, exist_ok=True)
        ut.write_text(side(g, data, dato, m, m["guider"]))
        print("skrev", ut.relative_to(ROT), {k: len(v) for k, v in data.items()})
        oversikt.append({"marked": kode, "sti": f"{m['pre']}{g['slug']}/", "kort": g["kort"], "tittel": g["tittel"]})
    return oversikt


def main():
    a = sys.argv[1:]
    valgt = [a[0]] if a and a[0] in MARKED else list(MARKED)
    kat = a[1] if len(a) > 1 else None
    oversikt = []
    gammel = json.loads((ROT / "guider.json").read_text()) if (ROT / "guider.json").exists() else []
    for kode in MARKED:
        if kode in valgt:
            oversikt += bygg_marked(kode, kat)
        else:   # markedet ble ikke bygget nå: behold oppføringene
            oversikt += [x for x in gammel if x.get("marked", "sv") == kode]
    (ROT / "guider.json").write_text(json.dumps(oversikt, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    main()
