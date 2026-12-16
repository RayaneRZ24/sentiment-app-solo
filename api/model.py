"""Raccord entre l'API et le modèle entraîné, configurable par MODEL_PATH."""
import os
from pathlib import Path

from api.schemas import ApiLabel, ApiPrediction
from sentiment_app import predict as prediction_module
from sentiment_app.predict import ModelLabel

MODEL_PATH = Path(os.getenv("MODEL_PATH", str(prediction_module.MODELE)))
SEUIL_ABSTENTION = 0.60
ETIQUETTES: dict[ModelLabel, ApiLabel] = {"negative": "NEGATIVE", "positive": "POSITIVE"}
charger_modele = prediction_module.charger_modele
_predict = prediction_module.predict


class SentimentClassifier:
    """Enveloppe le modèle TP2 avec le contrat de l'API."""

    model_name = "tfidf-logreg (TP2, modèle configurable)"

    def __init__(self) -> None:
        prediction_module.MODELE = MODEL_PATH
        vider_cache = getattr(charger_modele, "cache_clear", None)
        if vider_cache is not None:
            vider_cache()
        pipeline = charger_modele()
        if set(pipeline.classes_) != set(ETIQUETTES):
            raise ValueError("classes du modèle incompatibles : negative et positive attendues")

    def predict(self, text: str) -> ApiPrediction:
        resultat = _predict(text)
        label: ApiLabel = "INDETERMINE" if resultat["score"] < SEUIL_ABSTENTION else ETIQUETTES[resultat["label"]]
        return {"label": label, "score": resultat["score"], "text": text[:100]}


def load_model() -> SentimentClassifier:
    return SentimentClassifier()
