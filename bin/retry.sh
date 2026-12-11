#!/bin/sh
# Runs a command, and again if it fails, for the commands of CI that need the network: a lookup of the DNS that fails on a runner would fail
# the whole job. dnf does not try again when a name does not resolve (the retries of its settings are for the packages that it downloads), so
# the scripts of the rpm packages run it with this. Each wait is the double of the one before.
#
#   RETRIES  how many times to run it again, 4 by default
#   DELAY    the seconds before the first one, 10 by default: the waits of 4 retries add up to 150 seconds
#
# usage: bin/retry.sh dnf -y install epel-release
set -u

if [ "$#" -eq 0 ]; then
    echo "usage: $0 command [argument...]" >&2
    exit 2
fi

retries=${RETRIES:-4}
delay=${DELAY:-10}
attempt=0
while :; do
    status=0
    "$@" || status=$?
    if [ "$status" -eq 0 ] || [ "$attempt" -ge "$retries" ]; then
        exit "$status"
    fi
    attempt=$((attempt + 1))
    echo "retry: \"$*\" failed with $status, again in ${delay} seconds (retry $attempt of $retries)" >&2
    sleep "$delay"
    delay=$((delay * 2))
done
