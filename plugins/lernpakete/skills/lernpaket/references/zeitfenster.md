# Messsignale im Canvas

Die Funktionen in `scripts/szene/wellenanteile.js` dienen zum Zerlegen gleichmäßig abgetasteter Messreihen. Sie liefern Zahlen und enthalten keine eigene Oberfläche. Für eine Diagnose, einen klinischen Filter oder eine Aufnahme sind sie ungeeignet.

## Entscheidung als Lernziel

Wähle die Signalform passend zur Frage. Bei periodischen Werten kann man Grundfrequenz und Anteile untersuchen. Bei einem schmalen Puls lässt sich prüfen, wie viele Komponenten nötig sind, um seine Höhe oder Flanken wiederzugeben. Ein kleiner mittlerer Fehler genügt bei einer Frage nach einer Spitze oft nicht.

- Betrachte die Komponenten im Originalfenster und lass zuerst eine einzelne auffällige Frequenz zuordnen.
- Verändere mit der vorhandenen Eingabe die obere Frequenzgrenze. Zeige direkt am Objekt, welche Form sich daraus ergibt.
- Stelle bei der dritten Aufgabe einen neuen Grenzwert oder eine zweite Bedingung. Prüfe über alle erlaubten Eingaben, ob es genau eine passende Einstellung gibt. Der Fehler einer einzelnen Spitze muss bei höherer Grenze nicht monoton sinken.

## Rechenweg

Übernimm den unveränderten Quelltext in den Modellen aller drei Stufen. Berechne die Koeffizienten nur bei einem Signalwechsel und die Summen nur bei geänderter Grenze. Rohdaten, Einheiten, Quelle und Zeitfenster dokumentieren. Berechtigung und Lizenz prüfen. Patientenangaben, Zugangsdaten und identifizierbare Messungen gehören nicht ins Paket. Nutze selbst erzeugte Übungswerte oder zur Weitergabe zugelassene Messbeispiele. Kopiere keine Musik in die Übungsdaten.

```js
const f = wellenanteile([2, 1, 0, 1, 2, 1, 0, 1], 800, 4)
const ersten = f.summe(1)
const zweiten = f.summe(2)
```

Die acht Werte liegen 1,25 ms auseinander. Sie repräsentieren 10 ms eines periodisch fortgesetzten Signals. Den rechten Rand nicht zweimal aufnehmen. Index 0 ist der Mittelwert, hier 1. Der Abstand der Frequenzen beträgt 100 Hz. Die Spur mit den ersten beiden harmonischen Anteilen enthält die 200-Hz-Komponente und damit alle Werte. Die erste Teilsumme lässt sie weg.

- `wellenanteile(werte, hertz, grenze)` erwartet ein dichtes Feld von 4 bis 2048 endlichen Zahlen mit Betrag höchstens 10¹², die Abtastrate in Hz zwischen 10⁻⁶ und 10⁹ und den höchsten ganzzahligen Index zwischen 0 und dem kleineren Wert aus 128 und der halben Abtastzahl. Vorher Einheiten, Abtastabstand, Ausfälle, Übersteuerung und mögliche Frequenzverwechslungen prüfen. Fehlstellen keinesfalls still als null einsetzen.
- `n`, `dauer` in Sekunden, `abstand` in Hz und `anteile` sind von der Darstellung getrennt. Jeder Beitrag hat `k`, `hz`, die vorzeichenbehafteten Koeffizienten `a` für Kosinus und `b` für Sinus sowie `amplitude`. Bei der mittleren Lage und der halben Abtastfrequenz für gerade Abtastzahlen entfällt der Faktor zwei. Den Gleichanteil mit seinem Vorzeichen darstellen.
- `summe(bis)` schließt den Index ein und liefert `spur`, `minimum`, `maximum` und `rms`. Der letzte Wert ist die Wurzel aus der mittleren quadrierten Abweichung zur Eingabe, in der Einheit der Eingangswerte. Er ist kein Maß für die isolierte Höhe einer Spitze.
- Ein Fenster ohne ganze Zahl von Perioden kann auch bei einem reinen Sinus Energie auf benachbarte Frequenzen verteilen. Benenne diese Grenze in der Auflösung. Schließe aus dem niedrigsten sichtbaren Balken allein nicht auf eine physiologische Grundfrequenz.

## Kontrolle
