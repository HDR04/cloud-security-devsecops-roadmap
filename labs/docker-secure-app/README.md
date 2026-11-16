# Lab — Semaine 2 : Docker et sécurité des conteneurs

Petite application web (Python, bibliothèque standard uniquement) conteneurisée
deux fois : une image vulnérable à corriger, puis une image durcie.

## 0. Vérifier Docker

```bash
docker --version
docker run hello-world
```

Si Docker n'est pas installé : Docker Desktop (Windows) puis redémarrer le terminal.

## 1. Image vulnérable (point de départ)

```bash
docker build -f Dockerfile.vulnerable -t secure-app:vulnerable .
docker images secure-app
docker history secure-app:vulnerable   # repérer la couche ENV API_KEY
docker run -d -p 8000:8000 --name app-vuln secure-app:vulnerable
curl http://localhost:8000/            # "uid": 0  -> tourne en root
docker exec app-vuln whoami            # root
docker stop app-vuln && docker rm app-vuln
```

## 2. Image sécurisée (cible : < 150 Mo, non-root, sans secret)

```bash
docker build -t secure-app:secure .
docker images secure-app              # comparer vulnerable (~900 Mo) vs secure
docker history secure-app:secure
docker run -d -p 8000:8000 --name app-secure secure-app:secure
curl http://localhost:8000/            # "uid": 1000 (ou autre que 0)
curl http://localhost:8000/health
docker exec app-secure whoami          # app
docker stop app-secure && docker rm app-secure
```

## 3. Scan Trivy (rapport avant / après)

```bash
trivy image secure-app:vulnerable > trivy-vulnerable.txt
trivy image secure-app:secure > trivy-secure.txt
```

Si Trivy n'est pas installé : `https://aquasecurity.github.io/trivy/` (ou `choco install trivy` sur Windows).
Noter dans `notes/week-2.md` : nombre de vulnérabilités CRITICAL/HIGH avant et après, et ce qui a été corrigé.

## 4. Break/fix — les deux problèmes à corriger

1. **Secret en dur** : `ENV API_KEY=...` dans `Dockerfile.vulnerable`. Le corriger, c'est le retirer
   de l'image ; un vrai secret se passe à l'exécution (`-e API_KEY=...` ou variable
   d'environnement), jamais dans un `Dockerfile` ni dans un commit. Rappel S1 : si une vraie
   clé fuit, on la révoque — `.gitignore` ne suffit pas.
2. **Root** : ajouter un utilisateur dédié (`useradd`) et `USER app` — c'est ce que fait `Dockerfile`.

## 5. Bonus

```bash
docker compose up -d && curl http://localhost:8000/health && docker compose down
```

## Livrable

`labs/docker-secure-app/` (ce dossier) + `notes/week-2.md`, poussés via Pull Request
comme en Semaine 1 : branche `notes/week-2` ou `labs/docker-secure-app`, PR, fusion, puis
`git checkout main && git pull`.
