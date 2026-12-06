#!/usr/bin/env python3
"""Zet de neutrale testgevallen in tests/gevallen/*.yaml om naar Catala-tests.

Gebruik:
    python3 tools/gevallen.py              # schrijft tests/gevallen_<naam>.catala_en
    python3 tools/gevallen.py --controleer # faalt als een gegenereerd bestand
                                           # niet meer overeenkomt met de YAML

De types van invoer en uitvoer worden uit de Catala-declaraties in src/
gelezen, zodat de YAML-bestanden geen eigen schema nodig hebben. Zie
tests/gevallen/README.md voor het formaat.

Vereist PyYAML (pip install pyyaml).
"""

import datetime
import re
import sys
from decimal import Decimal
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
GEVALLEN = ROOT / "tests" / "gevallen"
UIT = ROOT / "tests"

BASIS = {"money", "decimal", "integer", "boolean", "date"}


# ---------------------------------------------------------------------------
# Declaraties uit de Catala-bronnen lezen
# ---------------------------------------------------------------------------

class Declaraties:
    def __init__(self):
        self.structuren = {}   # "Module.Naam" -> [(veld, type)]
        self.enums = {}        # "Module.Naam" -> [(constructor, type of None)]
        self.scopes = {}       # "Module.Naam" -> {"invoer": {...}, "context": {...}, "uitvoer": {...}}

    def lees(self, pad):
        tekst = pad.read_text(encoding="utf-8")
        m = re.search(r"^> Module (\w+)", tekst, re.M)
        if not m:
            return
        module = m.group(1)
        aliassen = {module: module}
        for naam, alias in re.findall(r"^> Using (\w+)(?: as (\w+))?", tekst, re.M):
            aliassen[alias or naam] = naam

        def volledig(t):
            t = t.strip()
            if t.startswith("list of "):
                return "list of " + volledig(t[len("list of "):])
            if t in BASIS:
                return t
            if "." in t:
                a, n = t.split(".", 1)
                return aliassen[a] + "." + n
            return module + "." + t

        blokken = re.findall(r"```catala(?:-metadata)?\n(.*?)```", tekst, re.S)
        for blok in blokken:
            regels = blok.split("\n")
            i = 0
            while i < len(regels):
                r = regels[i]
                m = re.match(r"declaration (structure|enumeration|scope) (\w+):", r)
                if not m:
                    i += 1
                    continue
                soort, naam = m.groups()
                sleutel = module + "." + naam
                i += 1
                velden = []
                while i < len(regels) and (regels[i].startswith("  ")
                                           or regels[i].strip() == ""):
                    if regels[i].strip():
                        velden.append(regels[i].strip())
                    i += 1
                if soort == "structure":
                    self.structuren[sleutel] = [
                        (f, volledig(t)) for f, t in
                        (re.match(r"data (\w+) content (.+)", v).groups()
                         for v in velden if v.startswith("data "))]
                elif soort == "enumeration":
                    cs = []
                    for v in velden:
                        m2 = re.match(r"-- (\w+)(?: content (.+))?", v)
                        if m2:
                            c, t = m2.groups()
                            cs.append((c, volledig(t) if t else None))
                    self.enums[sleutel] = cs
                else:
                    s = {"invoer": {}, "context": {}, "uitvoer": {}}
                    for v in velden:
                        m2 = re.match(
                            r"(input|context output|context|output|output input)"
                            r" (\w+) content (.+)", v)
                        if not m2 or "depends on" in v:
                            continue
                        rol, f, t = m2.groups()
                        t = volledig(t)
                        if rol == "input":
                            s["invoer"][f] = t
                        elif rol == "context":
                            s["context"][f] = t
                        elif rol == "context output":
                            s["context"][f] = t
                            s["uitvoer"][f] = t
                        else:
                            s["uitvoer"][f] = t
                    self.scopes[sleutel] = s

    def scope(self, naam):
        kandidaten = [k for k in self.scopes if k == naam or k.endswith("." + naam)]
        if len(kandidaten) != 1:
            raise SystemExit(f"Onbekende of dubbelzinnige berekening: {naam} ({kandidaten})")
        return kandidaten[0]


# ---------------------------------------------------------------------------
# YAML-waarden omzetten naar Catala-letterlijke waarden
# ---------------------------------------------------------------------------

def geld(w):
    d = Decimal(str(w)).quantize(Decimal("0.01"))
    teken = "-" if d < 0 else ""
    return f"{teken}${abs(d):,.2f}"


def decimaal(w):
    s = str(Decimal(str(w)))
    return s if "." in s else s + ".0"


class Omzetter:
    def __init__(self, decl):
        self.decl = decl
        self.modules = set()   # modules waarvan typenamen gebruikt worden

    def waarde(self, t, w, pad):
        if t == "money":
            return geld(w)
        if t == "decimal":
            return decimaal(w)
        if t == "integer":
            if not isinstance(w, int) or isinstance(w, bool):
                raise SystemExit(f"{pad}: geheel getal verwacht, kreeg {w!r}")
            return str(w)
        if t == "boolean":
            if not isinstance(w, bool):
                raise SystemExit(f"{pad}: true of false verwacht, kreeg {w!r}")
            return "true" if w else "false"
        if t == "date":
            if not isinstance(w, datetime.date):
                raise SystemExit(f"{pad}: datum (JJJJ-MM-DD) verwacht, kreeg {w!r}")
            return f"|{w.isoformat()}|"
        if t.startswith("list of "):
            if not isinstance(w, list):
                raise SystemExit(f"{pad}: lijst verwacht")
            el = t[len("list of "):]
            return "[" + "; ".join(self.waarde(el, x, f"{pad}[{i}]")
                                    for i, x in enumerate(w)) + "]"
        if t in self.decl.structuren:
            return self.structuur(t, w or {}, pad)
        if t in self.decl.enums:
            return self.enum(t, w, pad)
        raise SystemExit(f"{pad}: onbekend type {t}")

    def structuur(self, t, w, pad):
        if not isinstance(w, dict):
            raise SystemExit(f"{pad}: structuur {t} verwacht")
        velden = self.decl.structuren[t]
        self.modules.add(t.split(".")[0])
        onbekend = set(w) - {f for f, _ in velden}
        if onbekend:
            raise SystemExit(f"{pad}: onbekende velden {sorted(onbekend)} voor {t}")
        delen = []
        for f, ft in velden:
            if f in w:
                delen.append(f"-- {f}: {self.waarde(ft, w[f], pad + '.' + f)}")
            else:
                delen.append(f"-- {f}: {self.standaard(ft, pad + '.' + f)}")
        return f"{t} {{ " + " ".join(delen) + " }"

    def standaard(self, t, pad):
        """Standaardwaarde voor een weggelaten veld van een structuur."""
        if t == "money":
            return "$0"
        if t == "boolean":
            return "false"
        if t.startswith("list of "):
            return "[]"
        if t in self.decl.enums:
            c, inhoud = self.decl.enums[t][0]
            if inhoud is None:
                self.modules.add(t.split(".")[0])
                return f"{t}.{c}"
        raise SystemExit(f"{pad}: verplicht veld ontbreekt (type {t})")

    def enum(self, t, w, pad):
        cs = dict(self.decl.enums[t])
        self.modules.add(t.split(".")[0])
        if isinstance(w, str):
            if w not in cs or cs[w] is not None:
                raise SystemExit(f"{pad}: {w!r} is geen waarde van {t} zonder inhoud")
            return f"{t}.{w}"
        if isinstance(w, dict) and len(w) == 1:
            (c, inhoud), = w.items()
            if c not in cs or cs[c] is None:
                raise SystemExit(f"{pad}: {c!r} is geen waarde van {t} met inhoud")
            return f"{t}.{c} content ({self.waarde(cs[c], inhoud, pad + '.' + c)})"
        raise SystemExit(f"{pad}: waarde van {t} verwacht")

    def uitvoertype(self, scope, veldpad, pad):
        t = self.decl.scopes[scope]["uitvoer"].get(veldpad[0])
        if t is None:
            raise SystemExit(f"{pad}: {veldpad[0]} is geen uitvoer van {scope}")
        for f in veldpad[1:]:
            velden = dict(self.decl.structuren.get(t, []))
            if f not in velden:
                raise SystemExit(f"{pad}: {t} heeft geen veld {f}")
            t = velden[f]
        return t


# ---------------------------------------------------------------------------
# Catala-bestand schrijven
# ---------------------------------------------------------------------------

def scopenaam(bestand, i):
    return "Geval" + "".join(d.capitalize() for d in bestand.split("_")) + f"{i:02d}"


def genereer(yamlpad, decl):
    naam = yamlpad.stem
    gevallen = yaml.safe_load(yamlpad.read_text(encoding="utf-8"))
    omz = Omzetter(decl)
    modules = set()
    stukken = []
    for i, g in enumerate(gevallen, 1):
        pad = f"{yamlpad.name}#{i} ({g.get('name', '?')})"
        onbekend = set(g) - {"name", "description", "reference", "law", "period",
                             "calculation", "input", "output"}
        if onbekend:
            raise SystemExit(f"{pad}: onbekende sleutels {sorted(onbekend)}")
        scope = decl.scope(g["calculation"])
        module = scope.split(".")[0]
        modules.add(module)
        s = decl.scopes[scope]
        invoer = g.get("input") or {}
        toegelaten = {**s["invoer"], **s["context"]}
        onbekend = set(invoer) - set(toegelaten)
        if onbekend:
            raise SystemExit(f"{pad}: onbekende invoer {sorted(onbekend)} voor {scope}")
        ontbrekend = set(s["invoer"]) - set(invoer)
        if ontbrekend:
            raise SystemExit(f"{pad}: ontbrekende invoer {sorted(ontbrekend)} voor {scope}")
        sn = scopenaam(naam, i)
        r = [f"## {g['name']}", ""]
        if g.get("reference"):
            r += [f"Bron: `{g['reference']}`.", ""]
        r += ["```catala", "#[test]", f"declaration scope {sn}:",
              f"  output r content {scope}", "", f"scope {sn}:",
              f"  definition r equals output of {scope} with {{"]
        for f, w in invoer.items():
            r.append(f"    -- {f}: {omz.waarde(toegelaten[f], w, pad + ' invoer ' + f)}")
        r.append("  }")
        if not g.get("output"):
            raise SystemExit(f"{pad}: geen uitvoer")
        for f, w in g["output"].items():
            veldpad = f.split(".")
            t = omz.uitvoertype(scope, veldpad, pad + " uitvoer " + f)
            if t == "boolean":
                r.append(f"  assertion {'' if w else 'not '}r.{f}")
            else:
                r.append(f"  assertion (r.{f} = {omz.waarde(t, w, pad + ' uitvoer ' + f)})")
        r += ["```", ""]
        stukken.append("\n".join(r))
    kop = [f"> Using {m}" for m in sorted(modules | omz.modules)]
    tekst = ("\n\n".join(kop) + "\n\n"
             + f"# Gegenereerd uit tests/gevallen/{yamlpad.name}\n\n"
             + "Niet met de hand aanpassen: dit bestand wordt gemaakt door\n"
             + "`python3 tools/gevallen.py`. Pas de YAML aan.\n\n"
             + "\n".join(stukken))
    return UIT / f"gevallen_{naam}.catala_en", tekst


def main():
    controleer = "--controleer" in sys.argv[1:]
    decl = Declaraties()
    for p in sorted(SRC.glob("*.catala_en")):
        decl.lees(p)
    fouten = 0
    for y in sorted(GEVALLEN.glob("*.yaml")):
        uit, tekst = genereer(y, decl)
        if controleer:
            if not uit.exists() or uit.read_text(encoding="utf-8") != tekst:
                print(f"verouderd: {uit.relative_to(ROOT)}")
                fouten += 1
        else:
            uit.write_text(tekst, encoding="utf-8")
            print(f"geschreven: {uit.relative_to(ROOT)}")
    sys.exit(1 if fouten else 0)


if __name__ == "__main__":
    main()
