"""Recalcule les chiffres principaux à partir des scores par personne.

Aucun signal EEG n'est nécessaire. Usage : python verifier_resultats.py
Dépendances : numpy, pandas.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ICI = Path(__file__).resolve().parent / "resultats"
FUSION, REFERENCE = "C + UBM 50/50", "Comportement"


def lire(chemin):
    return pd.read_csv(ICI / chemin, sep=";", encoding="utf-8-sig", float_precision="round_trip")


def ecart_par_personne(table):
    """Réussite équilibrée de la fusion moins celle du comportement, une valeur par personne."""
    tous = table[table["condition"] == "Tous"]
    large = tous.pivot(index="participant", columns="méthode", values="équilibrée_pct").sort_index()
    return (large[FUSION] - large[REFERENCE]).dropna().to_numpy()


def intervalle(ecarts, graine=20261228, tirages=10_000):
    """Intervalle à 95 % : on retire les personnes au hasard, avec remise, 10 000 fois."""
    rng = np.random.default_rng(graine)
    moyennes = rng.choice(ecarts, size=(tirages, len(ecarts)), replace=True).mean(axis=1)
    return np.percentile(moyennes, [2.5, 97.5])


def fausses_alertes(table):
    """Total des fausses alertes de la fusion, rapporté au total des bonnes réponses."""
    f = table[(table["condition"] == "Tous") & (table["méthode"] == FUSION)]
    return 100 * f["fausses_alertes"].sum() / f["corrects"].sum()


def controler(nom, individuels, comparaisons):
    table, publie = lire(individuels), lire(comparaisons)
    d = ecart_par_personne(table)
    bas, haut = intervalle(d)
    ligne = publie[(publie["condition"] == "Tous") & (publie["base"] == REFERENCE)
                   & (publie["indicateur"] == "équilibrée_pct")]
    if "site" in ligne:
        ligne = ligne[ligne["site"] == "Tous"]
    attendu = ligne[["différence", "IC_bas", "IC_haut"]].to_numpy(float)[0]
    accord = np.allclose([d.mean(), bas, haut], attendu, atol=1e-6)
    print(f"{nom} : {len(d)} personnes, gain {d.mean():.1f} points, IC 95 % [{bas:.1f} ; {haut:.1f}]")
    print(f"  gain chez {(d > 1e-10).sum()}, perte chez {(d < -1e-10).sum()}"
          f" | fausses alertes de la fusion : {fausses_alertes(table):.1f} %")
    print("  identique au tableau enregistré" if accord else "  DIFFÉRENT du tableau enregistré")
    return accord


if __name__ == "__main__":
    ok = [controler("Phase 1, ERP CORE", "phase1/individuels_32.csv", "phase1/comparaisons_32.csv"),
          controler("Phase 2, ds004883", "phase2/individuels_168.csv", "phase2/comparaisons_168.csv")]
    raise SystemExit(0 if all(ok) else 1)
