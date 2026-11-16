# Week 2 — Docker et sécurité des conteneurs

## What I built
- Petite appli web Python (stdlib only, endpoints `/` et `/health`) conteneurisée deux fois : une image vulnérable et une image sécurisée.
- Docker 29.9.2 sur WSL (Docker Desktop), `docker run hello-world` OK.
- Image vulnérable (`python:3.12`, `Dockerfile.vulnerable`) : 412 Mo de contenu (1,6 Go d'usage disque), build ~337 s. L'estimation roadmap de ~900 Mo ne correspond pas à la mesure réelle : 412 Mo.
- Image sécurisée (`python:3.12-slim`, multi-stage, `Dockerfile`) : 43,3 Mo de contenu (177 Mo disque) — environ 10 fois plus petite, largement sous la cible de 150 Mo.
- Les deux images tournent et répondent sur `http://localhost:8000/` ; `/health` renvoie `{"status": "ok"}`.

## What I broke / fixed
- Root : l'image vulnérable tourne en `root` (curl `"uid": 0`, `whoami` = `root`). L'image sécurisée tourne avec l'utilisateur dédié `app` (curl `"uid": 999`, `whoami` = `app`).
- Secret en dur : `ENV API_KEY=sk-fake-...` visible dans `docker history` de l'image vulnérable, avec le warning Docker `SecretsUsedInArgOrEnv`. Retiré de l'image sécurisée (aucun secret dans le Dockerfile).
- Vulnérabilités Trivy (image officielle `aquasec/trivy:0.76.0`, scan des paquets OS) :
  - Vulnérable : Total 2742 (UNKNOWN 110, LOW 1306, MEDIUM 824, HIGH 487, CRITICAL 15)
  - Sécurisée : Total 211 (UNKNOWN 5, LOW 65, MEDIUM 93, HIGH 48, CRITICAL 0)
  - CRITICAL : 15 → 0 ; HIGH : 487 → 48 (-90 %) ; total -92 %.
  - La 2e cible du scan (code Python de l'appli) est identique dans les deux images : Total 6 (LOW 1, MEDIUM 5, HIGH 0, CRITICAL 0) — normal, le code n'a pas changé.
  - Rapports complets : `labs/docker-secure-app/trivy-vulnerable.txt` et `trivy-secure.txt`.
- Il reste 48 HIGH dans l'image sécurisée (paquets de la base slim) : non corrigés, à suivre — la base slim réduit la surface mais ne donne pas zéro faille.

## What I can explain without notes
- Multi-stage build : on construit dans une image complète et on ne garde que l'essentiel dans l'image finale — c'est ce qui fait passer de 412 Mo à 43,3 Mo.
- Pourquoi non-root : si l'appli est compromise, l'attaquant n'a que les droits d'un simple utilisateur, pas ceux de l'administrateur du conteneur.
- Ce que Trivy détecte : il liste les paquets installés dans l'image et les compare à une base de failles connues (CVE), classées par gravité (LOW → CRITICAL).
- Pourquoi `docker history` expose un secret : chaque instruction `ENV` devient une couche de l'image, lisible par quiconque a l'image.

## Blocked / next step
- Rien de bloqué.
- Semaine 3 — CI/CD avec GitHub Actions.
