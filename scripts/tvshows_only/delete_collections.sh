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
    kometateam/kometa:nightly@sha256:2525c1305a731628a65217c2c09cff68b785c021944da7bf71fcf61aae29230c \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
