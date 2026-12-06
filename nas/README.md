# Lokales Live-Dashboard auf der NAS (Heimnetz)

Dieselbe `index.html` läuft zweimal:

| Wo | URL | Daten | Aktualisierung |
|---|---|---|---|
| Heimnetz | `http://<NAS-IP>/heizung/` | `/volume1/web/heizung/data/eta_dashboard.json`, jede Minute vom Collector geschrieben | Seite lädt alle 20 s nach |
| Extern | `https://mknxb.github.io/heizung/` | JSON im Repo, Push alle 5 min | Seite lädt alle 60 s nach |

Die Seite erkennt selbst, wo sie läuft (alles außer `*.github.io` gilt als Heimnetz) und zeigt
oben „LAN · live“. Ist die lokale JSON nicht erreichbar oder älter als 10 min, nimmt sie
automatisch den GitHub-Stand und zeigt das als Hinweis an.

Der Browser fragt die ETA (192.168.10.37:8080) **nicht** direkt ab: die ETA-API liefert XML
ohne CORS-Header, und die Logik zum Aufbereiten steckt ohnehin im Collector. So bleibt eine
einzige Datenquelle.

## Einrichtung (einmalig)

1. **Web Station installieren**: DSM → Paket-Zentrum → *Web Station*. Dabei entsteht der
   freigegebene Ordner `web` (`/volume1/web`). Der Standard-Server liefert ihn auf Port 80 aus.
2. **Ordner anlegen**: `/volume1/web/heizung/data` (File Station oder per SSH
   `mkdir -p /volume1/web/heizung/data`).
3. **Skripte ablegen**: `eta_local_publish.py` und `sync_web.sh` neben den Collector kopieren
   (z. B. `/volume1/homes/<user>/eta/`).
4. **Collector erweitern** (dort, wo heute das Dashboard-Dict gebaut und gepusht wird):
   ```python
   from eta_local_publish import write_local, github_due
   write_local(dashboard)          # jede Minute
   if github_due():                # alle 5 min, wie bisher
       push_to_github(dashboard)
   ```
   Falls das Dict heute nur alle 5 min gebaut wird, den Bau in den Minuten-Lauf ziehen.
5. **index.html aktuell halten**: Aufgabenplaner → *Erstellen → Geplante Aufgabe →
   Benutzerdefiniertes Skript*, stündlich, Benutzer `root`:
   `sh /volume1/homes/<user>/eta/sync_web.sh`. Einmal manuell ausführen.
6. **Rechte**: Läuft der Collector nicht als `root`, braucht sein Benutzer Schreibrecht auf
   `/volume1/web/heizung/data`. Der Web-Station-Benutzer `http` braucht Leserecht (die Skripte
   setzen 644).
7. **Testen**: `http://<NAS-IP>/heizung/` im Heimnetz öffnen → oben steht „LAN · live“, der
   „Stand“ springt jede Minute weiter.
8. **Home Portal**: Kachel/Link auf `http://<NAS-IP>/heizung/` setzen.

## Optional

- **Weniger Commits auf GitHub**: `ETA_GITHUB_EVERY_MIN=15` als Umgebungsvariable der
  Collector-Aufgabe setzen (extern dann alle 15 min).
- **Anderer Pfad**: `ETA_WEB_JSON` bzw. `ETA_WEB_DIR` setzen.
