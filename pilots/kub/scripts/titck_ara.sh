#!/bin/sh
# Kullanım: titck_ara.sh <arama terimi> <çıktı.json>  — TİTCK KÜB/KT DataTables uç noktasını sorgular.
set -e
J=data/cj.txt
curl -s --ssl-no-revoke -m 60 -A "Mozilla/5.0" -c $J -o data/kubkt.html https://www.titck.gov.tr/kubkt
T=$(grep -oE '_token: "[^"]+"' data/kubkt.html | head -1 | cut -d'"' -f2)
COLS=""; i=0
for c in name element firmName confirmationDateKub confirmationDateKt documentPathKub documentPathKt; do
  COLS="$COLS&columns[$i][data]=$c&columns[$i][name]=&columns[$i][searchable]=true&columns[$i][orderable]=true&columns[$i][search][value]=&columns[$i][search][regex]=false"; i=$((i+1))
done
curl -s --ssl-no-revoke -m 90 -A "Mozilla/5.0" -b $J -H "X-Requested-With: XMLHttpRequest" -H "Referer: https://www.titck.gov.tr/kubkt" \
  --data-urlencode "_token=$T" --data "draw=1$COLS&order[0][column]=0&order[0][dir]=asc&start=0&length=100&search[regex]=false" \
  --data-urlencode "search[value]=$1" -o "$2" -w "code %{http_code} t %{time_total}\n" https://www.titck.gov.tr/getkubktviewdatatable
