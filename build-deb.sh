#!/bin/bash
set -euo pipefail

source_dir=$(cd -- "$(dirname -- "$0")" && pwd)
output_dir="$source_dir/dist"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT

mkdir "$work/source"
cp -R -- "$source_dir"/{Makefile,usr,tests,debian,LICENSE,README.md} "$work/source/"
(cd "$work/source" && dpkg-buildpackage -A -us -uc)
archives=("$work"/armsom-overlay_*_all.deb)
[[ ${#archives[@]} == 1 && -f ${archives[0]} ]]
mkdir -p -- "$output_dir"
# The SDK names releases for its arm64 package directory. The scripts also run on armhf.
archive_name=${archives[0]##*/}
release="$output_dir/${archive_name%_all.deb}_arm64.deb"
install -m 0644 -- "${archives[0]}" "$release"
printf 'Built %s\n' "$release"
