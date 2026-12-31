#!/bin/bash

set -a
source "$(dirname "$0")/../.env"
set +a

# renovate: datasource=docker
docker run \
    --name kometa_run \
    --rm -it \
    -v "${KOMETA_CONFIG_DIR}:/config:rw" \
    -e TZ="${TZ}" \
    kometateam/kometa:v3.0.0@sha256:e34dcd458150295e505827d21edd5e359d148b16bb3ce821bf8aa6ec9a3ff073 \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
