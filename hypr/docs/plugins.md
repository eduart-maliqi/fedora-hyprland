# Hyprland-Plugins: Wackelfenster, HyprWindowShade

> Teil der 8155-Doku. Kern (Regeln, Tastenkürzel, Dateistruktur): `~/.config/hypr/AGENTS.md`.

Beide hängen an der genauen Hyprland-Version → **nach jedem Hyprland-Update neu bauen**:
`~/.config/hypr/plugins/wobbly/build.sh`, `scripts/windowshade.sh build`
(`hyprland-devel` muss dieselbe Version wie `hyprland` haben: `rpm -q hyprland hyprland-devel`).

## Wackelfenster (Super+G) – eigenes Plugin `wobbly`
Fenster verformen sich beim Verschieben wie Wackelpudding und schwingen nach (wie „wobbly windows“ von Compiz).
Ein fertiges Plugin für Hyprland 0.56 gibt es nicht (WiggleWobble ist seit 2025 verwaist) → selbst geschrieben,
Quelltext `~/.config/hypr/plugins/wobbly/main.cpp`.

```
~/.config/hypr/
├── plugins/
│   └── wobbly/            ← eigenes Hyprland-Plugin „Wackelfenster“ (Super+G), siehe „Wackelfenster“:
│       ├── main.cpp       ← Quelltext (C++, Kommentare deutsch)
│       ├── build.sh       ← bauen + im laufenden Hyprland neu laden (`--nur` = nur bauen); nach jedem Hyprland-Update!
│       └── wobbly.so      ← gebautes Plugin, lädt hyprland.lua per hl.plugin.load
```

- **Funktionsweise:** Vor jedem Bild (`Event::bus()` → `render.pre`) wird geprüft, ob sich ein Fenster bewegt hat
  (`positionAnimation()`). Über jedem Fenster liegt ein Gitter 12×12; bei einer Bewegung bleiben die Gitterpunkte zurück –
  je weiter weg vom **Griffpunkt**, desto mehr (Griff = Maus beim Ziehen mit Super+linke Maus, sonst Fenstermitte mit halber
  Stärke, z. B. bei Tiling-Animationen). Jeder Punkt hängt an einer gedämpften Feder (weiter außen weicher → schwingt versetzt nach).
  Solange ein Fenster wackelt, hängt ein `Render::IWindowTransformer` in `CWindow::m_transformers`: Hyprland zeichnet das
  Fenster dann in einen bildschirmgroßen Puffer, `transform()` zeichnet ihn als verformtes Gitter neu (eigener Shader).
  In Ruhe wird der Transformer wieder entfernt → **im Leerlauf kein Mehraufwand**, keine Extra-Bilder.
- **Bilder selbst antreiben:** Solange etwas wackelt, läuft ein `CEventLoopTimer` (8 ms) und beschädigt die Fensterfläche – nur so
  kommen nach dem Ende von Hyprlands eigener Fensteranimation weiter Bilder. Schaden aus `render.pre` allein (oder `scheduleFrame`
  dort) lieferte nur 2–4 fps → das Wackeln lief ~5 s in Zeitlupe nach. Die Physik-Zeit pro Bild ist auf 1/15 s gekappt (`MAX_DT`).
- Wackelt **nicht**: Vollbild-Fenster, Fenster mit Regel `no_anim` (Clawd-Pet), Sprünge > 600 px pro Bild (z. B. auf
  anderen Bildschirm geschoben), beim Größe-Ändern per Maus. Popups/Menüs bleiben gerade (Transformer gelten nur fürs Hauptfenster),
  ebenso Screenshots/Live-Vorschauen (Aufgabenansicht), weil Hyprland die „standalone“ zeichnet.
- **Einstellungen** (in `hyprland.lua`, gibt es erst nach dem Laden des Plugins):
  `hl.config({ plugin = { wobbly = { enabled = true, stiffness = 180, damping = 7, strength = 1 } } })` –
  `stiffness` höher = schneller zurück, `damping` höher = weniger Nachschwingen, `strength` 0–2 = wie stark es beim Ziehen zurückbleibt.
  Prüfen: `hyprctl getoption plugin:wobbly:enabled`.
- **An/aus:** `golden.toggle_wobbly()` (Super+G) setzt `plugin.wobbly.enabled` und schreibt `wackelfenster.json`;
  beim Laden der Konfiguration wird der gespeicherte Zustand übernommen (Standard: an). `ModeOsd.qml` zeigt „wackelfenster: an/aus“.
- **Laden:** `hl.plugin.load(…/wobbly.so)` in `hyprland.lua` (nur wenn die Datei existiert). Hyprland lädt Plugins erst
  **nach** dem ersten Einlesen und liest die Konfiguration dann nochmal – deshalb setzt `apply_wobbly()` den Wert nur,
  wenn `hl.get_loaded_plugins()` schon `wobbly` enthält (sonst Fehler „unbekannte Option“).
- **Nach jedem Hyprland-Update neu bauen:** `~/.config/hypr/plugins/wobbly/build.sh` (braucht `hyprland-devel` in **derselben**
  Version wie `hyprland`; baut in `wobbly.so.neu` und benennt dann um – eine geladene `.so` nie direkt überschreiben,
  sonst stürzt Hyprland ab). Passt die `.so` nicht zur Version, verweigert das Plugin den Start mit Hinweis.
- **Fallstricke beim Programmieren** (für Änderungen an `main.cpp`):
  `CMonitor::resources()` ist ein WP auf ein **UP** → niemals `.lock()` (Assertion „tried to lock a CWeakPointer over a
  CUniquePointer“ → Absturz), direkt `->` benutzen. `g_pHyprOpenGL` liegt im Namensraum `Render::GL`. GL-Zustand nur über
  Hyprlands Cache ändern (`useShader`, `blend`, `scissor`), sonst stimmt der Cache nicht mehr. Dasselbe Plugin nie unter zwei
  Pfaden gleichzeitig laden: die zweite Kopie bekommt ihre Einstellungen nicht registriert (Namenskollision) und tut nichts.
  Erst im **verschachtelten Test-Hyprland** ausprobieren (siehe `docs/testen.md`) – ein Absturz dort trifft den Desktop nicht.

## HyprWindowShade – Fenster-Shader (Hyprland-Plugin)

Fragment-Shader pro Fenster/Ebene/Klasse, auch Öffnen-/Schließen-Animationen ([GitHub](https://github.com/ManofJELLO/HyprWindowShade)).
- **Ohne hyprpm** gebaut: Quelltext (git) in `~/.local/opt/HyprWindowShade`, gebaut gegen das Paket **`hyprland-devel`** (gleiche COPR-Version wie `hyprland`, Header-Commit = laufender Commit), installiert nach `~/.local/share/hyprland/plugins/HyprWindowShade.so` + `….so.stamp` („<Hyprland-Commit> <md5>“). Geladen im Autostart per `scripts/windowshade.sh load` – lädt **nur**, wenn der Stamp-Commit zum laufenden Hyprland passt und die Prüfsumme stimmt, sonst Benachrichtigung (ein Plugin mit falscher ABI würde Hyprland abstürzen lassen).
- **Nach jedem Hyprland-Update:** `windowshade.sh build` (neue Quelltext-Version: `windowshade.sh update`); `hyprland-devel` muss dieselbe Version wie `hyprland` haben (`rpm -q hyprland hyprland-devel`).
- **Eingerichtet** (seit 2026-10-07, Regeln `shader-*` in `hyprland.lua`, Dateien in `hypr/shaders/`): Goldstaub beim Öffnen (Schliessen bewusst ohne Shader), inaktive Fenster warm abgedunkelt (`+shader_inactive`, kostet beim aktiven Fenster nichts), Glanz beim Fokus (`+shader_focus` – kommt auch bei jedem Workspace-Wechsel und im geordneten Modus beim Drüberfahren mit der Maus), Puls bei urgent.
- Stärke/Dauer: Konstanten oben in der jeweiligen `.glsl` (`// @duration` = Länge); Speichern lädt den Shader sofort neu, Fehler kommen als rote Hyprland-Meldung. Ein Close-Shader **muss** bei `progress = 1` ganz durchsichtig sein; er gibt auch die Dauer fürs Nachrutschen der Nachbarfenster vor. Vollbild-Fenster bekommen keine Shader. `v_texcoord`: y = 0 oben; beim Schliessen ist die Textur bildschirmgroß → Lage über `window_rect` rechnen.
- **Fallstrick:** Regel entfernen nimmt den Tag offenen Fenstern **nicht** weg (auch nicht beim Neuladen) → von Hand: `hyprctl dispatch 'hl.dsp.window.tag({ tag = "-<tag>*", window = "address:0x…" })'` (mit `*` am Ende = von einer Regel gesetzter Tag), danach `hyprctl reload`, damit das Plugin die Tags neu liest.
- **Allgemein:** Fensterregel mit Tag `+shader:/pfad.glsl` (auch `shader_active`, `shader_inactive`, `shader_open`, `shader_close`, `shader_floating`, `shader_fullscreen` …) oder Lua `hl.plugin.HyprWindowShade.classshader(klasse, pfad|"clear")`, `…togglewindowshader(pfad)`, `…layershader(namespace, pfad)`, `…reloadshaders()` – Aufrufe nur in `hyprland.start`-Callbacks/Binds (beim Parsen ist das Plugin noch nicht geladen).
- Shader: GLSL ES 3.20 (`#version 320 es`, `in vec2 v_texcoord`, `out vec4 fragColor`, `uniform sampler2D tex`), vormultipliziertes Alpha. Hängt sich in `CHyprOpenGLImpl::draw/useShader` und die Fade-out-Funktionen ein; fremde Shader (z. B. vom Wackelfenster-Plugin) laufen unverändert durch. Prüfen: `hyprctl plugin list`.

Shader-Dateien:
```
~/.config/hypr/
└── shaders/              ← Fenster-Shader fürs Plugin HyprWindowShade (GLSL ES 3.20, Kommentare deutsch), Regeln in hyprland.lua:
    ├── goldstaub-oeffnen.glsl    ← Öffnen: Fenster setzt sich aus Körnern zusammen (unten → oben), Körner glühen amber, 0,55 s
    ├── goldstaub-schliessen.glsl ← Schliessen: verglüht in Körner (unten → oben), 0,6 s – **nicht aktiv** (Wunsch), liegt bereit
    ├── dim-inaktiv.glsl          ← inaktive Fenster Richtung Tintenblau abdunkeln (`STAERKE` 0.6) + leicht entsättigen
    ├── fokus-glanz.glsl          ← beim Fokus: warmer Lichtstreifen schräg über das Fenster, 0,45 s
    └── alarm-puls.glsl           ← „Aufmerksamkeit“ (urgent): 2× amber Schein vom Rand, 1,2 s
```
