# Hyprland-Plugins: HyprWindowShade (+ eingebautes Wackelfenster)

> Teil der 8155-Doku. Kern (Regeln, Tastenkürzel, Dateistruktur): `~/.config/hypr/AGENTS.md`.

HyprWindowShade hängt an der genauen Hyprland-Version → **nach jedem Hyprland-Update neu bauen**: `scripts/windowshade.sh build`
(passt der Quelltext nicht mehr zu den Headern: `scripts/windowshade.sh update`)
(`hyprland-devel` muss dieselbe Version wie `hyprland` haben: `rpm -q hyprland hyprland-devel`).

## Wackelfenster (Super+G) – in Hyprland eingebaut
Fenster verformen sich beim Verschieben wie Wackelpudding und schwingen nach. Seit **Hyprland 0.57** eingebaut
(`decoration.wobble`: `enabled`, `stiffness` 200, `damping` 12, `mass` 1, `intensity` 0.2, `mesh` 12) – das eigene Plugin
`plugins/wobbly` (bis 2026-11-20, liegt noch in der Git-Geschichte) ist gelöscht, nichts mehr neu zu bauen.
- **An/aus:** `golden.toggle_wobbly()` (Super+G) setzt `decoration.wobble.enabled` und schreibt `~/.local/state/8155/wackelfenster.json`
  (Standard: an); `ModeOsd.qml` zeigt „wackelfenster: an/aus“. Prüfen: `hyprctl getoption decoration.wobble.enabled`.
- **Ausnehmen:** Fensterregel `no_wobble = true` (gesetzt bei Clawd-Pet und `iphone-steuern`). Steht nicht in den Lua-Stubs, wird aber angenommen.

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
