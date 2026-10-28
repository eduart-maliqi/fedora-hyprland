#!/usr/bin/env python3
"""Gibt die Mauszeiger-Position („x y“, globale Koordinaten) 60× pro Sekunde aus, solange sich etwas ändert.
Spricht direkt mit dem Hyprland-Socket statt `hyprctl` zu starten – ein Prozess pro Abfrage wäre zu schwer (PointerRing.qml)."""
import os, socket, sys, time

pfad = f"{os.environ['XDG_RUNTIME_DIR']}/hypr/{os.environ['HYPRLAND_INSTANCE_SIGNATURE']}/.socket.sock"
alt = ""
while True:
    with socket.socket(socket.AF_UNIX) as s:
        s.connect(pfad)
        s.sendall(b"/cursorpos")
        pos = s.recv(64).decode().replace(",", "").strip()
    if pos != alt:
        print(pos, flush=True)
        alt = pos
    time.sleep(1 / 60)
