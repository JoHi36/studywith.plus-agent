# Messwerte aus der Abbildung

Bei echten Bildern erst Herkunft, Nutzungsrecht, Zuordnung und fachliche Eignung prüfen. Halte den SHA-256-Wert der freigegebenen Originaldatei getrennt fest. Verifiziere die genutzte Fassung. Keine persönlichen Daten. Das Skript arbeitet lokal und liest nur das benannte Bild.

Geeignet für den Vergleich räumlich definierter Bildwerte, etwa neben und hinter einem Schallhindernis. Ein RGB-Mittel ist weder Leuchtdichte noch Schallintensität. Bei einem farbcodierten Thermogramm erlaubt es keinen Rückschluss auf die Temperatur. Nutze dafür die kalibrierte Skala oder die Originalmessung. Aus einem Bildwert folgt keine Diagnose.

## Erzeugen

Lege die fachlich sinnvollen Mittelpunkte am unveränderten Bild fest. Der Ursprung liegt links oben, x wächst nach rechts und y nach unten. Die Zahlen sind ganzzahlige Quellpixel, keine CSS-Maße. Bestimme das Messfeld vor dem Vergleich. Das Beispiel prüft einen Streifen und zwei Paare in einem ausreichend großen Bild. Koordinaten und Radius gehören zur jeweiligen Messaufgabe.

```python
from bildproben import messen, abgleich

orte = [
    [[30, 20], [70, 20], [110, 20]],
    [[[30, 50], [70, 50]], [[30, 65], [70, 65]]]
]
vorgaben = dict(radius=3, kanal="Mittel", name="bildwerte")
beleg = messen(originalbytes, gepruefter_hash, orte, **vorgaben)
datenzeile = beleg["zeile"]
```

Datenzeile als eigene Zeile in alle drei Modellskripte einsetzen. Sie enthält eine Konstante mit der Form der Eingabe. Jeder Punkt hat jetzt drei Einträge mit x, y und dem gerundeten Wert. Das Modell nutzt dieselben Daten für Markierungen und Messwerte. Aufgaben, Lösungen und Kontrollwerte unabhängig herleiten. Den Zielwert vor der Abgabe nur zeigen, wenn das Ablesen selbst zum Lernziel gehört.

Der Radius 3 ergibt 7 × 7 Pixel. Das arithmetische Mittel umfasst alle ungewichteten Kanalwerte oder den vorab bestimmten Kanal Rot, Grün oder Blau. Intern bleiben Summe und Teiler im Prüfbericht erhalten. Bei einer knappen Entscheidung Differenz mit voller Genauigkeit, gerundete Anzeige und einen fachlich vertretbaren zweiten Radius prüfen. Keine Aufgabe mit scheinbar eindeutigem Ergebnis bei Gleichstand. Mehrfach benutzte Stellen zählen als mehrere Messungen. Getrennte Stichproben erfordern auch getrennte Messfelder.

## Nach dem Export

```python
bericht = abgleich(paket, aufgaben_id, "aufnahme", gepruefter_hash,
                   orte, **vorgaben)
assert bericht["proben"] == beleg["proben"]
```

Prüfe auch die aus dem Konto gelesene Fassung. Erwarte ein einzelnes eingebettetes, korrekt ausgerichtetes JPEG oder 8-Bit-PNG mit einem Graukanal oder RGB. Keine Palette und keine Transparenz. Höchstens 1 200 Pixel je Achse und 400 000 Byte, bis 256 Messungen und Radius 0 bis 20. Das Skript benötigt Pillow. Bei Abweichungen die Eingabe oder die zugelassene Fassung prüfen und alle betroffenen Werte erneut erzeugen.

Der Abgleich prüft die Aufnahme und die exakte Datenzeile in den drei Stufen. Er führt keinen Modellcode aus und erkennt keine fachlich falsch gewählten Punkte. Vergleiche daher im echten Spieler zusätzlich mindestens die Randlagen und den interessierenden Kontrast. Bei Bildausschnitten und Skalierung die Lage der Markierung auf dem Original kontrollieren. Für den sichtbaren Bildvergleich gibt es scripts/bildmuster.py, für skalierte Achsen scripts/messachse.py.
