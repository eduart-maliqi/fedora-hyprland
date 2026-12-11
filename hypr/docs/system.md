# Weitere Programme & System

> Teil der 8155-Doku. Kern (Regeln, Tastenkürzel, Dateistruktur): `~/.config/hypr/AGENTS.md`.
Plugins: `docs/plugins.md` · Songtexte/yt-dlp: `docs/musik.md` · GRUB-Bootmenü: `docs/grub.md`.

| Programm | Konfiguration / Zweck |
|---|---|
| hypridle | 4 min abdunkeln (10 %) → 5 min sperren → 5,5 min Bildschirm aus → 30 min Bereitschaft |
| hyprlock | Sperrbildschirm, auch direkt nach dem Booten (siehe „Anmeldung“): Wallpaper (`wallpapers/current`) geblurrt, „★ 8155“ (Cormorant kursiv 42, `lnum`), große Uhr, Datum, Passwortfeld, aktueller Song. Farben per `source =` aus `themen/aktiv/hyprlock.conf` (Variablen `$akzent`, `$uhrfarbe` …, auch `$helligkeit`) |
| mako | Benachrichtigungen oben rechts, 6 s; Farben per `include=` aus `themen/aktiv/mako` (`thema.sh` → `makoctl reload`) |
| rofi | App-Starter, Power-Menü, Zwischenablage; Farben per `@import` aus `themen/aktiv/rofi.rasi` |
| kitty | Terminal, `smart_paste.py` für Strg+V; `kitty help` zeigt die Kürzel (`help.sh`, Funktion in `~/.bashrc.d/kitty.sh`); Grundfarben/Auswahl/Cursor/Tabs per `include` aus `themen/aktiv/kitty.conf` (`thema.sh` → `pkill -USR1 -x kitty` lädt neu), ANSI-Farben fest in kitty.conf |
| hyprshot | Screenshots → `~/bildschirmfotos` |
| wf-recorder | Bildschirmaufnahme (Strg+Druck, `scripts/aufnahme.sh`: Bereich wählen, erneut drücken = Ende) → `~/videos/bildschirmaufzeichnungen` |
| diktat.py | Diktieren (Super+T: `pw-record` → OpenAI `whisper-1`, Key und Aufruf aus `lyrics.py` → `wtype`). Aufnahme nur in `$XDG_RUNTIME_DIR`, danach gelöscht, stoppt spätestens nach 10 Min. Getippt wird ins **beim Fertigwerden** aktive Fenster; klappt `wtype` nicht, liegt der Text in der Zwischenablage. Selbsttest: `diktat.py --test` |
| cliphist | Zwischenablage-Verlauf (Text + Bilder) |
| blueman-applet | Bluetooth-Agent (für Kopplungs-Anfragen) |
| hyprpolkitagent | Passwort-Dialoge (auch für `pkexec`) |
| brightnessctl, wpctl, playerctl | Helligkeit, Lautstärke, Medien |
| hyprsunset 0.4 | Blaulichtfilter für den Nachtmodus; gesteuert von `NightLight.qml` (`hyprctl hyprsunset …`) |
| tuned + tuned-ppd | Energieprofile (stellt die PowerProfiles-D-Bus-Schnittstelle bereit; `tuned-adm active` zeigt das Profil) |

## Anmeldung (GDM + hyprlock)

GDM (`gdm.service`) meldet **automatisch** an (`/etc/gdm/custom.conf`: `AutomaticLoginEnable=True`, `AutomaticLogin=edu`) –
in die zuletzt gewählte Session (AccountsService `/var/lib/AccountsService/users/edu` → `Session=hyprland`). Das Passwort
verlangt erst der **8155-Sperrbildschirm**: `hyprlock` ist die erste Zeile im Autostart von `hyprland.lua` (seit 2026-10-08).
Stürzt hyprlock ab, bleibt Hyprland trotzdem gesperrt (Session-Lock-Protokoll). Wird GNOME gewählt, sperrt
`~/.config/autostart/8155-gnome-sperren.desktop` (`OnlyShowIn=GNOME`) → `scripts/gnome-sperren.sh` (D-Bus
`org.gnome.ScreenSaver.Lock`, bis zu 20 s Wiederholung; klappt es nicht, meldet es ab statt offen zu lassen) – unter GNOME noch nicht ausprobiert.
**Schlüsselbund (seit Fedora 45 `oo7-daemon` statt gnome-keyring):** User-Dienst `oo7-daemon.service` (per `systemctl --user enable`,
war nach dem Upgrade aus → Brave/VS Code/Obsidian fanden ihre Schlüssel nicht, Brave-Sync „Verschlüsselungscode anders“). Wegen der
Autoanmeldung entsperrt **hyprlock** ihn: `/etc/pam.d/hyprlock` hat zusätzlich `auth optional pam_exec.so quiet expose_authtok
/usr/local/libexec/oo7-hyprlock-unlock` (Sicherung `hyprlock.vor-oo7-20261120`) → Skript gibt das Passwort an `oo7-daemon-login` und startet
oo7 neu, das es beim Start abholt; nur solange `login` gesperrt ist. Ein Passwort-Dialog geht mit oo7 0.7-beta nicht (wählt immer den
fehlenden CLI-Prompter). Apps, die vor dem ersten Entsperren starten, nehmen einen Ersatzschlüssel → neu starten. Alter gnome-keyring-Bund
bleibt in `~/.local/share/keyrings/login.keyring` (oo7 hat ihn nach v1 migriert).
Alternative GDM-Passwort: `AutomaticLoginEnable=False` + hyprlock-Zeile raus (Sicherung der Datei:
`~/.cache/golden-backups/gdm-custom.conf.vor-passwort-20261008`). **Nie `systemctl restart gdm`** in der laufenden Sitzung.

## PipeWire + WirePlumber 0.5

Ton. Eigene Regeln in `~/.config/wireplumber/wireplumber.conf.d/`: `51-disable-suspension.conf` + `disable-suspend.conf` (ALSA-Ausgänge nie schlafen legen – doppelt, gleiche Wirkung), `52-dock-spdif-niedrig.conf` (S/PDIF-Ein-/Ausgang **aller** DisplayLink-Docks Priorität 100 statt 1108/2108 – sonst geht der Ton beim Andocken an den leeren Digitalausgang und man hört nichts). Bevorzugter Ausgang = Kopfhörer **WH-CH720N** (Bluetooth); nicht verbunden → interne Lautsprecher (Verlauf in `~/.local/state/wireplumber/default-nodes`, `….sink` = bevorzugt, `….sink.0` = nächster). Ausgang wechseln: `wpctl status` + `wpctl set-default <id>` oder `pavucontrol` – das Kontrollzentrum hat **keine** Ausgangswahl. Regeln wirken erst nach `systemctl --user restart wireplumber`.
Eigene PipeWire-Einstellungen in `~/.config/pipewire/`: `pipewire.conf.d/99-force-quantum.conf` (feste Blockgröße 4096 = 85 ms), `pipewire-pulse.conf.d/custom.conf` (`pulse.min.quantum` 4096), `pipewire.conf.d/10-bluetooth.conf` (wirkungslos – `bluez5.*` gehört in WirePlumber). **Ton stockt überall (Bluetooth und Lautsprecher) → zuerst die Systemuhr prüfen** (siehe „Systemuhr“): PipeWire taktet alles nach ihr.

**Laptop-Lautsprecher zu leise:** `~/.config/pipewire/pipewire.conf.d/60-laptop-lauter.conf` legt die virtuelle Ausgabe „Laptop (lauter)“ (`laptop_lauter`, Faktor 1.4, Standard durch `priority.session` 1100) vor den Lautsprecher-Sink → **100 % = Maximum des Laptops**, Regler/Tasten brauchen keine Sonderbehandlung. Faktor bei `Gain 1` ändern, `systemctl --user restart pipewire pipewire-pulse wireplumber`. Kopfhörer hängen am selben Sink und werden mitverstärkt; Dock/HDMI nicht (dann Ausgabe von Hand wählen).

## Audiotreiber (Kernel)

Laptop **Lenovo Yoga 7 2-in-1 14IML9**, Meteor Lake, Codec Realtek ALC287. Das **eingebaute Mikrofon ist ein digitales Mikro (DMIC) am DSP** → geht nur mit dem **SOF**-Treiber (`snd_sof_pci_intel_mtl`, Firmware `alsa-sof-firmware`), nicht mit dem alten `snd_hda_intel` (dann gibt es nur den Mikro-Eingang der Kopfhörerbuchse, „nicht verfügbar“). `/etc/modprobe.d/audio_disable_powersave.conf` hatte seit 2025-12-24 `dsp_driver=1` (= alten Treiber erzwingen, Grund unbekannt) – seit 2026-10-06 auskommentiert, der Kernel wählt selbst. Prüfen: `lspci -k -s 00:1f.3` („Kernel driver in use“), `arecord -l`. Mit SOF heißen Karte/Ausgänge anders (`…platform-skl_hda_dsp_generic`, Profil „HiFi“). Zurück: Zeile wieder aktivieren + Neustart (Sicherung `~/.cache/golden-backups/audio_disable_powersave.conf.vor-sof-20261006`). `audio-disable-powersave.conf` + Kernel-Parameter `snd_hda_intel.power_save=0 …` gelten nur für den alten Treiber.

## DisplayLink 1.15.1 (Dock)

Treiber fürs Dock (`17e9:6000`): RPM `fedora-43-displaylink-*.x86_64.rpm` von [displaylink-rpm](https://github.com/displaylink-rpm/displaylink-rpm/releases) (kein Repo → **Updates von Hand**: neues RPM laden, `dnf install ./…rpm`). Kernelmodul `evdi` per **DKMS** (`dkms status`), wird bei neuen Kerneln automatisch gebaut (`40-dkms.install`, `dkms.service`). **Secure Boot ist an** → DKMS signiert mit `/var/lib/dkms/mok.key`; der Schlüssel `/var/lib/dkms/mok.pub` („DKMS module signing key“) muss als MOK angemeldet sein (`mokutil --test-key /var/lib/dkms/mok.pub`). Ohne angemeldeten Schlüssel: `Loading of module with unavailable key is rejected`. Ablauf: udev-Regel `/etc/udev/rules.d/99-displaylink.rules` startet beim Einstecken `displaylink-driver.service` (`modprobe evdi` + `DisplayLinkManager`) → neue DRM-Karte (evdi) → Hyprland/aquamarine nimmt sie im laufenden Betrieb auf (Multi-GPU-Blit über die Intel-GPU). Anordnung/Auflösung der Dock-Monitore: App „Bildschirme“ → `monitors.lua`. Prüfen: `systemctl status displaylink-driver`, `lsmod | grep evdi`, `hyprctl monitors all`, Log `/var/log/displaylink/`.

## nwg-displays 0.4.4 („Bildschirme“)

GUI zum Anordnen der Monitore ([GitHub](https://github.com/nwg-piotr/nwg-displays)), schreibt `~/.config/hypr/monitors.lua` (siehe `docs/hyprland.md` → Aufbau, Punkt 2). Nicht in Fedora → Quelltext (reines Python, GTK3) in `~/.local/opt/nwg-displays/nwg_displays`, Starter `~/.local/bin/nwg-displays` (setzt `sys.path`, kein pip nötig), Desktop-Eintrag `~/.local/share/applications/nwg-displays.desktop` (Name „Bildschirme“, im App-Starter auch unter Monitor/Display/Dock), Symbol `~/.local/share/icons/hicolor/scalable/apps/nwg-displays.svg`, Einstellungen `~/.config/nwg-displays/config` (`use-desc: true`). Braucht `python3-gobject`, `gtk3`, `gtk-layer-shell`, `python3-i3ipc` (alle installiert). Oberfläche englisch (keine deutsche Übersetzung). Hat auch Profile (z. B. „Dock“/„unterwegs“). Ihre `hyprctl dispatch dpms …`-Aufrufe sind alte Syntax und wirken unter Lua nicht – egal. Update: neues Release-Archiv laden, Ordner `nwg_displays` ersetzen, `VERSION` anpassen.

## Benutzerordner (xdg-user-dirs)
`~/.config/user-dirs.dirs`: Downloads → **`$HOME/downloads`** (klein). **Fallstrick:** steht dort `$HOME/`, legen Firefox/Chromium-Apps selbst ein grosses `~/Downloads` an – Eintrag muss auf einen echten Ordner zeigen.

## Windows-Partition

Dualboot: `nvme0n1p3` „Windows-SSD“ (NTFS, 805 GB, **kein BitLocker**, UUID `DA44DC9944DC79A9`). In `/etc/fstab` mit `ntfs-3g` nach **`/mnt/windows`**, Optionen `uid=1000,gid=1000,umask=022,windows_names,hide_hid_files,noatime,nofail,x-systemd.automount,x-systemd.idle-timeout=10min,x-systemd.device-timeout=5s,x-gvfs-show,x-gvfs-name=Windows` → wird beim ersten Zugriff ohne Passwort eingehängt, nach 10 min ohne Zugriff wieder ausgehängt, Boot wartet nie darauf. Link **`~/Windows`** → `/mnt/windows`; Benutzerordner `~/Windows/Users/eduar` (Desktop, Documents, Downloads, OneDrive). `windows_names` verhindert Dateinamen, die Windows nicht kann. `hide_hid_files`: in Windows versteckte Dateien (Attribut hidden, z. B. `desktop.ini`, Office-Sperrdateien `~$…`, `NTUSER.DAT`, `AppData`) sind unter Linux **gar nicht** gelistet (auch nicht mit Strg+H), per vollem Pfad aber erreichbar (Strg+L → `~/Windows/Users/eduar/AppData`). Attribute prüfen: `getfattr --only-values -n system.ntfs_attrib_be <datei> | od -An -tx1` (0x02 = versteckt, 0x04 = System). Neue Mount-Optionen greifen erst nach dem Aushängen (`systemctl stop mnt-windows.mount`, geht nur, wenn kein Programm drin ist). **Fallstricke:** Windows im Schnellstart/Ruhezustand heruntergefahren → `ntfs-3g` verweigert das Einhängen (`~/Windows` meldet Fehler) – in Windows „Neu starten“ statt „Herunterfahren“ oder Schnellstart aus; OneDrive-Dateien „nur online“ sind nur Platzhalter und lassen sich unter Linux nicht öffnen. Prüfen: `pkexec ntfs-3g.probe --readwrite /dev/nvme0n1p3` (0 = ok). Sicherung der alten fstab: `/etc/fstab.vor-windows-<datum>`. `findmnt --verify` warnt bei ntfs-3g (FUSE) – harmlos.

## Systemuhr (chrony, Dualboot)

Die Hardware-Uhr (RTC) läuft wegen Windows in **Ortszeit** (`timedatectl`: „RTC in local TZ: yes“). Am 2026-10-08 sprang die Systemuhr beim Aufwachen aus dem Standby um genau 2 h vor; chrony durfte nur in den ersten 3 Abgleichen springen (`makestep 1.0 3`) und bremste die Uhr deshalb mit maximal 8,3 % ab (hätte ~1 Tag gedauert) → ganzes Audio-Timing falsch (Bluetooth: 2 s Ton / 1 s Pause, Lautsprecher: XRun alle 0,85 s). Seitdem in `/etc/chrony.conf` **`makestep 1.0 -1`** → bei > 1 s Abweichung springt chrony immer sofort. Von Hand korrigieren: `pkexec chronyc makestep`. Prüfen: `chronyc tracking` („System time“ muss Bruchteile einer Sekunde sein), `journalctl -u chronyd | grep wrong`. Saubere Alternative (nicht gemacht): RTC auf UTC (`timedatectl set-local-rtc 0`) + in Windows Registry `RealTimeIsUniversal=1`.

## Explorer-Modus (Nautilus)

`scripts/explorer-modus.py`, Dienst aus dem Autostart (eine Instanz, Lock `$XDG_RUNTIME_DIR/explorer-modus.lock`). Seitenleisten-Lesezeichen wechseln je nach **aktivem Tab**: Ordner unter `/mnt/windows` oder `~/Windows` → Windows-Satz, sonst Linux-Satz. Erkennung: Tabs aller Fenster über D-Bus `org.freedesktop.FileManager1` → `OpenWindowsWithLocations` (ohne Angabe, welcher aktiv ist) + Hyprland-socket2 (`activewindow`, `activewindowv2`, `windowtitlev2`; Titel = Ordnername des aktiven Tabs). Regeln: alle Tabs gleiche Welt → diese; ein Tab hat gerade navigiert → dessen Welt (dann **nicht** nach dem Titel gehen, der kommt oft erst danach); sonst Tabs, deren Anzeigename/Ordnername/Mount-Name (`/mnt/windows` = „Windows“) zum Titel passt; zweideutig (z. B. beide „Videos“) → bleibt. Nur wenn Nautilus das aktive Fenster ist. Nautilus zu (keine Tabs) bzw. beim Start ohne Nautilus → Linux (Datei-Dialoge anderer Apps lesen dieselbe Datei). Lesezeichen: `~/.config/gtk-3.0/bookmarks` wird ausgetauscht (Nautilus lädt sie sofort neu); Sätze in `~/.local/state/8155/lesezeichen-{linux,windows}`, beim Wechsel wird der aktuelle Inhalt erst in den alten Satz zurückgeschrieben → im Modus angelegte/gelöschte Lesezeichen bleiben. Windows-Satz (Pfade über `~/Windows/…`): **windows** = direkt `~/Windows/Users/eduar`, desktop, dokumente, downloads, bilder, musik, videos (`WIN_DEFAULT`); C: selbst über den Laufwerk-Eintrag „Windows“ unten in der Seitenleiste (x-gvfs-show). Die festen Einträge der Seitenleiste (Persönlicher Ordner, Papierkorb, Laufwerke …) kommen von Nautilus/GTK und wechseln **nicht**. Neu starten: `pkill -f '^python3 .*explorer-modus.py'` + `hyprctl dispatch 'hl.dsp.exec_cmd("~/.config/hypr/scripts/explorer-modus.py")'` (Achtung: `pkill -f` mit dem nackten Pfad trifft auch die eigene Shell).

## Outlook (Arbeit)

Geschäfts-Mail (Microsoft 365; Adresse steht nicht hier, weil die Doku öffentlich im Git liegt). Outlook im Web als eigenes Brave-App-Fenster (`--app`) mit **eigenem Profil** `~/.local/share/outlook-arbeit` (Anmeldung kollidiert nicht mit anderen Microsoft-Konten im normalen Brave, bleibt gespeichert). Desktop-Eintrag `~/.local/share/applications/outlook-arbeit.desktop` (Name „Outlook“, Symbol `ms-outlook`), Fensterklasse `brave-outlook.office.com__mail_-Default` = `StartupWMClass` → Taskleiste findet das Symbol. `--class` wirkt unter Wayland nicht. Benachrichtigungen nur, solange das Fenster offen ist. Im Exec muss die URL in Anführungszeichen stehen (`?` ist reserviert).

## WhatsApp

WhatsApp Web als eigenes Brave-App-Fenster (`--app=https://web.whatsapp.com/`) mit **eigenem Profil** `~/.local/share/whatsapp` (Anmeldung per QR-Code am Handy, bleibt gespeichert). Desktop-Eintrag `~/.local/share/applications/whatsapp.desktop` (Symbol `whatsapp` aus WhiteSur), Fensterklasse `brave-web.whatsapp.com__-Default` = `StartupWMClass`. Benachrichtigungen nur, solange das Fenster offen ist. Kein Flatpak/Native-Client: Meta bietet für Linux keinen.

## Clawd on Desk 1.2.0

Desktop-Pet, das Claude-Code-Sessions anzeigt ([GitHub](https://github.com/rullerzhou-afk/clawd-on-desk)). Entpacktes AppImage in `~/.local/opt/clawd-on-desk`, Starter `~/.local/bin/clawd-on-desk` (`--no-sandbox`; **kein Autostart mehr**, nur per Hand/rofi starten), Desktop-Eintrag `~/.local/share/applications/clawd-on-desk.desktop`. Startet sich selbst unter XWayland neu (sonst nicht ziehbar). Trägt beim Start seine Hooks in `~/.claude/settings.json` ein (Zustands-Server `127.0.0.1:23333`) – **am 2026-10-13 alle 15 Hooks entfernt**
(Clawd wird nicht mehr benutzt; Sicherung `~/.claude/settings.json.vor-clawd-hooks-entfernt-*.bak`). Wird Clawd wieder gestartet, trägt es sie neu ein.
Die Fensterregel `clawd-on-desk-pet` und `Ui.skipWindow()` sind noch da, tun aber ohne Clawd nichts. Kein Auto-Update: neues AppImage mit `--appimage-extract` entpacken und den Ordner ersetzen.

## agentControl (Claude-Code-Agenten im Raster)

[github.com/zinoos/agent-control](https://github.com/zinoos/agent-control) (von einem Arbeitskollegen, MIT). GTK4-App: jeder Agent = Claude-Code-Sitzung im eigenen tmux-Server (`tmux -L agentcontrol`), als Kachel mit Terminal + Nachrichtenbox; laufen weiter, wenn das Fenster zu ist. Quelltext `~/.local/opt/agent-control` (git, `git pull` aktualisiert), `install.sh` hat nur Symlinks angelegt: `~/.local/bin/{ac,agentcontrol}`, `~/.local/share/applications/agentcontrol.desktop` (rofi). Entfernen: `install.sh --uninstall`. Ohne Skill installiert (`--skill` = Claude darf selbst Agenten starten). CLI: `ac new NAME -C DIR -p "…"`, `ac ls`, `ac send`, `ac peek`, `ac wait`, `ac attach`, `ac kill`. Projekte in `~/.config/agentcontrol/projects.json`. Braucht `~/.local/bin` im PATH von Hyprland (`hl.env("PATH", …)` in hyprland.lua), sonst startet es aus rofi nicht und findet `claude` nicht. Live-Desktops der Agenten zeigt es, weil hypr-computer daneben liegt (`~/.local/opt/hypr-computer`, wird automatisch gefunden).

**Fokus folgt der Maus** (von uns, upstream gemergt als PR #7): `src/agentcontrol/tile.py`: Fährt die Maus über das Terminal einer Kachel, bekommt es den Tastatur-Fokus (`_focus_on_hover`), ausser gerade ist ein Textfeld (Suche) fokussiert.

## hypr-computer (Computer-Use-MCP für Claude)

[github.com/zinoos/hypr-computer](https://github.com/zinoos/hypr-computer) (gleicher Kollege, MIT). MCP-Server: Claude kann Screenshots, OCR, Maus/Tastatur, Fenster, Barrierefreiheits-Baum nutzen. Quelltext `~/.local/opt/hypr-computer` (git), venv `.venv` (mit System-Paketen: PyGObject, evdev, Pillow), eingetragen per `claude mcp add --scope user hypr-computer` (steht in `~/.claude.json`). Pakete dafür: `uv tesseract wtype python3-evdev` (+ schon da: grim, wl-clipboard, at-spi2-core).
- **Jeder Agent bekommt einen eigenen verschachtelten Hyprland** (headless, eigene Konfiguration aus `agentdesk.py`, **nicht** unsere hyprland.lua) mit eigenem Cursor/Fokus/Zwischenablage. Ein Zuschauer-Fenster (Klasse `dev.hypr_computer.viewer`, nur Anzeige) kommt auf den ersten freien **Workspace 4–9/0** → Super+4 … zeigt den Agenten. Fenster zu = Agenten-Desktop beendet.
- Dein echter Desktop (`use_host`): **nur anschauen** (Screenshots, OCR, Fensterliste), keine Maus/Tastatur. War vom 2026-10-29 bis 2026-11-12 per `HYPR_COMPUTER_ALLOW_HOST_INPUT=1` erlaubt – wieder entfernt, weil die KI dann auf dem echten Desktop arbeitete und den Benutzer blockierte. `/dev/uinput`-ACL `user:edu:rw` ist noch gesetzt (harmlos ohne den Schalter).
- **Dein echter Brave mit Logins:** eigener MCP `brave-host` (`@playwright/mcp --extension --background --executable-path /usr/bin/brave-browser --user-data-dir ~/.config/BraveSoftware/Brave-Browser`). Braucht die Erweiterung „Playwright Extension“ (Chrome Web Store, ID `mmlmfjhmonkocbjadbfplnigmagldckm`) im Brave. Beim Verbinden öffnet sich ein Tab, in dem du den Tab auswählst, den die KI steuern darf; sie arbeitet per CDP im Tab, nicht mit deiner Maus/Tastatur, `--background` holt den Tab nicht nach vorn. Regel in `~/.claude/CLAUDE.md`: nur auf ausdrücklichen Wunsch.
- `contrib/agent-places.lua` **nicht** eingebunden (gehört zu seinem `CanvasTiling`); ohne sie landet der Zuschauer einfach auf Workspace N.
- Lokaler Branch `smaller-after-shots` (Benutzer ist Collaborator): `screenshot_after` liefert nur 900 px lange Kante (`HYPR_COMPUTER_AFTER_EDGE`) → ~56 % weniger Bild-Tokens; Anweisung nennt a11y/`wait(until_text)` zuerst. `git pull` auf master geht weiter.
- Test: `OUT=<ordner> .venv/bin/python tests/agent_live.py` (bricht ab, wenn in der Zwischenablage ein Bild liegt – Fehler im Testskript).

## NOA-Entwicklungsumgebung (Super+Shift+D)

`scripts/noa-start.sh`: `podman start noadb` (Postgres, wartet auf `pg_isready`), dann **ein** kitty-Fenster (Klasse `noa-dev`)
mit Tab „backend“ (`gradlew bootRun`) und Tab „frontend“ (`npm start`, kein yarn installiert), danach IntelliJ (Flatpak,
öffnet `noabackend`). Läuft ein Teil schon (Port 8080 / 3000 belegt **oder** der Gradle-/vite-Prozess ist da, IntelliJ offen),
wird er übersprungen; ein zweiter Druck während das Skript noch läuft tut nichts (`flock` auf `$XDG_RUNTIME_DIR/noa-start.lock`,
das Skript wartet bis zu 10 s, bis die Prozesse sichtbar sind). Am Ende meldet
eine Benachrichtigung „gestartet: …“ / „lief schon: …“ (alles schon da: „NOA läuft schon“). Die Tabs entstehen
über eine kitty-Sitzungsdatei in `$XDG_RUNTIME_DIR`; `--hold` lässt sie bei Fehlern offen.
**Fallstrick:** Java 25 ist Standard, Gradle 8.14 läuft darauf nicht → das Skript setzt `JAVA_HOME=/usr/lib/jvm/java-21-openjdk`
nur für den Backend-Tab. Keycloak lokal wird nicht gestartet (`KEYCLOAK_ENABLED=false` in `noabackend/.env`).
**IntelliJ (Flatpak) braucht dasselbe:** das Projekt nutzt als Gradle-JVM `#JAVA_HOME`, im Flatpak ist das `/app/jbr` (Java 25)
→ „Unsupported class file major version 69“ / „Incompatible Gradle JVM“. Die Sandbox sieht `/usr/lib/jvm` nicht, deshalb liegt eine
Kopie des Host-JDK 21 in `~/.jdks/openjdk-21-fedora` (`cp -aL /usr/lib/jvm/java-21-openjdk …`, löst die Symlinks auf, z. B. `cacerts`),
und `flatpak override --user --env=JAVA_HOME=$HOME/.jdks/openjdk-21-fedora com.jetbrains.IntelliJ-IDEA-Community` zeigt darauf.
IntelliJ selbst läuft weiter auf seiner eigenen JBR (der Starter nimmt zuerst `files/jbr`, erst danach `$JAVA_HOME`). Nach einem
JDK-21-Update des Hosts die Kopie neu anlegen (Ordner löschen + `cp -aL` wiederholen).

## Pakete & Quellen

**Pakete/Quellen:** Hyprland-Ökosystem aus COPR `sdegler/hyprland` (auch `hyprland-devel` für Plugins), Quickshell aus COPR `errornointernet/quickshell`.
`qt6-qtshadertools` (Fedora) liefert `/usr/lib64/qt6/bin/qsb` zum Kompilieren der Shader.
`sudo` braucht ein Passwort → für Root-Befehle aus einer KI-Sitzung `pkexec …` benutzen (grafischer Passwort-Dialog).
`zoxide` (Fedora, `z <ordnerteil>` / `zi`): Einrichtung in `~/.bashrc.d/zoxide.sh` (die `.bashrc` liest `~/.bashrc.d/` ein).
`fzf` ist als Abhängigkeit dabei, seine Tastenkürzel (Strg+R/T, Alt+C) sind **nicht** aktiv – dafür müsste
`/usr/share/fzf/shell/key-bindings.bash` eingebunden werden.

## Bekannte Baustelle (nicht vom Desktop)

Kernel `6.19.12` ist als Paket installiert, hat aber **keinen Boot-Eintrag** (kein `vmlinuz` in `/boot`). Darum schlägt
`dracut --regenerate-all --force` (`post_transaction` in `/etc/dkms/framework.conf`) jedes Mal fehl:
`Can't write to /boot/efi/<machine-id>/6.19.12…` – harmlos, die bootbaren Kernel bekommen ihre initramfs trotzdem.
Seit es 7.2.9 gibt, wird 6.19.12 nicht mehr gebraucht → loswerden mit `sudo dnf remove kernel-core-6.19.12-200.fc43`.

**Erledigt 2026-10-08:** Ein abgebrochenes Update vom 2026-04-26 hatte 211 Pakete doppelt in der Paketdatenbank hinterlassen
(daher auch 6.19.12 ohne Boot-Eintrag). `dnf remove --duplicates` gibt es in dnf 5 nicht, `dnf upgrade` scheiterte an
Dateikonflikten der i686-Pakete mit den alten x86_64-Einträgen. Gelöst mit
`rpm -e --justdb --nodeps --noscripts --notriggers $(dnf repoquery --installed --duplicates --latest-limit=-1 -q | sed -E 's/-[0-9]+:/-/')`
+ `dnf upgrade --refresh` → Kernel **7.2.9** (evdi per DKMS gebaut + signiert). Sicherung der alten Paketdatenbank:
`/var/lib/rpmdb-sicherung-20261008-*.tar.gz` (kann weg, wenn alles läuft). Prüfen: `dnf check`, Duplikate:
`rpm -qa --qf '%{NAME}.%{ARCH}\n' | sort | uniq -d`.


## Speicher voll: earlyoom

Beendet bei fast vollem RAM + Swap das einzelne Programm mit dem höchsten Verbrauch. Einstellungen in `/etc/default/earlyoom` (`--avoid`: Hyprland, qs, hyprlock, dnf, Systemdienste …; Regex **ohne Leerzeichen und Anführungszeichen**, weil systemd `$EARLYOOM_ARGS` an Leerzeichen trennt). **`systemd-oomd` nicht einschalten:** Es beendet ganze cgroups, und ohne uwsm liegen Hyprland, Quickshell und kitty zusammen in `session-1.scope` → ganze Sitzung weg. Eingriffe nachlesen: `journalctl -u earlyoom`.

## Backup (restic → Google Drive)

Repo `rclone:gdrive:restic-backup`, Passwort `~/.config/restic/passwort`, Ausnahmen `~/.config/restic/ausnahmen` (Caches, Steam, Flatpak, Arbeitsordner), Google-Zugang `~/.config/rclone/rclone.conf` (Bereich `drive.file`) – alle drei nicht im Git. **Automatisch täglich** (seit 2026-11-11): `~/.config/systemd/user/backup.timer` → `backup.service` (`restic unlock` → `backup` mit Nice 19/IO idle, `--pack-size 64`, Standby gesperrt, bei Fehler nach 10 min neuer Versuch → `forget --keep-daily 7 --keep-weekly 4 --keep-monthly 12 --prune`). Verpasste Läufe holt `Persistent=true` nach dem Einschalten nach.
`~/downloads/snap` (Snapchat-Export, 18 GB) ist seit 2026-11-18 ausgenommen (Wunsch).
Schlägt ein Versuch fehl, meldet `ExecStopPost` das sofort als kritische Benachrichtigung (bleibt stehen); Restart probiert alle 10 min weiter.
Von Hand: `systemctl --user start backup.service`; Verlauf: `journalctl --user -u backup`; Stände: `RESTIC_REPOSITORY=rclone:gdrive:restic-backup RESTIC_PASSWORD_FILE=~/.config/restic/passwort restic snapshots`. Zurückholen: `… restic restore latest --target ~/wiederherstellung --include <pfad>`. **Ohne `~/.config/restic/passwort` ist das Backup nicht lesbar** → Passwort zusätzlich ausserhalb des Laptops aufbewahren.
**Eigene OAuth-Client-ID** (seit 2026-11-11, eigenes Google-Cloud-Projekt im privaten Konto, App „In Produktion“, Bereich nur `drive.file`; Client-JSON `~/.config/rclone/gdrive-client.json`) – die geteilte rclone-Kennung wurde von Google gedrosselt (403 rateLimitExceeded). **Fallstrick `drive.file`:** rclone sieht nur Dateien, die *diese* Client-ID angelegt hat → nach Wechsel der Client-ID ist das alte Repo unsichtbar (daher neuer Ordner `restic-backup`; der alte Ordner `laptop-backup` in Drive ist ein abgebrochener Versuch und kann weg). Neu anmelden: `rclone config reconnect gdrive: --auto-confirm`. Nach Standby kann die Uhr 1 h falsch gehen (RTC in Ortszeit), dann hält rclone ein abgelaufenes Token für gültig (`authError`), bis die Stunde um ist.
**Speicher:** seit 2026-12-02 Google AI Plus (Studentenangebot, 400 GB, 1 Jahr gratis, danach 5 CHF/Monat → vor Ablauf Ende 2027 kündigen oder verlängern). Vorher 15 GB voll → `storageQuotaExceeded`, keine Sperrdatei mehr schreibbar, Backups 26.11.–02.12. fehlgeschlagen. Prüfen: `rclone about gdrive:`.
**Fallstrick volles Drive:** abgebrochene Uploads hinterlassen Index-Einträge ohne Pakete (`packs from index missing`, prune bricht ab). Reparatur: `restic repair index` → Backup erneut (lädt Fehlendes nach) → `restic repair snapshots --forget` (alte Stände verlieren die verlorenen Dateien) → `restic check`.
**Papierkorb:** `prune` verschiebt gelöschte Pakete in den Drive-Papierkorb (zählt 30 Tage zum Speicher). `rclone cleanup` geht mit `drive.file` nicht (403 Scope) → stattdessen `rclone delete gdrive:restic-backup --drive-trashed-only --drive-use-trash=false`. Snapchat-Export am 2026-12-02 auch aus dem alten Stand vom 15.11. entfernt (`restic rewrite --exclude`), Repo danach 7,3 GiB.

## Bluetooth: gesperrte Geräte

Der Xbox-Controller ist per `bluetoothctl block <MAC>` gesperrt (bleibt über Neustarts) und kann sich nicht verbinden. Wieder erlauben: `bluetoothctl unblock <MAC>`. Neue Controller müssen erst gekoppelt werden und sind nicht automatisch gesperrt.

## iPhone spiegeln & bedienen (UxPlay + Bluetooth-HID)

**Anzeige:** Paket `uxplay` (AirPlay-Mirroring-Empfänger, GPLv3), User-Dienst `~/.config/systemd/user/uxplay.service`
(`-n 8155-Laptop -vs waylandsink -fps 60 -vsync no`, gestartet über `scripts/iphone-uxplay.sh`: zeilenweise Ausgabe + Passwort `-pw` + `-d 1`).
`-vsync no`: Bild wartet nicht auf den Ton-Abgleich → weniger Verzögerung (Wunsch). **Hoch-/Querformat:** nur im Debug-Log (`-d 1`) meldet
UxPlay die Bildgrösse (`width_source = … width = … height = …`, bei Start und beim Drehen) → `iphone-uxplay.sh` ruft
`scripts/iphone-fenster.py <b> <h>` auf: Hochformat 85 % der Bildschirmhöhe, Querformat 80 % der Breite, mittig; das Steuerfenster zieht
mit und rechnet im Querformat mit 932×430 Punkten. Wird **nicht** automatisch gestartet – sonst ist der Laptop dauernd
AirPlay-Ziel im Netz. Ein/Aus: **Super+Shift+A**, Kachel „iphone spiegeln“ im Kontrollzentrum (`Iphone.qml`) oder
`scripts/iphone.sh an|aus|toggle|status`. Verbinden: iPhone → Kontrollzentrum → Bildschirmsynchronisierung → „8155-Laptop“;
am iPhone das **Passwort** eingeben (steht in der Benachrichtigung beim Einschalten, später: `scripts/iphone.sh passwort`;
Datei `~/.local/state/8155/iphone-passwort`, 8 Zeichen, zufällig, nicht im Git). **`-pin` nicht verwenden:** UxPlay 1.73.7 lehnt
den 20-Byte-SRP-Beweis des iPhones ab (`client_proof_len 20 invalid`, Prüfung auf 64 Byte in `lib/raop_handlers.h`) → PIN-Fenster
kommt immer wieder; `-pw` nutzt HTTP-Digest und umgeht das. Bei neueren UxPlay-Versionen erneut mit `-pin` probieren.
Netz: **kein Gast-WLAN mit Client-Isolation** (mDNS erreicht das iPhone nicht) – der Persönliche Hotspot des iPhones geht. Firewall: Dienst `mdns` (5353/udp) in
der Zone FedoraWorkstation freigegeben (sonst findet das iPhone den Empfänger nicht), die Datenports liegen im offenen Bereich 1025–65535.
Fensterregel `iphone-spiegel` (Klasse `uxplay`, schwebend, Startgrösse 420×910, Deckkraft fest 1 – nicht abdunkeln).
Debuggen: `journalctl --user -u uxplay`, `avahi-browse -rt _airplay._tcp`; bei Flackern/Schwarz `-vs glimagesink`.

**Bedienung** (AirPlay ist eine Einbahnstrasse, das Bild gibt keine Eingaben zurück): Der Laptop gibt sich per BlueZ als
Bluetooth-LE-HID-Gerät „8155-Laptop-HID“ aus (HID over GATT, Dienst `iphone-hid.service`, Skript `iphone-hid.py`).
**Nur-LE-Modus während der Steuerung:** Der Adapter ist Dual-Mode (Classic + LE auf derselben Adresse). Ein sichtbarer Adapter
liess das iPhone über Classic koppeln (btmon: BR-ACL, Passkey-Abfrage, nach ~30 s `Authentication Failure`; dort gibt es kein
HID-Profil); nur die LE-Werbung als auffindbar (Flags 0x06, per btmon geprüft) reichte iOS nicht, das Gerät tauchte gar nicht auf.
Deshalb ruft `iphone.sh steuern` per **pkexec** (ein Passwort-Dialog) `scripts/iphone-le.sh <pid> <irk>` auf: Adapter aus →
`bredr off` → `privacy on <irk>` (wechselnde Zufallsadressen, fester IRK in `~/.local/state/8155/iphone-irk`) → an; sobald das
Steuerfenster zu ist (oder der Helfer beendet wird) zurück: `privacy off`, `bredr on`, **`ssp on`** (BR/EDR aus löscht SSP mit).
**Keine statische Adresse** (`static-addr`): sie wird zur Identität der LE-Verbindung, bluetoothd lauscht für GATT aber auf der
öffentlichen Adresse → das iPhone bekam auf „Exchange MTU“ keine Antwort, der Kernel trennte nach 4 s (btmon, 2026-10-14). **Solange gesteuert wird, gehen klassische Geräte (Kopfhörer WH-CH720N) nicht.**
Eine polkit-Regel für passwortloses Umschalten wurde bewusst nicht angelegt. Erst danach startet `iphone-hid.service`. Sein Agent nimmt Kopplungen ohne Rückfrage an – deshalb setzt er nach der ersten Kopplung `Pairable=false` (bis der Dienst endet; `iphone-le.sh` stellt `bondable on` wieder her).
Der Dienst registriert einen eigenen BlueZ-Agenten (`NoInputNoOutput`, Just Works), setzt während er läuft den Alias
„8155-Laptop-HID“ (= GAP-Gerätename) und protokolliert Verbinden/Koppeln/Abonnieren im Journal (`journalctl --user -u iphone-hid`).
Geräteinformation (PnP-ID) liefert BlueZ selbst (DeviceID in der EIR) – kein eigener 180A-Dienst. Prüfen: `btmgmt info` (ohne Root)
→ „current settings“ ohne `br/edr`. Debuggen: `pkexec btmon -T > datei` mitschneiden, dabei am iPhone koppeln.
`iphone-steuern.py` (Super+Alt+A): **unsichtbares** SDL-Fenster (Fensterregel `iphone-steuern`, Deckkraft 0,02 – **bei 0 bekommt es in
Hyprland keine Maus**) liegt genau über dem
Spiegelfenster (`uxplay`, folgt per `hyprctl` alle 0,3 s; Super+Maus aufs Steuerfenster verschiebt das Spiegelbild mit).
PySDL2 kommt ab Fedora 45 per pip nach `/usr/local/lib/python3.X/site-packages` (Paket `python3-pysdl2` gibt es dort nicht mehr; `iphone.sh` startet mit `python3 -E -P` – **nicht `-I`**: in Fedora 45 hängt `/usr/local/…/site-packages` an der User-Site, `-I`/`-s` blendet es aus) → bei neuem Python-Minor neu installieren. Ebenso venvs neu bauen (`hypr-computer/.venv`, `~/.cache/grub-ghost/venv`); `graphify` (uv-Tool) läuft auf uv-Python 3.14, weil tree-sitter für 3.15 nicht baut.
**Klick aufs Spiegelbild fängt die Maus ein** (SDL-Relativmodus = Wayland-Pointer-Lock, Hinweis per Benachrichtigung): der iPhone-Zeiger
springt an die Klickstelle und folgt; Klick, Mausrad, Tastatur gehen ans iPhone. **Strg+Alt** gibt frei (auch Fokusverlust). Der
Einfang-Klick selbst geht nicht ans iPhone. Nur Darüberfahren tut nichts (Wunsch: nicht aus Versehen rein- oder rausrutschen). Super+Q beendet.
iOS kennt nur **relative** Mäuse mit Beschleunigung: beim Einfangen wird der Zeiger in die Ecke gedrückt (klemmt dort = bekannte
Position) und dann zur Klickstelle gefahren (Schritte (4,4) alle 15 ms, gemessen ~2 Punkte/Einheit, `GAIN`), danach relativ
nachgeführt (`SPEED`). Kleine Abweichungen sieht man nicht – man führt den iPhone-Zeiger nach Sicht.
Neues oder fokussiertes Spiegelfenster rutscht nach oben → Steuerfenster per `alter_zorder({mode="top"})` wieder darüber. **Kein
`hl.dsp.focus`**: das setzt den Mauszeiger in die Fenstermitte (Zeiger „teleportierte“ alle 0,3 s zurück, neues Fenster hat focusHistoryID −1).
Bewegung geht wie bei einer echten Maus in **15-ms-Paketen** raus (`TICK`, `SPEED` Einheiten/Pixel): einzelne Mini-Meldungen pro
SDL-Ereignis bremste iOS fast auf null (Zeiger kroch nur). Der Root-Helfer hängt an der PID von `iphone.sh`, nicht am Fenster:
`kill -USR1 <fenster-pid>` lädt `iphone-steuern.py` neu (Exit 75), ohne Bluetooth umzuschalten oder nach dem Passwort zu fragen.
**Nur eine Sitzung** (`flock` auf `$XDG_RUNTIME_DIR/iphone-steuern.lock`): zwei Steuerfenster kämpften um die Ebene (Zeiger sprang
alle ~0,8 s in die Ecke), ein zweiter Helfer trennte das iPhone. Super+Alt+A während einer Sitzung beendet sie. Testen ohne Bluetooth:
`IPHONE_HID_SOCK=/tmp/x.sock IPHONE_DEBUG=1 python3 -E -P scripts/iphone-steuern.py` und dort mitlesen (Ereignisse auf stderr).
**Achtung:** `hyprctl dispatch 'hl.dsp.cursor.move(…)'` erzeugt nur Ein-/Austritt, **keine** Bewegungsereignisse – Bewegung nur mit echter Maus testbar.
Ohne Spiegelfenster wandert das Steuerfenster auf den Special-Workspace `iphone-steuern` (sonst finge es unsichtbar Klicks ab).
**WLAN:** Der Laptop fiel zweimal aus dem iPhone-Hotspot (Kernel: `missed beacons`) zurück ins Gast-WLAN → Spiegelung weg; am iPhone
Hotspot-Einstellungen öffnen und `nmcli connection up "iPhone (2)"`, dann neu spiegeln. Seit 2026-10-14: „iPhone (2)“ hat
`autoconnect-priority 10`, und solange `uxplay.service` läuft, verbindet `iphone-uxplay.sh` alle 20 s zurück in den Hotspot, wenn er
sichtbar ist (NetworkManager wechselt von sich aus nie von einem aktiven Netz weg). Kostet mobile Daten.
**Ursache der Abbrüche:** der Hotspot lief auf **2,4 GHz** (2437 MHz, iPhone-Option „Maximale Kompatibilität“) – dasselbe Band wie
Bluetooth; mit aktiver BLE-Verbindung (Steuerung) gingen Beacons verloren. Abhilfe: am iPhone „Maximale Kompatibilität“ **aus** → 5 GHz.
Achtung: der grosse graue Kreis im Spiegelbild ist der AssistiveTouch-Knopf, der Zeiger ist ein kleiner Punkt.
SDL statt evdev, weil der Benutzer nicht in der Gruppe `input` ist (kein Rechtegewinn nötig).
Einmalig am iPhone: Einstellungen → Bedienungshilfen → Tippen → AssistiveTouch **an**, dann Bluetooth → „8155-Laptop-HID“ koppeln.
Protokoll Fenster → Dienst: Unix-Datagramme an `$XDG_RUNTIME_DIR/iphone-hid.sock` (`m dx dy [rad]`, `b maske`, `k mods tasten…`).
Stand 2026-10-14: Kopplung mit iPhone 15 Pro Max (iOS 26) klappt, Bewegen und Klicken getestet (Klick per Socket, Spiegelbild per grim geprüft).

## LocalSend (Dateien ans iPhone/Mac)

Ersatz für AirDrop (bis 2026-10-28 `omdrop`: brauchte exklusiven Funk, das WLAN war währenddessen getrennt). LocalSend läuft über das
normale WLAN, Internet bleibt an. Flatpak `org.localsend.localsend_app` (User, Flathub); Start über die 󰀃-Kapsel in der Leiste oder
`flatpak run org.localsend.localsend_app`. Beide Geräte im selben WLAN (Gäste-WLAN mit Client-Isolation → sehen sich nicht). Empfangen: Ordner in der App einstellen.

## Präsentationsmodus (`scripts/praesentation.sh`)

- **Super+P** / Anzeige-Taste (`XF86Display`): `toggle` – externe Bildschirme zeigen das Laptop-Bild (`hl.monitor{ mirror = "eDP-1" }`, Auflösung `preferred`) ↔ erweitert. „Erweitern“ ist `hyprctl reload`, das liest `monitors.lua` neu (also die eigene Anordnung).
- Gespiegelte Monitore fehlen in `hyprctl monitors`, stehen aber in `monitors all` mit `mirrorOf != "none"` – darauf prüft das Skript.
- **Super+Strg+1 / Super+Strg+2**: `zoom in|out` ändert `cursor:zoom_factor` um 0,5 (1×–8×); gedrückt halten wiederholt nach kurzer Pause (`repeating = true`, Tasten-Wiederholrate), gezoomt wird der Bildschirm unter der Maus. Mit Super, damit Strg+1/2 in Apps (Browser-Tabs) frei bleibt. Ein `hyprctl reload` setzt den Zoom zurück; `zoom reset` ebenso.

## Schnappschüsse (Snapper) & Update-Meldung

- Btrfs-Layout (Fedora-Standard): Subvolume `root` (`/`) und `home` (`/home`); `/boot` ist ext4 und **nicht** in den Schnappschüssen. Snapper-Konfigurationen `root` und `home` (`snapper list-configs`), Schnappschüsse in `/.snapshots` bzw. `/home/.snapshots`.
- `root`: je ein Paar **pre/post vor und nach jeder dnf-Transaktion** (`/etc/dnf/libdnf5-plugins/actions.d/snapper.actions`, Paket `libdnf5-plugin-actions`), dazu stündlich 3 / täglich 3 (`snapper-timeline.timer`, Aufräumen `snapper-cleanup.timer`). `home`: stündlich 5 / täglich 7 / wöchentlich 2. Limits ändern: `snapper -c <name> set-config …`. Gelöschte grosse Dateien (Videos) belegen Platz, bis ihr Schnappschuss abläuft.
- GUI: `btrfs-assistant`. Datei zurückholen: `/home/.snapshots/<Nr>/snapshot/…` kopieren (nur lesen). Update rückgängig: `sudo snapper -c root undochange <pre>..<post>` (Nummern aus `snapper -c root list`).
- Energie: `tuned` + `tuned-ppd` machen das schon (Akku-Erkennung, `/etc/tuned/ppd.conf`) – kein TLP/power-profiles-daemon (kollidiert mit tuned-ppd).
- Update-Meldung: `scripts/updates-pruefen.sh` (User-Timer `updates-pruefen.timer` in `~/.config/systemd/user`, täglich) meldet nur, installiert nichts; weist bei Hyprland/Kernel auf das Neubauen der Plugins hin.
- Mauszeiger: **Super+Z** schaltet einen farbigen Ring um den Zeiger (`PointerRing.qml`, IPC `qs ipc call pointer toggle`). `hyprctl setcursor` ging nicht (Zeigergrösse änderte sich nicht), deshalb der Ring. `zeiger-position.py` fragt den Hyprland-Socket direkt (`/cursorpos`, **mit** Schrägstrich) – nur aktiv, solange der Ring an ist.
