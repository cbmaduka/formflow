
#!/usr/bin/env bash
set -Eeuo pipefail

cd /opt/formflow

exec 9>.deployment.lock
flock -n 9 || {
    echo "Another deployment is running."
    exit 1
}

TARGET="${1:-}"

if [[ "$TARGET" == "rollback" ]]; then
    TARGET=$(cat previous-release)
fi

if [[ ! "$TARGET" =~ ^[a-f0-9]{40}$ ]]; then
    echo "Invalid release version."
    exit 1
fi

CURRENT=$(cat current-release)

check_health() {
    local expected="$1"

    for attempt in $(seq 1 30); do
        if curl -fsS http://localhost:8080/api/health \
            | python3 -c '
import json, sys
data = json.load(sys.stdin)
assert data["status"] == "healthy"
assert data["database"] == "connected"
assert data["version"] == sys.argv[1]
' "$expected" 2>/dev/null; then
            return 0
        fi

        sleep 5
    done

    return 1
}

start_release() {
    APP_VERSION="$1" docker compose up -d \
        --no-build \
        --pull never \
        --force-recreate \
        --no-deps frontend backend
}

echo "Current release: $CURRENT"
echo "Target release: $TARGET"

if [[ "$CURRENT" == "$TARGET" ]]; then
    check_health "$TARGET"
    echo "Requested release is already running."
    exit 0
fi

APP_VERSION="$TARGET" docker compose pull frontend backend

if start_release "$TARGET" && check_health "$TARGET"; then

    sed -i "s/^APP_VERSION=.*/APP_VERSION=$TARGET/" .env

    printf '%s\n' "$CURRENT" > previous-release
    printf '%s\n' "$TARGET" > current-release

    echo "Deployment successful."
    echo "Previous release: $CURRENT"
    echo "Current release: $TARGET"

    docker compose ps
    docker compose images
    curl -fsS http://localhost:8080/api/health

else

    echo "Deployment failed. Restoring $CURRENT"

    if start_release "$CURRENT" && check_health "$CURRENT"; then
        echo "Automatic rollback successful."
    else
        echo "CRITICAL: Automatic rollback failed."
    fi

    exit 1
fi
