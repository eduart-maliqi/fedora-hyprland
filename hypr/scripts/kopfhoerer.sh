#!/usr/bin/env bash
# ★ 8155 – gekoppelte Kopfhörer verbinden (Super+Shift+W)
notify() { notify-send -a bluetooth "$@"; }
bluetoothctl power on >/dev/null

for addr in $(bluetoothctl devices Paired | awk '{print $2}'); do
    info=$(bluetoothctl info "$addr")
    grep -q "Icon: audio-head" <<<"$info" || continue
    name=$(sed -n 's/^\s*Name: //p' <<<"$info")
    if grep -q "Connected: yes" <<<"$info"; then notify "schon verbunden" "$name"; exit 0; fi
    notify "verbinde …" "$name"
    if bluetoothctl --timeout 15 connect "$addr" >/dev/null; then
        notify "verbunden" "$name"; exit 0
    fi
    notify -u critical "verbinden fehlgeschlagen" "$name – eingeschaltet und in der Nähe?"
done
