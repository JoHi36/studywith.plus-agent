# Bestehende Abbildungen und stabile Prüfstände

## Die Bildkennung schon im Entwurf festlegen

Bei ergänzten Kapiteln können Bilder bereits unter serverseitigen Kennungen im Band enthalten sein. Vor dem Test den vollständigen Ausgangsstand und den Entwurf mit Bildern laden. Beide Fassungen müssen zum autorisierten lokalen Projekt gehören. Die Hilfsfunktionen sind in `scripts/mediengleich.py` hinterlegt.

```python
from mediengleich import vorbereiten_vor_pruefung
entwurf, verweise = vorbereiten_vor_pruefung(bestand, entwurf)
```

Der Entwurf ist eine neue, eigenständige Kopie. Bewahre die gemeldeten Verweise privat beim Prüfbericht auf. Verwende diese Fassung für die Qualitätskontrolle, die Bedienversuche und den anschließenden Zusammenbau. Ein wiederverwendetes Foto behält seinen Speicherort im Paket. Das Gerät lädt die Abbildung weiterhin unter dem in der App verwendeten lokalen Aufrufnamen. Kontrolliere die tatsächliche Bildposition in allen Stufen. Trifft eine Datei auf eine abweichende Lizenzangabe, eine abweichende Beschriftung oder mehrere mögliche Bestandskennungen, zuerst die Quellen prüfen.

## Nach der Übertragung

Die übliche Rücklesung mit `anbau.ruecklauf(soll, ist)` bleibt streng. Fehlt bei der Rücklesung eines früheren Entwurfs ein exakt doppelt vorliegendes Bild, prüfe die Ursache einmalig mit `anbau.ruecklauf(soll, ist, mehrfach=True)`. Das Ergebnis `mehrfachVerwendet` dokumentiert die Zielkennung, die Prüfsumme und beide Verweiszahlen. Jede zusammengefasste Gruppe braucht einen eindeutigen erhaltenen Schlüssel sowie identische Bilddaten und Metadaten einschließlich Herkunft. Alle Aufgabentexte, Bewertungen, Stufen und einzelnen Verweise müssen nach der Auflösung übereinstimmen. Bei einer Abweichung die Auslieferung anhalten und den Kontostand klären. Bei korrekter Zuordnung getrennt angeben, wie viele Medienobjekte der Server führt und wie viele der Entwurf enthält.

## Während laufender Prüfungen weiterentwickeln

Nutze für längere Testreihen eine eigene Kopie der geprüften Werkzeuge in einem neuen Arbeitsordner. Der Zielordner liegt außerhalb der installierten Skill-Dateien. Der Aufruf kopiert nur die lokalen Skripte und Vorlagen des Skills, führt keine Lernpakete aus und prüft die Kopie auf Übereinstimmung. Bewahre das Protokoll und die vollständige Kopie bis zum Abschluss der Testreihe auf.

```sh
python3 -B scripts/pruefkopie.py arbeit/pruefung1 > arbeit/stand1.json
python3 -B arbeit/pruefung1/testlauf.py Band.plus player.html arbeit/lauf1 --parallel 2
```

Halte beim Weiterarbeiten diese Kopie unverändert. Bei einem Abbruch mit derselben Kopie, denselben Eingabedateien, dem bisherigen Ordner als `--fortsetzen arbeit/lauf1` und dem neuen Ziel `arbeit/lauf2` weiterprüfen. Die vollständigen Prüfregeln in `references/pruefung.md` gelten auch hier, einschließlich einer eigenen Rechnung bei Formelaufgaben. Geänderte Inhalte benötigen neue Prüfungen. Die Prüfsummen schützen vor Verwechslungen im eigenen Arbeitsbereich. Prüfkopien aus fremden Quellen dürfen nicht ausgeführt werden.

## Erst die Zielstelle finden, dann die Gruppe erkennen

Bei einer Gewebereihe, einem wiederkehrenden Gefäßmerkmal oder vergleichbaren Strukturen kann die Lösung zusätzlich benachbarte Beispiele markieren. Die optionale Angabe `reihe` in `scripts/lupe.py` besteht aus zwei bis zehn Ellipsen mit je vier ganzen Zahlen für Mittelpunkt und Radien in Originalpixeln. Beispiel für ein Bild mit ausreichendem Rand und der Zielstelle bei 230, 242.

```json
{"reihe": [[100,255,36,39],[230,249,42,37],[379,263,51,33]]}
```

Wähle die Stellen selbst am belegten Original. Sie müssen die Zielstelle einmal, keine falsche Prüfposition und keine Ziffer überdecken. Verwende beidseits der Abgabe denselben unveränderten Ausschnitt. Die grünen Umrisse erscheinen erst in der Lösung und verschwinden beim erneuten Erkunden. Die vergrößerte Detailansicht bleibt frei. Erkläre das gemeinsame Merkmal in der kurzen Lösungszeile. Zeige die Lösung nach einem absichtlich falschen und nach einem richtigen Versuch und prüfe auf beiden Handybreiten, ob jede Markierung das richtige Objekt umschließt.
