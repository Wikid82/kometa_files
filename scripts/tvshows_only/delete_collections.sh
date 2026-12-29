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
    kometateam/kometa:nightly@sha256:482f055a10c01a02dd2e9f1e0c3e6550bffc985f5adb203b320ad183d054015b \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
