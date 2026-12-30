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
    kometateam/kometa:nightly@sha256:9fc77e8131b453a5e63d6e3a01a60fdf057f10022b7bdae2a93c5e79f00eb879 \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
