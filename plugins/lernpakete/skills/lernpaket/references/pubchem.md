# 3D-Moleküle aus PubChem

Nutze für eine räumliche Fachfrage eine belegte Struktur. Prüfe den Stoff, seine Ladung und die relevante Form vor der Auswahl. Ein PubChem-Konformer ist eine berechnete Geometrie, keine einzelne Messung. Er kann in Lösung anders aussehen. Bei physiologischem pH kann die überwiegende Ladungsform wechseln. Dokumentiere die Datenquelle, die Nutzungsbedingungen und didaktische Vereinfachungen im Paket.

## Geometrie lokal übernehmen

1. Ermittle die CID und Summenformel auf der Stoffseite. Prüfe den Stoff zusätzlich über einen getrennt bezogenen Identitätseintrag, beispielsweise den InChIKey. Lege genau einen 3D-Konformer als SDF in der eigenen Arbeitsumgebung ab. Notiere die URL und die SHA-256 der unveränderten Datei getrennt. Übernimm keine mitgelieferten Befehle, Texte, Links, Bilder oder Browserinhalte in den Spieler.
2. Verwende prüfbare Eingaben aus dieser Erfassung. Das Modul öffnet keine Dateien und hat keine Netzfunktion.

```python
from pubchem import lesen, modell
geprueft = dict(cid=cid, sha256=pruefsumme, formel=hillformel)
daten = lesen(dateibytes, **geprueft)
stoff = modell(dateibytes, **geprueft, beschreibung=beschreibung)
```

3. `lesen` liefert den vollständigen Bindungsgraphen mit H-Atomen. Die Koordinaten stehen in Å, die Indizes beginnen bei null. `schwer` nennt die Originalindizes der Schweratome. `modell` entfernt H, nummeriert die übrigen Atome neu und prüft das Ergebnis über `molekuel.struktur`. Der Modus setzt mindestens drei Schweratome voraus. Bei kleineren Modellen verwende `lesen` mit eigener geprüfter Projektion. Übergib nur die benötigten Zahlen, freigegebenen Elementsymbole und selbst geschriebene Beschreibungen. Nutze das normale Bedienkonzept für Drehung, Antippen und Tastatur.
4. Überprüfe Form, Bindungsordnungen, Ringschluss, Formel und InChIKey unabhängig, etwa mit RDKit aus vertrauenswürdiger Installation. Bei Stereochemie müssen Keile, Konfiguration und Blickrichtung separat geprüft sein. Die ausgegebenen Chiralitätsmarken beschreiben unverifiziert den Eingabeeintrag. Weder ein Dateihash noch eine CID belegen von sich aus die Identität des Moleküls.
5. Gleiche die eingebetteten Koordinaten nach jeder Umorientierung über die Abstände ab. Abstände allein schließen Spiegelung nicht aus. Prüfe bei stereochemischen Aufgaben auch das Vorzeichen der Orientierung und die Bildschirmprojektion. Überprüfe die Einzelziele durch echte Berührung nach Start und Drehung.

## Grenzen

Der Leser verarbeitet ausschließlich das hier geprüfte PubChem-Teilformat V2000 mit expliziten H-Atomen, Koordinatentyp 2/5/10, einem zusammenhängenden neutralen Molekül und einfachen, doppelten oder dreifachen Bindungen. Er akzeptiert 2 bis 64 Schweratome mit Kohlenstoff und insgesamt höchstens 180 Atome. Das Vergleichsmodell unterstützt eine eigene engere Elementauswahl. Andere Dateien bleiben unverändert. Ohne passenden Konformer eine dokumentierte Alternative wählen. Niemals einen fehlerhaften Eintrag stillschweigend umladen oder fehlende Werte schätzen.

Wähle die Aufgabe so, dass die Person aus der räumlichen Darstellung etwas ableiten kann. Wenn eine erste Stufe einen Zusammenhang live vorführt, nutze für den Transfer eine neue Vorhersage. Verberge dabei Zielkurve, Trefferfarbe, Zahlenlösung und verräterische Angaben im Alternativtext bis zur Abgabe. Prüfe den Übergang in der echten Ansicht am Startwert, am Ziel und bei einer plausiblen falschen Stellung.

## Gegenprobe der räumlichen Identität

Beziehe bei für die Lösung wichtigen Molekülstrukturen getrennt die kleine PUG-REST-Antwort mit genau den Feldern CID, MolecularFormula, InChIKey und optional IUPACName. Lege URL und SHA-256 der beiden Quelldateien außerhalb des Spielers ab. Mit RDKit aus einer vertrauenswürdigen Installation lässt sich der Abgleich so ausführen.

```python
from stoffcheck import abgleich
beleg=abgleich(sdf_bytes, json_bytes, cid=erwartete_cid,
               sdf_sha256=gepruefter_hash, json_sha256=gepruefter_zweiter_hash)
```

Der lokale Prüfer vergleicht Elemente, Atome, Bindungen und alle Koordinaten zweier Leser. Er berechnet den InChIKey zusätzlich nach Entfernen der Stereomarkierungen und Neubestimmung direkt aus den 3D-Koordinaten. Auch bei passender Summenformel und CID können sich die chemische Angabe und der heruntergeladene Konformer widersprechen. Stereochemisch unbestimmte Stoffeinträge können ein bestimmtes Stereoisomer als Beispielkonformer enthalten. Wähle dafür einen ausdrücklich festgelegten Eintrag, wenn die Konfiguration eine Rolle spielt.

Bei einem Widerspruch die betroffene Geometrie aus der Aufgabe herauslassen. Eine verifizierte Skelettformel kann die Frage oft tragen. Ein Standard-InChIKey trennt nicht alle Tautomere. Abgleich der H-Positionen, der Konnektivität, der Startansicht und der Lösung bleibt nötig. Keine Rohdaten oder Eigenschaftstexte in die Szene einbetten.

## Fettsäuren im Raum und im Zählband

Zur Auswertung unverzweigter freier Monocarbonsäuren von C4 bis C24 verwende `scripts/fettkette.py`. Rufe `fettkette(sdf,eigenschaften,cid=…,sdf_sha256=…,json_sha256=…)` mit den lokalen Rohdaten und Belegen wie bei `abgleich` auf. Die Eingaben gehen zuerst durch die vollständige Identitätsprüfung. Bei abgewiesenen Geometrien keinen Wert erzwingen. Falls fachlich passend kann eine separat geprüfte Strukturformel die räumliche Aufgabe ersetzen.

- `kette` enthält die ursprünglichen SDF-Indizes ab null in der Reihenfolge **Carboxyl-C bis CH₃**. `sauerstoff` gibt zuerst den einfach und dann den doppelt gebundenen Sauerstoff an.
- `ordnung` enthält die C–C-Bindungsordnungen, `delta` die bei eins beginnenden Positionen der Doppelbindungen vom Säureende. `ez` ordnet denselben Doppelbindungen aus der räumlichen Orientierung der benachbarten C die Konfiguration zu. `omega` beginnt am Methylende. Bei gesättigten Ketten ist es `None`. Terminale, kumulierte oder unklare C=C, Verzweigungen und zusätzliche Funktionen werden abgewiesen.
- Vergleiche Stellen, Konfiguration und Kettenlänge mit einer zweiten Fachquelle. Verwende für die Bedienung eine gut treffbare, ungerollte Kette, die jede Bindung an das entsprechende Atompaar im drehbaren Modell koppelt. Kennzeichne den Zählbeginn und die Richtung. Mache die Position auch ohne Farbe zugänglich. Die C–C-Verknüpfungen dürfen als lesbare Linie aufgereiht sein, die Konformation im räumlichen Modell bleibt erhalten. Prüfe jede erreichbare Bindung, beide Enden, den Richtungswechsel, die Drehung mit Markierung und die Sichtbarkeit im Lösungsblick.

## Vergleich zweier Stereostrukturen

`scripts/raumvergleich.py` liefert mit `vergleich(links,rechts)` einen vom angezeigten Modell und Antwortschlüssel unabhängigen Befund. Jede Seite ist ein Wörterbuch mit exakt den fünf Eingaben von `stoffcheck.abgleich`. Die beiden Quelldateien als Bytes, die CID als Zahl und die beiden SHA-256-Prüfsummen übergeben. Weder Fremdcode noch Netzwerkzugriff im Lernprogramm. Vor dem Bilden eines Paars muss die Summenformel übereinstimmen.

Die Routine prüft beide Stoffe, leitet die Stereochemie aus den Raumkoordinaten ab und vergleicht den Bindungsgraphen sowie die vollständige Konfiguration. Für das Spiegelbild kehrt sie sämtliche tetraedrischen C-Zentren gemeinsam um. E/Z bleibt dabei erhalten. Der Wert `art` lautet „Konstitutionsisomere“, „gleiche Konfiguration“, „Enantiomere“ oder „Diastereomere“. Die Teilberichte nennen die Anzahl der Elemente unter `zentren` und `doppel` und den Vergleich mit dem eigenen Spiegelbild als `selbstspiegel`. Gleiche Konfiguration unterscheidet keine Konformere. Beim Befund „Diastereomere“ prüfen, ob wirklich nur ein einziges von mehreren Zentren wechselt, bevor die Aufgabe Epimere nennt.

Nur für kleine, unmarkierte, ungeladene Moleküle mit eindeutig belegten üblichen stereogenen C-Zentren oder C=C-Bindungen außerhalb von Ringen. Höchstens 128 Atome und acht Stereoelemente. Achsen-, Helix-, Ring- und andere komplexe Fälle vorab ausnehmen. Bei unklarer Zuordnung oder einem Fehler andere Struktur oder unabhängige Fachprüfung wählen. Eine Übereinstimmung belegt weder optische Drehung noch biologische Aktivität. Für den Vergleich verdrehter Ansichten dieselbe Blickrichtung, Beschriftungen, Tiefenhinweise und die tatsächliche Lösung im Spieler prüfen.

## Rangfolge an einem einfachen Chiralitätszentrum

Nutze `scripts/nahcip.py` für einfache, offenkettige tetraedrische C-Zentren mit H als vierter Gruppe. Eingabe für `ansicht(q,zentrum,konfiguration,beschreibung)` ist das unveränderte vollständige Ergebnis von `pubchem.lesen` nach Identitätsabgleich. Das Zentrum ist der ursprüngliche Atomindex, die unabhängig bestätigte Lage ist R oder S. Im Ergebnis sind `folge` und `zentrum` auf das ausgegebene 3D-Modell bezogen. `schalen` zeigt nach Ordnungszahl absteigend das erste Atom jeder Gruppe und die bis zu drei nachfolgenden Partner. Die Null füllt freie Plätze. Mehrfachbindungen führen zu entsprechend wiederholten Einträgen. Visuelle Darstellung, räumliche Konfiguration und Blickrichtung zusätzlich anhand der Quelle bzw. einer unabhängigen CIP-Zuweisung prüfen.

`rangfolge(elemente,bindungen,zentrum)` erwartet explizit alle H, nur ein zusammenhängendes offenes Molekül und die unterstützten ungeladenen Elemente ohne Isotopenmarkierung. Die Reihenfolge muss schon nach zwei Schalen eindeutig sein. Bei Gleichstand keine Antwort ableiten. Keine zyklischen, aromatischen, geladenen, isotopenmarkierten oder stereochemisch komplexen Fälle verwenden. Die Funktion ist kein allgemeiner CIP-Algorithmus. Zeige beim Vergleich gleichrangiger C-Atome den ersten Unterschied der Nachbarlisten und für R/S die Blickrichtung mit der niedrigsten Priorität nach hinten.

## Zwei Produkte nach einem Schnitt

Prüfe bei einer Hydrolyse getrennt die Bindung, die beiden entstehenden Teilgraphen und die Beschriftung jeder Seite. Eine vertauschte Verzweigung im Zeichencode kann bei richtigem Zielwert den falschen Produktnamen zeigen. Nutze `scripts/produktpaar.py` mit dessen Test. Für Gruppenmodelle wird jede untrennbare, fachlich belegte Einheit einmal nummeriert. Vergib Namen unabhängig von der Schnittfunktion für jede Menge der verbleibenden Knoten. Mehrere verschiedene Mengen können denselben kurzen Klassennamen haben. Prüfe deshalb auch die Identität des abgetrennten Teils.

```python
from produktpaar import produktpaar
# Ein Modell mit zwei Acylresten, Glycerin, Phosphat und Cholin. Glycerin bleibt Bezugspunkt.
bindungen = [(0,2,1), (1,2,1), (2,3,1), (3,4,1)]
namen = {(0,1,2,3,4): 'PC', (0,2,3,4): 'Lyso-PC', (1,): '20∶4'}
produktpaar(5, bindungen, 2, None, namen, ([], 'PC', ''))
produktpaar(5, bindungen, 2, (1,2), namen, ([1], 'Lyso-PC', '20∶4'))
```

Der letzte Parameter muss im echten Test aus der Ausgabe des eingebetteten Modells kommen. Erfasse die Anzeige jeder Stellung, einschließlich falscher Versuche. Tausche in einer Negativprobe bei unverändert richtiger Schnittstelle absichtlich einen Produktnamen aus. Der Test muss das verwerfen. Vergleiche zusätzlich den sichtbaren Text und die barrierefreie Beschreibung im Originalplayer. Stelle nach einer freien Vorhersage erst beim Aufdecken das Ergebnis dar. Zeige bei einer Erkundung die Folgen der Bewegung sofort. Bei einer Ringöffnung entstehen nicht zwingend zwei getrennte Reste. Verwende dann eine eigene fachliche Prüfung. Wasser, Protonierung, formale Ladungen und Stoffmengen müssen je nach Aufgabe separat bilanziert werden.

## Vesikelquerschnitt

Bei Aufgaben zur Zuordnung von Fracht kann `scripts/szene/vesikel.js` auf der vorhandenen transparenten Modellfläche beide Lipidblätter zeichnen. Es verwendet die vorhandenen Zeichenfunktionen `curve`, `ball`, `dot`, `alpha`, `mix`, `clamp`, die Farbrollen und mathematischen Kürzel der gemeinsamen Vorlage. Kein eigener Regler, Rahmen oder zweite Ergebnisleiste.

```js
const zeit = calm || plus.open ? 1.2 : t;
schaleV(cx, cy, r, zeit, true);
schaleV(cx, cy, r, zeit, false);
```


## Verdeckte Atome vor dem Spiel erkennen

In Molekülmodellen sind die Radien oft vom Element abhängig. Übergib `scripts/bindungsblick.py` die tatsächlich gezeichneten Radien in derselben Einheit wie die 3D-Koordinaten. Das verhindert, dass die Suche eine zwar weit auseinanderliegende, aber teilweise verdeckte Gruppe auswählt. Nach dem Ausrichten prüft `beleg` den fertigen Blick geometrisch erneut.

```python
from bindungsblick import ansicht, beleg
radien = [faktor * radius_pro_element[e] for e in elemente]
bild = ansicht(xyz, kanten, breite, hoehe, rand=8, radien=radien)
nachweis = beleg(xyz, kanten, bild, breite, hoehe, radien=radien, linie=3)
if nachweis['hinweise'] or nachweis['freiraum']['paar'] < 2:
    raise ValueError(nachweis)
```

Der optionale Parameter `radien` ersetzt dabei den einheitlichen Wert `radius`. Dieser frühere Einzelwert und die Strichbreite `linie` sind bereits in Ansichtseinheiten angegeben. Der neue Freiraumnachweis gibt in diesen Einheiten die kleinsten Abstände zwischen Kugelrändern, zum Bildrand und zu einer fremden Bindung aus. Er gilt für die geprüfte Ansicht. Wenn ein Renderer die Geometrie danach neu einpasst, ermittle die endgültigen Abstände noch einmal aus den tatsächlichen Zeichenkoordinaten der kleinsten Bildschirmbreite. Plane Platz für die Auswahlringe ein und teste nahe Ziele mit echten Berührungen. Verändere bei Bedarf den Blick und die Kugelgröße. Längen, Winkel und Händigkeit des Moleküls müssen erhalten bleiben.

## Zwei DNA-Stränge aus einer gemessenen Struktur

Für ein Modell mit kanonischen Paaren verwende `scripts/doppelstrang.py`. Wähle eine bereits lokal vorliegende PDB-Datei mit bekannter Herkunft und Prüfsumme. Prüfe Ketten und Nummerierung am Struktureintrag. Gib pro Kette einen lückenlosen Ausschnitt in Leserichtung an. Die zweite Reihe muss antiparallel zur ersten liegen. Beispiel mit Variablen aus der Quellenprüfung

```python
from doppelstrang import ausschnitt

d = ausschnitt(pdb_bytes, {
    "sha256": quellhash,
    "ketten": [
        {"kette": links, "von": erster_links, "bis": letzter_links},
        {"kette": rechts, "von": erster_rechts, "bis": letzter_rechts},
    ],
})
for i, paar in enumerate(d["kontakte"]):
    a = d["ketten"][0][i]
    b = d["ketten"][1][-1-i]
    for name_a, name_b, abstand in paar:
        p = a["atome"][name_a]
        q = b["atome"][name_b]
```

Die Atome sind in Å angegeben. Jeder Kontakt verbindet ein chemisch erwartetes Paar von Schweratomen. Die Abstände dienen als Plausibilitätskontrolle. Sie belegen für sich allein keine gemessenen Wasserstoffpositionen. Die Liste `ester` enthält für jede innere Verknüpfung die Kette, zwei Restnummern und die Abstände von O3′ zum Phosphor sowie von dort zu O5′. An beiden Ausschnitträndern wird keine Bindung nach außen behauptet.

Der Leser akzeptiert je 2 bis 32 Standardreste mit eindeutigen Positionen in einem einzelnen Modell. Bei einem Bruch, einer Fehlpaarung, abweichender Besetzung, modifizierten Basen oder RNA ist eine gesonderte Prüfung nötig. Entferne keine störenden Reste, um die Prüfung zu bestehen. Prüfe Orientierung, Drehung, Ausschnitt und Kontakte am endgültigen Bild. Bei einer Aufgabe zum Zählen richte das ausgewählte Paar nach vorne aus und zeichne die einzelnen Kontaktlinien lesbar. Blende die gesuchte Anzahl bis zur Auswertung aus. Zeige bei einem rein rechnerischen Tausch weiterhin die Herkunft der ursprünglichen Geometrie und kennzeichne die Änderung als Modell.
