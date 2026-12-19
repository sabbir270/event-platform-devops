# Event Platform – Django REST API with Docker, CI/CD and AWS

A REST API for creating events and registering for them, packaged and deployed the way
production teams do it: Docker containers, automated tests and builds with GitHub Actions,
and deployment to an AWS EC2 server behind Nginx.

## Architecture

```mermaid
flowchart LR
    dev[Developer] -- git push --> gh[GitHub]
    gh --> ci[GitHub Actions<br/>lint + tests]
    ci --> build[Build Docker image]
    build --> ghcr[(GitHub Container<br/>Registry)]
    ci -- SSH deploy --> ec2
    subgraph ec2[AWS EC2 - Ubuntu]
        nginx[Nginx :80] --> web[Django + Gunicorn :8000]
        web --> db[(PostgreSQL)]
    end
    ghcr -- docker pull --> web
    user[API client] --> nginx
```

## Tech stack
Python 3.12 · Django · Django REST Framework · PostgreSQL 16 · Gunicorn · Nginx ·
Docker / Docker Compose · GitHub Actions · GitHub Container Registry · AWS EC2 · pytest · ruff

## API

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/api/events/?search=bamberg` | – | List and search events |
| POST | `/api/events/` | Token | Create an event |
| GET/PUT/DELETE | `/api/events/{id}/` | Token (organizer) | Read, update, delete |
| POST | `/api/events/{id}/register/` | Token | Register (409 if full or already registered) |
| POST | `/api/token/` | – | Get a token with username + password |
| GET | `/health/` | – | Health check |

## Run locally

```bash
cp .env.example .env          # then edit the passwords
docker compose up --build
# open http://localhost/api/events/
docker compose exec web python manage.py createsuperuser
```

Without Docker:
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python manage.py migrate && python manage.py runserver
pytest
```

## CI/CD pipeline
On every push: **lint (ruff) → tests (pytest)**.
On `main`: **build Docker image → push to GHCR → deploy to EC2 over SSH**.
Deployment runs only when the `EC2_HOST`, `EC2_USER` and `EC2_SSH_KEY` repository secrets exist.

## Deploy to AWS
See [deploy/AWS.md](deploy/AWS.md).
