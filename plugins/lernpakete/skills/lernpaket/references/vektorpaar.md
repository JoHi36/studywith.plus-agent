# Vektoren direkt im Lernbild

Nutze `scripts/szene/vektorpaar.js` für zwei Beiträge mit gemeinsamem Ursprung, etwa Bindungsdipole oder zwei Kräfte. Das Ziel ist eine Vorhersage, die sich beim Verschieben überprüfen lässt. Verzichte auf eine eigene Werkzeugleiste. Biete die gleiche Eingabe mit dem Zahlenregler des Players an.

## Rechnen und zeichnen

`vektorpaar(links, rechts, grad)` verwendet nichtnegative Beträge derselben Einheit bis 10¹² und einen Innenwinkel von 0 bis 180 Grad. Die Winkelhalbierende zeigt nach oben. Das Ergebnis enthält beide Vektoren `a` und `b`, die Summe `x, y`, ihren `betrag` und die `richtung` in Grad von der Vertikalen nach rechts. Bei exakter Auslöschung ist die Richtung `null`. Negative Eingaben, uneinheitliche Größen und Richtungen in einem anderen Koordinatensystem vorab klären.

Übertrage jeden Punkt mit `[x0 + x * einheit, y0 - y * einheit]` auf die Zeichenfläche. Beide Achsen müssen denselben Maßstab haben. Gestrichelte Parallelen helfen, die Addition nachzuvollziehen. Lege bei 180 Grad übereinanderfallende Pfeile parallel versetzt an und kennzeichne ihre Projektion. Bei Summe null bleibt nur die Markierung des Ursprungs. Verwende bei Dipolen für alle Pfeile dieselbe Konvention. In der Chemie zeigt der gekreuzte Pfeil zum negativen Pol. Das physikalische Dipolmoment hat die entgegengesetzte Richtung. In einer schematischen Aufgabe sind die Einzelbeiträge ausdrücklich Modellwerte.

## Den Winkel mit dem Finger verändern

Bei der ersten Berührung den nächstgelegenen Griff auf Abstand prüfen, die Seite links mit −1 oder rechts mit +1 festhalten und Bewegungen kontinuierlich auswerten. Die Fläche außerhalb der Griffe und die Beschriftung bleiben inaktiv.

```js
const w=griffAmSchenkel(x-x0,y0-y,seite,60,180,11*px);
if(w!==null)waehle(w);
```

Der zweite Parameter wächst nach oben. Mindest- und Höchstwinkel grenzen den frei wählbaren Bereich ein. Die Mitte ist eine tote Zone, in der der vorige Wert bleibt. Beide Schenkel am Originalgriff und beide Endwerte auf 320 und 390 Pixeln testen. Pendelt die Anzeige um einen Grenzwert, zuerst Bezugspunkt, Maßstab, Rundung und Raster prüfen.

## Mit echten 3D-Daten vergleichen

`winkelABC(a,b,c)` nutzt drei endliche Koordinatentripel in gleicher Einheit, jeweils bis ±10¹². B ist der Scheitel. Schenkel kürzer als 10⁻¹² sind ungültig. Das Resultat ist der innere Winkel in Grad. Die Messung erfolgt in den ursprünglichen Raumkoordinaten, bevor die Kamera die Punkte auf den Bildschirm projiziert. Bei Kristallstrukturen erst Kette, Lagevarianten, zusammengehörige Atome und Bildausschnitt prüfen. Messwerte und idealisierte Winkel getrennt benennen.
