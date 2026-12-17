"""Bedragen in cent.

OpenFisca bewaart kommagetallen als float32. Daarin passen boven ongeveer
65.000 euro geen centen meer, en ook tussenresultaten verliezen
nauwkeurigheid. Alle bedragen zijn daarom gehele getallen in cent
(value_type int, unit "cent"); binnen een formule wordt in float64 gerekend
en daarna afgerond.
"""

import numpy as np

EENHEID = "cent"


def euro(bedrag_in_cent):
    """Van cent naar euro, als float64."""
    return np.asarray(bedrag_in_cent, dtype=np.float64) / 100


def cent(bedrag_in_euro):
    """Van euro naar cent, afgerond met een halve cent naar boven (zoals Catala)."""
    return np.floor(np.asarray(bedrag_in_euro, dtype=np.float64) * 100 + 0.5 + 1e-7).astype(np.int64)
