#!/usr/bin/env bash
# Installs a group of the packages that bin/msys2_pins.txt pins (bin/msys2_pins_i686.txt for the 32 bit build), in the MSYS2 of the Windows
# build (build-windows.yml): it downloads each one, checks it against its sha256 and installs the group with a single pacman -U, since the
# packages of a group depend on each other.
#
#   bin/install_msys2_pins.sh <group> [x86_64|i686]    x86_64 by default
set -euo pipefail

group=${1:?usage: $0 <group> [x86_64|i686]}
case "${2:-x86_64}" in
  x86_64) pins="$(dirname "${BASH_SOURCE[0]}")/msys2_pins.txt"; default_repo=https://repo.msys2.org/mingw/mingw64 ;;
  i686) pins="$(dirname "${BASH_SOURCE[0]}")/msys2_pins_i686.txt"; default_repo=https://repo.msys2.org/mingw/mingw32 ;;
  *) echo "the architecture is x86_64 or i686, not '$2'" >&2; exit 1 ;;
esac
repo=${MSYS2_REPO:-$default_repo}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

files=()
while read -r pin_group sha256 file; do
  [ "$pin_group" = "$group" ] || continue
  wget -nv -P "$work" "$repo/$file"
  echo "$sha256  $work/$file" | sha256sum -c
  files+=("$work/$file")
done < <(grep -v '^#' "$pins")

if [ ${#files[@]} -eq 0 ]; then
  echo "No package of the group $group in $pins" >&2
  exit 1
fi

pacman -U --noconfirm "${files[@]}"
