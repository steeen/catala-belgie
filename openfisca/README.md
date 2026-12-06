# Dezelfde regels in OpenFisca

Een tweede implementatie van een deel van de Catala-modellen, in
[OpenFisca](https://openfisca.org): de personenbelasting voor een
belastingplichtige die alleen wordt belast (`src/personenbelasting_2026.catala_en`)
en de gewestelijke opcentiemen en gemeentebelasting
(`src/aanvullende_belastingen.catala_en`), met dezelfde afbakening.

Twee implementaties die elk apart geschreven zijn en tot op de cent
hetzelfde uitkomen, maken een programmeerfout in één van beide
onwaarschijnlijk. Ze zijn wel door dezelfde lezer van de wet geschreven: een
verkeerde lezing van een artikel zit in allebei. Daarvoor blijven de met de
hand nagerekende voorbeelden en de onafhankelijke bronnen nodig.

## Opbouw

- `openfisca_belgie/entities.py`: een **aanslag** met één belastingplichtige
  en de kinderen ten laste als aparte personen.
- `openfisca_belgie/parameters/`: de bedragen, schijven en het barema van
  art. 134 als OpenFisca-parameters, met de datum waarop ze gelden.
- `openfisca_belgie/variables/`: de berekening, één variabele per tussenstap,
  met dezelfde namen als de Catala-uitvoer.

**Bedragen in cent.** OpenFisca bewaart kommagetallen als float32. Daarin
passen boven ongeveer 65.000 euro geen centen meer: 120.740,79 euro wordt
120.740,789 en rondt dan een cent te laag af. De eerste versie verschilde
daardoor in 775 van 5.000 willekeurige gevallen een cent van Catala. Alle
bedragen zijn nu gehele getallen in cent (`value_type = int`,
`unit = "cent"`); binnen een formule wordt in float64 gerekend en na elke
vermenigvuldiging op de cent afgerond, zoals Catala doet.

## Uitvoeren

```sh
pip install -r openfisca/requirements.txt
```

De neutrale testgevallen (`tests/gevallen/*.yaml`) voor de berekeningen die
OpenFisca kent:

```sh
python3 tools/openfisca_gevallen.py
```

Catala en OpenFisca vergelijken op willekeurige situaties (eerst `clerk build`
voor de Python-code van Catala):

```sh
python3 tools/vergelijk_catala_openfisca.py 20000
```

Stand op 6 december 2026: 31 van de 31 testgevallen slagen, en op 3 × 20.000
willekeurige situaties met 20 uitvoerwaarden elk geven Catala en OpenFisca
overal hetzelfde bedrag. Een bewust ingebouwde fout (de ondergrens van de
bijkomende toeslag 20 euro lager) gaf een verschil in 103 van 5.000
situaties.

## Licentie

Deze code valt onder dezelfde Apache-2.0-licentie als de rest van het
project. OpenFisca-Core zelf, dat als afhankelijkheid wordt geïnstalleerd,
valt onder de AGPL-3.0-or-later.
