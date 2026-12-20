#!/bin/zsh
# IndexNow (Bing, Yandex, Seznam; ChatGPT-søket bygger på Bing): melder sider etter publisering.
# Nøkkelfila ligger i rota og er offentlig med vilje.
#   zsh verktoy/indexnow.sh                       # alle sidene (forsider, vilkår, personvern, guider)
#   zsh verktoy/indexnow.sh <url> [<url> …]       # bare disse (20.12.2026: Bing ber om KUN endrede sider;
#                                                 #   ukeskjøringen sender sidene som faktisk endret seg)
NOKKEL=61479dab718ad14d91c8be94b1e5b279
if (( $# > 0 )); then
    LISTE=$(python3 -c 'import json,sys; print(json.dumps(sys.argv[1:]))' "$@")
else
    LISTE=$(python3 - "${0:A:h}/../guider.json" <<'PY'
import json, sys
faste = ["", "sv/", "en/", "personvern/", "sv/integritet/", "vilkar/", "sv/villkor/", "llms.txt"]
sider = faste + [g["sti"] for g in json.load(open(sys.argv[1]))]
print(json.dumps(["https://vingpt.no/" + s for s in sider]))
PY
)
fi
curl -s -o /dev/null -w "IndexNow %{http_code}\n" -X POST https://api.indexnow.org/indexnow \
  -H 'Content-Type: application/json; charset=utf-8' \
  -d '{"host":"vingpt.no","key":"'$NOKKEL'","keyLocation":"https://vingpt.no/'$NOKKEL'.txt","urlList":'"$LISTE"'}'
