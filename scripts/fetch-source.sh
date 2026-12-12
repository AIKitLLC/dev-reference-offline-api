#!/usr/bin/env bash
# Fetch ONE source's official bulk download + record its checksum (change detector for the update workflow).
# public-suffix-list: publicsuffix.org ONLY (its header forbids relying on VCS mirrors) — the URL below is the only one.
set -euo pipefail
SOURCE="${1:?usage: fetch-source.sh <mime-db|public-suffix-list>}"
case "$SOURCE" in
  mime-db) URL="https://raw.githubusercontent.com/jshttp/mime-db/master/db.json"; OUT="build/downloads/mime-db/upstream.json" ;;
  public-suffix-list) URL="https://publicsuffix.org/list/public_suffix_list.dat"; OUT="build/downloads/public-suffix-list/upstream.dat" ;;
  *) echo "unknown source: $SOURCE" >&2; exit 2 ;;
esac
mkdir -p "$(dirname "$OUT")"
curl -fL --retry 2 -o "$OUT" "$URL"
sha256sum "$OUT" | tee "${OUT}.sha256"
