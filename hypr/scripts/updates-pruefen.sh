#!/usr/bin/env bash
# Meldet neue Updates, installiert nichts. Hyprland-Updates extra hervorheben: danach müssen die Plugins neu gebaut werden.
liste=$(dnf5 check-upgrade --refresh -q 2>/dev/null | awk 'NF>=3 && $1 !~ /^(Repositories|Name)/ {print $1}')
[ -z "$liste" ] && exit 0
anzahl=$(wc -l <<<"$liste")
text="$anzahl Pakete können aktualisiert werden (sudo dnf upgrade)."
grep -qE '^(hyprland|kernel-core)' <<<"$liste" && text+=$'\nEnthält Hyprland/Kernel → danach Plugins neu bauen (docs/plugins.md).'
notify-send -a Updates "Updates verfügbar" "$text"
