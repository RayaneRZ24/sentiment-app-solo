# Rapport du TP6 — Docker et Docker Compose

**Projet individuel :** Ahmed Rayane Ramzi · **Date de vérification :** 16 décembre 2026

> Ce TP6 porte sur Docker/Compose. Le TP6 précédent du dépôt, consacré au paquet Python `.whl`, est conservé séparément.

## 1. Mesures

| Mesure | Valeur observée | Contrôle |
|---|---:|---|
| Contexte brut sans `.dockerignore` | 810,2 MiB de fichiers (calcul local ; build brut non envoyé) | T3 |
| Contexte v1 avec `.dockerignore` | 130,84 kB transmis par BuildKit | T3 |
| `.env` visible avec la v1 sans `.dockerignore` | Oui, attendu avec `COPY . .` ; non construit pour éviter d’envoyer les documents et données locales | T3 |
| Image v1 | 638 MB | T4 |
| Build v1 froid | 60,89 s | T4 |
| Build v1 après commentaire dans `api/main.py` | 53,98 s ; `pip install` est relancé | T4 |
| Image v2 | 638 MB | T5 |
| Build v2 froid | 48,98 s | T5 |
| Build v2 après changement de code | 2,50 s ; installation conservée dans le cache | T5 |
| Build v2 après changement de `requirements-api.txt` | 47,90 s ; installation relancée | T5 |
| Image v3 multi-étapes `sentiment-api:tp6` | 655 MB | T7 |

Le contexte brut est la somme des fichiers présents avant filtrage, mesurée localement. Le build avec `COPY . .` et sans exclusion n’a pas été lancé : il aurait envoyé le `.venv`, les documents, les captures, les données et `.env` au moteur Docker. Le contexte réellement transmis par la v1 est consigné dans `docs/verification/tp6-build-v1-froid.txt`.

La v3 n’est pas plus petite que la v2 sur ce projet : l’environnement Python d’exécution représente l’essentiel de l’image et reste nécessaire dans les deux cas. Le multi-stage sépare la construction de l’environnement et son exécution, sans retirer de dépendances utilisées à l’exécution.

## 2. Test de réception

```text
== Test de réception TP6 ==
1) Démarrage : docker compose up -d --wait --wait-timeout 180 --build
  [OK    ] docker compose up --wait (services healthy)
2) API
  [OK    ] GET /health répond 200 (code 200)
  [OK    ] l'API annonce son modèle
  [OK    ] POST /predict avis positif (pas NEGATIVE)
  [OK    ] POST /predict avis négatif (pas POSITIVE)
  [OK    ] POST /predict texte vide refusé (422) (code 422)
3) Interface
  [OK    ] Streamlit répond (/_stcore/health) (code 200)
4) Hygiène de l'image
  [OK    ] l'API ne tourne pas en root (uid 999)
  [OK    ] aucun .env dans l'image
5) Arrêt : docker compose down
Résultat : 9/9 vérifications réussies
```

Les tests ciblés `tests/test_api.py tests/test_tp6_conformite.py` donnent `26 passed` (dont les 20 tests de conformité). La sortie complète du smoke test est dans `docs/verification/tp6-smoke-test.txt` ; les journaux de build et les durées sont dans `docs/verification/tp6-build-*.txt`.

## 3. Réponses aux questions

**Q1 — Cache.** La v1 copie tout le dépôt avant `pip install`. Modifier `api/main.py` invalide donc la couche qui précède l’installation et celle-ci recommence (53,98 s mesurées). La v2 copie d’abord `requirements-api.txt`, installe les bibliothèques, puis copie le code. Un changement de code conserve l’installation (2,50 s). Un changement des dépendances invalide leur couche et relance `pip install` (47,90 s).

**Q2 — Réseau.** (a) Dans le conteneur, `127.0.0.1` ne désigne que le conteneur ; `0.0.0.0` permet à Docker de publier le port vers l’hôte. (b) Compose fournit un DNS interne : le nom de service `api` est résolu par `ui`. Le `localhost` de `ui` désignerait le conteneur UI lui-même.

**Q3 — Multi-étapes.** La v3 fait 655 MB contre 638 MB pour la v2. Ici, les bibliothèques Python nécessaires doivent de toute façon rester dans l’image finale. Les multi-stages réduisent fortement l’image lorsqu’on peut laisser dans l’étape builder des compilateurs, en-têtes ou fichiers temporaires qui ne servent pas à l’exécution.

**Q4 — Modèle.** Le volume permet de remplacer ou réentraîner le modèle sans reconstruire l’image et évite de distribuer ce fichier avec le code. En contrepartie, chaque poste doit disposer du bon fichier et d’un montage correct ; les versions de l’image et du modèle peuvent aussi ne pas correspondre. On peut embarquer le modèle dans une image de production versionnée et déployée comme un artefact indivisible, si sa taille et sa licence le permettent.

**Q5 — Hygiène et secrets.** Sans `.dockerignore`, le contexte inclurait l’environnement virtuel, le dépôt Git, les caches, les documents/captures, les données et `.env`. Cela alourdit le transfert, risque d’intégrer des données privées et peut exposer des secrets. `.dockerignore` exclut ces ressources ; `.env` est en plus ignoré par Git. Une vraie clé doit être fournie à l’exécution par une variable d’environnement ou le mécanisme de secrets du déploiement, jamais par `ENV` ou `ARG` dans le Dockerfile.

## 4. Difficultés rencontrées

| Symptôme | Cause | Correction |
|---|---|---|
| `no configuration file provided: not found` | Une première vérification Compose était lancée depuis le mauvais dossier | Se placer à la racine du dépôt solo avant les commandes Compose et pytest |
| Le binaire `mypy.exe` quitte sans sortie dans le hook Windows | Lanceur console local défaillant | Le hook utilise `python -m mypy api`, vérifié avec succès |
| Le chemin `MODEL_PATH` doit aussi servir aux commandes clientes historiques | Le code TP6 utilisait `SENTIMENT_MODELE` | `MODEL_PATH` est prioritaire et `SENTIMENT_MODELE` reste accepté pour la livraison `.whl` |

## 5. Extension facultative

L’image autonome qui embarque le modèle n’a pas été réalisée : le modèle reste dans un volume en lecture seule, comme demandé pour la configuration principale du TP.

## 6. Répartition du travail

| Membre | Contributions |
|---|---|
| Ahmed Rayane Ramzi | Travail individuel : configuration modèle, images Docker v1/v2/v3, Compose API/UI/MLflow optionnel, tests, mesures et rapport |


