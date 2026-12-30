# studywith.plus für deinen Agenten

Erstelle aus Vorlesungen, PDFs, Karteikarten oder eigenen Notizen ein Lernpaket für [studywith.plus](https://studywith.plus). Der Agent ordnet die Lernziele, erstellt Übungen und prüft das Ergebnis auf der Lernfläche. Du entscheidest, was in dein Konto kommt und was öffentlich sichtbar sein darf.

## Claude Code

```text
/plugin marketplace add JoHi36/studywith.plus-agent
/plugin install lernpakete@studywith-plus
```

Der bestehende Installationsname bleibt erhalten. Bei der ersten Verbindung meldest du dich auf studywith.plus an und bestätigst die gewünschten Berechtigungen.

## ChatGPT, Codex und andere Agenten

Die [aktuelle Version](https://github.com/JoHi36/studywith.plus-agent/releases/latest) enthält ein portables Plugin für Programme mit Agent-Plugins-Unterstützung. Die ZIP-Datei enthält dieselbe Anleitung und dieselben Werkzeuge wie das Claude-Plugin. Die Verfügbarkeit in den Verzeichnissen der einzelnen Anbieter hängt von deren Prüfung ab.

Unterstützt dein Programm nur einen eigenen MCP-Connector, trage diese Adresse ein.

```text
https://studywith.plus/app/mcp
```

Wähle pro Programm einen der beiden Wege. Der reine MCP-Zugang stellt die Werkzeuge und die [aktuelle Serveranleitung](https://studywith.plus/app/lernpakete/anleitung.md) bereit. Der [Skill](plugins/lernpakete/skills/lernpaket/SKILL.md) ergänzt die Arbeitsweise und lokale Hilfsmittel. Ein Agent ohne lokale Dateifunktionen kann nur die Funktionen seines Programms und des Servers nutzen.

## Erste Schritte

- „Erstelle aus meinen Folien ein Lernpaket. Zeig mir die erste Vorlesung in der Vorschau.“
- „Welche Lernziele aus meinen Unterlagen fehlen im vorhandenen Paket? Ergänze diese und erhalte meinen Lernstand.“
- „Lass mich zuerst eine Vorhersage treffen und anschließend im Modell ausprobieren, ob sie stimmt.“

Das Fach bildet ein Paket, jede Vorlesung ein Kapitel und jedes Thema einen Abschnitt. Bestehende Aufgaben behalten bei gezielten Änderungen ihre Kennungen. Für ein öffentlich gelistetes Paket können Änderungen derselben Paket-ID unmittelbar sichtbar werden. Überprüfe vor einer Freigabe die Rechte an Texten und Medien.

## Verbindung und Datenschutz

Jede Person meldet sich mit dem eigenen Konto an. Du kannst Zugriffe in studywith.plus unter **Inhalte · Verbinden** prüfen und widerrufen. Stelle Lernpakete, Skripte mit eigenen Daten, Anmeldedaten und private Sicherungen niemals in ein öffentliches Repository.

[Datenschutz](https://studywith.plus/datenschutz/erklaerung) · [Nutzungsbedingungen](https://studywith.plus/nutzungsbedingungen)

## Hilfe

Bei Problemen mit der Verbindung oder beim Erstellen eines Pakets erreichst du das Team unter [hallo@studywith.plus](mailto:hallo@studywith.plus). Nenne die verwendete App und den Schritt, bei dem der Fehler auftritt. Sende keine Zugangsdaten oder privaten Lehrunterlagen.

## Entwicklung

Eine Quelle liegt unter `plugins/lernpakete`. Dort stehen die MCP-Adresse, die Versionsnummer, der Skill und seine Werkzeuge. Das öffentliche Repository enthält ausschließlich die Werkzeuge. Der Server stellt den aktuellen Paketvertrag bereit.

```sh
python3 -m unittest discover -s tests
python3 scripts/release.py
```

Der Build erzeugt die portable ZIP-Datei unter `dist/` aus den versionierten, explizit zugelassenen Quelldateien. Er benötigt Python 3.10 oder neuer und Git. Für die Validierung auf der tatsächlichen Lernfläche stehen die Servervorschau und `plugins/lernpakete/scripts/pruefseite.mjs` bereit. Einzelne optionale Hilfsmittel benötigen Node.js, Playwright oder wissenschaftliche Python-Pakete.

## Lizenz

[MIT](LICENSE)
