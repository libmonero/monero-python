#!/usr/bin/env bash
# Looks at the versions that are pinned where Dependabot does not look, and says which of them are behind:
#
#   - expat and unbound, which bin/install_static_deps.sh builds, against the latest release of each on GitHub. A release that is not the
#     pinned one fails the run: the pin and its checksum have to be moved (the script says where the checksums come from)
#   - the images of tests/docker-compose.yml, against the digest that the registry has now for the tag of each. A tag that moved is only
#     said, it does not fail the run: `master` moves with every build of the images, and the digest is moved when the tests have run on the new one
#
# CI runs it every Monday, and when one of these files changes (checks.yml).
#
#   ./bin/check_pins.sh
#
#   GITHUB_TOKEN  a token for the API of GitHub, which answers fewer requests without one (optional)
set -euo pipefail

root=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
script="$root/bin/install_static_deps.sh"
compose="$root/tests/docker-compose.yml"

# an accept header for every kind of manifest that a tag can have: the index of a multi-platform image is the one that the pins name
accept="application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"

behind=0

# the pinned value of a variable of install_static_deps.sh
pinned() {
    local value
    value=$(sed -n "s/^$1=//p" "$script")
    if [ -z "$value" ]; then
        echo "Could not read $1 from $script" >&2
        exit 1
    fi
    echo "$value"
}

# the name of the tag of the latest release of a repository of GitHub
latest_tag() {
    local auth=()
    if [ -n "${GITHUB_TOKEN:-}" ]; then
        auth=(-H "Authorization: Bearer $GITHUB_TOKEN")
    fi
    local tag
    tag=$(curl --retry 5 --retry-delay 5 -fsSL "${auth[@]}" -H "Accept: application/vnd.github+json" "https://api.github.com/repos/$1/releases/latest" \
        | sed -n 's/.*"tag_name": *"\([^"]*\)".*/\1/p' | head -n 1)
    if [ -z "$tag" ]; then
        echo "Could not read the latest release of $1" >&2
        exit 1
    fi
    echo "$tag"
}

# library NAME PINNED LATEST URL
library() {
    local name=$1 pin=$2 latest=$3 url=$4
    if [ "$pin" = "$latest" ]; then
        printf '%-8s %-10s is the latest release\n' "$name" "$pin"
    elif [ "$(printf '%s\n%s\n' "$pin" "$latest" | sort -V | tail -n 1)" = "$latest" ]; then
        printf '%-8s %-10s is behind: %s is out (%s)\n' "$name" "$pin" "$latest" "$url"
        behind=1
    else
        printf '%-8s %-10s is newer than the latest release, %s\n' "$name" "$pin" "$latest"
    fi
}

echo "Libraries of bin/install_static_deps.sh"
# R_2_11_0 is the tag of expat 2.11.0, and release-1.26.3 the one of unbound 1.26.3
expat_latest=$(latest_tag libexpat/libexpat | sed 's/^R_//; s/_/./g')
unbound_latest=$(latest_tag NLnetLabs/unbound | sed 's/^release-//')
library expat "$(pinned expat_version)" "$expat_latest" "https://github.com/libexpat/libexpat/releases"
library unbound "$(pinned unbound_version)" "$unbound_latest" "https://github.com/NLnetLabs/unbound/releases"

echo
echo "Images of tests/docker-compose.yml"
# name:tag@digest, once for each image that the file has
refs=$(grep -o 'ghcr\.io/[^:@} ]*:[^@} ]*@sha256:[0-9a-f]\{64\}' "$compose" | sort -u)
if [ -z "$refs" ]; then
    echo "No image pinned by its digest in $compose" >&2
    exit 1
fi
for ref in $refs; do
    repository=${ref#ghcr.io/}
    repository=${repository%%:*}
    tag=${ref#*:}
    tag=${tag%%@*}
    digest=${ref##*@}
    token=$(curl --retry 5 --retry-delay 5 -fsSL "https://ghcr.io/token?scope=repository:$repository:pull" | sed -n 's/.*"token": *"\([^"]*\)".*/\1/p')
    current=$(curl --retry 5 --retry-delay 5 -fsSLI -H "Authorization: Bearer $token" -H "Accept: $accept" "https://ghcr.io/v2/$repository/manifests/$tag" \
        | tr -d '\r' | sed -n 's/^docker-content-digest: *//Ip' | head -n 1)
    if [ -z "$current" ]; then
        echo "Could not read the digest of ghcr.io/$repository:$tag" >&2
        exit 1
    fi
    if [ "$current" = "$digest" ]; then
        printf '%-40s the tag has the pinned digest\n' "$repository:$tag"
    else
        printf '%-40s the tag moved\n  pinned   %s\n  registry %s\n' "$repository:$tag" "$digest" "$current"
    fi
done

if [ "$behind" -ne 0 ]; then
    echo
    echo "A library is behind: read the release, then move the version and the checksum in bin/install_static_deps.sh." >&2
    exit 1
fi
