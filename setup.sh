#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -e .env ]; then
  umask 077
  printf 'POSTGRES_PASSWORD=%s\n' "$(openssl rand -hex 24)" > .env
fi
