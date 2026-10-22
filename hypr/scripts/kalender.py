#!/usr/bin/env python3
"""Termine für das Kontrollzentrum (quickshell/CalendarService.qml).

Liest alle Kalender aus der Evolution-Datenbank. Das Google-Konto steckt dort über die GNOME-Online-Konten,
dieses Skript braucht also kein eigenes Passwort oder Token.

  kalender.py [tage]                     ab heute 0 Uhr, Standard 45 Tage
  kalender.py neu <titel> <start> <ende>  Termin im Google-Kalender anlegen (Format wie start/end unten)
  kalender.py loeschen <src> <uid> [rid]  Termin löschen; mit rid nur dieses Vorkommen einer Serie

Ausgabe (JSON): {"events": [{"title", "start", "end", "allDay", "cal", "src", "uid", "rid", "readonly"}], "error": ""}
  start/end: lokale Zeit "YYYY-MM-DDTHH:MM"; ganztägig "YYYY-MM-DD" (end = letzter Tag, inklusive)
  neu/loeschen geben {"error": ""} aus
"""
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta


def lokal(t):
    """ICalTime → naives datetime in der Zeitzone des Rechners."""
    if t.is_date():
        return datetime(t.get_year(), t.get_month(), t.get_day())
    zone = t.get_timezone()
    if t.is_utc() or zone is not None:
        return datetime.fromtimestamp(t.as_timet_with_zone(zone))
    return datetime(t.get_year(), t.get_month(), t.get_day(), t.get_hour(), t.get_minute())


def verbinden(src, ECal):
    # 0 s würde ewig auf eine Verbindung warten, 1 s reicht: danach kommen die Daten aus dem lokalen Zwischenspeicher
    return ECal.Client.connect_sync(src, ECal.ClientSourceType.EVENTS, 1, None)


def quelle_lesen(src, von, bis, ECal):
    client = verbinden(src, ECal)
    readonly = client.is_readonly()
    rohe = []
    client.generate_instances_sync(von, bis, None, lambda *a: (rohe.append(a), True)[1], None)
    out = []
    for comp, s, e, *_ in rohe:
        start, ende = lokal(s), lokal(e)
        ganztags = s.is_date()
        if ganztags:
            ende = max(start, ende - timedelta(days=1))
        fmt = "%Y-%m-%d" if ganztags else "%Y-%m-%dT%H:%M"
        rid = comp.get_recurrenceid()
        out.append({"title": comp.get_summary() or "(ohne Titel)", "start": start.strftime(fmt),
                    "end": ende.strftime(fmt), "allDay": ganztags, "cal": src.get_display_name(),
                    "src": src.get_uid(), "uid": comp.get_uid(), "readonly": readonly,
                    "rid": rid.as_ical_string() if rid and not rid.is_null_time() else ""})
    return out


def ical_zeit(text, ICalGLib):
    if "T" not in text:
        d = datetime.strptime(text, "%Y-%m-%d")
        t = ICalGLib.Time.new_null_time()
        t.set_date(d.year, d.month, d.day)
        t.set_is_date(True)
        return t
    ts = int(datetime.strptime(text, "%Y-%m-%dT%H:%M").timestamp())
    return ICalGLib.Time.new_from_timet_with_zone(ts, False, ICalGLib.Timezone.get_utc_timezone())


def neu(registry, titel, start, ende, ECal, EDataServer, ICalGLib):
    quellen = registry.list_enabled(EDataServer.SOURCE_EXTENSION_CALENDAR)
    beschreibbar = [q for q in quellen if not verbinden(q, ECal).is_readonly()]
    if not beschreibbar:
        raise RuntimeError("kein beschreibbarer Kalender")
    # Google (caldav) vor dem lokalen „Persönlich“, damit der Termin auch aufs Handy kommt
    ziel = next((q for q in beschreibbar
                 if q.get_extension(EDataServer.SOURCE_EXTENSION_CALENDAR).get_backend_name() != "local"),
                beschreibbar[0])
    comp = ICalGLib.Component.new_vevent()
    comp.set_summary(titel)
    s, e = ical_zeit(start, ICalGLib), ical_zeit(ende, ICalGLib)
    if s.is_date():
        e.adjust(1, 0, 0, 0)  # DTEND ist bei ganztägigen Terminen exklusiv
    comp.set_dtstart(s)
    comp.set_dtend(e)
    verbinden(ziel, ECal).create_object_sync(comp, ECal.OperationFlags.NONE, None)


def loeschen(registry, src, uid, rid, ECal):
    quelle = registry.ref_source(src)
    if quelle is None:
        raise RuntimeError("Kalender nicht gefunden")
    art = ECal.ObjModType.THIS if rid else ECal.ObjModType.ALL
    verbinden(quelle, ECal).remove_object_sync(uid, rid or None, art, ECal.OperationFlags.NONE, None)


def main():
    befehl = sys.argv[1] if len(sys.argv) > 1 else "45"
    try:
        import gi
        gi.require_version("EDataServer", "1.2")
        gi.require_version("ECal", "2.0")
        gi.require_version("ICalGLib", "3.0")
        from gi.repository import ECal, EDataServer, ICalGLib
        registry = EDataServer.SourceRegistry.new_sync(None)
        quellen = registry.list_enabled(EDataServer.SOURCE_EXTENSION_CALENDAR)
    except Exception as e:
        print(json.dumps({"events": [], "error": f"Evolution-Datenbank nicht erreichbar: {e}"}))
        return

    if befehl in ("neu", "loeschen"):
        try:
            if befehl == "neu":
                neu(registry, *sys.argv[2:5], ECal, EDataServer, ICalGLib)
            else:
                loeschen(registry, sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "", ECal)
            print(json.dumps({"error": ""}))
        except Exception as e:
            print(json.dumps({"error": str(e)}, ensure_ascii=False))
        return

    tage = int(befehl)

    heute = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    von = int(heute.timestamp())
    bis = int((heute + timedelta(days=tage)).timestamp())

    events, fehler = [], []
    with ThreadPoolExecutor(max_workers=max(1, len(quellen))) as pool:
        futures = [(q, pool.submit(quelle_lesen, q, von, bis, ECal)) for q in quellen]
        for q, f in futures:
            try:
                events += f.result()
            except Exception as e:
                fehler.append(f"{q.get_display_name()}: {e}")

    events.sort(key=lambda ev: (ev["start"], ev["title"]))
    # nur melden, wenn gar nichts lesbar war – ein einzelner kaputter Kalender soll die Anzeige nicht kippen
    error = "; ".join(fehler) if fehler and len(fehler) == len(quellen) else ""
    print(json.dumps({"events": events, "error": error, "updated": int(time.time())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
