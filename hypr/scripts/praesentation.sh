#!/usr/bin/env bash
# Präsentationsmodus: externe Bildschirme spiegeln/erweitern (wie F7 / Win+P) und zoomen.
#   praesentation.sh toggle|spiegeln|erweitern
#   praesentation.sh zoom in|out|reset
#   praesentation.sh zeiger          (grosser Mauszeiger an/aus)
set -u
laptop=eDP-1

gespiegelt() { hyprctl monitors all -j | jq -e 'any(.[]; .mirrorOf != "none")' >/dev/null; }

spiegeln() {
    hyprctl monitors -j | jq -r --arg l "$laptop" '.[] | select(.name != $l) | .name' | while read -r m; do
        hyprctl eval "hl.monitor({ output = '$m', mode = 'preferred', position = 'auto', scale = 1, mirror = '$laptop' })" >/dev/null
    done
    notify-send -t 1500 "Präsentation" "gespiegelt"
}

# reload liest monitors.lua neu und stellt damit die eigene Anordnung wieder her
erweitern() { hyprctl reload >/dev/null; notify-send -t 1500 "Präsentation" "erweitert"; }

zoom() {
    local jetzt neu
    jetzt=$(hyprctl getoption cursor:zoom_factor -j | jq -r '.float')
    case "$1" in
        in)    neu=$(awk -v z="$jetzt" 'BEGIN { z += 0.5; print (z > 8 ? 8 : z) }') ;;
        out)   neu=$(awk -v z="$jetzt" 'BEGIN { z -= 0.5; print (z < 1 ? 1 : z) }') ;;
        reset) neu=1 ;;
        *) exit 1 ;;
    esac
    hyprctl eval "hl.config({ cursor = { zoom_factor = $neu } })" >/dev/null
}

# Marker statt Abfrage: hyprctl kennt die aktuelle Zeigergrösse nicht
zeiger() {
    local marker="${XDG_RUNTIME_DIR:-/tmp}/grosser-zeiger"
    if [ -e "$marker" ]; then rm "$marker"; hyprctl setcursor WhiteSur-cursors 24 >/dev/null
    else touch "$marker"; hyprctl setcursor WhiteSur-cursors 72 >/dev/null; fi
}

case "${1:-toggle}" in
    spiegeln)  spiegeln ;;
    erweitern) erweitern ;;
    toggle)    if gespiegelt; then erweitern; else spiegeln; fi ;;
    zoom)      zoom "${2:-}" ;;
    zeiger)    zeiger ;;
    *) echo "Aufruf: $0 toggle|spiegeln|erweitern|zoom in|out|reset|zeiger" >&2; exit 1 ;;
esac
