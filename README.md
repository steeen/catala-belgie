# Belgische wetgeving in Catala

Experimenten om Belgische wetgeving om te zetten naar
[Catala](https://catala-lang.org), de programmeertaal van Inria voor het
coderen van wetteksten. Waar het kan, volgt elk bestand een voorbeeld uit
[CatalaLang/catala-examples](https://github.com/CatalaLang/catala-examples),
zodat de Franse en de Belgische regeling naast elkaar gelegd kunnen worden.

> **Status: proof of concept.** De modellen zijn bewust klein afgebakend en
> niet nagelezen door een fiscalist of notaris. Gebruik ze niet voor
> echte berekeningen of juridisch advies.

## Inhoud

| Module | Wetgeving | Franse tegenhanger | Tests |
|---|---|---|---|
| [`src/personenbelasting_2026.catala_en`](src/personenbelasting_2026.catala_en) | WIB 92 art. 87–88 en 130–134: federale basisbelasting voor alleenstaanden en gehuwden (huwelijksquotiënt, gemeenschappelijke aanslag), met kinderen ten laste en terugbetaalbaar belastingkrediet, inkomstenjaar 2026 / aanslagjaar 2027 | `impot_revenu` | [6](tests/test_personenbelasting_2026.catala_en) + [14 kinderen](tests/test_kinderen_ten_laste.catala_en) + [10 eigenschappen](tests/eigenschappen_personenbelasting.catala_en) + [14 gehuwden](tests/test_gemeenschappelijke_aanslag.catala_en) + [5 eigenschappen gehuwden](tests/eigenschappen_gemeenschappelijke_aanslag.catala_en) |
| [`src/gezin_netto.catala_en`](src/gezin_netto.catala_en) | Personenbelasting en Groeipakket samen: beschikbaar inkomen van een gezin (alleenstaande ouder of koppel) | — | [6](tests/test_gezin_netto.catala_en) + [1 eigenschap](tests/eigenschappen_gezin_netto.catala_en) |
| [`src/aanvullende_belastingen.catala_en`](src/aanvullende_belastingen.catala_en) | Art. 5/1, 5/2 en 81quater Bijzondere Financieringswet en art. 465–469 WIB 92: gewestelijke opcentiemen (Vlaams Gewest) en aanvullende gemeentebelasting | — | [1](tests/test_aanvullende_belastingen.catala_en) + [1 eigenschap](tests/test_aanvullende_belastingen.catala_en) |
| [`src/erfrecht_reserve.catala_en`](src/erfrecht_reserve.catala_en) | BW Boek 4 art. 4.145–4.148: voorbehouden erfdeel (reserve) | `droit_successions` | [4](tests/test_erfrecht_reserve.catala_en) + [4 eigenschappen](tests/eigenschappen_erfrecht.catala_en) |
| [`src/groeipakket.catala_en`](src/groeipakket.catala_en) | Groeipakketdecreet van 2018, art. 4–22/1: Vlaamse gezinsbijslagen (startbedrag, basisbedrag, zorgtoeslagen, sociale toeslag, universele participatietoeslagen) | `allocations_familiales` | [10](tests/test_groeipakket.catala_en) + [5 eigenschappen](tests/eigenschappen_groeipakket.catala_en) |

De mappen volgen de aanbevolen projectstructuur uit het
[Catala Book](https://book.catala-lang.org/en/3-1-directory-config.html):
wetgeving in `src/` (elk bestand een Catala-module), tests apart in `tests/`,
en een `clerk.toml` die beide samenbrengt.

### Afbakening

- **Personenbelasting:** een belastingplichtige die alleen wordt belast,
  met of zonder kinderen ten laste. Het vertrekpunt is het belastbaar
  inkomen. Wel in het model: de toeslagen voor kinderen (art. 132, 1°–6°,
  ook gehandicapte kinderen en kinderen jonger dan drie), de toeslag en de
  bijkomende toeslag voor alleenstaande ouders (art. 133), het
  terugbetaalbaar belastingkrediet (art. 134 §3, maximaal 550 euro per kind)
  en het minimale krediet van 425 euro bij leeflonen (art. 41 van de wet
  van 15 juli 2026). Niet in het model: co-ouderschap (art. 132bis), andere
  personen ten laste en belastingverminderingen. De gewestelijke opcentiemen
  en de gemeentebelasting zitten in een aparte module (zie hieronder). Alle bedragen zijn nagekeken in de geïndexeerde tekst
  van het WIB 92 voor inkomsten 2026 op FisconetPlus en in het Belgisch
  Staatsblad.
- **Gemeenschappelijke aanslag:** twee echtgenoten of wettelijk
  samenwonenden, met per echtgenoot de netto-beroepsinkomsten en de andere
  belastbare inkomsten. Wel in het model: het huwelijksquotiënt (art. 87 en
  88, 30 % met een maximum van 11.780 euro, of 12.790 euro als beiden 66
  zijn), dat niet wordt toegepast als het de belasting verhoogt; de
  belastingvrije som per echtgenoot met overdracht van het overschot
  (art. 134, § 4, 1°–4°); de toeslagen voor kinderen bij de hoogste verdiener,
  of bij de laagste als dat voordeliger is (derde lid); en het gezamenlijke
  maximum voor het krediet, evenredig verdeeld (6°). Niet in het model: het
  jaar van huwelijk of scheiding (art. 126, § 2), gehandicapte echtgenoten,
  het minimale krediet van 425 euro en roerende inkomsten. Zie ook de
  interpretatiekeuze bij art. 88 hieronder.
- **Groeipakket:** kinderen geboren na 31 december 2018 (geen
  overgangsregime van boek 5), voor maanden vanaf januari 2026, volgens de
  geconsolideerde tekst in de Vlaamse Codex van 4 december 2026. Wel in het
  model: rechtgevend naar leeftijd (art. 8, § 2), startbedragen, basisbedrag,
  wezentoeslag, zorgtoeslag voor een specifieke ondersteuningsbehoefte,
  pleegzorgtoeslag, sociale toeslag met halvering bij gelijkmatig verdeelde
  huisvesting, universele participatietoeslagen en de afronding per kind van
  art. 4, § 2. Niet in het model: woonplaats en verblijf (art. 8, § 1),
  samenloop met buitenlandse bijslagen, selectieve participatietoeslagen,
  kinderopvang- en ondersteuningstoeslag, en de regels van de Vlaamse
  Regering over het gezinsinkomen. **Bedragen:** vanaf 1 september 2026
  rekent het model met de geïndexeerde bedragen en inkomensgrenzen die de
  Vlaamse overheid publiceert ("Bedragen en betaaldata" op vlaanderen.be).
  Voor januari tot augustus 2026 gebruikt het nog de bedragen uit de tekst
  van het decreet; de bedragen van september 2025 kon ik niet in een
  officiële bron nakijken. Opvallend: de inkomensgrenzen liggen 31,7 % boven
  die van het decreet, de bedragen 19,2 %, en de wezentoeslag wijkt een cent
  af van "80 % en 100 % van het basisbedrag" (art. 15).
- **Opcentiemen en gemeentebelasting:** vanaf de belasting Staat: de
  gereduceerde belasting Staat (autonomiefactor 24,957 %), de gewestelijke
  opcentiemen daarop (33,257 % volgens art. 81quater BFW), en de aanvullende
  gemeentebelasting op de totale belasting. Het percentage van de gemeente is
  een keuze van de gemeente; het model neemt standaard 7 %, aan te passen met
  `percentage_gemeentebelasting`. Het terugbetaalbaar krediet wordt pas na
  de gemeentebelasting verrekend (mijn lezing van art. 175 WIB 92). Alleen
  het Vlaamse Gewest, zonder belastingverminderingen. **Let op:** ik vond
  geen Vlaamse tekst die een eigen percentage opcentiemen vastlegt; het model
  past het percentage van art. 81quater toe.
- **Beschikbaar inkomen van een gezin:** roept de modellen aan, zonder
  eigen regels: belastbaar inkomen min belasting (federaal, gewestelijk en
  gemeentelijk, na krediet) plus twaalf keer de maandelijkse gezinsbijslag.
  Vereenvoudigingen: het gezinsinkomen voor de sociale toeslag is het
  belastbaar inkomen van hetzelfde jaar (in werkelijkheid dat van een
  vroeger referentiejaar); sociale bijdragen, belastingverminderingen,
  startbedragen en participatietoeslagen ontbreken.
- **Erfrecht:** de reserve van afstammelingen en van de langstlevende
  echtgenoot, met plaatsvervulling. Inkorting (art. 4.150), aanrekening
  (art. 4.146) en de regel voor feitelijk gescheiden echtgenoten
  (art. 4.147 §4) vallen erbuiten.

### Wat de combinatie laat zien: vallen in de gezinsbijslag

Een eigenschapstest controleert voor vier gezinstypes, met de bedragen van
oktober 2026, van 0 tot 80.000 euro
in stappen van 100 euro, dat het beschikbaar inkomen bij elke stap met
minstens 46,40 euro stijgt. Die ondergrens volgt uit het hoogste tarief van
50 % met 7 % gemeentebelasting erbovenop (53,5 %), met tien cent marge voor
afrondingen. Dat klopt overal, behalve op de inkomensgrenzen van de sociale
toeslag (art. 18 Groeipakketdecreet). Daar daalt het beschikbaar inkomen als
het gezin 100 euro meer verdient:

| Gezin | Grens (gezinsinkomen) | Verschil bij 100 euro meer |
|---|---|---|
| Alleenstaande ouder, 1 kind | 42.020,32 | −398,87 |
| | 49.023,71 | −410,51 |
| Alleenstaande ouder, 3 kinderen | 42.020,32 | −805,67 |
| | 79.041,20 | −3.121,86 |
| Koppel, 2 kinderen, één inkomen | 42.020,32 | −849,58 |
| | 49.023,71 | −872,88 |
| Koppel, 3 kinderen (één gehandicapt), partner verdient 15.000 | 42.020,32 | −764,02 |
| | 79.041,20 | −3.118,65 |

Een koppel met drie kinderen en precies 79.041,20 euro gezinsinkomen
verliest 3.163,17 euro per jaar als het tien euro meer verdient: 3 × 88,01 ×
12 = 3.168,36 euro sociale toeslag valt weg, en de belasting stijgt met 5,19
euro. Om dat goed te maken, moet het 6.581 euro meer verdienen (volgens het
model: 85.622 euro gezinsinkomen). Met de bedragen uit het decreet lag die
val bij 60.000 euro en kostte ze 2.653,79 euro (test 4, met de hand
nagerekend).
Er zijn geen andere plaatsen waar meer verdienen zo weinig oplevert; de
belasting zelf blijft overal onder 53,5 %.

Kanttekeningen: het model rekent met het inkomen van hetzelfde jaar en met 7 % gemeentebelasting, en het laat sociale
bijdragen weg. De vallen zelf volgen rechtstreeks uit de tekst van
art. 18: een vast bedrag dat wegvalt boven een grens, zonder afbouw.

### Interpretatiekeuzes

Waar de wettekst twee lezingen toelaat, kiest het model er standaard één,
maar beide lezingen zitten in de code. Wie een berekening aanroept, kan de
andere lezing kiezen zonder de code te wijzigen, en een test toont voor elke
keuze dat de twee lezingen echt verschillen.

| Regel | Vraag | Standaard | Andere lezing | Kiezen met | Test |
|---|---|---|---|---|---|
| Art. 88 WIB 92 | Begrenst het maximum van 11.780 euro het toegerekende deel, of de som van eigen inkomen en toegerekend deel? | `MaximumOpToegerekendDeel` (zoals art. 87; vermoedelijk de praktijk, niet bevestigd) | `MaximumOpSom` (letterlijke tekst) | `lezing_art_88` | [TestLezingArt88](tests/test_gemeenschappelijke_aanslag.catala_en) |
| Art. 41 wet 15 juli 2026 | Geldt het minimum van 425 euro per kind voor het hele krediet, of alleen voor het krediet voor kinderen? | `MinimumOpHeleKrediet` | `MinimumOpKredietKinderen` | `lezing_minimaal_krediet` | [TestLezingMinimaalKrediet](tests/test_kinderen_ten_laste.catala_en) |
| Art. 18 Groeipakketdecreet | Hoort de bovengrens bij "tussen ... en 37.213,79 euro liggen"? | `BovengrensInbegrepen` | `BovengrensUitgesloten` | `lezing_bovengrens` | [TestLezingBovengrens](tests/test_groeipakket.catala_en) |

Technisch zijn dit `context`-variabelen met een standaarddefinitie. Een
aanroeper kiest de andere lezing met bijvoorbeeld
`-- lezing_art_88: MaximumOpSom`. Labels en uitzonderingen in Catala werken
alleen binnen de module zelf; een `context`-variabele laat ook een ander
programma of een andere module kiezen.

### Twee soorten tests

- **Voorbeeldtests** controleren één geval tegen een verwachte uitkomst,
  waarvan een deel uit een onafhankelijke bron (Numb3rs).
- **Eigenschapstests** controleren een regel voor duizenden gevallen tegelijk:
  de belasting daalt nooit als het inkomen stijgt, het marginale tarief komt
  nooit boven 50 %, er zijn geen sprongen op de schijfgrenzen, reserve plus
  beschikbaar deel is altijd de hele rekenboedel, enzovoort. Bij een fout
  toont de test welke invoer de regel breekt.

De voorbeeldtests staan ook als **neutrale testgevallen** in
[`tests/gevallen/`](tests/gevallen/): 100 gevallen in YAML, met invoer en
verwachte uitvoer, in een vorm die dicht bij het testformaat van OpenFisca
ligt. Een andere implementatie van dezelfde regels kan ze inlezen zonder
Catala te kennen. Om te voorkomen dat de YAML en de modellen uit elkaar
lopen, zet `tools/gevallen.py` elk YAML-bestand om naar een Catala-test die
`clerk test` meedraait. De types haalt het script uit de Catala-declaraties.

Een deel van de regels (de personenbelasting voor alleenstaanden, de
opcentiemen en de gemeentebelasting) staat ook in **OpenFisca**, in
[`openfisca/`](openfisca/). Die implementatie slaagt voor dezelfde 31
neutrale testgevallen, en op 60.000 willekeurige situaties geven Catala en
OpenFisca overal tot op de cent hetzelfde bedrag. Onderweg bleek dat
OpenFisca kommagetallen als float32 bewaart, waarin boven ongeveer 65.000
euro geen centen meer passen; de OpenFisca-versie rekent daarom in hele
centen.

Om te controleren dat de tests echt fouten vangen, zijn er bewust fouten in
de modellen ingebouwd: eerst negen (een verkeerd tarief, een verschoven
schijfgrens, de Franse reserveregel, ...), daarna twaalf in het deel over
kinderen (een verkeerde toeslag, een gehandicapt kind dat niet dubbel telt,
de lagen van art. 134 §3 in de verkeerde volgorde, ...). Drie fouten van de
tweede reeks werden eerst niet gevangen; daarvoor zijn gerichte tests
bijgekomen. Nu wordt elke fout door minstens één test gevangen. Voor het
Groeipakket zijn vijftien fouten ingebouwd (een verkeerde wezentoeslag, een
verschoven inkomensgrens, een pleegkind dat toch gehalveerd wordt, een
verkeerde leeftijdsgrens, ...); elk ervan wordt door minstens één test
gevangen. Voor de gemeenschappelijke aanslag zijn het er achttien (25 % in
plaats van 30 %, geen maximum, het maximum op de som, het quotiënt altijd
toepassen, de overdracht van art. 134, § 4, 3° niet begrenzen, het derde lid
weglaten, het krediet per echtgenoot begrenzen, ...). Zes overleefden eerst;
vier daarvan bleken alleen met kinderen een verschil te maken. Met vijf
gerichte, met de hand nagerekende tests worden ze nu alle achttien gevangen.
Voor de opcentiemen en de gemeentebelasting zijn het er acht (een andere
autonomiefactor, de opcentiemen op drie in plaats van vijf decimalen, de
gemeentebelasting op de gereduceerde belasting Staat, het krediet vergeten
of vóór de gemeentebelasting aftrekken, ...); alle acht worden gevangen.
Voor de geïndexeerde Groeipakket-bedragen zijn het er zes (de nieuwe bedragen
pas vanaf 2 september, de wezentoeslag als 80 % van het basisbedrag, twee
niveaus van de zorgtoeslag verwisseld, een inkomensgrens een cent lager,
...); alle zes worden gevangen.

Een eigenschapstest ving ook een fout in mijn eigen bewering: dat
federaal plus gewestelijk "op een cent na" gelijk is aan de belasting Staat.
Omdat 0,75043 × 1,33257 niet precies 1 is, groeit het verschil met het
bedrag, tot 6 cent bij 95.942 euro. De test is aangepast.

Bij het zoeken naar die gevallen bleek dat `List.sequence of a, b` in Catala
de bovengrens **niet** meeneemt (`List.sequence of 0, 3` is `[0; 1; 2]`).
Daardoor liepen de roosters van de eigenschapstests telkens één stap te kort,
en controleerde de Groeipakket-test over de verlenging nooit de maand
december. De grenzen zijn rechtgezet; alle tests slagen.

Een eigenschapstest bracht ook iets in de wet zelf aan het licht. Onder
13.530 euro belastbaar inkomen kan het krediet voor kinderen sneller stijgen
dan de belasting, zodat wie meer verdient netto minder betaalt (tot 10 cent
per extra euro). Dat komt door het aparte barema van art. 134 (30 % vanaf
11.750 euro tegenover 25 % in art. 130) en verdwijnt vanaf aanslagjaar 2030.
Een aparte herberekening in Python vond dezelfde inkomens. Of de FOD
Financiën zo rekent, is niet nagekeken.

Bedragen staan in euro, maar de Engelse Catala-syntaxis schrijft geld met `$`.

## Uitvoeren

Installeer Catala 1.3 via [CatalaLang/installers](https://github.com/CatalaLang/installers)
(voor Windows: het `.msi`-bestand). Daarna:

```sh
clerk test
```

Met eigen cijfers rekenen (Windows PowerShell):

```powershell
.\bereken.ps1 belasting 28000 38000 45000
.\bereken.ps1 belasting 15000 -Kinderen 2 -JongerDanDrie 1
.\bereken.ps1 belasting 18000 -Kinderen 1 -EnkelVerwanten -Beroepsinkomen 18000
.\bereken.ps1 erfenis -Rekenboedel 400000 -Kinderen 2 -Echtgenoot -Gezinswoning 250000
```

Wettekst en code naast elkaar bekijken (schrijft `weergave/index.html`):

```sh
python tools/naast_elkaar.py
```

Na een wijziging in `tests/gevallen/*.yaml` de Catala-tests opnieuw maken
(vereist PyYAML):

```sh
python3 tools/gevallen.py
```

Eén scope uitvoeren, bijvoorbeeld:

```sh
clerk run tests/test_erfrecht_reserve.catala_en --scope=TestDrieKinderen
```

## Bronnen

- Fiscale wetteksten: [FisconetPlus](https://eservices.minfin.fgov.be/myminfin-web/pages/fisconet)
  (WIB 92 per inkomstenjaar, met geïndexeerde bedragen) en het Belgisch Staatsblad.
- Wetteksten: geconsolideerde versies op [Justel](https://www.ejustice.just.fgov.be)
  (zonder authentieke waarde). Voor de geïndexeerde fiscale bedragen ook
  Wikifin (FSMA) en vakpublicaties; elk bestand vermeldt zijn eigen bronnen.
- Vlaamse regelgeving: geconsolideerde versies in de
  [Vlaamse Codex](https://codex.vlaanderen.be) (zonder officiële waarde).
- [Catala Book](https://book.catala-lang.org)

## Plannen

- De Groeipakket-bedragen van september 2025 (geldig tot augustus 2026)
  toevoegen zodra ze in een officiële bron na te kijken zijn.
- Meer Belgische tegenhangers van de Franse voorbeelden: minimumloon (GGMMI)
  en huurpremie.
- De OpenFisca-implementatie uitbreiden met de gemeenschappelijke aanslag
  en het Groeipakket.

Opmerkingen en correcties zijn welkom via een issue.

## Licentie

© 2026 Steven Welkenhuysen en bijdragers, voor zover er auteursrecht op rust.
Code en toelichting mee geschreven met Claude (Anthropic).

Uitgebracht onder de [Apache License 2.0](LICENSE), dezelfde licentie als
CatalaLang/catala-examples. De geciteerde wetteksten zelf zijn niet
auteursrechtelijk beschermd (art. XI.172 §2 WER).
