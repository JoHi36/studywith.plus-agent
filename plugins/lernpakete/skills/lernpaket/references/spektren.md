# Spektren direkt im Lernbild

Baue aus den Daten eine Entscheidung. Gut sind eine unbekannte Signalgruppe im Molekül, eine verstellbare Kopplung oder die Konzentration nach Leerwertkorrektur. Zeige Messung, Eingriff und Vorhersage im selben Koordinatensystem. Ein verstellbares Modell braucht eine stabile Vergleichsgröße. Der eigentliche Regler, die Abgabe und die Auflösung gehören in den Player. Ermögliche zusätzlich eine Bedienung an Linie, Atom oder Küvette.

## Protonenspektren

`scripts/szene/spektren.js` enthält `nmrGruppe(ppm, mhz, anzahl, nachbarn, jHz, breiteHz)`. Es handelt sich um ein einfaches Modell erster Ordnung. Die ganzzahlige Anzahl beobachteter äquivalenter Protonen bestimmt die Fläche. Die Zahl der untereinander äquivalenten, von der beobachteten Gruppe verschiedenen Kopplungspartner mit Spin ½ ist auf 0 bis 12 begrenzt. Sie koppeln mit demselben J. Nur beim Singulett ist J null. Keine starken Kopplungen, überlagerten Fremdsignale oder Austauschprozesse als Beleg für die einfache Regel einsetzen.

- `mitte` ist der Abstand zum Standard in Hz. `linien` enthält pro Komponente hz, ppm und flaeche. `beiHz(x)` summiert die Lorentzprofile bei x in Hz. Die angegebene Breite ist die volle Halbwertsbreite einer einzelnen Linie in Hz. Die Integration über Hz liefert die angegebene Protonenzahl. Das endliche Fenster schneidet Ausläufer ab.
- Die chemische Verschiebung in ppm nimmt im üblichen Spektrum nach links zu. Rechne auch beim Zeichnen jeden Linienabstand mit der angegebenen Arbeitsfrequenz um. Vergrößere enge Gruppen in einem bezeichneten Ausschnitt. Bei einer Kopplung J liegt die äußere Linie des Quartetts 1,5 J von der Mitte entfernt.
- Leite die Platzierung in der Struktur unabhängig von der Position im Spektrum her. Nenne Lösungsmittel, Quelle der Signalwerte und Annahmen für das berechnete Profil. Zeige keine Messgenauigkeit, die der Versuchsaufbau nicht hergibt.

## Photometrie

`photometrie(probe, blind, dunkel)` berechnet die Transmission t und die dekadische Extinktion nach Abzug des Dunkelsignals von beiden Rohwerten. Alle drei Werte sind lineare Detektorsignale in derselben Einheit. Ohne Dunkelwert gilt null. Es muss 0 ≤ dunkel < probe ≤ blind gelten. Bei einer realen Abweichung Leerwert, Messbereich und Streuung untersuchen. Nicht still auf null oder eins setzen.

`lambertBeer(epsilonLiterMolCm, cMolLiter, wegCm)` liefert extinktion und t für das ideale verdünnte System bei einer Wellenlänge. Alle Eingaben müssen endlich und nichtnegativ sein. Vorher Einheiten umrechnen. Die rechnerische Obergrenze von 300 ist keine Gerätegrenze. Wähle im Lernbild einen plausiblen Messbereich und gib ihn an.

Eine lineare Kalibrierung zwischen Extinktion und Konzentration setzt konstante Schichtdicke und Stoffform voraus. Veränderte Schichtdicke oder Verdünnung müssen im Zielwert vorkommen. Eine halbe Transmission ist keine halbe Extinktion. Unabhängige Kontrolle mit 10 % und 1 % Durchlass ergibt 1 und 2. Prüfe jede erreichbare Eingabe und gleiche gerundete Anzeigen über mehrere Stufen ab.

## Darstellung und Prüfung

Übernimm nur geprüfte numerische Daten bekannter Herkunft. Importiere weder fremden Darstellungscode noch entfernte Inhalte zur Laufzeit. Echte Messreihen und aus Literaturwerten berechnete Spektren unterscheidbar beschreiben. Ein normierter Kurvenhöchstwert sagt nichts über die Gesamtfläche. Bei Filtern gehören Durchlassbereich und Signalquelle zur Frage. Farben durch Lage, Linienform, Werte oder Beschriftung ergänzen.
