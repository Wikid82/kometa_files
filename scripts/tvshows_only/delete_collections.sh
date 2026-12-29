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
    kometateam/kometa:nightly@sha256:06a78b2912cb2859b789baa1ace58cf5065aa8cf304b9e7cb7d1cec56c529910 \
    --run-libraries "TV Shows" \
    --delete-collections \
    --collections-only \
    --run
