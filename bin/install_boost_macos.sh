#!/usr/bin/env bash
# Installs boost 1.85 on macOS for the builds (build-macos.yml), from the formula of brew with its deprecate! and disable! lines
# taken out, in a tap of its own.
#
# Homebrew disabled the formula boost@1.85 on 2026-04-05, and a runner image with a recent brew refuses to install it ("has been
# disabled because it is a versioned formula"), while the image of the Intel runner still has an older brew that only warns.
#
# macOS stays on 1.85 because a newer boost has not been tried there: monero-project builds with 1.87 on Windows and with 1.90 on
# Ubuntu 26.04. Boost 1.85 does not build with OpenSSL 4 (see build-macos.yml). The formula is installed as it was at its last
# commit, with the bottles that it names: they are still on ghcr.io, the formula is only taken out of the way of the check.
set -euo pipefail

# the last commit of homebrew-core that changed Formula/b/boost@1.85.rb, and the checksum of the file at it
commit=50786afd0c4fcbfb149c963b76bac167d00c1595
sha256=f803c2819faa41507d8518a37cbad77f69b5317611b2df96b8e176ecf5a3c6ba

tap=local/boost
formula="${tap}/boost@1.85"

if brew list --versions boost@1.85 > /dev/null 2>&1; then
    echo "boost@1.85 is installed already"
    exit 0
fi

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
curl --retry 5 --retry-delay 5 -fsSL -o "$work/boost@1.85.rb" "https://raw.githubusercontent.com/Homebrew/homebrew-core/${commit}/Formula/b/boost@1.85.rb"
echo "${sha256}  ${work}/boost@1.85.rb" | shasum -a 256 -c -

# a tap of its own, without git: a formula is installed from a tap
if ! brew tap | grep -qx "$tap"; then
    brew tap-new --no-git "$tap"
fi
tap_dir="$(brew --repository "$tap")/Formula"
mkdir -p "$tap_dir"
# The deprecate! and disable! lines are taken out, and so are manifest_sha256 and allow_network_access!, which the brew of the Intel
# runner image does not know (it stops at "undefined method"): the second one is for the build of the formula, which is not run. The bottles are said to be where homebrew-core has them: the default root of the bottles of a
# formula in another tap is the ghcr.io of that tap, which has none. The dependencies and the checksums of the formula stay as they
# are. awk, as the sed of macOS does not have the alternation of the one of GNU, nor \n in a replacement.
awk '
    /^[[:space:]]*(deprecate|disable)!/ { next }
    /^[[:space:]]*manifest_sha256/ { next }
    /^[[:space:]]*allow_network_access!/ { next }
    { print }
    /^[[:space:]]*bottle do$/ { print "    root_url \"https://ghcr.io/v2/homebrew/core\"" }
' "$work/boost@1.85.rb" > "$tap_dir/boost@1.85.rb"

# only a bottle: without one, brew would build boost, which takes much more than the rest of the job
HOMEBREW_NO_AUTO_UPDATE=1 brew install --force-bottle "$formula"
