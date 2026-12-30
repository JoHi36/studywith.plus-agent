# Schwächung und CT-Fenster

Für Messaufgaben die nötigen Funktionen aus `scripts/szene/strahlung.js` lokal einbetten. Die Daten bleiben im Paket. Zur Laufzeit werden keine Quellen geladen. Verlagere Modellparameter und Messwerte in den bestehenden Spieler. Zeichne auf der transparenten Lernfläche. Wischen, Tippen, Tastatur und native Eingaben ändern denselben Wert. Die Lösung zeigt den Mechanismus auch nach einem Fehlversuch.

## Energie und Schichtdicke

Verwende aus einer bezeichneten Quelle eine lückenlose Liste von Paaren `[Energie in keV, μ/ρ in cm²/g]` und die zugehörige Dichte in g/cm³. Prüfe Energieeinheit und Spalte. NIST-Tabellen geben oft MeV an. Der Massen-Energieabsorptionskoeffizient μen/ρ beschreibt etwas anderes. Erfasse die Quellen der Tabelle und der Dichte getrennt. Nutze das in der Aufgabe genannte Referenzmaterial. Beispieldaten stehen im zugehörigen Test.

```js
const al = materialMu([[20, 3.441], [30, 1.128], [40, .5685], [50, .3681], [60, .2778]], 2.699)
const bei20 = durchlassMu(al(20), 2.5)
const bei60 = durchlassMu(al(60), 2.5)
```

[Aluminium nach NIST](https://physics.nist.gov/PhysRefData/XrayMassCoef/ElemTab/z13.html) und [Dichten](https://physics.nist.gov/PhysRefData/XrayMassCoef/tab1.html). Der Rückgabewert von `al(E)` ist μ in 1/cm. Zwischen den Tabellenwerten wird logarithmisch in beiden Größen interpoliert. Die Tabelle muss alle Kanten im genutzten Bereich enthalten. Hinterlege dort beide Zeilen in Energie-Reihenfolge. Für die exakt doppelte Energie wählt `muBei(E,'links')` den Grenzwert unterhalb und `muBei(E,'rechts')` den oberhalb der Kante. Fehlt eine Seite, kläre die Quelle oder beschränke den Bereich vor der Modellbildung. Extrapolation und stillschweigende Mittelung über die Kante sind unzulässig.

`durchlassMu(μ, DickeInMm)` liefert den Primäranteil `anteil`, den aus dem Primärstrahl entfernten Anteil `entfernt` und die Halbwertsdicke `halbwertMm`. Das Modell gilt für einen schmalen, monoenergetischen Strahl. Erkläre den Beitrag der Streuung. Bei einem Spektrum getrennt je Energie auswerten. Aus der Primärtransmission allein ergibt sich keine Patientendosis.

Zeige etwa zwei Energien derselben Filterschicht und lasse eine Grenze mit der dünnsten geeigneten Schicht erreichen. Prüfe den Nachbarwert im Raster und die gerundete Anzeige. Wenn die Anzeige zwei richtige Antworten nahelegt, ändere die Präzision oder das Ziel.

## Fensterung

`grauwertHU(CTZahl, Mitte, Breite)` liefert die Grenzen `unten` und `oben`, den linearen `anteil` von 0 bis 1, den gerundeten Grauwert `stufe` von 0 bis 255 sowie `gesaettigt` an und außerhalb der Grenzen. Dies ist eine kontinuierliche Lehrskala. Klinische DICOM-Abbildungen können abweichende Transformationen, Offsets oder eine invertierte Skala verwenden.

Beschrifte Schwarz, Mitte und Weiß direkt an der Grauskala mit den aktuellen CT-Zahlen. Prüfe, dass das Modell zwei verschiedene Messwerte innerhalb des Fensters unterscheidet. Das Verschieben verändert die Darstellung, die CT-Zahlen bleiben gleich. Für Aufgaben zu realen HU-Werten sind kalibrierte Daten nötig. Aus einem bereits gefensterten Bild lässt sich der HU-Wert im Allgemeinen nicht rekonstruieren. Nenne Simulationen als solche und trenne sie von frei nutzbaren, anonymisierten Originalaufnahmen.

## Prüfung
