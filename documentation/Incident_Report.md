# FormFlow Incident Report

## 1. Incident Overview

**Incident:** Docker Hub DNS Resolution Failure

**Environment:** Windows, Docker Desktop and WSL2

**Severity:** Medium

**Status:** Operational recovery achieved

**Affected Components:** Docker image builds, image downloads and local application deployment.

## 2. Symptoms

During the deployment of the three-tier FormFlow application, Docker failed to download the PostgreSQL image from Docker Hub. A similar error subsequently occurred while building the frontend image.

The following error was reported:

`dial tcp: lookup auth.docker.io: no such host`

This prevented Docker from obtaining the authentication token required to retrieve container images and temporarily blocked application deployment.

## 3. Investigation Trail

| Investigation | Finding |
|---|---|
| Reviewed Docker error output | Identified a DNS resolution failure involving auth.docker.io. |
| Tested DNS using the default DNS server | The request initially timed out, indicating a DNS connectivity or resolution problem. |
| Tested DNS using Google's public DNS server, 8.8.8.8 | Domain resolution succeeded, indicating that the domain was accessible through an alternative DNS resolver. |
| Retried Docker Compose | The failure persisted despite successful DNS resolution from Windows. |
| Restarted Docker Desktop and WSL | Refreshed the container runtime and its networking environment. |
| Retried the PostgreSQL image download | The image was successfully downloaded. |
| Relaunched Docker Compose | All three application containers started successfully. |

## 4. Root Cause

The immediate cause was a DNS resolution failure within the Docker networking environment, which prevented communication with Docker Hub's authentication service. The precise underlying cause of the intermittent DNS failure was not conclusively established.

## 5. Resolution

The following recovery measures were used:

- Troubleshot DNS resolution using an alternative public DNS server.
- Restarted Docker Desktop and the WSL environment.
- Retried downloading the required container images.
- Relaunched the application using Docker Compose.
- Verified application health and database connectivity.

## 6. Before and After Evidence

### Before Resolution

Docker reported:

`failed to fetch oauth token`

`lookup auth.docker.io: no such host`

The PostgreSQL image could not be downloaded, preventing successful deployment.

### After Resolution

Docker Compose reported:

- Frontend image: Built
- Backend image: Built
- Database container: Healthy
- Backend container: Healthy
- Frontend container: Started

The application subsequently became accessible locally, and feedback submission and database persistence tests were completed successfully.

## 7. Design Reflection

The original three-tier architecture did not directly cause the DNS failure. However, the deployment depended on external container registries being accessible.

Separating the application into frontend, backend and database containers made it easier to identify the affected dependency without modifying application source code.

Versioned Docker images and persistent database volumes also reduced the risk of losing application state during recovery.

## 8. Preventive Measures

Future improvements include:

- Checking DNS and registry connectivity before deployment.
- Downloading required images before replacing running containers.
- Retaining previously working application images for rollback.
- Using deployment health checks and automated failure detection.
- Investigating recurring DNS failures to establish a permanent resolution.

## 9. Conclusion

The incident demonstrated the importance of reliable network connectivity, dependency management, versioned container images and systematic troubleshooting in a DevOps environment.

Operational recovery was successful, although permanent resolution of the intermittent DNS issue has not been independently established.