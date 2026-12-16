"""Appel LLM avec sortie JSON validée par un schéma Pydantic, et relance ciblée."""
from __future__ import annotations

import json
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from llm.client import LLMClient

T = TypeVar("T", bound=BaseModel)


def schema_compact(schema: type[BaseModel]) -> dict[str, Any]:
    """Produit un gabarit JSON lisible à partir des champs Pydantic."""
    source = schema.model_json_schema()
    definitions = source.get("$defs", {})

    def gabarit(node: Any) -> Any:
        if isinstance(node, dict):
            reference = node.get("$ref")
            if reference:
                return gabarit(definitions[reference.rsplit("/", 1)[-1]])
            kind = node.get("type")
            if kind == "object":
                return {name: gabarit(field) for name, field in node.get("properties", {}).items()}
            if kind == "array":
                return [gabarit(node.get("items", {}))]
            if kind == "string":
                return "texte"
            if kind == "boolean":
                return False
            if kind in {"number", "integer"}:
                return 0.5 if kind == "number" else 1
        return None

    return gabarit(source)


def ask_structured(
    llm: LLMClient, schema: type[T], system: str, user: str, *, essais: int = 2, schema_strict: bool = False
) -> T:
    """Renvoie une instance validée de `schema`, ou lève la dernière erreur après `essais` tentatives."""
    exemple = json.dumps(schema_compact(schema), ensure_ascii=False, separators=(",", ":"))
    consigne = (
        "Réponds uniquement avec l'objet JSON final, sans recopier cette consigne ni son gabarit. "
        "Garde les mêmes noms de champs et types que dans ce gabarit :\n" + exemple
    )
    system_complet = system + "\n\n" + consigne
    message = user
    derniere_erreur: Exception | None = None
    for _ in range(essais):
        options: dict[str, Any] = {"json_mode": True}
        if schema_strict:
            options.update(json_schema=schema.model_json_schema(), json_schema_name=schema.__name__)
        brut = llm.chat(system_complet, message, **options)
        try:
            return schema.model_validate_json(brut)
        except (ValidationError, ValueError) as err:
            derniere_erreur = err
            message = (
                f"Ta réponse précédente était invalide :\n{brut}\n\n"
                f"Erreur de validation :\n{err}\n\nCorrige l'objet JSON et renvoie uniquement sa valeur."
            )
    assert derniere_erreur is not None
    raise derniere_erreur
