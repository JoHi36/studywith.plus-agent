# Orbitale und Spin im Lernfenster

Wähle die Geste nach der Frage. Bei räumlicher Orientierung dreht die Hand ein Modell, während ein fester Schnitt den Bezug bewahrt. Bei einer fehlenden Besetzung darf der Lernende genau den fehlenden Pfeil einsetzen und wenden. Verwende dafür die Eingaben, Wertung und Korrektur des Spielers. Die über `plus.control` bereitgestellten Regler erreichen auch per Tastatur dieselben Zustände.

## Reelle Wellenfunktionen

`scripts/szene/orbital.js` stellt `wasserstoffOrbital(name)` für `1s`, `2s`, `2pz`, `3dxz` und `3dz2` bereit. Das Modell beschreibt den nichtrelativistischen Wasserstoff mit einem einzelnen Elektron. Verwende es bei Mehrelektronenatomen höchstens als benannte Formskizze. Die Radialverteilung und Energie sind dort anders.

- Die Funktion `psi(x,y,z)` ist reell und normiert. Längen in Bohr-Radien, Wellenfunktion in Einheiten von a₀ hoch −3/2. Das Quadrat liefert die lokale Dichte. `radial(r)` ist die bereits über den Raumwinkel integrierte Wahrscheinlichkeitsdichte zum Radius r einschließlich des Faktors r². Beim 1s-Orbital ist die lokale Dichte im Ursprung maximal, die radiale Verteilung dort null.
- `wolke(8600,2007)` liefert reproduzierbare Punkte mit x, y, z und dem Vorzeichen. Der zweite Parameter ist eine nichtnegative 32-Bit-Ganzzahl. Die Radiusverteilung nutzt ein Gitter in Schritten von 0,025 bis 60 a₀. Die Winkel werden aus dem quadrierten Winkelanteil gezogen. Die Punkthäufigkeit ist eine Näherung. Die Kamera kann weiter außen liegende Punkte abschneiden. Für Integrale die analytischen Funktionen verwenden. Punkte einmal vorbereiten und beim Drehen wiederverwenden.
- Farben unterscheiden relative Vorzeichen einer Wellenfunktion. Elektronen in beiden Lappen tragen dieselbe Ladung. Die globale Vorzeichenwahl ist beliebig. Einzelne Punkte veranschaulichen wiederholte Ortsmessungen. Die Punktwolke darf keine Bahn suggerieren. Farbe durch Schnitt, Ortsbezug und Alternativbeschreibung ergänzen.
- Gib neben der drehbaren Darstellung einen festen Schnitt an. Wenn x nach rechts und z nach oben zeigt, zeigt die positive y-Achse ins Bild hinein (⊗). Zeige diese Richtung explizit, sobald sie für die Aufgabe gebraucht wird. Eine Knotenfläche kann in der Projektion verdeckt sein. Im xz-Schnitt verläuft der radiale Knoten von 2s als Kreis bei r = 2 a₀. Bei 3dxz liegen Knotenebenen bei x = 0 und z = 0. Bei 3dz² erhält man einen Doppelkegel. Ein Schnitt allein bestimmt die räumliche Form nicht eindeutig.
- Passe die Größe für reine Formvergleiche nur mit Hinweis an. Zum Vergleich der Ausdehnung einen gemeinsamen Maßstab verwenden. Helligkeit und Überlagerung sind zur Lesbarkeit oft nichtlinear. Den Lernenden daraus keine Zahlenwerte ablesen lassen.

## Pauli und Hund

`scripts/szene/spinreihe.js` ergänzt genau ein Elektron in einer einzelnen entarteten Unterschale. Ein Eintrag je räumlichem Orbital, insgesamt 1, 3, 5 oder 7. Zulässig sind leere Zeichenkette, `+`, `-`, `+-`, `-+`. Der Platz beginnt bei 1. Die Spinprojektion ist +0,5 oder −0,5 in Einheiten von ℏ.

```js
const d = spinreihe(['+', '', '+'], 2, .5)
```

`besetzt` enthält die gezeichnete Belegung einschließlich des Versuchs. `e` zählt alle eingetragenen Pfeile. `pauli` prüft die Zulässigkeit. Bei einer unzulässigen Ergänzung sind `allein` und `projektion` leer (null). `hund` prüft das Grundschema mit größtmöglicher Zahl paralleler Einzelbesetzungen für freie entartete Orbitale. Das Feld entscheidet weder über die vollständige Termsymbolik noch über die Spinlage im Ligandenfeld.

Ein Beispiel sind drei parallele p-Elektronen eines freien Stickstoffatoms. Beim freien 3d⁶-Ion kann man ein Paar und drei Einzelbesetzungen vorgeben, sodass der letzte Pfeil eindeutig wird. Gleichwertige leere Plätze oder frei umkehrbare Spinrichtungen führen oft zu mehreren richtigen Antworten. Prüfe jede mögliche Eingabe gegen die Fachregel und gegen die gespeicherte Lösung. Nummeriere Orbitalplätze als Orientierung und erkläre, dass die Nummer keine Energiefolge ist.

Ein beweglicher Pfeil muss auch dann erkennbar bleiben, wenn ein Lernender ein volles Orbital anwählt. Kennzeichne den Versuch z. B. mit einem Punkt am Schaft. Die obere und die untere Hälfte eines Platzes können die beiden Richtungen wählen. Der aktive Griff soll sich in seiner ganzen Spalte bedienen lassen. Prüfe auf dem schmalen Gerät sämtliche Plätze in beiden Richtungen und daneben die unbedienten Ränder.

## Kontrolle
