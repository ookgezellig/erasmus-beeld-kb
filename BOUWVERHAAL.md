# Het bouwverhaal

Hoe een stenen Erasmus van 2,30 meter in één dag een 3D-model werd, met alle omwegen, schetsen en tussenversies.

Op 24 december 2026 vroeg [Olaf Janssen](https://commons.wikimedia.org/wiki/User:OlafJanssen) van de KB aan Claude, een AI-assistent, om een 3D-model van het standbeeld van Erasmus in Den Haag. Olaf vroeg, fotografeerde en keek kritisch. Claude modelleerde, rekende en tekende. Het model stond de hele dag naast het gesprek open in **Claude 3D Builds**, zodat elke verandering meteen te zien was. Tussen de eerste schets en de verfijnde versie zat ruim zeven uur.

![De negen stappen naast elkaar](beelden/evolutie-overzicht.jpg)

▶ [Bekijk de negen stappen als video](beelden/evolutie-van-het-beeld.mp4)

**Inhoud**

[Vooraf: de voorstudie van Louis Royer](#vooraf-de-voorstudie-van-louis-royer)

1. [Schets](#1-schets)
2. [Eerste CAD-model](#2-eerste-cad-model)
3. [Geboetseerd naar een foto](#3-geboetseerd-naar-een-foto)
4. [Opnieuw beginnen, nu met metingen](#4-opnieuw-beginnen-nu-met-metingen)
5. [Van losse punten naar een puntenwolk](#5-van-losse-punten-naar-een-puntenwolk)
6. [Ruwe scan](#6-ruwe-scan)
7. [Opgeschoonde scan](#7-opgeschoonde-scan)
8. [Gezicht en reliëf](#8-gezicht-en-reliëf)
9. [Verfijning](#9-verfijning)
10. [Bouwtekeningen](#10-bouwtekeningen)
11. [Printbestanden](#11-printbestanden)
12. [De eerste print](#12-de-eerste-print)

Tot slot: [wat is gemeten en wat niet](#wat-is-gemeten-en-wat-niet) en [wat we ervan leerden](#wat-we-ervan-leerden).

## Vooraf: de voorstudie van Louis Royer

Het echte beeld begon niet in steen, maar op papier. Het Rijksmuseum bewaart een [kleine tekening van Louis Royer](https://id.rijksmuseum.nl/200844253) van ongeveer 11 bij 15,5 centimeter, in potlood en rood krijt. Het museum dateert hem rond 1837 en noemt hem een voorstudie voor het beeld dat nu in de KB staat.

![Links de voorstudie, midden het 3D-model recht van voren, rechts de tekening over het model](beelden/voorstudie-model-en-samen.jpg)

De tekening is voor dit project **niet gebruikt**. We kwamen hem pas tegen toen het 3D-model al klaar was. Juist dat maakt de vergelijking leuk. In de rechterafbeelding is de tekening alleen verkleind en verschoven, tot baret en voeten op dezelfde hoogte stonden. Vervormd is er niets.

**Wat hetzelfde bleef.** De houding, de baret, de schouders, de rechterhand voor de borst en de schuine zoom van de mantel vallen bijna lijn op lijn samen. Royer wist al vroeg wat hij wilde.

**Wat veranderde.**

- **De linkerarm** hangt op de tekening omlaag. In steen rust de hand op een boek, dat op een gotische zuil staat.
- **Achter zijn rechterbeen** tekende Royer iets dat op een stapel boeken lijkt. In het beeld is die verdwenen.
- **De mantel** hangt op de tekening open, met twee lange banen aan de voorkant. Het beeld heeft een brede bontkraag en een gordel met een kwastje.
- **De sokkel** is op de tekening hoger, met een geprofileerde rand.

Waarom Royer de zuil toevoegde, weten we niet. Het kan een praktische reden hebben: een stenen arm die vrij omlaag hangt, is kwetsbaar. Dat is onze gok, geen vaststaand feit.

Op [de website](https://ookgezellig.github.io/erasmus-beeld-kb/#voorstudie) kun je de voorstudie, een foto, het 3D-model en de 3D-print over elkaar schuiven.

## 1. Schets

De eerste vraag was simpel: maak een 3D-model van dit standbeeld, met als basis een [categorie op Wikimedia Commons](https://commons.wikimedia.org/wiki/Category:Erasmus_statue_Koninklijke_Bibliotheek). Op sommige foto's daar draagt Erasmus een giraf of een keycord. Die moesten weg: alleen het beeld zelf telt.

Binnen enkele minuten stond er een pop van bollen, buizen en blokken. Mooi was die niet, en dat hoefde ook niet. De pop legde vast hoe Erasmus staat en hoe de verhoudingen liggen: waar de baret eindigt, waar de rechterhand de papierrol vasthoudt, hoe hoog de zuil is waar het boek op rust. Het resultaat is stap 1 in het overzicht hierboven, en als bestand te bekijken: [1-schets.stl](3d-modellen/stadia/1-schets.stl).

## 2. Eerste CAD-model

Daarna bouwde Claude het beeld op uit gewone CAD-vormen: een mantel, een kraag, een baret, een boek op een zuil. CAD is de techniek waarmee ook machineonderdelen worden ontworpen.

![Het eerste CAD-model van vier kanten](beelden/werkbeelden/18-eerste-cad-model-vier-kanten.jpg)

Herkenbaar, maar het bleef een poppetje. Ook met een pluizige kraag en een echt gezicht erbij leek het meer op een schaakstuk dan op het werk van een beeldhouwer.

![Details van een volgende versie, met bontkraag en gezicht](beelden/werkbeelden/19-eerste-cad-model-details.jpg)

Olafs oordeel: het lijkt nog niet heel erg op het beeld op de foto.

## 3. Geboetseerd naar een foto

In de volgende ronde diende één foto van Commons als mal. Claude trok de omtrek over (rood) en tekende daarbinnen een dieptekaart (grijs): licht ligt naar voren, donker ligt dieper. Zo kwamen de plooien, de gordel en de zoom op hun plek.

![Links de overgetrokken omtrek, rechts de dieptekaart](beelden/werkbeelden/20-omtrek-en-plooien-overgetrokken.jpg)

Van voren klopte het nu aardig:

![Links de foto, rechts het geboetseerde model](beelden/werkbeelden/21-foto-en-geboetseerd-model.jpg)

![Het gezicht op de foto en in het geboetseerde model](beelden/werkbeelden/22-gezicht-foto-en-geboetseerd-model.jpg)

Maar draai het model een kwartslag en het valt door de mand. De foto's lieten alleen de voorkant zien, dus de zijkanten, de rug en de diepte waren geraden. Links in dit werkbeeld heeft de mouw helemaal geen plooien meer:

![Het geboetseerde model van drie kanten, in stroken onder elkaar](beelden/werkbeelden/23-geboetseerd-model-opzij.jpg)

De hoogte van het echte beeld werd intussen geschat met een [groepsfoto](https://commons.wikimedia.org/wiki/File:Women_Tech_Storm_2018_-_3.jpg) waarop mensen voor het beeld staan: ongeveer 2,30 meter, met beide sokkels. Het is nog niet nagemeten.

*De foto in de beelden van deze stap is van S.J. de Waard, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0). Zie [BRONNEN.md](BRONNEN.md).*

## 4. Opnieuw beginnen, nu met metingen

Olaf liep naar het beeld en maakte [22 foto's](bronmateriaal/fotos-olaf-janssen), ook van achteren en vanaf een stoel van boven. Daarna filmde hij een [rondje om het beeld](bronmateriaal/video/rondje-om-erasmus.mp4) van anderhalve minuut.

Dat was het keerpunt. Uit de video kwamen honderden losse beelden, die elkaar allemaal een beetje overlappen:

![Overzicht van losse beelden uit de video](beelden/werkbeelden/24-beelden-uit-de-video.jpg)

Met zoveel overlap hoefde de vorm niet meer op het oog geboetseerd te worden, maar kon hij worden **berekend**. Die techniek heet fotogrammetrie. De software zoekt dezelfde plekjes in het steen op verschillende beelden. Daaruit leidt ze af waar de camera stond, en waar die plekjes in de ruimte zitten.

In de tekening hieronder is elke groene stip een videobeeld en elk oranje nummer een foto. Zo is te zien hoe Olaf om het beeld heen liep. Links van boven, rechts schuin van opzij:

![Erasmus als witte puntenwolk, met daaromheen de berekende plaatsen van de camera](beelden/werkbeelden/25-camerastandpunten.jpg)

## 5. Van losse punten naar een puntenwolk

Het eerste resultaat was een ijle wolk van 44.000 punten. Erasmus is er al in te herkennen:

![De losse meetpunten, van twee kanten](beelden/werkbeelden/26-losse-meetpunten-opzij.jpg)

Vervolgens rekende de computer voor elk beeld uit hoe ver ieder stukje steen van de camera af ligt. Links staat telkens de foto. In het midden geeft de kleur aan welke kant het oppervlak op wijst. Rechts staat hetzelfde als grijs reliëf.

![Foto, richting van het oppervlak en reliëf naast elkaar](beelden/werkbeelden/01-foto-richting-relief.jpg)

Alles samen leverde dat 1,1 miljoen punten op.

## 6. Ruwe scan

Van de punten werd een gesloten oppervlak gemaakt. Dat ging niet meteen goed. Rond de baret zaten uitsteeksels, bovenop een gat, en de schouders leken door motten aangevreten:

![Het hoofd in de ruwe scan, van tien kanten](beelden/werkbeelden/27-hoofd-ruwe-scan.jpg)

Dat is geen toeval. Van achteren staat Erasmus in zijn eigen schaduw, en de baret is glad en egaal. De software vindt daar weinig herkenbare plekjes.

## 7. Opgeschoonde scan

Na het opschonen klopte de vorm rondom, ook de rug die eerst verzonnen was:

![De opgeschoonde scan van acht kanten](beelden/werkbeelden/04-opgeschoonde-scan-rondom.jpg)

Het opschonen had een prijs. Met de ruis waren ook de beitelsporen verdwenen: het beeld was, in Olafs woorden, "een beetje te uitgepolijst". Vooral het gezicht was vaag.

![Het hoofd van acht kanten, nog zonder scherpe ogen en mond](beelden/hoofd-voor.jpg)

De baret was lastig, omdat hij glad en egaal is. Daarom is hij opgemeten op foto's van bovenaf, met een raster eroverheen:

![Foto's van de baret met een meetraster](beelden/werkbeelden/28-meetraster-baret.jpg)

## 8. Gezicht en reliëf

Twee dingen brachten de details terug.

**Reliëf uit licht en schaduw.** De scherpste close-ups werden op het model gelegd. Kleine verschillen in helderheid zijn omgezet in kleine hoogteverschillen. Zo kwamen het bont, de haarlokken en de plooien terug.

![Links de foto, midden het gladde model, rechts het reliëf uit de foto](beelden/werkbeelden/07-foto-model-relief.jpg)

**Boetseren naar de foto.** De oogleden, oogbollen, neusgaten en lippen zijn daarna met de hand gevormd, met de close-ups ernaast.

![Het gezicht op de foto's (boven) en in twee rondes van het model](beelden/werkbeelden/08-gezicht-boetseren.jpg)

Er zat een addertje onder het gras. Een donkere vlek in het steen lijkt voor de computer op een schaduw, en dus op een kuil. Daardoor stond de mantel nu vol hobbels die in het echt niet bestaan:

![Het beeld met reliëf, met vlekkerige mantel](beelden/werkbeelden/10-beeld-met-relief-rondom.jpg)

## 9. Verfijning

Op de vraag wat Claude er zelf van vond, kwam een eerlijk rapport: een 8,5 voor de vorm, een 7 voor het gezicht en een 6,5 voor de details. Daarop volgde nog een ronde, onderdeel voor onderdeel.

**Eerst een kaart.** Bont vraagt om een andere aanpak dan gladde stof. Daarom kreeg elk onderdeel een eigen kleur:

![Het beeld met kleuren per onderdeel: baret, kraag, handen, gordel, boek, zuil, zoom](beelden/werkbeelden/32-onderdelenkaart.jpg)

**De mantel.** Links de foto, daarnaast de vlekkerige versie, en rechts drie proeven om de vlekken weg te halen en de plooien te houden:

![Proeven om de mantel van vlekken te ontdoen](beelden/werkbeelden/33-mantel-ontvlekken.jpg)

**De zuil.** De zuil is achthoekig, met op elke kant hetzelfde gotische paneel. De foto's zijn digitaal platgelegd, alsof je er behang vanaf trekt:

![Een paneel van de zuil, platgelegd en met meetraster](beelden/werkbeelden/30-zuil-uitgerold.jpg)

Daarna is één paneel overgetrokken en achtmaal herhaald. De rode lijnen zijn de randen van het nieuwe model, over de foto gelegd als controle:

![De zuil: foto met rode controlelijnen, en het model ernaast](beelden/werkbeelden/31-zuil-overgetrokken.jpg)

**Het boek** ging op dezelfde manier. De losse vinger die meedoet is de linkerwijsvinger, die op het boek rust:

![Het boek: foto met rode controlelijnen, en het model ernaast](beelden/werkbeelden/35-boek-overgetrokken.jpg)

**Boek, hand en haar** werden opgemeten op de close-ups:

![Close-ups van boek, hand en haar met meetraster](beelden/werkbeelden/29-meetraster-boek-hand-haar.jpg)

**De baret** werd eerst weer helemaal glad gemaakt. Op die gladde vorm (rechts) zijn de naden daarna strak getekend:

![De baret: foto, vorige versie en gladde basis](beelden/werkbeelden/34-baret-opnieuw.jpg)

Het resultaat, met links de foto, in het midden de vorige versie en rechts de nieuwe:

![Boek en zuil: foto, vorige versie en verfijnde versie](beelden/werkbeelden/13-voor-en-na-boek-en-zuil.jpg)

![Bont: foto, vorige versie en verfijnde versie](beelden/werkbeelden/14-voor-en-na-bont.jpg)

![Mantel en rug: foto, vorige versie en verfijnde versie](beelden/werkbeelden/17-voor-en-na-mantel-en-rug.jpg)

![Hoofd: foto, vorige versie en verfijnde versie](beelden/werkbeelden/16-voor-en-na-hoofd.jpg)

Hetzelfde hoofd als bij stap 7, na de laatste ronde:

![Het hoofd van acht kanten in de verfijnde versie](beelden/hoofd-na.jpg)

Niet alles is gelukt. Het kwastje aan de gordel is nog rommelig, de rechterhand heeft geen nagels, en het bont van de kraag is grover dan in het echt.

## 10. Bouwtekeningen

Bij een echt bouwwerk komen de tekeningen eerst. Hier was het andersom: Louis Royer maakte het beeld in 1837, en deze tekeningen zijn achteraf uit het 3D-model gehaald. Alle maten volgen uit de geschatte hoogte van 2,30 meter.

![Vier aanzichten en een bovenaanzicht, met maten](beelden/bouwtekeningen/01-aanzichten-met-maten.png)

Met een digitaal beeld kan iets wat met steen niet kan: het in plakken snijden. Bij doorsnede E steekt het boek schuin naar voren, met de hand erop, en bij G is de achthoekige voet van de zuil te zien.

![Het beeld op zeven hoogtes doorgesneden](beelden/bouwtekeningen/02-doorsneden.png)

## 11. Printbestanden

Een beeld van 2,30 meter verkleinen tot 12 centimeter gaat niet vanzelf goed. Voor de prints is daarom een aparte versie gemaakt:

- **Dieper reliëf**, omdat een nozzle van 0,4 mm fijne details anders wegstrijkt
- **Een hogere onderste sokkel** bij het hele beeld, zodat de tekst op de achterkant past
- **Een KB-schildje** aan de voorkant, bij één van de versies
- **Een buste**, waarop het gezicht bij dezelfde printtijd veel groter uitkomt

![De drie printversies met maten](beelden/bouwtekeningen/03-printversies-met-maten.png)

Achterop staat wie het is, wie het maakte, waar het echte beeld te zien is en wanneer de print gemaakt is.

![Het hele beeld met KB-schildje, van voren en van achteren](beelden/kb-schildje-voor-en-achter.jpg)

## 12. De eerste print

Op 29 december 2026, vijf dagen na de eerste schets, stond Erasmus op tafel. Peter Boel, collega bij de KB, had het bestand [erasmus-heel-beeld.stl](3d-modellen/printen/erasmus-heel-beeld.stl) geprint.

![Het beeldje, klaar: een witte Erasmus op een zwarte sokkel. Print en foto: Peter Boel, KB nationale bibliotheek, 29 december 2026](bronmateriaal/print-peter-boel/02-het-beeldje-klaar.jpg)

| | |
|---|---|
| **Printer** | Bambu Lab H2S, met een nozzle van 0,4 mm |
| **Materiaal** | PETG van JAYO, wit voor het beeld en zwart voor de sokkel |
| **Printtijd** | 2,5 uur. Berekend was 2 uur en 7 minuten, maar voor een andere printer en voor PLA |
| **Laagdikte** | 0,2 mm |
| **Vulling** | 15% |
| **Filament** | 36 gram. Berekend was 42 gram, voor PLA |
| **Hoogte** | 12 cm met sokkel. Het witte beeld alleen is ruim 10 cm |

PETG is een plastic dat taaier is dan het gebruikelijke PLA. Frisdrankflessen zijn van een verwant materiaal.

**Laag voor laag.** In de timelapse is te zien hoe het beeldje groeit. Eerst komt de zwarte sokkel, daarna wisselt de printer naar wit.

[![Timelapse van het printen, 26 seconden, zonder geluid. Peter Boel, KB nationale bibliotheek, 29 december 2026](bronmateriaal/print-peter-boel/timelapse-van-het-printen.jpg)](bronmateriaal/print-peter-boel/timelapse-van-het-printen.mp4)

**De hoogte klopt.** Het beeldje is volgens Peter 12 cm hoog, met sokkel. Het bestand is 12,2 cm. De timelapse past daarbij: op ongeveer 609 beeldjes wordt geprint, vermoedelijk één per laag. Bij lagen van 0,2 mm is dat ook 12,2 cm.

**De steunen.** Een printer kan niet in de lucht printen. Onder de mouw en de kin bouwde hij daarom dikke steunen mee, die er na afloop af gaan:

![Het beeldje nog op de printplaat, met de steunen eraan. Print en foto: Peter Boel, KB nationale bibliotheek, 29 december 2026](bronmateriaal/print-peter-boel/01-op-de-printplaat-met-steunen.jpg)

**Wat goed ging.** De houding, de plooien, de bontrand langs de zoom, het boek en de zuil zijn op dit formaat goed te herkennen.

**Wat beter kan.** Onder de mouw en bij de rechterhand zijn ruwe plekjes te zien waar de steunen zaten, en hier en daar hangt een dun draadje plastic. Het gezicht is op deze schaal klein, en in glanzend wit vallen de trekken op de foto grotendeels weg. Op de [buste](3d-modellen/printen/erasmus-buste.stl) is het gezicht veel groter. Die is nog niet geprint.

**Een controle.** Ook voor deze foto is berekend waar de camera stond. De omtrek van het beeldje valt voor ongeveer 99% samen met die van het bestand. Het beeldje heeft dus de vorm die het moest krijgen.

## Wat is gemeten en wat niet

Het model is een goede benadering, geen wetenschappelijke scan.

| Hoe | Wat |
|---|---|
| **Berekend** uit foto's en video | De houding, de verhoudingen, de handen, en de grote vormen en plooien rondom |
| **Afgeleid** uit licht en schaduw | De fijne plooien, de strengen van de gordel en de streken in het bont |
| **Overgetrokken of met de hand gevormd** | Ogen, mond en neusgaten, de haarlokken, en de naden van de baret |
| **Gemodelleerd** | De zuil (één paneel, acht keer herhaald, want de kant tegen de mantel is niet te zien), de details van het boek, het vlechtpatroon van de bontrand en het haar links achter |
| **Geschat** | De absolute hoogte van 2,30 meter |

**Een controle achteraf.** Voor de vergelijking op de website is berekend waar de fotograaf van [deze foto uit 2014](https://commons.wikimedia.org/wiki/File:Wikimedia_Nederland_Nieuwjaarsborrel_2014_in_het_Nationaal_Archief_(21).JPG) stond. Vanaf die plek bekeken valt de omtrek van het model voor 97% samen met die op de foto. Voor de eindversie is die foto niet gebruikt, dus dit is een onafhankelijke controle van de vorm. Over de hoogte in meters zegt hij niets.

## Wat we ervan leerden

1. **Foto's van alle kanten zijn belangrijker dan mooie foto's.** Goede foto's van voren gaven een overtuigende voorkant en een verzonnen achterkant.
2. **Loop een rondje.** Een video van anderhalve minuut leverde meer op dan losse detailfoto's, omdat de beelden elkaar overlappen.
3. **Maak daarnaast close-ups.** De video bepaalde de vorm, de close-ups gaven het beeld zijn huid terug.
4. **Kijk kritisch.** Bijna elke verbetering begon met een opmerking als "het gezicht is nog helemaal niet zo goed" of "te uitgepolijst".
5. **Meet één echte maat.** Eén afstand met een meetlint had de schatting van de hoogte overbodig gemaakt.
