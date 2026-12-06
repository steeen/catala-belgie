#!/usr/bin/env python3
"""Vergelijk Catala en OpenFisca op willekeurige situaties.

Gebruik (na `clerk build`, met OpenFisca-Core geïnstalleerd):
    python3 tools/vergelijk_catala_openfisca.py [aantal] [zaad]

Het script trekt willekeurige belastingplichtigen (inkomen, kinderen,
alleenstaande ouder, leeflonen, interpretatiekeuze, percentage
gemeentebelasting) en rekent elk geval uit met de Python-code die Catala
genereert (_targets/python) en met de OpenFisca-implementatie (openfisca/).
Elk bedrag moet tot op de cent gelijk zijn. Bij een verschil toont het script
de eerste gevallen, zodat ze als testgeval kunnen worden toegevoegd.
"""

import random
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

UITVOER = [
    "aantal_kinderen_gewogen", "toeslag_kinderen", "toeslag_alleenstaande_ouder",
    "bijkomende_toeslag_alleenstaande_ouder", "belasting_volgens_schijven",
    "belastingvrije_som", "belasting_op_belastingvrije_som",
    "vermindering_belastingvrije_som", "basisbelasting", "niet_verrekenbaar",
    "deel_kinderen", "deel_bijkomende_toeslag", "maximum_krediet_kinderen",
    "minimaal_krediet", "belastingkrediet",
]
UITVOER_AANVULLEND = [
    "gereduceerde_belasting_staat", "gewestelijke_opcentiemen", "totale_belasting",
    "gemeentebelasting", "te_betalen",
]
LEZINGEN = ["MinimumOpHeleKrediet", "MinimumOpKredietKinderen"]


def catala_laden():
    """Zet de gegenereerde modules en de Catala-runtime samen in één pakket."""
    bron = ROOT / "_targets" / "python"
    if not (bron / "gezin_netto" / "Personenbelasting_2026.py").exists():
        sys.exit("Eerst `clerk build` uitvoeren: _targets/python ontbreekt.")
    map_ = Path(tempfile.mkdtemp()) / "catala_gen"
    map_.mkdir()
    for f in (bron / "libcatala").glob("*.py"):
        shutil.copy(f, map_)
    for naam in ("Personenbelasting_2026.py", "Aanvullende_belastingen.py"):
        shutil.copy(bron / "gezin_netto" / naam, map_)
    (map_ / "__init__.py").write_text("")
    sys.path[:0] = [str(map_), str(map_.parent)]
    import catala_runtime as rt
    from catala_gen import Aanvullende_belastingen as AB
    from catala_gen import Personenbelasting_2026 as PB
    return rt, PB, AB


def trek(rng):
    """Een willekeurige situatie, met extra kans op grenzen en kleine inkomens."""
    grenzen = [16720, 19720, 24990, 29510, 51070, 11750, 13530, 7104]
    keuze = rng.random()
    if keuze < 0.2:
        inkomen = rng.choice(grenzen) + rng.choice([-0.01, 0, 0.01, -1, 1])
    elif keuze < 0.5:
        inkomen = round(rng.uniform(0, 30000), 2)
    else:
        inkomen = round(rng.uniform(0, 150000), 2)
    inkomen = max(inkomen, 0)
    n = rng.choice([0, 0, 1, 1, 2, 2, 3, 4, 5, 7])
    kinderen = [{"gehandicapt": rng.random() < 0.15,
                 "jonger_dan_drie_zonder_kinderopvang": rng.random() < 0.25}
                for _ in range(n)]
    return {
        "belastbaar_inkomen": inkomen,
        "kinderen": kinderen,
        "gezin_enkel_met_verwanten": rng.random() < 0.5,
        "netto_beroepsinkomsten": round(inkomen * rng.choice([0, 0.1, 0.5, 1]), 2),
        "leeflonen": rng.choice([0, 0, 7103.99, 7104, round(rng.uniform(0, 15000), 2)]),
        "lezing_minimaal_krediet": rng.choice(LEZINGEN),
        "percentage_gemeentebelasting": rng.choice([0, 0.05, 0.07, 0.085, 0.09]),
    }


def catala_bereken(rt, PB, AB, s):
    pos = rt.SourcePosition(filename="vergelijk", start_line=0, start_column=0,
                            end_line=0, end_column=0, law_headings=[])

    def opt(v):
        return rt.Option(rt.CatalaTuple(v, pos))

    def geld(x):
        return rt.Money(rt.Decimal(str(x)))

    kinderen = rt.Array([PB.Kind(
        gehandicapt=rt.Bool(k["gehandicapt"]),
        jonger_dan_drie_zonder_kinderopvang=rt.Bool(k["jonger_dan_drie_zonder_kinderopvang"]))
        for k in s["kinderen"]])
    lezing = PB.LezingMinimaalKrediet(
        getattr(PB.LezingMinimaalKrediet.Code, s["lezing_minimaal_krediet"]), rt.Unit())
    r = PB.personenbelasting(PB.PersonenbelastingIn(
        belastbaar_inkomen_in=geld(s["belastbaar_inkomen"]),
        kinderen_in=opt(kinderen),
        gezin_enkel_met_verwanten_in=opt(rt.Bool(s["gezin_enkel_met_verwanten"])),
        netto_beroepsinkomsten_in=opt(geld(s["netto_beroepsinkomsten"])),
        leeflonen_in=opt(geld(s["leeflonen"])),
        lezing_minimaal_krediet_in=opt(lezing),
        belastingvrije_som_in=rt.Option(None)))
    a = AB.aanvullende_belastingen(AB.AanvullendeBelastingenIn(
        belasting_staat_in=r.basisbelasting,
        belastingkrediet_in=r.belastingkrediet,
        percentage_gemeentebelasting_in=opt(rt.Decimal(str(s["percentage_gemeentebelasting"])))))
    uit = {}
    for f in UITVOER:
        w = getattr(r, f)
        uit[f] = int(w) if f == "aantal_kinderen_gewogen" else int(w) / 100
    for f in UITVOER_AANVULLEND:
        uit[f] = int(getattr(a, f)) / 100
    return uit


def openfisca_bereken(situaties):
    sys.path.insert(0, str(ROOT / "openfisca"))
    from openfisca_core.simulation_builder import SimulationBuilder
    from openfisca_belgie import BelgieTaxBenefitSystem

    personen, aanslagen = {}, {}
    for i, s in enumerate(situaties):
        bp = f"bp{i}"
        personen[bp] = {}
        kids = []
        for j, k in enumerate(s["kinderen"]):
            naam = f"k{i}_{j}"
            personen[naam] = {f: {"2026": w} for f, w in k.items()}
            kids.append(naam)
        aanslag = {"belastingplichtigen": [bp], "kinderen": kids}
        for f in ("belastbaar_inkomen", "netto_beroepsinkomsten", "leeflonen"):
            aanslag[f] = {"2026": int(round(s[f] * 100))}  # bedragen in cent
        for f in ("gezin_enkel_met_verwanten", "lezing_minimaal_krediet",
                  "percentage_gemeentebelasting"):
            aanslag[f] = {"2026": s[f]}
        aanslagen[f"a{i}"] = aanslag
    tbs = BelgieTaxBenefitSystem()
    sim = SimulationBuilder().build_from_entities(
        tbs, {"personen": personen, "aanslagen": aanslagen})
    return {f: sim.calculate(f, "2026") / (100 if tbs.variables[f].unit == "cent" else 1)
            for f in UITVOER + UITVOER_AANVULLEND}


def main():
    aantal = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    zaad = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
    rng = random.Random(zaad)
    situaties = [trek(rng) for _ in range(aantal)]
    rt, PB, AB = catala_laden()
    catala = [catala_bereken(rt, PB, AB, s) for s in situaties]
    of = openfisca_bereken(situaties)
    verschillen = []
    for i, s in enumerate(situaties):
        for f in UITVOER + UITVOER_AANVULLEND:
            if abs(float(of[f][i]) - catala[i][f]) > 0.005:
                verschillen.append((i, f, catala[i][f], float(of[f][i])))
    gevallen = sorted({i for i, *_ in verschillen})
    print(f"{aantal} situaties (zaad {zaad}), "
          f"{len(UITVOER) + len(UITVOER_AANVULLEND)} uitvoerwaarden per situatie: "
          f"{len(gevallen)} situaties met een verschil.")
    for i in gevallen[:5]:
        print(f"- situatie {i}: {situaties[i]}")
        for j, f, c, o in verschillen:
            if j == i:
                print(f"    {f}: Catala {c:.2f}, OpenFisca {o:.2f}")
    sys.exit(1 if gevallen else 0)


if __name__ == "__main__":
    main()
