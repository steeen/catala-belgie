from openfisca_core.entities import build_entity

Aanslag = build_entity(
    key="aanslag",
    plural="aanslagen",
    label="Eén aanslag in de personenbelasting: een belastingplichtige die alleen wordt belast, met de kinderen ten laste.",
    roles=[
        {"key": "belastingplichtige", "plural": "belastingplichtigen",
         "label": "Belastingplichtige", "max": 1},
        {"key": "kind", "plural": "kinderen", "label": "Kind ten laste"},
    ],
)

Persoon = build_entity(
    key="persoon",
    plural="personen",
    label="Een persoon",
    is_person=True,
)

entities = [Aanslag, Persoon]
