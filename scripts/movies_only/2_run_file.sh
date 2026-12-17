#!/bin/bash

set -a
source "$(dirname "$0")/../.env"
set +a

docker run --name kometa_run  --rm -it -v "${KOMETA_CONFIG_DIR}:/config:rw" -e TZ="${TZ}" ${IMAGE} --run-libraries "Movies" --run-files "Movies.yml|MovieCharts"  --run
