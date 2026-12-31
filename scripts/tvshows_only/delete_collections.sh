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
    kometateam/kometa:nightly@sha256:e1f955a70466c2a4cad16bb64f14ed6f594ced04704c537685e2dbe7ddcf6c83 \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
