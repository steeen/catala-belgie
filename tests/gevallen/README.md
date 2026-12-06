# Neutrale testgevallen

Deze map bevat de voorbeeldtests van het project in een vorm die niet aan
Catala gebonden is: gewone YAML, met invoer en verwachte uitvoer. Een andere
implementatie van dezelfde regels (bijvoorbeeld in OpenFisca, een
spreadsheet of een programma van een administratie) kan dezelfde gevallen
inlezen en haar uitkomsten ermee vergelijken.

De verwachte bedragen komen uit de Catala-tests in `tests/`. Daar zijn ze met
de hand nagerekend of uit een onafhankelijke bron overgenomen; elk geval
verwijst met `reference` naar die test. Ze komen dus **niet** uit het model
zelf.

| Bestand | Berekening | Gevallen |
|---|---|---|
| `personenbelasting.yaml` | `Personenbelasting` (alleen belast) | 27 |
| `gemeenschappelijke_aanslag.yaml` | `GemeenschappelijkeAanslag` | 16 |
| `aanvullende_belastingen.yaml` | `AanvullendeBelastingen` | 4 |
| `groeipakket.yaml` | `GezinsbijslagKind`, `GezinsbijslagGezin`, `Startbedrag`, `UniverseleParticipatietoeslag` | 42 |
| `gezin_netto.yaml` | `NettoGezin` | 7 |
| `erfrecht.yaml` | `VoorbehoudenErfdeel` | 4 |

## Formaat

Elk bestand is een lijst van gevallen. De sleutels volgen het
YAML-testformaat van [OpenFisca](https://openfisca.org/doc/)
waar dat kan (`name`, `description`, `period`, `input`, `output`), met drie
toevoegingen:

- `calculation`: de berekening (de naam van de Catala-scope);
- `reference`: de Catala-test waar het geval vandaan komt;
- `law`: de artikels waar het geval over gaat (ter informatie).

```yaml
- name: Twee verdieners
  reference: tests/test_gemeenschappelijke_aanslag.catala_en#TestTweeVerdieners
  law: WIB 92 art. 87, 88
  period: 2026
  calculation: GemeenschappelijkeAanslag
  input:
    echtgenoot1: {beroepsinkomsten: 40000}
    echtgenoot2: {beroepsinkomsten: 5000}
  output:
    toegerekend_aan_echtgenoot2: 8500
    zonder_huwelijksquotient.totale_belasting: 9036
    totale_belasting: 7791.50
```

Afspraken:

- **Namen** van invoer en uitvoer zijn die van de Catala-declaraties in
  `src/`. Een uitvoer binnen een structuur wordt met punten geschreven
  (`uitkomst.echtgenoot1.basisbelasting`).
- **Bedragen** zijn in euro, als getal (`7791.50`). Ze moeten tot op de cent
  kloppen. **Percentages** zijn breuken (`0.07` is 7 %). **Datums** zijn
  `JJJJ-MM-DD`.
- **Keuzes** zonder inhoud zijn een tekst (`lezing_art_88: MaximumOpSom`).
  Een keuze met inhoud is een mapping met één sleutel
  (`huishouden: {AlleenstaandeOuder: {beroepsinkomsten: 30000}}`).
- **Weggelaten velden** van een structuur (een kind, een echtgenoot) zijn
  `false`, 0 euro, een lege lijst, of de eerste waarde van een keuzelijst
  (bijvoorbeeld `GeenWees`). Daarom staat `{}` voor een kind met alle
  standaardwaarden. Een datum heeft geen standaardwaarde.
- **Weggelaten invoer** die in Catala een `context` is, krijgt de
  standaardwaarde van het model, zoals de standaardlezing van een
  interpretatiekeuze of 7 % gemeentebelasting.
- `period` is ter informatie; de berekeningen gelden voor inkomstenjaar 2026
  of krijgen hun datum als invoer.

## Hoe ze getest worden

`python3 tools/gevallen.py` leest de types uit de Catala-declaraties en zet
elk YAML-bestand om naar `tests/gevallen_<naam>.catala_en`. `clerk test`
draait die bestanden mee met de andere tests. Met `--controleer` meldt het
script een gegenereerd bestand dat niet meer met de YAML overeenkomt. Het
script heeft PyYAML nodig (`pip install pyyaml`).

Niet alles is omgezet. Eigenschapstests (een regel voor duizenden gevallen)
en controles op een verschil tussen twee berekeningen blijven alleen in
Catala staan.
