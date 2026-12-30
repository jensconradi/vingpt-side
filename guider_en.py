"""Engelske tekster til de norske guidene (vingpt.no/en/<slug>/, 18.12.2026).

Samme guidedefinisjoner, samme SQL, samme utvalg som de norske sidene (guider.GUIDER_NO) og det norske
polet-katalogen; bare tekstene er engelske. Nøkkelen er den norske sluggen. `sek` har ÉN engelsk overskrift per
norske seksjon, i samme rekkefølge; `faq` har like mange spørsmål som den norske guiden. `{topp:overskrift}` bruker
de ENGELSKE overskriftene, og `[[slug|tekst]]` bruker de NORSKE sluggene (byttes til de engelske ved bygging).
"""

BASIS = "The lists cover Vinmonopolet's core range (basisutvalget), which most stores stock or can order in for you."
BUTIKK = ("How do I know if my store has the wine?",
          "In the VinGPT app you pick your own Vinmonopolet store and see which of the wines are on the shelf there, ranked by rating.")
RAD = "All are from the core range, in 75 cl and with at least 300 ratings, sorted by rating."
INGEN = "Vinmonopolet has no food-pairing code for {x}. The lists here are therefore not based on the shop's own pairing codes, but on grapes and styles often recommended for {x}: "
SLUTT = ", ranked by ratings from thousands of wine lovers. "
NOTE = "The choice of style is a guideline, not a recommendation from Vinmonopolet."

import datetime as _dt
AAR = _dt.date.today().year

EN = {}

EN["vin-til-julemat"] = dict(
    slug="christmas-wine-norway", kort="Wine for Norwegian Christmas food",
    tittel="Christmas wine in Norway: ribbe, pinnekjøtt, cod, turkey",
    beskr="Wine for Norwegian Christmas dinner: ribbe, pinnekjøtt, cod and turkey. The wines Vinmonopolet lists for each dish, ranked by ratings from wine lovers.",
    h1="Wine for Norwegian Christmas food",
    ingress="A Norwegian Christmas table has several main dishes, and the wine should suit the one you are eating: ribbe (roast pork belly with crackling), pinnekjøtt (salted, dried lamb ribs, steamed over birch twigs), cod, or turkey. Vinmonopolet has no category for Christmas. The lists here are based on the wines it says suit each dish (pork, lamb, fish, white meat), ranked by ratings from thousands of wine lovers. Below are the five highest rated for each dish, with a link to the full guide. " + BASIS,
    sek=["Ribbe: red wine under NOK 250", "Pinnekjøtt: red wine under NOK 300", "Cod and fish: white wine under NOK 250",
         "Turkey and white meat: white wine under NOK 250", "Turkey and white meat: red wine under NOK 250"],
    faq=[("Which wine goes with Norwegian Christmas food?",
          "It depends on the dish. Fatty, salty food such as ribbe and pinnekjøtt suits fruit and fresh acidity. Fish suits a fresh, dry white wine. Highest rated right now: {topp:Ribbe: red wine under NOK 250} for ribbe, {topp:Pinnekjøtt: red wine under NOK 300} for pinnekjøtt and {topp:Cod and fish: white wine under NOK 250} for fish. The lists above show more for each dish."),
         ("Which wine goes with lutefisk?",
          "Vinmonopolet has no food-pairing code for lutefisk (dried cod soaked in lye), so there is no list based on its codes. We have a separate guide with wines chosen on grapes and style: [[vin-til-lutefisk|Wine with lutefisk]]. The list for cod and fish above, white wine with fresh acidity, is the closest match in the catalogue."),
         ("What are the lists based on?",
          "Vinmonopolet states which dishes each wine suits. The lists show the wines tagged with the dish's category, from the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-ribbe"] = dict(
    slug="wine-with-ribbe", kort="Wine with ribbe",
    tittel="Wine with ribbe – best rated at Vinmonopolet",
    beskr="Red wine and riesling for ribbe, the Norwegian Christmas pork belly, from Vinmonopolet's core range. White wine with fresh acidity cuts through the fat.",
    h1="Wine with ribbe",
    ingress="Ribbe is the classic Norwegian Christmas dinner: roast pork belly with crackling, usually served with sauerkraut and red cabbage. It is fatty and salty, so it suits a wine with good fruit and fresh acidity. White wine with ribbe may sound odd, but it is a classic choice: a riesling with fresh acidity and perhaps a little sweetness cuts through the fat and meets the sweet-sour sauerkraut and red cabbage. Vinmonopolet has no category for ribbe. The red wines here are the ones it says suit «ribbe and pork» (food code Q in the catalogue). The white wines are chosen on grapes and style: riesling, gewürztraminer, pinot gris and chenin blanc with fresh acidity. Both lists are ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for ribbe under NOK 250", "Riesling and other aromatic white wine for ribbe under NOK 250"],
    faq=[("Which wine goes with ribbe?",
          "Ribbe is fatty and salty, so fruit and fresh acidity lift it. A fruity red with moderate tannins, or a riesling with fresh acidity and perhaps a little sweetness, works for most people. The highest rated right now are {topp:Red wine for ribbe under NOK 250} (red) and {topp:Riesling and other aromatic white wine for ribbe under NOK 250} (white)."),
         ("Can you drink white wine with ribbe?",
          "Yes. White wine is a classic choice. Fresh acidity cuts through the fat and the crisp crackling, and a riesling with a little sweetness suits sauerkraut, red cabbage and medisterkaker (Norwegian pork-sausage patties). Choose riesling, gewürztraminer or pinot gris rather than oaked chardonnay. On German labels «feinherb» or «Kabinett» often means the wine has a little sweetness."),
         ("What are the lists based on?",
          "The red wines are the ones Vinmonopolet tags «ribbe and pork». The white wines are chosen on the grapes riesling, gewürztraminer, pinot gris and chenin blanc with fresh acidity (freshness 7 or higher on Vinmonopolet's 12-point scale), because the shop's food code also includes whites that suit less well, such as oaked chardonnay. All are from the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-pinnekjott"] = dict(
    slug="wine-with-pinnekjott", kort="Wine with pinnekjøtt",
    tittel="Wine with pinnekjøtt – best rated at Vinmonopolet",
    beskr="Red wine for pinnekjøtt, the Norwegian salted, dried lamb ribs: the wines Vinmonopolet lists for lamb, ranked by ratings from thousands of wine lovers.",
    h1="Wine with pinnekjøtt",
    ingress="Pinnekjøtt, salted and dried lamb ribs steamed over birch twigs, is the Christmas dinner of western Norway. It is salty and fatty, usually served with mashed swede and potatoes, and fruit and fresh acidity balance it. Vinmonopolet, the state-owned wine shop and the only place in Norway to buy wine to take home, has one shared food code for «lamb and pinnekjøtt» (F in the catalogue), and that is what the lists here are based on, ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for pinnekjøtt under NOK 200", "Red wine for pinnekjøtt, NOK 200 to 350"],
    faq=[("Which wine goes with pinnekjøtt?",
          "Salty, fatty meat suits a red wine with fresh fruit, good acidity and not too much tannin. Among the wines Vinmonopolet lists for lamb and pinnekjøtt, {topp:Red wine for pinnekjøtt under NOK 200} has the highest rating under NOK 200, and {topp:Red wine for pinnekjøtt, NOK 200 to 350} in the NOK 200 to 350 range."),
         ("What are the lists based on?",
          "Vinmonopolet has no separate category for pinnekjøtt. The lists show the red wines tagged «lamb and pinnekjøtt», from the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-lam"] = dict(
    slug="wine-with-lamb", kort="Wine with lamb",
    tittel="Wine with lamb – best rated at Vinmonopolet",
    beskr="Red wine for lamb: the wines Vinmonopolet itself lists for lamb and pinnekjøtt, ranked by ratings from thousands of wine lovers. Under and over NOK 300.",
    h1="Wine with lamb",
    ingress="Lamb is tender and full of flavour, and suits a red wine with ripe fruit and some structure. Vinmonopolet, the state-owned wine shop and the only place in Norway to buy wine to take home, has one shared food code for «lamb and pinnekjøtt» (F in the catalogue), and that is what the lists here are based on, ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for lamb under NOK 300", "Red wine for lamb, NOK 300 to 500"],
    faq=[("Which wine goes with lamb?",
          "Red wine with ripe fruit and moderate tannins, for example from the Rhône, Rioja or Tuscany, suits most lamb dishes. Among the wines Vinmonopolet lists for lamb, {topp:Red wine for lamb under NOK 300} has the highest rating under NOK 300, and {topp:Red wine for lamb, NOK 300 to 500} between NOK 300 and 500."),
         ("What are the lists based on?",
          "Vinmonopolet states which dishes each wine suits, and has one shared category for lamb and pinnekjøtt. The lists show the red wines with that category, from the core range, in 75 cl and with at least 300 ratings."),
         BUTIKK])

EN["vin-til-torsk-og-fisk"] = dict(
    slug="wine-with-cod-and-fish", kort="Wine with cod and fish",
    tittel="Wine with cod and fish – best rated at Vinmonopolet",
    beskr="White wine and rosé for cod, skrei (winter cod) and other fish: the wines Vinmonopolet lists for fish, ranked by ratings from thousands of wine lovers.",
    h1="Wine with cod and fish",
    ingress="Cod and skrei (the migrating winter cod caught off northern Norway from January to April) have a mild, delicate flavour. Fresh acidity and little tannin suit best. Vinmonopolet has no category for cod; the lists here are based on the wines it says suit «fish» (food code C in the catalogue), ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["White wine for cod and fish under NOK 250", "Rosé for fish under NOK 250"],
    faq=[("Which wine goes with cod?",
          "A fresh, dry white wine such as chardonnay, riesling or sauvignon blanc suits most cod dishes. Among the wines Vinmonopolet lists for fish, {topp:White wine for cod and fish under NOK 250} has the highest rating right now."),
         ("Does red wine go with fish?",
          "Yes, if it is light and low in tannin, like pinot noir. A powerful red can make fish taste metallic."),
         BUTIKK])

EN["bobler-til-nyttarsaften"] = dict(
    slug="new-years-eve-sparkling-wine", kort="Sparkling wine for New Year's Eve",
    tittel="New Year's Eve sparkling wine – best rated at Vinmonopolet",
    beskr="Champagne, crémant, cava and prosecco from Vinmonopolet's core range, ranked by ratings from wine lovers. See which style suits what, and what to serve.",
    h1="Sparkling wine for New Year's Eve",
    ingress="For New Year's Eve the choice is usually between champagne, crémant, cava and prosecco. Champagne has the most depth and suits an aperitif or fish and shellfish. Crémant is French sparkling wine made the same way as champagne, but from other regions. Cava is dry and fresh from Spain, and prosecco is light and fruity, an easy choice as an aperitif. With kransekake (the marzipan ring cake served on New Year's Eve) and dessert, sparkling wine with a little sweetness works best, such as demi-sec, semi seco, Asti and moscato, because a completely dry sparkling wine can taste sour next to something sweet. Vinmonopolet has no category for New Year; the lists here are sparkling wines from the core range, ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Champagne under NOK 600", "Crémant from France", "Cava from Spain", "Prosecco from Italy", "Sparkling wine with sweetness for kransekake and dessert"],
    faq=[("Which champagne has the highest rating in the core range?",
          "Among the champagnes under NOK 600 in the core range, {topp:Champagne under NOK 600} has the highest rating right now. The list above shows more, with price and number of ratings."),
         ("What is the difference between champagne, crémant, cava and prosecco?",
          "Champagne comes from Champagne in France, crémant from other French regions such as Burgundy, Alsace and the Loire, cava from Spain and prosecco from northern Italy. Champagne, crémant and cava are made by the traditional method, where the second fermentation happens in the bottle and the wine rests on its yeast for a while. That usually gives finer, longer-lasting bubbles and notes of bread and nuts. Prosecco is usually made in a tank, which keeps the fresh, fruity aroma of apple and pear. The lists above rank each style by rating."),
         ("Which sparkling wines besides champagne have the highest rating?",
          "In the core range, {topp:Crémant from France} has the highest rating among crémants right now, {topp:Cava from Spain} among cavas and {topp:Prosecco from Italy} among proseccos."),
         ("What do brut, extra dry and demi-sec mean?",
          "They describe how much sugar is added at the end, in grams per litre. Brut nature and extra brut are completely dry, and brut has under 12 grams and is the most common style. Extra dry has 12 to 17 grams and is therefore slightly sweeter than brut, despite the name. Sec has 17 to 32 grams and demi-sec 32 to 50 grams, and tastes noticeably sweet. Prosecco uses the same terms."),
         ("Which sparkling wine goes with kransekake?",
          "Kransekake is sweet, and the marzipan needs a wine with some sweetness to balance it. Choose demi-sec, semi seco, Asti or moscato rather than a completely dry brut, which can taste sour next to something sweet. The highest rated of the sweeter sparkling wines in the core range right now is {topp:Sparkling wine with sweetness for kransekake and dessert}."),
         ("What temperature and glass suit sparkling wine?",
          "Serve sparkling wine well chilled, around 6 to 8 degrees Celsius. That takes a few hours in the fridge, or about half an hour in a bucket of ice and water. A tulip-shaped glass or a narrow white wine glass gives better aroma than a flat coupe, and keeps the bubbles longer."),
         ("Which wine goes with New Year's Eve dinner in Norway?",
          "It depends on what is on the table. Turkey is the most common New Year's Eve dinner in Norway, usually with cream sauce and Waldorf salad; a full white such as chardonnay or a light, fruity red such as pinot noir suits it: [[vin-til-kylling-og-kalkun|Wine with chicken and turkey]]. For lobster and other shellfish, champagne or a fresh white: [[vin-til-skalldyr-og-reker|Wine with shellfish and shrimp]]. For beef tenderloin, a fuller red: [[vin-til-biff-og-storfe|Wine with steak and beef]]. For venison and other game: [[vin-til-elg-og-vilt|Wine with moose and game]]."),
         ("Can I drink sparkling wine with the turkey?",
          "Yes. A dry champagne or crémant has enough acidity for the cream sauce and enough body for the white meat, so it can follow the whole meal. Choose brut rather than the sweeter styles for the main course, and keep a wine with some sweetness for the kransekake."),
         ("Is there alcohol-free sparkling wine?",
          "Yes. We have a separate list of alcohol-free sparkling wines in the core range, ranked by rating: [[alkoholfrie-bobler|Best alcohol-free sparkling wine at Vinmonopolet]]. The bottle size is shown next to each wine, since some are small bottles."),
         BUTIKK])

EN["champagne"] = dict(
    slug="champagne", kort="Best champagne",
    tittel=f"Best champagne at Vinmonopolet {AAR} – top rated",
    beskr="Champagne in Vinmonopolet's core range ranked by wine lovers' ratings, split by price, plus prestige champagne. Brut, vintage and storage explained.",
    h1="Best champagne at Vinmonopolet",
    ingress="The highest rated champagne at Vinmonopolet right now is {topp:Champagne under NOK 400} under NOK 400 and {topp:Champagne from NOK 400 to 500} between NOK 400 and 500. Champagne is sparkling wine from the Champagne region of France, made by the traditional method. Here are the champagnes in Vinmonopolet's core range (the state-owned wine shop's year-round selection), ranked by ratings from thousands of wine lovers and split into three price groups so you can compare within the price range you have in mind. Most are non-vintage brut, the house's standard style; a few are vintage champagne from a single year. The price groups are from the core range (basisutvalget), which most stores stock or can order in for you. The list at the bottom, prestige champagne over NOK 800, comes from other ranges and has to be ordered or is found in selected stores.",
    sek=["Champagne under NOK 400", "Champagne from NOK 400 to 500", "Champagne from NOK 500 to 800", "Prestige champagne"],
    notater={3: "Not in the core range: order them or find them in selected stores. Check stock in the app."},
    faq=[("Which champagne has the highest rating in the core range?",
          "Under NOK 400 the highest rating right now is {topp:Champagne under NOK 400}, between NOK 400 and 500 {topp:Champagne from NOK 400 to 500}, and from NOK 500 to 800 {topp:Champagne from NOK 500 to 800}."),
         ("What is the best champagne at Vinmonopolet?", "It depends on how much you want to spend. Among the champagnes Vinmonopolet stocks all year, {topp:Champagne under NOK 400} has the highest rating under NOK 400 right now, and {topp:Champagne from NOK 500 to 800} the highest from NOK 500 to 800. The lists are updated every week."),
         ("What is the best champagne under NOK 500?", "Under NOK 400 the highest rating right now is {topp:Champagne under NOK 400}, and between NOK 400 and 500 {topp:Champagne from NOK 400 to 500}. Both are in the core range, which most stores stock or can order in."),
         ("Which prestige champagne has the highest rating?",
          "Among the prestige champagnes over NOK 800, {topp:Prestige champagne} has the highest rating right now. These wines are not in the core range: they have to be ordered or are found in selected stores, so check stock in the app before you go."),
         ("What makes a sparkling wine champagne?",
          "The name is protected. Champagne must come from the defined Champagne region in France, be made from the grapes chardonnay, pinot noir and pinot meunier, and get its fizz from a second fermentation in the bottle (the traditional method). Sparkling wine from elsewhere cannot be called champagne, even if it is made the same way."),
         ("What is the difference between vintage and non-vintage champagne?",
          "Non-vintage champagne is a blend of several harvest years, so the house can keep the same style from year to year, and it must age at least 15 months before release. Vintage champagne (millésime) comes from a single harvest year, is made only in good years and must age at least three years. It often has more depth and maturity, and usually costs more."),
         ("What do brut nature, extra brut and brut mean?",
          "They say how much sugar is added at the end, in grams per litre. Brut nature has no added sugar (under 3 grams), extra brut up to 6 grams and brut under 12 grams. Brut is the most common style. Extra dry (12 to 17 grams) and demi-sec (32 to 50 grams) are sweeter. Blanc de blancs means the champagne is made only from white grapes, usually chardonnay."),
         ("How long does champagne keep after opening?",
          "With a sparkling-wine stopper in the fridge it usually keeps for one to three days, but the bubbles fade gradually, so it tastes best the same day. Unopened, non-vintage champagne can be kept for a few years, and vintage champagne longer, ideally dark and cool."),
         ("What are the lists based on?",
          "The price groups show champagne in Vinmonopolet's core range, in 75 cl and with at least 300 ratings, sorted by rating. The prestige list shows champagne over NOK 800 from the order range, the extended range and the special selection, in 75 cl and with at least 1,000 ratings; each cuvée appears only once. Rosé and blanc de blancs champagne have too few wines with enough ratings for lists of their own."),
         BUTIKK])

EN["cremant-cava-prosecco"] = dict(
    slug="cremant-cava-prosecco", kort="Crémant, cava or prosecco",
    tittel="Crémant, cava or prosecco? Best bubbles under NOK 250",
    beskr="What is the difference between crémant, cava and prosecco, and when does each style suit? The top-rated sparkling wines under NOK 250 at Vinmonopolet.",
    h1="Crémant, cava or prosecco? Best sparkling wine under NOK 250",
    ingress="All three are sparkling wine from outside Champagne, but they taste different. Crémant is French and made like champagne, with a full, round taste and often notes of bread. Cava from Spain is dry and fresh, with notes of citrus and minerals. Prosecco from Italy is light and fruity, and is made in a tank. Choose prosecco as an easy aperitif, cava or crémant when you want more structure, and crémant with food such as fish, shellfish and white meat. The lists here are split by style and a price ceiling under NOK 250 (Vinmonopolet is the state-owned wine shop, the only place in Norway to buy wine to take home), ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Crémant under NOK 200", "Cava under NOK 170", "Prosecco under NOK 160", "Rosé sparkling wine under NOK 250"],
    faq=[("What is the difference between crémant, cava and prosecco?",
          "Crémant is made in France outside Champagne, including Burgundy, Alsace, the Loire and the Jura. Cava is made in Spain, mostly in Penedès. Prosecco is made in northern Italy, from the glera grape. Crémant and cava are made by the traditional method, where the second fermentation happens in the bottle. Prosecco is usually made in a tank, which keeps fresh fruit but gives looser, shorter-lived bubbles."),
         ("Which is best as an aperitif?",
          "All three work. Prosecco is light and fruity and suits most people. Cava and crémant have a drier, more structured taste and also suit food. If you want a little sweetness, look for «extra dry» on prosecco and «semi seco» on cava."),
         ("Which crémant, cava and prosecco have the highest rating?",
          "Under NOK 200, {topp:Crémant under NOK 200} has the highest rating among crémants right now. Among cavas under NOK 170, {topp:Cava under NOK 170} is highest, and among proseccos under NOK 160, {topp:Prosecco under NOK 160}."),
         ("Are crémant, cava and prosecco the same as champagne?",
          "No. Champagne is a protected name for sparkling wine from Champagne in France. Crémant is the French term for sparkling wine made the same way in other regions, cava is Spanish and prosecco is Italian."),
         ("What are the lists based on?",
          "The lists show sparkling wine in Vinmonopolet's core range, in 75 cl and with at least 300 ratings, sorted by rating. Crémant means wine with crémant in the name or origin, cava is wine from the Cava area, and prosecco is wine from the Prosecco area or with prosecco in the name. The rosé list collects rosé sparkling wines from all three styles."),
         BUTIKK])

EN["alkoholfri-vin"] = dict(
    slug="alcohol-free-wine", kort="Alcohol-free wine",
    tittel="Best alcohol-free wine at Vinmonopolet – top rated",
    beskr="Alcohol-free sparkling, white and red wine in Vinmonopolet's core range, ranked by ratings from wine lovers. For Dry January and New Year's Eve.",
    h1="Best alcohol-free wine at Vinmonopolet",
    ingress="Alcohol-free wine is ordinary wine with the alcohol removed after fermentation, so it has at most 0.5 percent alcohol by volume. It suits Dry January, New Year's Eve or other occasions when you want something wine-like in the glass without alcohol. Here are the alcohol-free wines in Vinmonopolet's core range (the state-owned wine shop's year-round selection), split into sparkling, white, and red and rosé. Alcohol-free wines have far fewer ratings than ordinary wine, so this guide requires at least 50 ratings per wine, against 300 in the other guides. The ratings are also lower than for ordinary wine, around 3.1 on average here against around 4 for ordinary wine, so compare the wines here with each other and not with ordinary wine. The same wine in several sizes appears only once, preferably in 75 cl. The bottle size is shown next to each wine, since some are small bottles. " + BASIS,
    krav="Last updated {dato}. At least {min} ratings per wine. The bottle size is shown next to each wine.",
    sek=["Alcohol-free sparkling wine", "Alcohol-free white wine", "Alcohol-free red and rosé wine"],
    faq=[("What is alcohol-free wine, and how is it made?",
          "Alcohol-free wine is first made like ordinary wine, by fermenting grapes. The alcohol is then removed, often by distillation under low pressure, which means the wine does not need high temperatures and more of the aroma is kept. What remains has at most 0.5 percent alcohol by volume, and some wines have a small remainder, for example 0.1 to 0.5 percent. Some producers instead blend dealcoholised wine with grape must. Check the label for the exact content."),
         ("Which alcohol-free wine has the highest rating?",
          "Among the alcohol-free sparkling wines, {topp:Alcohol-free sparkling wine} has the highest rating right now, among the white wines {topp:Alcohol-free white wine}, and among the red and rosé wines {topp:Alcohol-free red and rosé wine}. Remember that the numbers are lower than for ordinary wine, see below."),
         ("Which alcohol-free sparkling wines suit New Year's Eve?",
          "Alcohol-free sparkling wines have the highest ratings of the alcohol-free wines here. The highest rated is {topp:Alcohol-free sparkling wine}. Serve them well chilled, in the same glass as ordinary sparkling wine. See all the sparkling wines for New Year's Eve, with alcohol too, in [[bobler-til-nyttarsaften|Sparkling wine for New Year's Eve]]. Many choose alcohol-free in Dry January too, and the list works just as well then."),
         ("Why are the ratings lower than for ordinary wine?",
          "When the alcohol is removed, the wine often loses some body, length and depth, and many people compare with ordinary wine when they rate. That applies especially to red wine, where alcohol and tannins carry much of the style. This is why the alcohol-free wines here average around 3.1, while ordinary wine is around 4. Compare the wines in the list with each other, not with ordinary wine. The number of ratings is also lower, so we include wines from 50 ratings instead of 300."),
         ("What goes with alcohol-free wine, and how cold should it be?",
          "Serve sparkling and white wine well chilled, around 6 to 8 degrees Celsius for sparkling and 8 to 10 for white. Alcohol-free red wine often tastes best lightly chilled, around 14 to 16 degrees. Sparkling wine suits an aperitif, fish and shellfish. White wine such as riesling and muscat suits light dishes, fish, chicken and spicy food, where a little sweetness balances the spice. Alcohol-free red has less body and tannin than ordinary red and suits lighter dishes such as pasta, pizza and chicken."),
         ("How do I know if my store has the wine?",
          "In the VinGPT app you pick your own Vinmonopolet store and switch on Alcohol-free in Advanced search. You then see which alcohol-free wines are on the shelf there, ranked by rating, including those not in this list.")])

EN["alkoholfrie-bobler"] = dict(
    slug="alcohol-free-sparkling-wine-norway", kort="Alcohol-free sparkling wine",
    tittel="Best alcohol-free sparkling wine at Vinmonopolet – top rated",
    beskr="Alcohol-free sparkling wine at Vinmonopolet in Norway, ranked by ratings from wine lovers. For New Year's Eve, Dry January and anyone toasting without alcohol.",
    h1="Best alcohol-free sparkling wine at Vinmonopolet",
    ingress="Alcohol-free sparkling wine is sparkling wine with the alcohol removed, so it has at most 0.5 percent alcohol by volume. It is served like ordinary sparkling wine: cold, in tall glasses, for the toast at midnight or as an aperitif. Here are the alcohol-free sparkling wines in Vinmonopolet's core range (the state-owned wine shop's year-round selection), ranked by ratings from wine lovers. The selection is small and alcohol-free wines have few ratings, so this list includes wines from 25 ratings, against 300 in the ordinary guides. The numbers are also lower than for ordinary wine, so compare the wines here with each other. The same wine in several sizes is listed once, and the bottle size is shown next to each wine.",
    krav="Last updated {dato}. At least {min} ratings per wine. The bottle size is shown next to each wine.",
    sek=["Best rated alcohol-free sparkling wine", "Alcohol-free wine without bubbles"],
    faq=[("Which alcohol-free sparkling wine is best?",
          "The highest rated alcohol-free sparkling wine at Vinmonopolet right now is {topp:Best rated alcohol-free sparkling wine}. The list above is ranked by ratings from wine lovers and is updated every week."),
         ("Is there alcohol-free champagne or prosecco?",
          "Not under those names. Champagne and prosecco are protected names for wines from specific areas, and they are not used on alcohol-free wine. What you find is alcohol-free sparkling wine, often made from familiar grapes such as chardonnay and riesling. For something close to dry champagne, look for \"blanc de blancs\" or \"brut\" on the label. For something fruitier, pick a riesling or a rosé."),
         ("How is alcohol-free sparkling wine made?",
          "It is first made like ordinary wine. The alcohol is then removed, often by distillation under low pressure, so the wine does not need high temperatures and more of the aroma is kept. Finally carbon dioxide is added. The result has at most 0.5 percent alcohol by volume. Check the label for the exact content."),
         ("Is alcohol-free sparkling wine sweet?",
          "Often a little sweeter than ordinary dry sparkling wine, because some sweetness gives body when the alcohol is gone. How sweet varies. Vinmonopolet's page for each wine states the sugar content in grams per litre. Tap the wine in the list to see it."),
         ("How cold should alcohol-free sparkling wine be?",
          "Well chilled, around 6 to 8 degrees Celsius. Put the bottle in the fridge for at least three hours, or half an hour in ice water. Use the same glass as for ordinary sparkling wine."),
         ("What does alcohol-free sparkling wine go with?",
          "As an aperitif and for the toast, and with light food such as shellfish, fish, salads and small dishes. The slightly sweeter ones also suit dessert and spicy food."),
         ("How many bottles do I need for the toast?",
          "A 75 cl bottle gives six small glasses. Some of the wines also come in small 20 cl bottles, which suit a table where only one or two want alcohol-free."),
         ("Why are the ratings lower than for ordinary sparkling wine?",
          "Many people compare with ordinary wine when they rate, and without alcohol the wine loses some body and length. See the whole alcohol-free selection in [[alkoholfri-vin|Best alcohol-free wine at Vinmonopolet]], and sparkling wine with alcohol in [[bobler-til-nyttarsaften|Sparkling wine for New Year's Eve]]."),
         ("How do I know if my store has the wine?",
          "In the VinGPT app you pick your own Vinmonopolet store and switch on Alcohol-free in Advanced search. You then see which alcohol-free wines are in stock there, ranked by rating, including those not in this list.")])

EN["best-vurderte-rodvin-under-200"] = dict(
    slug="best-red-wine-under-200-nok", kort="Red wine under NOK 200",
    tittel="Best red wine under 200 NOK at Vinmonopolet",
    beskr="The six highest-rated red wines under NOK 200 in Vinmonopolet's core range, ranked by ratings from wine lovers. Updated weekly.",
    h1="Best red wine under 200 NOK",
    ingress="The six highest-rated red wines under NOK 200 in Vinmonopolet's core range, ranked by ratings from thousands of ordinary wine lovers. Three from NOK 200 to 500 follow at the end, with a link to the full list. Vinmonopolet is the state-owned wine shop and the only place in Norway where you can buy wine to take home. " + BASIS,
    sek=["Red wine under NOK 200", "Red wine from NOK 200 to 500"],
    faq=[("Which red wine under NOK 200 has the highest rating?",
          "In the core range, {topp:Red wine under NOK 200} has the highest rating right now. The list above shows more."),
         ("Which red wine from NOK 200 to 500 has the highest rating?",
          "In the NOK 200 to 500 band, {topp:Red wine from NOK 200 to 500} has the highest rating right now. The list above shows more."),
         BUTIKK])

EN["best-vurderte-rodvin-under-500"] = dict(
    slug="best-red-wine-under-500-nok", kort="Red wine under NOK 500",
    tittel="Best red wine under 500 NOK at Vinmonopolet",
    beskr="The highest-rated red wines from NOK 200 to 500 in Vinmonopolet's core range, in three price bands. Updated weekly.",
    h1="Best red wine under 500 NOK",
    ingress="For a dinner a little out of the ordinary, or a bottle to give away, there is a lot to choose from between NOK 200 and 500. These are the highest-rated red wines in Vinmonopolet's core range in three price bands: NOK 200 to 300, 300 to 400 and 400 to 500, ranked by ratings from thousands of ordinary wine lovers. Vinmonopolet is the state-owned wine shop and the only place in Norway where you can buy wine to take home. " + BASIS,
    sek=["Red wine from NOK 200 to 300", "Red wine from NOK 300 to 400", "Red wine from NOK 400 to 500"],
    faq=[("Which red wine under NOK 500 has the highest rating?",
          "From NOK 200 to 300, {topp:Red wine from NOK 200 to 300} has the highest rating right now, from NOK 300 to 400 {topp:Red wine from NOK 300 to 400}, and from NOK 400 to 500 {topp:Red wine from NOK 400 to 500}. The lists above show more in each band."),
         ("Is a NOK 400 red wine better than a NOK 200 one?",
          "Not necessarily. Ratings rise with price on average, but the spread between wines in the same band is often wider than the gap between bands, so it pays to look at the rating and not only the price. Above NOK 300 you often pay for longer ageing, well-known regions such as Barolo, Burgundy and Bordeaux, and smaller production."),
         ("What kind of red wine do I get between NOK 200 and 500?",
          "Much of the classic range: ripasso and amarone from Veneto, rioja reserva and gran reserva, chianti classico, barolo and barbaresco, reds from the Rhône and Bordeaux, and pinot noir from Burgundy and the New World. The origin is shown next to each wine."),
         ("What about red wine under NOK 200?",
          "The highest-rated red wines under NOK 200 have their own page: [[best-vurderte-rodvin-under-200|Best red wine under 200 NOK]]."),
         ("What are the lists based on?",
          "The lists show red wine in Vinmonopolet's core range, in 75 cl and with at least 300 ratings, sorted by rating. Wines with fewer ratings are left out, even though they may be good."),
         BUTIKK])

EN["best-vurderte-hvitvin-under-200"] = dict(
    slug="best-white-wine-under-200-nok", kort="White wine under NOK 200",
    tittel="Best white wine under 200 NOK and up to 500 NOK",
    beskr="White wine under NOK 200 and from NOK 200 to 500 in Vinmonopolet's core range, ranked by ratings from wine lovers. Updated weekly.",
    h1="Best white wine under 200 NOK and up to 500 NOK",
    ingress="The white wines under NOK 200 and from NOK 200 to 500 in Vinmonopolet's core range, the six highest rated in each price band, ranked by ratings from thousands of ordinary wine lovers. Vinmonopolet is the state-owned wine shop and the only place in Norway where you can buy wine to take home. " + BASIS,
    sek=["White wine under NOK 200", "White wine from NOK 200 to 500"],
    faq=[("Which white wine under NOK 200 has the highest rating?",
          "In the core range, {topp:White wine under NOK 200} has the highest rating right now. The list above shows more."),
         ("Which white wine from NOK 200 to 500 has the highest rating?",
          "In the NOK 200 to 500 band, {topp:White wine from NOK 200 to 500} has the highest rating right now. The list above shows more."),
         BUTIKK])

EN["best-vurderte-rosevin-under-200"] = dict(
    slug="best-rose-wine-under-200-nok", kort="Rosé under NOK 200",
    tittel="Best rosé wine under 200 NOK and up to 500 NOK",
    beskr="Rosé wine under NOK 200 and from NOK 200 to 500 in Vinmonopolet's core range, ranked by ratings from wine lovers. Updated weekly.",
    h1="Best rosé wine under 200 NOK and up to 500 NOK",
    ingress="Rosé is popular for Easter, spring and summer, and here are the rosé wines under NOK 200 and from NOK 200 to 500 in Vinmonopolet's core range, the six highest rated in each price band, ranked by ratings from thousands of ordinary wine lovers. Vinmonopolet is the state-owned wine shop and the only place in Norway where you can buy wine to take home. " + BASIS,
    sek=["Rosé wine under NOK 200", "Rosé wine from NOK 200 to 500"],
    faq=[("Which rosé wine under NOK 200 has the highest rating?",
          "In the core range, {topp:Rosé wine under NOK 200} has the highest rating right now. The list above shows more."),
         ("Which rosé wine from NOK 200 to 500 has the highest rating?",
          "In the NOK 200 to 500 band, {topp:Rosé wine from NOK 200 to 500} has the highest rating right now. The list above shows more."),
         BUTIKK])

EN["vin-til-laks"] = dict(
    slug="wine-with-salmon", kort="Wine with salmon",
    tittel="Wine with salmon – best rated at Vinmonopolet",
    beskr="White wine, sparkling wine and light red wine for salmon and trout: the wines Vinmonopolet lists for fish, ranked by ratings from thousands of wine lovers.",
    h1="Wine with salmon",
    ingress="Salmon is a rich fish with a mild flavour, and suits fresh white wine, sparkling wine and a light red. Vinmonopolet has no category for salmon; the lists here are based on the wines it says suit «fish» (food code C in the catalogue), ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["White wine for salmon under NOK 200", "Sparkling wine for salmon under NOK 300", "Light red wine for salmon"],
    faq=[("Which wine goes with salmon?",
          "A fresh, dry white wine such as chardonnay or riesling, or sparkling wine. Among the wines Vinmonopolet lists for fish, {topp:White wine for salmon under NOK 200} has the highest rating under NOK 200."),
         ("Can you have red wine with salmon?",
          "Yes, if it is light and low in tannin, like pinot noir. Among the red wines Vinmonopolet lists for fish, {topp:Light red wine for salmon} has the highest rating."),
         BUTIKK])

EN["vin-til-elg-og-vilt"] = dict(
    slug="wine-with-moose-and-game", kort="Wine with moose and game",
    tittel="Wine with moose and game – best rated at Vinmonopolet",
    beskr="Red wine for moose, venison and other game: the wines Vinmonopolet lists for game, ranked by ratings from thousands of wine lovers. Under NOK 500.",
    h1="Wine with moose and game",
    ingress="Moose and deer are lean, strongly flavoured meats. Dark fruit and body suit them. Vinmonopolet states which wines suit large game (H) and small game (G); the lists here are based on both codes, ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for moose and game under NOK 300", "Red wine for moose and game, NOK 300 to 500"],
    faq=[("Which wine goes with moose?",
          "A full-bodied red with dark fruit, for example from the Rhône, Piedmont or Rioja. The highest rating under NOK 300 is {topp:Red wine for moose and game under NOK 300}."),
         ("What are the lists based on?",
          "Vinmonopolet states which dishes each wine suits. The lists show the red wines tagged «large game» or «small game», from the core range, in 75 cl and with at least 300 ratings."),
         BUTIKK])

EN["vin-til-biff-og-storfe"] = dict(
    slug="wine-with-steak-and-beef", kort="Wine with steak and beef",
    tittel="Wine with steak and beef – best rated at Vinmonopolet",
    beskr="Red wine for steak, entrecôte and other beef: the wines Vinmonopolet lists for beef, ranked by ratings from thousands of wine lovers. Under NOK 300.",
    h1="Wine with steak and beef",
    ingress="Steak, entrecôte and tenderloin have plenty of flavour and suit a red wine with body and tannins. Vinmonopolet has no category for steak; the lists here are based on the wines it says suit «beef» (food code E in the catalogue), ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for steak and beef under NOK 200", "Red wine for steak and beef, NOK 200 to 300"],
    faq=[("Which wine goes with steak?",
          "A full-bodied red with ripe fruit and clear tannins, for example from Bordeaux, Rioja or South Africa, suits most steak dishes. Among the wines Vinmonopolet lists for beef, {topp:Red wine for steak and beef under NOK 200} has the highest rating under NOK 200, and {topp:Red wine for steak and beef, NOK 200 to 300} between NOK 200 and 300."),
         ("What are the lists based on?",
          "Vinmonopolet states which dishes each wine suits. The lists show the red wines tagged «beef», from the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-skalldyr-og-reker"] = dict(
    slug="wine-with-shellfish-and-shrimp", kort="Wine with shellfish and shrimp",
    tittel="Wine with shellfish and shrimp – best rated at Vinmonopolet",
    beskr="White wine and sparkling wine for shrimp, crab and lobster: the wines Vinmonopolet lists for shellfish, ranked by ratings from thousands of wine lovers.",
    h1="Wine with shellfish and shrimp",
    ingress="Shrimp, crab and lobster have a sweet, delicate flavour. Fresh acidity and little oak suit best. Vinmonopolet has no category for shrimp; the lists here are based on the wines it says suit «shellfish» (food code B in the catalogue), ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["White wine for shellfish and shrimp under NOK 250", "Sparkling wine for shellfish and shrimp under NOK 400"],
    faq=[("Which wine goes with shrimp?",
          "A fresh, dry white wine, for example sauvignon blanc, albariño or chablis, suits most shellfish. Among the wines Vinmonopolet lists for shellfish, {topp:White wine for shellfish and shrimp under NOK 250} has the highest rating under NOK 250."),
         ("Does sparkling wine go with shellfish?",
          "Yes, acidity and bubbles lift shellfish. Among the sparkling wines Vinmonopolet lists for shellfish, {topp:Sparkling wine for shellfish and shrimp under NOK 400} has the highest rating. If you want champagne, see [[champagne|Best champagne at Vinmonopolet]]."),
         ("What are the lists based on?",
          "Vinmonopolet states which dishes each wine suits. The lists show the wines tagged «shellfish», from the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-kylling-og-kalkun"] = dict(
    slug="wine-with-chicken-and-turkey", kort="Wine with chicken and turkey",
    tittel="Wine with chicken and turkey – best rated at Vinmonopolet",
    beskr="White and red wine for chicken and turkey: the wines Vinmonopolet lists for white meat, ranked by ratings from thousands of wine lovers, under NOK 250.",
    h1="Wine with chicken and turkey",
    ingress="Chicken and turkey have a mild flavour and suit both white wine and light to medium red wine. Vinmonopolet has no category for chicken; the lists here are based on the wines it says suit «white meat» (food code D in the catalogue, which also covers veal), ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for chicken and turkey under NOK 250", "White wine for chicken and turkey under NOK 250"],
    faq=[("Which wine goes with chicken?",
          "A round white wine such as chardonnay, or a light red such as pinot noir, suits most chicken dishes. Among the wines Vinmonopolet lists for white meat, {topp:White wine for chicken and turkey under NOK 250} (white) and {topp:Red wine for chicken and turkey under NOK 250} (red) have the highest ratings under NOK 250."),
         ("Which wine goes with turkey on New Year's Eve?",
          "In Norway the New Year's Eve turkey usually comes with cream sauce, Waldorf salad, Brussels sprouts and lingonberries or rowanberry jelly. The sauce and the trimmings decide the wine. A full white such as chardonnay stands up to the cream sauce. If you prefer red, choose a light, fruity red with soft tannins, such as pinot noir or gamay from Beaujolais, which goes well with the sweet and sharp trimmings. Powerful, tannic reds can drown out the white meat. The lists above show the best rated in both colours."),
         ("Does champagne go with turkey?",
          "Yes. A dry champagne or crémant has enough acidity for the cream sauce and can follow the whole meal. See [[bobler-til-nyttarsaften|Sparkling wine for New Year's Eve]] for the best rated."),
         ("What are the lists based on?",
          "Vinmonopolet states which dishes each wine suits. The food code covers chicken, turkey and other white meat. The lists show the wines with that category, from the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-taco"] = dict(
    slug="wine-with-tacos", kort="Wine with tacos",
    tittel="Wine with tacos – best rated at Vinmonopolet",
    beskr="Fruity red wine, rosé and off-dry riesling for tacos, ranked by ratings from thousands of wine lovers. Chosen on grapes and style, not pairing codes.",
    h1="Wine with tacos",
    ingress="Tacos are spicy and juicy, and a fruity red wine with soft tannins copes best with the spice. Tacos are a Norwegian Friday habit, and Vinmonopolet has no food-pairing code for them. " + "The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for tacos: fruity red wines with medium body and soft tannins, rosé, and riesling with a little residual sweetness" + SLUTT + BASIS,
    sek=["Red wine for tacos under NOK 250", "Rosé for tacos under NOK 250", "Off-dry riesling for tacos under NOK 250"],
    faq=[("Which wine goes with tacos?",
          "Tacos have spice, fat and often some heat. That suits fruity red wine with little tannin, rosé, or a riesling with a little sweetness. The highest rated in the lists are {topp:Red wine for tacos under NOK 250} (red), {topp:Rosé for tacos under NOK 250} (rosé) and {topp:Off-dry riesling for tacos under NOK 250} (white)."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for tacos. The red wines are chosen on taste, with body 5 to 9 and tannin 6 or lower (on Vinmonopolet's own 12-point taste scales, the same taste ranges the sommelier in the app uses for tacos). The rosé is all rosé wines, and the whites are riesling with sweetness 3 or higher. All are in the core range, in 75 cl, with at least 300 ratings, sorted by rating. " + NOTE),
         BUTIKK])

EN["vin-til-pizza"] = dict(
    slug="wine-with-pizza", kort="Wine with pizza",
    tittel="Wine with pizza – best rated at Vinmonopolet",
    beskr="Italian red wine for pizza (sangiovese, barbera, montepulciano and primitivo) from Vinmonopolet's core range, ranked by ratings from wine lovers.",
    h1="Wine with pizza",
    ingress="Pizza has tomato and cheese, and a juicy red wine with fresh acidity keeps up. Vinmonopolet has no food-pairing code for pizza. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for pizza: Italian red wines from grapes such as sangiovese, barbera, montepulciano, nero d'avola and primitivo, with fresh acidity for tomato and cheese" + SLUTT + BASIS,
    sek=["Italian red wine for pizza under NOK 150", "Italian red wine for pizza, NOK 150 to 250"],
    faq=[("Which wine goes with pizza?",
          "Tomato and cheese suit a red wine with fresh acidity and ripe fruit. Italian grapes such as sangiovese (including chianti) and barbera are a common choice. The highest rating under NOK 150 is {topp:Italian red wine for pizza under NOK 150}, and between NOK 150 and 250 {topp:Italian red wine for pizza, NOK 150 to 250}."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for pizza. The lists show Italian red wines made from sangiovese, barbera, montepulciano, nero d'avola or primitivo, with body 5 to 8, freshness 7 or higher and tannin 3 to 8 (on Vinmonopolet's own 12-point taste scales, the same taste ranges the sommelier in the app uses for pizza), in the core range, in 75 cl and with at least 300 ratings, sorted by rating. The choice of grapes is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-sushi"] = dict(
    slug="wine-with-sushi", kort="Wine with sushi",
    tittel="Wine with sushi – best rated at Vinmonopolet",
    beskr="Fresh white wine and sparkling wine for sushi, ranked by ratings from thousands of wine lovers. Chosen on style, not on the shop's own pairing codes.",
    h1="Wine with sushi",
    ingress="Vinmonopolet has no food-pairing code for sushi. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for sushi: fresh, light white wines with low alcohol, and dry sparkling wines" + SLUTT + BASIS,
    sek=["Fresh white wine for sushi under NOK 250", "Sparkling wine for sushi under NOK 300"],
    faq=[("Which wine goes with sushi?",
          "Sushi is mild and delicate, often with soy sauce and wasabi. Fresh acidity, little tannin and little oak suit it. The highest rated are {topp:Fresh white wine for sushi under NOK 250} (white) and {topp:Sparkling wine for sushi under NOK 300} (sparkling)."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for sushi. The white wines have freshness 8 or higher, body 6 or lower and alcohol up to 12.5 percent in the shop's own taste description (on its 12-point taste scales). The sparkling wines have sweetness 2 or lower. All are in the core range, in 75 cl, with at least 300 ratings, sorted by rating. " + NOTE),
         BUTIKK])

EN["vin-til-burger"] = dict(
    slug="wine-with-burger", kort="Wine with burgers",
    tittel="Wine with burgers – best rated at Vinmonopolet",
    beskr="Full-bodied, fruity red wine for burgers, ranked by ratings from thousands of wine lovers. Chosen on grapes and style, not on the shop's pairing codes.",
    h1="Wine with burgers",
    ingress="Burgers have smoke, fat and a seared crust, and a full-bodied, fruity red wine holds its own. Vinmonopolet has no food-pairing code for burgers. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for burgers: full-bodied, fruity red wines from grapes such as zinfandel/primitivo, malbec, syrah/shiraz, cabernet sauvignon and tempranillo" + SLUTT + BASIS,
    sek=["Red wine for burgers under NOK 200", "Red wine for burgers, NOK 200 to 350"],
    faq=[("Which wine goes with burgers?",
          "Grilled meat, cheese and sauce suit a full-bodied red with ripe fruit. The highest rating under NOK 200 is {topp:Red wine for burgers under NOK 200}, and between NOK 200 and 350 {topp:Red wine for burgers, NOK 200 to 350}."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for burgers. The lists show red wines from the grapes zinfandel/primitivo, malbec, syrah/shiraz, cabernet sauvignon and tempranillo with body 8 or higher (on Vinmonopolet's 12-point taste scale, the same taste range the sommelier in the app uses for grilled food), in the core range, in 75 cl and with at least 300 ratings, sorted by rating. The choice of grapes is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-krydret-mat"] = dict(
    slug="wine-with-spicy-food", kort="Wine with Thai and Indian food",
    tittel="Wine with spicy food – best rated at Vinmonopolet",
    beskr="Riesling, gewürztraminer and pinot gris with a little sweetness for Thai, Indian and other spicy food, ranked by ratings from thousands of wine lovers.",
    h1="Wine with spicy food",
    ingress="Spicy food wants fresh acidity and often a little sweetness, and low tannin and alcohol. Vinmonopolet has no food-pairing code for Thai and Indian food. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for Thai and Indian food: aromatic white wines with a little residual sweetness from the grapes riesling, gewürztraminer and pinot gris, which balance chilli and spice" + SLUTT + BASIS,
    sek=["Off-dry white wine for spicy food under NOK 250"],
    faq=[("Which wine goes with Thai and Indian food?",
          "Chilli and spice work best with a wine that has some sweetness, fresh acidity and low alcohol and tannin. Riesling, gewürztraminer and pinot gris are common choices. The highest rated in the list is {topp:Off-dry white wine for spicy food under NOK 250}."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for Thai or Indian food. The list shows white wines from riesling, gewürztraminer or pinot gris with freshness 7 or higher (the taste range the sommelier in the app uses for spicy food) and sweetness 3 or higher, on Vinmonopolet's 12-point taste scales, in the core range, in 75 cl and with at least 300 ratings, sorted by rating. The choice of style is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-tapas"] = dict(
    slug="wine-with-tapas", kort="Wine with tapas",
    tittel="Wine with tapas – best rated at Vinmonopolet",
    beskr="Spanish red wine and cava for tapas, ranked by ratings from thousands of wine lovers. Chosen on country and grapes, not on the shop's own pairing codes.",
    h1="Wine with tapas",
    ingress="Vinmonopolet has no food-pairing code for tapas. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for tapas: Spanish wines, meaning red wine from tempranillo and garnacha, and cava" + SLUTT + BASIS,
    sek=["Spanish red wine for tapas under NOK 200", "Cava and Spanish sparkling wine for tapas under NOK 300"],
    faq=[("Which wine goes with tapas?",
          "Tapas are many small dishes, often with ham, cheese, olives and fried food. Spanish red wine from tempranillo or garnacha and dry cava suit a wide range. The highest rated are {topp:Spanish red wine for tapas under NOK 200} (red) and {topp:Cava and Spanish sparkling wine for tapas under NOK 300} (sparkling)."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for tapas. The lists show Spanish red wines from tempranillo or garnacha and Spanish sparkling wines, in the core range, in 75 cl and with at least 300 ratings, sorted by rating. The choice is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-pasta"] = dict(
    slug="wine-with-pasta", kort="Wine with pasta",
    tittel="Wine with pasta – best rated at Vinmonopolet",
    beskr="Italian red wine for tomato and meat sauce, fresh white wine for fish and herbs, round white wine for cream and pesto. Ranked by ratings from wine lovers.",
    h1="Wine with pasta",
    ingress="The pasta itself has little flavour; it is the sauce that decides the wine. Tomato and meat sauce have plenty of acidity and need a red wine with at least as much freshness and medium body. Pasta with fish, shellfish, lemon or herbs suits a dry, fresh white wine, while cream sauce, carbonara and pesto can take a rounder white wine with more body. Vinmonopolet has no food-pairing code for pasta. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for pasta: Italian red wines with fresh acidity for tomato and meat, fresh white wines for light sauces, and round white wines for cream and pesto" + SLUTT + BASIS,
    sek=["Italian red wine for pasta with tomato and meat sauce under NOK 250", "Fresh white wine for pasta with fish, shellfish and herbs under NOK 250",
         "Round white wine for creamy pasta and pesto under NOK 250"],
    faq=[("Which wine goes with pasta?",
          "Look at the sauce. Tomato and meat: red wine with fresh acidity, for example sangiovese or barbera. Fish, shellfish and herbs: dry, fresh white wine. Cream and pesto: a rounder white wine. The highest rated right now are {topp:Italian red wine for pasta with tomato and meat sauce under NOK 250} (red), {topp:Fresh white wine for pasta with fish, shellfish and herbs under NOK 250} (fresh white) and {topp:Round white wine for creamy pasta and pesto under NOK 250} (round white)."),
         ("Which wine goes with carbonara?",
          "Carbonara is rich and salty, with egg and cured pork. A fresh white wine with some body cuts through the fat without disappearing, and a light, fresh red with little tannin also works. Avoid heavy, oaky wines."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for pasta. The red wines are Italian, made from sangiovese, barbera, montepulciano, nero d'avola, corvina or primitivo, with body 5 to 9 and freshness 7 or higher. The fresh white wines are from grapes such as pinot grigio, vermentino, verdicchio and sauvignon blanc with freshness 7 or higher and body 6 or lower, and the round ones are chardonnay, viognier or pinot blanc with body 6 or higher (all on Vinmonopolet's 12-point taste scales). All are in the core range, in 75 cl and with at least 300 ratings, sorted by rating. The choice is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-ost"] = dict(
    slug="wine-with-cheese", kort="Wine with cheese and cured meats",
    tittel="Wine with cheese and cured meats at Vinmonopolet",
    beskr="Red, white and port wine for cheese, and fresh red wine for cured meats: the wines Vinmonopolet lists for cheese, ranked by ratings from wine lovers.",
    h1="Wine with cheese and cured meats",
    ingress="Cheese and cured meats (spekemat, such as fenalår, the Norwegian cured leg of lamb) are salty and rich, and acidity and fruit clear the palate. Hard, aged cheese suits red wine with structure, while fresh, soft and spiced cheese often suits a fresh white wine better. Blue cheese has a strong, salty taste that gains from something sweet, such as port. Vinmonopolet has its own food code for cheese (L in the catalogue), and the first three lists are based on it. There is no food code for cured meats, so the last list is based on style: red wine with fresh acidity and little tannin, ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for cheese under NOK 300", "White wine for cheese under NOK 250", "Port and other fortified wine for cheese under NOK 400",
         "Fresh red wine for cured meats under NOK 250"],
    faq=[("Which wine goes with cheese?",
          "It depends on the cheese. Hard, aged cheese suits red wine with ripe fruit and moderate tannins, fresh and soft cheese a fresh white wine, and blue cheese something sweet. Among the wines Vinmonopolet lists for cheese, the highest rated are {topp:Red wine for cheese under NOK 300} (red) and {topp:White wine for cheese under NOK 250} (white)."),
         ("What goes with blue cheese?",
          "Blue cheese is salty and strong, and a sweet wine gives a contrast that many people like. Port is the classic combination. Among the fortified wines Vinmonopolet lists for cheese, {topp:Port and other fortified wine for cheese under NOK 400} has the highest rating."),
         ("Which wine goes with cured meats?",
          "Fenalår, cured ham and cured sausage are salty and rich. A red wine with fresh acidity, medium body and little tannin suits them, such as a simple Italian or French red. The highest rated in the list is {topp:Fresh red wine for cured meats under NOK 250}."),
         ("What are the lists based on?",
          "The red, white and fortified wine lists show the wines Vinmonopolet tags «cheese». Vinmonopolet has no food code for cured meats; that list shows red wines with body 4 to 8, freshness 7 or higher and tannin 6 or lower (on its 12-point taste scales, the same taste range the sommelier in the app uses for cured meats). All are in the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

EN["vin-til-farikal"] = dict(
    slug="wine-with-farikal", kort="Wine with fårikål",
    tittel="Wine with fårikål – best rated at Vinmonopolet",
    beskr="Fresh red wine and fresh white wine for fårikål, Norway's lamb and cabbage stew, ranked by ratings from wine lovers. Chosen on grapes and style.",
    h1="Wine with fårikål",
    ingress="Fårikål, the Norwegian national dish, is boiled lamb and cabbage with whole peppercorns and potatoes, traditionally eaten in autumn. The flavour is mild, juicy and a little fatty, and it does not want heavy, tannic wines that drown the cabbage. What suits it is a red wine with good acidity, medium body and soft tannins, for example pinot noir or gamay, or a fresh white wine. Vinmonopolet has no food-pairing code for fårikål. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for fårikål: fresh red wines with medium body and moderate tannins, pinot noir and gamay on their own, and fresh white wines" + SLUTT + "The shop's food code for lamb (F) is not used, because it often brings up full-bodied wines that suit roast lamb better than boiled lamb. " + BASIS,
    sek=["Fresh red wine for fårikål under NOK 250", "Pinot noir and gamay for fårikål under NOK 300", "Fresh white wine for fårikål under NOK 250"],
    faq=[("Which wine goes with fårikål?",
          "A fresh red wine with medium body and soft tannins, or a fresh white wine. Pinot noir and gamay are safe choices. The highest rated right now are {topp:Fresh red wine for fårikål under NOK 250} (red), {topp:Pinot noir and gamay for fårikål under NOK 300} (pinot noir and gamay) and {topp:Fresh white wine for fårikål under NOK 250} (white)."),
         ("Does white wine go with fårikål?",
          "Yes. Fårikål is boiled and mild, not grilled or roasted, so a fresh white wine with good acidity and little oak suits cabbage and boiled meat well. Rich, oaked white wine does less well."),
         ("Why not just choose wines tagged «lamb»?",
          "Vinmonopolet's lamb code collects wines for everything from roast lamb to pinnekjøtt, and the top of those lists is often full-bodied, tannic wines. Fårikål is milder, so the lists here are chosen on freshness, body and tannin (for red wine freshness 8 or higher, body 8 or lower and tannin 7 or lower, on Vinmonopolet's 12-point taste scales). If you are after roast lamb, see [[vin-til-lam|wine with lamb]]."),
         BUTIKK])

EN["vin-til-grillmat"] = dict(
    slug="wine-with-grilled-food", kort="Wine with grilled food",
    tittel="Wine with grilled food – best rated at Vinmonopolet",
    beskr="Full-bodied red wine for grilled beef and lamb, rosé and light white wine for chicken, fish and vegetables. Ranked by ratings from wine lovers.",
    h1="Wine with grilled food",
    ingress="Grilled food is more than steak: smoke and a seared crust give power, while chicken, fish and vegetables on the grill are lighter. Grilled beef and lamb suit a full-bodied red with ripe fruit, white meat and vegetables a fresh white wine or rosé. The lists are split by what is on the grill. The red wines are the ones Vinmonopolet tags «beef» (E) or «lamb» (F) and that have good body. The white wines are tagged «white meat» (D). The shop has no food code for grilled food, and the rosés are chosen on style. All are ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for grilled beef and lamb under NOK 300", "White wine for grilled chicken and vegetables under NOK 250", "Rosé for grilled food under NOK 250"],
    faq=[("Which wine goes with grilled food?",
          "It depends on what is on the grill. Steak, entrecôte and lamb suit a full-bodied red with ripe fruit. Chicken, fish and vegetables work better with white wine or rosé. The highest rated right now are {topp:Red wine for grilled beef and lamb under NOK 300} (red), {topp:White wine for grilled chicken and vegetables under NOK 250} (white) and {topp:Rosé for grilled food under NOK 250} (rosé)."),
         ("Which wine goes with grilled sausages and chops?",
          "Fat and smoke suit a fruity red with soft tannins or a more powerful rosé. See also [[vin-til-svinekjott|wine with pork]], which has its own lists for chops and pulled pork."),
         ("What are the lists based on?",
          "The red wines are tagged «beef» or «lamb» by Vinmonopolet and have body 8 or higher. The white wines are tagged «white meat» with body 5 to 8 and freshness 6 or higher. The rosé has no food code in the list and is chosen on body 5 or higher (all on Vinmonopolet's 12-point taste scales). All are in the core range, in 75 cl and with at least 300 ratings, sorted by rating. The choice is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-svinekjott"] = dict(
    slug="wine-with-pork", kort="Wine with pork",
    tittel="Wine with pork – best rated at Vinmonopolet",
    beskr="Red and white wine for roast pork, chops and pulled pork: the wines Vinmonopolet lists for pork, ranked by ratings from wine lovers, with prices.",
    h1="Wine with pork",
    ingress="Pork is mild and slightly sweet, and suits more than you might think. Roast pork and chops with brown gravy call for a red wine with medium body and soft tannins, pulled pork and BBQ ribs with sweetness and smoke can take fruity, fuller wines, and for crisp crackling and boiled ham a fresh white wine works well. Vinmonopolet has one food code for «ribbe and pork» (Q in the catalogue), and two of the lists are based on it. The pulled pork list is chosen on grapes, since sweet, spicy BBQ sauce needs fruity wines. See also the guide to wine with ribbe for the Christmas table. Ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["Red wine for roast pork and chops under NOK 300", "Fruity red wine for pulled pork and BBQ pork under NOK 250", "White wine for pork under NOK 300"],
    faq=[("Which wine goes with roast pork and chops?",
          "Red wine with medium body, good fruit and soft tannins, for example barbera, pinot noir or a simple Côtes du Rhône. Among the wines Vinmonopolet lists for pork, {topp:Red wine for roast pork and chops under NOK 300} has the highest rating."),
         ("Which wine goes with pulled pork?",
          "Pulled pork has smoke, fat and a sweet, spicy sauce. A fruity, full-bodied red with little tannin holds its own, for example zinfandel, primitivo, grenache or shiraz. The highest rated in the list is {topp:Fruity red wine for pulled pork and BBQ pork under NOK 250}."),
         ("Can you drink white wine with pork?",
          "Yes, especially with pork fillet, boiled ham and dishes with fruit or cream sauce. A round white wine such as chardonnay or pinot gris has enough body. Among the white wines Vinmonopolet lists for pork, {topp:White wine for pork under NOK 300} has the highest rating."),
         ("What are the lists based on?",
          "The red wines for roast pork and the white wines are tagged «ribbe and pork» by Vinmonopolet. The white wines are also from the grapes chardonnay, pinot gris, viognier, chenin blanc, pinot blanc or grüner veltliner. The pulled pork list is chosen on grapes (zinfandel/primitivo, grenache/garnacha, syrah/shiraz and malbec with body 7 or higher on Vinmonopolet's 12-point scale), not on the shop's code. All are in the core range, in 75 cl and with at least 300 ratings."),
         BUTIKK])

EN["vin-til-lutefisk"] = dict(
    slug="wine-with-lutefisk", kort="Wine with lutefisk",
    tittel="Wine with lutefisk – best rated at Vinmonopolet",
    beskr="Dry riesling, chablis and other fresh white wine for lutefisk, and light red wine for bacon and pea purée. Ranked by ratings from wine lovers.",
    h1="Wine with lutefisk",
    ingress="Lutefisk is dried cod soaked in lye, a Norwegian winter tradition: soft, mild fish with a slightly alkaline taste, often served with bacon, pea purée, boiled potatoes, butter or mustard sauce. Traditionally beer and aquavit (akevitt) are drunk with lutefisk, and many choose water. If you want wine, it needs fresh acidity to cut through butter and bacon, little oak and not too much alcohol. Dry riesling and chablis-style white wine are the safest choices. A light red with little tannin can work when the sides are bacon and pea purée. A heavy red with fish, on the other hand, tastes metallic. Vinmonopolet has no food-pairing code for lutefisk. The lists here are therefore not based on the shop's own pairing codes, but on grapes and style often recommended for lutefisk: dry riesling, fresh white wine with little oak, and light red wine with little tannin" + SLUTT + BASIS,
    sek=["Riesling for lutefisk under NOK 300", "Chablis and other fresh white wine for lutefisk under NOK 300", "Light red wine for lutefisk with bacon and pea purée under NOK 300"],
    faq=[("Which wine goes with lutefisk?",
          "A dry, fresh white wine with little oak: riesling (dry or with a hint of sweetness) or chablis. The highest rated right now are {topp:Riesling for lutefisk under NOK 300} (riesling) and {topp:Chablis and other fresh white wine for lutefisk under NOK 300} (other fresh white)."),
         ("Does red wine go with lutefisk?",
          "Only a light one, and preferably when there is plenty of bacon and pea purée on the plate. Pinot noir and gamay with little tannin are the most relevant. A powerful red goes badly with fish. The highest rated in the list is {topp:Light red wine for lutefisk with bacon and pea purée under NOK 300}."),
         ("What do people traditionally drink with lutefisk?",
          "Traditionally beer and aquavit, and many prefer water. Wine is not the usual drink with lutefisk, but a fresh white wine works well for those who want wine with the food."),
         ("What are the lists based on?",
          "Vinmonopolet has no food-pairing code for lutefisk. The riesling list shows riesling with freshness 8 or higher and sweetness 3 or lower. The second shows wines with «Chablis» in the name, and otherwise white wines from chardonnay, grüner veltliner, albariño, pinot blanc or muscadet with freshness 8 or higher and body 6 or lower. The red wines are pinot noir and gamay with body 7 or lower and tannin 6 or lower (all on Vinmonopolet's 12-point taste scales). All are in the core range, in 75 cl and with at least 300 ratings. The choice of style is a guideline, not a recommendation from Vinmonopolet."),
         BUTIKK])

EN["vin-til-vegetar"] = dict(
    slug="wine-with-vegetarian-food", kort="Wine with vegetarian food",
    tittel="Wine with vegetarian food – best rated at Vinmonopolet",
    beskr="White wine, rosé and light red wine for vegetarian food, vegetables and mushrooms: the wines Vinmonopolet lists for vegetables, ranked by ratings.",
    h1="Wine with vegetarian food",
    ingress="Vegetarian food is too varied for one answer: a fresh salad or asparagus risotto wants a light white wine, while a mushroom stew, lentil gratin or root vegetables can take a light to medium red wine with good acidity. The important thing is to avoid a lot of tannin and oak, which make vegetables bitter and flat. Vinmonopolet has a food code for «vegetables» (R in the catalogue), and the white wine and rosé lists are based on it. Few red wines have this code, so the red wines are chosen on grapes and style: light to medium-bodied wines with fresh acidity. All are ranked by ratings from thousands of wine lovers. " + BASIS,
    sek=["White wine for vegetarian food under NOK 250", "Light red wine for mushrooms and root vegetables under NOK 250", "Rosé for vegetarian food and vegetables under NOK 300"],
    faq=[("Which wine goes with vegetarian food?",
          "It depends on the dish. Fresh vegetables, salad and asparagus suit dry, fresh white wine, mushroom stews and root vegetables a light red, and many green dishes go well with rosé. The highest rated right now are {topp:White wine for vegetarian food under NOK 250} (white), {topp:Light red wine for mushrooms and root vegetables under NOK 250} (red) and {topp:Rosé for vegetarian food and vegetables under NOK 300} (rosé)."),
         ("Which wine goes with mushroom stew and risotto?",
          "Mushrooms have an earthy taste that suits pinot noir or a light Italian red such as barbera. Creamy risotto with vegetables suits a fresh, dry white wine."),
         ("What goes with vegetarian dishes with tomato?",
          "Tomato has plenty of acidity, so the wine needs at least as much. A fresh red with little tannin, such as barbera or sangiovese, or a dry, fresh white works well with tomato stews, vegetable lasagne and vegetable pizza."),
         ("What are the lists based on?",
          "The white wines and rosés are tagged «vegetables» by Vinmonopolet. Because few red wines have that tag, the red wines are chosen on grapes (pinot noir, gamay, nebbiolo, sangiovese, barbera and grenache) with body 7 or lower and tannin 6 or lower (on Vinmonopolet's 12-point taste scales). All are in the core range, in 75 cl and with at least 300 ratings, sorted by rating."),
         BUTIKK])

# Nyhets- og gløggsida (19.12.2026): dynamiske guider, tekstene fylles av guider.fyll_dynamisk ({mnd} {aar} {antall} …).
EN["nytt-pa-vinmonopolet"] = dict(
    slug="new-at-vinmonopolet", kort="New at Vinmonopolet",
    tittel="New at Vinmonopolet – {mnd} {aar}",
    beskr="New wines at Vinmonopolet in {mnd} {aar}: the best rated red, white and sparkling wines, ranked by ratings from thousands of wine lovers.",
    h1="New at Vinmonopolet – {mnd} {aar}",
    ogsub="New wines, top rated first",
    vindutekst=("this month", "the last 30 days"),
    basisbit=("{basis} of them are in the core range, which most stores stock.",
              "None of them are in the core range: new wines mostly arrive in the extended, special or order range."),
    kilde="The wines on this page are new in Vinmonopolet's product range {vindu}. The range is shown next to each wine: the core range is stocked by most stores, the other ranges by selected stores or ordered in to your store.",
    ingress="{antall} new wines {vindu}: that is how many have appeared as buyable in Vinmonopolet's product range since {fra} (updated {til}). {godt} of them are in 75 cl with at least 300 ratings and are on the lists below, split into red, white and sparkling and ranked by ratings from thousands of wine lovers. {basisbit} New wines with few ratings join the lists as more people rate them. The page is updated every week and always has the same address; when a new month starts, the lists start over. Vinmonopolet is the Norwegian state-owned wine shop, the only place in Norway to buy wine to take home.",
    tilapp="In the app you see what is new in your store →",
    boks_h="See what is new in your store",
    boks_p="The lists cover Vinmonopolet's whole product range. In the VinGPT app you pick your own Vinmonopolet store and see what is new on the shelf there, ranked by rating. You can also ask the sommelier, for example «red wine for lamb under NOK 300». The app's interface is in Norwegian.",
    sek=["New red wines", "New white wines", "New sparkling wines", "New in the core range"],
    faq=[("What is new at Vinmonopolet in {mnd}?",
          "{antall} new wines have arrived {vindu}. The highest rated of the new red wines right now is {topp:New red wines}, and among the white wines {topp:New white wines}. The lists above show more, with price, range and number of ratings."),
         ("How do you know what is new?",
          "VinGPT compares Vinmonopolet's product range from week to week. A wine counts as new in the week it first appears as buyable, and stays new until the end of the month. The date is the weekly update, not the wine's launch date, so a wine may have been out a few days before it appears here."),
         ("How often is the page updated?",
          "Every week, after the catalogue has been updated. The address stays the same, and the heading follows the month. When a new month begins, the lists start over."),
         ("What do the extended, special and order ranges mean?",
          "The core range (basisutvalget) is the wines most Vinmonopolet stores have on the shelf or can order. The other ranges are smaller and vary from store to store: the extended and special ranges are stocked by selected stores, and the order range is ordered in to your store. Most new wines arrive in these ranges, so always check whether your store has the wine."),
         ("Why are not all the new wines included?",
          "The lists only include wines in 75 cl that at least 300 people have rated, so the rating can be trusted. New wines often have few ratings and join the lists once enough people have rated them."),
         ("How do I see what is new in my store?",
          "In the VinGPT app you pick your own Vinmonopolet store and see what is new on the shelf there, ranked by rating.")])

EN["glogg"] = dict(
    slug="mulled-wine-gloegg", kort="Mulled wine (gløgg) at Vinmonopolet",
    tittel="Mulled wine (gløgg) at Vinmonopolet – ready-made and DIY",
    beskr="Ready-made gløgg at Vinmonopolet with price and range, and the best rated red wines for making mulled wine yourself. A simple recipe and common questions.",
    h1="Mulled wine (gløgg) from Vinmonopolet",
    krav="Last updated {dato}. Ready-made gløgg is shown without a ratings requirement. The red wines have at least {min} ratings and are in 75 cl.",
    boks_h="Check what's on the shelf in your store",
    boks_p="The lists cover Vinmonopolet's range. In the VinGPT app you pick your own Vinmonopolet store and see the wines on the shelf there, ranked by rating. You can also ask the sommelier, for example «red wine for lamb under NOK 300». The app's interface is in Norwegian.",
    ogsub="Red wine for mulled wine, top rated",
    kilde="The gløgg on this page is from Vinmonopolet's product range. The red wines for making mulled wine are from the core range (basisutvalget): the wines the state-owned wine shop stocks all year, which you can buy in store or order in to your store.",
    ingress="Gløgg is the Norwegian name for mulled wine: warm, spiced wine, and December is its season. There are two things here: the ready-made gløgg Vinmonopolet has in its range, and the red wines that suit making it yourself. Vinmonopolet has {antall} ready-made gløgg products, {best} of them in the order range, which you order in to your store. Ready-made gløgg has too few ratings to rank, so it is sorted by range and then price, and a rating is shown only when a product has at least 300. The red wines for making your own are ranked by ratings from thousands of wine lovers. Vinmonopolet is the only place in Norway where you can buy wine to take home.",
    oppskrift=("How to make mulled wine yourself",
               ["For six to eight small cups: slowly warm a bottle (75 cl) of fruity red wine in a pot with a cinnamon stick, four or five whole cloves, a few cardamom pods, a slice of fresh ginger and a couple of strips of orange peel. Add 50 to 100 grams of sugar or honey, to taste and depending on how sweet the wine already is.",
                "Let it steep on low heat for 20 to 30 minutes without boiling, strain out the spices and serve warm in small cups, perhaps with raisins and chopped almonds. The spices give much of the flavour, so the wine does not need to be expensive: choose a fruity, soft red wine with little tannin, like those in the list above."]),
    sek=["Ready-made gløgg on wine", "Ready-made fortified-wine gløgg", "Red wine for making mulled wine yourself"],
    notater={0: "Not rated: most have too few ratings. Sorted by range, then price.",
             1: "Made on fortified wine and stronger than gløgg on wine. Sorted by range, then price.",
             2: "Fruity, soft red wines with little tannin and medium body, up to NOK 200, from the core range."},
    faq=[("Which wine is best for mulled wine?",
          "A fruity, soft red wine with little tannin and medium body. The spices and sugar give much of the flavour, and tannins can taste harsh in a hot drink, so the wine does not need to be expensive. The highest rated in the list above is {topp:Red wine for making mulled wine yourself}."),
         ("Does Vinmonopolet sell ready-made gløgg?",
          "Yes, {antall} products right now: gløgg on wine and fortified-wine gløgg. {best} of them are in the order range, so you order them in to your store instead of finding them on the shelf. Price and range are shown next to each product in the lists above."),
         ("Is ready-made gløgg rated?",
          "Hardly. Most ready-made gløgg has too few ratings for an average to mean anything, so the lists are sorted by range and price. We show a rating only for products that at least 300 people have rated."),
         ("What is the difference between gløgg on wine and fortified-wine gløgg?",
          "Gløgg on wine is made on ordinary wine; fortified-wine gløgg is made on fortified wine and often has around 15 percent alcohol. The alcohol percentage and bottle size are shown next to each product."),
         ("How do I make mulled wine from red wine?",
          "Slowly warm a bottle of fruity red wine with cinnamon, cloves, cardamom, ginger, orange peel and a little sugar for 20 to 30 minutes without boiling, strain out the spices and serve warm. The full recipe is above the lists."),
         ("Is there alcohol-free gløgg at Vinmonopolet?",
          "Alcohol-free gløgg is sold in ordinary grocery stores, not at Vinmonopolet. Vinmonopolet has alcohol-free wine but no ready-made alcohol-free gløgg. See the alcohol-free wine here: [[alkoholfri-vin|Best alcohol-free wine at Vinmonopolet]]."),
         BUTIKK])


# --- Box wine, amarone/ripasso and barolo (29.12.2026) ---
ORDER = "These are not in the core range: they must be ordered or are stocked in selected stores. Check stock in the app."

EN["beste-pappvin"] = dict(
    slug="best-box-wine-norway", kort="Best box wine",
    tittel=f"Best box wine at Vinmonopolet {AAR} – top rated",
    beskr="Box wine (bag-in-box) in Vinmonopolet's core range, ranked by ratings from thousands of wine lovers: red, white and rosé in 3-litre boxes, split by price.",
    h1="Best box wine at Vinmonopolet",
    ingress="The highest-rated box wine at Vinmonopolet right now is {topp:Red box wine under NOK 450} among reds under NOK 450 and {topp:White box wine} among whites. Box wine (bag-in-box, called pappvin in Norwegian) is wine in a sealed bag inside a carton, usually 3 litres, which equals four standard bottles. These are the box wines in Vinmonopolet's core range, ranked by ratings from thousands of wine lovers. The price shown is for the whole box. " + BASIS,
    kilde="All wines on this page are 3-litre box wines from Vinmonopolet's core range (basisutvalget): the wines the state-owned wine shop stocks all year, which you can buy in store or order to your store.",
    krav="Last updated {dato}. At least {min} ratings per wine. All are 3-litre box wines, and the price is for the whole box.",
    sek=["Red box wine under NOK 450", "Red box wine, NOK 450 to 600", "White box wine", "Rosé box wine"],
    faq=[("What is the best box wine at Vinmonopolet?",
          "It depends on the type. In the core range, {topp:Red box wine under NOK 450} has the highest rating among reds under NOK 450 right now, {topp:Red box wine, NOK 450 to 600} among reds from NOK 450 to 600, {topp:White box wine} among whites and {topp:Rosé box wine} among rosés. The lists are updated every week."),
         ("How long does box wine keep after opening?",
          "Usually four to six weeks. The bag inside collapses as you pour, so no air reaches the wine. An opened bottle keeps for a few days by comparison. Keep white and rosé in the fridge once opened; red can stand somewhere cool."),
         ("How long can an unopened box be stored?",
          "Box wine is made to be drunk young and is not suited to cellaring. The bag lets a little oxygen through over time, so the wine is best within about a year of filling. The filling date or best-before date is usually printed on the box."),
         ("How much wine is in a box?",
          "Most are 3 litres, the same as four 75 cl bottles. A few come in 1.5 and 2 litres. The lists here show only 3-litre boxes so the prices can be compared."),
         ("Is box wine worse than bottled wine?",
          "Not necessarily. The packaging says nothing about what is inside, and several wines are sold in both bottle and box. But box wine is almost always wine meant to be drunk young, and the most expensive and age-worthy wines only come in bottles. The ratings in the lists are for the wine, not the packaging."),
         ("What are the lists based on?",
          "The lists show red, white and rosé wine in 3-litre boxes in Vinmonopolet's core range, with at least 300 ratings, sorted by rating. Wines with fewer ratings are left out, even though they may be good."),
         BUTIKK])

EN["amarone-og-ripasso"] = dict(
    slug="amarone-and-ripasso", kort="Amarone and ripasso",
    tittel=f"Best amarone and ripasso at Vinmonopolet {AAR} – top rated",
    beskr="Amarone and ripasso at Vinmonopolet in Norway, ranked by ratings from thousands of wine lovers. With the difference explained, food matches and serving advice.",
    h1="Best amarone and ripasso at Vinmonopolet",
    ingress="The highest-rated amarone in Vinmonopolet's core range right now is {topp:Amarone under NOK 500}, and the highest-rated ripasso is {topp:Ripasso under NOK 300}. Amarone is a powerful, dry red wine from Valpolicella in Veneto, made from grapes that are dried for several months before pressing. Ripasso comes from the same area and is a lower-priced relative: ordinary valpolicella fermented a second time on the grape skins left from the amarone. Both are ranked here by ratings from thousands of wine lovers. The first two lists are from the core range, which most stores stock or can order in. The last one is drawn from other ranges.",
    kilde="The wines on this page are from Vinmonopolet's core range (basisutvalget): the wines the state-owned wine shop stocks all year. The last list is from the order and supplementary ranges, as stated at the list.",
    sek=["Amarone under NOK 500", "Ripasso under NOK 300", "More amarone under NOK 500"],
    notater={2: ORDER},
    faq=[("What is the best amarone at Vinmonopolet?",
          "Among the amarones Vinmonopolet stocks all year, {topp:Amarone under NOK 500} has the highest rating under NOK 500 right now. Including the order and supplementary ranges, {topp:More amarone under NOK 500} has the highest rating. The lists are updated every week."),
         ("What is the difference between amarone and ripasso?",
          "Both come from Valpolicella and are made from the grapes corvina, corvinone and rondinella. For amarone the grapes are dried for three to four months, losing about a third of their weight so the juice becomes concentrated. The wine is full-bodied and dry, often 15 to 16 percent alcohol, with flavours of dried fruit, cherry and chocolate. Ripasso is ordinary valpolicella that ferments a second time on the skins left from the amarone. It gains more body than plain valpolicella but is lighter and costs less than amarone."),
         ("Which ripasso has the highest rating?",
          "Among the ripassos in the core range under NOK 300, {topp:Ripasso under NOK 300} has the highest rating right now."),
         ("What food goes with amarone?",
          "Rich food: game, slow-cooked beef, stews and aged cheeses such as parmesan. Amarone has a lot of body and alcohol and can overpower light food. Ripasso is more versatile and suits pasta with meat sauce, pizza, lamb and grilled food. See also [[vin-til-elg-og-vilt|Wine with moose and game]] and [[vin-til-biff-og-storfe|Wine with steak and beef]]."),
         ("How should amarone be served?",
          "Slightly below room temperature, 16 to 18 °C. Any warmer and the alcohol becomes more noticeable. Young amarone benefits from an hour in a decanter. Good amarone can age for ten years or more, but most in this price range are ready to drink now."),
         ("What does appassimento mean?",
          "It is the Italian term for the method of drying the grapes before pressing. Amarone is the best-known wine made this way, but the method is also used elsewhere in Italy, often for lower-priced reds with plenty of fruit and a little sweetness."),
         ("What are the lists based on?",
          "The lists show red wines with amarone or ripasso in the name, in 75 cl and with at least 300 ratings, sorted by rating. The first two are from the core range. The last shows amarone from the order and supplementary ranges; each wine appears only once."),
         BUTIKK])

EN["barolo"] = dict(
    slug="barolo", kort="Barolo and nebbiolo",
    tittel=f"Best barolo at Vinmonopolet {AAR} – top rated",
    beskr="Barolo, barbaresco and Langhe Nebbiolo at Vinmonopolet in Norway, ranked by ratings from thousands of wine lovers. With the differences, food matches and serving advice.",
    h1="Best barolo at Vinmonopolet",
    ingress="The highest-rated barolo in Vinmonopolet's core range right now is {topp:Barolo under NOK 500}. Barolo is red wine from Piedmont in northern Italy, made only from the nebbiolo grape. It is pale in colour but high in tannin and acidity, with aromas of cherry, roses and tar. Barbaresco is the neighbour, made from the same grape and often a little softer. Langhe Nebbiolo is the lower-priced version from the same area and can be drunk younger. All three are ranked here by ratings from thousands of wine lovers. The first two lists are from the core range, which most stores stock or can order in. The last one is drawn from other ranges.",
    kilde="The wines on this page are from Vinmonopolet's core range (basisutvalget): the wines the state-owned wine shop stocks all year. The last list is from the order and supplementary ranges, as stated at the list.",
    sek=["Barolo under NOK 500", "Barbaresco and Langhe Nebbiolo under NOK 500", "More barolo under NOK 500"],
    notater={2: ORDER},
    faq=[("What is the best barolo at Vinmonopolet?",
          "Among the barolos Vinmonopolet stocks all year, {topp:Barolo under NOK 500} has the highest rating under NOK 500 right now. Including the order and supplementary ranges, {topp:More barolo under NOK 500} has the highest rating. The lists are updated every week."),
         ("What is the difference between barolo, barbaresco and Langhe Nebbiolo?",
          "All are made from nebbiolo in Piedmont. Barolo must be aged for at least 38 months before sale, 18 of them in wood, and is usually the most powerful. Barbaresco comes from a smaller area nearby, must be aged for at least 26 months and is often a little softer and ready earlier. Langhe Nebbiolo has no long ageing rules, is often made from younger vines or grapes outside the two areas, and costs less and can be drunk sooner. The highest rated of these right now is {topp:Barbaresco and Langhe Nebbiolo under NOK 500}."),
         ("What food goes with barolo?",
          "Rich, fatty food that stands up to the tannins: slow-cooked beef, game, mushroom risotto, truffle and aged cheeses. See also [[vin-til-elg-og-vilt|Wine with moose and game]] and [[vin-til-biff-og-storfe|Wine with steak and beef]]."),
         ("How should barolo be served?",
          "At 16 to 18 °C, in large glasses. Young barolo is firm and benefits from one to two hours in a decanter. The tannins soften with age, and many barolos are at their best eight to twenty years after the vintage. Langhe Nebbiolo can be drunk straight away."),
         ("Why is barolo so pale in colour?",
          "Nebbiolo has thin skins with little pigment, so the wine is pale red and soon takes on an orange tinge. The colour says little about the power: barolo has more tannin and acidity than most dark red wines."),
         ("What are the lists based on?",
          "The lists show red wines with barolo, barbaresco or nebbiolo in the name, in 75 cl and with at least 300 ratings, sorted by rating. The first two are from the core range. The last shows barolo from the order and supplementary ranges; each wine appears only once."),
         BUTIKK])


# --- Higher price band (25.12.2026): same table as the Norwegian guides (guider.PREMIUM_NO) ---
PREMIUM_EN_SPM = {"cremant-cava-prosecco": "Is there a more expensive crémant?",
                  "vin-til-ost": "What if I want to spend more on wine for cured meats?"}


def legg_til_premium(guider_no_før, tabell, pris, overskrift):
    """Kalles fra guider.py FØR de norske listene utvides: guider_no_før gir indeksen til grunnlista."""
    for g in guider_no_før:
        if g["slug"] not in tabell:
            continue
        e, nye = EN[g["slug"]], []
        for h, hi, *_ in tabell[g["slug"]]:
            i = next(i for i, s in enumerate(g["seksjoner"]) if s[0] == h)
            _, lo = pris(g["seksjoner"][i][1])
            nye.append((e["sek"][i], overskrift(e["sek"][i], lo, hi, "to")))
        sek = list(e["sek"])
        for grunn, ny in nye:
            sek.insert(sek.index(grunn) + 1, ny)      # rett etter grunnlista, som på den norske siden
        e["sek"], nye = sek, [ny for _, ny in nye]
        kort = e["kort"][0].lower() + e["kort"][1:]
        spm = PREMIUM_EN_SPM.get(g["slug"], f"What if I want to spend more on {kort}?")
        svar = " ".join(f"In the list «{h}», {{topp:{h}}} is the highest rated right now." for h in nye) + " These wines are also from the core range."
        e["faq"] = list(e["faq"])
        e["faq"].insert(len(e["faq"]) - 1, (spm, svar))
