#!/usr/bin/env bash
# Build from committed files only. Never include local sites, stacks or credentials.
set -euo pipefail
out=${1:?Supply a new output directory}
version=$(git show HEAD:package.json | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])')
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]
name="freeforge-$version"
mkdir "$out"
for format in zip tar.gz; do
    git archive --format="$format" --prefix="$name/" HEAD > "$out/$name.$format"
done
cd "$out"
sha256sum "$name.zip" "$name.tar.gz" > SHA256SUMS.txt
sha256sum -c SHA256SUMS.txt
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
unzip -q "$name.zip" -d "$work/zip"
mkdir "$work/tar"
tar -xzf "$name.tar.gz" -C "$work/tar"
diff -qr "$work/zip" "$work/tar"
cd "$work/zip/$name"
printf '1\n0\n' | python3 freeforge.py | grep -F 'Create HTML site'
printf '2\n0\n' | python3 freeforge.py | grep -F 'Criar site HTML'
python3 -m unittest discover -s test -p 'test_cli.py'
