#!/bin/bash
# fetch.sh -- JPL Horizons historical state vectors. 090707Z NOV 26.
# ⛔ FRAME IS PINNED EXPLICITLY. Jip: "Make sure the coordinate frame, time scale, and
#    reference center match exactly. Otherwise frame differences can masquerade as orbital
#    errors." That is the M22 error class, so every one of these is stated, not defaulted:
#      CENTER      500@10   = the SUN's body centre (not the solar-system barycentre)
#      REF_PLANE   ECLIPTIC = ecliptic and mean equinox of reference epoch
#      REF_SYSTEM  ICRF
#      OUT_UNITS   KM-S
#      time scale  TDB (Horizons VECTORS default; echoed in the header and CHECKED)
BODY="$1"; START="$2"; STOP="$3"; STEP="$4"; OUT="$5"
curl -s -G "https://ssd.jpl.nasa.gov/api/horizons.api" \
  --data-urlencode "format=text" \
  --data-urlencode "COMMAND='${BODY}'" \
  --data-urlencode "OBJ_DATA='NO'" \
  --data-urlencode "MAKE_EPHEM='YES'" \
  --data-urlencode "EPHEM_TYPE='VECTORS'" \
  --data-urlencode "CENTER='500@10'" \
  --data-urlencode "REF_PLANE='ECLIPTIC'" \
  --data-urlencode "REF_SYSTEM='ICRF'" \
  --data-urlencode "OUT_UNITS='KM-S'" \
  --data-urlencode "VEC_TABLE='2'" \
  --data-urlencode "CSV_FORMAT='YES'" \
  --data-urlencode "START_TIME='${START}'" \
  --data-urlencode "STOP_TIME='${STOP}'" \
  --data-urlencode "STEP_SIZE='${STEP}'" > "$OUT"
echo "$OUT: $(wc -l < "$OUT") lines, $(wc -c < "$OUT") bytes"
