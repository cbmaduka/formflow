
# FORMFLOW PROJECT

## Phase 0: Design Worksheet

### Project Title

Dockerized 3-Tier Application with Full CI/CD

### Project Overview

FormFlow is a feedback management application that allows
users to submit and retrieve feedback through a web
interface.

The project will implement a three-tier containerized
architecture with automated deployment, version tracking,
secure secrets management and a reliable rollback
mechanism.

## 2.1 Tier Boundaries

### Frontend Container

Technologies:
- HTML
- CSS
- JavaScript
- Nginx

Responsibilities:
- Display the application interface.
- Collect user feedback.
- Send requests to the backend API through Nginx.
- Display responses returned by the backend.

The frontend is isolated so that interface changes can
be deployed independently of database operations.

### Backend Container

Technologies:
- Python
- Flask
- Gunicorn

Responsibilities:
- Receive and validate API requests.
- Process submitted feedback.
- Communicate with the PostgreSQL database.
- Provide application health and version endpoints.

The backend is isolated to protect business logic and
database credentials from direct public access.

### Database Container

Technology:
- PostgreSQL

Responsibilities:
- Store submitted feedback.
- Retrieve stored records.
- Maintain persistent application data.

The database will use a named Docker volume to ensure
that records survive container replacement and
application rollback.

The database will not be directly exposed to the internet.

### Architecture

User Browser
     |
     v
Frontend Container (Nginx)
     |
     v
Backend Container (Flask)
     |
     v
Database Container (PostgreSQL)
     |
     v
Persistent Docker Volume

All three services will be managed using Docker Compose
and deployed on a single Linux virtual machine.

Only the frontend web service will be publicly exposed.
SSH access will be restricted and secured.

## 2.2 Versioning and Tagging Strategy

Both frontend and backend Docker images will be tagged
using the full Git commit SHA associated with each build.

Image naming convention:

DOCKERHUB_USERNAME/formflow-frontend:GIT_COMMIT_SHA

DOCKERHUB_USERNAME/formflow-backend:GIT_COMMIT_SHA

The same commit SHA will identify the frontend and backend
images belonging to a particular application release.

The latest tag will not be used as the production
deployment identifier.

Existing release tags will not be overwritten.

### Production Version Identification

The production deployment will maintain:

- The currently deployed Git commit SHA.
- The previous known-good Git commit SHA.
- The corresponding Docker image references.
- Deployment timestamps and results.

The running version will be verified using Docker Compose,
Docker inspect and the application's version endpoint.

The deployment process will record the current release
only after successful health and smoke tests.

### CI/CD Strategy

When code is pushed to the main branch:

1. GitHub Actions checks out the source code.
2. Application tests are executed.
3. Frontend and backend Docker images are built.
4. Images are tagged using the Git commit SHA.
5. Images are pushed to Docker Hub.
6. GitHub Actions connects to the Linux VM using SSH.
7. The VM pulls the specified image versions.
8. Docker Compose deploys the new release.
9. Health and smoke tests verify the deployment.
10. The deployment result and version are recorded.

Deployments will be serialized to prevent overlapping
production updates.

No separate paid staging environment is required.
Pre-deployment testing will take place locally and
within GitHub Actions.

### Rollback Procedure

If a new deployment fails:

1. Identify the currently deployed release.
2. Retrieve the previous known-good release SHA.
3. Select the frontend and backend images associated
   with that release.
4. Pull the previous images from Docker Hub if required.
5. Update the deployment version configuration.
6. Recreate the frontend and backend containers using
   Docker Compose.
7. Preserve the existing PostgreSQL data volume.
8. Run application health and smoke tests.
9. Verify the restored application version.
10. Record the rollback result and capture evidence.

Application rollback will not delete the database volume.

Database changes must remain compatible with the
previous application release. Destructive schema changes
will not be included in the rollback demonstration.

## 2.3 Secrets Handling Plan

The following confidential credentials will be protected:

### Database Password

Stored in a protected environment file on the Linux VM.

It will be provided to the backend and database containers
at runtime and will not be included in application images.

### Docker Hub Access Token

Stored in GitHub Actions repository secrets.

Used by the CI/CD pipeline to authenticate and push images
to Docker Hub.

### SSH Private Key

Stored in GitHub Actions repository secrets.

Used to authenticate the automated deployment connection
to the Linux VM.

The corresponding public key will be installed on the VM.

The server host key will be verified during SSH connection.

### Server Connection Details

The deployment host and username will be stored in
GitHub Actions configuration or repository secrets.

### Security Measures

- No secrets will be hardcoded in Dockerfiles.
- No secrets will be committed to GitHub.
- The .env file will be excluded using .gitignore.
- An .env.example file will contain placeholders only.
- Production environment files will have restricted access.
- Docker Hub tokens will have limited permissions.
- Screenshots and logs will not expose confidential values.
- Database and backend ports will not be publicly exposed.

The proposed application does not require third-party
API keys.

## Design Justification

The proposed architecture provides separation of
responsibilities, independent container management,
traceable releases, automated deployment and a reliable
application rollback mechanism.

The design addresses the client's requirement to deliver
frequent updates while maintaining production stability
without purchasing a separate staging environment.
