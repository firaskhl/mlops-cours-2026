"""Schémas du Lab 8 (PNG) : flux du lab, de la chaîne MLOps aux preuves d'audit.

Régénérer (depuis la racine du repo) :
    uv run --no-project --with matplotlib python tools/diagrams/lab8_diagrams.py
Sortie : labs/m8-governance/img/*.png
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from lab0_diagrams import (  # noqa: E402
    LIGHT, NAVY, ORANGE, PALE_NAVY, PALE_ORANGE, PALE_TEAL, TEAL, WHITE,
    arrow, box, canvas, plt, title,
)

OUT = Path(__file__).resolve().parents[2] / "labs" / "m8-governance" / "img"
RED = "#DC2626"
PALE_RED = "#FEE2E2"


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, dpi=150, facecolor=WHITE)
    plt.close(fig)


def flux_lab8():
    fig, ax = canvas(16, 7)
    title(ax, "Le Lab 8 en un coup d'œil",
          "Un audit complet : chaque étape produit une preuve qu'un auditeur ou un client pourrait demander.")
    steps = [
        ("1", "Trivy", "image scannée\npuis durcie\n(distroless)"),
        ("2", "ModelScan", "pickle piégé\nvs ONNX\nvs skops"),
        ("3", "Fairlearn", "refus par\ngroupe, au\nseuil réel"),
        ("4", "Atténuer", "3 stratégies\ncoût métier\nvs équité"),
        ("5", "SHAP", "global +\n3 clients +\ncontrefactuel"),
        ("6", "Model Card", "11 sections,\nchiffres réels"),
        ("7", "RBAC", "droits\nminimaux\n(par Git)"),
        ("8", "Secrets", "External\nSecrets\nOperator"),
        ("9", "AI Act", "rapport de\nconformité\nsourcé"),
    ]
    for k, (num, name, sub) in enumerate(steps):
        x = 2 + k * 17.5
        cluster = k in (6, 7)
        box(ax, x, 12, 15.5, 36, name, sub, fill=PALE_NAVY if cluster else PALE_TEAL,
            edge=NAVY if cluster else TEAL, ssize=8.5, tsize=10.5)
        ax.text(x + 7.75, 51, num, ha="center", fontsize=13, color=NAVY if cluster else TEAL,
                fontweight="bold")
        if k:
            arrow(ax, x - 2.2, 30, x, 30, "", color=NAVY, lw=1.2)
    ax.text(55, 4, "Étapes 1 à 6 et 9 : MLflow + l'image du Lab 4 suffisent", ha="center", fontsize=11.5,
            color=TEAL, fontweight="bold")
    ax.text(124, 4, "Étapes 7-8 : cluster + Lab 6", ha="center", fontsize=11.5, color=NAVY,
            fontweight="bold")
    save(fig, "00-lab8-flux.png")


def preuves():
    fig, ax = canvas(16, 9)
    title(ax, "De la chaîne MLOps aux preuves de conformité",
          "La conformité n'est pas un rapport écrit à la fin : chaque module a produit une preuve.")
    rows = [
        ("Traçabilité", "DVC + MLflow (Modules 1-2)", "documentation technique (AI Act art. 11)"),
        ("Qualité des données", "Great Expectations, dérive (Module 3)", "gouvernance des données (art. 10)"),
        ("Sécurité", "Trivy, ModelScan, ONNX, RBAC, secrets", "robustesse, cybersécurité (art. 15)"),
        ("Équité", "Fairlearn : taux de refus par groupe", "non-discrimination ; Model Card"),
        ("Explication", "SHAP : global + par client", "droit à l'explication (RGPD, CJUE 2025)"),
        ("Surveillance", "Prometheus, Evidently, logs (Module 7)", "journaux (art. 12), suivi post-déploiement"),
    ]
    ax.text(18, 72, "Ce qu'on vérifie", ha="center", fontsize=12, color=NAVY, fontweight="bold")
    ax.text(72, 72, "Outil ou module du cours", ha="center", fontsize=12, color=NAVY, fontweight="bold")
    ax.text(130, 72, "Preuve demandée", ha="center", fontsize=12, color=NAVY, fontweight="bold")
    for k, (a, b, c) in enumerate(rows):
        y = 61 - k * 10.5
        box(ax, 4, y, 28, 8, a, "", fill=PALE_ORANGE, edge=ORANGE, tsize=10.5)
        box(ax, 44, y, 56, 8, b, "", fill=PALE_TEAL, edge=TEAL, tsize=10)
        box(ax, 110, y, 46, 8, c, "", fill=LIGHT, edge=NAVY, tsize=9.5)
        arrow(ax, 32, y + 4, 44, y + 4, "", color=NAVY, lw=1.1)
        arrow(ax, 100, y + 4, 110, y + 4, "", color=NAVY, lw=1.1)
    save(fig, "01-preuves.png")


if __name__ == "__main__":
    flux_lab8()
    preuves()
    print(f"OK : {OUT}")
