#!/usr/bin/env bash
# ilaclardb ilac.json'unu sabit commit'ten indirir, sources/ilaclardb/KAYNAK.txt'ye kaydeder (K55, Kart 1.1.d).
# Kullanım: bash scripts/download_ilaclardb.sh
# Mevcut dosyanın sha256'sı indirileninkinden farklıysa durur, üzerine yazmaz.
set -euo pipefail

REPO="https://github.com/Tip-Atlasi-Projesi/ilaclardb"
KISA_COMMIT="a039b1c"
HEDEF="$(cd "$(dirname "$0")/.." && pwd)/sources/ilaclardb"
mkdir -p "$HEDEF"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Why: GitHub API anonim istekte hız sınırına takılıyor; commit bilgisi git protokolüyle alınır (TLS doğrulamalı)
git clone --quiet --bare --filter=blob:none "$REPO" "$TMP/r"
COMMIT="$(git -C "$TMP/r" rev-parse "$KISA_COMMIT^{commit}")"
COMMIT_TARIHI="$(git -C "$TMP/r" show -s --format=%cs "$COMMIT")"

curl --fail --silent --show-error --location \
  "https://raw.githubusercontent.com/Tip-Atlasi-Projesi/ilaclardb/$COMMIT/data/json/ilac.json" \
  -o "$TMP/ilac.json"
SHA256="$(sha256sum "$TMP/ilac.json" | cut -d' ' -f1)"

if [[ -f "$HEDEF/ilac.json" ]]; then
  MEVCUT="$(sha256sum "$HEDEF/ilac.json" | cut -d' ' -f1)"
  if [[ "$MEVCUT" != "$SHA256" ]]; then
    echo "DUR: mevcut ilac.json sha256 farklı ($MEVCUT != $SHA256)" >&2
    exit 1
  fi
else
  mv "$TMP/ilac.json" "$HEDEF/ilac.json"
fi

cat > "$HEDEF/KAYNAK.txt" <<K
url: $REPO
commit: $COMMIT
commit_tarihi: $COMMIT_TARIHI
sha256: $SHA256
indirme_tarihi: $(date +%F)
K
cat "$HEDEF/KAYNAK.txt"
