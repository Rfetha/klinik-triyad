#!/usr/bin/env bash
# SUT ZIP'indeki EK-4/D .doc dosyasını sources/sut/ek4d.docx'e çevirir, sha256'ları KAYNAK.txt'ye ekler (Kart 1.1.a).
# Kullanım: bash scripts/ek4d_docx.sh
# ZIP içeriği güvenilmez veri: ayrı geçici dizine açılır, yalnız soffice dönüşümüne girer.
set -euo pipefail

KOK="$(cd "$(dirname "$0")/.." && pwd)"
SUT="$KOK/sources/sut"
ZIP="$SUT/2026.10.02-Degisiklik-Teblig-Islenmis-Guncel-2013-SUT.zip"
GIRIS="2026.10.02-Değişiklik Tebliği İşlenmiş Güncel 2013 SUT/EK-4 LİSTELERİ/EK-4D HASTA KATILIM PAYINDAN MUAF İLAÇLAR LİSTESİ.doc"
DOC_SHA256="3556730389fae138bb507b1bc7b8de008a6e8df470226e5f89d1385ee39aa9f4"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
mkdir "$TMP/doc" "$TMP/docx"

unzip -q -j "$ZIP" "$GIRIS" -d "$TMP/doc"
DOC="$TMP/doc/$(basename "$GIRIS")"
if [[ "$(sha256sum "$DOC" | cut -d' ' -f1)" != "$DOC_SHA256" ]]; then
  echo "DUR: .doc sha256 beklenenden farklı" >&2
  exit 1
fi

# Why: ayrı profil dizini, kullanıcının LibreOffice oturumuyla çakışmaz
soffice -env:UserInstallation="file://$TMP/profil" --headless --convert-to docx \
  --outdir "$TMP/docx" "$DOC" >/dev/null
DOCX="$TMP/docx/$(basename "${DOC%.doc}").docx"
cp "$DOCX" "$SUT/ek4d.docx"

{
  echo
  echo "EK-4/D docx dönüşümü ($(date +%F), scripts/ek4d_docx.sh):"
  echo "- kaynak .doc sha256 $DOC_SHA256"
  echo "- sources/sut/ek4d.docx sha256 $(sha256sum "$SUT/ek4d.docx" | cut -d' ' -f1)"
  echo "- $(soffice --version)"
} >> "$SUT/KAYNAK.txt"
