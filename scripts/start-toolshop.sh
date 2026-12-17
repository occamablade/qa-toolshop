#!/usr/bin/env bash
set -euo pipefail

mode="${1:-api}"
services=(mariadb laravel-api)

case "$mode" in
  api) ;;
  ui) services+=(angular-ui) ;;
  *)
    echo "Usage: bash scripts/start-toolshop.sh [api|ui]" >&2
    exit 2
    ;;
esac

export SPRINT="${SPRINT:-sprint5}"

git clone --depth 1 https://github.com/testsmith-io/practice-software-testing.git "$RUNNER_TEMP/toolshop"
cd "$RUNNER_TEMP/toolshop"

docker build -t testsmith/practice-software-testing-web -f _docker/web.docker _docker
docker compose -p toolshop -f docker-compose.prod.yml pull "${services[@]}"
docker compose -p toolshop -f docker-compose.prod.yml up --pull never -d web "${services[@]}"

timeout 90s bash -c 'until docker compose -p toolshop -f docker-compose.prod.yml exec -T laravel-api php artisan db:show; do sleep 2; done'
docker compose -p toolshop -f docker-compose.prod.yml exec -T laravel-api php artisan migrate:fresh --seed --force

curl --fail --silent --show-error --retry 20 --retry-all-errors --retry-delay 2 --max-time 5 http://localhost:8091/products > /dev/null

if [[ "$mode" == "ui" ]]; then
  curl --fail --silent --show-error --retry 45 --retry-all-errors --retry-delay 2 --max-time 5 http://localhost:4200/ > /dev/null
fi