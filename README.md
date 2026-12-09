# FormFlow

## Project Overview

FormFlow is a containerized three-tier feedback management application developed as part of the Cloud and DevOps Bootcamp Capstone Project.

The project demonstrates automated application deployment, container orchestration, version tracking, secure secret management and production rollback.

## Application Architecture

| Tier | Technology | Responsibility |
|---|---|---|
| Frontend | HTML, CSS, JavaScript and Nginx | User interface and API request forwarding |
| Backend | Python, Flask and Gunicorn | Application logic, API endpoints and database communication |
| Database | PostgreSQL | Persistent feedback storage |

The three tiers operate in separate Docker containers and communicate through Docker networks.

## Technology Stack

- Docker
- Docker Compose
- Docker Hub
- GitHub Actions
- Oracle Cloud Infrastructure
- Ubuntu 22.04 LTS
- PostgreSQL
- Git and GitHub

## Production Environment

- Cloud Provider: Oracle Cloud Infrastructure
- Region: South Africa Central (Johannesburg)
- Operating System: Ubuntu 22.04 LTS
- Application Port: 8080
- Deployment Method: Automated SSH deployment

Live Application: http://129.151.180.189:8080

The application uses HTTP for demonstration purposes. Real personal or confidential information should not be submitted.

## Project Structure

```
FormFlow/
├── .github/
│   └── workflows/
│       └── deploy.yml
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   ├── nginx.conf
│   └── Dockerfile
├── database/
│   └── init.sql
├── documentation/
│   ├── Design_Worksheet.md
│   └── Incident_Report.md
├── evidence/
├── scripts/
│   └── deploy.sh
├── .env.example
├── .gitattributes
├── .gitignore
├── docker-compose.yml
└── README.md
```

## Local Deployment

Clone the repository and navigate to the project directory.

Create a local `.env` file using `.env.example` as a template. Configure a secure database password, Docker Hub username and application version.

Start the application:

```bash
docker compose up -d --build
```

Access the application at:

http://localhost:8080

## Docker Image Versioning

Frontend and backend production images are tagged using the full Git commit SHA rather than the latest tag.

Docker Hub repositories:

- cmaduka1012/formflow-frontend
- cmaduka1012/formflow-backend

The application displays its running backend version through the user interface and version API.

## CI/CD Pipeline

The GitHub Actions workflow is triggered when changes are pushed to the main branch.

The pipeline is configured to:

1. Check out the source code.
2. Authenticate with Docker Hub.
3. Build versioned Docker images.
4. Publish images to Docker Hub.
5. Establish a secure SSH connection.
6. Deploy the selected release to Oracle Cloud.
7. Verify application health and the deployed version.

## Rollback Procedure

Connect to the production server using the authorized deployment account.

```bash
cd /opt/formflow
```

Identify the current and previous releases:

```bash
cat current-release
cat previous-release
```

Execute rollback:

```bash
bash deploy.sh rollback
```

Verify the restored release:

```bash
docker compose ps
docker compose images
curl -fsS http://localhost:8080/api/health
```

The rollback mechanism restores previously published application images without deleting the PostgreSQL database volume.

## Health and Version Endpoints

- `/api/health` - Application health and database connectivity.
- `/api/version` - Running application version.
- `/api/feedback` - Feedback retrieval and submission.

## Security and Secret Management

Sensitive credentials are excluded from version control.

Database credentials are stored in a protected environment file on the production server.

Docker Hub credentials and automated deployment SSH credentials are stored in GitHub Actions Secrets.

SSH host verification is enabled. The backend and database ports are not publicly exposed.

## Database Persistence

PostgreSQL uses a named Docker volume to preserve feedback records during container recreation, application deployment and rollback.

Database volumes must not be deleted during routine deployments or rollback operations.

## Scope and Limitations

The deployment pipeline manages application image releases. Database schema migrations and infrastructure configuration changes require separate management.

The production environment uses a single cloud server without a separate staging environment.

## Supporting Documentation

- Design Worksheet
- Incident Report
- Production Deployment Evidence
- Rollback Verification Evidence

## Project Repository

https://github.com/cbmaduka/formflow