# Changelog

Alle nennenswerten Änderungen an diesem Projekt werden hier dokumentiert.

Das Format orientiert sich an [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
die Versionierung folgt [Semantic Versioning](https://semver.org/lang/de/).

## [Unreleased]

### Hinzugefügt
- Die Tageslosung lässt sich ohne API-Schlüssel abrufen und mit einer Zeile auf jeder Website einbinden, samt der vorgeschriebenen Quellenangabe.
- Das Widget lässt sich in Farbe, Schrift und Auswahl der Verse an die eigene Seite anpassen oder füllt vorhandenes Markup der Seite.

### Behoben
- Die Tageslosung in der Bibel in gerechter Sprache zeigt wieder deren Text; seit Ende Oktober stand dort der Luthertext.
- Im Kirchenjahr 2026/27 stehen am 17., 24. und 31. Januar 2027 jetzt der 2., 3. und letzte Sonntag nach Epiphanias mit ihren Texten.
- Die Tageslosung in anderen Übersetzungen als Luther brachte an manchen Tagen den ersten Vers des Kapitels statt des richtigen, zum Beispiel bei Johannes 15,4.
- Bei Losungen aus mehreren einzelnen Versen wie Psalm 107,10.13.15 fehlten in anderen Übersetzungen alle Verse nach dem ersten.
- Bibelstellen über mehrere Kapitel wie Jesaja 63,15–64,3 oder Jesaja 52,13–15; 53,1–12 liefern jetzt den ganzen Abschnitt; bisher kam ein falscher Text.
- Fasst eine Übersetzung Verse zusammen oder lässt sie einen aus, steht der Text nicht mehr doppelt da.
- Von der Übersetzung ergänzte Wörter in Klammern bleiben im Text, vorher fehlten sie im Satz.
- Die Bibelsuche findet wieder Texte der Bibel in gerechter Sprache, auch ganze lange Kapitel.
- Bei Büchern mit nur einem Kapitel meint „Philemon 1-3“ jetzt die Verse 1 bis 3.
- Die Startseite zeigt die Tageslosung wieder; sie fragte beim falschen Pfad nach.
- Änderungen an Kirchenjahres-Terminen in der Verwaltung ließen sich nicht speichern; der Server brach jede Anfrage mit einem Fehler ab.
- Die tägliche Losung wurde nicht mehr angezeigt: die Anwendung meldete sich mit
  einem veralteten Zugangsschlüssel an und wurde abgewiesen.

### Sicherheit
- Die Anmeldung in der Verwaltung sperrt nach zehn Versuchen in 15 Minuten je Adresse, damit sich Passwörter nicht durchprobieren lassen.
- Ein alter Abruf der Losungen lieferte ohne API-Schlüssel jedes Datum aus und zeigte bei falschen Eingaben interne Datenbankmeldungen. Er ist entfernt; die öffentliche Tageslosung bleibt unverändert.
- Die liturgischen Termine des Kirchenjahres gibt die API nur noch mit API-Schlüssel oder angemeldeter Verwaltung heraus.
- Die Anmeldung in der Verwaltung gilt jetzt über ein Sitzungs-Cookie, das Skripte auf der Seite nicht lesen können. Der API-Schlüssel liegt nicht mehr im Browser, ein früher dort gespeicherter wird gelöscht.
- Fehlermeldungen des Servers erscheinen nicht mehr in den Antworten der API.
- Fehlt die Konfiguration der Zugangsschlüssel, ist die API jetzt gesperrt. Bisher
  galten in diesem Fall feste Ersatzschlüssel, die im Quelltext standen.
- Die Anmeldung prüft jetzt der Server. Bisher standen Passwort und
  Zugangsschlüssel in der ausgelieferten Webseite und waren dort lesbar.
- Ein Werkzeug, mit dem das Stylesheet gebaut wird, auf eine Version ohne bekannte Sicherheitslücke angehoben. Das ausgelieferte Stylesheet ist unverändert.

### Entfernt
- Der Endpunkt für den kommenden Sonntag im Kirchenjahr (`sunday.php`) entfällt; er wurde nicht mehr abgerufen.

### Geändert
- Neue Lizenz: GNU AGPL v3.0 statt MIT: Wer die Software verändert und anderen bereitstellt, auch als Webdienst, legt seine Änderungen offen. Eine kommerzielle Lizenz gibt es auf Anfrage.
- Alle Zugriffe laufen jetzt über ketiv.de. Die frühere Spiegel-Adresse
  `losung.konfi-quest.de` ist abgeschaltet.
- Auf Touch-Geräten bleiben Schaltflächen und Karten nach dem Antippen nicht mehr hervorgehoben.

### Sonstiges
- README, Vorlagen und Hinweise gibt es nur noch auf Deutsch.
- Laufzeitumgebung für Bau und Tests der Oberfläche auf die aktuelle Langzeit-Version gehoben.
- Laufzeit und Oberfläche auf aktuelle Fassungen gehoben; nicht mehr genutzte Bibliotheken entfernt.

## [2.4.0] - 2026-08-14

### Geändert
- Die Datenbank läuft auf der aktuellen Hauptversion. Der bisherige Stand war
  zwei Jahre alt; die neue Version wird bis 2030 gepflegt. Alle Inhalte wurden
  übernommen, für Nutzer:innen ändert sich nichts.
- Auch der Zwischenspeicher läuft auf der aktuellen Hauptversion.

## [2.3.0] - 2026-08-14

### Geändert
- Die Anwendung wird mit einem modernen, aktiv gepflegten Werkzeug gebaut. Das
  bisherige wurde 2023 eingestellt und war die Ursache für die meisten zuletzt
  gemeldeten Sicherheitslücken. Der Startvorgang beim Entwickeln ist spürbar
  schneller, das Ergebnis für Nutzer:innen unverändert.
- Beim Bauen wird der TypeScript-Code jetzt vollständig geprüft; Tippfehler in
  Typen brechen den Build, statt erst im Betrieb aufzufallen.

### Hinzugefügt
- Automatische Tests für das Erkennen von Bibelstellen und den Anmeldebildschirm.
  Sie laufen bei jeder Änderung mit, bevor eine neue Version gebaut wird.

### Sonstiges
- Keine bekannten Sicherheitslücken mehr in den Bibliotheken des Frontends.

## [2.2.2] - 2026-08-14

### Sonstiges
- Die Bauumgebung läuft auf einer aktuellen, noch gepflegten Node-Version. Die
  bisherige erhält seit April 2025 keine Sicherheitsupdates mehr.
- Bekannte Sicherheitslücken in den Bibliotheken des Frontends geschlossen:
  von 21 gemeldeten Punkten sind 18 behoben. Die Navigation der Anwendung wurde
  dafür auf eine neue Hauptversion gehoben; Bedienung und Seiten bleiben
  unverändert.
- Die drei verbliebenen Meldungen betreffen ein Werkzeug, das nur beim Erstellen
  von SASS-Dateien anspringt. Das Projekt verwendet kein SASS, der betroffene
  Teil läuft nie mit. Eine Behebung wäre nur durch einen Rückschritt auf eine
  drei Jahre alte Bauumgebung möglich und würde mehr Risiko schaffen als
  beseitigen.

## [2.2.1] - 2026-08-14

### Behoben
- Die täglichen Übersetzungen werden wieder geladen. Sie waren ausgefallen, weil
  die Tagesstelle vorab von losungen.de geholt wurde und diese Seite kein
  gültiges Zertifikat mehr ausliefert. Die Bibelstellen kommen jetzt aus der
  eigenen Datenbank, in der sie ohnehin schon standen.

### Hinzugefügt
- Die Losungen eines Jahres lassen sich als offizielle Jahresdatei einlesen,
  wahlweise per Download oder aus einer heruntergeladenen Datei. Damit ist der
  Bestand zum Jahreswechsel in einem Schritt aktuell.

### Geändert
- Fehlt die Losung eines Tages in der Datenbank, bricht der Tagesabruf mit einem
  klaren Hinweis auf den Jahresimport ab, statt einzeln fehlzuschlagen.

### Sonstiges
- Der Jahresimport läuft auch dort, wo das Entpacken von Archiven nicht direkt
  zur Verfügung steht.
- Letzte Reste des alten Projektnamens in den Frontend-Metadaten entfernt.

## [2.2.0] - 2026-08-01

### Geändert
- Das Projekt heißt jetzt durchgängig **Ketiv** („was geschrieben steht") statt
  „BibleScraper Pro": Titel, Header, Login, PWA-Metadaten, GitHub-Repository
  (`Revisor01/ketiv`), Container-Images (`ghcr.io/revisor01/ketiv-api`,
  `ketiv-frontend`), Container- und Netzwerknamen sowie der Portainer-Stack.
- Logo zeigt **כ** (Kaf), den Anfangsbuchstaben von כְּתִיב, statt eines Buchstabens
  aus dem alten Namen — auf der Login-Seite und im Header.
- Live unter **ketiv.de** (Let's Encrypt, DNS mit SPF/DKIM/DMARC/CAA).
  `losung.konfi-quest.de` läuft als Spiegel weiter, bis Konfi-Quest umgestellt ist.
- `docker-compose.portainer.yml` entspricht wieder dem tatsächlichen
  Produktionsstand (Bind-Mounts statt benannter Volumes, Traefik-Labels).

### Behoben
- API-Aufrufe auf der Wurzel (`/?api_key=…`) landeten nach der Traefik-Umstellung
  beim Frontend und lieferten HTML statt JSON. Eigener Router mit
  `QueryRegexp(api_key, .+)` und höherer Priorität — `Query(api_key)` allein
  matcht nur leere Werte.

### Hinzugefügt
- Nutzungsbedingungen der Herrnhuter Brüdergemeine als
  `docs/NUTZUNGSBEDINGUNGEN-Losungen-2023.pdf` im Repository.
- README: Abschnitt „Rechtliches" mit den Auflagen für eine Veröffentlichung
  der Losungen und der Rechtslage zu den Bibelübersetzungen.

## [2.1.0] - 2026-07-31

### Sicherheit
- API-Key und Admin-Zugangsdaten aus dem Quellcode entfernt — sie kommen jetzt
  ausschließlich aus Umgebungsvariablen (`REACT_APP_API_KEY`,
  `REACT_APP_AUTH_USER`, `REACT_APP_AUTH_PASSWORD`) bzw. CI-Secrets.
- Hartkodierte Fallback-API-Keys in `api/auth.php` und `api/admin.php` entfernt.
  Ohne gesetztes `API_KEY_1` wird jeder Zugriff jetzt abgelehnt, statt auf einen
  im Repo stehenden Schlüssel zurückzufallen.
- Git-Historie auf einen einzigen Anfangs-Commit zusammengefasst, um zuvor eingecheckte
  Zugangsdaten aus dem öffentlichen Repository zu entfernen.
- Automatische Warnungen und Updates bei Sicherheitslücken in Abhängigkeiten sowie die Code-Analyse von GitHub aktiviert.
- Quelltext-Zuordnungsdateien (Source Maps) werden nicht mehr ausgeliefert (`GENERATE_SOURCEMAP=false`) und sind
  über `.gitignore` ausgeschlossen.

### Geändert
- Die Landingpage der API (`public/`) wird nicht mehr als Build-Artefakt eingecheckt,
  sondern im CI-Workflow aus `frontend/` gebaut. Sie bleibt damit automatisch aktuell —
  zuvor lag dort ein manuell kopierter Stand von August 2025.
- `frontend/Dockerfile` nimmt die Build-Konfiguration über `ARG`/`ENV` entgegen,
  damit die Werte im CI-Build ankommen.

### Entfernt
- Verwaiste Dateien im Projektwurzelverzeichnis entfernt: `bigs slugs.txt`,
  `scrape_exegesis.py`, `Losungen Free 2026.csv/.txt` (bereits nach
  `sql/losungen_2026.sql` überführt), `NUTZUNGSBEDINGUNGEN November 2023.pdf`.

### Behoben
- Verklebten `.gitignore`-Eintrag korrigiert (`pnpm-lock.yaml.playwright-mcp/`),
  wodurch Playwright-Artefakte nicht ignoriert wurden.

## [2.0.0] - 2026-07-30

### Hinzugefügt
- Kopierfunktion mit hochgestellten Versnummern (Unicode für Text/Markdown,
  `<sup>` für HTML).

### Geändert
- Reduktion auf die Kernfunktionen: CMS und Newsletter-System entfernt.
  Es bleiben Losung, Bibelsuche und Kirchenjahr.
- UI-Überarbeitung: Kirchenjahr-Navigation per Dropdown, Verbesserungen im
  Übersetzungsvergleich, diverse Korrekturen im Admin-Bereich.

### Behoben
- Übersetzungs-Dropdown wurde von benachbarten Karten verdeckt (Stacking Context).
- Darstellung von Einzelversen.
- Pfad zum Cron-Status im Container.
- Anzeige von Terabyte in `formatBytes`.

## [1.1.0] - 2026-01

### Hinzugefügt
- Losungen-Daten für 2026.
- CI/CD-Workflows: automatische Docker-Builds nach GHCR mit Portainer-Webhook.
- `sunday.php` mit dynamischer Perikopenreihen-Berechnung als Endpunkt für n8n.
- Newsletter-System mit Double-Opt-In (in 2.0.0 wieder entfernt).

### Behoben
- Parsing komplexer Bibelstellen in `sunday.php` (z. B. `Jer 14,1(2)3-4(5-6)7-9`).
- Diverse Null-Checks im Admin-Panel (Datenbankstatus, Speicherplatz).
- Routing für `church_events.php` und weitere Endpunkte in der `.htaccess`.

## [1.0.0] - 2025-08

### Hinzugefügt
- Erste Fassung der Losungen-API mit Web-Interface.
- Bibelsuche über ERF Bibleserver mit über 20 Übersetzungen.
- Admin-Panel mit Cache-Verwaltung und manuellem Abruf.
- Kirchenjahr-Daten und Kalender-Export (ICS).
- Redis-Caching und PostgreSQL-Persistenz.
- Unterstützung komplexer Versbereiche inklusive ausgeschlossener Verse
  (z. B. `Joh 8,8-12.14-17`).

Die Einträge vor 2.1.0 sind aus der ursprünglichen Git-Historie rekonstruiert.
Da diese beim Zusammenfassen entfernt wurde, gibt es für sie keine Tags.

[Unreleased]: https://github.com/Revisor01/ketiv/compare/v2.4.0...HEAD
[2.4.0]: https://github.com/Revisor01/ketiv/compare/v2.3.0...v2.4.0
[2.3.0]: https://github.com/Revisor01/ketiv/compare/v2.2.2...v2.3.0
[2.2.2]: https://github.com/Revisor01/ketiv/compare/v2.2.1...v2.2.2
[2.2.1]: https://github.com/Revisor01/ketiv/compare/v2.2.0...v2.2.1
[2.2.0]: https://github.com/Revisor01/ketiv/releases/tag/v2.2.0
[2.1.0]: https://github.com/Revisor01/ketiv/releases/tag/v2.1.0
