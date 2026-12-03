#!/bin/sh
set -eu

createdb -U "$POSTGRES_USER" "${POSTGRES_DB}_test"
