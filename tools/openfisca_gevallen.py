#!/usr/bin/env python3
"""Test de OpenFisca-implementatie (openfisca/) met de neutrale testgevallen.

Gebruik (met OpenFisca-Core en PyYAML geïnstalleerd, zie openfisca/README.md):
    python3 tools/openfisca_gevallen.py

Voor elk geval in tests/gevallen/*.yaml waarvan de berekening ook in OpenFisca
bestaat, bouwt het script een situatie, laat OpenFisca rekenen en vergelijkt
elke verwachte uitvoer tot op de cent. Gevallen voor berekeningen die alleen
in Catala bestaan, worden overgeslagen en geteld.
"""

import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "openfisca"))

from openfisca_core.simulation_builder import SimulationBuilder  # noqa: E402

from openfisca_belgie import BelgieTaxBenefitSystem  # noqa: E402

PERIODE = "2026"
MARGE = 0.005  # tot op de cent

# Berekeningen die de OpenFisca-implementatie kent.
BEREKENINGEN = {"Personenbelasting", "AanvullendeBelastingen"}


def waarde(tbs, f, w):
    """Bedragen (unit "cent") gaan in cent naar OpenFisca."""
    if tbs.variables[f].unit == "cent":
        return int(round(float(w) * 100))
    return w


def situatie(tbs, geval):
    invoer = dict(geval.get("input") or {})
    kinderen = invoer.pop("kinderen", [])
    personen = {"belastingplichtige": {}}
    for i, kind in enumerate(kinderen, 1):
        personen[f"kind{i}"] = {f: {PERIODE: waarde(tbs, f, w)} for f, w in (kind or {}).items()}
    aanslag = {
        "belastingplichtigen": ["belastingplichtige"],
        "kinderen": [f"kind{i}" for i in range(1, len(kinderen) + 1)],
    }
    for f, w in invoer.items():
        aanslag[f] = {PERIODE: waarde(tbs, f, w)}
    return {"personen": personen, "aanslagen": {"aanslag": aanslag}}


def main():
    tbs = BelgieTaxBenefitSystem()
    geslaagd = gefaald = overgeslagen = 0
    for pad in sorted((ROOT / "tests" / "gevallen").glob("*.yaml")):
        for geval in yaml.safe_load(pad.read_text(encoding="utf-8")):
            if geval["calculation"] not in BEREKENINGEN:
                overgeslagen += 1
                continue
            sim = SimulationBuilder().build_from_entities(tbs, situatie(tbs, geval))
            fouten = []
            for f, verwacht in geval["output"].items():
                berekend = float(sim.calculate(f, PERIODE)[0])
                if tbs.variables[f].unit == "cent":
                    berekend /= 100
                if abs(berekend - float(verwacht)) > MARGE:
                    fouten.append(f"{f}: verwacht {verwacht}, OpenFisca {berekend:.2f}")
            if fouten:
                gefaald += 1
                print(f"FOUT  {pad.name}: {geval['name']}")
                for fout in fouten:
                    print(f"      {fout}")
            else:
                geslaagd += 1
    print(f"{geslaagd} geslaagd, {gefaald} gefaald, "
          f"{overgeslagen} overgeslagen (alleen in Catala)")
    sys.exit(1 if gefaald else 0)


if __name__ == "__main__":
    main()
