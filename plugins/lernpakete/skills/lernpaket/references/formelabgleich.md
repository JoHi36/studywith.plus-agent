# Bindungen zwischen 2D und 3D abgleichen

Wenn ein Lernziel dieselbe Verbindung als Gerüst und als 3D-Modell zeigt, prüfe beide Darstellungen, bevor du Auswahl und Lösungen festlegst. Gilt auch für eine markierte Stelle, die von der Position eines unsichtbaren Wasserstoffatoms abhängt. Der Name und die Summenformel allein genügen dafür nicht.

Nutze die Daten vor dem Einbetten. Die 2D-Eingabe entspricht geruest.py, die 3D-Eingabe pubchem.py. Der Test läuft lokal. In der Mini-App werden nur die geprüften Strukturen benötigt.

```python
from formelabgleich import untersuchen, bestaetigen
angaben = dict(cid=cid, formel=formel, sha256=pruefsumme,
               orte=orte, bindungen=bindungen, hoehe=hoehe)
protokoll = untersuchen(sdf_bytes, **angaben)
```

- **gleich** bestätigt Elemente, Nachbarschaften, Bindungsordnungen und Wasserstoffzahl an jedem Atom der gefundenen Zuordnung. Mit bestaetigen statt untersuchen bricht der Test bei Abweichungen ab.
- **Bindungsordnung** bedeutet, dass Wasserstoffzahlen und Nachbarn zusammenpassen, aber mindestens eine Bindungsordnung abweicht. Prüfe, ob es sich wirklich um gleichwertige Kekulé-Formeln handelt. Eine aromatische Darstellung z. B. mit RDKit unabhängig vergleichen und im internen Protokoll festhalten. Keine Reaktion aus einer verschobenen Grenzstruktur ableiten.
- **H-Verteilung** meldet einen Unterschied zwischen eingezeichneten oder impliziten H der Fläche und expliziten H der Quelle. Insbesondere bei Tautomerie prüfen, welche Form die Aufgabe braucht. Die fachlich begründete Form gezielt beschaffen oder zeichnen. Bei abgeänderter Strichformel den Bindungsgraphen erneut unabhängig bestätigen, die Änderung offen nennen und keine korrigierten Bindungslängen oder Messwerte behaupten.
- Ungleiche Gerüste, Summen, unzulässige Eingaben und eine zu aufwendige Suche führen zum Abbruch. Bleibt die Abweichung ungeklärt, kein darauf aufbauendes Lernziel freigeben.

Die Zeilen in wasserstoff enthalten Bildindex, H im SDF und H im Bild. Die Zeilen in bindungen enthalten zwei Bildindizes, Ordnung im SDF und Ordnung im Bild. Indizes beginnen bei null. bildZuSdf ist eine mögliche Zuordnung zu den ursprünglichen SDF-Indizes einschließlich H. Das gekürzte Modell verwendet eigene laufende Indizes der Schweratome.

Bei bestimmten Nummern, Kontaktstellen oder symmetrischen Gruppen die fachliche Zuordnung separat prüfen und als Liste zuordnung vorgeben. Die erste passende Zuordnung allein legt keine konventionelle Atomnummer fest. Keine Prüfung von Chiralität, E/Z, Protonierung beim Ziel-pH, relativer Stabilität oder Konformation. Hierfür bleiben die jeweiligen Fach- und Stereoprüfungen erforderlich.
