#!/usr/bin/env bash
# install.sh <folder>: installs the packages that lie there, and fetches them first if none do.
set -eu
at="$1"
major=$(clang -dumpversion | cut -d. -f1)

# fetch seconds: what has come when the time is up is kept.
fetch() {
    sudo timeout "$1" apt-get update -q &&
    sudo timeout "$1" apt-get install -yq --download-only -o Dir::Cache::archives="$at" \
        "lld-$major" mesa-vulkan-drivers vulkan-validationlayers xvfb x11-utils gcc-mingw-w64-x86-64-win32
}
if ! ls "$at"/*.deb > /dev/null 2>&1; then
    mkdir -p "$at/partial"
    # The server nearest to GitHub's machines is slow at times: then from Ubuntu's own.
    fetch 120 || { sudo sed -i '/azure/d' /etc/apt/apt-mirrors.txt; fetch 400; }
    sudo rm -rf "$at/partial" "$at/lock"
    sudo chown -R "$(id -u)" "$at"
fi
sudo dpkg -i "$at"/*.deb
[ -z "${GITHUB_PATH:-}" ] || echo "/usr/lib/llvm-$major/bin" >> "$GITHUB_PATH"
