"""Gewestelijke opcentiemen (Vlaams Gewest) en aanvullende gemeentebelasting.

Art. 5/1, 5/2 en 81quater Bijzondere Financieringswet; art. 466–468 WIB 92.
Dezelfde afbakening als src/aanvullende_belastingen.catala_en.
"""

import numpy as np
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_belgie.entities import Aanslag
from openfisca_belgie.variables.afronding import EENHEID, cent, euro


def percentage_opcentiemen(af):
    """Art. 81quater, 1°: af / (1 − af), in procent afgerond op drie decimalen."""
    return np.round(af / (1 - af) * 100000) / 100000


class belasting_staat(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Belasting Staat (zonder verminderingen: de basisbelasting)"

    def formula(aanslag, period):
        return aanslag("basisbelasting", period)


class percentage_gemeentebelasting(Variable):
    value_type = float
    default_value = 0.07
    entity = Aanslag
    definition_period = YEAR
    label = "Percentage van de aanvullende gemeentebelasting (keuze van de gemeente)"
    # Als float32 bewaard; de formule rondt het af op zes decimalen.


class opcentiemen(Variable):
    value_type = float
    entity = Aanslag
    definition_period = YEAR
    label = "Gewestelijke opcentiemen: af / (1 − af), op drie decimalen in procent (art. 81quater)"

    def formula(aanslag, period, parameters):
        af = parameters(period).aanvullende_belastingen.bedragen.autonomiefactor
        return aanslag.empty_array() + percentage_opcentiemen(af)


class gereduceerde_belasting_staat(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Gereduceerde belasting Staat (art. 5/2, § 1)"

    def formula(aanslag, period, parameters):
        af = parameters(period).aanvullende_belastingen.bedragen.autonomiefactor
        staat = aanslag("belasting_staat", period)
        return staat - cent(euro(staat) * af)


class gewestelijke_opcentiemen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Gewestelijke opcentiemen"

    def formula(aanslag, period, parameters):
        opcentiemen = parameters(period).aanvullende_belastingen.bedragen.autonomiefactor
        return cent(euro(aanslag("gereduceerde_belasting_staat", period))
                    * percentage_opcentiemen(opcentiemen))


class totale_belasting(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Totale belasting: federaal plus gewestelijk (art. 5/1, § 3)"

    def formula(aanslag, period):
        return (aanslag("gereduceerde_belasting_staat", period)
                + aanslag("gewestelijke_opcentiemen", period))


class gemeentebelasting(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Aanvullende gemeentebelasting op de totale belasting (art. 466)"

    def formula(aanslag, period):
        return cent(euro(aanslag("totale_belasting", period))
                    * np.round(aanslag("percentage_gemeentebelasting", period).astype(np.float64), 6))


class te_betalen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Te betalen na aftrek van het terugbetaalbaar krediet"

    def formula(aanslag, period):
        return (aanslag("totale_belasting", period)
                + aanslag("gemeentebelasting", period)
                - aanslag("belastingkrediet", period))
