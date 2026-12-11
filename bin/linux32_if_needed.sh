#!/bin/sh
# Runs the command as a 32 bit arm process in the armhf container of CI.
# A container of 32 bit arm that runs natively, on a 64 bit arm kernel, still reports aarch64, which configure scripts and cmake go by:
# there linux32 makes it report armv8l. Where the cpu can not run 32 bit arm the container runs with qemu, which reports armv7l by itself,
# and the kernel refuses the personality of linux32 (EINVAL on arm64 without 32 bit support), so linux32 would fail the command.
#
#   bin/linux32_if_needed.sh bin/build_monero_cpp.sh
set -eu

if [ "$#" -eq 0 ]; then
    echo "usage: $0 command [argument...]" >&2
    exit 2
fi

if [ "$(uname -m)" = aarch64 ] && [ "$(getconf LONG_BIT)" = 32 ]; then
    exec linux32 "$@"
fi
exec "$@"
