# Slottsbanan

Ett golfspel i webbläsaren: Ängsbanan (9 hål) och Slottsbanan (18 hål) i Haninge, i vädret du väljer, på svenska eller engelska. Kameran flyger till bollen, eller så kör du golfbilen dit själv.

**Spela:** https://satyanthakkar.github.io/slottsbanan/

Ideellt hobbyprojekt utan koppling till Haninge Golfklubb.

## Bygg spelet
Kräver Node 18 eller senare.

    npm install
    npm run build

Resultatet är en enda fil, `index.html`, som fungerar utan nät. Det är den filen som GitHub Pages visar.

## Mappar
- `src/` – spelet (three.js/WebGL)
  - `main.js` spelflöde, kameror, scorekort, bilkörning, karta
  - `core.js` höjddata, kartlager, underlag
  - `world.js` himmel, mark, gräs, vatten, träd
  - `site.js` Årsta slott, flyglar, trädgård och ekonomigård
  - `props.js` flaggor, tees, hålskylt
  - `range.js` driving range: 42 utslagsplatser, mål och avståndsskyltar
  - `hunt.js` teleskophåven och vattnet under ytan
  - `life.js` andra spelare, djur och bilar
  - `bar.js` minibaren i golfbilen
  - `lang.js` engelska texter
  - `cart.js` golfbilen
  - `weather.js` väder, tid på dygnet, himlar, regn, fåglar och änder
  - `quality.js` väljer grafiknivå efter enhet och bildfrekvens
  - `lamps.js` lyktor, strålkastare och annat ljus på kvällen och natten
  - `drone.js` drönaren och dess kameror
  - `golfer.js` golfaren, klubborna, sittställningen
  - `physics.js` klubbor, bollflykt, rull, puttning, caddie
  - `audio.js` ljud, `presets.js` trädformer, `index.html` gränssnitt
- `build/` – färdiga data som spelet läser in
- `verktyg/bana/` – Python: från banguide till kartlager och höjdmodell
- `verktyg/golfare/` – Python/Blender: golfarens kropp, kläder och sving
- `test/` – automatiska provrundor och skärmbilder

Skripten i `verktyg/` och `test/` har sökvägar från min byggmiljö och behöver anpassas.
Banguidens flygbilder ingår inte, eftersom de är upphovsrättsskyddade. De behövs bara om du vill rita om banan.

## Ändra vanliga saker
- Klubbornas längd: `full` i `CLUBS`, `src/physics.js`
- Greenens fart: `MU` i `src/physics.js` (lägre är snabbare)
- Bilens fart: `mx` i `api.drive`, `src/cart.js`

## Källor

- Kartdata © [OpenStreetMaps bidragsgivare](https://www.openstreetmap.org/copyright) (ODbL)
- Banan avritad från Golf i Sveriges banguide, flygfoto och höjddata © Lantmäteriet
- Aktuellt väder från [Open-Meteo](https://open-meteo.com/) (CC BY 4.0), hämtas bara om spelaren väljer det
- three.js och ez-tree (MIT), MakeHuman (CC0), rörelsedata från CMU Motion Capture Database

## Licens

Koden har [MIT-licens](LICENSE). Licensen gäller inte bandata i `build/` (kartlager, höjder, träd och `course.json`) eller spåren i `verktyg/bana/trace.py`, som bygger på källorna ovan och följer deras villkor. Bibliotekens licenser finns i [TREDJEPART.md](TREDJEPART.md).

## Driving range

Rangens läge, form och längd (cirka 250 m) kommer från OpenStreetMap och antalet platser (42) från klubbens uppgifter. Målens lägen är avlästa ur flygfoto. Målens utseende, taket, bollhuset och avståndsskyltarna är uppskattade.

## Ängsbanan

Greener, fairways, bunkrar och vatten är avritade från flygfoton och ligger inom fyra meter från scorekortets längder från röd tee. Övriga tees är placerade efter scorekortets längder.

## Proffsläge

Slås på under Inställningar: längre klubbor, valfri tee och formade slag (draw, fade, höjd, spinn). Klubblängderna är ungefärliga. Landningen räknas med spinn och vinkel: en stinger rullar långt, en wedge med backspinn drar tillbaka. `test/slag/` mäter alla slag på plan mark (lägg `src/physics.js` i mappen och bygg `t.js` med esbuild).

## Greener och puttning

Greenernas stora lutning kommer från banguidens höjdprofiler. De små kullarna och nivåerna är påhittade (samma varje gång), eftersom uppmätta greenkartor saknas. Puttning har tre lägen: Lätt siktar åt dig, Normal visar lutningen med högst tre pilar, Svår visar bara siktet.

## Bollhåv

Nära vatten visas knappen Bollhåv. Koppen rymmer en boll i taget och måste vridas mot bollen. Livet under ytan är påhittat.

## Liv på banan

Andra spelare, greenkeeper, djur, parkerade och passerande bilar är påhittade och kan stängas av under Inställningar. Parkeringarna och vägen ligger där kartan visar.

## Minibar och åska

Välj Kör golfbil under Inställningar. När bilen står still visas knappen Minibar med alkoholfri dryck och mat. Vädret Åska ger skyfall, blixtar och dunder som kommer efter ljudets gångtid.

## Grafik efter enhet

Spelet väljer själv mellan Låg, Mellan, Hög och Max. Telefoner är inställda för iPhone 13 och nyare, datorer får mer, och äldre enheter får mindre. Sedan mäter spelet bildfrekvensen och höjer eller sänker skärpan. Under Inställningar går det att välja nivå själv. All grafikkod kompileras medan laddningsraden går, så att inget läge hackar första gången det öppnas. `test/tryck.py` trycker på alla knappar i alla lägen på fem skärmstorlekar, och `test/gq.py` provar grafikvalet.

## Tid på dygnet och drönare

Under Inställningar väljer du morgon, dag, kväll, natt eller Följ klockan, som räknar ut solens läge i Haninge. Det går att kombinera med alla väder. På natten lyser slottet, lyktorna längs alléerna, parkeringen, uteserveringen, driving rangen, puttinggreenen, teerna och flaggorna. Golfbilen och drönaren har strålkastare. Lampornas placering är påhittad, inte uppmätt. Ljuset ligger i en färdigräknad karta (`lampMap` i `core.js`), så det kostar lika mycket oavsett antal lampor.

Flyg drönare på startsidan ger fem kameror: framåt, bakom drönaren, rakt ned, kretsa runt och en filmtur. Vänster spak styr höjd och sväng, höger spak framåt och åt sidan. Dra på bilden för att vinkla kameran och nyp för att zooma. På dator: W A S D och piltangenterna, C byter kamera, R och F vinklar. Högsta höjd är 120 meter.

## Åk golfbil, slottet, korthålsbanan och puttinggreenen

Åk golfbil på startsidan låter dig köra fritt på golfklubbens område, men inte på greener, i vatten eller utanför klubben. Andra spelares vagnar väntar bredvid greenen.

Slottet, flyglarna, trädgården och ekonomigården är modellerade efter foton på Wikimedia Commons och Haninge kommuns landskaps- och bebyggelseanalys (2020). Inga foton ingår i spelet och måtten är uppskattade.

Korthålsbanan har nio hål (653 m). Klubbens egen korthålsbana finns omnämnd men jag hittade ingen karta, så läget och hålen är ritade för spelet. Puttinggreenen är klubbens övningsgreen vid slottet med nio påhittade puttar.

`verktyg/bana/site.py` arbetar in allt detta i kartfilerna. Den läser resultatet från `coursec.py` och `evening.py` i mappen `presite/`.
