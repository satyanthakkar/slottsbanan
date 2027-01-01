# Slottsbanan

Ett golfspel i webbläsaren: alla 18 hål på Slottsbanan i Haninge, från röd tee till koppen, i vädret du väljer. Kameran flyger till bollen, eller så kör du golfbilen dit själv.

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
  - `world.js` himmel, mark, gräs, vatten, träd, slottet
  - `props.js` flaggor, tees, hålskylt
  - `range.js` driving range: 42 utslagsplatser, mål och avståndsskyltar
  - `cart.js` golfbilen
  - `weather.js` väder, himlar, regn, fåglar och änder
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
