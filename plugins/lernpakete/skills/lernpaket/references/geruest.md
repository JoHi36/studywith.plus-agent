# Skelettformeln auf der Lernfläche

Mit `scripts/geruest.py` entsteht eine transparente SVG-Abbildung für ein festes Aufgabenformat. Sie übernimmt die Farbrollen der Lernfläche. Setze sie ein, wenn der Lernende verzweigte Ketten verfolgen, Isomere unterscheiden oder eine Gruppe im Gerüst erkennen soll. Für räumliche Konfigurationen eignen sich die Drehmodelle.

```python
from geruest import zeichnen
orte = [['C',-1.3,0],['C',0,0.75],['O',1.3,0]]
grafik = zeichnen('alkohol-a','Eine geknickte Kette endet in einer OH-Gruppe.',
                   orte, [[0,1,1],[1,2,1]], hoehe=132)
```

- Der Rückgabewert ist der vollständige Eintrag für `assets`. Füge die Quellen der Struktur auf Aufgabenebene an. Bild und Alternativtext sollen dieselben Beobachtungen ermöglichen, ohne das Lösungswort zu verraten.
- Erfasst werden 2 bis 32 schwere Atome mit kartesischen x/y-Koordinaten. Positive y-Werte zeigen nach oben. Ein Bindungsindex beginnt bei null. Die dritte Zahl ist die Bindungsordnung 1, 2 oder 3. Zeichne einen Sechsring beispielsweise mit Radius 1,5. Die Ausgabe ist 340 Einheiten breit und 108 bis 266 hoch.
- Übergib ausschließlich geprüfte ebene Strukturformeln. Prüfe Summenformel, Positionen, Zahlen der Wasserstoffe und gegebenenfalls die Seite des jeweils höher priorisierten Rests an beiden Enden einer Doppelbindung. 3D-Koordinaten nicht durch Weglassen einer Achse in ein Aufgabenbild überführen.
- Die Bindungssummen gelten für neutrales C, O, N, zweiwertiges S und einwertige Halogene einschließlich I. Implizite Wasserstoffe ergänzen die reguläre Valenz. Aromaten brauchen eine gültige Kekulé-Form. An Ringdoppelbindungen erscheint der kürzere Strich innen. Für weitere Ladungsformen, Radikale, Heteroatome mit anderen Valenzen, Keilbindungen und kumulierte Doppelbindungen ein anderes geeignetes Modell wählen.
- Das Skript weist unter anderem unverbundene Moleküle, Bindungskreuzungen, unerlaubte Valenzen und zu enge Positionen zurück. Es hat keinen Datei- oder Netzzugriff auf Eingaben, übernimmt keine Markup-Fragmente und nutzt feste Elemente und Farbrollen. Bei dicht gepackten Strukturen eine kürzere, sachlich passende Teilstruktur oder ein 3D-Modell wählen. Prüfe abschließend bei 320 Pixeln in beiden Erscheinungsbildern auch Bindungsenden, Ringlinien und Beschriftungen.


### Ionen und Schwefel

- Formalladungen werden ausdrücklich pro Atom angegeben. `ladungen=[[1,1],[3,-1]]` markiert an Index 1 die positive und an Index 3 die negative Ladung. Unterstützt sind N⁺ mit vier Bindungseinheiten einschließlich der ergänzten H, O⁻ sowie S⁻ mit einer und S⁺ mit drei Einfachbindungen. Ohne Angaben gilt die neutrale Grundauswahl. Gegenionen und einzelne Salze getrennt angeben.
- Für Sulfoxide, Sulfone, Sulfin- oder Sulfonsäuren den Index jedes neutralen Schwefelzentrums mit `oxo=[1]` freigeben. Dieses benötigt ein oder zwei doppelt gebundene terminale O und genau zwei Einfachbindungen. Wähle eine konsistente Konvention für S=O und S⁺–O⁻. Eine Zeichnung ersetzt keine Erklärung der Bindungsverhältnisse.
- Prüfe unabhängig Summenformel, Position jedes H, Gesamtladung und die angegebene Protonierungsform. Bei Ionen oder Oxoschwefel vor der Darstellung einen unabhängig geprüften Bindungsgraphen verwenden. Der SDF-Vergleich aus formelabgleich.py gilt nur für die dort unterstützten neutralen Strukturen.

```python
nitro = zeichnen('nitro-a','C mit N und zwei O. Der Stickstoff trägt eine positive Formalladung.',
                 [['C',-1.5,0],['N',0,0],['O',0.75,1.3],['O',0.75,-1.3]],
                 [[0,1,1],[1,2,2],[1,3,1]],hoehe=182,ladungen=[[1,1],[3,-1]])
```

### Phosphatgruppen

Für Phosphatester und Phosphorsäureanhydride ist pro P die Lewis-Schreibweise mit drei P–O und einer formalen P=O erlaubt. Jedes der höchstens drei Phosphoratome wird separat geprüft. Es geht um die Konnektivität. Die Grenzstruktur legt keine experimentellen Bindungsordnungen oder eine ortsfeste negative Ladung fest. Protonierungsform explizit wählen und mit der Beschriftung abgleichen. Direkte P–N- oder P–C-Bindungen und Peroxide an P sind für diese Darstellung ausgeschlossen.

```python
from phosphat import phosphatorte
daten = dict(orte=[['C',-2.1651,0],['O',-.866,.75],['P',.433,0],
                   ['O',1.183,1.299],['O',-.317,-1.299],['O',1.7321,-.75]],
             bindungen=[[0,1,1],[1,2,1],[2,3,2],[2,4,1],[2,5,1]],
             hoehe=181,ladungen=[[4,-1],[5,-1]])
erkannt = phosphatorte(**daten)
assert erkannt['stellen'][0]['ester'] == [[1,0]]
```

Verwende `scripts/phosphat.py` vor dem Erstellen der Aufgaben, um die Zielatome aus demselben geprüften Graphen wie die Zeichnung abzuleiten. Unter `stellen` stehen je P die Indizes der O-Atome in `oh`, `anion`, `oxo` und die Paare [O, Nachbar] für `ester`, `acyl` und `bruecke`. Ein C=O hinter dem O ergibt das gemischte Anhydrid `acyl`. Die Teilmenge `cc_doppel` markiert Ester mit unmittelbar anschließender C=C-Bindung. Aromaten vorher abgrenzen. Unter `pop` erscheint eine P–O–P-Brücke genau einmal als [P, O, P]. Ein P kann gleichzeitig Ester- und Anhydridbindung tragen.

Unterscheide zwei Phosphatgruppen an einer Kette von einem Diphosphat mit P–O–P. Nutze als Transferaufgabe etwa den Vergleich beider Phosphatstellen im 1,3-Bisphosphoglycerat. Die Reaktionsenergie und die Geschwindigkeit folgen aus dem Muster allein nicht. Prüfe Zahlen mit unabhängigen Stoffdaten und kennzeichne Standardbedingungen.

## Fischer-Projektionen

`scripts/fischer.py` zeichnet eine Kette oder zwei direkt vergleichbare Ketten mit denselben Endgruppen ohne Hintergrund auf der Lernfläche. `zeichnen(kennung,alt,projektionen)` liefert ein natives SVG-Medium. Beispiel für zwei Milchsäuren mit OH links und rechts

```python
formen = [dict(oben='COOH', unten='CH₃', reihe=[['OH', seite]]) for seite in ('links','rechts')]
bild = zeichnen('milch-vergleich', 'Beide Ketten von COOH nach CH₃. Die erste hat OH links, die zweite rechts.', formen)
```

Jede Zeile enthält einen Gruppenbezeichner und die Position der Gruppe. Auf der Gegenseite steht immer H. Nur ein bis vier Kreuzungen und die in der Datei hinterlegten Gruppen sind zulässig. Keine frei eingesetzten Formeln. Das Bild enthält keine Antwortschaltflächen. Verwende die eingebauten Eingaben. Alt-Text nennt alle Positionen ohne Lösung. Prüfe jede Aufgabe auch bei 320 Pixeln. Bei vier Kreuzungen die Frage kurz halten.

Horizontal zeigt nach vorn, vertikal nach hinten. Eine Drehung um 180° in der Ebene erhält die Konfiguration. Eine Vierteldrehung ist als Umzeichnung unzulässig. Für Zucker die Carbonylseite nach oben, das vom Carbonyl am weitesten entfernte stereogene C für D/L prüfen. Bei mehreren Zentren alle Stellen vergleichen. Symmetrie und identische Kettenenden beachten. Die Zeichenroutine allein legt weder Chiralität noch Namen oder Drehsinn fest. Vorlagen anhand von Fachquellen prüfen und bei echten Vergleichspaaren zusätzlich `raumvergleich.py` nach `pubchem.md` einsetzen.

## Wenn eine Beschriftung zu eng steht

Für frei orientierbare Gerüste kann `scripts/geruestlayout.py` eine kompakte, gut lesbare Anordnung im vorgegebenen Höhenbereich suchen. Gib dem Bild auf schmalen Geräten nur so viel Platz, wie Frage, Antwort und Prüftaste übrig lassen. Prüfe danach im Player. Eine lange Formel kann gut zur Auflösung passen.

```python
from geruestlayout import ausrichten
variante = ausrichten('alkohol-b','Eine kurze Kette endet in einer OH-Gruppe.',
                      orte, [[0,1,1],[1,2,1]], hoehe=132, grenze=194)
grafik = variante['bild']
```

Die Parameter für Ladungen und Oxogruppen entsprechen `zeichnen`. Wenn die ursprüngliche Darstellung passt, bleibt sie unverändert. Sonst prüft das Werkzeug höchstens 370 Anordnungen. Es verwendet starre Drehungen bis 90° und Bildhöhen bis 266. Das Ergebnis enthält `orte`, `hoehe`, `grad` und `versuche` für den erneuten Aufruf des gleichen Renderers. Bindungen, Ladungen und Atomreihenfolge bleiben erhalten. Unzulässige Eingaben und unlesbare Ergebnisse lösen einen Fehler aus. Dann eine verständlichere Ansicht oder einen fachlich sinnvollen Ausschnitt wählen und die Änderung kennzeichnen.

Für Fischer-Projektionen, räumliche Konfigurationen und Aufgaben mit festem Richtungsbezug die jeweils passende Vorlage benutzen. Bei Vergleichen die gemeinsame Orientierung der Abbildungen bewahren. Die Abstandsprüfung ersetzt keine Prüfung von Identität oder Stereochemie.
