"""Personenbelasting voor een belastingplichtige die alleen wordt belast.

WIB 92 art. 130–134 en art. 41 van de wet van 15 juli 2026, inkomsten 2026.
Dezelfde afbakening als src/personenbelasting_2026.catala_en.
"""

import numpy as np
from openfisca_core.indexed_enums import Enum
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_belgie.entities import Aanslag, Persoon
from openfisca_belgie.variables.afronding import EENHEID, cent, euro


# --- invoer ------------------------------------------------------------------

class gehandicapt(Variable):
    value_type = bool
    entity = Persoon
    definition_period = YEAR
    label = "Kind ten laste dat voor de toeslag dubbel telt (art. 132, tweede lid)"


class jonger_dan_drie_zonder_kinderopvang(Variable):
    value_type = bool
    entity = Persoon
    definition_period = YEAR
    label = "Kind jonger dan drie zonder vermindering voor kinderopvang (art. 132, 6°)"


class belastbaar_inkomen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Belastbaar inkomen"


class netto_beroepsinkomsten(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Netto-beroepsinkomsten (voor de bijkomende toeslag, art. 133)"


class leeflonen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Leeflonen (voor het minimale krediet)"


class gezin_enkel_met_verwanten(Variable):
    value_type = bool
    entity = Aanslag
    definition_period = YEAR
    label = "Woont alleen met kinderen of andere verwanten (art. 133, tweede lid)"


class LezingMinimaalKrediet(Enum):
    MinimumOpHeleKrediet = "Het minimum geldt voor het hele krediet"
    MinimumOpKredietKinderen = "Het minimum geldt alleen voor het krediet voor kinderen"


class lezing_minimaal_krediet(Variable):
    value_type = Enum
    possible_values = LezingMinimaalKrediet
    default_value = LezingMinimaalKrediet.MinimumOpHeleKrediet
    entity = Aanslag
    definition_period = YEAR
    label = "Interpretatiekeuze bij art. 41 van de wet van 15 juli 2026"


# --- art. 130: schijven -------------------------------------------------------

class belasting_volgens_schijven(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Belasting volgens de schijven van art. 130"

    def formula(aanslag, period, parameters):
        schijven = parameters(period).personenbelasting.schijven
        return cent(schijven.calc(euro(aanslag("belastbaar_inkomen", period))))


# --- art. 131–133: belastingvrije som -----------------------------------------

def aantal_kinderen(aanslag):
    return aanslag.nb_persons(Aanslag.KIND)


class aantal_kinderen_gewogen(Variable):
    value_type = int
    entity = Aanslag
    definition_period = YEAR
    label = "Aantal kinderen, een gehandicapt kind telt dubbel"

    def formula(aanslag, period):
        gehandicapt = aanslag.members("gehandicapt", period)
        return aantal_kinderen(aanslag) + aanslag.sum(gehandicapt, role=Aanslag.KIND)


class toeslag_kinderen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Toeslag voor kinderen ten laste (art. 132)"

    def formula(aanslag, period, parameters):
        p = parameters(period).personenbelasting.bedragen
        n = aanslag("aantal_kinderen_gewogen", period)
        tabel = np.array(p.toeslag_kinderen)
        basis = np.where(
            n <= 4,
            tabel[np.minimum(n, 4)],
            tabel[4] + p.toeslag_kinderen_per_extra_kind * (n - 4))
        jong = aanslag.members("jonger_dan_drie_zonder_kinderopvang", period)
        gehandicapt = aanslag.members("gehandicapt", period)
        aantal_jong = (aanslag.sum(jong, role=Aanslag.KIND)
                       + aanslag.sum(jong * gehandicapt, role=Aanslag.KIND))
        return cent(basis + p.toeslag_jonger_dan_drie * aantal_jong)


class toeslag_alleenstaande_ouder(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Toeslag voor een alleenstaande met kinderen ten laste (art. 133, eerste lid)"

    def formula(aanslag, period, parameters):
        p = parameters(period).personenbelasting.bedragen
        return np.where(aantal_kinderen(aanslag) > 0, cent(p.toeslag_alleenstaande_ouder), 0)


class bijkomende_toeslag_alleenstaande_ouder(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Bijkomende toeslag voor een alleenstaande ouder (art. 133, tweede lid)"

    def formula(aanslag, period, parameters):
        p = parameters(period).personenbelasting.bedragen
        inkomen = euro(aanslag("belastbaar_inkomen", period))
        voorwaarden = (
            (aanslag("toeslag_alleenstaande_ouder", period) > 0)
            * aanslag("gezin_enkel_met_verwanten", period)
            * (inkomen < p.bijkomende_toeslag_bovengrens)
            * (euro(aanslag("netto_beroepsinkomsten", period))
               >= p.bijkomende_toeslag_minimum_beroepsinkomsten))
        afbouw = cent(p.bijkomende_toeslag
                      * (p.bijkomende_toeslag_bovengrens - inkomen)
                      / (p.bijkomende_toeslag_bovengrens - p.bijkomende_toeslag_ondergrens))
        bedrag = np.where(inkomen <= p.bijkomende_toeslag_ondergrens,
                          cent(p.bijkomende_toeslag), afbouw)
        return np.where(voorwaarden, bedrag, 0)


class belastingvrije_som(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Belastingvrije som (art. 131–133)"

    def formula(aanslag, period, parameters):
        p = parameters(period).personenbelasting.bedragen
        return (cent(p.basisbedrag)
                + aanslag("toeslag_alleenstaande_ouder", period)
                + aanslag("toeslag_kinderen", period)
                + aanslag("bijkomende_toeslag_alleenstaande_ouder", period))


# --- art. 134: belasting op de belastingvrije som en krediet --------------------

def barema(parameters, period, bedrag):
    """Barema van art. 134, § 1; bedrag en uitkomst in cent."""
    return cent(parameters(period).personenbelasting.barema_belastingvrije_som.calc(euro(bedrag)))


class belasting_op_belastingvrije_som(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Belasting op de belastingvrije som (art. 134, § 1)"

    def formula(aanslag, period, parameters):
        return barema(parameters, period, aanslag("belastingvrije_som", period))


class vermindering_belastingvrije_som(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Vermindering voor de belastingvrije som, hoogstens de belasting zelf"

    def formula(aanslag, period):
        return np.minimum(aanslag("belasting_op_belastingvrije_som", period),
                          aanslag("belasting_volgens_schijven", period))


class basisbelasting(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Basisbelasting (belasting Staat in deze afbakening)"

    def formula(aanslag, period):
        return (aanslag("belasting_volgens_schijven", period)
                - aanslag("vermindering_belastingvrije_som", period))


def onderste_lagen(aanslag, period, parameters):
    """Basisbedrag en toeslag alleenstaande ouder, hoogstens het belastbaar inkomen."""
    p = parameters(period).personenbelasting.bedragen
    return np.minimum(cent(p.basisbedrag) + aanslag("toeslag_alleenstaande_ouder", period),
                      aanslag("belastbaar_inkomen", period))


class niet_verrekenbaar(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Deel van de belasting op de belastingvrije som dat de belasting overschrijdt (art. 134, § 3)"

    def formula(aanslag, period, parameters):
        som = (onderste_lagen(aanslag, period, parameters)
               + aanslag("toeslag_kinderen", period)
               + aanslag("bijkomende_toeslag_alleenstaande_ouder", period))
        return np.maximum(barema(parameters, period, som)
                          - aanslag("belasting_volgens_schijven", period), 0)


class deel_bijkomende_toeslag(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Terugbetaalbaar deel voor de bijkomende toeslag (bovenste laag)"

    def formula(aanslag, period, parameters):
        onder = onderste_lagen(aanslag, period, parameters) + aanslag("toeslag_kinderen", period)
        laag = (barema(parameters, period,
                       onder + aanslag("bijkomende_toeslag_alleenstaande_ouder", period))
                - barema(parameters, period, onder))
        return np.minimum(aanslag("niet_verrekenbaar", period), laag)


class deel_kinderen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Terugbetaalbaar deel voor de kinderen (middelste laag)"

    def formula(aanslag, period, parameters):
        onder = onderste_lagen(aanslag, period, parameters)
        laag = (barema(parameters, period, onder + aanslag("toeslag_kinderen", period))
                - barema(parameters, period, onder))
        rest = aanslag("niet_verrekenbaar", period) - aanslag("deel_bijkomende_toeslag", period)
        return np.minimum(rest, laag)


class maximum_krediet_kinderen(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Maximum van het krediet voor kinderen (art. 134, § 3)"

    def formula(aanslag, period, parameters):
        p = parameters(period).personenbelasting.bedragen
        return cent(p.maximum_krediet_per_kind) * aanslag("aantal_kinderen_gewogen", period)


class minimaal_krediet(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Minimaal krediet bij leeflonen (art. 41 wet van 15 juli 2026)"

    def formula(aanslag, period, parameters):
        p = parameters(period).personenbelasting.bedragen
        n = aanslag("aantal_kinderen_gewogen", period)
        recht = ((aantal_kinderen(aanslag) > 0)
                 * (euro(aanslag("leeflonen", period)) >= p.minimaal_krediet_drempel_leeflonen)
                 * (n <= p.minimaal_krediet_maximum_kinderen))
        return np.where(recht, cent(p.minimaal_krediet_per_kind) * n, 0)


class belastingkrediet(Variable):
    value_type = int
    unit = EENHEID
    entity = Aanslag
    definition_period = YEAR
    label = "Terugbetaalbaar belastingkrediet"

    def formula(aanslag, period):
        kinderen = np.minimum(aanslag("deel_kinderen", period),
                              aanslag("maximum_krediet_kinderen", period))
        bijkomend = aanslag("deel_bijkomende_toeslag", period)
        minimum = aanslag("minimaal_krediet", period)
        lezing = aanslag("lezing_minimaal_krediet", period)
        hele = np.maximum(kinderen + bijkomend, minimum)
        alleen_kinderen = np.maximum(kinderen, minimum) + bijkomend
        return np.where(lezing == LezingMinimaalKrediet.MinimumOpHeleKrediet,
                        hele, alleen_kinderen)
