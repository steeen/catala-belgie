"""Belgische personenbelasting (inkomsten 2026) in OpenFisca.

Een tweede, onafhankelijk geschreven implementatie van een deel van de regels
uit de Catala-modellen in ../../src, om beide tegen dezelfde neutrale
testgevallen (../../tests/gevallen) te kunnen testen.
"""

import os

from openfisca_core.taxbenefitsystems import TaxBenefitSystem

from openfisca_belgie import entities

MAP = os.path.dirname(os.path.abspath(__file__))


class BelgieTaxBenefitSystem(TaxBenefitSystem):
    def __init__(self):
        super().__init__(entities.entities)
        self.add_variables_from_directory(os.path.join(MAP, "variables"))
        self.load_parameters(os.path.join(MAP, "parameters"))


CountryTaxBenefitSystem = BelgieTaxBenefitSystem
