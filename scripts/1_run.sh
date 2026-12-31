#!/bin/bash

set -a
source "$(dirname "$0")/.env"
set +a

# renovate: datasource=docker
docker run \
    --name kometa_run \
    --rm -it \
    -v "${KOMETA_CONFIG_DIR}:/config:rw" \
    -e TZ="${TZ}" \
    kometateam/kometa:v3.0.0@sha256:f0142fac62b0f77f867ef6eacf074b52ec50387b83d6c87e45c62de31064a106 \
    --run
