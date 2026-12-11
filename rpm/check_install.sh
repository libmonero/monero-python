#!/bin/sh
# Installs the package that rpm/build.sh wrote to rpm/artifacts in a clean container of the image that it was built for, as a user would,
# with what it requires from the repositories, loads the module, and checks its hardening. A library that the module needs and the package
# does not require fails here and not on the machine of a user. It needs root and the network, so it is meant for a container.
#
# usage: rpm/check_install.sh
set -eu

cd "$(dirname "$0")/.."

# hidapi, libsodium and protobuf are not in the repositories of an Enterprise Linux, they are in EPEL
# shellcheck source=/dev/null
. /etc/os-release
case " ${ID_LIKE:-} " in
    *" rhel "*) bin/retry.sh dnf -y install epel-release ;;
    *) ;;
esac

# binutils and gawk are what bin/check_elf_hardening.sh runs, a clean image may not have them
bin/retry.sh dnf -y install binutils gawk rpm/artifacts/python3-monero-*.rpm

python3 -c 'import monero; print(monero.MoneroUtils.get_version())'
bin/check_elf_hardening.sh /usr/lib64/python3*/site-packages/monero*.so
