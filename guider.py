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
Nyhetssidene (nytt-pa-vinmonopolet, sv/nyheter-pa-systembolaget, en/new-at-vinmonopolet, 19.12.2026) og gløggsidene
(glogg, sv/glogg, en/mulled-wine-gloegg) er DYNAMISKE (`dynamisk=` i guidedefinisjonen, `fyll_dynamisk`). «Ny» = først kjøpbar
innenfor måneden (siste 30 dager når under NY_MIN), lest fra registeret `pipeline/.endringer/<marked>.json` i hovedrepoet på
mini 1 (det samme som appens endringsfil bygger på; katalogen har ingen «først sett»-kolonne). Mangler registeret, beholdes
forrige side. Gløggsidene har uvurderte lister (`liste=True`): utvalg, så pris; vurdering vises bare fra 300 vurderinger.
Ukekjøringen (pipeline/oppdater_guider.sh i hovedrepoet) bygger dem uten endring, siden den kjører guider.py og bygg.py.
Oppfriskning: se docs i hovedrepoet (ukentlig kjøring etter katalogbyggene er IKKE koblet på ennå).
"""
import datetime as dt, html, json, re, sqlite3, sys
from pathlib import Path

ROT = Path(__file__).parent
DOM = "https://vingpt.no"
MERKE = json.loads((ROT / "ikoner.json").read_text())["merke"]
# Logoene på butikkknappene, de samme som på forsidene (30.12.2026, Jens)
APPIKON = json.loads((ROT / "ikoner.json").read_text())["appstore"]
PLAYIKON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 3.6v16.8a1 1 0 0 0 1.5.86l13.6-8.4a1 1 0 0 0 0-1.72L7.5 2.74A1 1 0 0 0 6 3.6z"/></svg>'

MIN_ANTALL = 300
AAR = dt.date.today().year      # året i champagnetittelen: folk søker «beste champagne på polet 2026»

# Per marked: katalog, grunnvilkår, tekster og lenker. Svensk output skal ikke endres av norsk støtte.
MARKED = {
  "sv": dict(
    kat="/Applications/vingpt/VinGPT/Resources-SE/catalog.sqlite", pre="sv/", lang="sv", locale="sv_SE", css="../../felles.css?v=20261218",
    reg="/Applications/vingpt/pipeline/.endringer/se.json",
    grunn="buyable=1 AND selection='Fast sortiment' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75",
    app="https://apps.apple.com/se/app/id6821568888?pt=129246957&ct=guide-{slug}&mt=8", appid="6821568888",
    play="https://play.google.com/store/apps/details?id=se.vingpt.app&referrer=utm_source%3Dguide-{slug}",
    og="/bilder/sv/kort.jpg", appnode="/sv/#app", rot="/sv/", personvern=("integritet", "Integritetspolicy"),
    måneder=["januari", "februari", "mars", "april", "maj", "juni", "juli", "augusti", "september", "oktober", "november", "december"],
    dato="{d} {m} {y}", vurd="betyg", krone="sv", urlpre="", utvalgsnavn={"Ordervaror": "Beställningssortiment", "Tillfälligt sortiment": "Tillfälligt sortiment", "Lokalt & Småskaligt": "Lokalt och småskaligt", "Säsong": "Säsongssortiment", "Webblanseringar": "Weblansering"},
    kilde="Alla viner på sidan kommer från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt och som du kan köpa i butik eller beställa till din butik.",
    om="Om appen", se_hele="Se hela guiden", krav="Priser och betyg uppdaterade {dato}. Minst {min} betyg per vin. Alle viner i 75 cl.".replace("Alle", "Alla"),
    tilapp="Se vilka av vinerna din egen butik har i lager →",
    midt="Finns den i din butik? Se lagersaldot där du handlar – gratis i appen.",
    boks_h="Finns det i lager i din butik?",
    boks_p="Listorna gäller hela Systembolagets fasta sortiment. I appen VinGPT väljer du din egen Systembolagsbutik och ser vinerna som finns i lager just där, rankade på samma sätt. Du kan också fråga sommeliern, till exempel ”bubbel till nyår under 200 kr”.",
    appknapp="Hämta i App Store", playknapp="Hämta på Google Play", faq_h="Vanliga frågor", fler="Fler guider", alle_guider="Alla guider →",
    bunn_rot="VinGPT för Sverige", best="Högst betyg", skjerm="/bilder/guide/sv-hylla.webp",
    skjerm_alt="Skärmbild från VinGPT: röda viner i lager i en Systembolagsbutik, rankade efter betyg",
    typer=dict(rødvin=("r", "Rött vin"), hvitvin=("h", "Vitt vin"), rosévin=("o", "Rosévin"), musserende_vin=("b", "Mousserande vin"),
               perlende_vin=("b", "Pärlande vin"), alkoholfritt=("a", "Alkoholfritt"), sterkvin=("x", "Starkvin"), aromatisert_vin=("x", "Aromatiserat vin")),
    ogtekst="Betyg från tusentals vindrickare", ogsub="Högst betyg i Systembolagets fasta sortiment",
    bunn_tekst="VinGPT är oberoende av Systembolaget och säljer inte alkohol. Betygen kommer från tusentals vanliga vindrickare, inte från en enskild recensent.",
    mer="", guider=None),
  "no": dict(
    kat="/Applications/vingpt/VinGPT/Resources/catalog.sqlite", pre="", lang="nb", locale="nb_NO", css="../felles.css?v=20261218",
    reg="/Applications/vingpt/pipeline/.endringer/no.json",
    grunn="buyable=1 AND selection='Basisutvalget' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75",
    app="https://apps.apple.com/no/app/id6796675360?pt=129246957&ct=guide-{slug}&mt=8", appid="6796675360",
    play="https://play.google.com/store/apps/details?id=no.vingpt.app&referrer=utm_source%3Dguide-{slug}",
    og="/godvin/kort.jpg", appnode="/#app", rot="/", personvern=("personvern", "Personvernerklæring"),
    måneder=["januar", "februar", "mars", "april", "mai", "juni", "juli", "august", "september", "oktober", "november", "desember"],
    dato="{d}. {m} {y}", vurd="vurderinger", krone="no", urlpre="https://www.vinmonopolet.no",
    kilde="Alle vinene på siden er fra Vinmonopolets basisutvalg – vinene polet fører fast, og som du kan kjøpe i butikk eller bestille til din butikk.",
    om="Om appen", krav="Sist oppdatert {dato}. Minst {min} vurderinger per vin. Alle viner i 75 cl.",
    tilapp="Se hva ditt pol har på lager i VinGPT →",
    midt="Har ditt pol den? Se hva som er på lager der du handler – gratis i appen.",
    boks_h="Se hva ditt pol har på lager",
    boks_p="Listene gjelder hele Vinmonopolets basisutvalg. I appen VinGPT velger du din egen Vinmonopol-butikk og ser vinene som står på hylla akkurat der, rangert på samme måte. Du kan også spørre sommelieren, for eksempel «rødvin til lam under 300 kr».",
    appknapp="Hent i App Store", playknapp="Hent på Google Play", faq_h="Vanlige spørsmål", fler="Flere guider", alle_guider="Alle guider →",
    bunn_rot="VinGPT for Norge", best="Best vurdert", skjerm="/bilder/guide/no-hylla.webp",
    skjerm_alt="Skjermbilde fra VinGPT: rødvin som står på hylla i en Vinmonopol-butikk, rangert etter vurdering",
    typer=dict(rødvin=("r", "Rødvin"), hvitvin=("h", "Hvitvin"), rosévin=("o", "Rosévin"), musserende_vin=("b", "Musserende vin"),
               perlende_vin=("b", "Perlende vin"), alkoholfritt=("a", "Alkoholfritt"), sterkvin=("x", "Sterkvin"), aromatisert_vin=("x", "Aromatisert vin")),
    ogtekst="Vurderinger fra tusenvis av vinelskere", ogsub="Best vurdert i Vinmonopolets basisutvalg",
    bunn_tekst="VinGPT er uavhengig av Vinmonopolet og selger ikke alkohol. Vurderingene kommer fra tusenvis av vanlige vinelskere, ikke fra en enkelt anmelder.",
    mer="", guider=None),
  # Engelsk (18.12.2026): samme norske katalog, samme utvalgsregler og samme viner som de norske sidene; bare tekstene er engelske
  # (guider_en.py). Priser i NOK, vinene lenker til polet.no, appknappene til den norske appen.
  "en": dict(
    kat="/Applications/vingpt/VinGPT/Resources/catalog.sqlite", pre="en/", lang="en", locale="en_GB", css="../../felles.css?v=20261218",
    reg="/Applications/vingpt/pipeline/.endringer/no.json",
    grunn="buyable=1 AND selection='Basisutvalget' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75",
    app="https://apps.apple.com/no/app/id6796675360?pt=129246957&ct=guide-en-{slug}&mt=8", appid="6796675360",
    play="https://play.google.com/store/apps/details?id=no.vingpt.app&referrer=utm_source%3Dguide-en-{slug}",
    og="/godvin/kort.jpg", appnode="/#app", rot="/en/", personvern=("personvern", "Privacy policy (Norwegian)"), pvhref="../../personvern/",
    måneder=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    dato="{d} {m} {y}", vurd="ratings", krone="en", urlpre="https://www.vinmonopolet.no", polet=True, ktall="en",
    utvalgsnavn={"Basisutvalget": "Core range", "Bestillingsutvalget": "Order range", "Tilleggsutvalget": "Extended range", "Spesialutvalg": "Special selection"},
    kilde="All wines on this page are from Vinmonopolet's core range (basisutvalget): the wines the state-owned wine shop stocks all year, which you can buy in store or order in to your store. Vinmonopolet, often just called «polet», is the only place in Norway where you can buy wine to take home.",
    om="About the app", se_hele="See the full guide", krav="Last updated {dato}. At least {min} ratings per wine. All wines in 75 cl.",
    tilapp="See what your Vinmonopolet has in stock in VinGPT →",
    midt="Is it at your Vinmonopolet? See what is in stock where you shop – free in the app.",
    boks_h="Check what's on the shelf in your store",
    boks_p="The lists cover Vinmonopolet's whole core range. In the VinGPT app you pick your own Vinmonopolet store and see the wines on the shelf there, ranked the same way. You can also ask the sommelier, for example «red wine for lamb under NOK 300». The app's interface is in Norwegian.",
    appknapp="Get it on the App Store", playknapp="Get it on Google Play", faq_h="Frequently asked questions", fler="More guides", alle_guider="All guides →",
    bunn_rot="VinGPT for Norway", best="Top rated", skjerm="/bilder/guide/no-hylla.webp",
    skjerm_alt="Screenshot from VinGPT: red wines on the shelf of a Vinmonopolet store, ranked by rating",
    typer=dict(rødvin=("r", "Red wine"), hvitvin=("h", "White wine"), rosévin=("o", "Rosé wine"), musserende_vin=("b", "Sparkling wine"),
               perlende_vin=("b", "Semi-sparkling wine"), alkoholfritt=("a", "Alcohol-free"), sterkvin=("x", "Fortified wine"), aromatisert_vin=("x", "Aromatised wine")),
    ogtekst="Ratings from thousands of wine lovers", ogsub="Top rated in Vinmonopolet's core range",
    bunn_tekst="VinGPT is an independent app and is not affiliated with Vinmonopolet. It does not sell alcohol. The ratings come from thousands of ordinary wine lovers, not from a single critic.",
    mer="", guider=None),
}

_CREMANT_SV = "(name LIKE '%rémant%' OR name LIKE '%remant%' OR sub_district LIKE '%rémant%')"

# Hver guide: slug, tittel, beskrivelse, ingress, seksjoner (overskrift, SQL-vilkår, maks), FAQ.
# Valgfritt: lenker = {seksjonsoverskrift: slug} gir «Se hele guiden» under seksjonen (oversiktssider).
GUIDER_SV = [
  dict(slug="nyar", kort="Bubbel till nyår",
       tittel="Bästa bubbel till nyår på Systembolaget – rankat efter betyg",
       beskr="Champagne, crémant, cava och prosecco i Systembolagets fasta sortiment, rankade efter betyg från vindrickare. Vilken stil passar till vad?",
       h1="Bästa bubbel till nyår på Systembolaget",
       ingress="Till nyårsafton står valet oftast mellan champagne, crémant, cava och prosecco. Champagne har mest djup och passar som aperitif eller till fisk och skaldjur. Crémant är fransk mousserande vin gjord på samma sätt som champagne, men från andra områden. Cava är torr och fräsch från Spanien, och prosecco är lätt och fruktig, ett enkelt val som aperitif. Till kransekaka, tårta och dessert passar mousserande vin med lite sötma bäst, som demi-sec, semi seco, Asti och moscato, eftersom en helt torr bubbel kan upplevas syrlig mot något sött. Listorna är rankade efter betyg från tusentals vanliga vindrickare. Fast sortiment finns i många butiker och kan beställas till din butik.",
       seksjoner=[("Champagne under 600 kr", "category='musserende_vin' AND district='Champagne' AND price <= 600", 8),
                  ("Crémant från Frankrike", "category='musserende_vin' AND " + _CREMANT_SV, 8),
                  ("Cava från Spanien", "category='musserende_vin' AND district='Cava'", 8),
                  ("Prosecco från Italien", "category='musserende_vin' AND name LIKE '%rosecco%'", 6),
                  ("Mousserande utöver champagne, 200 till 500 kr", "category='musserende_vin' AND district != 'Champagne' AND price > 200 AND price <= 500", 8,
                   dict(utvalg=("Fast sortiment", "Tillfälligt sortiment"), unik=True,
                        notat="Här ingår även tillfälligt sortiment, som finns i utvalda butiker så länge lagret räcker. Kolla lager i appen.")),
                  ("Mousserande vin med sötma till efterrätt och kransekaka", "category='musserende_vin' AND sodme >= 5", 8)],
       kilde=("Vinerna på sidan kommer från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt. "
              "Listan i högre prisklass tar även med det tillfälliga sortimentet, som det står vid listan."),
       lenker={"Champagne under 600 kr": "champagne"},
       faq=[("Vilken champagne är bäst på Systembolaget?", "Bland champagnerna under 600 kr i Systembolagets fasta sortiment ligger {topp:Champagne under 600 kr} högst i betyg just nu. Listan ovan visar fler, med pris och antal betyg."),
            ("Vad är skillnaden mellan champagne, crémant, cava och prosecco?", "Champagne kommer från Champagne i Frankrike, crémant från andra franska områden som Bourgogne, Alsace och Loire, cava från Spanien och prosecco från norra Italien. Champagne, crémant och cava görs med traditionell metod, där den andra jäsningen sker på själva flaskan och vinet får ligga på jästfällningen en tid. Det ger oftast finare, mer långvariga bubblor och toner av bröd och nötter. Prosecco görs vanligen på tank, vilket bevarar frisk, fruktig doft av äpple och päron."),
            ("Vilken bubbel utöver champagne har högst betyg?", "I fasta sortimentet har {topp:Crémant från Frankrike} högst betyg av crémant just nu, {topp:Cava från Spanien} av cava och {topp:Prosecco från Italien} av prosecco."),
            ("Finns det dyrare bubbel som inte är champagne?", "Ja. Mellan 200 och 500 kr har {topp:Mousserande utöver champagne, 200 till 500 kr} högst betyg just nu. I den prisklassen finns bland annat franciacorta och Trento från Italien, cava med lång lagring och crémant från Bourgogne. De flesta ligger i det tillfälliga sortimentet och finns i utvalda butiker, så kolla lager i appen."),
            ("Vad betyder brut, extra dry och demi-sec?", "Det handlar om hur mycket socker som tillsatts på slutet, räknat i gram per liter. Brut nature och extra brut är helt torra, brut har under 12 gram och är den vanligaste stilen. Extra dry har 12 till 17 gram och är alltså lite sötare än brut, trots namnet. Sec har 17 till 32 gram och demi-sec 32 till 50 gram, och är tydligt sött. Prosecco anges med samma beteckningar."),
            ("Vilket mousserande vin passar till kransekaka?", "Kransekaka är söt, och marsipanen behöver ett vin med lite sötma för att balansera. Välj demi-sec, semi seco, Asti eller moscato hellre än en helt torr brut, som kan upplevas syrlig mot något sött. Högst betyg bland de sötare mousserande vinerna i fasta sortimentet har {topp:Mousserande vin med sötma till efterrätt och kransekaka} just nu."),
            ("Vilken temperatur och vilket glas passar till mousserande vin?", "Servera mousserande vin väl kylt, runt 6 till 8 grader. Det tar några timmar i kylskåp, eller ungefär en halvtimme i en hink med is och vatten. Ett tulpanformat glas eller ett smalt vitvinsglas ger bättre doft än en platt coupe och håller bubblorna bättre."),
            ("Vilket vin passar till nyårsmaten?", "Det beror på vad som står på bordet. Till hummer, havskräftor och annat skaldjur passar champagne eller ett friskt vitt vin: [[vin-till-skaldjur|Vin till fisk och skaldjur]]. Till kalkon med gräddsås passar ett fylligt vitt vin som chardonnay eller ett lätt, fruktigt rött som pinot noir: [[vin-till-kyckling|Vin till kyckling och kalkon]]. Till oxfilé och annat nötkött passar ett fylligare rött vin, och till hjort, ren och annat vilt: [[vin-till-alg|Vin till älg och vilt]]."),
            ("Kan man dricka bubbel till hela middagen?", "Ja. En torr champagne eller crémant har syra nog för gräddsåser och skaldjur och fyllighet nog för kalkon och fågel, så den kan följa hela måltiden. Välj brut till varmrätten och spara ett vin med lite sötma till desserten."),
            ("Finns det alkoholfritt bubbel?", "Ja. Vi har en egen lista med alkoholfria mousserande viner i fasta sortimentet, rankade efter betyg: [[alkoholfritt-bubbel|Bästa alkoholfria bubbel på Systembolaget]]. Där står flaskstorleken vid varje vin, eftersom flera är småflaskor."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="champagne", kort="Bästa champagne",
       tittel="Bästa champagne på Systembolaget – rankat efter betyg",
       beskr="Champagne i Systembolagets fasta sortiment, rankad efter betyg från tusentals vindrickare och delad efter pris. Med förklaring av brut och årgång.",
       h1="Bästa champagne på Systembolaget",
       ingress="Champagne är mousserande vin från Champagne-området i Frankrike, gjort med traditionell metod. Här är champagnerna i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare och delade i prisgrupper så att du kan jämföra inom den prisklass du har i tankarna. De flesta är brut utan årgång, husets fasta stil; några är årgångschampagne från ett enskilt år, och rosé-champagne har en egen lista. Prisgrupperna och rosélistan bygger på fasta sortimentet, som finns i många butiker och kan beställas till din butik. Listan längst ner, prestigechampagne över 2 649 kr, hämtas från andra sortiment och beställs eller finns i utvalda butiker.",
       seksjoner=[("Champagne under 350 kr", "category='musserende_vin' AND district='Champagne' AND price <= 350", 8),
                  ("Champagne från 350 till 500 kr", "category='musserende_vin' AND district='Champagne' AND price > 350 AND price <= 500", 10),
                  ("Champagne över 500 kr", "category='musserende_vin' AND district='Champagne' AND price > 500", 10),
                  ("Rosé-champagne", "category='musserende_vin' AND district='Champagne' AND (name LIKE '%Rosé%' OR name LIKE '%Rosée%')", 8),
                  # Utanför fasta sortimentet (19.12.2026, Jens): 4:e elementet byter ut sortimentsvillkoret för listan.
                  ("Prestigechampagne", "category='musserende_vin' AND district='Champagne' AND price > 2649", 8,
                   dict(utvalg=("Ordervaror", "Tillfälligt sortiment"), min=1000, unik=True,
                        notat="Finns inte i fasta sortimentet: beställ eller hitta i utvalda butiker. Kolla lager i appen."))],
       faq=[("Vilken champagne har högst betyg i fasta sortimentet?", "Högst betyg under 350 kr har {topp:Champagne under 350 kr} just nu, mellan 350 och 500 kr {topp:Champagne från 350 till 500 kr}, och över 500 kr {topp:Champagne över 500 kr}. Bland rosé-champagnerna ligger {topp:Rosé-champagne} högst."),
            ("Vilken prestigechampagne har högst betyg?", "Av prestigechampagnerna över 2 649 kr har {topp:Prestigechampagne} högst betyg just nu. De finns inte i fasta sortimentet: de beställs eller finns i utvalda butiker, så kolla lager i appen innan du åker."),
            ("Vad gör ett mousserande vin till champagne?", "Namnet är skyddat. Champagne måste komma från det avgränsade området Champagne i Frankrike, göras på druvorna chardonnay, pinot noir och pinot meunier, och få sin mousse genom att den andra jäsningen sker på flaskan (traditionell metod). Mousserande vin från andra platser får inte kallas champagne, även om det görs på samma sätt."),
            ("Vad är skillnaden på champagne med och utan årgång?", "Champagne utan årgång är en blandning av flera skördeår, så att huset kan hålla samma stil år efter år, och måste ligga minst 15 månader innan den släpps. Årgångschampagne (millésime) kommer från ett enskilt skördeår, görs bara i bra år och måste ligga minst tre år. Den har ofta mer djup och mognad och kostar oftast mer."),
            ("Vad betyder brut nature, extra brut och brut?", "Det säger hur mycket socker som tillsatts på slutet, räknat i gram per liter. Brut nature har inget tillsatt socker (under 3 gram), extra brut har upp till 6 gram och brut under 12 gram. Brut är den vanligaste stilen. Extra dry (12 till 17 gram) och demi-sec (32 till 50 gram) är sötare. Blanc de blancs betyder att champagnen bara är gjord på vita druvor, oftast chardonnay."),
            ("Hur länge håller champagne efter öppning?", "Med en propp för mousserande vin i kylskåpet håller den oftast en till tre dagar, men bubblorna försvagas gradvis, så den smakar bäst samma dag. Oöppnad kan champagne utan årgång ligga några år, och årgångschampagne längre, helst mörkt och svalt."),
            ("Vad bygger listorna på?", "Prisgrupperna visar champagne i Systembolagets fasta sortiment, i 75 cl och med minst 300 betyg, sorterade efter betyg. Prestigelistan visar champagne över 2 649 kr från beställningssortimentet och det tillfälliga sortimentet, i 75 cl och med minst 1 000 betyg; varje cuvée står bara en gång. Blanc de blancs har för få viner med tillräckligt många betyg för en egen lista."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="julbord", kort="Vin till julbordet",
       tittel="Vin till julbord och julskinka – bäst betyg på Systembolaget",
       beskr="Röda och vita viner till julbord och julskinka: Systembolagets förslag till buffémat och fläsk, i två prisklasser, rankade efter betyg från vindrickare.",
       h1="Vin till julbordet och julskinkan",
       ingress="Ett julbord har många smaker på en gång – sill, lax, skinka, köttbullar. Då passar ett mångsidigt vin med frukt och frisk syra. Systembolaget har ingen egen kategori för julbord; listorna här bygger på vinerna de anger passar till buffémat (många rätter samtidigt) och till fläsk (julskinkan), rankade efter betyg.",
       seksjoner=[("Rött till julbordet under 200 kr (buffémat)", "category='rødvin' AND pairings LIKE '%Y%' AND price <= 200", 6),
                  ("Vitt till julbordet under 200 kr (buffémat)", "category='hvitvin' AND pairings LIKE '%Y%' AND price <= 200", 6),
                  ("Rött till julskinkan under 200 kr (fläsk)", "category='rødvin' AND pairings LIKE '%Q%' AND price <= 200", 6),
                  ("Vitt till julskinkan under 200 kr (fläsk)", "category='hvitvin' AND pairings LIKE '%Q%' AND price <= 200", 6),
                  ("Rött till julskinkan, 200 till 400 kr", "category='rødvin' AND pairings LIKE '%Q%' AND price > 200 AND price <= 400", 6,
                   dict(utvalg=("Fast sortiment", "Tillfälligt sortiment"), unik=True, notat="Här ingår även tillfälligt sortiment, som finns i utvalda butiker så länge lagret räcker. Kolla lager i appen.")),
                  ("Vitt till julskinkan, 200 till 400 kr", "category='hvitvin' AND pairings LIKE '%Q%' AND price > 200 AND price <= 400", 6,
                   dict(utvalg=("Fast sortiment", "Tillfälligt sortiment"), unik=True, notat="Här ingår även tillfälligt sortiment, som finns i utvalda butiker så länge lagret räcker. Kolla lager i appen."))],
       faq=[("Vilket vin passar till julbord?", "Ett mångsidigt vin med frukt och frisk syra klarar flest rätter, till exempel en lätt, fruktig röd eller en torr vit. Bland vinerna Systembolaget anger till buffémat har {topp:Rött till julbordet under 200 kr (buffémat)} (rött) och {topp:Vitt till julbordet under 200 kr (buffémat)} (vitt) högst betyg just nu."),
            ("Vilket vin passar till sill och Janssons frestelse?", "Sill i lag är syrlig och söt, och Janssons frestelse salt och krämig. Ett torrt, friskt vitt vin med hög syra, som riesling eller grüner veltliner, klarar båda, och en torr mousserande fungerar också. Röda viner med mycket tanniner blir lätt metalliska mot sillen."),
            ("Vilket vin passar till gravlax och rökt lax?", "Gravlax och rökt lax vill ha ett friskt vitt vin, gärna riesling, sauvignon blanc eller chablis, eller en torr mousserande. Hovmästarsåsen är söt, så ett vin med lite fruktighet balanserar den. Se också [[vin-till-lax|Vin till lax]]."),
            ("Vilket vin passar till köttbullar, prinskorv och revbensspjäll?", "De varma rätterna på julbordet är salta, feta och ofta lite söta. Ett lätt till medelfylligt, fruktigt rött vin med mjuka tanniner passar bäst, som pinot noir, gamay eller en fruktig rioja crianza. Listan med rött till julbordet ovan är ett bra ställe att börja."),
            ("Vilket vin passar till lutfisk?", "Lutfisk har mild smak och serveras med vit sås, ärtor och kryddpeppar. Ett torrt, friskt vitt vin som riesling eller chablis passar bäst och tar inte över den milda fisken."),
            ("Vilket vin passar till risalamalta och julgodis?", "Till efterrätten behövs ett vin med sötma, annars smakar vinet surt. En söt mousserande som moscato d'Asti passar till risalamalta med körsbärs- eller hallonsås, och ett sött dessertvin till julgodis och pepparkakor."),
            ("Vilket vin passar till julskinka?", "Skinkan är fet och salt – frukt och syra lyfter den. Bland vinerna Systembolaget anger till fläsk har {topp:Rött till julskinkan under 200 kr (fläsk)} (rött) och {topp:Vitt till julskinkan under 200 kr (fläsk)} (vitt) högst betyg just nu."),
            ("Finns det dyrare viner till julskinkan?", "Ja. Mellan 200 och 400 kr har {topp:Rött till julskinkan, 200 till 400 kr} (rött) och {topp:Vitt till julskinkan, 200 till 400 kr} (vitt) högst betyg just nu. De flesta vinerna i den prisklassen ligger i det tillfälliga sortimentet och finns bara i utvalda butiker."),
            ("Vad bygger listorna på?", "Listorna under 200 kr visar viner i Systembolagets fasta sortiment, i 75 cl och med minst 300 betyg, sorterade efter betyg. Listorna från 200 till 400 kr tar även med det tillfälliga sortimentet. Systembolaget anger få viner till buffémat över 200 kr, så de dyrare listorna gäller julskinkan."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="vin-till-lax", kort="Vin till lax",
       tittel="Vin till lax och fisk – bäst betyg på Systembolaget",
       beskr="Vita och rosa viner som passar till lax och fisk, rankade efter betyg från tusentals vindrickare. Systembolagets fasta sortiment.",
       h1="Vin till lax och fisk",
       ingress="Fisk har en delikat smak – frisk syra och lite tanniner passar bäst. Här är vinerna Systembolaget anger passar till fisk, rankade efter betyg.",
       seksjoner=[("Vitt till lax och fisk under 200 kr", "category='hvitvin' AND pairings LIKE '%C%' AND price <= 200", 10),
                  ("Rosé till lax under 200 kr", "category='rosévin' AND pairings LIKE '%C%' AND price <= 200", 5)],
       faq=[("Vilket vin passar till lax?", "Ett friskt vitt vin – chardonnay, riesling eller sauvignon blanc – eller en torr rosé. Högst betyg just nu: {topp:Vitt till lax och fisk under 200 kr}."),
            ("Kan man dricka rött vin till lax?", "Ja, om det är lätt och har lite tanniner, till exempel pinot noir. Kraftiga röda viner gör fisken metallisk."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="vin-till-alg", kort="Vin till älg och vilt",
       tittel="Vin till älg och vilt – bäst betyg på Systembolaget",
       beskr="Röda viner till älg, hjort och annat vilt, rankade efter betyg från tusentals vindrickare. Systembolagets fasta sortiment.",
       h1="Vin till älg och vilt",
       ingress="Älg och hjort är magert och kraftigt – mörk frukt och fyllighet passar. Här är vinerna Systembolaget anger passar till vilt, rankade efter betyg.",
       seksjoner=[("Rött till älg och vilt under 250 kr", "category='rødvin' AND (pairings LIKE '%H%' OR pairings LIKE '%G%') AND price <= 250", 10)],
       faq=[("Vilket vin passar till älg?", "Ett fylligt rött vin med mörk frukt, till exempel från Rhône, Piemonte eller Rioja. Högst betyg just nu: {topp:Rött till älg och vilt under 250 kr}."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="basta-roda-vinet-under-150", kort="Bästa röda under 150 kr",
       tittel="Bästa röda vinet under 150 kr och upp till 300 kr",
       beskr="Röda viner under 150 kr och från 150 till 300 kr i Systembolagets fasta sortiment, rankade efter betyg från vindrickare. Uppdateras varje vecka.",
       h1="Bästa röda vinet under 150 kr och upp till 300 kr",
       ingress="De röda vinerna under 150 kr och från 150 till 300 kr i Systembolagets fasta sortiment, de sex med högst betyg i varje prisklass, rankade efter betyg från tusentals vanliga vindrickare.",
       seksjoner=[("Rött under 150 kr", "category='rødvin' AND price <= 150", 6),
                   ("Rött från 150 till 300 kr", "category='rødvin' AND price > 150 AND price <= 300", 6)],
       faq=[("Vilket är det bästa röda vinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Rött under 150 kr}. Listan ovan visar fler."),
            ("Vilket är det bästa röda vinet från 150 till 300 kr på Systembolaget?", "I prisklassen från 150 till 300 kr har {topp:Rött från 150 till 300 kr} högst betyg just nu. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="basta-vita-vinet-under-150", kort="Bästa vita under 150 kr",
       tittel="Bästa vita vinet under 150 kr och upp till 300 kr",
       beskr="Vita viner under 150 kr och från 150 till 300 kr i Systembolagets fasta sortiment, rankade efter betyg från vindrickare. Uppdateras varje vecka.",
       h1="Bästa vita vinet under 150 kr och upp till 300 kr",
       ingress="De vita vinerna under 150 kr och från 150 till 300 kr i Systembolagets fasta sortiment, de sex med högst betyg i varje prisklass, rankade efter betyg från tusentals vanliga vindrickare.",
       seksjoner=[("Vitt under 150 kr", "category='hvitvin' AND price <= 150", 6),
                   ("Vitt från 150 till 300 kr", "category='hvitvin' AND price > 150 AND price <= 300", 6)],
       faq=[("Vilket är det bästa vita vinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Vitt under 150 kr}. Listan ovan visar fler."),
            ("Vilket är det bästa vita vinet från 150 till 300 kr på Systembolaget?", "I prisklassen från 150 till 300 kr har {topp:Vitt från 150 till 300 kr} högst betyg just nu. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
  dict(slug="basta-rosevinet-under-150", kort="Bästa rosé under 150 kr",
       tittel="Bästa rosévinet under 150 kr och upp till 300 kr",
       beskr="Rosévin under 150 kr och från 150 till 300 kr på Systembolaget, rankade efter betyg från vindrickare. Uppdateras varje vecka.",
       h1="Bästa rosévinet under 150 kr och upp till 300 kr",
       ingress="Rosévinerna under 150 kr och från 150 till 300 kr på Systembolaget, de sex med högst betyg i varje prisklass, rankade efter betyg från tusentals vanliga vindrickare. Rosé är populärt till påsk, vår och sommar. I den högre prisklassen ingår även tillfälligt sortiment.",
       seksjoner=[("Rosé under 150 kr", "category='rosévin' AND price <= 150", 6),
                   # bare to rosé i fast sortiment fra 150 til 300 kr (30.12.2026): tillfälligt sortiment tas med
                   ("Rosé från 150 till 300 kr", "category='rosévin' AND price > 150 AND price <= 300", 6,
                    dict(utvalg=("Fast sortiment", "Tillfälligt sortiment"), unik=True,
                         notat="Här ingår även tillfälligt sortiment, som finns i utvalda butiker så länge lagret räcker. Kolla lager i appen."))],
       kilde=("Vinerna på sidan kommer från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt. "
              "Listan i högre prisklass tar även med det tillfälliga sortimentet, som det står vid listan."),
       faq=[("Vilket är det bästa rosévinet under 150 kr på Systembolaget?", "Högst betyg i det fasta sortimentet just nu har {topp:Rosé under 150 kr}. Listan ovan visar fler."),
            ("Vilket är det bästa rosévinet från 150 till 300 kr på Systembolaget?", "I prisklassen från 150 till 300 kr har {topp:Rosé från 150 till 300 kr} högst betyg just nu, räknat med det tillfälliga sortimentet. Listan ovan visar fler."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")]),
]

def _druer(*d):
    return "(" + " OR ".join(f"grapes LIKE '%{x}%'" for x in d) + ")"

BUTIKK_FAQ_NO = ("Hvordan vet jeg om butikken min har vinen?", "I appen VinGPT velger du din egen Vinmonopol-butikk og ser hvilke av vinene som står på hylla der, rangert etter vurdering.")
_CREMANT = "(name LIKE '%rémant%' OR name LIKE '%remant%' OR sub_district LIKE '%rémant%')"
_PROSECCO = "(district='Prosecco' OR sub_district LIKE '%Prosecco%' OR name LIKE '%rosecco%')"
BASIS_NO = "Listene gjelder Vinmonopolets basisutvalg, som de fleste butikker har eller kan bestille til butikken."

GUIDER_NO = [
  dict(slug="vin-til-ribbe", kort="Vin til ribbe",
       tittel="Vin til ribbe – best vurderte i Vinmonopolets basisutvalg",
       beskr="Rødvin og riesling til ribbe i Vinmonopolets basisutvalg. Frisk syre og litt sødme passer til fett, surkål og svor. Rangert etter vurderinger.",
       h1="Vin til ribbe",
       ingress="Ribbe er fett og salt, ofte med surkål og rødkål ved siden av. Da passer en vin med god frukt og frisk syre. Hvitvin til ribbe kan høres rart ut, men er et klassisk valg: en riesling med frisk syre og gjerne litt sødme skjærer gjennom fettet og møter det søtsure i surkål og rødkål. Vinmonopolet har ingen egen kategori for ribbe. Rødvinene her er dem polet oppgir passer til «ribbe og svin» (matkode Q i katalogen). Hvitvinene er valgt på druer og stil: riesling, gewürztraminer, pinot gris og chenin blanc med frisk syre. Begge listene er rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til ribbe under 250 kr", "category='rødvin' AND pairings LIKE '%Q%' AND price <= 250", 8),
                  ("Riesling og annen aromatisk hvitvin til ribbe under 250 kr", "category='hvitvin' AND " + _druer("Riesling","Gew%rztraminer","Pinot Gris","Chenin") + " AND friskhet >= 7 AND price <= 250", 10)],
       faq=[("Hvilken vin passer til ribbe?", "Ribba er fet og salt, så frukt og frisk syre løfter den. En fruktig rødvin med moderate tanniner, eller en riesling med frisk syre og gjerne litt sødme, fungerer for de fleste. Høyest vurdering akkurat nå har {topp:Rødvin til ribbe under 250 kr} (rød) og {topp:Riesling og annen aromatisk hvitvin til ribbe under 250 kr} (hvit)."),
            ("Kan man drikke hvitvin til ribbe?", "Ja. Hvitvin er et klassisk valg til ribbe. Frisk syre skjærer gjennom fettet og den sprø svoren, og en riesling med litt sødme passer godt til surkål, rødkål og medisterkaker. Velg riesling, gewürztraminer eller pinot gris framfor eikelagret chardonnay. På tyske etiketter betyr «feinherb» eller «Kabinett» ofte at vinen har litt sødme."),
            ("Hva bygger listene på?", "Rødvinene er dem Vinmonopolet merker med «ribbe og svin». Hvitvinene er valgt på druene riesling, gewürztraminer, pinot gris og chenin blanc med frisk syre (friskhet 7 eller høyere), fordi polets matkode også tar med hvitviner som passer dårligere, som eikelagret chardonnay. Alle er fra basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-pinnekjott", kort="Vin til pinnekjøtt",
       tittel="Vin til pinnekjøtt – best vurderte på Vinmonopolet",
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
                  ("Rødvin til lam, 300 til 500 kr", "category='rødvin' AND pairings LIKE '%F%' AND price > 300 AND price <= 500", 8)],
       faq=[("Hvilken vin passer til lam?", "Rødvin med moden frukt og moderate tanniner, for eksempel fra Rhône, Rioja eller Toscana, passer til de fleste lamretter. Høyest vurdering blant vinene polet oppgir til lam har {topp:Rødvin til lam under 300 kr} under 300 kr, og {topp:Rødvin til lam, 300 til 500 kr} mellom 300 og 500 kr."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til, og har én felles kategori for lam og pinnekjøtt. Listene viser rødvinene med den kategorien, i basisutvalget, i 75 cl og med minst 300 vurderinger."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-torsk-og-fisk", kort="Vin til torsk og fisk",
       tittel="Vin til torsk og fisk – best vurderte på Vinmonopolet",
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
       beskr="Champagne, crémant, cava og prosecco i Vinmonopolets basisutvalg, rangert etter vurderinger fra vinelskere. Hvilken stil passer til hva?",
       h1="Bobler til nyttårsaften",
       ingress="Til nyttårsaften står valget som regel mellom champagne, crémant, cava og prosecco. Champagne har mest dybde og passer som aperitiff eller til fisk og skalldyr. Crémant er fransk musserende vin laget på samme måte som champagne, men fra andre områder. Cava er tørr og frisk fra Spania, og prosecco er lett og fruktig, og et enkelt valg som aperitiff. Til kransekake og dessert passer musserende vin med litt sødme best, som demi-sec, semi seco, Asti og moscato, fordi en helt tørr musserende kan oppleves syrlig mot noe søtt. Vinmonopolet har ingen egen kategori for nyttår; listene her er musserende vin fra basisutvalget, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Champagne under 600 kr", "category='musserende_vin' AND district='Champagne' AND price <= 600", 8),
                  ("Crémant fra Frankrike", "category='musserende_vin' AND " + _CREMANT, 6),
                  ("Cava fra Spania", "category='musserende_vin' AND district='Cava'", 6),
                  ("Prosecco fra Italia", "category='musserende_vin' AND " + _PROSECCO, 6),
                  ("Musserende vin med sødme til kransekake og dessert", "category='musserende_vin' AND sodme >= 5", 8)],
       lenker={"Champagne under 600 kr": "champagne", "Prosecco fra Italia": "cremant-cava-prosecco"},
       faq=[("Hvilken champagne har høyest vurdering i basisutvalget?", "Blant champagnene under 600 kr i basisutvalget har {topp:Champagne under 600 kr} høyest vurdering akkurat nå. Listen over viser flere, med pris og antall vurderinger."),
            ("Hva er forskjellen på champagne, crémant, cava og prosecco?", "Champagne kommer fra Champagne i Frankrike, crémant fra andre franske områder som Bourgogne, Alsace og Loire, cava fra Spania og prosecco fra Nord-Italia. Champagne, crémant og cava lages med tradisjonell metode, der den andre gjæringen skjer på selve flasken og vinen ligger på gjærbunnfallet en stund. Det gir som regel finere, mer vedvarende bobler og toner av brød og nøtter. Prosecco lages vanligvis på tank, som beholder frisk, fruktig duft av eple og pære. Listene over rangerer hver stil etter vurderinger."),
            ("Hvilke bobler utenom champagne har høyest vurdering?", "Blant vinene i basisutvalget har {topp:Crémant fra Frankrike} høyest vurdering av crémant akkurat nå, {topp:Cava fra Spania} av cava og {topp:Prosecco fra Italia} av prosecco."),
            ("Hva betyr brut, extra dry og demi-sec?", "Det handler om hvor mye sukker som er tilsatt på slutten, regnet i gram per liter. Brut nature og extra brut er helt tørre, brut har under 12 gram og er den vanligste stilen. Extra dry har 12 til 17 gram og er altså litt søtere enn brut, selv om navnet tilsier noe annet. Sec har 17 til 32 gram og demi-sec 32 til 50 gram, og er merkbart søtt. Prosecco merkes med de samme betegnelsene."),
            ("Hvilken musserende vin passer til kransekake?", "Kransekake er søt, og marsipanen trenger en vin med litt sødme for å balansere. Velg demi-sec, semi seco, Asti eller moscato framfor en helt tørr brut, som kan oppleves syrlig mot noe søtt. Høyest vurdering blant de søtere musserende vinene i basisutvalget har {topp:Musserende vin med sødme til kransekake og dessert} akkurat nå."),
            ("Hvilken temperatur og hvilket glass passer til musserende vin?", "Servér musserende vin godt kjølt, rundt 6 til 8 grader. Det tar noen timer i kjøleskap, eller omtrent en halvtime i en bøtte med is og vann. Et tulipanformet glass eller et smalt hvitvinsglass gir bedre duft enn en flat coupe, og holder på boblene bedre."),
            ("Hvilken vin passer til nyttårsmaten?", "Det kommer an på hva som står på bordet. Til kalkun med fløtesaus og waldorfsalat passer en fyldig hvitvin som chardonnay eller en lett, fruktig rødvin som pinot noir: [[vin-til-kylling-og-kalkun|Vin til kylling og kalkun]]. Til hummer, kreps og annet skalldyr passer champagne eller en frisk hvitvin: [[vin-til-skalldyr-og-reker|Vin til skalldyr og reker]]. Til indrefilet og annet storfe passer en fyldigere rødvin: [[vin-til-biff-og-storfe|Vin til biff og storfe]]. Til hjort, rein og annet vilt: [[vin-til-elg-og-vilt|Vin til elg og vilt]]."),
            ("Kan jeg drikke musserende vin til kalkunen?", "Ja. En tørr champagne eller crémant har syre nok til fløtesausen og er fyldig nok til det lyse kjøttet, så den som vil, kan ha bobler gjennom hele måltidet. Velg brut framfor de søtere stilene til hovedretten, og spar en vin med litt sødme til kransekaken."),
            ("Finnes det alkoholfrie bobler?", "Ja. Vi har en egen liste over alkoholfrie bobler i basisutvalget, rangert etter vurdering: [[alkoholfrie-bobler|Beste alkoholfrie bobler på Vinmonopolet]]. Der står flaskestørrelsen ved hver vin, siden noen er småflasker."),
            BUTIKK_FAQ_NO]),
  dict(slug="champagne", kort="Beste champagne",
       tittel=f"Beste champagne på Vinmonopolet {AAR} – best vurdert",
       beskr="Champagne i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vinelskere, delt etter pris. Med forklaring på brut, årgang og lagring.",
       h1="Beste champagne på Vinmonopolet",
       ingress="Champagnen med best vurdering på polet akkurat nå er {topp:Champagne under 400 kr} under 400 kr og {topp:Champagne fra 400 til 500 kr} mellom 400 og 500 kr. Champagne er musserende vin fra Champagne-området i Frankrike, laget etter tradisjonell metode. Her er champagnene i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vinelskere og delt i tre prisgrupper, slik at du kan sammenligne innenfor den prisklassen du har i tankene. De fleste er brut uten årgang, huset sin faste stil; noen få er årgangschampagne fra ett enkelt år. Prisgruppene bygger på basisutvalget, som de fleste butikker har eller kan bestille til butikken. Lista nederst, prestisjechampagne over 800 kr, er hentet fra andre utvalg og må bestilles eller finnes i utvalgte butikker.",
       seksjoner=[("Champagne under 400 kr", "category='musserende_vin' AND district='Champagne' AND price <= 400", 8),
                  ("Champagne fra 400 til 500 kr", "category='musserende_vin' AND district='Champagne' AND price > 400 AND price <= 500", 8),
                  ("Champagne fra 500 til 800 kr", "category='musserende_vin' AND district='Champagne' AND price > 500 AND price <= 800", 10),
                  # Eneste liste utenfor basisutvalget (19.12.2026, Jens): 4. element overstyrer utvalgsvilkåret for seksjonen.
                  ("Prestisjechampagne", "category='musserende_vin' AND district='Champagne' AND price > 800", 8,
                   dict(utvalg=("Bestillingsutvalget", "Tilleggsutvalget", "Spesialutvalg"), min=1000, unik=True,
                        notat="Disse er ikke i basisutvalget: de må bestilles eller finnes i utvalgte butikker. Sjekk lager i appen."))],
       faq=[("Hvilken champagne har høyest vurdering i basisutvalget?", "Høyest vurdering under 400 kr har {topp:Champagne under 400 kr} akkurat nå, mellom 400 og 500 kr {topp:Champagne fra 400 til 500 kr}, og fra 500 til 800 kr {topp:Champagne fra 500 til 800 kr}."),
            ("Hva er den beste champagnen på polet?", "Det kommer an på hvor mye du vil bruke. Av champagnene Vinmonopolet fører fast, har {topp:Champagne under 400 kr} best vurdering under 400 kr akkurat nå, og {topp:Champagne fra 500 til 800 kr} best vurdering fra 500 til 800 kr. Listene oppdateres hver uke."),
            ("Hva er den beste champagnen under 500 kr?", "Under 400 kr har {topp:Champagne under 400 kr} best vurdering akkurat nå, og mellom 400 og 500 kr {topp:Champagne fra 400 til 500 kr}. Begge er i basisutvalget, som de fleste butikker har eller kan bestille til butikken."),
            ("Hvilken prestisjechampagne har høyest vurdering?", "Av prestisjechampagnene over 800 kr har {topp:Prestisjechampagne} høyest vurdering akkurat nå. Disse vinene er ikke i basisutvalget: de må bestilles eller finnes i utvalgte butikker, så sjekk lager i appen før du drar."),
            ("Hva gjør en musserende vin til champagne?", "Navnet er beskyttet. Champagne må komme fra det avgrensede området Champagne i Frankrike, lages av druene chardonnay, pinot noir og pinot meunier, og få sin musserende kraft ved at den andre gjæringen skjer på flasken (tradisjonell metode). Musserende vin fra andre steder kan ikke kalles champagne, selv om den lages på samme måte."),
            ("Hva er forskjellen på champagne med og uten årgang?", "Champagne uten årgang er en blanding av flere høstår, slik at huset kan holde samme stil fra år til år, og må ligge minst 15 måneder før den slippes. Årgangschampagne (millésime) kommer fra ett enkelt høstår, lages bare i gode år og må ligge minst tre år. Den har ofte mer dybde og modenhet, og koster som regel mer."),
            ("Hva betyr brut nature, extra brut og brut?", "Det sier hvor mye sukker som er tilsatt til slutt, regnet i gram per liter. Brut nature har ikke tilsatt sukker (under 3 gram), extra brut har inntil 6 gram og brut under 12 gram. Brut er den vanligste stilen. Extra dry (12 til 17 gram) og demi-sec (32 til 50 gram) er søtere. Blanc de blancs betyr at champagnen kun er laget av hvite druer, vanligvis chardonnay."),
            ("Hvor lenge holder champagne seg etter åpning?", "Med en propp for musserende vin i kjøleskapet holder den seg som regel i en til tre dager, men boblene svekkes gradvis, så den smaker best samme dag. Uåpnet kan champagne uten årgang ligge i noen år, og årgangschampagne lenger, helst mørkt og kjølig."),
            ("Hva bygger listene på?", "Prisgruppene viser champagne i Vinmonopolets basisutvalg, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Prestisjelisten viser champagne over 800 kr fra bestillingsutvalget, tilleggsutvalget og spesialutvalget, i 75 cl og med minst 1000 vurderinger; hver cuvée står bare én gang. Rosé- og blanc de blancs-champagne har for få viner med nok vurderinger til egne lister."),
            BUTIKK_FAQ_NO]),
  dict(slug="cremant-cava-prosecco", kort="Crémant, cava eller prosecco",
       tittel="Crémant, cava eller prosecco? Beste bobler under 250 kr",
       beskr="Hva er forskjellen på crémant, cava og prosecco, og når passer hver stil? De best vurderte boblene under 250 kr i Vinmonopolets basisutvalg.",
       h1="Crémant, cava eller prosecco? Beste bobler under 250 kr",
       ingress="Alle tre er musserende vin utenfor Champagne, men de smaker ulikt. Crémant er fransk og laget som champagne, med fyldig, rund smak og ofte toner av brød. Cava fra Spania er tørr og frisk, med toner av sitrus og mineral. Prosecco fra Italia er lett og fruktig, og lages på tank. Velg prosecco som enkel aperitiff, cava eller crémant når du vil ha mer struktur, og crémant til mat som fisk, skalldyr og lyst kjøtt. Listene her er delt etter stil og prisramme under 250 kr, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Crémant under 200 kr", "category='musserende_vin' AND " + _CREMANT + " AND price <= 200", 8),
                  ("Cava under 170 kr", "category='musserende_vin' AND district='Cava' AND price <= 170", 8),
                  ("Prosecco under 160 kr", "category='musserende_vin' AND " + _PROSECCO + " AND price <= 160", 8),
                  ("Rosé-bobler under 250 kr", "category='musserende_vin' AND (district IS NULL OR district!='Champagne') AND (name LIKE '%Rosé%' OR name LIKE '% Rose %' OR name LIKE '%Rose N%') AND price <= 250", 8)],
       faq=[("Hva er forskjellen på crémant, cava og prosecco?", "Crémant lages i Frankrike utenfor Champagne, blant annet i Bourgogne, Alsace, Loire og Jura. Cava lages i Spania, mest i Penedès. Prosecco lages i Nord-Italia, på druen glera. Crémant og cava lages med tradisjonell metode, der den andre gjæringen skjer på flasken. Prosecco lages vanligvis på tank, som bevarer frisk frukt, men gir løsere og mindre vedvarende bobler."),
            ("Hvilken er best som aperitiff?", "Alle tre fungerer. Prosecco er lett og fruktig og passer for de fleste. Cava og crémant har tørrere og mer strukturert smak, og egner seg også til mat. Hvis du vil ha litt sødme, se etter «extra dry» på prosecco og «semi seco» på cava."),
            ("Hvilken crémant, cava og prosecco har høyest vurdering?", "Under 200 kr har {topp:Crémant under 200 kr} høyest vurdering av crémant akkurat nå. Av cava under 170 kr har {topp:Cava under 170 kr} høyest, og av prosecco under 160 kr {topp:Prosecco under 160 kr}."),
            ("Er crémant, cava og prosecco det samme som champagne?", "Nei. Champagne er et beskyttet navn for musserende vin fra Champagne i Frankrike. Crémant er den franske betegnelsen for musserende vin laget på samme måte i andre områder, cava er spansk og prosecco italiensk."),
            ("Hva bygger listene på?", "Listene viser musserende vin i Vinmonopolets basisutvalg, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Crémant er vin med crémant i navnet eller opprinnelsen, cava er vin fra området Cava, og prosecco er vin fra Prosecco-området eller med prosecco i navnet. Rosé-listen samler rosébobler fra alle tre stilene."),
            BUTIKK_FAQ_NO]),
  dict(slug="best-vurderte-rodvin-under-200", kort="Rødvin under 200 kr",
       tittel="Best vurderte rødvin under 200 kr og opp til 500 kr",
       beskr="Rødvin under 200 kr og fra 200 til 500 kr i Vinmonopolets basisutvalg, rangert etter vurderinger fra vinelskere. Oppdatert hver uke.",
       h1="Best vurderte rødvin under 200 kr og opp til 500 kr",
       ingress="Rødvinene under 200 kr og fra 200 til 500 kr i Vinmonopolets basisutvalg, de seks best vurderte i hver prisklasse, rangert etter vurderinger fra tusenvis av vanlige vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin under 200 kr", "category='rødvin' AND price <= 200", 6),
                   ("Rødvin fra 200 til 500 kr", "category='rødvin' AND price > 200 AND price <= 500", 6)],
       lenker={"Rødvin fra 200 til 500 kr": "best-vurderte-rodvin-under-500"},
       faq=[("Hvilken rødvin under 200 kr har høyest vurdering?", "I basisutvalget har {topp:Rødvin under 200 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            ("Hvilken rødvin fra 200 til 500 kr har høyest vurdering?", "I prisklassen fra 200 til 500 kr har {topp:Rødvin fra 200 til 500 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            BUTIKK_FAQ_NO]),
  dict(slug="best-vurderte-hvitvin-under-200", kort="Hvitvin under 200 kr",
       tittel="Best vurderte hvitvin under 200 kr og opp til 500 kr",
       beskr="Hvitvin under 200 kr og fra 200 til 500 kr i Vinmonopolets basisutvalg, rangert etter vurderinger fra vinelskere. Oppdatert hver uke.",
       h1="Best vurderte hvitvin under 200 kr og opp til 500 kr",
       ingress="Hvitvinene under 200 kr og fra 200 til 500 kr i Vinmonopolets basisutvalg, de seks best vurderte i hver prisklasse, rangert etter vurderinger fra tusenvis av vanlige vinelskere. " + BASIS_NO,
       seksjoner=[("Hvitvin under 200 kr", "category='hvitvin' AND price <= 200", 6),
                   ("Hvitvin fra 200 til 500 kr", "category='hvitvin' AND price > 200 AND price <= 500", 6)],
       faq=[("Hvilken hvitvin under 200 kr har høyest vurdering?", "I basisutvalget har {topp:Hvitvin under 200 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            ("Hvilken hvitvin fra 200 til 500 kr har høyest vurdering?", "I prisklassen fra 200 til 500 kr har {topp:Hvitvin fra 200 til 500 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            BUTIKK_FAQ_NO]),
  dict(slug="best-vurderte-rosevin-under-200", kort="Rosévin under 200 kr",
       tittel="Best vurderte rosévin under 200 kr og opp til 500 kr",
       beskr="Rosévin under 200 kr og fra 200 til 500 kr i Vinmonopolets basisutvalg, rangert etter vurderinger fra vinelskere. Oppdatert hver uke.",
       h1="Best vurderte rosévin under 200 kr og opp til 500 kr",
       ingress="Rosévinene under 200 kr og fra 200 til 500 kr i Vinmonopolets basisutvalg, de seks best vurderte i hver prisklasse, rangert etter vurderinger fra tusenvis av vanlige vinelskere. Rosé er populært til påske, vår og sommer. " + BASIS_NO,
       seksjoner=[("Rosévin under 200 kr", "category='rosévin' AND price <= 200", 6),
                   ("Rosévin fra 200 til 500 kr", "category='rosévin' AND price > 200 AND price <= 500", 6)],
       faq=[("Hvilken rosévin under 200 kr har høyest vurdering?", "I basisutvalget har {topp:Rosévin under 200 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            ("Hvilken rosévin fra 200 til 500 kr har høyest vurdering?", "I prisklassen fra 200 til 500 kr har {topp:Rosévin fra 200 til 500 kr} høyest vurdering akkurat nå. Listen over viser flere."),
            BUTIKK_FAQ_NO]),
  # 25.12.2026 (Jens «Yes»): egen side for søket «beste rødvin under 500» (33 visninger/28 d, posisjon 10 på under-200-siden).
  dict(slug="best-vurderte-rodvin-under-500", kort="Rødvin under 500 kr",
       tittel="Beste rødvin under 500 kr på Vinmonopolet",
       beskr="Rødvinene med de beste vurderingene fra 200 til 500 kr i Vinmonopolets basisutvalg, delt i tre prisklasser. Oppdatert hver uke.",
       h1="Beste rødvin under 500 kr",
       ingress="Skal du ha en rødvin til en middag litt utenom det vanlige, eller en flaske å gi bort, er det mye å velge i mellom 200 og 500 kr. Her er rødvinene med de beste vurderingene i Vinmonopolets basisutvalg i tre prisklasser: 200 til 300 kr, 300 til 400 kr og 400 til 500 kr, rangert etter vurderinger fra tusenvis av vanlige vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin fra 200 til 300 kr", "category='rødvin' AND price > 200 AND price <= 300", 8),
                  ("Rødvin fra 300 til 400 kr", "category='rødvin' AND price > 300 AND price <= 400", 8),
                  ("Rødvin fra 400 til 500 kr", "category='rødvin' AND price > 400 AND price <= 500", 8)],
       faq=[("Hvilken rødvin under 500 kr har høyest vurdering?", "Fra 200 til 300 kr har {topp:Rødvin fra 200 til 300 kr} høyest vurdering akkurat nå, fra 300 til 400 kr {topp:Rødvin fra 300 til 400 kr} og fra 400 til 500 kr {topp:Rødvin fra 400 til 500 kr}. Listene over viser flere i hver prisklasse."),
            ("Er en rødvin til 400 kr bedre enn en til 200 kr?", "Ikke nødvendigvis. Vurderingene stiger i snitt med prisen, men forskjellen mellom vinene i samme prisklasse er ofte større enn forskjellen mellom prisklassene. Derfor lønner det seg å se på vurderingen og ikke bare prisen. Over 300 kr betaler du ofte for lengre lagring, kjente områder som Barolo, Bourgogne og Bordeaux, og mindre produksjon."),
            ("Hva slags rødvin får jeg mellom 200 og 500 kr?", "Mye av det klassiske: ripasso og amarone fra Veneto, rioja reserva og gran reserva, chianti classico, barolo og barbaresco, rødvin fra Rhône og Bordeaux, og pinot noir fra Bourgogne og den nye verden. Opphavet står ved hver vin i listene."),
            ("Hva med rødvin under 200 kr?", "Rødvinene med de beste vurderingene under 200 kr har en egen side: [[best-vurderte-rodvin-under-200|Best vurderte rødvin under 200 kr]]."),
            ("Hva bygger listene på?", "Listene viser rødvin i Vinmonopolets basisutvalg, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Viner med færre vurderinger er ikke med, selv om de kan være gode."),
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
       faq=[("Hvilken vin passer til julemat?", "Det kommer an på retten. Til fet og salt mat som ribbe og pinnekjøtt passer frukt og frisk syre. Til fisk passer en frisk, tørr hvitvin. Høyest vurdering akkurat nå har {topp:Ribbe: rødvin under 250 kr} til ribbe, {topp:Pinnekjøtt: rødvin under 300 kr} til pinnekjøtt og {topp:Torsk og fisk: hvitvin under 250 kr} til fisk. Listene over viser flere for hver rett."),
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
       tittel="Vin til elg og vilt – best vurderte på Vinmonopolet",
       beskr="Rødvin til elg, hjort og annet vilt: vinene Vinmonopolet selv oppgir passer til vilt, rangert etter vurderinger fra tusenvis av vinelskere.",
       h1="Vin til elg og vilt",
       ingress="Elg og hjort er magert og kraftig kjøtt. Mørk frukt og fylde passer. Vinmonopolet oppgir hvilke viner som passer til storvilt (H) og småvilt (G); listene her bygger på begge kodene, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til elg og vilt under 300 kr", "category='rødvin' AND (pairings LIKE '%H%' OR pairings LIKE '%G%') AND price <= 300", 10),
                  ("Rødvin til elg og vilt, 300 til 500 kr", "category='rødvin' AND (pairings LIKE '%H%' OR pairings LIKE '%G%') AND price > 300 AND price <= 500", 8)],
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
            ("Passer musserende vin til skalldyr?", "Ja, syre og bobler løfter skalldyr. Høyest vurdering blant de musserende vinene polet oppgir til skalldyr har {topp:Bobler til skalldyr og reker under 400 kr}. Vil du ha champagne, se [[champagne|Beste champagne på Vinmonopolet]]."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Listene viser vinene som er merket «skalldyr», i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-kylling-og-kalkun", kort="Vin til kylling og kalkun",
       tittel="Vin til kylling og kalkun – best vurderte på Vinmonopolet",
       beskr="Hvitvin og rødvin til kylling og kalkun, også nyttårskalkunen: vinene polet oppgir til lyst kjøtt, rangert etter vurderinger fra vinelskere.",
       h1="Vin til kylling og kalkun",
       ingress="Kylling og kalkun har mild smak og passer til både hvitvin og lett til middels rødvin. Vinmonopolet har ingen egen kategori for kylling; listene her bygger på vinene polet oppgir passer til «lyst kjøtt» (matkode D i katalogen, som også omfatter kalv), rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til kylling og kalkun under 250 kr", "category='rødvin' AND pairings LIKE '%D%' AND price <= 250", 10),
                  ("Hvitvin til kylling og kalkun under 250 kr", "category='hvitvin' AND pairings LIKE '%D%' AND price <= 250", 10)],
       faq=[("Hvilken vin passer til kylling?", "En rund hvitvin som chardonnay, eller en lett rødvin som pinot noir, passer til de fleste kyllingretter. Høyest vurdering blant vinene polet oppgir til lyst kjøtt har {topp:Hvitvin til kylling og kalkun under 250 kr} (hvit) og {topp:Rødvin til kylling og kalkun under 250 kr} (rød) under 250 kr."),
            ("Hvilken vin passer til kalkun på nyttårsaften?", "Nyttårskalkunen serveres gjerne med fløtesaus, waldorfsalat, rosenkål og tyttebær eller rognebærgelé. Det er sausen og tilbehøret som avgjør vinen. En fyldig hvitvin som chardonnay tåler fløtesausen. Foretrekker du rødt, velg en lett og fruktig rødvin med lite garvestoffer, som pinot noir eller gamay fra Beaujolais, som går godt sammen med det søte og syrlige i tilbehøret. Kraftige, garvestoffrike rødviner kan overdøve det lyse kjøttet. Listene over viser de best vurderte i begge farger."),
            ("Passer champagne til kalkun?", "Ja. En tørr champagne eller crémant har syre nok til fløtesausen, og kan følge hele måltidet. Se [[bobler-til-nyttarsaften|Bobler til nyttårsaften]] for de best vurderte."),
            ("Hva bygger listene på?", "Vinmonopolet oppgir hvilke matretter hver vin passer til. Matkoden omfatter kylling, kalkun og annet lyst kjøtt. Listene viser vinene med den kategorien, i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
]


# Retter uten matkode hos polet: lister på druer og stil (ikke polets matkode). Si det rett ut i ingressen.
UTEN_KODE = "Vinmonopolet har ingen matkode for {rett}. Listene her bygger derfor ikke på polets matkoder, men på druer og stil som ofte anbefales til {rett}: {regel}, rangert etter vurderinger fra tusenvis av vinelskere. "

GUIDER_NO += [
  dict(slug="vin-til-taco", kort="Vin til taco",
       tittel="Vin til taco – best vurderte i Vinmonopolets basisutvalg",
       beskr="Fruktig rødvin, rosé og riesling med litt søthet til taco, rangert etter vurderinger fra vinelskere. Valgt på druer og stil, ikke på polets matkoder.",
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
       beskr="Fyldig, fruktig rødvin til burger, rangert etter vurderinger fra vinelskere. Valgt på druer og stil, ikke på polets matkoder.",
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

# --- Utvidelse 18.12.2026: flere norske guider (pasta, ost, fårikål, grillmat, svin, lutefisk, vegetar) ---
_PINOTGAMAY = _druer("Pinot Noir", "Gamay")
_ITRODE = _druer("Sangiovese", "Barbera", "Montepulciano", "Nero d%Avola", "Corvina", "Primitivo")
_FRISKHVIT_IT = _druer("Pinot Grigio", "Pinot Gris", "Vermentino", "Verdicchio", "Sauvignon Blanc", "Gavi", "Cortese", "Garganega", "Trebbiano", "Fiano", "Falanghina")
_FARIKAL = "fylde BETWEEN 1 AND 8 AND friskhet BETWEEN 8 AND 12 AND garvestoffer BETWEEN 1 AND 7"

GUIDER_NO += [
  dict(slug="vin-til-pasta", kort="Vin til pasta",
       tittel="Vin til pasta – best vurderte i Vinmonopolets basisutvalg",
       beskr="Italiensk rødvin til tomat- og kjøttsaus, frisk hvitvin til fisk og urter, rund hvitvin til krem og pesto. Rangert etter vurderinger fra vinelskere.",
       h1="Vin til pasta",
       ingress="Pastaen selv smaker lite; det er sausen som bestemmer vinen. Tomat- og kjøttsaus har mye syre og trenger en rødvin med minst like frisk syre og middels fylde. Pasta med fisk, skalldyr, sitron eller urter passer best med en tørr, frisk hvitvin, mens kremsaus, carbonara og pesto tåler en rundere hvitvin med litt mer kropp. " + UTEN_KODE.format(rett="pasta", regel="italienske rødviner med frisk syre til tomat og kjøtt, friske hvitviner til lette sauser, og runde hvitviner til krem og pesto") + BASIS_NO,
       seksjoner=[("Italiensk rødvin til pasta med tomat- og kjøttsaus under 250 kr", "category='rødvin' AND country='Italia' AND " + _ITRODE + " AND fylde BETWEEN 5 AND 9 AND friskhet >= 7 AND price <= 250", 10),
                  ("Frisk hvitvin til pasta med fisk, skalldyr og urter under 250 kr", "category='hvitvin' AND " + _FRISKHVIT_IT + " AND friskhet >= 7 AND fylde <= 6 AND price <= 250", 10),
                  ("Rund hvitvin til kremet pasta og pesto under 250 kr", "category='hvitvin' AND " + _druer("Chardonnay", "Viognier", "Pinot Blanc", "Pinot Bianco") + " AND fylde >= 6 AND price <= 250", 10)],
       faq=[("Hvilken vin passer til pasta?", "Se på sausen. Tomat og kjøtt: rødvin med frisk syre, for eksempel sangiovese eller barbera. Fisk, skalldyr og urter: tørr, frisk hvitvin. Krem og pesto: en rundere hvitvin. Høyest vurdering akkurat nå har {topp:Italiensk rødvin til pasta med tomat- og kjøttsaus under 250 kr} (rød), {topp:Frisk hvitvin til pasta med fisk, skalldyr og urter under 250 kr} (frisk hvit) og {topp:Rund hvitvin til kremet pasta og pesto under 250 kr} (rund hvit)."),
            ("Hvilken vin passer til carbonara?", "Carbonara er fet og salt, med egg og spekk. En frisk hvitvin med litt kropp skjærer gjennom fettet uten å bli borte, og en lett, frisk rødvin med lite tannin fungerer også. Unngå tunge, eikete viner."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for pasta. Rødvinene er italienske, laget på sangiovese, barbera, montepulciano, nero d'avola, corvina eller primitivo, med fylde 5 til 9 og friskhet 7 eller høyere. De friske hvitvinene er på druer som pinot grigio, vermentino, verdicchio og sauvignon blanc med friskhet 7 eller høyere og fylde 6 eller lavere, og de runde er chardonnay, viognier eller pinot blanc med fylde 6 eller høyere. Alle er i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Valget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-ost", kort="Vin til ost og spekemat",
       tittel="Vin til ost og spekemat – best vurderte på Vinmonopolet",
       beskr="Rødvin, hvitvin og portvin til ost, og frisk rødvin til spekemat: vinene Vinmonopolet oppgir passer til ost, rangert etter vurderinger fra vinelskere.",
       h1="Vin til ost og spekemat",
       ingress="Ost og spekemat er salt og fett, og det er syre og frukt som rydder opp. Hard og lagret ost tåler rødvin med struktur, mens fersk, myk og krydret ost ofte passer bedre med en frisk hvitvin. Blåmuggost har sterk, salt smak som vinner på noe søtt, for eksempel portvin. Vinmonopolet har en egen matkode for ost (L i katalogen), og det er den de tre første listene bygger på. For spekemat finnes ingen matkode, så den siste listen bygger på stil: rødvin med frisk syre og lite tannin, rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til ost under 300 kr", "category='rødvin' AND pairings LIKE '%L%' AND price <= 300", 8),
                  ("Hvitvin til ost under 250 kr", "category='hvitvin' AND pairings LIKE '%L%' AND price <= 250", 8),
                  ("Portvin og annen sterkvin til ost under 400 kr", "category='sterkvin' AND pairings LIKE '%L%' AND price <= 400", 6),
                  ("Frisk rødvin til spekemat under 250 kr", "category='rødvin' AND fylde BETWEEN 4 AND 8 AND friskhet >= 7 AND garvestoffer BETWEEN 1 AND 6 AND price <= 250", 8)],
       faq=[("Hvilken vin passer til ost?", "Det avhenger av osten. Hard, lagret ost passer til rødvin med moden frukt og moderate tanniner, fersk og myk ost til en frisk hvitvin, og blåmuggost til noe søtt. Høyest vurdering blant vinene polet oppgir til ost har {topp:Rødvin til ost under 300 kr} (rød) og {topp:Hvitvin til ost under 250 kr} (hvit)."),
            ("Hva passer til blåmuggost?", "Blåmuggost er salt og kraftig, og en søt vin gir en kontrast som mange liker. Portvin er den klassiske kombinasjonen. Blant sterkvinene polet oppgir til ost har {topp:Portvin og annen sterkvin til ost under 400 kr} høyest vurdering."),
            ("Hvilken vin passer til spekemat?", "Fenalår, spekeskinke og spekepølse er salt og fett. Da passer en rødvin med frisk syre, middels fylde og lite tannin, som en enkel italiensk eller fransk rødvin. Høyest vurdering i listen har {topp:Frisk rødvin til spekemat under 250 kr}."),
            ("Hva bygger listene på?", "Rød-, hvit- og sterkvinlistene viser vinene Vinmonopolet merker med «ost». Vinmonopolet har ingen matkode for spekemat; den listen viser rødviner med fylde 4 til 8, friskhet 7 eller høyere og garvestoffer 6 eller lavere (samme smaksområde som sommelieren i appen bruker til spekemat). Alle er i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-farikal", kort="Vin til fårikål",
       tittel="Vin til fårikål – best vurderte på Vinmonopolet",
       beskr="Frisk, lett til middels rødvin og frisk hvitvin til fårikål, rangert etter vurderinger fra tusenvis av vinelskere. Valgt på druer og stil.",
       h1="Vin til fårikål",
       ingress="Fårikål er kokt lam og kål med hel pepper og poteter, og smaken er mild, saftig og litt fet. Den vil ikke ha tunge, tanninrike viner som overdøver kålen. Det som passer er en rødvin med god syre, middels fylde og myke tanniner, for eksempel pinot noir eller gamay, eller en frisk hvitvin. " + UTEN_KODE.format(rett="fårikål", regel="friske rødviner med middels fylde og moderate tanniner, pinot noir og gamay for seg, og friske hvitviner") + "Polets matkode for lam (F) er ikke brukt, for den løfter ofte fram fyldige viner som passer bedre til lammestek enn til kokt lam. " + BASIS_NO,
       seksjoner=[("Frisk rødvin til fårikål under 250 kr", "category='rødvin' AND " + _FARIKAL + " AND NOT " + _PINOTGAMAY + " AND price <= 250", 10),
                  ("Pinot noir og gamay til fårikål under 300 kr", "category='rødvin' AND " + _PINOTGAMAY + " AND price <= 300", 8),
                  ("Frisk hvitvin til fårikål under 250 kr", "category='hvitvin' AND friskhet >= 8 AND fylde BETWEEN 4 AND 7 AND price <= 250", 8)],
       faq=[("Hvilken vin passer til fårikål?", "En frisk rødvin med middels fylde og myke tanniner, eller en frisk hvitvin. Pinot noir og gamay er trygge valg. Høyest vurdering akkurat nå har {topp:Frisk rødvin til fårikål under 250 kr} (rød), {topp:Pinot noir og gamay til fårikål under 300 kr} (pinot noir og gamay) og {topp:Frisk hvitvin til fårikål under 250 kr} (hvit)."),
            ("Passer hvitvin til fårikål?", "Ja. Fårikål er kokt og mild, ikke grillet eller stekt, så en frisk hvitvin med god syre og lite eik passer godt til kål og kokt kjøtt. Rik, eikelagret hvitvin gjør seg dårligere."),
            ("Hvorfor ikke bare velge viner merket «lam»?", "Vinmonopolets lam-kode samler viner til alt fra lammestek til pinnekjøtt, og øverst på listene ligger ofte fyldige viner med mye tannin. Fårikål er mildere, så listene her er valgt på friskhet, fylde og tannin (friskhet 8 eller høyere, fylde 8 eller lavere, garvestoffer 7 eller lavere for rødvin). Er du ute etter lammestek, se vin til lam."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-grillmat", kort="Vin til grillmat",
       tittel="Vin til grillmat – best vurderte på Vinmonopolet",
       beskr="Fyldig rødvin til grillet storfe og lam, rosé og lett hvitvin til kylling, fisk og grønnsaker på grillen. Rangert etter vurderinger fra vinelskere.",
       h1="Vin til grillmat",
       ingress="Grillmat er mer enn biff: røyk og stekeskorpe gir kraft, mens kylling, fisk og grønnsaker på grillen er lettere. Til grillet storfe og lam passer en fyldig rødvin med moden frukt, til lyst kjøtt og grønnsaker en frisk hvitvin eller rosé. Listene er delt på hva som ligger på grillen. Rødvinene er dem Vinmonopolet merker med «storfe» (E) eller «lam» (F) og som har god fylde. Hvitvinene er merket «lyst kjøtt» (D). Polet har ingen egen matkode for grillmat, og rosévinene er valgt på stil. Alle er rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til grillet storfe og lam under 300 kr", "category='rødvin' AND (pairings LIKE '%E%' OR pairings LIKE '%F%') AND fylde >= 8 AND price <= 300", 10),
                  ("Hvitvin til grillet kylling og grønnsaker under 250 kr", "category='hvitvin' AND pairings LIKE '%D%' AND fylde BETWEEN 5 AND 8 AND friskhet >= 6 AND price <= 250", 8),
                  ("Rosé til grillmat under 250 kr", "category='rosévin' AND fylde >= 5 AND price <= 250", 8)],
       faq=[("Hvilken vin passer til grillmat?", "Det kommer an på hva som ligger på grillen. Til biff, entrecôte og lam passer en fyldig rødvin med moden frukt. Til kylling, fisk og grønnsaker fungerer hvitvin eller rosé bedre. Høyest vurdering akkurat nå har {topp:Rødvin til grillet storfe og lam under 300 kr} (rød), {topp:Hvitvin til grillet kylling og grønnsaker under 250 kr} (hvit) og {topp:Rosé til grillmat under 250 kr} (rosé)."),
            ("Hvilken vin passer til grillpølse og koteletter?", "Fett og røyk tåler en fruktig rødvin med myke tanniner eller en kraftigere rosé. Se også vin til svinekjøtt, som har egne lister for koteletter og pulled pork."),
            ("Hva bygger listene på?", "Rødvinene er merket «storfe» eller «lam» hos Vinmonopolet og har fylde 8 eller høyere. Hvitvinene er merket «lyst kjøtt» med fylde 5 til 8 og friskhet 6 eller høyere. Rosé har ingen matkode i listen og er valgt på fylde 5 eller høyere. Alle er i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. Valget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-svinekjott", kort="Vin til svinekjøtt",
       tittel="Vin til svinekjøtt – best vurderte på Vinmonopolet",
       beskr="Rødvin og hvitvin til svinestek, koteletter og pulled pork: vinene Vinmonopolet oppgir passer til svin, rangert etter vurderinger fra vinelskere.",
       h1="Vin til svinekjøtt",
       ingress="Svinekjøtt er mildt og litt søtlig, og passer til mer enn man tror. Svinestek og koteletter med brun saus ber om en rødvin med middels fylde og myke tanniner, pulled pork og BBQ-ribbe med sødme og røyk tåler fruktige, fyldigere viner, og til sprø svor og kokt skinke fungerer en frisk hvitvin godt. Vinmonopolet har én matkode for «ribbe og svin» (Q i katalogen), og to av listene bygger på den. Pulled pork-listen er valgt på druer, siden søt, krydret BBQ-saus trenger fruktige viner. Se også vin til ribbe for julebordet. Rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Rødvin til svinestek og koteletter under 300 kr", "category='rødvin' AND pairings LIKE '%Q%' AND fylde BETWEEN 4 AND 7 AND garvestoffer <= 6 AND price <= 300", 8),
                  ("Fruktig rødvin til pulled pork og BBQ-svin under 250 kr", "category='rødvin' AND " + _druer("Zinfandel", "Primitivo", "Grenache", "Garnacha", "Syrah", "Shiraz", "Malbec") + " AND fylde >= 7 AND price <= 250", 8),
                  ("Hvitvin til svinekjøtt under 300 kr", "category='hvitvin' AND pairings LIKE '%Q%' AND " + _druer("Chardonnay", "Pinot Gris", "Viognier", "Chenin", "Pinot Blanc", "Gr%ner") + " AND price <= 300", 6)],
       faq=[("Hvilken vin passer til svinestek og koteletter?", "Rødvin med middels fylde, god frukt og myke tanniner, for eksempel barbera, pinot noir eller en enkel Côtes du Rhône. Høyest vurdering blant vinene polet oppgir til svin har {topp:Rødvin til svinestek og koteletter under 300 kr}."),
            ("Hvilken vin passer til pulled pork?", "Pulled pork har røyk, fett og søt, krydret saus. En fruktig, fyldig rødvin med lite tannin står imot, for eksempel zinfandel, primitivo, grenache eller shiraz. Høyest vurdering i listen har {topp:Fruktig rødvin til pulled pork og BBQ-svin under 250 kr}."),
            ("Kan man drikke hvitvin til svinekjøtt?", "Ja, særlig til svinefilet, kokt skinke og retter med frukt eller fløtesaus. En rund hvitvin som chardonnay eller pinot gris har nok kropp. Høyest vurdering blant hvitvinene polet oppgir til svin har {topp:Hvitvin til svinekjøtt under 300 kr}."),
            ("Hva bygger listene på?", "Rødvinene til svinestek og hvitvinene er merket «ribbe og svin» hos Vinmonopolet. Hvitvinene er i tillegg på druene chardonnay, pinot gris, viognier, chenin blanc, pinot blanc eller grüner veltliner. Pulled pork-listen er valgt på druer (zinfandel/primitivo, grenache/garnacha, syrah/shiraz og malbec med fylde 7 eller høyere), ikke på polets kode. Alle er i basisutvalget, i 75 cl og med minst 300 vurderinger."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-lutefisk", kort="Vin til lutefisk",
       tittel="Vin til lutefisk – best vurderte på Vinmonopolet",
       beskr="Tørr riesling, chablis og annen frisk hvitvin til lutefisk, og lett rødvin til bacon og ertestuing. Rangert etter vurderinger fra vinelskere.",
       h1="Vin til lutefisk",
       ingress="Lutefisk er myk, mild og litt lutsmakende fisk, ofte med bacon, ertestuing, kokte poteter, smør eller sennepssaus. Tradisjonelt drikkes det øl og akevitt til lutefisk, og mange velger vann. Vil du ha vin, trenger den frisk syre som skjærer gjennom smør og bacon, lite eikepreg og ikke for mye alkohol. Tørr riesling og chablis-lignende hvitvin er de tryggeste valgene. En lett rødvin med lite tannin kan fungere når tilbehøret er bacon og ertestuing. Fisk med tung rødvin gir derimot en metallisk smak. " + UTEN_KODE.format(rett="lutefisk", regel="tørr riesling, frisk og lite eiklagret hvitvin, og lett rødvin med lite tannin") + BASIS_NO,
       seksjoner=[("Riesling til lutefisk under 300 kr", "category='hvitvin' AND " + _druer("Riesling") + " AND friskhet >= 8 AND sodme <= 3 AND price <= 300", 10),
                  ("Chablis og annen frisk hvitvin til lutefisk under 300 kr", "category='hvitvin' AND (name LIKE '%Chablis%' OR (" + _druer("Chardonnay", "Gr%ner", "Albari", "Pinot Blanc", "Muscadet", "Melon") + " AND friskhet >= 8 AND fylde <= 6)) AND price <= 300", 8),
                  ("Lett rødvin til lutefisk med bacon og ertestuing under 300 kr", "category='rødvin' AND " + _PINOTGAMAY + " AND fylde <= 7 AND garvestoffer <= 6 AND price <= 300", 6)],
       faq=[("Hvilken vin passer til lutefisk?", "En tørr, frisk hvitvin med lite eik: riesling (tørr eller med et snev av sødme) eller chablis. Høyest vurdering akkurat nå har {topp:Riesling til lutefisk under 300 kr} (riesling) og {topp:Chablis og annen frisk hvitvin til lutefisk under 300 kr} (annen frisk hvit)."),
            ("Passer rødvin til lutefisk?", "Bare en lett en, og helst når det er mye bacon og ertestuing på tallerkenen. Pinot noir og gamay med lite tannin er mest aktuelle. Kraftig rødvin passer dårlig til fisk. Høyest vurdering i listen har {topp:Lett rødvin til lutefisk med bacon og ertestuing under 300 kr}."),
            ("Hva drikker man tradisjonelt til lutefisk?", "Tradisjonelt øl og akevitt, og mange foretrekker vann. Vin er ikke den vanlige drikken til lutefisk, men en frisk hvitvin fungerer godt for dem som vil ha vin til maten."),
            ("Hva bygger listene på?", "Vinmonopolet har ingen matkode for lutefisk. Riesling-listen viser riesling med friskhet 8 eller høyere og sødme 3 eller lavere. Den andre viser viner med «Chablis» i navnet, og ellers hvitviner på chardonnay, grüner veltliner, albariño, pinot blanc eller muscadet med friskhet 8 eller høyere og fylde 6 eller lavere. Rødvinene er pinot noir og gamay med fylde 7 eller lavere og garvestoffer 6 eller lavere. Alle er i basisutvalget, i 75 cl og med minst 300 vurderinger. Stilvalget er en veiledning, ikke polets anbefaling."),
            BUTIKK_FAQ_NO]),
  dict(slug="vin-til-vegetar", kort="Vin til vegetarmat",
       tittel="Vin til vegetarmat – best vurderte på Vinmonopolet",
       beskr="Hvitvin, rosé og lett rødvin til vegetarmat, grønnsaker og sopp: vinene Vinmonopolet oppgir passer til grønnsaker, rangert etter vurderinger.",
       h1="Vin til vegetarmat",
       ingress="Vegetarmat er mer variert enn et felles svar: en frisk salat eller risotto med asparges vil ha lett hvitvin, mens en soppgryte, linsegrateng eller rotgrønnsaker tåler en lett til middels rødvin med god syre. Det viktige er å unngå mye tannin og eik, som gjør grønnsaker bitre og flate. Vinmonopolet har en matkode for «grønnsaker» (R i katalogen), og hvitvin- og rosé-listene bygger på den. Det er få røde viner med denne koden, så rødvinene er valgt på druer og stil: lette til middels fyldige viner med frisk syre. Alt er rangert etter vurderinger fra tusenvis av vinelskere. " + BASIS_NO,
       seksjoner=[("Hvitvin til vegetarmat under 250 kr", "category='hvitvin' AND pairings LIKE '%R%' AND price <= 250", 10),
                  ("Lett rødvin til sopp og rotgrønnsaker under 250 kr", "category='rødvin' AND " + _druer("Pinot Noir", "Gamay", "Nebbiolo", "Sangiovese", "Barbera", "Grenache") + " AND fylde <= 7 AND garvestoffer <= 6 AND price <= 250", 8),
                  ("Rosé til vegetarmat og grønnsaker under 300 kr", "category='rosévin' AND pairings LIKE '%R%' AND price <= 300", 8)],
       faq=[("Hvilken vin passer til vegetarmat?", "Det avhenger av retten. Friske grønnsaker, salat og asparges går best med tørr, frisk hvitvin, soppgryter og rotgrønnsaker med lett rødvin, og mange grønne retter går fint med rosé. Høyest vurdering akkurat nå har {topp:Hvitvin til vegetarmat under 250 kr} (hvit), {topp:Lett rødvin til sopp og rotgrønnsaker under 250 kr} (rød) og {topp:Rosé til vegetarmat og grønnsaker under 300 kr} (rosé)."),
            ("Hvilken vin passer til soppgryte og risotto?", "Sopp har jordaktig smak som gjør seg med pinot noir eller en lett italiensk rødvin som barbera. Til kremet risotto med grønnsaker passer en frisk, tørr hvitvin."),
            ("Hva passer til vegetarretter med tomat?", "Tomat har mye syre, og da trenger vinen minst like mye. En frisk rødvin med lite tannin, for eksempel barbera eller sangiovese, eller en tørr, frisk hvitvin fungerer godt til tomatgryter, grønnsakslasagne og pizza med grønnsaker."),
            ("Hva bygger listene på?", "Hvitvinene og rosévinene er merket «grønnsaker» hos Vinmonopolet. Fordi få røde viner har den merkingen, er rødvinene valgt på druer (pinot noir, gamay, nebbiolo, sangiovese, barbera og grenache) med fylde 7 eller lavere og garvestoffer 6 eller lavere. Alle er i basisutvalget, i 75 cl og med minst 300 vurderinger, sortert etter vurdering."),
            BUTIKK_FAQ_NO]),
]

# --- Utvidelse 18.12.2026: flere svenska guider ---
BUTIKK_FAQ_SV = ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och ser vilka av vinerna som finns i lager där, rankade efter betyg.")
FAST_SV = "Listorna gäller Systembolagets fasta sortiment, som finns i många butiker och kan beställas till din butik."
UTAN_KOD = "Systembolaget anger ingen matkod för {rätt}. Listorna här bygger därför inte på Systembolagets matsymboler, utan på druvor och stil som ofta rekommenderas till {rätt}: {regel}, rankade efter betyg från tusentals vindrickare. "

GUIDER_SV += [
  dict(slug="vin-till-kraftskiva", kort="Vin till kräftskiva",
       tittel="Vin till kräftskiva – bäst betyg på Systembolaget",
       beskr="Torrt, friskt vitt vin, riesling och bubbel till kräftskivan: vinerna Systembolaget anger passar till skaldjur, rankade efter betyg från vindrickare.",
       h1="Vin till kräftskiva",
       ingress="Kräftor är söta, salta och smakar dill. Då behövs ett torrt vin med frisk syra och lite eller ingen fat, som lyfter skaldjuret utan att ta över. På en kräftskiva dricks det ofta snaps och öl, men den här sidan handlar om vin. Det finns tre vägar: ett torrt, friskt vitt vin, en riesling, torr eller med en aning sötma, som möter dill och salt lag, eller bubbel, som också klarar västerbottenpajen och ostbrickan. Listorna bygger på vinerna Systembolaget anger passar till skaldjur (symbol B i katalogen), rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Torrt vitt vin till kräftor under 200 kr", "category='hvitvin' AND pairings LIKE '%B%' AND friskhet >= 8 AND sodme <= 2 AND price <= 200", 10),
                  ("Riesling till kräftor under 250 kr", "category='hvitvin' AND pairings LIKE '%B%' AND " + _druer("Riesling") + " AND price <= 250", 8),
                  ("Bubbel till kräftskivan under 300 kr", "category='musserende_vin' AND pairings LIKE '%B%' AND price <= 300", 8)],
       faq=[("Vilket vin passer till kräftor?", "Ett torrt, friskt vitt vin med lite fat, till exempel sauvignon blanc, albariño eller en torr riesling, eller bubbel. Högst betyg just nu: {topp:Torrt vitt vin till kräftor under 200 kr} (torrt vitt), {topp:Riesling till kräftor under 250 kr} (riesling) och {topp:Bubbel till kräftskivan under 300 kr} (bubbel)."),
            ("Passar bubbel till kräftskiva?", "Ja. Syran och bubblorna rensar gommen mellan kräftorna, och bubbel klarar också västerbottenpaj och ost. Välj en torr (brut) stil."),
            ("Vad dricks traditionellt på kräftskiva?", "Snaps och öl är det vanliga. Vill du ha vin är ett friskt, torrt vitt vin det tryggaste valet."),
            ("Vad bygger listorna på?", "Systembolaget anger vilka maträtter varje vin passar till. Listorna visar vitt vin, riesling och mousserande vin märkta med skaldjur, i fasta sortimentet, i 75 cl och med minst 300 betyg. Det torra vita vinet har friskhet 8 eller högre och sötma 2 eller lägre i Systembolagets smakbeskrivning."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-midsommar", kort="Vin till midsommar",
       tittel="Vin till midsommar – bäst betyg på Systembolaget",
       beskr="Vitt vin till sill och färskpotatis, rosé och bubbel till midsommarbordet, rankat efter betyg från tusentals vindrickare. Systembolagets fasta sortiment.",
       h1="Vin till midsommar",
       ingress="Midsommarbordet är sill i flera smaker, färskpotatis med gräddfil och gräslök, ofta lax, och jordgubbar till efterrätt. Det är sötsyrligt, kryddat och lätt, och vinet ska vara det också: friskt, torrt och med lite alkohol. Vitt vin med syra möter sillens ättika, rosé är lätt och passar till lax och sallader, och bubbel fungerar både till förrätten och, med lite sötma, till jordgubbarna. " + UTAN_KOD.format(rätt="midsommarbordet", regel="friskt vitt, rosé och bubbel") + FAST_SV,
       seksjoner=[("Vitt vin till sill och färskpotatis under 150 kr", "category='hvitvin' AND friskhet >= 8 AND fylde <= 6 AND sodme <= 3 AND price <= 150", 10),
                  ("Rosé till midsommarbordet under 150 kr", "category='rosévin' AND price <= 150", 8),
                  ("Bubbel med lite sötma till jordgubbarna under 200 kr", "category='musserende_vin' AND sodme >= 3 AND price <= 200", 8)],
       faq=[("Vilket vin passar till sill och färskpotatis?", "Ett friskt, torrt vitt vin med lite alkohol och utan fat, till exempel riesling, sauvignon blanc eller grüner veltliner. Högst betyg just nu: {topp:Vitt vin till sill och färskpotatis under 150 kr}."),
            ("Vilket vin passar till jordgubbar?", "Ett bubbel med lite sötma, så att vinet är minst lika sött som bären. Högst betyg i listan har {topp:Bubbel med lite sötma till jordgubbarna under 200 kr}."),
            ("Vad dricks traditionellt till midsommarsill?", "Snaps och öl hör till traditionen. Vill du ha vin är ett friskt vitt vin eller en torr rosé det som passar bäst."),
            ("Vad bygger listorna på?", "Systembolaget har ingen matsymbol för midsommar. Det vita vinet har friskhet 8 eller högre och fyllighet 6 eller lägre, bubblet har sötma 3 eller högre och rosén är alla roséviner under 150 kr, enligt Systembolagets smakbeskrivning. Alla är i fasta sortimentet, i 75 cl och med minst 300 betyg, rankade efter betyg."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-pasta", kort="Vin till pasta",
       tittel="Vin till pasta – bäst betyg på Systembolaget",
       beskr="Italienskt rött till tomat- och köttfärssås, friskt vitt till fisk och örter, runt vitt till gräddsås: pastavin rankade efter betyg från vindrickare.",
       h1="Vin till pasta",
       ingress="Pastan själv smakar lite; det är såsen som styr vinet. Tomat- och köttfärssås har mycket syra och vill ha ett rött vin med minst lika frisk syra. Pasta med fisk, skaldjur, citron eller örter passar bäst med ett torrt, friskt vitt vin, medan gräddsås och pesto klarar ett rundare vitt vin. Listorna bygger på vinerna Systembolaget anger passar till pasta (symbol T i katalogen) för rött vin, och på druvor och stil för de vita, eftersom få vita viner har symbolen. Rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Rött vin till pasta under 200 kr", "category='rødvin' AND pairings LIKE '%T%' AND price <= 200", 10),
                  ("Friskt vitt vin till pasta med fisk, skaldjur och örter under 200 kr", "category='hvitvin' AND " + _druer("Pinot Grigio", "Pinot Gris", "Vermentino", "Verdicchio", "Sauvignon Blanc", "Gavi", "Garganega", "Fiano") + " AND friskhet >= 7 AND fylde <= 6 AND price <= 200", 8),
                  ("Runt vitt vin till pasta med grädde och pesto under 200 kr", "category='hvitvin' AND " + _druer("Chardonnay", "Viognier", "Pinot Blanc", "Pinot Bianco") + " AND fylde >= 6 AND price <= 200", 8)],
       faq=[("Vilket vin passar till pasta?", "Titta på såsen. Tomat och kött: rött vin med frisk syra, till exempel sangiovese eller barbera. Fisk, skaldjur och örter: torrt, friskt vitt. Grädde och pesto: ett rundare vitt vin. Högst betyg just nu: {topp:Rött vin till pasta under 200 kr} (rött), {topp:Friskt vitt vin till pasta med fisk, skaldjur och örter under 200 kr} (friskt vitt) och {topp:Runt vitt vin till pasta med grädde och pesto under 200 kr} (runt vitt)."),
            ("Vilket vin passar till carbonara?", "Carbonara är fet och salt. Ett friskt vitt vin med lite kropp skär genom fettet, och ett lätt, friskt rött vin med lite tanniner fungerar också. Undvik tunga, fatlagrade viner."),
            ("Vad bygger listorna på?", "Det röda vinet är märkt med pasta (symbol T) hos Systembolaget. De friska vita vinerna är på druvor som pinot grigio, vermentino, verdicchio och sauvignon blanc med friskhet 7 eller högre och fyllighet 6 eller lägre, de runda är chardonnay, viognier eller pinot blanc med fyllighet 6 eller högre. Alla är i fasta sortimentet, i 75 cl och med minst 300 betyg."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-ost", kort="Vin till ost",
       tittel="Vin till ost – bäst betyg på Systembolaget",
       beskr="Rött, vitt och portvin till ostbrickan: vinerna Systembolaget anger passar till ost, rankade efter betyg från tusentals vindrickare. Fasta sortimentet.",
       h1="Vin till ost",
       ingress="Ost är salt och fet, och det är syra och frukt som rensar gommen. Hård och lagrad ost, som västerbottensost och prästost, tål rött vin med struktur, medan färsk, mjuk och getost oftast passar bättre med ett friskt vitt vin. Blåmögelost är salt och kraftig och vinner på något sött, till exempel portvin. Systembolaget har en egen matsymbol för ost (L i katalogen), och listorna bygger på den, rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Rött vin till ost under 250 kr", "category='rødvin' AND pairings LIKE '%L%' AND price <= 250", 8),
                  ("Vitt vin till ost under 250 kr", "category='hvitvin' AND pairings LIKE '%L%' AND price <= 250", 7),
                  ("Portvin och annat starkvin till ost under 400 kr", "category='sterkvin' AND pairings LIKE '%L%' AND price <= 400", 6)],
       faq=[("Vilket vin passar till ost?", "Det beror på osten. Hård, lagrad ost passar rött vin med mogen frukt och måttliga tanniner, färsk och mjuk ost ett friskt vitt vin, och blåmögelost något sött. Högst betyg bland vinerna Systembolaget anger till ost har {topp:Rött vin till ost under 250 kr} (rött) och {topp:Vitt vin till ost under 250 kr} (vitt)."),
            ("Vad passar till blåmögelost?", "Blåmögelost är salt och kraftig, och ett sött vin ger en kontrast som många gillar. Portvin är den klassiska kombinationen. Högst betyg bland starkvinerna till ost har {topp:Portvin och annat starkvin till ost under 400 kr}."),
            ("Vad bygger listorna på?", "Systembolaget anger vilka maträtter varje vin passar till. Listorna visar rött vin, vitt vin och starkvin märkta med ost (symbol L), i fasta sortimentet, i 75 cl och med minst 300 betyg, rankade efter betyg."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-grillat", kort="Vin till grillat",
       tittel="Vin till grillat – bäst betyg på Systembolaget",
       beskr="Kraftigt rött till grillad entrecôte och lamm, lättare rött och vitt vin till kyckling, fisk och grönsaker. Rankat efter betyg från vindrickare.",
       h1="Vin till grillat",
       ingress="Grillat är rök, hetta och stekyta. Kött med mycket smak, som entrecôte, lamm och revbensspjäll, tål ett fylligt rött vin med mogen frukt. Lättare rött passar till korv, kyckling och grillade grönsaker, och friskt vitt vin till grillad fisk och kyckling. Systembolaget har en egen matsymbol för grillat (U i katalogen), och listorna bygger på den, delade efter hur kraftig maten är. Rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Fylligt rött vin till grillat kött under 250 kr", "category='rødvin' AND pairings LIKE '%U%' AND fylde >= 8 AND price <= 250", 10),
                  ("Lättare rött vin till grillat under 250 kr", "category='rødvin' AND pairings LIKE '%U%' AND fylde BETWEEN 5 AND 7 AND price <= 250", 8),
                  ("Vitt vin till grillat under 250 kr", "category='hvitvin' AND pairings LIKE '%U%' AND price <= 250", 8)],
       faq=[("Vilket vin passar till grillat?", "Det beror på vad som ligger på grillen. Till entrecôte, lamm och revbensspjäll passar ett fylligt rött vin, till korv, kyckling och grönsaker ett lättare rött, till fisk och kyckling ett friskt vitt. Högst betyg just nu: {topp:Fylligt rött vin till grillat kött under 250 kr}, {topp:Lättare rött vin till grillat under 250 kr} och {topp:Vitt vin till grillat under 250 kr}."),
            ("Vilket vin passar till grillade korvar och revbensspjäll?", "Fett, rök och ofta söt marinad tål ett fruktigt rött vin med mjuka tanniner. Pröva lättare röda viner från listan ovan."),
            ("Vad bygger listorna på?", "Systembolaget anger vilka maträtter varje vin passar till. Listorna visar viner märkta med grillat (symbol U), i fasta sortimentet, i 75 cl och med minst 300 betyg. De fylliga röda har fyllighet 8 eller högre och de lättare 5 till 7 i Systembolagets smakbeskrivning."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-kyckling", kort="Vin till kyckling och kalkon",
       tittel="Vin till kyckling och kalkon – bäst betyg på Systembolaget",
       beskr="Vitt och lätt rött vin till kyckling och kalkon, rankat efter betyg från vindrickare. Vinerna Systembolaget anger till fågel.",
       h1="Vin till kyckling och kalkon",
       ingress="Kyckling har mild smak, så det är tillagningen och såsen som styr: ugnsstekt kyckling med citron och örter vill ha friskt vitt, kyckling med grädde eller svamp ett rundare vin, och grillad kyckling klarar ett lätt rött. Systembolaget har en matsymbol för fågel (D i katalogen, som också omfattar kalkon, anka och gås), och listorna bygger på den, rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Friskt vitt vin till kyckling under 200 kr", "category='hvitvin' AND pairings LIKE '%D%' AND fylde <= 5 AND friskhet >= 7 AND price <= 200", 10),
                  ("Runt vitt vin till kyckling med grädde och svamp under 250 kr", "category='hvitvin' AND pairings LIKE '%D%' AND " + _druer("Chardonnay", "Viognier") + " AND price <= 250", 8),
                  ("Lätt rött vin till kyckling under 200 kr", "category='rødvin' AND pairings LIKE '%D%' AND fylde <= 6 AND price <= 200", 8)],
       faq=[("Vilket vin passar till kyckling?", "Ett friskt vitt vin eller ett lätt rött. Högst betyg bland vinerna Systembolaget anger till fågel har {topp:Friskt vitt vin till kyckling under 200 kr} (friskt vitt), {topp:Runt vitt vin till kyckling med grädde och svamp under 250 kr} (runt vitt) och {topp:Lätt rött vin till kyckling under 200 kr} (rött)."),
            ("Passar rött vin till kyckling?", "Ja, om det är lätt och har mjuka tanniner, till exempel pinot noir. Tunga röda viner tar över den milda smaken."),
            ("Vilket vin passar till kalkon?", "Kalkon serveras ofta med gräddsås, brysselkål och lingon eller gelé, och det är såsen och tillbehören som styr vinet. Ett fylligt vitt vin som chardonnay klarar gräddsåsen. Föredrar du rött, välj ett lätt och fruktigt rött med mjuka tanniner, som pinot noir eller gamay från Beaujolais, som går bra ihop med det söta och syrliga i tillbehören. Kraftiga, tanninrika röda viner kan ta över det ljusa köttet. Till nyårskalkonen passar också en torr champagne: [[nyar|Bästa bubbel till nyår]]."),
            ("Vad bygger listorna på?", "Systembolaget anger vilka maträtter varje vin passar till. Symbolen för fågel omfattar kyckling, kalkon, anka och gås. Listorna visar viner med den symbolen, i fasta sortimentet, i 75 cl och med minst 300 betyg. De friska vita har fyllighet 5 eller lägre och friskhet 7 eller högre, de runda är chardonnay eller viognier, och de röda har fyllighet 6 eller lägre."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-skaldjur", kort="Vin till fisk och skaldjur",
       tittel="Vin till skaldjur och fisk – bäst betyg på Systembolaget",
       beskr="Vitt vin och bubbel till räkor, krabba, musslor och gratinerad fisk, rankade efter betyg från tusentals vindrickare. Systembolagets fasta sortiment.",
       h1="Vin till skaldjur och fisk",
       ingress="Skaldjur som räkor, krabba och musslor är söta och delikata och vill ha frisk syra, mineralitet och lite fat. Bubbel gör samma jobb med bubblor på köpet. Fisk i gräddig sås eller gratäng, kräftor med aioli och hummer tål däremot ett fylligare vitt vin. Systembolaget har en matsymbol för skaldjur (B i katalogen) och en för fisk (C), och listorna bygger på dem. För vin till lax, se vin till lax. Rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Friskt vitt vin till räkor, krabba och musslor under 250 kr", "category='hvitvin' AND pairings LIKE '%B%' AND friskhet >= 8 AND price <= 250", 10),
                  ("Bubbel till skaldjur under 300 kr", "category='musserende_vin' AND pairings LIKE '%B%' AND price <= 300", 8),
                  ("Fylligt vitt vin till fisk och skaldjur i gräddig sås under 300 kr", "category='hvitvin' AND (pairings LIKE '%B%' OR pairings LIKE '%C%') AND fylde >= 7 AND price <= 300", 8)],
       faq=[("Vilket vin passar till räkor?", "Ett torrt, friskt vitt vin som sauvignon blanc, albariño eller muscadet, eller bubbel. Högst betyg bland vinerna Systembolaget anger till skaldjur har {topp:Friskt vitt vin till räkor, krabba och musslor under 250 kr} (vitt) och {topp:Bubbel till skaldjur under 300 kr} (bubbel)."),
            ("Vilket vin passar till gratinerad fisk eller skaldjur med grädde?", "Gräddsås och gratäng vill ha ett vin med lite mer kropp, till exempel en välgjord chardonnay. Högst betyg i listan har {topp:Fylligt vitt vin till fisk och skaldjur i gräddig sås under 300 kr}."),
            ("Vad bygger listorna på?", "Systembolaget anger vilka maträtter varje vin passar till. De två första listorna visar viner märkta med skaldjur (symbol B), den sista viner märkta med skaldjur eller fisk (symbol C) med fyllighet 7 eller högre. Alla är i fasta sortimentet, i 75 cl och med minst 300 betyg."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-tacos", kort="Vin till tacos",
       tittel="Vin till tacos – bäst betyg på Systembolaget",
       beskr="Fruktigt rött med mjuka tanniner, rosé och riesling med lite sötma till tacos, rankat efter betyg från vindrickare. Valt på druvor och stil.",
       h1="Vin till tacos",
       ingress="Tacos är kryddigt, saftigt och ofta lite hett, med salsa, ost och gräddfil. Då fungerar ett fruktigt vin med mjuka tanniner bäst, för tanniner och hetta förstärker varandra. Rosé är frisk och tål kryddorna, och en riesling med lite sötma dämpar hettan. " + UTAN_KOD.format(rätt="tacos", regel="fruktiga röda viner med mellanfyllighet och mjuka tanniner, rosé och riesling med lite restsötma") + FAST_SV,
       seksjoner=[("Rött vin till tacos under 150 kr", "category='rødvin' AND fylde BETWEEN 5 AND 9 AND garvestoffer BETWEEN 1 AND 6 AND price <= 150", 10),
                  ("Rosé till tacos under 150 kr", "category='rosévin' AND price <= 150", 8),
                  ("Riesling med lite sötma till tacos under 200 kr", "category='hvitvin' AND grapes LIKE '%Riesling%' AND sodme >= 3 AND price <= 200", 8)],
       faq=[("Vilket vin passar till tacos?", "Tacos har kryddor, fett och ofta lite hetta. Då passar fruktigt rött med få tanniner, rosé eller en riesling med lite sötma. Högst betyg i listorna har {topp:Rött vin till tacos under 150 kr} (rött), {topp:Rosé till tacos under 150 kr} (rosé) och {topp:Riesling med lite sötma till tacos under 200 kr} (vitt)."),
            ("Passar öl bättre än vin till tacos?", "Många väljer öl eller läsk till tacos, och det är ett fullt rimligt val. Vill du ha vin hjälper ett vin med lite sötma och låg alkohol mot hettan."),
            ("Vad bygger listorna på?", "Systembolaget har ingen matsymbol för tacos. De röda har fyllighet 5 till 9 och tanniner 6 eller lägre, rosén är alla roséviner under 150 kr och de vita är riesling med sötma 3 eller högre, enligt Systembolagets smakbeskrivning. Alla är i fasta sortimentet, i 75 cl och med minst 300 betyg. Stilvalet är en vägledning, inte Systembolagets rekommendation."),
            BUTIKK_FAQ_SV]),
  dict(slug="vin-till-lamm", kort="Vin till lamm och påsklamm",
       tittel="Vin till lamm och påsklamm – bäst betyg på Systembolaget",
       beskr="Rött vin till lammstek, lammracks och påsklamm: vinerna Systembolaget anger passar till lamm, rankade efter betyg från tusentals vindrickare.",
       h1="Vin till lamm och påsklamm",
       ingress="Lamm har en tydlig, lite vild smak och passar till rött vin med mogen frukt och måttlig struktur. Påsklammet kommer ofta med vitlök, rosmarin och vårgrönsaker och är lättare än en kraftig vinterstek, så där räcker ett friskare, mellanfylligt vin långt. Systembolaget har en matsymbol för lamm (F i katalogen), och listorna bygger på den, rankade efter betyg från tusentals vindrickare. " + FAST_SV,
       seksjoner=[("Rött vin till lamm under 200 kr", "category='rødvin' AND pairings LIKE '%F%' AND price <= 200", 10),
                  ("Rött vin till lamm, 200 till 400 kr", "category='rødvin' AND pairings LIKE '%F%' AND price > 200 AND price <= 400", 10),
                  ("Friskare rött vin till påsklamm och lammracks under 300 kr", "category='rødvin' AND pairings LIKE '%F%' AND fylde <= 7 AND friskhet >= 7 AND price <= 300", 8)],
       faq=[("Vilket vin passar till lamm?", "Rött vin med mogen frukt och måttliga tanniner, till exempel från Rhône, Rioja eller Toscana. Högst betyg bland vinerna Systembolaget anger till lamm har {topp:Rött vin till lamm under 200 kr} under 200 kr och {topp:Rött vin till lamm, 200 till 400 kr} mellan 200 och 400 kr."),
            ("Vilket vin passar till påsklamm?", "Påsklamm är ofta lättare och serveras med örter och grönsaker, så ett friskare, mellanfylligt rött vin passar. Högst betyg i den listan har {topp:Friskare rött vin till påsklamm och lammracks under 300 kr}."),
            ("Vad bygger listorna på?", "Systembolaget anger vilka maträtter varje vin passar till. Listorna visar röda viner märkta med lamm (symbol F), i fasta sortimentet, i 75 cl och med minst 300 betyg. Den sista listan har dessutom fyllighet 7 eller lägre och friskhet 7 eller högre i Systembolagets smakbeskrivning."),
            BUTIKK_FAQ_SV]),
]

# Alkoholfri vin (18.12.2026): egen terskel (50 vurderinger), alle flaskestørrelser, samme vin slått sammen, størrelsen vises.
KRAV_ALK_NO = "Sist oppdatert {dato}. Minst {min} vurderinger per vin. Flaskestørrelsen står ved hver vin."
KRAV_ALK_SV = "Priser och betyg uppdaterade {dato}. Minst {min} betyg per vin. Flaskstorleken står vid varje vin."
_BOBLER_SV = ("(name LIKE '%sparkling%' OR name LIKE '%spumante%' OR name LIKE '%mousserande%' OR name LIKE '%brut%' OR name LIKE '%frizzante%'"
              " OR name LIKE '%nozeco%' OR name LIKE '%blanc de blancs%' OR name LIKE 'Mionetto%' OR name LIKE '%Legero%')")

GUIDER_NO += [
  dict(slug="alkoholfri-vin", kort="Alkoholfri vin", alkoholfri=True, minst=50, krav=KRAV_ALK_NO,
       tittel="Beste alkoholfrie vin på Vinmonopolet – best vurdert",
       beskr="Alkoholfrie bobler, hvitvin og rødvin i Vinmonopolets basisutvalg, rangert etter vurderinger fra vinelskere. Til tørr januar og nyttårsaften.",
       h1="Beste alkoholfrie vin på Vinmonopolet",
       ingress="Alkoholfri vin er vanlig vin der alkoholen er fjernet etter gjæringen, slik at den har høyst 0,5 volumprosent. Den passer til tørr januar, nyttårsaften eller andre anledninger der du vil ha noe vinaktig i glasset uten alkohol. Her er de alkoholfrie vinene i Vinmonopolets basisutvalg, delt i bobler, hvitvin og rød- og rosévin. Alkoholfrie viner har langt færre vurderinger enn vanlig vin, så denne guiden krever minst 50 vurderinger per vin, mot 300 i de andre guidene. Vurderingene er også lavere enn for vanlig vin, i snitt rundt 3,1 her mot rundt 4 for vanlig vin, så sammenlign vinene her med hverandre og ikke med vanlig vin. Samme vin i flere størrelser står bare én gang, helst i 75 cl. Flaskestørrelsen står ved hver vin, siden noen er småflasker. " + BASIS_NO,
       seksjoner=[("Alkoholfrie bobler", "category='alkoholfritt' AND sub_category='Alkoholfri musserende vin'", 10),
                  ("Alkoholfri hvitvin", "category='alkoholfritt' AND sub_category='Alkoholfri hvitvin'", 10),
                  ("Alkoholfri rød- og rosévin", "category='alkoholfritt' AND sub_category IN ('Alkoholfri rødvin','Alkoholfri rosévin')", 10)],
       lenker={"Alkoholfrie bobler": "alkoholfrie-bobler"},
       faq=[("Hva er alkoholfri vin, og hvordan lages den?", "Alkoholfri vin lages først som vanlig vin, med gjæring av druer. Etterpå fjernes alkoholen, ofte ved destillasjon under lavt trykk, som gjør at vinen ikke trenger høy temperatur og mer av duften bevares. Det som er igjen har høyst 0,5 volumprosent alkohol, og noen viner har en liten rest, for eksempel 0,1 til 0,5 prosent. Noen produsenter blander i stedet avalkoholisert vin med druemost. Sjekk etiketten for nøyaktig innhold."),
            ("Hvilken alkoholfri vin har høyest vurdering?", "Blant de alkoholfrie boblene har {topp:Alkoholfrie bobler} høyest vurdering akkurat nå, blant hvitvinene {topp:Alkoholfri hvitvin} og blant rød- og rosévinene {topp:Alkoholfri rød- og rosévin}. Husk at tallene er lavere enn for vanlig vin, se under."),
            ("Hvilke alkoholfrie bobler passer til nyttårsaften?", "Alkoholfrie bobler har høyest vurdering av de alkoholfrie vinene her. Høyest vurdering har {topp:Alkoholfrie bobler}. Server dem godt kjølt, gjerne i samme glass som vanlig musserende vin. Se alle boblene til nyttårsaften, også med alkohol, i [[bobler-til-nyttarsaften|Bobler til nyttårsaften]]. Mange velger alkoholfritt i tørr januar også, og listen gjelder like godt da."),
            ("Hvorfor er vurderingene lavere enn for vanlig vin?", "Når alkoholen fjernes, mister vinen ofte noe av kroppen, lengden og dybden, og mange sammenligner med vanlig vin når de vurderer. Det gjelder særlig rødvin, der alkohol og tanniner bærer mye av stilen. Derfor ligger de alkoholfrie vinene her i snitt rundt 3,1, mens vanlig vin ligger rundt 4. Sammenlign vinene i listen med hverandre, ikke med vanlig vin. Antallet vurderinger er også lavere, så vi tar med viner fra 50 vurderinger i stedet for 300."),
            ("Hva passer til alkoholfri vin, og hvor kald skal den være?", "Server bobler og hvitvin godt kjølt, rundt 6 til 8 grader for bobler og 8 til 10 for hvitvin. Alkoholfri rødvin smaker ofte best lett nedkjølt, rundt 14 til 16 grader. Bobler passer som aperitiff og til fisk og skalldyr. Hvitvin som riesling og muscat passer til lette retter, fisk, kylling og krydret mat, der litt sødme balanserer krydderet. Alkoholfri rødvin har mindre kropp og tanniner enn vanlig rødvin og passer best til lettere retter som pasta, pizza og kylling."),
            ("Hvordan vet jeg om butikken min har vinen?", "I appen VinGPT velger du din egen Vinmonopol-butikk og slår på Alkoholfritt i Avansert søk. Da ser du hvilke alkoholfrie viner som står på hylla der, rangert etter vurdering, også de som ikke er med i denne listen.")]),
]
GUIDER_SV += [
  dict(slug="alkoholfritt-vin", kort="Alkoholfritt vin", alkoholfri=True, minst=50, krav=KRAV_ALK_SV,
       tittel="Bästa alkoholfria vin på Systembolaget – rankat efter betyg",
       beskr="Alkoholfria bubbel, vitt, rosé och rött på Systembolaget, rankade efter betyg från vindrickare. Till torr januari, nyår och till vardags.",
       h1="Bästa alkoholfria vin på Systembolaget",
       ingress="Alkoholfritt vin är vanligt vin där alkoholen har tagits bort efter jäsningen, så att det innehåller högst 0,5 volymprocent. Det passar till torr januari, nyårsafton eller när du vill ha något vinlikt i glaset utan alkohol. Här är de alkoholfria vinerna i Systembolagets fasta sortiment, delade i bubbel och vitt, och en kortare lista med rosé och rött från hela sortimentet. Alkoholfria viner har betydligt färre betyg än vanligt vin, så den här guiden kräver minst 50 betyg per vin, mot 300 i övriga guider. Betygen är också lägre än för vanligt vin, i snitt runt 3,4 här mot runt 4 för vanligt vin, så jämför vinerna med varandra och inte med vanligt vin. Samma vin i flera storlekar visas bara en gång, helst i 75 cl. Flaskstorleken står vid varje vin, eftersom flera är småflaskor på 20 till 37,5 cl. " + FAST_SV,
       seksjoner=[("Alkoholfria bubbel", "category='alkoholfritt' AND " + _BOBLER_SV, 10),
                  ("Alkoholfritt vitt", "category='alkoholfritt' AND sub_category='Vitt' AND NOT " + _BOBLER_SV, 10),
                  # 25.12.2026: Google leste siden uten å indeksere den (9 viner på to lister). Rosé og rött har for få betyg i fasta
                  # sortimentet, så denne lista tar hele sortimentet og 25 betyg — sagt rett ut i notatet.
                  ("Alkoholfritt rosé och rött", "category='alkoholfritt' AND sub_category IN ('Rosé','Rött') AND NOT " + _BOBLER_SV, 6,
                   dict(utvalg="alle", min=25, notat="Här ingår hela sortimentet, även tillfälligt sortiment och beställningssortiment, och viner med minst 25 betyg. Få alkoholfria rosé- och rödviner har fler betyg än så."))],
       lenker={"Alkoholfria bubbel": "alkoholfritt-bubbel"},
       faq=[("Vad är alkoholfritt vin och hur görs det?", "Alkoholfritt vin görs först som vanligt vin, med jäsning av druvor. Därefter tas alkoholen bort, ofta genom destillation under lågt tryck, så att vinet inte behöver höga temperaturer och mer av doften bevaras. Det som är kvar innehåller högst 0,5 volymprocent alkohol, och vissa viner har en liten rest, till exempel 0,1 till 0,5 procent. Vissa producenter blandar i stället alkoholfritt vin med druvmust. Kontrollera etiketten för exakt innehåll."),
            ("Vilket alkoholfritt vin har högst betyg?", "Bland de alkoholfria bubblen har {topp:Alkoholfria bubbel} högst betyg just nu, och bland de vita vinerna {topp:Alkoholfritt vitt}. Nozeco Peach Bellini är smaksatt med persika och söt. Bland rosé och rött har {topp:Alkoholfritt rosé och rött} högst betyg. Inget alkoholfritt rött eller rosé i fasta sortimentet har minst 50 betyg, så den listan hämtar från hela sortimentet och tar med viner från 25 betyg. I appen slår du på Alkoholfritt i avancerad sökning och ser allt alkoholfritt i din butik."),
            ("Vilket alkoholfritt bubbel passar till nyår?", "Alkoholfria bubbel har högst betyg av de alkoholfria vinerna här. Högst betyg har {topp:Alkoholfria bubbel}. Servera dem väl kylda, gärna i samma glas som vanligt mousserande vin. Alla bubbel till nyår, även med alkohol, finns i [[nyar|Bästa bubbel till nyår på Systembolaget]]. Många väljer alkoholfritt i torr januari också, och listan gäller lika bra då."),
            ("Varför är betygen lägre än för vanligt vin?", "När alkoholen tas bort tappar vinet ofta en del av kroppen, längden och djupet, och många jämför med vanligt vin när de betygsätter. Därför ligger de alkoholfria vinerna här i snitt runt 3,4, medan vanligt vin ligger runt 4. Jämför vinerna i listan med varandra, inte med vanligt vin. Antalet betyg är också lägre, så vi tar med viner från 50 betyg i stället för 300."),
            ("Vad passar till alkoholfritt vin och hur kallt ska det vara?", "Servera bubbel och vitt vin väl kylt, runt 6 till 8 grader för bubbel och 8 till 10 för vitt. Bubbel passar som aperitif och till fisk och skaldjur. Vitt vin som riesling och muscat passar till lätta rätter, fisk, kyckling och kryddig mat, där lite sötma balanserar kryddorna."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och slår på Alkoholfritt i avancerad sökning. Då ser du vilka alkoholfria viner som finns i lager där, rankade efter betyg, även de som inte är med i den här listan.")]),
]

# Alkoholfrie bobler som egen side (29.12.2026, Jens: «alcohol free is trending»). Katalogen har 12 alkoholfrie musserende i
# basisutvalget og bare 6 med 25 vurderinger eller mer, så terskelen er 25 og det sies rett ut.
GUIDER_NO += [
  dict(slug="alkoholfrie-bobler", kort="Alkoholfrie bobler", alkoholfri=True, minst=25, krav=KRAV_ALK_NO,
       tittel="Beste alkoholfrie bobler på Vinmonopolet – best vurdert",
       beskr="Alkoholfri musserende vin på Vinmonopolet, rangert etter vurderinger fra vinelskere. Til nyttårsaften, hvit januar og alle som vil skåle uten alkohol.",
       h1="Beste alkoholfrie bobler på Vinmonopolet",
       ingress="Alkoholfrie bobler er musserende vin der alkoholen er fjernet, slik at den har høyst 0,5 volumprosent. De serveres som vanlig musserende vin: kalde, i høye glass, til skålen ved midnatt eller som aperitiff. Her er de alkoholfrie boblene i Vinmonopolets basisutvalg, rangert etter vurderingene fra vinelskere. Utvalget er lite, og alkoholfrie viner har få vurderinger, så denne listen tar med viner fra 25 vurderinger, mot 300 i de vanlige guidene. Tallene er også lavere enn for vanlig vin, så sammenlign boblene her med hverandre. Samme vin i flere størrelser står bare én gang, og flaskestørrelsen står ved hver vin.",
       seksjoner=[("Alkoholfrie bobler med best vurdering", "category='alkoholfritt' AND sub_category='Alkoholfri musserende vin'", 10),
                  ("Alkoholfri vin uten bobler", "category='alkoholfritt' AND sub_category IN ('Alkoholfri hvitvin','Alkoholfri rosévin','Alkoholfri rødvin')", 5, dict(min=50))],
       lenker={"Alkoholfri vin uten bobler": "alkoholfri-vin"},
       faq=[("Hvilke alkoholfrie bobler er best?", "Høyest vurdering blant de alkoholfrie boblene på Vinmonopolet har {topp:Alkoholfrie bobler med best vurdering} akkurat nå. Listen over er rangert etter vurderingene fra vinelskere og oppdateres hver uke."),
            ("Finnes det alkoholfri champagne eller prosecco?", "Ikke under de navnene. Champagne og prosecco er beskyttede navn for viner fra bestemte områder, og de brukes ikke på alkoholfri vin. Det du finner, er alkoholfri musserende vin, ofte laget av kjente druer som chardonnay og riesling. Vil du ha noe som ligner tørr champagne, se etter «blanc de blancs» eller «brut» på etiketten. Vil du ha noe fruktigere, velg en riesling eller en rosé."),
            ("Hvordan lages alkoholfri musserende vin?", "Den lages først som vanlig vin. Så fjernes alkoholen, ofte ved destillasjon under lavt trykk, slik at vinen ikke trenger høy temperatur og mer av duften bevares. Til slutt tilsettes kullsyre. Resultatet har høyst 0,5 volumprosent alkohol. Sjekk etiketten for nøyaktig innhold."),
            ("Er alkoholfrie bobler søte?", "Ofte litt søtere enn vanlig tørr musserende vin, fordi litt sødme gir fylde når alkoholen er borte. Hvor søt vinen er, varierer. Polets side for hver vin oppgir sukkerinnholdet i gram per liter. Trykk på vinen i listen for å se det."),
            ("Hvor kalde skal alkoholfrie bobler være?", "Godt kjølt, rundt 6 til 8 grader. Legg flasken i kjøleskapet i minst tre timer, eller en halvtime i isvann. Bruk samme glass som til vanlig musserende vin. En åpnet flaske holder på boblene til dagen etter med en god kork."),
            ("Hva passer alkoholfrie bobler til?", "Som aperitiff og til skålen, og til lett mat som skalldyr, fisk, salater og småretter. De litt søtere passer også til dessert og krydret mat."),
            ("Hvor mange flasker trenger jeg til skålen?", "En flaske på 75 cl gir seks små glass. Noen av vinene finnes også i småflasker på 20 cl, som passer når bare én eller to ved bordet vil ha alkoholfritt."),
            ("Hvorfor er vurderingene lavere enn for vanlig musserende vin?", "Mange sammenligner med vanlig vin når de vurderer, og uten alkohol mister vinen noe av fylden og lengden. Derfor ligger de beste alkoholfrie boblene rundt 3,8, mens gode vanlige bobler ligger over 4. Se hele utvalget uten bobler i [[alkoholfri-vin|Beste alkoholfrie vin på Vinmonopolet]], og bobler med alkohol i [[bobler-til-nyttarsaften|Bobler til nyttårsaften]]."),
            ("Hvordan vet jeg om butikken min har vinen?", "I appen VinGPT velger du ditt pol og slår på Alkoholfritt i Avansert søk. Da ser du hvilke alkoholfrie viner polet ditt har, rangert etter vurdering, også de som ikke er med i denne listen.")]),
]
GUIDER_SV += [
  dict(slug="alkoholfritt-bubbel", kort="Alkoholfritt bubbel", alkoholfri=True, minst=25, krav=KRAV_ALK_SV,
       tittel="Bästa alkoholfria bubbel på Systembolaget – rankat efter betyg",
       beskr="Alkoholfritt mousserande vin på Systembolaget, rankat efter betyg från vindrickare. Till nyår, vit januari och alla som vill skåla utan alkohol.",
       h1="Bästa alkoholfria bubbel på Systembolaget",
       ingress="Alkoholfritt bubbel är mousserande vin där alkoholen har tagits bort, så att det innehåller högst 0,5 volymprocent. Det serveras som vanligt mousserande vin: kallt, i höga glas, till skålen vid tolvslaget eller som aperitif. Här är de alkoholfria bubblen i Systembolagets fasta sortiment, rankade efter betyg från vindrickare. Alkoholfria viner har få betyg, så den här listan tar med viner från 25 betyg, mot 300 i de vanliga guiderna. Betygen är också lägre än för vanligt vin, så jämför bubblen här med varandra. Flera säljs i småflaskor, och flaskstorleken står vid varje vin.",
       seksjoner=[("Alkoholfria bubbel med högst betyg", "category='alkoholfritt' AND " + _BOBLER_SV, 10),
                  ("Alkoholfritt vin utan bubblor", "category='alkoholfritt' AND sub_category='Vitt' AND NOT " + _BOBLER_SV, 5, dict(min=50))],
       lenker={"Alkoholfritt vin utan bubblor": "alkoholfritt-vin"},
       faq=[("Vilket alkoholfritt bubbel är bäst?", "Högst betyg bland de alkoholfria bubblen på Systembolaget har {topp:Alkoholfria bubbel med högst betyg} just nu. Nozeco Peach Bellini är smaksatt med persika och söt, så vill du ha något torrare, välj Oddbird Spumante eller Leitz Sparkling Riesling. Listan ovan är rankad efter betyg från vindrickare och uppdateras varje vecka."),
            ("Finns det alkoholfri champagne eller prosecco?", "Inte under de namnen. Champagne och prosecco är skyddade namn för viner från bestämda områden, och de används inte på alkoholfritt vin. Det du hittar är alkoholfritt mousserande vin. Vill du ha något som liknar torr champagne, leta efter ”blanc de blancs” eller ”brut” på etiketten. Vill du ha något fruktigare, välj en riesling eller en rosé."),
            ("Hur görs alkoholfritt mousserande vin?", "Det görs först som vanligt vin. Sedan tas alkoholen bort, ofta genom destillation under lågt tryck, så att vinet inte behöver höga temperaturer och mer av doften bevaras. Till sist tillsätts kolsyra. Resultatet innehåller högst 0,5 volymprocent alkohol. Kontrollera etiketten för exakt innehåll."),
            ("Är alkoholfritt bubbel sött?", "Ofta lite sötare än vanligt torrt mousserande vin, eftersom lite sötma ger fyllighet när alkoholen är borta. Hur sött vinet är varierar. Systembolagets sida för varje vin anger sockerhalten i gram per liter. Tryck på vinet i listan för att se den."),
            ("Hur kallt ska alkoholfritt bubbel vara?", "Väl kylt, runt 6 till 8 grader. Lägg flaskan i kylen i minst tre timmar, eller en halvtimme i isvatten. Använd samma glas som till vanligt mousserande vin."),
            ("Vad passar alkoholfritt bubbel till?", "Som aperitif och till skålen, och till lätt mat som skaldjur, fisk, sallader och smårätter. De lite sötare passar också till dessert och kryddig mat."),
            ("Hur många flaskor behöver jag till skålen?", "En flaska på 75 cl räcker till sex små glas. Flera av vinerna finns i småflaskor på 20 eller 25 cl, som passar när bara en eller två vid bordet vill ha alkoholfritt."),
            ("Varför är betygen lägre än för vanligt mousserande vin?", "Många jämför med vanligt vin när de betygsätter, och utan alkohol tappar vinet en del av fylligheten och längden. Se hela det alkoholfria utbudet i [[alkoholfritt-vin|Bästa alkoholfria vin på Systembolaget]], och bubbel med alkohol i [[nyar|Bästa bubbel till nyår på Systembolaget]]."),
            ("Hur vet jag om min butik har vinet inne?", "I appen VinGPT väljer du din Systembolagsbutik och slår på Alkoholfritt i avancerad sökning. Då ser du vilka alkoholfria viner som finns i lager där, rankade efter betyg, även de som inte är med i den här listan.")]),
]

# Nyhets- og gløggsidene (19.12.2026, Jens). `dynamisk`: teksten fylles av fyll_dynamisk (tokens {mnd} {aar} {antall} …).
# «Nytt» bygger på registeret over «først kjøpbar» (pipeline/.endringer/<marked>.json på mini 1; samme som appens «Nytt i butikken»
# bygger på for varsler): katalogen har ingen «først sett»-kolonne. Alle utvalg tas med (nye viner kommer mest i tillegg-, spesial-
# og bestillingsutvalget), utvalget står ved hver vin.
GLOGG_NO = "(name LIKE '%gløgg%' OR name LIKE '%glögg%' OR name LIKE '%glühwein%' OR name LIKE '%mulled wine%') AND category IN ('aromatisert_vin','sterkvin')"
UTV_NO = ["Basisutvalget", "Tilleggsutvalget", "Tilleggsutvalget - Spesialbutikk", "Spesialutvalg", "Bestillingsutvalget"]
GLOGG_SV = "sub_category='Glögg och Glühwein'"
UTV_SV = ["Fast sortiment", "Säsong", "Tillfälligt sortiment", "Lokalt & Småskaligt", "Ordervaror"]
RODGLOGG_NO = "category='rødvin' AND price <= 200 AND garvestoffer BETWEEN 1 AND 6 AND fylde BETWEEN 3 AND 8 AND taste LIKE '%frukt%'"
RODGLOGG_SV = "category='rødvin' AND price <= 150 AND garvestoffer BETWEEN 1 AND 6 AND fylde BETWEEN 3 AND 8 AND taste LIKE '%frukt%'"
NYE_K = "@NYE@ AND "

GUIDER_NO += [
  dict(slug="nytt-pa-vinmonopolet", kort="Nytt på Vinmonopolet", dynamisk="nytt", ogsub="Nye viner, best vurdert først",
       tittel="Nye viner på Vinmonopolet – {mnd} {aar}",
       beskr="Nye viner hos Vinmonopolet i {mnd} {aar}: de best vurderte røde, hvite og musserende vinene, rangert etter vurderinger fra vinelskere.",
       h1="Nye viner på Vinmonopolet – {mnd} {aar}",
       vindutekst=("denne måneden", "de siste 30 dagene"),
       basisbit=("{basis} av dem er i basisutvalget, som de fleste butikker har.",
                 "Ingen av dem er i basisutvalget: nye viner kommer oftest inn i tilleggsutvalget, spesialutvalget eller bestillingsutvalget."),
       kilde="Vinene på siden er nye i Vinmonopolets vareutvalg {vindu}. Utvalget står ved hver vin: basisutvalget har de fleste butikker, de andre utvalgene finnes i utvalgte butikker eller bestilles til butikken din.",
       ingress="{antall} nye viner {vindu}: så mange har dukket opp som kjøpbare i Vinmonopolets vareutvalg siden {fra} (oppdatert {til}). {godt} av dem er i 75 cl og har minst 300 vurderinger, og står på listene under, delt i rødvin, hvitvin og musserende vin og rangert etter vurderinger fra tusenvis av vinelskere. {basisbit} Nye viner med få vurderinger kommer med etter hvert som flere har vurdert dem. Siden oppdateres hver uke og har alltid samme adresse, og ved månedsskiftet begynner listene på nytt.",
       tilapp="I appen ser du hva som er nytt i din butikk →",
       boks_h="Se hva som er nytt i din butikk",
       boks_p="Listene gjelder hele Vinmonopolets vareutvalg. I appen VinGPT velger du din egen Vinmonopol-butikk og ser hva som er nytt på hylla akkurat der, rangert etter vurdering. Du kan også spørre sommelieren, for eksempel «rødvin til lam under 300 kr».",
       seksjoner=[("Nye rødviner", NYE_K + "category='rødvin'", 8, dict(utvalg="alle")),
                  ("Nye hvitviner", NYE_K + "category='hvitvin'", 8, dict(utvalg="alle")),
                  ("Nye musserende viner", NYE_K + "category IN ('musserende_vin','perlende_vin')", 8, dict(utvalg="alle")),
                  ("Nye i basisutvalget", NYE_K + "category IN ('rødvin','hvitvin','rosévin','musserende_vin')", 8)],
       faq=[("Hva er nytt på Vinmonopolet i {mnd}?", "{antall} nye viner har kommet inn {vindu}. Høyest vurdert av de nye rødvinene akkurat nå er {topp:Nye rødviner}, og blant hvitvinene {topp:Nye hvitviner}. Listene over viser flere, med pris, utvalg og antall vurderinger."),
            ("Hvordan vet dere hva som er nytt?", "VinGPT sammenligner Vinmonopolets vareutvalg fra uke til uke. En vin regnes som ny uka den første gang dukker opp som kjøpbar, og står som ny ut måneden. Datoen er ukas oppdatering, ikke vinens lanseringsdato, så en vin kan ha vært ute noen dager før den står her."),
            ("Hvor ofte oppdateres siden?", "Hver uke, etter at katalogen er oppdatert. Adressen er den samme hele tiden, og overskriften følger måneden. Når en ny måned begynner, starter listene på nytt."),
            ("Hva betyr tilleggsutvalget, spesialutvalget og bestillingsutvalget?", "Basisutvalget er vinene de fleste Vinmonopol-butikker har på hylla eller kan bestille. De andre utvalgene er mindre og varierer fra butikk til butikk: tilleggsutvalget og spesialutvalget finnes i utvalgte butikker, og bestillingsutvalget bestiller du til din butikk. De fleste nye viner kommer inn her. Sjekk derfor alltid om din butikk har vinen."),
            ("Hvorfor er ikke alle de nye vinene med?", "Listene tar bare med viner i 75 cl som minst 300 har vurdert, så vurderingen er til å stole på. Nye viner har ofte få vurderinger og kommer med først når nok har vurdert dem."),
            ("Hvordan ser jeg hva som er nytt i min butikk?", "I appen VinGPT velger du din egen Vinmonopol-butikk og ser hva som er nytt på hylla der, rangert etter vurdering.")]),
  dict(slug="glogg", kort="Gløgg fra Vinmonopolet", dynamisk="gloegg", ogsub="Rødvin til gløgg, best vurdert",
       tok_sql={"antall": GLOGG_NO, "best": GLOGG_NO + " AND selection='Bestillingsutvalget'"},
       tittel="Gløgg fra Vinmonopolet – ferdig gløgg og rødvin å lage selv",
       beskr="Ferdig gløgg hos Vinmonopolet med pris og utvalg, og de best vurderte rødvinene å lage gløgg av selv. Enkel oppskrift og svar på vanlige spørsmål.",
       h1="Gløgg fra Vinmonopolet",
       krav="Sist oppdatert {dato}. Ferdig gløgg vises uten krav til vurderinger. Rødvinene har minst {min} vurderinger og er i 75 cl.",
       boks_p="Listene gjelder Vinmonopolets utvalg. I appen VinGPT velger du din egen Vinmonopol-butikk og ser vinene som står på hylla akkurat der, rangert etter vurdering. Du kan også spørre sommelieren, for eksempel «rødvin til lam under 300 kr».",
       kilde="Gløggen på siden er fra Vinmonopolets vareutvalg. Rødvinene å lage gløgg av er fra basisutvalget, vinene polet fører fast, og som du kan kjøpe i butikk eller bestille til din butikk.",
       ingress="Gløgg er varm, krydret vin, og desember er sesongen for den. Her er to ting: den ferdige gløggen Vinmonopolet har i utvalget, og rødvinene som passer til å lage gløgg selv. Vinmonopolet har {antall} ferdige gløgger, {best} av dem i bestillingsutvalget, som du bestiller til din butikk. Ferdig gløgg har for få vurderinger til å rangeres, så den står sortert etter utvalg og deretter pris, og en vurdering vises bare når en gløgg har minst 300. Rødvinene til å lage gløgg selv er rangert etter vurderinger fra tusenvis av vinelskere.",
       oppskrift=("Slik lager du gløgg selv",
                  ["Til seks til åtte små kopper: varm opp en flaske (75 cl) fruktig rødvin langsomt i en kjele sammen med en kanelstang, fire til fem hele nellikspiker, noen kardemommekapsler, en skive frisk ingefær og et par strimler appelsinskall. Tilsett 50 til 100 gram sukker eller honning, etter smak og etter hvor søt vinen er fra før.",
                   "La det trekke ved lav varme i 20 til 30 minutter uten å koke, sil fra krydderne og server varmt i små kopper, gjerne med rosiner og hakkede mandler. Krydderne gir mye av smaken, så vinen trenger ikke være dyr: velg en fruktig og myk rødvin med lite garvestoffer, slik som i listen over."]),
       seksjoner=[("Ferdig gløgg på vin", GLOGG_NO + " AND category='aromatisert_vin'", 40,
                   dict(liste=True, ingen_tak=True, rekkefolge=UTV_NO, notat="Ikke vurdert: de fleste har for få vurderinger. Sortert etter utvalg, deretter pris.")),
                  ("Ferdig sterkvinsgløgg", GLOGG_NO + " AND category='sterkvin'", 20,
                   dict(liste=True, ingen_tak=True, rekkefolge=UTV_NO, notat="Lages på sterkvin og er sterkere enn gløgg på vin. Sortert etter utvalg, deretter pris.")),
                  ("Rødvin til å lage gløgg selv", RODGLOGG_NO, 8,
                   dict(notat="Fruktige, myke rødviner med lite garvestoffer og middels fylde, opptil 200 kr, fra basisutvalget."))],
       faq=[("Hva slags vin passer til gløgg?", "En fruktig, myk rødvin med lite garvestoffer og middels fylde. Krydderne og sukkeret gir mye av smaken, og garvestoffene kan oppleves strenge i en varm drikke, så vinen trenger ikke være dyr. Høyest vurdert i listen over er {topp:Rødvin til å lage gløgg selv}."),
            ("Har Vinmonopolet ferdig gløgg?", "Ja, akkurat nå {antall} ferdige gløgger: gløgg på vin og sterkvinsgløgg. {best} av dem er i bestillingsutvalget, så du bestiller dem til din butikk i stedet for å finne dem på hylla. Prisen og utvalget står ved hver gløgg i listene over."),
            ("Er ferdig gløgg vurdert?", "Nesten ikke. De fleste ferdige gløgger har for få vurderinger til at et snitt sier noe, så listene er sortert etter utvalg og pris. Vi viser en vurdering bare for gløgg som minst 300 har vurdert."),
            ("Hva er forskjellen på gløgg på vin og sterkvinsgløgg?", "Gløgg på vin lages på vanlig vin, sterkvinsgløgg på sterkvin og har ofte rundt 15 prosent alkohol. Alkoholprosenten og flaskestørrelsen står ved hver gløgg."),
            ("Hvordan lager jeg gløgg av rødvin?", "Varm en flaske fruktig rødvin langsomt med kanel, nellik, kardemomme, ingefær, appelsinskall og litt sukker i 20 til 30 minutter uten å koke, sil fra krydderne og server varmt. Hele oppskriften står over listene."),
            ("Finnes det alkoholfri gløgg på Vinmonopolet?", "Alkoholfri gløgg selges i dagligvarebutikker, ikke hos Vinmonopolet. Vinmonopolet har alkoholfri vin, men ikke ferdig alkoholfri gløgg. Se alkoholfri vin her: [[alkoholfri-vin|Beste alkoholfrie vin på Vinmonopolet]]."),
            BUTIKK_FAQ_NO]),
]

GUIDER_SV += [
  dict(slug="nyheter-pa-systembolaget", kort="Nyheter på Systembolaget", dynamisk="nytt", ogsub="Nya viner, högst betyg först",
       tittel="Nyheter på Systembolaget – {mnd} {aar}",
       beskr="Nya viner på Systembolaget i {mnd} {aar}: de högst betygsatta röda, vita och mousserande vinerna, rankade efter betyg från tusentals vindrickare.",
       h1="Nyheter på Systembolaget – {mnd} {aar}",
       vindutekst=("den här månaden", "de senaste 30 dagarna"),
       basisbit=("{basis} av dem finns i fasta sortimentet, som finns i många butiker.",
                 "Inget av dem finns i fasta sortimentet: nya viner kommer oftast som beställningsvaror, tillfälliga lanseringar eller lokalt och småskaligt."),
       kilde="Vinerna på sidan är nya i Systembolagets sortiment {vindu}. Sortimentet står vid varje vin: fasta sortimentet finns i många butiker, övriga sortiment finns i utvalda butiker eller beställs till din butik.",
       ingress="{antal} nya viner {vindu}: så många har dykt upp som köpbara i Systembolagets sortiment sedan {fra} (uppdaterat {til}). {godt} av dem finns i 75 cl och har minst 300 betyg, och står på listorna nedan, delade i rött, vitt och mousserande och rankade efter betyg från tusentals vindrickare. {basisbit} Nya viner med få betyg kommer med efter hand när fler har betygsatt dem. Sidan uppdateras varje vecka och har alltid samma adress, och vid månadsskiftet börjar listorna om.".replace("{antal}", "{antall}"),
       tilapp="I appen ser du vad som är nytt i din butik →",
       boks_h="Se vad som är nytt i din butik",
       boks_p="Listorna gäller hela Systembolagets sortiment. I appen VinGPT väljer du din egen Systembolagsbutik och ser vad som är nytt i hyllan just där, rankat efter betyg. Du kan också fråga sommeliern, till exempel ”rött till lamm under 150 kr”.",
       seksjoner=[("Nya röda viner", NYE_K + "category='rødvin'", 8, dict(utvalg="alle")),
                  ("Nya vita viner", NYE_K + "category='hvitvin'", 8, dict(utvalg="alle")),
                  ("Nya mousserande viner", NYE_K + "category IN ('musserende_vin','perlende_vin')", 8, dict(utvalg="alle")),
                  ("Nya i fasta sortimentet", NYE_K + "category IN ('rødvin','hvitvin','rosévin','musserende_vin')", 8)],
       faq=[("Vad är nytt på Systembolaget i {mnd}?", "{antall} nya viner har kommit in {vindu}. Högst betyg av de nya röda vinerna just nu har {topp:Nya röda viner}, och bland de vita {topp:Nya vita viner}. Listorna ovan visar fler, med pris, sortiment och antal betyg."),
            ("Hur vet ni vad som är nytt?", "VinGPT jämför Systembolagets sortiment från vecka till vecka. Ett vin räknas som nytt veckan det först dyker upp som köpbart, och står kvar som nytt månaden ut. Datumet är veckans uppdatering, inte vinets lanseringsdatum, så ett vin kan ha funnits några dagar innan det står här."),
            ("Hur ofta uppdateras sidan?", "Varje vecka, efter att katalogen har uppdaterats. Adressen är alltid densamma och rubriken följer månaden. När en ny månad börjar startar listorna om."),
            ("Vad är skillnaden mellan fasta sortimentet, tillfälligt sortiment och beställningssortimentet?", "Fasta sortimentet är vinerna som finns i många butiker året runt. Tillfälligt sortiment är lanseringar som kommer och går, och beställningssortimentet beställer du hem till din butik. De flesta nya viner kommer in här, så kolla alltid om din butik har vinet."),
            ("Varför är inte alla nya viner med?", "Listorna tar bara med viner i 75 cl som minst 300 har betygsatt, så betyget går att lita på. Nya viner har ofta få betyg och kommer med först när tillräckligt många har betygsatt dem."),
            ("Hur ser jag vad som är nytt i min butik?", "I appen VinGPT väljer du din egen Systembolagsbutik och ser vad som är nytt i hyllan där, rankat efter betyg.")]),
  dict(slug="glogg", kort="Glögg på Systembolaget", dynamisk="gloegg", ogsub="Rött vin till glögg, högst betyg",
       tok_sql={"antall": GLOGG_SV, "fast": GLOGG_SV + " AND selection='Fast sortiment'", "sasong": GLOGG_SV + " AND selection='Säsong'"},
       tittel="Glögg på Systembolaget – sortiment och rött vin till glögg",
       beskr="Glögg i Systembolagets fasta sortiment och säsongssortiment med pris och alkoholhalt, och det högst betygsatta röda vinet att göra glögg på själv.",
       h1="Glögg på Systembolaget",
       krav="Priser och betyg uppdaterade {dato}. Färdig glögg visas utan krav på betyg. De röda vinerna har minst {min} betyg och är i 75 cl.",
       boks_p="Listorna gäller Systembolagets sortiment. I appen VinGPT väljer du din egen Systembolagsbutik och ser vinerna som finns i lager just där, rankade efter betyg. Du kan också fråga sommeliern, till exempel ”rött till lamm under 150 kr”.",
       kilde="Glöggen på sidan finns i Systembolagets sortiment. De röda vinerna att göra glögg på kommer från fasta sortimentet, vinerna Systembolaget har året runt och som du kan köpa i butik eller beställa till din butik.",
       ingress="Glögg är varmt, kryddat vin, och december är säsongen. Systembolaget har {antall} glöggar i sortimentet just nu: {fast} i fasta sortimentet, {sasong} i säsongssortimentet och resten som beställningsvaror eller lokalt och småskaligt. De flesta har för få betyg för att rankas, så glöggarna står sorterade efter sortiment och pris, och ett betyg visas bara för glögg med minst 300 betyg. Röda viner att göra glögg på själv är rankade efter betyg från tusentals vindrickare.",
       oppskrift=("Så gör du glögg själv",
                  ["Till sex till åtta små koppar: värm en flaska (75 cl) fruktigt rött vin sakta i en kastrull tillsammans med en kanelstång, fyra till fem hela kryddnejlikor, några kardemummakapslar, en skiva färsk ingefära och ett par remsor apelsinskal. Tillsätt 50 till 100 gram socker eller honung, efter smak och efter hur sött vinet är från början.",
                   "Låt det dra på svag värme i 20 till 30 minuter utan att koka, sila bort kryddorna och servera varmt i små koppar, gärna med russin och hackad mandel. Kryddorna ger mycket av smaken, så vinet behöver inte vara dyrt: välj ett fruktigt och mjukt rött vin med lite garvsyra, som i listan ovan."]),
       seksjoner=[("Glögg i fasta sortimentet", GLOGG_SV + " AND selection='Fast sortiment'", 10,
                   dict(liste=True, ingen_tak=True, minvis=1, rekkefolge=UTV_SV, notat="Sorterad efter pris. Betyg visas för glögg med minst 300 betyg.")),
                  ("Glögg i säsongssortimentet", GLOGG_SV + " AND selection='Säsong'", 40,
                   dict(liste=True, ingen_tak=True, rekkefolge=UTV_SV, notat="Säsongssortimentet finns i butik en begränsad tid och i utvalda butiker. Kolla lager i appen. Sorterad efter pris.")),
                  ("Rött vin att göra glögg på", RODGLOGG_SV, 8,
                   dict(notat="Fruktiga, mjuka röda viner med lite garvsyra och medelfyllighet, upp till 150 kr, från fasta sortimentet."))],
       faq=[("Vilket vin passar till glögg?", "Ett fruktigt, mjukt rött vin med lite garvsyra och medelfyllighet. Kryddorna och sockret ger mycket av smaken, och garvsyran kan upplevas sträv i en varm dryck, så vinet behöver inte vara dyrt. Högst betyg i listan ovan har {topp:Rött vin att göra glögg på}."),
            ("Har Systembolaget färdig glögg?", "Ja, just nu {antall} glöggar: {fast} i fasta sortimentet, {sasong} i säsongssortimentet och resten som beställningsvaror eller lokalt och småskaligt. Pris, alkoholhalt och sortiment står vid varje glögg i listorna ovan."),
            ("Är färdig glögg betygsatt?", "Nästan inte. De flesta färdiga glöggar har för få betyg för att ett snitt ska säga något, så listorna är sorterade efter sortiment och pris. Vi visar ett betyg bara för glögg som minst 300 har betygsatt."),
            ("Vad är skillnaden mellan vinglögg och starkvinsglögg?", "Vinglögg görs på vanligt vin, starkvinsglögg på starkvin och har ofta runt 15 procent alkohol. Alkoholhalt och flaskstorlek står vid varje glögg."),
            ("Hur gör jag glögg på rött vin?", "Värm en flaska fruktigt rött vin sakta med kanel, kryddnejlikor, kardemumma, ingefära, apelsinskal och lite socker i 20 till 30 minuter utan att koka, sila bort kryddorna och servera varmt. Hela receptet står ovanför listorna."),
            ("Finns det alkoholfri glögg på Systembolaget?", "Alkoholfri glögg säljs i vanliga livsmedelsbutiker, inte på Systembolaget. Systembolaget har alkoholfritt vin, men inte färdig alkoholfri glögg. Se alkoholfritt vin här: [[alkoholfritt-vin|Bästa alkoholfria vin på Systembolaget]]."),
            BUTIKK_FAQ_SV]),
]


# Grensesida (19.12.2026, Jens): norsk veiledning om Systembolagets butikker ved grensen. Svensk katalog (lesende), priser i SEK,
# bare norsk. Ingen toll-/kvoteinformasjon, ingen prissammenligning mellom landene. Stjernen (*) = «kommer i neste versjon»
# (samme konvensjon som forsiden); fjern den ved å sette GRENSE_NESTE = False (1.5.0 live), så bygg på nytt.
GRENSE_NESTE = False
_GS = "*" if GRENSE_NESTE else ""
_GNOTAT = " * Kommer i neste versjon av iPhone-appen." if GRENSE_NESTE else ""
_GFRA = "fra neste versjon av iPhone-appen" if GRENSE_NESTE else "i iPhone-appen"
GRENSEBUTIKKER = [   # (navn, sted, adresse, breddegrad) fra appens liste (VinGPT/App/Marked/Marked+data.swift), sør til nord
    ("Grebbestad", "Grebbestad", "Sältevägen 3", 58.692307), ("Ed", "Ed", "Delesgatan 7", 58.912167),
    ("Strömstad City", "Strömstad", "Oslovägen 7", 58.939976), ("Strömstad Köpcenter", "Strömstad", "Oslovägen 56", 58.947312),
    ("Bengtsfors", "Bengtsfors", "Berglunds Gränd 1", 59.029293), ("Årjäng", "Årjäng", "Storgatan 47", 59.391698),
    ("Arvika", "Arvika", "Storgatan 23", 59.654173), ("Charlottenberg", "Charlottenberg", "Helga Görlins gata 1", 59.881414),
    ("Torsby", "Torsby", "Nya Torget 3", 60.135073), ("Sälen", "Sälen", "Hagvägen 8", 61.155423),
    ("Idre", "Idre", "HSB vägen 1", 61.858055), ("Funäsdalen", "Funäsdalen", "Sjöängsvägen 2", 62.548502),
    ("Åre", "Åre", "Årevägen 49", 63.395497), ("Hemavan", "Hemavan", "Blå Vägen 35", 65.818996)]
assert len(GRENSEBUTIKKER) == 14 and [b[3] for b in GRENSEBUTIKKER] == sorted(b[3] for b in GRENSEBUTIKKER)
_GLISTE = ('<h2>De 14 butikkene, fra sør til nord</h2>\n<ul class="butikker">\n'
           + "\n".join(f'<li><span>{html.escape(n)}</span><small>{html.escape(s)} · {html.escape(a)}</small></li>' for n, s, a, _b in GRENSEBUTIKKER) + "\n</ul>\n")
_GNAVN = ", ".join(n for n, *_ in GRENSEBUTIKKER[:-1]) + " og " + GRENSEBUTIKKER[-1][0]

GUIDER_NO += [
  dict(slug="systembolaget-ved-grensen", kort="Systembolaget ved grensen", kun_no=True,
       m_over=dict(kat="/Applications/vingpt/VinGPT/Resources-SE/catalog.sqlite", krone="sek",
                   grunn="buyable=1 AND selection='Fast sortiment' AND vivino_rating IS NOT NULL AND vivino_count >= ? AND volume_cl = 75",
                   urlpre="", utvalgsnavn={},
                   land_om={"Italien": "Italia", "Spanien": "Spania", "Australien": "Australia", "Brasilien": "Brasil", "Grekland": "Hellas", "Kroatien": "Kroatia", "Nya Zeeland": "New Zealand", "Rumänien": "Romania", "Sydafrika": "Sør-Afrika", "Ungern": "Ungarn", "Österrike": "Østerrike", "Georgien": "Georgia", "Libanon": "Libanon", "Moldavien": "Moldova"},
                   distr_om={"Venetien": "Veneto", "Rhonedalen": "Rhône", "Loiredalen": "Loire", "Sicilien": "Sicilia", "Lombardiet": "Lombardia", "Kampanien": "Campania", "Apulien": "Puglia", "Umbrien": "Umbria", "Latium": "Lazio", "Abruzzerna": "Abruzzo", "Kalifornien": "California", "Galicien": "Galicia", "Katalonien": "Cataluña", "Baskien": "Baskerland", "Balearerna": "Balearene", "Kastilien-León": "Castilla y León", "Kastilien-La Mancha": "Castilla-La Mancha", "Frankrike sydväst": "Sørvest-Frankrike", "Península de Setúbal": "Setúbal", "Région del Sur": "Región del Sur"},
                   bunn_tekst="VinGPT er uavhengig av Vinmonopolet og Systembolaget og selger ikke alkohol. Vurderingene kommer fra tusenvis av vanlige vinelskere, ikke fra en enkelt anmelder."),
       tittel="Handle vin på Systembolaget ved grensen – best vurdert",
       beskr="De 14 Systembolaget-butikkene ved den norske grensen, og de best vurderte vinene i Systembolagets faste sortiment, med priser i SEK.",
       h1="Handle vin på Systembolaget ved grensen",
       ingress="Systembolaget er den svenske butikkjeden for vin, øl og brennevin. Langs grensen mot Norge ligger 14 av butikkene, fra Grebbestad og Strömstad i sør til Hemavan i nord. Her er butikkene, og de best vurderte vinene i Systembolagets faste sortiment, vinene som er i sortimentet hele året, delt etter farge. Hva som står på hylla i en bestemt butikk varierer, og er ikke med her. Prisene er i svenske kroner (SEK).",
       kilde="Alle vinene på siden er fra Systembolagets faste sortiment. Listene gjelder hele sortimentet, ikke lageret i én bestemt butikk. Prisene er i SEK.",
       krav="Priser og vurderinger oppdatert {dato}. Minst {min} vurderinger per vin. Alle viner i 75 cl.",
       tilapp="Se hvordan du velger en grensebutikk i VinGPT+ →",
       fore=_GLISTE,
       seksjoner=[("Rødvin", "category='rødvin'", 6), ("Hvitvin", "category='hvitvin'", 6),
                  ("Musserende vin", "category='musserende_vin'", 6), ("Rosévin", "category='rosévin'", 6)],
       oppskrift=("Slik hjelper VinGPT+ deg ved grensen" + _GS,
                  ["I iPhone-appen velger du butikk under «Systembolaget ved grensen» i butikkvelgeren. Der ser du de best vurderte vinene i den butikken, med svenske priser i SEK, rangert på samme måte som listene her. Med ett trykk er du tilbake i din norske Vinmonopol-butikk. Funksjonen er en del av VinGPT+." + _GNOTAT]),
       boks_h="Se vinene i grensebutikken før du kjører" + _GS,
       boks_p="Listene her gjelder Systembolagets hele faste sortiment. Med VinGPT+ på iPhone velger du en av de 14 butikkene ved grensen og ser de best vurderte vinene der, med priser i SEK, og bytter tilbake til din norske butikk med ett trykk." + _GNOTAT,
       faq=[("Hvilke Systembolaget-butikker ligger nær grensen?", "VinGPT har 14 butikker langs grensen mot Norge, fra sør til nord: " + _GNAVN + ". Strömstad har to butikker, Strömstad City og Strömstad Köpcenter. Adressene står i listen over."),
            ("Kan jeg se hva som står på hylla før jeg kjører?", "Ja, " + _GFRA + ", med VinGPT+. Under «Systembolaget ved grensen» i butikkvelgeren velger du en av de 14 butikkene og ser de best vurderte vinene der. Listene på denne siden gjelder Systembolagets faste sortiment og viser ikke hva en bestemt butikk har inne."),
            ("Er prisene i SEK?", "Ja. Systembolaget priser i svenske kroner, og prisene på denne siden og i appen er i SEK, slik de sto i katalogen den dagen siden ble oppdatert. Prisene kan endre seg, så se prisen på hylla eller i butikken."),
            ("Hvor kommer vurderingene fra?", "Fra tusenvis av vanlige vinelskere som har gitt vinen en karakter, ikke fra én anmelder. Siden viser bare viner med minst 300 vurderinger, og antallet står ved hver vin."),
            ("Er VinGPT en del av Systembolaget eller Vinmonopolet?", "Nei. VinGPT er en uavhengig app og har ingen tilknytning til Systembolaget eller Vinmonopolet. Appen selger ikke alkohol.")]),
]

GUIDER_NO.insert(0, GUIDER_NO.pop(next(i for i, g in enumerate(GUIDER_NO) if g["slug"] == "vin-til-julemat")))   # oversikten først
for _liste, _etter, _slug in ((GUIDER_NO, "cremant-cava-prosecco", "alkoholfri-vin"), (GUIDER_SV, "champagne", "alkoholfritt-vin"),
                              (GUIDER_NO, "alkoholfri-vin", "alkoholfrie-bobler"), (GUIDER_SV, "alkoholfritt-vin", "alkoholfritt-bubbel")):
    _liste.insert(1 + next(i for i, g in enumerate(_liste) if g["slug"] == _etter), _liste.pop(next(i for i, g in enumerate(_liste) if g["slug"] == _slug)))
for _liste, _slugs in ((GUIDER_NO, ("nytt-pa-vinmonopolet", "glogg")), (GUIDER_SV, ("nyheter-pa-systembolaget", "glogg"))):      # nye guider tidlig i listene (og dermed i «Flere guider»)
    for _i, _slug in enumerate(_slugs):
        _liste.insert(2 + _i, _liste.pop(next(i for i, x in enumerate(_liste) if x["slug"] == _slug)))

# --- Dyrere prisklasse i matguidene (Jens 25.12.2026: «cater for the people with more expensive tastes across the board») ---
# Én tabell per marked: slug → [(overskriften lista bygger på, øvre pris, valg)]. Den nye lista bruker samme vilkår som
# grunnlista, bare med prisen fra grunnlistas tak og opp til den øvre prisen. Norge holder seg til basisutvalget.
# Sverige: fasta sortimentet er tynt over 200 kr, så lister merket «vid» tar også med tillfälligt sortiment (med notat).
# Engelske overskrifter og spørsmål lages i guider_en.py (PREMIUM_EN) fra samme tabell.
# Taket er 500 kr overalt utenom champagne (Jens 25.12.2026: over 500 er utenfor rekkevidde for de fleste).
# --- Pappvin, amarone/ripasso og barolo (29.12.2026, Jens «go»): vintyper folk søker på hele året -------------
_BESTILL_NO = dict(utvalg=("Bestillingsutvalget", "Tilleggsutvalget"), unik=True,
                   notat="Disse er ikke i basisutvalget: de må bestilles eller finnes i utvalgte butikker. Sjekk lager i appen.")
_AMARONE = "category='rødvin' AND name LIKE '%amarone%'"
_RIPASSO = "category='rødvin' AND name LIKE '%ripasso%'"
_BAROLO = "category='rødvin' AND name LIKE '%barolo%' AND name NOT LIKE '%barbera%' AND name NOT LIKE '%langhe%' AND name NOT LIKE '%dolcetto%' AND name NOT LIKE '%barbaresco%'"
_NEBBIOLO = "category='rødvin' AND (name LIKE '%barbaresco%' OR name LIKE '%nebbiolo%') AND name NOT LIKE '%barolo %'"
KRAV_PAPP_NO = "Sist oppdatert {dato}. Minst {min} vurderinger per vin. Alle er pappvin på 3 liter, og prisen gjelder hele kartongen."
KRAV_BOX_SV = "Priser och betyg uppdaterade {dato}. Minst {min} betyg per vin. Alla är boxviner på 3 liter, och priset gäller hela boxen."

GUIDER_NO += [
  dict(slug="beste-pappvin", kort="Beste pappvin", volum=300, krav=KRAV_PAPP_NO,
       tittel=f"Beste pappvin på Vinmonopolet {AAR} – best vurdert",
       beskr="Pappvin (bag-in-box) i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vinelskere: rød, hvit og rosé på 3 liter, delt etter pris.",
       h1="Beste pappvin på Vinmonopolet",
       ingress="Pappvinen med best vurdering på polet akkurat nå er {topp:Rød pappvin under 450 kr} blant de røde under 450 kr og {topp:Hvit pappvin} blant de hvite. Pappvin, også kalt bag-in-box eller kartongvin, er vin i en tett pose inni en kartong, som regel på 3 liter. Det tilsvarer fire vanlige flasker. Her er pappvinene i Vinmonopolets basisutvalg, rangert etter vurderinger fra tusenvis av vinelskere. Prisen som står, er for hele kartongen. " + BASIS_NO,
       kilde="Alle vinene på siden er pappvin på 3 liter fra Vinmonopolets basisutvalg – vinene polet fører fast, og som du kan kjøpe i butikk eller bestille til din butikk.",
       seksjoner=[("Rød pappvin under 450 kr", "category='rødvin' AND price <= 450", 6),
                  ("Rød pappvin fra 450 til 600 kr", "category='rødvin' AND price > 450 AND price <= 600", 6),
                  ("Hvit pappvin", "category='hvitvin'", 6),
                  ("Rosé på pappvin", "category='rosévin'", 6)],
       faq=[("Hva er den beste pappvinen på polet?", "Det kommer an på typen. Av pappvinene Vinmonopolet fører fast, har {topp:Rød pappvin under 450 kr} best vurdering blant de røde under 450 kr akkurat nå, {topp:Rød pappvin fra 450 til 600 kr} blant de røde fra 450 til 600 kr, {topp:Hvit pappvin} blant de hvite og {topp:Rosé på pappvin} blant roséene. Listene oppdateres hver uke."),
            ("Hvor lenge holder pappvin seg etter åpning?", "Som regel fire til seks uker. Posen inni kartongen faller sammen etter hvert som du tapper, slik at det ikke kommer luft til vinen. En åpnet flaske holder seg til sammenligning noen få dager. Hvit og rosé bør stå i kjøleskapet etter åpning; rød kan stå kjølig."),
            ("Hvor lenge kan uåpnet pappvin lagres?", "Pappvin er laget for å drikkes ung og egner seg ikke til lagring. Posen slipper gjennom litt oksygen over tid, så vinen er best innen omtrent et år etter tapping. Tappedato eller «best før» står vanligvis på kartongen."),
            ("Hvor mye vin er det i en pappvin?", "De aller fleste er på 3 liter, det samme som fire flasker på 75 cl. Noen få finnes på 1,5 og 2 liter. Listene her viser bare 3 liter, slik at prisene kan sammenlignes."),
            ("Er pappvin dårligere enn vin på flaske?", "Ikke nødvendigvis. Emballasjen sier ingenting om hva som er oppi, og flere viner selges både på flaske og kartong. Men pappvin er nesten alltid vin som er ment å drikkes ung, og de dyreste og mest lagringsdyktige vinene finnes bare på flaske. Vurderingene i listene gjelder vinen, ikke emballasjen."),
            ("Hva bygger listene på?", "Listene viser rød, hvit og rosévin på 3 liter i Vinmonopolets basisutvalg, med minst 300 vurderinger, sortert etter vurdering. Viner med færre vurderinger er ikke med, selv om de kan være gode."),
            BUTIKK_FAQ_NO]),
  dict(slug="amarone-og-ripasso", kort="Amarone og ripasso", appsok="amarone",
       tittel=f"Beste amarone og ripasso på Vinmonopolet {AAR} – best vurdert",
       beskr="Amarone og ripasso på Vinmonopolet, rangert etter vurderinger fra tusenvis av vinelskere. Med forklaring på forskjellen, mat som passer og servering.",
       h1="Beste amarone og ripasso på Vinmonopolet",
       ingress="Amaronen med best vurdering i polets basisutvalg akkurat nå er {topp:Amarone under 500 kr}, og ripassoen med best vurdering er {topp:Ripasso under 300 kr}. Amarone er en kraftig, tørr rødvin fra Valpolicella i Veneto, laget av druer som er tørket i flere måneder før de presses. Ripasso kommer fra samme område og er en rimeligere slektning: vanlig valpolicella som har gjæret en gang til på drueskallene fra amaronen. Her er begge rangert etter vurderinger fra tusenvis av vinelskere. De to første listene er fra basisutvalget, som de fleste butikker har eller kan bestille til butikken. Den siste er hentet fra andre utvalg.",
       kilde="Vinene på siden er fra Vinmonopolets basisutvalg – vinene polet fører fast, og som du kan kjøpe i butikk eller bestille til din butikk. Den siste listen er fra bestillings- og tilleggsutvalget, der det står ved listen.",
       seksjoner=[("Amarone under 500 kr", _AMARONE + " AND price <= 500", 8),
                  ("Ripasso under 300 kr", _RIPASSO + " AND price <= 300", 8),
                  ("Flere amarone under 500 kr", _AMARONE + " AND price <= 500", 6, dict(_BESTILL_NO))],
       faq=[("Hva er den beste amaronen på polet?", "Av amaronene Vinmonopolet fører fast, har {topp:Amarone under 500 kr} best vurdering under 500 kr akkurat nå. Tar du med bestillings- og tilleggsutvalget, har {topp:Flere amarone under 500 kr} best vurdering. Listene oppdateres hver uke."),
            ("Hva er forskjellen på amarone og ripasso?", "Begge kommer fra Valpolicella og lages på druene corvina, corvinone og rondinella. Til amarone tørkes druene i tre til fire måneder, slik at de mister rundt en tredel av vekten og saften blir konsentrert. Vinen blir fyldig og tørr, ofte med 15 til 16 prosent alkohol og smak av tørket frukt, kirsebær og sjokolade. Ripasso er vanlig valpolicella som gjærer en gang til på skallene som er igjen etter amaronen. Den får mer fylde enn vanlig valpolicella, men er lettere og rimeligere enn amarone."),
            ("Hvilken ripasso har best vurdering?", "Blant ripassoene i basisutvalget under 300 kr har {topp:Ripasso under 300 kr} best vurdering akkurat nå."),
            ("Hva passer amarone til?", "Kraftig mat: vilt, langtidsstekt storfe, gryteretter og lagrede oster som parmesan. Amarone har mye fylde og alkohol og kan overdøve lett mat. Ripasso er mer allsidig og passer til pasta med kjøttsaus, pizza, lam og grillmat. Se også [[vin-til-elg-og-vilt|Vin til elg og vilt]] og [[vin-til-biff-og-storfe|Vin til biff og storfe]]."),
            ("Hvordan bør amarone serveres?", "Litt under romtemperatur, 16 til 18 grader. Blir den varmere, kjennes alkoholen tydeligere. Ung amarone har godt av en time i karaffel. Gode amaroner kan lagres i ti år eller mer, men de fleste i denne prisklassen er klare til å drikkes nå."),
            ("Hva betyr appassimento?", "Det er den italienske betegnelsen på metoden der druene tørkes før pressing. Amarone er den mest kjente vinen laget slik, men metoden brukes også i andre deler av Italia, ofte til rimeligere rødviner med mye frukt og litt sødme."),
            ("Hva bygger listene på?", "Listene viser rødviner med amarone eller ripasso i navnet, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. De to første er fra basisutvalget. Den siste viser amarone fra bestillings- og tilleggsutvalget; hver vin står bare én gang."),
            BUTIKK_FAQ_NO]),
  dict(slug="barolo", kort="Barolo og nebbiolo", appsok="barolo",
       tittel=f"Beste barolo på Vinmonopolet {AAR} – best vurdert",
       beskr="Barolo, barbaresco og Langhe Nebbiolo på Vinmonopolet, rangert etter vurderinger fra tusenvis av vinelskere. Med forklaring på forskjellen, mat og servering.",
       h1="Beste barolo på Vinmonopolet",
       ingress="Baroloen med best vurdering i polets basisutvalg akkurat nå er {topp:Barolo under 500 kr}. Barolo er rødvin fra Piemonte i Nord-Italia, laget bare på druen nebbiolo. Den er lys i fargen, men har mye garvestoffer og syre, med duft av kirsebær, roser og tjære. Barbaresco er naboen, laget på samme drue og ofte litt mykere. Langhe Nebbiolo er den rimeligere varianten fra samme område og kan drikkes yngre. Her er alle tre rangert etter vurderinger fra tusenvis av vinelskere. De to første listene er fra basisutvalget, som de fleste butikker har eller kan bestille til butikken. Den siste er hentet fra andre utvalg.",
       kilde="Vinene på siden er fra Vinmonopolets basisutvalg – vinene polet fører fast, og som du kan kjøpe i butikk eller bestille til din butikk. Den siste listen er fra bestillings- og tilleggsutvalget, der det står ved listen.",
       seksjoner=[("Barolo under 500 kr", _BAROLO + " AND price <= 500", 8),
                  ("Barbaresco og Langhe Nebbiolo under 500 kr", _NEBBIOLO + " AND price <= 500", 8),
                  ("Flere barolo under 500 kr", _BAROLO + " AND price <= 500", 6, dict(_BESTILL_NO))],
       faq=[("Hva er den beste baroloen på polet?", "Av baroloene Vinmonopolet fører fast, har {topp:Barolo under 500 kr} best vurdering under 500 kr akkurat nå. Tar du med bestillings- og tilleggsutvalget, har {topp:Flere barolo under 500 kr} best vurdering. Listene oppdateres hver uke."),
            ("Hva er forskjellen på barolo, barbaresco og Langhe Nebbiolo?", "Alle lages på nebbiolo i Piemonte. Barolo må lagres i minst 38 måneder før salg, hvorav 18 på fat, og er som regel den kraftigste. Barbaresco kommer fra et mindre område like ved, må lagres i minst 26 måneder og er ofte litt mykere og tidligere moden. Langhe Nebbiolo har ingen lange lagringskrav, lages gjerne av yngre vinstokker eller druer utenfor de to områdene, og er rimeligere og klar til å drikkes tidligere. Best vurdering av disse har {topp:Barbaresco og Langhe Nebbiolo under 500 kr} akkurat nå."),
            ("Hva passer barolo til?", "Mat med fett og kraft som tåler garvestoffene: langtidsstekt storfe, vilt, sopprisotto, trøffel og lagrede oster. Se også [[vin-til-elg-og-vilt|Vin til elg og vilt]] og [[vin-til-biff-og-storfe|Vin til biff og storfe]]."),
            ("Hvordan bør barolo serveres?", "Ved 16 til 18 grader, i store glass. Ung barolo er stram og har godt av en til to timer i karaffel. Garvestoffene mykner med alderen, og mange baroloer er best åtte til tjue år etter årgangen. Langhe Nebbiolo kan drikkes med en gang."),
            ("Hvorfor er barolo så lys i fargen?", "Nebbiolo har tynt skall med lite fargestoff, så vinen blir lys rød og får tidlig et oransje skjær. Fargen sier lite om kraften: barolo har mer garvestoffer og syre enn de fleste mørke rødviner."),
            ("Hva bygger listene på?", "Listene viser rødviner med barolo, barbaresco eller nebbiolo i navnet, i 75 cl og med minst 300 vurderinger, sortert etter vurdering. De to første er fra basisutvalget. Den siste viser barolo fra bestillings- og tilleggsutvalget; hver vin står bare én gang."),
            BUTIKK_FAQ_NO]),
]

_TILLF_SV = dict(utvalg=("Tillfälligt sortiment",), unik=True,
                 notat="De här vinerna finns i det tillfälliga sortimentet, i utvalda butiker så länge lagret räcker. Kolla lager i appen.")
GUIDER_SV += [
  dict(slug="basta-boxvinet", kort="Bästa boxvinet", volum=300, krav=KRAV_BOX_SV,
       tittel=f"Bästa boxvinet på Systembolaget {AAR} – rankat efter betyg",
       beskr="Boxvin (bag-in-box) i Systembolagets fasta sortiment, rankat efter betyg från tusentals vindrickare: rött, vitt och rosé på 3 liter, delat efter pris.",
       h1="Bästa boxvinet på Systembolaget",
       ingress="Boxvinet med högst betyg på Systembolaget just nu är {topp:Rött boxvin under 250 kr} bland de röda under 250 kr och {topp:Vitt boxvin} bland de vita. Boxvin, eller bag-in-box, är vin i en tät påse inuti en kartong, oftast på 3 liter. Det motsvarar fyra vanliga flaskor. Här är boxvinerna i Systembolagets fasta sortiment, rankade efter betyg från tusentals vanliga vindrickare. Priset gäller hela boxen. " + FAST_SV,
       kilde="Alla viner på sidan är boxviner på 3 liter från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt och som du kan köpa i butik eller beställa till din butik.",
       seksjoner=[("Rött boxvin under 250 kr", "category='rødvin' AND price <= 250", 6),
                  ("Rött boxvin från 250 till 400 kr", "category='rødvin' AND price > 250 AND price <= 400", 6),
                  ("Vitt boxvin", "category='hvitvin'", 6),
                  ("Rosé på box", "category='rosévin'", 6)],
       faq=[("Vilket boxvin är bäst på Systembolaget?", "Det beror på typen. I fasta sortimentet har {topp:Rött boxvin under 250 kr} högst betyg bland de röda under 250 kr just nu, {topp:Rött boxvin från 250 till 400 kr} bland de röda från 250 till 400 kr, {topp:Vitt boxvin} bland de vita och {topp:Rosé på box} bland roséerna. Listorna uppdateras varje vecka."),
            ("Hur länge håller boxvin efter öppning?", "Oftast fyra till sex veckor. Påsen i kartongen faller ihop när du tappar, så att ingen luft kommer åt vinet. En öppnad flaska håller som jämförelse några dagar. Vitt och rosé bör stå i kylskåp efter öppning; rött kan stå svalt."),
            ("Hur länge kan oöppnat boxvin lagras?", "Boxvin är gjort för att drickas ungt och passar inte för lagring. Påsen släpper igenom lite syre över tid, så vinet är bäst inom ungefär ett år efter tappning. Tappningsdatum eller bäst före-datum står oftast på kartongen."),
            ("Hur mycket vin är det i en box?", "De allra flesta är på 3 liter, lika mycket som fyra flaskor på 75 cl. Några finns på 1,5 och 2 liter. Listorna här visar bara 3 liter, så att priserna går att jämföra."),
            ("Är boxvin sämre än vin på flaska?", "Inte nödvändigtvis. Förpackningen säger inget om innehållet, och flera viner säljs både på flaska och box. Men boxvin är nästan alltid vin som är tänkt att drickas ungt, och de dyraste och mest lagringsdugliga vinerna finns bara på flaska. Betygen i listorna gäller vinet, inte förpackningen."),
            ("Vad bygger listorna på?", "Listorna visar rött, vitt och rosévin på 3 liter i Systembolagets fasta sortiment, med minst 300 betyg, sorterade efter betyg. Viner med färre betyg är inte med, även om de kan vara bra."),
            BUTIKK_FAQ_SV]),
  dict(slug="amarone-och-ripasso", kort="Amarone och ripasso", appsok="amarone",
       tittel=f"Bästa amarone och ripasso på Systembolaget {AAR} – rankat efter betyg",
       beskr="Amarone, ripasso och appassimento på Systembolaget, rankat efter betyg från tusentals vindrickare. Med förklaring av skillnaden, mat som passar och servering.",
       h1="Bästa amarone och ripasso på Systembolaget",
       ingress="Amaronen med högst betyg i Systembolagets fasta sortiment just nu är {topp:Amarone under 300 kr} under 300 kr, och ripasson med högst betyg är {topp:Ripasso under 200 kr}. Amarone är ett kraftigt, torrt rött vin från Valpolicella i Veneto, gjort på druvor som torkats i flera månader innan de pressas. Ripasso kommer från samma område: vanlig valpolicella som har jäst en gång till på druvskalen från amaronen. Appassimento är namnet på torkningsmetoden och står på röda viner från andra delar av Italien som görs på liknande sätt. Här är alla tre rankade efter betyg från tusentals vanliga vindrickare. " + FAST_SV,
       seksjoner=[("Amarone under 300 kr", _AMARONE + " AND price <= 300", 8),
                  ("Amarone från 300 till 600 kr", _AMARONE + " AND price > 300 AND price <= 600", 6),
                  ("Ripasso under 200 kr", _RIPASSO + " AND price <= 200", 8),
                  ("Appassimento under 150 kr", "category='rødvin' AND (name LIKE '%appassimento%' OR name LIKE '%passito%') AND price <= 150", 6)],
       faq=[("Vilken amarone är bäst på Systembolaget?", "I fasta sortimentet har {topp:Amarone under 300 kr} högst betyg under 300 kr just nu, och {topp:Amarone från 300 till 600 kr} mellan 300 och 600 kr. Listorna uppdateras varje vecka."),
            ("Vad är skillnaden mellan amarone och ripasso?", "Båda kommer från Valpolicella och görs på druvorna corvina, corvinone och rondinella. Till amarone torkas druvorna i tre till fyra månader, så att de tappar ungefär en tredjedel av vikten och musten blir koncentrerad. Vinet blir fylligt och torrt, ofta med 15 till 16 procent alkohol och smak av torkad frukt, körsbär och choklad. Ripasso är vanlig valpolicella som jäser en gång till på skalen som blir över från amaronen. Den får mer fyllighet än vanlig valpolicella, men är lättare och kostar mindre än amarone."),
            ("Vilken ripasso har högst betyg?", "Bland ripassovinerna i fasta sortimentet under 200 kr har {topp:Ripasso under 200 kr} högst betyg just nu."),
            ("Vad är appassimento?", "Det är den italienska benämningen på metoden där druvorna torkas före pressning. Amarone är det mest kända vinet som görs så, men metoden används även i till exempel Apulien och på Sicilien, ofta till röda viner med mycket frukt och lite sötma. Högst betyg av dem har {topp:Appassimento under 150 kr} just nu."),
            ("Vad passar amarone till?", "Kraftig mat: vilt, långkokt nötkött, grytor och lagrade ostar som parmesan. Amarone har mycket fyllighet och alkohol och kan ta över lätt mat. Ripasso är mer allsidig och passar till pasta med köttsås, pizza, lamm och grillat. Se även [[vin-till-alg|Vin till älg och vilt]] och [[vin-till-grillat|Vin till grillat]]."),
            ("Hur bör amarone serveras?", "Strax under rumstemperatur, 16 till 18 grader. Blir den varmare känns alkoholen tydligare. Ung amarone mår bra av en timme i karaff. Bra amarone kan lagras i tio år eller mer, men de flesta i den här prisklassen är färdiga att drickas nu."),
            ("Vad bygger listorna på?", "Listorna visar röda viner med amarone, ripasso, appassimento eller passito i namnet, i Systembolagets fasta sortiment, i 75 cl och med minst 300 betyg, sorterade efter betyg."),
            BUTIKK_FAQ_SV]),
  dict(slug="barolo", kort="Barolo och nebbiolo", appsok="barolo",
       tittel=f"Bästa barolo på Systembolaget {AAR} – rankat efter betyg",
       beskr="Barolo, barbaresco och Langhe Nebbiolo på Systembolaget, rankat efter betyg från tusentals vindrickare. Med förklaring av skillnaden, mat och servering.",
       h1="Bästa barolo på Systembolaget",
       ingress="Barolon med högst betyg i Systembolagets fasta sortiment just nu är {topp:Barolo under 400 kr}. Barolo är rött vin från Piemonte i norra Italien, gjort enbart på druvan nebbiolo. Det är ljust i färgen men har mycket tanniner och syra, med doft av körsbär, rosor och tjära. Barbaresco är grannen, gjord på samma druva och ofta lite mjukare. Langhe Nebbiolo är den billigare varianten från samma område och kan drickas yngre. Här är alla tre rankade efter betyg från tusentals vanliga vindrickare. De två första listorna gäller fasta sortimentet, som finns i många butiker och kan beställas till din butik. Den sista hämtas från det tillfälliga sortimentet.",
       kilde="Vinerna på sidan kommer från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt. Den sista listan tar med det tillfälliga sortimentet, där det står vid listan.",
       seksjoner=[("Barolo under 400 kr", _BAROLO + " AND price <= 400", 8),
                  ("Langhe Nebbiolo och barbaresco under 400 kr", _NEBBIOLO + " AND price <= 400", 8),
                  ("Barolo i tillfälligt sortiment under 600 kr", _BAROLO + " AND price <= 600", 6, dict(_TILLF_SV))],
       faq=[("Vilken barolo är bäst på Systembolaget?", "I fasta sortimentet har {topp:Barolo under 400 kr} högst betyg under 400 kr just nu. I det tillfälliga sortimentet har {topp:Barolo i tillfälligt sortiment under 600 kr} högst betyg under 600 kr. Listorna uppdateras varje vecka."),
            ("Vad är skillnaden mellan barolo, barbaresco och Langhe Nebbiolo?", "Alla görs på nebbiolo i Piemonte. Barolo måste lagras i minst 38 månader före försäljning, varav 18 på fat, och är oftast kraftigast. Barbaresco kommer från ett mindre område intill, måste lagras i minst 26 månader och är ofta lite mjukare och tidigare mogen. Langhe Nebbiolo har inga långa lagringskrav, görs gärna på yngre vinstockar eller druvor utanför de två områdena, och kostar mindre och kan drickas tidigare. Högst betyg av dem har {topp:Langhe Nebbiolo och barbaresco under 400 kr} just nu."),
            ("Vad passar barolo till?", "Mat med fett och kraft som tål tanninerna: långkokt nötkött, vilt, svamprisotto, tryffel och lagrade ostar. Se även [[vin-till-alg|Vin till älg och vilt]] och [[vin-till-ost|Vin till ost]]."),
            ("Hur bör barolo serveras?", "Vid 16 till 18 grader, i stora glas. Ung barolo är stram och mår bra av en till två timmar i karaff. Tanninerna mjuknar med åren, och många baroloviner är bäst åtta till tjugo år efter årgången. Langhe Nebbiolo kan drickas direkt."),
            ("Varför är barolo så ljus i färgen?", "Nebbiolo har tunt skal med lite färgämne, så vinet blir ljust rött och får tidigt en orange ton. Färgen säger lite om kraften: barolo har mer tanniner och syra än de flesta mörka röda viner."),
            ("Vad bygger listorna på?", "Listorna visar röda viner med barolo, barbaresco eller nebbiolo i namnet, i 75 cl och med minst 300 betyg, sorterade efter betyg. De två första gäller fasta sortimentet. Den sista visar barolo i det tillfälliga sortimentet; varje vin står bara en gång."),
            BUTIKK_FAQ_SV]),
]


PREMIUM_NO = {
    "vin-til-ribbe": [("Rødvin til ribbe under 250 kr", 500)],
    "vin-til-pinnekjott": [("Rødvin til pinnekjøtt, 200 til 350 kr", 500)],
    "vin-til-torsk-og-fisk": [("Hvitvin til torsk og fisk under 250 kr", 500)],
    "cremant-cava-prosecco": [("Crémant under 200 kr", 400)],
    "vin-til-laks": [("Hvitvin til laks under 200 kr", 400), ("Bobler til laks under 300 kr", 500)],
    "vin-til-biff-og-storfe": [("Rødvin til biff og storfe, 200 til 300 kr", 500)],
    "vin-til-skalldyr-og-reker": [("Hvitvin til skalldyr og reker under 250 kr", 500), ("Bobler til skalldyr og reker under 400 kr", 500)],
    "vin-til-kylling-og-kalkun": [("Rødvin til kylling og kalkun under 250 kr", 500), ("Hvitvin til kylling og kalkun under 250 kr", 500)],
    "vin-til-taco": [("Rødvin til taco under 250 kr", 500)],
    "vin-til-pizza": [("Italiensk rødvin til pizza, 150 til 250 kr", 500)],
    "vin-til-sushi": [("Musserende vin til sushi under 300 kr", 500)],
    "vin-til-burger": [("Rødvin til burger, 200 til 350 kr", 500)],
    "vin-til-tapas": [("Spansk rødvin til tapas under 200 kr", 400)],
    "vin-til-pasta": [("Italiensk rødvin til pasta med tomat- og kjøttsaus under 250 kr", 500), ("Rund hvitvin til kremet pasta og pesto under 250 kr", 500)],
    "vin-til-ost": [("Frisk rødvin til spekemat under 250 kr", 500)],
    "vin-til-farikal": [("Pinot noir og gamay til fårikål under 300 kr", 500)],
    "vin-til-grillmat": [("Rødvin til grillet storfe og lam under 300 kr", 500), ("Hvitvin til grillet kylling og grønnsaker under 250 kr", 500)],
    "vin-til-svinekjott": [("Fruktig rødvin til pulled pork og BBQ-svin under 250 kr", 500), ("Hvitvin til svinekjøtt under 300 kr", 500)],
    "vin-til-vegetar": [("Lett rødvin til sopp og rotgrønnsaker under 250 kr", 500)],
}
PREMIUM_SV = {
    "vin-till-lax": [("Vitt till lax och fisk under 200 kr", 400, "vid")],
    "vin-till-alg": [("Rött till älg och vilt under 250 kr", 500, "vid")],
    "basta-roda-vinet-under-150": [("Rött från 150 till 300 kr", 500, None, "Rött från 300 till 500 kr")],
    "basta-vita-vinet-under-150": [("Vitt från 150 till 300 kr", 500, "vid", "Vitt från 300 till 500 kr")],
    "vin-till-kraftskiva": [("Torrt vitt vin till kräftor under 200 kr", 400), ("Bubbel till kräftskivan under 300 kr", 500)],
    "vin-till-midsommar": [("Vitt vin till sill och färskpotatis under 150 kr", 300)],
    "vin-till-pasta": [("Rött vin till pasta under 200 kr", 400, "vid"), ("Runt vitt vin till pasta med grädde och pesto under 200 kr", 400, "vid")],
    "vin-till-grillat": [("Fylligt rött vin till grillat kött under 250 kr", 500)],
    "vin-till-kyckling": [("Runt vitt vin till kyckling med grädde och svamp under 250 kr", 500, "vid"), ("Lätt rött vin till kyckling under 200 kr", 400, "vid")],
    "vin-till-skaldjur": [("Friskt vitt vin till räkor, krabba och musslor under 250 kr", 500, "vid"), ("Bubbel till skaldjur under 300 kr", 500)],
    "vin-till-tacos": [("Rött vin till tacos under 150 kr", 300)],
}
PREMIUM_SPM = {   # eget spørsmål der «Finnes det dyrere <kort>?» ikke gir mening
    "cremant-cava-prosecco": "Finnes det dyrere crémant?",
    "vin-til-ost": "Finnes det dyrere vin til spekemat?",
    "basta-roda-vinet-under-150": "Vilket rött vin har högst betyg över 300 kr?",
    "basta-vita-vinet-under-150": "Vilket vitt vin har högst betyg över 300 kr?",
}
_VID_OPT = dict(utvalg=("Fast sortiment", "Tillfälligt sortiment"), unik=True,
                notat="Här ingår även tillfälligt sortiment, som finns i utvalda butiker så länge lagret räcker. Kolla lager i appen.")
KILDE_VID_SV = ("Vinerna på sidan kommer från Systembolagets fasta sortiment – vinerna Systembolaget har i sortimentet året runt. "
                "Listorna i högre prisklass tar även med det tillfälliga sortimentet där det står vid listan.")


def premium_pris(sql):
    """(vilkår uten pris, taket i grunnlista)."""
    tak = [int(x) for x in re.findall(r"price\s*<=\s*(\d+)", sql)]
    assert len(tak) == 1, sql
    return re.sub(r"\s+AND price\s*(?:<=|>)\s*\d+", "", sql), tak[0]


def premium_overskrift(h, lo, hi, til):
    """«… under 250 kr» → «…, 250 til 500 kr»; «…, 200 til 350 kr» → «…, 350 til 800 kr» (til = «til»/«till»/«to»)."""
    if til == "to":
        ny, n = re.subn(r"(?: under NOK \d+|, NOK \d+ to \d+)$", f", NOK {lo} to {hi}", h)
    else:
        ny, n = re.subn(r"(?: under \d+ kr|, \d+ till? \d+ kr)$", f", {lo} {til} {hi} kr", h)
    assert n == 1, h
    return ny


def _legg_til_premium(guider, tabell, sv):
    til = "till" if sv else "til"
    for g in guider:
        if g["slug"] not in tabell:
            continue
        nye, vid = [], False
        for h, hi, *rest in tabell[g["slug"]]:
            grunn = next(s for s in g["seksjoner"] if s[0] == h)
            vilkår, lo = premium_pris(grunn[1])
            ny_h = rest[1] if len(rest) > 1 else premium_overskrift(h, lo, hi, til)
            er_vid = bool(rest and rest[0] == "vid")
            vid = vid or er_vid
            g["seksjoner"].insert(g["seksjoner"].index(grunn) + 1,      # rett etter grunnlista
                                  (ny_h, f"{vilkår} AND price > {lo} AND price <= {hi}", 6, *([dict(_VID_OPT)] if er_vid else [])))
            nye.append(ny_h)
        kort = g["kort"][0].lower() + g["kort"][1:]
        if sv:
            spm = PREMIUM_SPM.get(g["slug"], f"Finns det dyrare {kort}?")
            svar = "Ja. " + " ".join(f"I listan ”{h}” har {{topp:{h}}} högst betyg just nu." for h in nye)
            svar += (" De dyrare listorna tar även med det tillfälliga sortimentet, som bara finns i utvalda butiker." if vid
                     else " Även de vinerna finns i fasta sortimentet.")
            if vid:
                g["kilde"] = KILDE_VID_SV
        else:
            spm = PREMIUM_SPM.get(g["slug"], f"Finnes det dyrere {kort}?")
            svar = "Ja. " + " ".join(f"I lista «{h}» har {{topp:{h}}} best vurdering akkurat nå." for h in nye) + " Også disse vinene er fra basisutvalget."
        g["faq"].insert(len(g["faq"]) - 1, (spm, svar))      # foran butikkspørsmålet, som står sist


_legg_til_premium(GUIDER_SV, PREMIUM_SV, True)
import guider_en as _gen
_gen.legg_til_premium(GUIDER_NO, PREMIUM_NO, premium_pris, premium_overskrift)      # før de norske listene utvides
_legg_til_premium(GUIDER_NO, PREMIUM_NO, False)

MARKED["sv"]["guider"] = GUIDER_SV
MARKED["no"]["guider"] = GUIDER_NO


def _bygg_en(guider_no):
    """Engelske guider av de norske: samme SQL og utvalg, engelske tekster fra guider_en.EN (nøkkel = norsk slug)."""
    import copy, re
    from guider_en import EN
    glink = re.compile(r"\[\[([^|\]]+)\|")
    ut = []
    for g in guider_no:
        if g.get("kun_no"):      # kun norsk (ingen engelsk tvilling)
            continue
        e = EN[g["slug"]]
        assert len(e["sek"]) == len(g["seksjoner"]) and len(e["faq"]) == len(g["faq"]), g["slug"]
        n = copy.deepcopy(g)
        n.update(slug=e["slug"], kort=e["kort"], tittel=e["tittel"], beskr=e["beskr"], h1=e["h1"], ingress=e["ingress"],
                 seksjoner=[(h, *s[1:3], *([{**s[3], **({"notat": e["notater"][i]} if i in e.get("notater", {}) else {})}] if len(s) > 3 else []))
                            for i, (h, s) in enumerate(zip(e["sek"], g["seksjoner"]))],
                 faq=[(q, glink.sub(lambda mm: "[[" + EN[mm.group(1)]["slug"] + "|", a)) for q, a in e["faq"]], no_slug=g["slug"])
        for nøkkel in ("krav", "kilde", "boks_h", "boks_p", "tilapp", "oppskrift", "ogsub", "basisbit", "vindutekst"):      # engelsk overstyring
            if nøkkel in e:
                n[nøkkel] = e[nøkkel]
        if g.get("lenker"):     # {norsk overskrift: norsk slug} → {engelsk overskrift: engelsk slug}
            ov = dict(zip((s[0] for s in g["seksjoner"]), e["sek"]))
            n["lenker"] = {ov[k]: EN[v]["slug"] for k, v in g["lenker"].items()}
        ut.append(n)
    return ut


GUIDER_EN = _bygg_en(GUIDER_NO)
MARKED["en"]["guider"] = GUIDER_EN
# Norsk slug ↔ engelsk slug (hreflang)
TVILLING = {"no": {g["no_slug"]: g["slug"] for g in GUIDER_EN}, "en": {g["slug"]: g["no_slug"] for g in GUIDER_EN}}

# Grupper per guide (18.12.2026), brukt til «Flere guider»: hver side viser SLEKT_MAKS beslektede guider
# i stedet for alle. Regel: flest felles grupper først, så rekkefølgen i listen over; resten fylles
# opp i listerekkefølge. Deterministisk. Ny guide uten oppføring her får ingen gruppe (havner sist).
SLEKT_MAKS = 6
GRUPPER = {
  "no": {"vin-til-julemat": ["jul", "fest"], "vin-til-ribbe": ["jul", "kjøtt"], "vin-til-pinnekjott": ["jul", "kjøtt"],
         "vin-til-lutefisk": ["jul", "fisk"], "bobler-til-nyttarsaften": ["fest", "jul", "nyttår"], "champagne": ["fest", "jul", "nyttår"],
         "cremant-cava-prosecco": ["fest", "jul", "nyttår"], "alkoholfri-vin": ["nyttår", "fest"], "alkoholfrie-bobler": ["nyttår", "fest"], "vin-til-lam": ["kjøtt"],
         "vin-til-elg-og-vilt": ["kjøtt"], "vin-til-biff-og-storfe": ["kjøtt"], "vin-til-svinekjott": ["kjøtt"],
         "vin-til-kylling-og-kalkun": ["kjøtt", "hverdag"], "vin-til-farikal": ["kjøtt"], "vin-til-grillmat": ["kjøtt", "fest"],
         "vin-til-torsk-og-fisk": ["fisk"], "vin-til-laks": ["fisk"], "vin-til-skalldyr-og-reker": ["fisk", "fest"],
         "vin-til-sushi": ["fisk", "hverdag"], "vin-til-taco": ["hverdag"], "vin-til-pizza": ["hverdag"],
         "vin-til-burger": ["hverdag", "kjøtt"], "vin-til-krydret-mat": ["hverdag"], "vin-til-pasta": ["hverdag"],
         "vin-til-vegetar": ["hverdag"], "vin-til-tapas": ["fest", "hverdag"], "vin-til-ost": ["fest"],
         "best-vurderte-rodvin-under-200": ["pris", "hverdag"], "best-vurderte-rodvin-under-500": ["pris", "fest"], "best-vurderte-hvitvin-under-200": ["pris", "hverdag"], "best-vurderte-rosevin-under-200": ["pris", "hverdag"],
         "nytt-pa-vinmonopolet": ["fest", "nyttår", "pris"], "glogg": ["jul", "fest"],
         "beste-pappvin": ["pris", "hverdag"], "amarone-og-ripasso": ["kjøtt", "fest"], "barolo": ["kjøtt", "fest"]},
  "sv": {"julbord": ["jul", "fest"], "nyar": ["fest", "jul", "nyttår"], "champagne": ["fest", "jul", "nyttår"], "alkoholfritt-vin": ["nyttår", "fest"], "alkoholfritt-bubbel": ["nyttår", "fest"], "vin-till-kraftskiva": ["fest", "fisk"], "vin-till-midsommar": ["fest", "fisk"],
         "vin-till-lax": ["fisk"], "vin-till-skaldjur": ["fisk", "fest"], "vin-till-alg": ["kjøtt"], "vin-till-lamm": ["kjøtt"],
         "vin-till-kyckling": ["kjøtt", "hverdag"], "vin-till-grillat": ["kjøtt", "fest"], "vin-till-pasta": ["hverdag"],
         "vin-till-tacos": ["hverdag"], "vin-till-ost": ["fest"],
         "basta-roda-vinet-under-150": ["pris", "hverdag"], "basta-vita-vinet-under-150": ["pris", "hverdag"], "basta-rosevinet-under-150": ["pris", "hverdag"],
         "nyheter-pa-systembolaget": ["fest", "nyttår", "pris"], "glogg": ["jul", "fest"],
         "basta-boxvinet": ["pris", "hverdag"], "amarone-och-ripasso": ["kjøtt", "fest"], "barolo": ["kjøtt", "fest"]},
}


GRUPPER["en"] = {g["slug"]: GRUPPER["no"][g["no_slug"]] for g in GUIDER_EN}


def beslektede(g, alle, kode):
    """Opptil SLEKT_MAKS andre guider: flest felles grupper først, så listerekkefølge."""
    gr = GRUPPER.get(kode, {})
    mine = set(gr.get(g["slug"], []))
    andre = [x for x in alle if x["slug"] != g["slug"]]
    rang = sorted(range(len(andre)), key=lambda i: (-len(mine & set(gr.get(andre[i]["slug"], []))), i))
    return [andre[i] for i in rang[:SLEKT_MAKS]]


# --- Delebilde (og:image) per guide, 1200x630, Pillow ----------------------------------------------
# Mangler Pillow eller en skrift, eller noe annet feiler: behold det gamle bildet (om det finnes) og skriv en
# advarsel. Bygget skal aldri feile på grunn av bildet.
FONTER = ["/System/Library/Fonts/SFNS.ttf", "/System/Library/Fonts/Helvetica.ttc", "/Library/Fonts/Arial.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
FONTER_BOLD = ["/System/Library/Fonts/SFNS.ttf", "/Library/Fonts/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
               "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]


def _skrift(ImageFont, bold, str_):
    for sti in (FONTER_BOLD if bold else FONTER):
        if not Path(sti).exists():
            continue
        f = ImageFont.truetype(sti, str_)
        if sti.endswith("SFNS.ttf"):
            try:
                f.set_variation_by_name("Bold" if bold else "Regular")
            except (OSError, ValueError):
                pass
        return f
    raise RuntimeError("fant ingen skrift")


def lag_og(g, data, m, kode):
    """Skriver bilder/[sv/]guider/<slug>.jpg og returnerer web-stien; ved feil den gamle filen eller markedets standardbilde."""
    rel = f"bilder/{m['pre']}guider/{g['slug']}.jpg"
    ut = ROT / rel
    try:
        from PIL import Image, ImageDraw, ImageFont
        viner = next((data[s[0]] for s in g["seksjoner"] if len(data.get(s[0]) or []) >= 3 and all(v[6] is not None for v in data[s[0]][:3])), None)
        if not viner:
            raise RuntimeError("ingen liste med minst tre viner")
        B, H = 1200, 630
        topp, bunn = (46, 14, 22), (14, 5, 8)
        img = Image.new("RGB", (B, H))
        d = ImageDraw.Draw(img)
        for y in range(H):
            t = y / H
            d.line((0, y, B, y), fill=tuple(round(a + (b - a) * t) for a, b in zip(topp, bunn)))
        cream, dempet, gull = (242, 232, 219), (196, 176, 164), (226, 189, 109)
        ikon = ROT / "ikon-512.png"
        x0 = 70
        if ikon.exists():
            ik = Image.open(ikon).convert("RGB").resize((56, 56), Image.LANCZOS)
            mask = Image.new("L", (56, 56), 0)
            ImageDraw.Draw(mask).rounded_rectangle((0, 0, 55, 55), 13, fill=255)
            img.paste(ik, (x0, 52), mask)
        d.text((x0 + 70, 80), "VinGPT", font=_skrift(ImageFont, True, 34), fill=cream, anchor="lm")
        d.text((B - 70, 80), "vingpt.no", font=_skrift(ImageFont, False, 28), fill=dempet, anchor="rm")
        # tittel: største skrift som får plass på maks to linjer
        tittel, maks = g["kort"], B - 2 * x0
        for st in range(84, 47, -4):
            f = _skrift(ImageFont, True, st)
            ord_ = tittel.split()
            linjer, cur = [], ""
            for w in ord_:
                prov = (cur + " " + w).strip()
                if d.textlength(prov, font=f) <= maks:
                    cur = prov
                else:
                    linjer.append(cur)
                    cur = w
            linjer.append(cur)
            if len(linjer) <= 2 and all(d.textlength(l, font=f) <= maks for l in linjer):
                break
        y = 140
        for l in linjer:
            d.text((x0, y), l, font=f, fill=cream)
            y += round(st * 1.1)
        d.text((x0, y + 4), g.get("ogsub", m["ogsub"]), font=_skrift(ImageFont, False, 28), fill=gull)
        # topp tre
        y = 330 if len(linjer) == 1 else 360
        rad_h = (H - 70 - y) // 3
        pw = max(d.textlength(kr(v[2], m), font=_skrift(ImageFont, True, 36)) for v in viner[:3])   # felles kolonnebredde
        for i, v in enumerate(viner[:3], 1):
            n, pris, b = v[0], v[2], v[6]
            cy = y + rad_h * (i - 1) + rad_h // 2
            d.ellipse((x0, cy - 22, x0 + 44, cy + 22), fill=gull)
            d.text((x0 + 22, cy), str(i), font=_skrift(ImageFont, True, 26), fill=(26, 9, 14), anchor="mm")
            kf = _skrift(ImageFont, True, 36)
            pris_t, sc_t = kr(pris, m), betyg(b, m)
            høyre = B - x0
            d.text((høyre, cy), pris_t, font=kf, fill=cream, anchor="rm")
            d.text((høyre - pw - 36, cy), sc_t, font=kf, fill=gull, anchor="rm")
            maksn = høyre - pw - 36 - d.textlength(sc_t, font=kf) - 30 - (x0 + 66)
            nf = _skrift(ImageFont, True, 36)
            navn = n
            while d.textlength(navn, font=nf) > maksn and len(navn) > 4:
                navn = navn[:-1]
            if navn != n:
                navn = navn.rstrip() + "…"
            d.text((x0 + 66, cy), navn, font=nf, fill=cream, anchor="lm")
        d.text((x0, H - 42), m["ogtekst"], font=_skrift(ImageFont, False, 24), fill=dempet, anchor="lm")
        ut.parent.mkdir(parents=True, exist_ok=True)
        img.save(ut, "JPEG", quality=84, optimize=True)
        return "/" + rel
    except Exception as ex:   # aldri la bildet felle bygget
        print(f"ADVARSEL: delebilde for {g['slug']} ikke laget ({type(ex).__name__}: {ex}); beholder {'det gamle' if ut.exists() else 'standardbildet'}")
        return "/" + rel if ut.exists() else None


LAND_EN = {"Frankrike": "France", "Italia": "Italy", "Spania": "Spain", "Tyskland": "Germany", "Østerrike": "Austria",
           "Hellas": "Greece", "Sør-Afrika": "South Africa", "Ungarn": "Hungary", "Sveits": "Switzerland", "Libanon": "Lebanon",
           "Kroatia": "Croatia", "Storbritannia": "United Kingdom", "Nederland": "Netherlands", "Tsjekkia": "Czechia", "Marokko": "Morocco",
           "Kina": "China", "Belgia": "Belgium", "Brasil": "Brazil", "Tyrkia": "Turkey"}
DISTRIKT_EN = {"Toscana": "Tuscany", "Piemonte": "Piedmont", "Sicilia": "Sicily", "Sardegna": "Sardinia", "Lombardia": "Lombardy",
               "Puglia": "Apulia", "Burgund": "Burgundy", "Rhonedalen": "Rhône Valley", "Elsass": "Alsace", "Loiredalen": "Loire Valley",
               "Katalonia": "Catalonia", "Wien": "Vienna", "Sør-Australia": "South Australia", "Vest-Australia": "Western Australia",
               "Ny Sør-Wales": "New South Wales", "Sørvest": "South West", "Makedonia": "Macedonia"}


def _utvalg_grunn(grunn, utvalg):
    """Bytter markedets faste utvalgsvilkår (selection='…') med en liste av utvalg. Brukes av seksjoner som med vilje
    henter fra andre utvalg enn basisutvalget/fast sortiment (4. element i seksjonen, nøkkel «utvalg»)."""
    if utvalg == "alle":      # nyhetssidene: alle utvalg (nye viner kommer mest i tillegg/spesial/bestilling)
        ny, n = re.subn(r"selection='[^']*' AND ", "", grunn)
        assert n == 1, grunn
        return ny
    liste = ", ".join("'" + u.replace("'", "''") + "'" for u in utvalg)
    ny, n = re.subn(r"selection='[^']*'", f"selection IN ({liste})", grunn)
    assert n == 1, grunn
    return ny


def hent(db, m, vilkår, maks, minst=MIN_ANTALL, g=None, opt=None):
    # Samme sortering som appen (`Catalog.ratingUttrykk`): årgangens eget snitt så snart
    # Vivino publiserer det (fra 25 stemmer, Jens 20.12.2026 — før 100), ellers alle årganger.
    # Minstekravet (MIN_ANTALL) gjelder vinens SAMLEDE antall: ellers falt kjente viner med
    # fersk årgang (Nik Weis Urban Riesling 2025, 35 000 stemmer totalt) ut av guidene.
    vis = "CASE WHEN vivino_aargang_antall >= 25 THEN vivino_aargang_rating ELSE vivino_rating END"
    ant = "CASE WHEN vivino_aargang_antall >= 25 THEN vivino_aargang_antall ELSE vivino_count END"
    g = g or {}
    opt = opt or {}      # per-seksjon: utvalg (annet enn basisen), min (antall vurderinger), unik (én rad per cuvée)
    alk = bool(g.get("alkoholfri"))      # alkoholfrie guider: alle flaskestørrelser, egen terskel, samme vin slås sammen
    if opt.get("liste"):      # uvurderte lister (ferdig gløgg): egen henting
        return hent_liste(db, m, vilkår, maks, opt)
    minst = opt.get("min", g.get("minst", minst))
    grunn = m["grunn"].replace(" AND volume_cl = 75", "") if alk else m["grunn"]
    if g.get("volum"):      # pappvinguidene (29.12.2026): 3 liter i stedet for 75 cl
        grunn = grunn.replace("volume_cl = 75", f"volume_cl = {int(g['volum'])}")
    if opt.get("utvalg"):
        grunn = _utvalg_grunn(grunn, opt["utvalg"])
    rader = db.execute(f"""SELECT name, producer, price, year, country, district, {vis}, {ant}, url, category, volume_cl, vivino_id, selection
        FROM products WHERE {grunn} AND {vilkår} AND vivino_count >= ?
        ORDER BY {vis} DESC, {ant} DESC, name, code""", (minst, minst)).fetchall()
    if alk:
        # Samme vin i flere størrelser (samme vivino_id): behold én rad, helst 75 cl, ellers laveste pris.
        beste, rekkefolge = {}, []
        for r in rader:
            nokkel = r[11] or r[0]
            if nokkel not in beste:
                rekkefolge.append(nokkel)
                beste[nokkel] = r
            elif (r[10] != 75, r[2]) < (beste[nokkel][10] != 75, beste[nokkel][2]):
                beste[nokkel] = r
        return [beste[k][:11] + (beste[k][12],) for k in rekkefolge][:maks]
    if opt.get("unik"):
        # Samme cuvée i flere årganger/utvalg (samme vivino_id): behold best vurdert, så billigst.
        beste, rekkefolge = {}, []
        for r in rader:
            nokkel = r[11] or r[0]
            if nokkel not in beste:
                rekkefolge.append(nokkel)
                beste[nokkel] = r
            elif (-r[6], r[2]) < (-beste[nokkel][6], beste[nokkel][2]):
                beste[nokkel] = r
        rader = sorted((beste[k] for k in rekkefolge), key=lambda r: (-r[6], -r[7], r[0]))
    ut, sett = [], set()
    for r in rader:
        if r[0] in sett:
            continue
        sett.add(r[0])
        ut.append(r[:11] + (r[12],))
        if len(ut) == maks:
            break
    return ut


GLOGG_TYPE = {   # navnebaserte typer; ingen type når navnet ikke sier det (vi gjetter ikke)
    "no": dict(sterk="sterkvin", eple="eple", hvit="hvitvin", rose="rosé", rod="rødvin"),
    "en": dict(sterk="fortified wine", eple="apple", hvit="white wine", rose="rosé", rod="red wine"),
    "sv": dict(sterk="starkvin", eple="äpple", hvit="vitvin", rose="rosé", rod="rödvin"),
}


def glogg_type(navn, kat, språk):
    n = navn.lower()
    t = GLOGG_TYPE[språk]
    if kat == "sterkvin" or "sterkvin" in n or "starkvin" in n:
        return t["sterk"]
    if re.search(r"eple|äpple|apple|cider", n):
        return t["eple"]
    if re.search(r"\b(white|weiss|hvit|hvitvin|vit|vitvin\w*)\b", n):
        return t["hvit"]
    if re.search(r"ros[eé]", n):
        return t["rose"]
    if re.search(r"\b(rot|rød|röd|red)\b", n):
        return t["rod"]
    return ""


def tall_m(x, m):
    t = f"{x:g}"
    return t if m.get("ktall") == "en" else t.replace(".", ",")


def hent_liste(db, m, vilkår, maks, opt):
    """Lister UTEN krav til vurderinger (ferdig gløgg). Rekkefølge: utvalg (opt['rekkefolge']), så pris, så navn.
    Vurdering vises bare når varen har minst MIN_ANTALL vurderinger (samme regel som resten av nettsida).
    Returnerer de vanlige 12 feltene + en 13. tekst (type · størrelse · alkohol) til linja under navnet."""
    vis = "CASE WHEN vivino_aargang_antall >= 25 THEN vivino_aargang_rating ELSE vivino_rating END"
    ant = "CASE WHEN vivino_aargang_antall >= 25 THEN vivino_aargang_antall ELSE vivino_count END"
    språk = m["lang"] if m["lang"] in ("en", "sv") else "no"
    rader = db.execute(f"""SELECT name, producer, price, year, country, district, {vis}, {ant}, url, category, volume_cl, selection, alkohol, code
        FROM products WHERE buyable=1 AND {vilkår}""").fetchall()
    rek = {u: i for i, u in enumerate(opt.get("rekkefolge", []))}
    rader.sort(key=lambda r: (rek.get(r[11], 99), r[2], r[0], r[13]))
    ut = []
    for r in rader[:maks]:
        navn, prod, pris, år, land, distr, b, a, lenke, kat, vol, utv, alk, _kode = r
        gode = b is not None and (a or 0) >= MIN_ANTALL
        deler = [x for x in (glogg_type(navn, kat, språk), f"{tall_m(vol, m)} cl", f"{tall_m(alk, m)} %" if alk else "") if x]
        ut.append((navn, prod, pris, None, None, None, b if gode else None, a if gode else None, lenke, kat, vol, utv, " · ".join(deler)))
    return ut


def kr(p, m):
    if m["krone"] == "en":      # «NOK 189.90»
        return f"NOK {p:.2f}"
    if m["krone"] == "sek":      # «199 SEK» (norsk side med svenske priser)
        return f"{p:.0f} SEK" if p == int(p) else f"{p:.2f} SEK".replace(".", ",")
    if m["krone"] == "no":      # «kr 189,90» som hos polet
        return f"kr {p:.2f}".replace(".", ",")
    return f"{p:.0f} kr" if p == int(p) else f"{p:.2f} kr".replace(".", ",")


def betyg(b, m=None):
    return f"{b:.1f}" if m and m.get("ktall") == "en" else f"{b:.1f}".replace(".", ",")


def side(g, data, dato, m, alle, kode, og=None):
    import re
    og = og or m['og']
    e = html.escape
    slug = g["slug"]
    url = f"{DOM}/{m['pre']}{slug}/"
    app, play = m["app"].format(slug=slug), m["play"].format(slug=slug)
    def topp(navn):
        v = data.get(navn) or []
        return f"{v[0][0]} ({kr(v[0][2], m)})" if v else "–"
    faq = [(q, re.sub(r"\{topp:([^}]*)\}", lambda mm: topp(mm.group(1)), a)) for q, a in g["faq"]]
    ingress = re.sub(r"\{topp:([^}]*)\}", lambda mm: topp(mm.group(1)), g["ingress"])      # svaret først (25.12.2026)
    setn = re.split(r'(?<=[.!?])\s+(?=[A-ZÆØÅÄÖ«"])', ingress)      # mobil: første vin skal komme raskt
    fork = re.compile(r"(?:^|[\s(.])(?:Dr|St|Ste|Ch|Mr|Mme|Dom|Mt|No|Nr|ca|kl|eks|a|ex|g|e|[A-ZÆØÅÄÖ])\.$")      # «Dr. L Riesling» er ikke to setninger
    hel = []
    for x in setn:
        if hel and fork.search(hel[-1]): hel[-1] += " " + x
        else: hel.append(x)
    setn = hel
    ingress_topp, ingress_rest = (" ".join(setn[:2]), " ".join(setn[2:])) if len(setn) > 3 else (ingress, "")
    lenke_re = re.compile(r"\[\[([^|\]]+)\|([^\]]+)\]\]")      # [[slug|tekst]] i FAQ: lenke på siden, ren tekst i JSON-LD
    en = m.get("ktall") == "en"
    def volum(v):
        return f"{v:g}" + " cl" if en else f"{v:g}".replace(".", ",") + " cl"
    deler, liste = [], []
    midt_satt = False
    for navn, _sql, _n, *_rest in g["seksjoner"]:
        opt = _rest[0] if _rest else {}
        viner = data.get(navn) or []
        if len(viner) < opt.get("minvis", 3):      # for tynt til en liste; kan fortsatt nevnes i et svar ({topp:…})
            continue
        rader = []
        for i, (n, prod, pris, år, land, distr, b, ant, lenke, kat, vol, utv, *ekstra) in enumerate(viner, 1):
            ekstra = ekstra[0] if ekstra else ""
            opphav = ", ".join(x for x in ((LAND_EN.get(land, land), DISTRIKT_EN.get(distr, distr)) if en else (m.get("land_om", {}).get(land, land), m.get("distr_om", {}).get(distr, distr))) if x)
            årtekst = f" {år}" if år and not ((m["lang"] == "nb" or m.get("polet")) and str(år) in n) else ""   # polet har årgangen i navnet
            antall = (f"{ant:,}" if en else f"{ant:,}".replace(",", " ")) if ant else ""
            utvnavn = m.get("utvalgsnavn", {}).get(utv, utv) if opt.get("utvalg") else ""      # vises bare på lister utenfor basisen
            under = " · ".join(x for x in (opphav, ekstra, utvnavn, volum(vol) if g.get("alkoholfri") else "", f"{antall} {m['vurd']}" if antall else "") if x)
            lenke = m["urlpre"] + lenke if lenke and lenke.startswith("/") else lenke
            tk, tnavn = m["typer"].get(kat, ("x", ""))
            prikk = f'<i class="prikk {tk}" role="img" aria-label="{e(tnavn)}" title="{e(tnavn)}"></i>' if tnavn else ""
            vurdert = b is not None
            bredde = max(6, min(100, round((b - 3.5) * 100))) if vurdert else 0      # 3,5 → 0 %, 4,5 → 100 %
            liklasse = ' class="forst"' if i == 1 and vurdert and not opt.get("liste") else ""
            forst = f'<span class="best">{e(m["best"])}</span>' if i == 1 and vurdert and not opt.get("liste") else ""
            sc = (f'<span class="sc"><span class="stolpe" aria-hidden="true"><i style="width:{bredde}%"></i></span><b>{betyg(b, m)}</b></span>') if vurdert else ""
            rader.append(f'<li{liklasse}><span class="nr">{"·" if opt.get("liste") else i}</span><div>{forst}{prikk}<a href="{e(lenke)}" rel="nofollow">{e(n)}</a>{e(årtekst)}'
                         f'<small>{e(under)}</small></div>'
                         f'<span class="tall">{sc}'
                         f'<span class="pris">{kr(pris, m)}</span></span></li>')
            liste.append({"@type": "ListItem", "position": len(liste) + 1, "name": n + årtekst, "url": lenke})
        mer = ""
        if g.get("lenker", {}).get(navn):
            ml = next(x for x in alle if x["slug"] == g["lenker"][navn])
            mer = f'\n<p class="mer"><a href="../{ml["slug"]}/">{m.get("se_hele", "Se hele guiden")}: {e(ml["kort"])} →</a></p>'
        notat = f'\n<p class="notat">{e(opt["notat"])}</p>' if opt.get("notat") else ""
        # Butikkknappene rett etter de tre første vinene (30.12.2026): 53 besøk på /champagne/ ga 1 trykk mens
        # knappene bare sto nederst. Én gang per side, i første liste med minst fem viner; nummerne står i .nr.
        if not midt_satt and len(rader) >= 5 and not g.get("fore") and g.get("midt", m.get("midt")):
            midt_satt = True
            stripe = (f'</ol>\n<div class="midtapp" id="hent"><p>{e(g.get("midt", m["midt"]))}</p>'
                      f'<div class="knapper"><a class="appstore" href="{e(app)}">{APPIKON}{m["appknapp"]}</a>'
                      f'<a class="appstore play" href="{e(play)}"{androidlenke(g, slug, kode, play)}>{PLAYIKON}{m["playknapp"]}</a></div></div>\n'
                      f'<ol class="vinlista">')
            rader = rader[:3] + [stripe] + rader[3:]
        deler.append(f'<h2>{e(navn)}</h2>{notat}\n<ol class="vinlista">\n' + "\n".join(rader) + "\n</ol>" + mer)
    andre = " · ".join(f'<a href="../{x["slug"]}/">{e(x["kort"])}</a>' for x in beslektede(g, alle, kode))
    andre += f' · <a href="../#guider">{m["alle_guider"]}</a>'
    ld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": g["h1"], "inLanguage": m["lang"], "url": url,
         "dateModified": dato.isoformat(), "description": g["beskr"], "publisher": {"@id": f"{DOM}/#utgiver"},
         "about": {"@type": "MobileApplication", "@id": f"{DOM}{m['appnode']}", "name": "VinGPT"}},
        {"@context": "https://schema.org", "@type": "ItemList", "name": g["h1"], "itemListElement": liste},
        {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": m["lang"],
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": lenke_re.sub(r"\2", a)}} for q, a in faq]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "VinGPT", "item": f"{DOM}{m['rot']}"},
            {"@type": "ListItem", "position": 2, "name": g["kort"], "item": url}]},
    ]
    ldtekst = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>\n' for x in ld)
    def faqsvar(a):
        return lenke_re.sub(lambda mm: f'<a href="../{mm.group(1)}/">{mm.group(2)}</a>', e(a))
    faqtekst = "".join(f"<h3>{e(q)}</h3>\n<p>{faqsvar(a)}</p>\n" for q, a in faq)
    datotekst = m["dato"].format(d=dato.day, m=m["måneder"][dato.month - 1], y=dato.year)
    krav = g.get("krav", m["krav"]).format(dato=datotekst, min=g.get("minst", MIN_ANTALL))
    pv, pvtekst = m["personvern"]
    pvhref = m.get("pvhref", f"../{pv}/")
    # hreflang: norsk guide ↔ engelsk tvilling (nb, en, x-default = norsk). Svenske guider har ingen tvilling.
    tv = TVILLING.get(kode, {}).get(slug)
    if tv:
        no_u, en_u = (f"{DOM}/{slug}/", f"{DOM}/en/{tv}/") if kode == "no" else (f"{DOM}/{tv}/", f"{DOM}/en/{slug}/")
        hreflang = (f'<link rel="alternate" hreflang="nb" href="{no_u}">\n<link rel="alternate" hreflang="en" href="{en_u}">\n'
                    f'<link rel="alternate" hreflang="x-default" href="{no_u}">\n')
    else:
        hreflang = ""
    oppskrift = ""
    if g.get("oppskrift"):      # fri tekstseksjon etter listene: (overskrift, [avsnitt])
        oh, oa = g["oppskrift"]
        oppskrift = f"\n<h2>{e(oh)}</h2>\n" + "\n".join(f"<p>{e(x)}</p>" for x in oa) + "\n"
    mercss = ".guide .mer { margin:-1.2em 0 2em; }\n" if g.get("lenker") else ""
    if g.get("fore"):
        mercss += ".guide .butikker { list-style:none; padding:0; margin:0 0 2em; }\n.guide .butikker li { display:flex; justify-content:space-between; gap:12px; padding:9px 0; border-bottom:1px solid rgba(255,255,255,.08); }\n.guide .butikker small { color:var(--dempet); font-size:.85rem; }\n"
    if any(len(s) > 3 and s[3].get("notat") for s in g["seksjoner"]):
        mercss += ".guide .notat { margin:-.3em 0 1em; color:var(--dempet); font-size:.9rem; }\n"
    return f"""<!doctype html>
<html lang="{m['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(g['tittel'])}</title>
<meta name="description" content="{e(g['beskr'])}">
<link rel="canonical" href="{url}">
{hreflang}<meta property="og:title" content="{e(g['tittel'])}">
<meta property="og:description" content="{e(g['beskr'])}">
<meta property="og:image" content="{DOM}{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(g['kort'])} – VinGPT">
<meta property="og:type" content="article">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{DOM}{og}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="{m['locale']}">
<meta property="og:site_name" content="VinGPT">
<meta name="apple-itunes-app" content="app-id={m['appid']}, affiliate-data=pt=129246957&ct=guide-{"en-" if en else ""}{slug}{applenke(g, slug, kode)}">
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
.vinlista .sc {{ display:flex; align-items:center; justify-content:flex-end; gap:8px; }}
.vinlista .tall b {{ color:var(--gull); font-size:1.15rem; }}
.vinlista .pris {{ display:block; color:var(--tekst); font-size:.95rem; }}
.stolpe {{ display:block; width:44px; height:6px; border-radius:3px; background:rgba(255,255,255,.12); overflow:hidden; }}
.stolpe i {{ display:block; height:100%; border-radius:3px; background:linear-gradient(90deg,#b88f35,var(--gull2)); }}
.prikk {{ display:inline-block; width:.62em; height:.62em; border-radius:50%; margin-right:.5em; vertical-align:.05em; background:#9a8a80; box-shadow:0 0 0 1px rgba(255,255,255,.28); }}
.prikk.r {{ background:#a3203f; }}
.prikk.h {{ background:#e6d889; }}
.prikk.o {{ background:#ec8fa6; }}
.prikk.b {{ background:#f6e7b4; box-shadow:0 0 0 1px rgba(255,255,255,.28), 0 0 0 3px rgba(243,219,160,.18); }}
.prikk.a {{ background:#78b5a8; }}
.vinlista li.forst {{ border:1px solid rgba(226,189,109,.55); border-radius:12px; background:rgba(226,189,109,.07); padding:14px 14px; margin-bottom:6px; }}
.vinlista .best {{ display:block; width:max-content; margin:0 0 4px; padding:1px 9px; border-radius:999px; background:var(--gull); color:#1a090e; font-size:.72rem; font-weight:700; letter-spacing:.02em; }}
.guide .ruta {{ display:grid; grid-template-columns:1fr auto; gap:28px; align-items:center; }}
.guide .ruta h2 {{ margin-top:0; }}
.guide .ruta-bilde {{ margin:0; }}
.guide .ruta-bilde img {{ display:block; width:210px; height:auto; aspect-ratio:440/956; border-radius:30px; border:5px solid #0b0405; box-shadow:0 24px 50px rgba(0,0,0,.55), 0 0 0 1px rgba(255,255,255,.06); }}
@media (max-width:560px) {{
  .guide .ruta {{ grid-template-columns:1fr; gap:18px; }}
  .guide .ruta-bilde {{ justify-self:center; }}
  .guide .ruta-bilde img {{ width:min(240px,100%); height:300px; object-fit:cover; object-position:top; aspect-ratio:auto; border-bottom:0; border-radius:30px 30px 0 0; }}
  .stolpe {{ width:32px; }}
}}
@media (max-width:360px) {{ .stolpe {{ width:22px; }} .vinlista .sc {{ gap:6px; }} }}
.guide .tilapp {{ margin:0 0 1.6em; }}
.guide .midtapp a.skjult {{ display:none; }}
.guide .midtapp {{ margin:14px 0 18px; padding:14px 16px; border:1px solid rgba(226,189,109,.35); border-radius:12px; background:rgba(226,189,109,.06); }}
.guide .midtapp p {{ margin:0 0 10px; font-weight:600; color:#fff; }}
.guide .midtapp .knapper {{ margin:0; }}
.guide .midtapp .appstore {{ padding:11px 18px; }}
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
<p class="ingress">{e(ingress_topp)}</p>
<p class="krav">{krav}</p>
<p class="tilapp"><a href="#{"hent" if midt_satt else "app"}">{g.get('tilapp', m['tilapp'])}</a></p>

{g.get("fore", "")}{chr(10).join(deler)}
{f'<p class="ingress">{e(ingress_rest)}</p>' + chr(10) if ingress_rest else ""}<p class="kilde">{e(g.get('kilde', m['kilde']))}</p>
{oppskrift}
<div class="ruta" id="app">
<div class="ruta-tekst">
<h2>{g.get('boks_h', m['boks_h'])}</h2>
<p>{g.get('boks_p', m['boks_p'])}</p>
<div class="knapper"><a class="appstore" href="{e(app)}">{APPIKON}{m['appknapp']}</a><a class="appstore play" href="{e(play)}"{androidlenke(g, slug, kode, play)}>{PLAYIKON}{m['playknapp']}</a></div>
</div>
<figure class="ruta-bilde"><img src="{m['skjerm']}" width="440" height="956" alt="{e(m['skjerm_alt'])}" loading="lazy" decoding="async"></figure>
</div>

<section class="faq">
<h2>{m['faq_h']}</h2>
{faqtekst}</section>

<p class="andre">{m['fler']}: {andre}</p>

<footer>
<a href="../">{m['bunn_rot']}</a> · <a href="{pvhref}">{pvtekst}</a> · { {"en": "Contact, press and partnerships", "sv": "Kontakt, press och samarbete"}.get(m["lang"], "Kontakt, presse og samarbeid") }: <a href="mailto:contact@vingpt.no">contact@vingpt.no</a><br>
{m['bunn_tekst']}
</footer>
</main>
</body>
</html>
"""


# --- Dynamiske guider (nyhetssida og gløggsida, 19.12.2026) -------------------------------------------
# Tekst og utvalg avhenger av katalogen den ukentlige kjøringen bygger fra. `fyll_dynamisk` returnerer en fylt kopi,
# eller None når siden ikke kan bygges ærlig (registeret over «først sett» mangler eller er foreldet): da beholdes siden.
NY_MIN = 40        # færre nye viner enn dette hittil i måneden: ta de siste 30 dagene i stedet


def _reg_sti(m):
    import os
    mappe = os.environ.get("VINGPT_ENDRINGER")
    return Path(mappe) / Path(m["reg"]).name if mappe else Path(m["reg"])


def _bytt(g, tok):
    def f(t):
        for k, v in tok.items():
            t = t.replace("{" + k + "}", str(v))
        return t
    n = dict(g)
    for k in ("tittel", "beskr", "h1", "ingress", "kilde", "tilapp", "boks_h", "boks_p"):
        if k in n:
            n[k] = f(n[k])
    n["faq"] = [(f(q), f(a)) for q, a in g["faq"]]
    n["seksjoner"] = [(f(h), f(sql), mx, *rest) for h, sql, mx, *rest in g["seksjoner"]]
    if n.get("oppskrift"):
        n["oppskrift"] = (f(n["oppskrift"][0]), [f(x) for x in n["oppskrift"][1]])
    return n


def _kontroller(g):
    assert len(g["tittel"]) <= 60, ("tittel for lang", len(g["tittel"]), g["tittel"])
    assert len(g["beskr"]) <= 155, ("beskrivelse for lang", len(g["beskr"]), g["beskr"])
    for felt in ("tittel", "beskr", "h1", "kilde", "boks_p"):
        assert "{" not in g.get(felt, ""), (felt, g.get(felt))
    assert not re.search(r"\{(?!topp:)", g.get("ingress", "")), g.get("ingress")
    for q, a in g["faq"]:
        assert not re.search(r"\{(?!topp:)", q + a), (q, a)


def fyll_dynamisk(g, db, m, dato):
    ant = "CASE WHEN vivino_aargang_antall >= 25 THEN vivino_aargang_antall ELSE vivino_count END"
    tok = {}
    if g["dynamisk"] == "nytt":
        sti = _reg_sti(m)
        try:
            reg = json.loads(sti.read_text())
            varer = reg["varer"]
            assert reg.get("versjon") == 1 and isinstance(varer, dict)
        except (OSError, ValueError, KeyError, AssertionError) as ex:
            print(f"ADVARSEL: registeret {sti} kan ikke leses ({type(ex).__name__})")
            return None
        if reg.get("sist", "") < (dato - dt.timedelta(days=8)).isoformat():
            print(f"ADVARSEL: registeret er ført til {reg.get('sist')}, katalogen er fra {dato}")
            return None
        kjopbare = {r[0]: r[1] for r in db.execute("SELECT code, selection FROM products WHERE buyable=1")}
        def siden(d):
            return [c for c, v in varer.items() if v.get("f") and v["f"] >= d.isoformat() and c in kjopbare]
        nye = siden(dato.replace(day=1))
        maned = len(nye) >= NY_MIN
        fra = dato.replace(day=1) if maned else dato - dt.timedelta(days=30)
        if not maned:
            nye = siden(fra)
        if not nye:
            return None
        basisutv = re.search(r"selection='([^']*)'", m["grunn"]).group(1)
        basis = sum(1 for c in nye if kjopbare[c] == basisutv)
        liste = ",".join("'" + c.replace("'", "") + "'" for c in nye)
        godt = db.execute(f"""SELECT count(*) FROM products WHERE code IN ({liste}) AND volume_cl=75
            AND category IN ('rødvin','hvitvin','rosévin','musserende_vin','perlende_vin') AND vivino_count >= ?
            AND vivino_rating IS NOT NULL""", (MIN_ANTALL,)).fetchone()[0]
        tok = dict(mnd=m["måneder"][dato.month - 1], aar=dato.year, antall=len(nye), godt=godt, basis=basis,
                   vindu=g["vindutekst"][0 if maned else 1], fra=m["dato"].format(d=fra.day, m=m["måneder"][fra.month - 1], y=fra.year),
                   til=m["dato"].format(d=dato.day, m=m["måneder"][dato.month - 1], y=dato.year),
                   basisbit=(g["basisbit"][0] if basis else g["basisbit"][1]).replace("{basis}", str(basis)))
        g = _bytt(g, tok)
        g["seksjoner"] = [(h, sql.replace("@NYE@", f"code IN ({liste})"), mx, *rest) for h, sql, mx, *rest in g["seksjoner"]]
        g["ant_nye"], g["maned"] = len(nye), maned
    else:      # gløgg: antall hentes med egne vilkår (g['tok_sql'] = {token: WHERE-vilkår})
        for navn, vilkår in g["tok_sql"].items():
            tok[navn] = db.execute(f"SELECT count(*) FROM products WHERE buyable=1 AND {vilkår}").fetchone()[0]
        if not tok.get("antall"):
            return None
        g = _bytt(g, tok)
    _kontroller(g)
    return g


def bygg_marked(kode, kat):
    m = MARKED[kode]
    db = sqlite3.connect(f"file:{Path(kat or m['kat']).resolve()}?mode=ro", uri=True)
    bygget = (db.execute("SELECT value FROM meta WHERE key='built_at'").fetchone() or [None])[0]
    dato = dt.date.fromisoformat(bygget[:10]) if bygget else dt.date.today()
    oversikt = []
    gammel = {x["sti"]: x for x in json.loads((ROT / "guider.json").read_text())} if (ROT / "guider.json").exists() else {}
    for g in m["guider"]:
        if g.get("dynamisk"):      # nyhets- og gløggsida: tekst og utvalg fylles fra katalogen og registeret
            sti0 = f"{m['pre']}{g['slug']}/"
            try:
                g = fyll_dynamisk(g, db, m, dato)
            except Exception as ex:      # en feil her skal aldri stoppe de andre guidene i ukekjøringen
                print(f"ADVARSEL: {sti0} kunne ikke fylles ({type(ex).__name__}: {ex})")
                g = None
            if g is None:      # registeret mangler: behold siden og oppføringen som de er
                print(f"ADVARSEL: {sti0} hoppet over (ingen register eller ingen nye viner), beholder forrige side")
                if sti0 in gammel:
                    oversikt.append(gammel[sti0])
                continue
        mg, dbg, datog = m, db, dato
        if g.get("m_over"):      # guide med eget grunnlag (grensesida: svensk katalog på norsk side)
            mg = {**m, **g["m_over"]}
            dbg = sqlite3.connect(f"file:{Path(mg['kat']).resolve()}?mode=ro&immutable=1", uri=True)
            bg = (dbg.execute("SELECT value FROM meta WHERE key='built_at'").fetchone() or [None])[0]
            datog = dt.date.fromisoformat(bg[:10]) if bg else dato
        tak = 8 if len(g["seksjoner"]) == 1 else 6      # 19.12: maks 8 viner per liste, 6 per liste når siden har flere
        data = {s[0]: hent(dbg, mg, s[1], s[2] if (len(s) > 3 and s[3].get("ingen_tak")) else min(s[2], tak), g=g, opt=(s[3] if len(s) > 3 else None)) for s in g["seksjoner"]}
        ut = ROT / m["pre"] / g["slug"] / "index.html"
        ut.parent.mkdir(parents=True, exist_ok=True)
        og = lag_og(g, data, mg, kode)
        ut.write_text(side(g, data, datog, mg, m["guider"], kode, og))
        print("skrev", ut.relative_to(ROT), {k: len(v) for k, v in data.items()})
        oppf = {"marked": kode, "sti": f"{m['pre']}{g['slug']}/", "kort": g["kort"], "tittel": g["tittel"]}
        if g.get("no_slug"):
            oppf["no_sti"] = f"{g['no_slug']}/"
        oversikt.append(oppf)
    return oversikt


# Android-knappen «Hent på Google Play» åpner appen med filteret når den er installert, ellers Play (`intent:`).
# PÅ fra 25.12.2026: 1.5.1 ligger ute på Play i begge (eldre versjoner tar ikke imot adressen).
ANDROID_APPLENKE = True


def androidlenke(g, slug, kode, play):
    from urllib.parse import quote
    a = html.unescape(applenke(g, slug, kode)).removeprefix(", app-argument=https://")
    if not ANDROID_APPLENKE or not a:
        return ""
    pakke = "se.vingpt.app" if kode == "sv" else "no.vingpt.app"
    return ' data-app="' + html.escape(f"intent://{a}#Intent;scheme=vingpt;package={pakke};S.browser_fallback_url={quote(play, safe='')};end") + '"'


def applenke(g, slug, kode):
    """«Åpne i appen» (1.5.1): Safari-banneret gir appen adressen med filteret til guidens FØRSTE liste. Bare det
    appen kan velge selv (type, matkode, pristak, og champagne/cava som søk); sier vilkåret mer enn det (druer,
    smaksskalaer), tas type og pris med. Appens side: VinGPT/App/Guidelenke.swift, delt/tester/guidelenke.json."""
    from urllib.parse import urlencode
    if re.search("nytt-pa|nyheter-pa|new-at|ved-grensen", slug):   # disse har egne steder i appen
        return ""
    if g.get("volum"):      # appen kan ikke velge 3 liter: ingen «Åpne i appen»
        return ""
    sql = g["seksjoner"][0][1]
    p = {}
    if k := re.search(r"category='(\w+)'", sql): p["kategori"] = k.group(1)
    if m := re.search(r"pairings LIKE '%(\w)%'", sql): p["mat"] = m.group(1)
    if t := re.search(r"price <= (\d+)", sql): p["maks"] = t.group(1)
    if d := re.search(r"district='(\w+)'", sql): p["sok"] = d.group(1).lower()
    if g.get("appsok"): p["sok"] = g["appsok"]
    if not p:
        return ""
    sti = {"no": "", "sv": "sv/", "en": "en/"}[kode] + slug
    return ", app-argument=" + html.escape(f"{DOM}/{sti}/?{urlencode(p)}")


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
