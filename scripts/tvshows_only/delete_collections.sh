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
    kometateam/kometa:nightly@sha256:e6762d6a18019105f492d4a9158bde75c0e451855e6f7cc674fb15231c430f4d \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
