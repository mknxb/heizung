"""Schreibt die Dashboard-JSON zusätzlich lokal in den Web-Station-Ordner der NAS.

Einbinden im bestehenden Collector (dort, wo das Dashboard-Dict gebaut wird):

    from eta_local_publish import write_local, github_due
    write_local(dashboard)            # jede Minute -> LAN-Dashboard ist live
    if github_due():                  # nur alle 5 min -> wie bisher nach GitHub
        push_to_github(dashboard)     # euer vorhandener Push

Die Datei wird atomar ersetzt (tmp + os.replace), damit der Browser nie eine
halb geschriebene JSON liest.
"""
import json
import os
import tempfile
from datetime import datetime

WEB_DATA = os.environ.get("ETA_WEB_JSON", "/volume1/web/heizung/data/eta_dashboard.json")
GITHUB_EVERY_MIN = int(os.environ.get("ETA_GITHUB_EVERY_MIN", "5"))


def write_local(obj, path=WEB_DATA):
    d = os.path.dirname(path)
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=d, prefix=".eta_", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        os.chmod(tmp, 0o644)  # Web Station (Benutzer http) muss lesen dürfen
        os.replace(tmp, path)
    except Exception:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def github_due(now=None):
    """True, wenn in dieser Minute nach GitHub gepusht werden soll."""
    now = now or datetime.now()
    return now.minute % GITHUB_EVERY_MIN == 0
