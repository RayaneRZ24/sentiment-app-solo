#!/usr/bin/env python
"""Pr?diction unitaire avec mod?le configurable pour le d?p?t ou le conteneur."""
import os
import sys
from functools import lru_cache
from pathlib import Path
from typing import Literal, TypedDict

import joblib

RACINE = Path(__file__).resolve().parents[1]

def chemin_modele() -> Path:
    """MODEL_PATH est la configuration Docker ; SENTIMENT_MODELE garde la compatibilit? client."""
    valeur = os.environ.get("MODEL_PATH") or os.environ.get("SENTIMENT_MODELE")
    return Path(valeur) if valeur else RACINE / "models" / "sentiment.joblib"

MODELE = chemin_modele()
ModelLabel = Literal["negative", "positive"]

class Prediction(TypedDict):
    label: ModelLabel
    score: float

@lru_cache(maxsize=1)
def charger_modele():
    """Charge le mod?le une seule fois par processus."""
    if not MODELE.exists():
        raise FileNotFoundError(f"mod?le introuvable : {MODELE}. Indiquez MODEL_PATH ou SENTIMENT_MODELE.")
    return joblib.load(MODELE)

def predict(texte: str) -> Prediction:
    """Renvoie {'label': 'positive'|'negative', 'score': float}."""
    if not isinstance(texte, str) or not texte.strip():
        raise ValueError("texte vide")
    pipeline = charger_modele()
    etiquette: ModelLabel = pipeline.predict([texte])[0]
    score = float(pipeline.predict_proba([texte]).max())
    return {"label": etiquette, "score": round(score, 4)}

def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    resultat = predict(" ".join(sys.argv[1:]))
    print(f"{resultat['label']} (confiance {resultat['score']:.0%})")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
