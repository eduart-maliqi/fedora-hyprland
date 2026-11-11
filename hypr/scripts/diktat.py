#!/usr/bin/env python3
"""Diktieren per Super+T: erster Druck nimmt auf, zweiter schickt an OpenAI Whisper und tippt den Text ins aktive Fenster."""
import os
import signal
import subprocess
import sys
import time

from lyrics import HALLU, NetError, openai_key, whisper

RUN = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
STATE = f"{RUN}/8155-diktat"
AUDIO = f"{RUN}/8155-diktat.wav"
MAX_SEKUNDEN = "600"
MIN_BYTES = 32_000  # 1 s bei 16 kHz mono
PROMPT = "Hallo, das ist ein Diktat auf Deutsch, mit Satzzeichen."


def notify(titel, text="", ersetzt="", ms=3000):
    cmd = ["notify-send", "-a", "diktat", "-p", "-t", str(ms)]
    if ersetzt:
        cmd += ["-r", ersetzt]
    return subprocess.run(cmd + [titel, text], capture_output=True, text=True).stdout.strip()


def bereinigen(text):
    text = (text or "").strip()
    # Auf Stille erfindet Whisper Floskeln oder wiederholt den Prompt; nur kurze Texte prüfen,
    # sonst fiele ein echter Satz mit „abonnieren“ oder „www.“ weg.
    if text == PROMPT or (len(text) < 60 and HALLU.search(text)):
        return ""
    return text


def laeuft():
    """PID + Benachrichtigungs-ID der laufenden Aufnahme, sonst None."""
    try:
        with open(STATE) as f:
            pid, note = f.read().split()
        with open(f"/proc/{pid}/comm") as f:
            return (int(pid), note) if f.read().strip() == "timeout" else None
    except (OSError, ValueError):
        return None


def starten():
    if not openai_key():
        notify("diktat", "kein OpenAI-Key – einmal `lyrics.py key` ausführen", ms=8000)
        return
    if "MUTED" in subprocess.run(["wpctl", "get-volume", "@DEFAULT_AUDIO_SOURCE@"], capture_output=True, text=True).stdout:
        notify("diktat", "mikrofon ist stumm – erst einschalten", ms=5000)
        return
    # timeout: eine vergessene Aufnahme hört von selbst auf, das Mikro bleibt nie dauerhaft offen
    p = subprocess.Popen(["timeout", "-s", "INT", MAX_SEKUNDEN, "pw-record", "--rate", "16000", "--channels", "1", AUDIO],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    note = notify("diktat hört zu …", "Super+T beendet", ms=0)
    with open(STATE, "w") as f:
        f.write(f"{p.pid} {note or 0}")


def tippen(text):
    try:
        subprocess.run(["wtype", "--", text + " "], check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        subprocess.run(["wl-copy"], input=text, text=True)
        return False


def beenden(pid, note):
    note = "" if note == "0" else note
    os.kill(pid, signal.SIGINT)
    for _ in range(60):  # pw-record muss die WAV-Datei erst abschliessen
        if not os.path.exists(f"/proc/{pid}"):
            break
        time.sleep(0.05)
    os.unlink(STATE)
    try:
        if os.path.getsize(AUDIO) < MIN_BYTES:
            notify("diktat", "zu kurz, nichts erkannt", note)
            return
        notify("diktat", "wird umgewandelt …", note, ms=0)
        text = bereinigen(whisper(AUDIO, openai_key(), PROMPT).get("text"))
        if not text:
            notify("diktat", "nichts erkannt", note)
        elif tippen(text):
            notify("diktat", "fertig", note, ms=1200)
        else:
            notify("diktat", "tippen ging nicht – Text liegt in der Zwischenablage", note, ms=8000)
    except (NetError, OSError, ValueError) as e:
        notify("diktat fehlgeschlagen", str(e)[:200], note, ms=8000)
    finally:
        if os.path.exists(AUDIO):
            os.unlink(AUDIO)


def test():
    assert bereinigen("  Hallo Welt. ") == "Hallo Welt."
    assert bereinigen(None) == ""
    assert bereinigen(PROMPT) == ""
    assert bereinigen("Untertitel der Amara.org-Community") == ""
    lang = "Bitte den Kanal nicht abonnieren, denn dieser Satz ist lang genug und echt gesprochen."
    assert bereinigen(lang) == lang
    print("ok")


if __name__ == "__main__":
    if "--test" in sys.argv:
        test()
    elif (aktiv := laeuft()):
        beenden(*aktiv)
    else:
        starten()
