#!/bin/sh
set -eu
target="$HOME/Library/Application Support/Mousecape/capes"
mkdir -p "$target"
cp -n themes/*.cape "$target"/
echo "Installed Mousecape themes into $target"
