"""Recherche des passages du cours sans appeler le modèle de langage.

Usage : python scripts/t5_recherche.py "question" [TP7]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rag.retrieve import Retriever  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("question")
    parser.add_argument("tp", nargs="?", help="filtre facultatif, par exemple TP7")
    parser.add_argument("-k", type=int, default=4)
    args = parser.parse_args()
    for index, hit in enumerate(Retriever().search(args.question, k=args.k, tp=args.tp), start=1):
        print(f"{index}. score={hit.score:.3f} | {hit.source} | {hit.section}")
        print(f"   {hit.texte[:500]}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
