# Abnahme im Originalplayer

Lege eine unveränderte Prüfschablone von https://studywith.plus/app/pruefseite.html in einem privaten Arbeitsordner ab. Prüfe, dass sie das native Paketformat unterstützt und genau eine leere Paketeinbettung enthält. Verwende die zur Oberfläche passende aktuelle Version. Alle Befehle laufen lokal mit Python 3.10 oder höher. Das Skript player.py setzt Playwright und Chromium voraus. Es sendet keine Daten an Studywith.plus. Prüfe gelieferten Fremdcode vor Ausführung. Das Prüfen von lokalen Paketen berechtigt nicht zum Hochladen.

## Eigene Prüfwerkzeuge

Führe die kleinen Selbsttests nach Änderungen an den Vorlagen oder der Messlogik und vor ihrem ersten Einsatz in einem neuen Arbeitsbereich aus.


Die Selbsttests prüfen den Prüfer an gezielt richtigen und fehlerhaften Eingaben. Sie sind kein Spielnachweis für das Lernpaket.

## Bilder und Skripte vor dem Rendern

Das Modul bildmass.py in qualitaet.py prüft die Kopfdaten von PNG, JPEG und WebP und die Bytegrößen der eingebetteten Bilder. Der derzeitige Paketvertrag erlaubt für solche Pixelbilder bis 1.200 Pixel an der langen Seite, höchstens 400 kB je Bild und 64 MB Bilddaten im Paket. Für Titelbilder gilt der eigene Vertrag. Vergleiche die Grenzen bei jedem Auftragsbeginn mit der aktuellen Anleitung. Prüfe danach, dass sich jedes Bild dekodieren und im Player laden lässt, und schau dir auch SVGs in beiden Farbmodi an.

Für den JavaScript-Test wird eine vertrauenswürdige lokale Installation von ESLint und globals benötigt. Verwende vorhandene kompatible Pakete oder installiere die geprüften Versionen in einem separaten, privaten Werkzeugverzeichnis außerhalb des Eingabematerials. ESLint 10 benötigt Node.js 20.19 bis unter 21, 22.13 bis unter 23 oder ab 24.

    npm install --prefix "$PRUEFTOOLS" --ignore-scripts --no-audit --no-fund eslint@10.17.0 globals@17.15.1
    node scripts/skriptpruefung.mjs Band.plus "$PRUEFTOOLS"

Setze PRUEFTOOLS zuerst auf den absoluten Pfad zum leeren Werkzeugverzeichnis oder zur vorhandenen Installation. Der Test liest die drei Skripte jeder Mini-App als Text und prüft unter anderem Syntax, fehlende Variablen und Schreibzugriffe auf Konstanten. Das Paket bestimmt weder die Konfiguration noch die installierten Module. Bei Parserfehlern und unklaren Verweisen die Ursache am Quelltext prüfen. Entferne auch unbenutzte defekte Zweige. Eine erfolgreiche Analyse macht die Laufzeitprüfung im isolierten Player weiterhin erforderlich.

## Bestehende Inhalte übernehmen

Bei reinen Ergänzungen und dem Ersetzen einzelner Aufgaben nutze einen Auszug der neuen oder geänderten Fragmente mit den tatsächlich verwendeten Medien. Wende den folgenden Befehl auf den aktuellen Bestand, die fertige Datei und den Auszug an.

    python3 scripts/bestand.py vorher.plus fertig.plus bearbeitet.plus abgleich.json

Bei erfolgreichem Abgleich ist bearbeitet.plus die Prüfdatei für die folgenden Spielversuche. Bei einem Fehler erst die Unterschiede aufklären. Der Abgleich setzt eine unveränderte Kapitelstruktur voraus. Für einen Umbau, geänderte Bestandsmedien, neue Anforderungen an Altaufgaben oder erheblich geänderte Player alle betroffenen Kapitel und Abhängigkeiten einschließen. Ein kleiner Auszug kann keine Mängel bei alten Aufgaben ausschließen. Benenne den geprüften Umfang. Prüfe am vollständigen Band die Kapitelzuordnung, den Einstieg, Übergänge an Einfügestellen, die Serverannahme und den Rücklauf. Für Voransichten wählt grundblick.py die Medien automatisch aus. Unklare Verweise erfordern alle Medien.

## Drei getrennte Prüfungen

1. **Struktur und auffällige Gestaltung**. Führe erst die folgenden Befehle aus. Gib beim zweiten Befehl für einen neuen Band die Option --vorher nicht an.

    python3 scripts/pruefen.py lokal Band.plus
    python3 scripts/qualitaet.py Band.plus --vorher Original.plus
    python3 scripts/pruefen.py player Band.plus pruefseite.html Band-Pruefung.html

Die letzte Datei darf noch nicht existieren. Prüfe die Befunde am Bild. Der Parser erkennt zum Beispiel eigene Formularfelder, Hintergrundrechtecke und Bereiche mit einer bereits gelösten Startposition. Er kann die fachliche Güte, absichtlich ausgefüllte Objekte oder die Güte einer Animation nicht selbst beurteilen. Ein Foto ist kein gezeichnetes Hintergrundrechteck. Der Test darf ein selbst erstelltes Formular nicht durch Umbenennung durchwinken. Falls eine Regel auf die Originalvorlage anschlägt, prüfe, ob sie eine native, gestalterisch integrierte Funktion fälschlich erkennt. Korrigiere den Test und behalte den negativen Fall bei.

2. **Bedienung und Wertung**. Mit den folgenden Befehlen lässt sich eine Teilmenge bzw. das gesamte Paket im unveränderten Prüfplayer durchlaufen. Verwende die tatsächlichen IDs.

    python3 scripts/player.py Band.plus pruefseite.html Prueflauf --ids erste-id zweite-id --breite 390 --thema dark --modus gut
    python3 scripts/player.py Band.plus pruefseite.html Komplettlauf

Der Test verwendet eine lokale Kopie mit den ausgewählten Mini-Apps in Originalreihenfolge und vollständigen Stufen und protokolliert die Prüfsumme der Ausgangsdatei. Prüfe zusätzlich den vollständigen Band mit der unter Schritt 1 erzeugten Datei. Der numerische Test setzt je Eingabe einen echten nativen Schieberegler voraus. Er bedient die Tastaturgrenzen, tippt auf kleinen Bildschirmen auf den Regler und setzt reproduzierbare Testwerte über den Regler. Er liest die verdeckte und offene Bewertung am nativen Vertrag aus. Ein getrennter Bedienversuch zieht die am Objekt vorgesehenen Griffe. Startwert, Grenzwerte, Berührung, Tastatureingabe und Erreichbarkeit müssen für alle Bedienwege stimmen.

Eigene Prüffälle ergänzen für andere zulässige Arten wie direkte Auswahl an einer anatomischen Struktur, freien Ergebniswert, Text, Bildbeschriftung und feste Formate. Kein unterstützter Testpfad bedeutet noch keine erfolgreiche Prüfung. Die Übersicht der Aufgaben kann zur Navigation auf die nächste Stufe springen. Das zählt nicht als eigene logische Variante. Teste bei mehreren bewerteten Feldern jedes einzeln falsch, alle richtig, leere bzw. unvollständige Eingaben und eine vollständige Rückkehr zum Ausgangszustand. Kontrolliere Zahlenformate mit Dezimalkomma und bei Prüfungsrechnungen die numerische Toleranz an beiden Grenzen.

3. **Sichtprüfung und Fachlichkeit**. Öffne die Aufnahmen in ihrer Originalgröße. Der Name eines Ordners oder ein positiver Teststatus ist kein Nachweis. Vergleiche die Szene bei 320 × 620, 390 × 784 und 1280 × 900 in hell und dunkel mit der aktuellen Vorlage. Prüfe, ob die Aufgabe vor und nach dem Eingriff auf der richtigen Lernfläche steht, auch wenn am Telefon die browserbedingte Höhe geringer ist. Prüfe sichtbare Antworten und Tastaturfokus. Bildhöhe, Skalierung und Abstand zur Bewertungsleiste müssen eine klare Zuordnung erlauben. Kontrolliere das Modell zusätzlich in Bewegung und mit reduzierter Bewegung.

Halte pro Aufgaben-ID und Stufe im tatsächlichen Prüfbericht fest, welche fachliche Handlung erwartet wird, welche Änderung am Gegenstand zu beobachten ist, was der häufigste Fehler bewirkt, welche Sichtprüfung stattgefunden hat und welches Problem behoben wurde. Dokumentiere auch fehlende Nachweise. Gleiche die geschriebene Erklärung mit den gezeigten Ergebnissen ab. Ein Messwert im Bild darf dem abgegebenen Wert nicht hinterherlaufen. Bei einem Störfall muss im offenen Zustand die richtige physikalische oder physiologische Antwort erkennbar sein.

## Übertragung und Nachweis

Verwende die durchgesehene Datei ohne spätere Änderungen. Wenn du Änderungen machst, prüfe die betroffenen Varianten und die betroffenen anderen Aufgaben desselben Moduls erneut. Sichere nur die für das Projekt benötigten Quellen, Ergebnisse und Nachweise. Verwende kein GitHub für Lernpakete. Zugangsdaten, Anmeldecodes und einmalige Uploadadressen sind keine Sicherungsdaten.

Nach bestätigtem Upload und vollständigem Lesen unter derselben Kennung vergleiche die Inhalte. Antworten können als inhaltliches JSON oder in der ursprünglichen JSON-RPC-Hülle gespeichert werden.

    python3 scripts/pruefen.py vergleich Band.plus upload.json gelesen.json public.json

Kontrolliere separat die zuvor ausgelesene Kennung, das Titelbild, den Namen im Konto und den aktuellen Freigabestatus. Die Anzahl der Lernziele, ihre Stufen und die öffentliche Verfügbarkeit sind verschiedene Angaben.
## Fragezeilen und sichtbare Fläche

    python3 scripts/auftraege.py Band.plus pruefseite.html Sicht

Dieser schnelle Vorlauf prüft bei 320 Pixeln auch die Frage selbst. Er markiert Wörter, die aus der Frage herausragen, und legt die betroffenen Screenshots ab. Fehler im Fragenbereich dürfen die Bedienprüfung nicht passieren. Gerade lange Fachbegriffe brauchen eine knappe, verständliche Frage. Bei Bedarf die präzise Bezeichnung im Lösungsweg erklären. Im Anschluss auch die offene Rückmeldung lesen.

### Vorprobe mit eingeblendeter Lösung

    python3 scripts/auftraege.py Band.plus pruefseite.html Sicht-gut --antwort gut
    python3 scripts/auftraege.py Band.plus pruefseite.html Sicht-falsch --antwort falsch

Ein Fehler kann nur im aufgedeckten Zustand auftreten. Sobald eine Formel sichtbar wird, schrumpft die verbleibende Fläche oft um mehrere Textzeilen. Deshalb prüft diese Vorprobe nach der Wertung zusätzlich den Innenraum des Modells und dessen Antworttext. Mit --ids lässt sie sich auf veränderte Aufgaben oder ausgewählte Modelle beschränken. Ohne Angabe verwendet sie 320 Pixel und das dunkle Farbschema. Für eine gezielte Wiederholung dienen --breite und --thema.

Der Modus falsch verändert das erste Zahlenfeld und stellt die übrigen auf das Ziel. Liegt der gewählte Rand bereits am Start, bewegt die Probe den Regler zuerst vom Rand weg. Ein unverändert gelassener Startwert kann im Player die Auswertung gesperrt lassen. Die Vorprobe ist für native Zahlenregler mit expected vorgesehen. Andere Eingaben und eine gesonderte score-Wertung brauchen ihre eigene Bedienprüfung. Diese Vorprobe ersetzt keinen vollständigen Test.

## Frühe Prüfung nach einer falschen Antwort

Der vollständige Eingabeweg kann die Lernfläche anders positionieren als ein direkt gesetzter Zahlenwert. Teste früh im schmalen Player mit 320 × 620 Pixeln. Verwende leere Ausgabeordner. Die Prüfung umfasst numerische Mini-Apps mit festem Lösungswert.

    python3 scripts/fehlversuch.py Band.plus pruefseite.html Vorlauf --fruehstopp

- Mit --fruehstopp endet der Vorlauf beim ersten Testblock mit Fehlern. Der Bericht hält die noch offenen Versuche fest. Ein solcher Abbruch ist kein Nachweis. Ohne den Schalter werden alle Varianten zur gemeinsamen Diagnose durchgespielt. testlauf.py prüft die schmale Rückmeldung vor der Großansicht. Ein erfolgreicher Vorlauf muss in beiden Modi jede Kombination enthalten. Einen vollständigen unveränderten Vorlauf für genau dieses Paket und diesen Player kannst du mit --fehlprobe Vorlauf wiederverwenden.

- Bei mehreren Reglern erst alle Werte falsch eingeben. Danach für jede einzelne Eingabe den falschen Wert nehmen und die übrigen korrekt einstellen. Bei einem Regler den am weitesten vom Ziel entfernten Rand nutzen. Die Auswahl der falschen Randwerte prüft die Wertung und häufig besonders lange Antworttexte. Eine andere Kombination kann breiter sein. Teste diese zusätzlich.
- Prüfe auch die Rückmeldung bei einer knapp verfehlten Lösung. Kontrolliere, ob die lernende Person den falschen Schritt nachvollziehen kann. Die richtige Einheit und die Bezugsgröße müssen unmissverständlich sein.
- Während der Entwicklung sind --ids und --nur-mehrfach zum Eingrenzen sowie --hell für die helle Darstellung vorgesehen. Ein Teillauf reicht für die Abnahme nicht. Sichere die Rohberichte, die Screenshots und fehlversuch.json.
- Bleibt ein Regler verdeckt, kürze Wiederholungen in Frage, Reglername und Gleichung. Nutze kurze anerkannte Symbole, die in der Aufgabe erklärt sind. Vermeide kleinere Schrift, verkleinerte Berührungsflächen und ausgeblendete Rückmeldungen. Prüfe dieselben Eingaben im korrigierten Stand und behalte den ursprünglichen Befund.

## Gemeinsamer Testlauf

Nutze für die fertige, unveränderliche Datei einen leeren privaten Ausgabeordner. Der folgende Aufruf wählt die richtigen Teilprüfungen für feste Aufgaben, Modelle und Formeln. Er prüft drei Breiten in zwei Farbschemata. Bei einem Band ohne Formeln entfällt --rechnung.

    python3 scripts/testlauf.py Band.plus pruefseite.html Abnahme --parallel 2 --rechnung vergleich.json

Feste Aufgaben prüft testlauf.py zuerst mit grundblick.py in 320 × 620 Pixeln. Der kurze Durchlauf verwendet die schmale dunkle Ansicht des Players und zählt keine Bewertungen. Vor jeder Messung muss die vollständige aktuelle Frage erscheinen. Das Verfahren wartet auf geladene sichtbare Bilder und Schriften, abgeschlossene Übergänge und zwei aufeinanderfolgende Browserbilder mit stabiler Geometrie. Bilder mit Befund stehen neben Grundblick/Ansichten.json. Eine geänderte Playerstruktur, formatierte Formel in der Frage oder fehlende Bilddatei kann die Messung blockieren. Kläre die Ursache anhand des Bilds und der Vorlage.

    python3 scripts/grundblick.py Band.plus pruefseite.html Sicht --bilder --ids kennung1 kennung2
    python3 scripts/testlauf.py Band.plus pruefseite.html Abnahme --vorher GesicherteFassung.plus

Mit --vorher untersucht die frühe Sichtung nur Änderungen, betroffene Medien und Übergänge nach delta.py. Bei geänderten Werkzeugen oder Vorlagen prüfe ohne --vorher. Einzelfälle wählst du im eigenständigen grundblick.py mit --ids statt --vorher aus. Nach erfolgreicher Sichtung läuft stets die vollständige Abnahme inklusive aller Eingaben und Farbmodi. Ein früher Sichtbefund allein ist kein Abnahmenachweis.

Sind Zahlenmodelle vorhanden, startet testlauf.py den Fehlversuch automatisch vor der Gesamtprüfung und stoppt bei einem Fehler. Ein vollständiger Vorlauf für genau dieselbe Datei und Spielervorlage kann über --fehlprobe Vorlauf eingebunden werden. Das Skript kontrolliert dann die Prüfsummen, den Fallplan, die Einzelmessungen und die Werte vor der weiteren Prüfung. Der Lauf über alle sechs Ansichten bleibt erforderlich. Die Zusammenfassung Vorab.json verweist über Prüfsummen auf die Einzelberichte.

Die Datei vergleich.json enthält den unabhängig hergeleiteten Rechenweg zu jeder Formel. Für einen Weg bei konstantem Tempo, mit Geschwindigkeit in Metern pro Sekunde und Zeit in Sekunden, ist bei der Reihenfolge v und t die folgende einzelne Zeile ausreichend.

    {"weg":{"folge":["v","t"],"rechnung":"t*v"}}

Die Schlüssel entsprechen den IDs im Paket. Bei mehreren Eingabestellen beschreibt folge ihre Reihenfolge im Ausdruck. Prüfe Umrechnungen, Sonderfälle und Rundung selbst. Das Skript scripts/formeln.py liest die in der Aufgabe tatsächlich gezogenen Zahlen, wählt Größen im Player oder tippt das Ergebnis ein. Es prüft drei Stufen, jeweils richtig und falsch. Es führt keinen Programmtext aus der Vergleichsrechnung aus. Potenzen werden als ** geschrieben. Der Test umfasst gezogene Kombinationen. Das Wertegitter, mögliche Einheitenverwechslungen und die Grenzfälle erfordern eine eigene Plausibilitätsprüfung.

Das Protokoll zusammen.json fasst die Zuordnung von Paketprüfsumme, Stufe, Breite, Farbschema und Bedienversuch zusammen. Sieh die erzeugten Bildschirmfotos und die einzelnen Berichte durch. Die Tests für Grundformen umfassen unter anderem Einzelwahl, Mehrfachwahl mit gezielt ausgelassener richtiger Aussage, Zahlen, Skala, Texteingabe, Lückentext, Paare, verdeckte Gruppen, Reihenfolge, selbst gezeichnete Verläufe und einfache Matrizen. Die Tests für Mini-Apps bedienen native Zahlenregler. Bei zusätzlichen Einsatzformen den Prüfpfad im echten Player ergänzen. Unbekannte Aufgaben, selbsttätige Leitern oder fehlende Varianten bleiben offen bis zum Nachweis aller Pfade. Teilprüfungen können bei identischer Paketdatei mit dem folgenden Befehl zusammengeführt werden.

    python3 scripts/abnahme.py Band.plus Grundformen Modelle Formeln

Gib nur tatsächlich vorliegende Berichtsordner an. Nach einer Änderung des Pakets die betroffenen Tests vor der Auslieferung für die neue Datei vollständig wiederholen.

Der Modus bestand der Node-Routine ergänzt den Inhaltsvergleich durch einen Kontrollabruf aus dem Konto. Bei Teilantworten sichere zunächst alle Teile derselben Version und stelle sie vollständig wieder her. Ein direkter Vergleich erwartet die Bestätigung von upload_package. Bei einer gezielten Änderung vergleiche die vollständige erwartete Fassung mit der tatsächlichen Rücklesung und prüfe die echte Versionsantwort der angewandten Operation. Keine Bestätigung erfinden oder umschreiben.

## Prüfungen am konkreten Bildschirm

- Prüfe die Reihenfolge im ganzen Band, die erste Aufgabe nach einem frischen Laden und den erneuten Einstieg. Ein leeres Modell mit fehlenden Eingaben ist ein Fehler, auch wenn ein erneutes Laden hilft. Trenne Probleme der Aufgabe von Problemen im unveränderten Player. Behalte das ursprüngliche Protokoll und das Ergebnis eines gezielten Nachtests.
- Kontrolliere bei Auswahl und Gruppen die sichtbaren Trefferflächen. Das Skript sichtfeld.js benutzt document.elementFromPoint zusätzlich zu den Rechtecken. Eine Karte kann ein Ziel verdecken, dessen Maße in den Bildschirm passen. Automatisches Scrollen durch einen Test kann das verbergen. Prüfe auf dem kleinsten Bildschirm auch mit tatsächlichen Tipp- und Wischereignissen. Probiere einen gewollten Richtungswechsel. Nach einer Eingabe muss die neue Karte vor dem nächsten Tipp erkennbar sein.
- Bei Reglern ermittelt qualitaet.py bereits im Entwurf die Zahl erreichbarer Rasterwerte sowie die Trefferbreite. player.py wiederholt das mit der gemessenen Breite. Die Näherung zieht 22 CSS-Pixel für den Griff ab. Ein Feld von weniger als einem Pixel ist ein Fehler. Schon bei wenigen Pixeln muss eine Lösung mit dem Finger erprobt werden. Sinnvolle Einrastpunkte am Objekt, reduzierte Schrittzahl und klar begründete Toleranzen helfen. Prüfe den Zielpunkt, knapp daneben und außerhalb des Ziels. Stelle sicher, dass eine freie Messung weiterhin funktioniert.
- Betätige Prüfen unmittelbar nach der letzten Änderung, in beiden Richtungen zwischen richtiger und falscher Eingabe. Wartezeiten eines Testskripts können eine veraltete Wertung verbergen. Prüfe jedes Pflichtfeld einzeln. Nach dem Aufdecken die sichtbare Rechnung bzw. den Erklärtext kontrollieren. Bei einer Animation die fertige Einblendung abwarten. Die Erklärung darf erreichbar nach unten weitergehen. Ein gleichzeitig benötigter Regler oder ein zwingendes Zuordnungsziel muss sichtbar bleiben.
- Mache einen zweiten Durchgang mit einer typischen Fehlannahme und löse danach ein Transferproblem ohne Nachlesen. Bei einem beauftragten unabhängigen Lerntest je Perspektive Eingabe, Verständnis vor und nach der Rückmeldung, Hindernis, Interesse und Verbesserung festhalten. Die Betrachter erhalten vor dem Erstversuch weder Lösungsschlüssel noch die Berichte der anderen. Trenne simulierte Rollen, nachträgliche Sichtung, Beobachtung realer Lernender und Nachweis langfristiger Lernwirkung.

## Fachliche Gegenrechnung bei gekoppelten Größen

Leite zuerst eine Regel aus dem tatsächlich sichtbaren Auftrag her. Verwende verifizierte Messdaten, abgelesene Intervalle oder ein unabhängiges mathematisches Modell. Kopiere weder den Sollwert noch den Wertungscode in die Gegenprüfung. Wenn eine Markierung mehrere gleichwertige Lagen zulässt, muss die Wertung sie akzeptieren. Wenn zwei Größen gesucht sind und nur eine Gleichung vorliegt, ergänze eine zweite messbare Bedingung oder passe das Bewertungsverfahren an.

    from modellprobe import Pruefstand, F
    p = Pruefstand('Band.plus')
    p.pruefe('mischung', 2, 'Festes Endvolumen und Teilchenbilanz',
        lambda v: v['konzentrat'] + v['wasser'] == 100
                  and v['konzentrat'] * F(2,5) == 100 * F(1,10))
    bericht = p.sichern('fachlich.json')

Die Eingaben sind rationale Zahlen. invariante kann eine zusätzliche Funktion für eine über den gesamten Bereich gültige Erhaltungsbedingung sein. Die Prüfung deckt direkt nach Zahlen mit absoluter Toleranz bewertete Felder ab. Nicht durchführbare oder ausgelassene Stufen stehen getrennt. Prüfe alleGeprueftenKorrekt, alleModelleErfasst und ohneGegenprobe. Bei zu vielen Kombinationen den Fall analytisch lösen und die tatsächlich getesteten Werte, Grenzfälle und Gegenbeispiele protokollieren. Eigene Wertungsfunktionen, Zufallsformeln und die wirkliche Interaktion brauchen eigene Proben. Kein Prüfer kann eine zu großzügig festgelegte Toleranz oder eine fachlich unzutreffende Modellannahme allein aus den Sollwerten erkennen.

## Schnelle Revision und erster Einstieg

    python3 scripts/delta.py Vorgaenger.plus Band.plus
    python3 scripts/einstieg.py Band.plus pruefseite.html Starttest --breiten 320 390 1280 --anfang 2

Die erste Prüfung kennzeichnet geänderte Aufgaben, betroffene Medien, Überschriften und Übergänge für eine gezielte Wiederholung während der Arbeit. Bei entfernten Aufgaben stoppt sie zur Klärung. Änderungen an Methode, Testcode oder Softwarestand separat berücksichtigen. Verwende vor dem Upload den vollständigen Durchlauf und dessen Paketprüfsumme.

Die zweite Prüfung startet mit einem frischen lokalen Browserkontext und dem ganzen Band. Sie prüft ohne Zurücksetzen durch einen Stufenwechsel die ersten Aufgaben und die Bewegung zwischen ihnen. Bei einer einzigen Aufgabe --anfang 1 verwenden. Bei Mini-Apps setzt dieser Helfer numerische Standardregler voraus. Sonstige Bedienformen entsprechend im Original prüfen. Erste Fehlversuche und Kontrollversuche getrennt aufbewahren. Bei leerem Modell den vollständigen Start und den Einstieg nach einer inhaltlich sinnvollen ersten Aufgabe vergleichen. Ein funktionierender Wechsel ist kein Beleg, dass der Player selbst repariert wurde.

## Tatsächliche Treffer auf Reglern

- Mit player.py und auftraege.py kontrolliert bedienblick.py jeweils neun Stellen eines nativen numerischen Reglers. Links, mittig und rechts wird jeweils auf der Mittellinie und bis zu 20 Pixel darüber und darunter geprüft. Erstes und letztes Bild nach dem Aufdecken ebenfalls ansehen, da die neun Stichpunkte keine vollständige Flächenmessung sind. Das Skript prüft zuerst im eingebetteten Dokument und anschließend auf derselben Position im Player. Eine darüberliegende Leiste kann einen Regler sperren, dessen eigene Maße formal stimmen.
- Führe die Prüfung bei falscher und richtiger Antwort vor und nach dem Aufdecken aus. Teste im vollständigen Ablauf besonders die längste Aufgabenzeile, die längste Lösungsrechnung und mehrere Pflichtfelder. Prüfe auch das Zurücksetzen und die Tastatur. Ein früher Kurzdurchlauf kann eine später durch die Wertungsleiste entstehende Überlagerung übersehen.
- Bei Wischaufgaben prüfen, ob der passende Richtungsbegriff in der schmalen Taste als ganzes Wort lesbar ist. Wenn der Begriff fachlich unverzichtbar ist, verlagere ihn in die Frage und verwende für beide Richtungen kurze, eindeutige Antworten. Die fachliche Begründung bleibt erhalten.
- Prüfe bei berührbaren Objekten zusätzlich die Geometrie der Berührung selbst. Leite Bildschirmpositionen unabhängig aus Reiz und Diagrammgrenzen ab und vergleiche mit dem übernommenen Wert. Prüfe Sprungstellen, Endpunkte und die engsten Ziele. Bei dichtem Raster helfen ein fachlich vertretbarer Fangbereich oder eine kleinere Zahl sinnvoller Schritte.

## Sichtbarkeit im räumlichen Modell

Eine geeignete Prüfung für eigene Oberflächenmodelle ist die Auswertung zweier Objektpuffer aus exakt derselben Kamerapose. Nutze das Verfahren nur bei einem vertrauenswürdigen Renderer, der solche Puffer bereitstellen kann. Verarbeite fremden Aufgabencode ausschließlich im isolierten Player.

1. Rendere alle Objekte mit aktiver Tiefenprüfung und je einer eindeutigen ganzen Kennung von 1 bis 255 im roten Kanal. Grün und Blau bleiben null, die Deckkraft beträgt 255. Der Hintergrund ist transparentes Schwarz. Miss vor Kantenglättung und Farbmischung.
2. Rendere das Ziel noch einmal einzeln mit Kennung 1. Behalte Kamerawinkel, Ausschnitt, Modelltransformation, Höhe und Breite unverändert.
3. Übergebe beide RGBA-Bytepuffer an die reine Messfunktion aus scripts/sichtanteil.mjs. Für ein Ziel mit Kennung 2 kann die Auswertung so aussehen.

    const messung = sichtanteil({breite,hoehe,szene,einzeln,kennung:2})
    const probe = {fall:'Einstieg, linkes Gelenk', ...messung}

4. Prüfe Beginn, Lösung und beide Reglergrenzen, bei mehreren Zielstrukturen jeweils alle Objekte. Für `vergleicheAnsichten([{name:'Schräg', proben:vorne}, {name:'Seitlich', proben:seite}])` müssen die Fallnamen je Perspektive vollständig und gleich sein. Verglichen wird der sichtbare Anteil des Zielobjekts mal seinem sichtbaren Anteil am Bild. Der schwächste Fall hat Vorrang, danach der Mittelwert. Das ist eine Heuristik für einen Kameravorschlag.
5. Kontrolliere Randberührungen, Farbe, lesbare Silhouette und räumliche Orientierung zusätzlich direkt im Zielplayer. Außerhalb des Bildes abgeschnittene Teile können auch in der Einzeldarstellung fehlen. Ein hoher Anteil allein garantiert weder gute Erkennbarkeit noch korrekte Anatomie. Behalte für Vorher und Nachher die Messwerte und Screenshots.

## Große Darstellung und automatische Wertung

testlauf.py führt vor der Serie bei Paketen mit Mini-Apps automatisch eine Großansicht aller Modellstufen bei 1280 × 900 im dunklen Modus durch. Der Ordner mit Endung -Gross bleibt neben dem Prüfverzeichnis. Text am Rand kann im Desktopformat abgeschnitten sein, wenn die Schrift mit der Grafik wächst und der Abstand in Bildschirmpixeln konstant bleibt. Die kleinste und die größte Ansicht früh vergleichen, die Sicherheitsabstände auf Schriftgröße und Auflösung abstimmen. Auch bei einer vorab belegten mobilen Fehlprobe bleibt diese Großansicht erforderlich. Geprüft werden beide Farbschemata im anschließenden vollständigen Lauf.

Bei Wischaufgaben nach jedem Zug auf den Wechsel von Text oder Bild warten. Auch die nächste Karte muss vollständig lesbar und erreichbar sein. `grundformen.py` prüft nach abgeschlossener Bewegung jede weitere Karte eines Wischstapels und einer verdeckten Gruppenzuordnung. Die Messwerte stehen im jeweiligen Versuch unter `folgebilder`. Eine lange dritte Karte kann das Wischziel vom Bildschirm schieben, obwohl die erste perfekt passt. Jede offene Karte genau einmal zuordnen. Nach der letzten Karte auf die selbsttätige Wertung warten. Keinen weiteren Druck auf die Prüftaste schicken. Den Wechsel mit Touch, Tastatur soweit vorgesehen und Fehlversuchen prüfen. Die vorbereitete Warteprobe simuliert eine verzögerte Wertung für die Prüfung des Werkzeugs. Für ein Lernpaket zählt die Interaktion im Originalplayer.

## Form und Kontakt beweglicher Modellteile

Verwende bei starren dreidimensionalen Gruppen scripts/koerperform.py mit NumPy. Untersuche jeden Knochen oder technischen Teil einzeln vor der Projektion auf die Anzeige. Nimm dieselben nummerierten Netzpunkte in denselben Einheiten, möglichst direkt aus der tatsächlich gezeichneten Geometrie. Lege die Toleranzen vor der Messung anhand von Einheit, Netzauflösung und Rundung fest.

    from koerperform import starr, folge, abstand
    arm = starr(oberarm_vorher, oberarm_nachher, 0.02)
    speiche = starr(radius_vorher, radius_nachher, 0.02)
    abstand(folge(arm, achse_oben), folge(speiche, achse_unten), 0.03)
    abstand(folge(speiche, marke), ziel_marke, 0.03)

Hier gelten alle Abstände in Millimetern. Das Beispiel setzt eine feste, gemeinsame Achse voraus. Für ein wanderndes Gelenkzentrum den jeweils vorgesehenen Kontakt verwenden. Die Starrkörperanpassung überprüft jeden Punkt auf Abweichung und lehnt Spiegelung, unvollständige oder räumlich nicht auflösbare Punktmengen ab. Die Prüfung umfasst Start, Grenzwerte, Ziel, auffällige Zwischenlagen und wenn möglich die ganze Skala. In einem getrennten Protokoll die inhaltliche Richtigkeit der Kinematik, die Kontaktorte, die Lesbarkeit und die tatsächliche Fingergeste belegen. Eine gute Starrkörperanpassung allein belegt keine anatomische Beweglichkeit. Muskel- und Gewebeverformungen brauchen eine eigene Begründung.

Nur selbst erstellte vertrauenswürdige Geometrieprogramme lokal starten. Von außen gelieferte Netze als numerische Daten einlesen. Keinen eingebetteten Programmcode zur Gewinnung von Messwerten außerhalb des vorgesehenen Players ausführen.

## Kontrast der Beschriftung

Die Farbprüfung ist Teil von testlauf.py. Sie kann vorab unabhängig laufen. Zusätzlich zu Python, Chromium und Playwright wird Pillow für die Messung der tatsächlichen Hintergrundpixel benötigt. Verwende pro Versuch eine neue Zieldatei.

    python3 scripts/farbprobe.py Band.plus pruefseite.html Farben.json --linien kurve-a kurve-b

Unter `bildrand` meldet die Farbprobe auch einzelne angeschnittene Zeichen. Sie misst in der geladenen Vorlage die sichtbaren Glyphen einzeiliger SVG-Texte mit den angegebenen Maßen. Für Outfit prüft sie zusätzlich die Ersatzschrift. Positive Abstände liegen im Bild. Negative Abstände markieren einen möglichen Anschnitt links, oben, rechts oder unten. Prüfe jeden Treffer am Bild in der kleinen Ansicht. Komplexen Satz, Transformationen, Masken und wiederverwendete SVG-Gruppen unter `manuell` separat sichten. Übertrage allein Text und geprüfte Zahlen an die Messfunktion. Paket-SVG und fremde Stile bleiben außerhalb der Messseite.

Mit --linien werden zur Beschriftung auch Kurven und Striche der angegebenen SVG-Kennungen ausgewertet. Das Argument kann in testlauf.py am Ende stehen. Der Test lädt die geprüfte Originalvorlage mit einer rein lokalen Prüffrage, liest beide Farbpaletten und misst sechs Stellen am Rand der Lernfläche. Er führt keine Paketprogramme aus. Als Textvordergrund werden die aus den SVG-Attributen aufgelösten Farben verwendet. Die sRGB-Relativluminanz wird nach der Kontrastdefinition der WCAG 2.2 berechnet. Anhaltspunkte sind 4,5 zu 1 für normale Schrift und 3 zu 1 für tragende Kurven. Quelle ist https://www.w3.org/TR/WCAG22/#dfn-contrast-ratio .

In jeder Ansicht zeigt pruefen die nullbasierten Indizes der Einträge in werte, die Sichtprüfung erfordern. Prüfe die Beschriftung auch im echten Gesamtbild bei beiden Themen. Bei übereinanderliegenden Elementen, Material, Verläufen und Fotos muss der örtliche Hintergrund herangezogen werden. Hilfslinien ohne Informationsverlust dürfen leise bleiben, die eigentlichen Marken müssen erkennbar sein. Indirekte Klassen, Masken, dekorative Striche, Tönungen im Foto und Schatten erfordern eine eigene Beurteilung. Die Messung stellt weder eine vollständige Sichtprüfung noch eine Konformitätsbescheinigung dar.

Ein farbiger Zahlenwert auf offener Fläche kann mit der jeweiligen Textfarbe gemischt werden. Verwende die tatsächlich vorhandenen Farbrollen der Vorlage mit lesbarem Ersatzwert und prüfe das Ergebnis in beiden Themen. Für eine goldene Beschriftung ist etwa `color-mix(in srgb, var(--ds-figure-ink, #fafafa) 64%, var(--ds-figure-protein-c, #ffc233))` ein möglicher Startwert. Sollten Zielformate oder Clients das nicht unterstützen, nimm die native Textfarbe und behalte Farblinien oder Formzeichen separat bei. Zur Kontrolle derselben Bedeutungen über mehrere Aufgabenstufen siehe references/bedienung.md.

## Messdaten nach der Verdichtung prüfen

Verwende scripts/messspur.py einmal an jeder eigenständigen Messreihe, wenn Kurven aus Beobachtungen verkleinert, interpoliert oder gerundet werden. Prüfe zuerst Berechtigung und Lizenz der konkreten Datei. Die Prüfsumme dient nur dazu, den ausgewählten Originalstand wiederzuerkennen. Führe keine Formeln aus fremden Tabellenkalkulationen aus. Notiere Quelle, Version, Ausschnitt, Vorzeichen, Skalierung und Rechenschritte. Der Test verarbeitet Zahlenpaare und startet weder fremden Code noch einen Download.

    from messspur import Spur, vergleich, protokoll
    roh = Spur([(0,8.005),(.4,4.43),(.51,3.98),(1,3.11)])
    export = Spur([(0,8),(.4,4.4),(.5,4),(1,3.1)])
    tests = [
      vergleich('Kraft am Ende','N',roh.wert(1),export.wert(1),.1,.02),
      vergleich('Erste Halbierung','s',
                roh.schwelle(0,1,roh.wert(0)/2,'ab'),
                export.schwelle(0,1,export.wert(0)/2,'ab'),.1,.02)
    ]

Der vorletzte Parameter ist die Rasterweite der Antwort. Der letzte ist die zulässige Abweichung der Kurve in derselben Einheit. Lege beide vorher fest, aus der Auflösung der Anzeige und der fachlich relevanten Schwelle. Messunsicherheit und Abweichung durch die Darstellung getrennt dokumentieren. Eine falsche Rundungsstufe oder ein größerer tatsächlicher Abstand lässt die Prüfung scheitern.

- Verwende werkzeugeigene Funktionen wert(x), sekante(a,b), flaeche(a,b) oder gipfel(a,b) nur für stückweise lineare Kurven. gipfel gibt auch die Liste der Koordinaten aller gleich hohen Spitzen aus. Vergleiche deren Anzahl und Positionen einzeln mit der Referenz. Bei einem Plateau sind es dessen Stützstellen. Stelle Verlauf und Raster unabhängig voneinander dar.
- schwelle(a,b,h,'auf') oder 'ab' erwartet zu Beginn einen Wert vor dem Schwellenübertritt. Standardmäßig zählt der erste tatsächliche Messpunkt auf oder jenseits der Schwelle, auch bei einer anschließenden Gegenbewegung. Gib nach der Richtung optional 'linear' an, wenn der interpolierte Übergang gefragt ist. Trenne Spitzenwert, Ausgangswert und Vorlast.
- Rückläufige Zeit- oder Wegabschnitte erfordern eine fachliche Aufteilung. Bei mehrfach derselben Koordinate hält Spur an. Dokumentiere den fachlichen Grund, wenn du stattdessen bei_gleichem_x='letzter', 'erster' oder 'mittel' wählst. Prüfe vertikale Sprünge und Schleifen separat anhand der ursprünglichen Reihenfolge.
- Speichere den Rückgabewert von protokoll((originaldatei,hash1),(exportdatei,hash2),quelle,lizenz,bearbeitung,['s','N'],tests) privat. hash1 und hash2 sind die vorher erfassten SHA-256-Werte. Die verwendeten Einheiten und Zahlen müssen zur konkreten Messung gehören. Lasse die Quelldatei bei fehlenden Verbreitungsrechten außerhalb der Weitergabe.
- Nutze für die eigentliche Prüfung eine unabhängige fachliche Rechnung und teste die tatsächlichen Regler im Originalplayer. Das Diagramm darf den Messwert anzeigen. Die Angabe „richtig“ oder das Verraten des gesuchten Reglerstands vor der Wertung unterläuft das Lernziel.

## Ändert der Finger die richtige Größe?

Spiele die lokale Originalvorlage in Chromium mit Playwright. Nutze einen unveränderten Rahmen mit laufender Mini-App. Für die Beispiele heißt die Leinwand `#modell`. Bestimme die Zielkoordinaten aus sichtbaren Bezugspunkten und einer unabhängigen geometrischen Erwartung. Ein Eingabewert, den der Test selbst setzt, belegt die Geste nicht.

    from griffprobe import Hand
    hand = Hand(seite, rahmen, '#modell')
    hand.griff('Ende des Plateaus', None, (.42,.60), {'dehnung': 8})
    hand.griff('rechte Klemme', (.74,.22), (.81,.22), {'dehnung': 16}, versatz=(2,0))
    hand.griff('Zwischenraum', (.48,.35), (.27,.35), {})
    hand.bericht('Griffe.json')


## Freie Bildpunkte


## Bestehende Unterkapitel erweitern

Für ein unverändertes Elternpaket in einer vollständig gelesenen Revision kann scripts/anbau.py eine Teilfassung in bestehende Unterkapitel einsetzen. Die Funktion erzeugt einen lokalen Vorschlag und verändert den Server nicht. Paketkopf, Glossar, Quellen, Bilder und unveränderte Fragmente dürfen dabei nicht versehentlich überschrieben werden. Die Teilfassung verwendet denselben Paketkopf und dieselben Titel und Kennungen der Zielkapitel. Nur hinzugefügte oder fachlich überarbeitete Aufgaben aufnehmen. Aufgaben mit unverändertem Lernziel behalten ihre Kennung.

```python
from anbau import bauen, ruecklauf
# Das Beispiel läuft im Prüfprojekt mit scripts auf dem Python-Suchpfad.
gesamt, probe, aenderungen, protokoll = bauen(
    vorher, teil,
    nach={"neuer-bezug": "vorhandener-befund"},
    ersatz=["bisherige-aufgabe"]
)
```

Jede Ersetzung muss genau einmal in ersatz stehen. Einträge in nach bezeichnen vorhandene Aufgaben desselben Kapitels. Mehrere Aufgaben am selben Ort behalten die Reihenfolge der Teilfassung. Ohne Anker kommt eine Aufgabe ans Ende des Unterkapitels. Das Werkzeug stoppt bei geänderter Herkunft, abweichendem Bild oder unbekanntem Kapitel. Es ersetzt keine Klärung von Rechten und keine fachliche Prüfung.

Prüfe probe vollständig im unveränderten Player. Lade auch gesamt neu und spiele die realen Übergänge samt davor- und dahinterliegenden Aufgaben. Prüfe Kaltstart mit dem tatsächlichen ersten Fragment und validiere Paket, Inhalte, Medien und Versionsstand direkt vor der Übertragung erneut. Nutze aenderungen für edit_package nur unter dem gültigen Vertrag. Nach dem vollständigen Auslesen prüft ruecklauf(gesamt, gelesenes_paket) die Inhalte, Reihenfolge und eindeutige Zuordnung der Bilddateien auch bei geänderten Medienkennungen. PDF-Dateien, öffentliche Liste, Beschreibung, Rechte und Titelbild separat nachprüfen.

    python3 scripts/qualitaet.py probe.plus --bestandsbilder vorher.plus

Nur eine bereits vorhandene Übergröße hinsichtlich der Pixelabmessungen wird hier separat im Bericht vermerkt. Bildbytes, Schlüssel, Format, Alternativtext, Herkunft und die bereits nutzenden Aufgaben müssen identisch belegt sein. Ein lokaler Herkunftsnachweis darf die vorhandene Paketquelle übernehmen, wenn diese das Bild tatsächlich abdeckt. Alle Byte-, Sicherheits- und Rechteprüfungen bleiben wirksam. Für eine neue Nutzung oder veränderte Abbildung gelten die regulären Grenzen.

## Aufnahmezeitpunkt und Tastendruck

scripts/player.py wartet nach jeder Eingabe auf den erwarteten Feldwert. Erst bei geladenen Schriften und stabiler Geometrie werden Werte und Bedienflächen gemessen. In der Auflösung prüft das Werkzeug zusätzlich, dass die endlichen Übergänge der äußeren Lernansicht abgeschlossen sind. Die interne Wertung kann vor der sichtbaren Rückmeldung eintreffen. Kontrolliere die gespeicherten Bilder bei kleinen und großen Abmessungen auch mit absichtlich falschen Eingaben. Bei leerer Fläche prüfe die Rückmeldung im laufenden Player, statt eine gelungene Wertung als Sichtnachweis anzunehmen.

## Lage vor dem Zentrieren

Prüfe bei einer einseitigen 3D-Region auch die nicht zentrierten Ausgangspunkte. Lege aus der Orientierung, den Einheiten und den anatomischen Nachbarstrukturen sinnvolle Grenzen fest. Rufe koerperform.begrenzung(punkte, untere, obere, spiel=0.0) für jedes Teil im ursprünglichen Achsensystem auf. Untersuche Ausreißer auf falsche Seitenzuordnung oder fremde Geometrie. Ein passender Name genügt dafür nicht. Weder abschneiden noch spiegeln, um eine Warnung zum Verschwinden zu bringen. Bei Strukturen über die Mittellinie hinweg ist ein passender eigener Bereich nötig.

## Vor der Überarbeitung eines Abschnitts

    python3 scripts/wechselprobe.py alt.plus pruefseite.html Vorab --bestand --ids kennung1 kennung2

Der Schalter untersucht die erste Stufe der genannten Aufgaben und ihrer direkten Nachbarn auf der schmalen Lernfläche. Er vergibt keine Abnahme. Das Ergebnis nennt betroffene alte Aufgaben unter altbefunde, speichert Bilder und signalisiert bei Befunden einen Fehlerstatus. Nach der Bearbeitung die Übergänge ohne den Schalter im zusammengeführten Paket prüfen. Vorhandene Fehler einer unveränderten Aufgabe separat ausweisen. Keine schadhaften Übergänge als fehlerfrei zählen.

Bei zwei oder drei Reglern nebeneinander berücksichtigt qualitaet.py für bekannte feste Raster auch Spaltenabstände. Das Maß ist eine Schätzung. Vor der Abnahme bei kleinster Breite auf dem echten Modell den erreichbaren Zielbereich prüfen. Bei geteilten Reglern kann ein fachlich zulässiger Toleranzbereich oder eine andere Schrittweite nötig sein.

grundformen.py bedient Wortmarken im Originalplayer per Fingertipp, Mausklick und den Zifferntasten. Mit dem Fokus auf dem Wort weist die Ziffer dieses Wort der entsprechenden Bildstelle zu. Eine absichtlich zyklisch verschobene Zuordnung muss als falsch gewertet werden. Die Prüfung deckt freie Bildpunkte separat ab.

## Unterrichtsfolge nach dem Zusammenführen

Parallel gefertigte Teilgruppen können in beliebiger Reihenfolge eintreffen. Werden mehrere neue Aufgaben hinter derselben alten Aufgabe ergänzt, die Abfolge bewusst nach Voraussetzung, Anwendung und Transfer festlegen. Festlegen und prüfen lassen sich die Reihenfolgen mit den vorhandenen Einfügeorten.

```python
from lernfolge import einsetzen, kontrolliere
from anbau import bauen

nach = {"rezeptor": "synapse", "versuch": "synapse", "transfer": "synapse"}
geordnet = einsetzen(teil, nach)
band, probe, aenderungen, beleg = bauen(alt, geordnet, nach, ersatz)
kontrolliere(band, nach)
```

Die Beispielnamen durch die tatsächlichen Kennungen ersetzen. Der Plan ist geordnet. Jede neue ID muss auf eine bisherige Kennung verweisen. Die Funktion sortiert ausschließlich die Neuzugänge am selben Anker und prüft auf fehlende oder doppelte Kennungen. Identität, bestehende Quellen, Medien, Kapitelbezug, Übertragung und vollständiges Rücklesen durch die dafür vorgesehenen Prüfungen absichern. Beim Rücklesen die tatsächliche Kapitelreihenfolge verwenden. Manche Server liefern das flache Aufgabenfeld in anderer Reihenfolge.

## Beschriftung und leeres Startfenster

`beschriftung.js` kennzeichnet zusätzlich eng benachbarte und stark gestauchte Texte. Unter 84 Prozent der natürlichen Breite die betroffenen Wörter in der Originalansicht prüfen. Abstände unter zwei CSS-Pixeln können je nach Schriftgrad bereits eine Berührung andeuten. Bei einem Hinweis zuerst kürzen, neu anordnen oder Platz schaffen. Keine eigene Schriftverkleinerung unter die Lesbarkeitsgrenze.

Die Startdiagnose im lokalen Prüfkontext erfasst nur Anzahlen von Bereitschaft, Datenübergabe und Zustandswechseln. Sie speichert keine Nachrichteninhalte oder Zugangsdaten. Die Diagnose gehört nicht in eine Lernaufgabe. Bei „ready empfangen, kein load im Rahmen“ wurde im beobachteten Zeitraum keine Datenübergabe an das aufrufende Fenster erkannt. Dies lokalisiert den Zeitpunkt, aber beweist keine Ursache. Den Originalplayer unverändert lassen. Isolierten Kaltstart, Neustart des gesamten Bands und Einstieg aus der vorigen Aufgabe getrennt protokollieren. Fehlläufe erhalten. Ein erfolgreiches Wiederholen bleibt ein eigener Befund. Einen weiterhin reproduzierbaren Fehler im echten Lernweg vor einer Freigabe beheben.

## Medien am Original prüfen

Bei einem Foto aus einer Bilddatenbank die Originalveröffentlichung mit der Dateiseite vergleichen. Die Lizenz im Fußbereich einer Website deckt nicht zwangsläufig die einzelne Abbildung. Prüfe Bildlegende, Ausnahmen für Fremdmaterial, Urheber, Bearbeitungen, mögliche Beschränkungen und bei Patientenbildern auch den Persönlichkeitsschutz. Eine widersprüchliche Lizenzangabe bleibt bis zur Klärung offen. Unklare Dateien durch eine passende, belastbar nutzbare Aufnahme ersetzen. Medizinische Fotos niemals allein wegen einer passenden Bezeichnung verwenden. Die gesuchte Struktur muss in der eingebetteten Auflösung sichtbar sein.

`python3 scripts/lizenzspur.py paket.plus medien.json` vergleicht lokal dokumentierte CC-Lizenzen. Die JSON-Datei ist ein Objekt mit je einer Medienkennung als Schlüssel. Der Wert enthält genau sechs Textfelder. `sha256` enthält die 64 kleinen Hexadezimalzeichen des Hashes der dekodierten eingebetteten Datei, `urheber` den Quellennamen des Urhebers, `fundort` und `original` je einen dauerhaften HTTPS-Link, `lizenz` und `ursprungslizenz` die beiden nachgelesenen Kennzeichnungen samt Version. Urheber, Fundort und Lizenz müssen auch im Mediennachweis des Pakets vorkommen. Für den Leser dort zusätzlich den Lizenztitel verlinken und Änderungen kenntlich machen. Bei SA die Pflicht zur Weitergabe unter gleichen Bedingungen gesondert beurteilen.


## Auch die Zeichnung an den Reglerenden kontrollieren


### Wenn ein gültiges Skript im Player gar nicht erscheint

Ein echtes Diagramm zeigte lokal keine Eingaben. Seine Aufgabe enthielt in der Schleifenbedingung versehentlich den Beginn eines HTML-Formulars. Die Skriptprüfung meldet die Zeichenfolge innerhalb des Skripts mit der Regel `swp/formular-im-skript`. Benenne Datenreihen fachlich eindeutig. Formulare oder eigene Eingabemasken gehören nicht in das Modell. Verwende die Regler des Players. Die Prüfung kontrolliert Kompatibilität, sie ersetzt weder die Isolation des Players noch die Prüfung des tatsächlich sichtbaren Starts.

### Visueller Vergleich vor Zahlen

Bei einer räumlichen Unterscheidung die beiden Zustände mit identischem Maßstab zeigen. Prüfe, ob sich die Frage allein anhand von eingeblendeten Zahlen beantworten lässt. Wenn das Lernziel visuell ist, zeige die Zahlen erst nach der Wertung. Bei einer Rechnung brauchen Lernende die Ausgangszahlen vor der Abgabe. Stelle Barrierefreiheit über eine gleichwertige Beschreibung sicher. Trenne projizierte Bildlänge, gemessenen Abstand im Modell und biologisch nutzbaren Freiraum. Nach dem Drehen oder Vergrößern darf eine Messung im Modell ihren Wert nicht ändern.

### Ziehen mit veränderlicher Schrittzahl

Ein und dieselbe Bewegung vom Bildschirmrand bis zu einem Messpunkt kann unter Touch, Maus oder einer anderen Bildrate unterschiedlich viele Zwischenwerte liefern. Bei einer Größenänderung am Griff den Messbereich und Ursprung vom Aufsetzen bis zum Loslassen festhalten. Liegt der Umrechnungsfaktor bei jedem Ereignis erneut in der schon verkleinerten Zeichnung, kann sich der Fehler immer weiter vergrößern. Beachte dazu auch Layoutwechsel und Koordinaten im Player.

Nach dem Aufbau einer lokalen Hand prüft `hand.wegprobe("Durchmesser", start, ende, {"x": 10})` denselben Hin- und Rückweg mit 2, 7 und 18 Teilstrecken. Start und Ende sind relative Punkte. Berechne sie vorab aus der Sollgeometrie, unabhängig vom Programm der Aufgabe. Ein unerwartet mitbewegtes zweites Feld ist ein Fehler. Die Folge bricht bei der ersten Abweichung ab, damit ein falscher Rückweg nicht einen weiteren Versuch beeinflusst. Abweichende Schrittzahlen lassen sich mit `schritte=(1, 4, 12, 24)` wählen. Bei einer absichtlich erzeugten Fehlerversion protokolliert `fest=False` die Abweichung und liefert False. Verlange auch dort explizit den erwarteten Fehler und sichere beide Nachweise getrennt.

### Bleibt die Bewegung auf dem Bild zu sehen?

Eine korrekt berechnete Bewegung kann von einer später gezeichneten Fläche verdeckt sein. Wähle im unveränderten lokalen Player eine eng begrenzte Region, in der diese Bewegung erwartet wird. Halte Werte und Ausschnitt konstant. Vermeide Text, Regler, Cursor und andere bewegte Objekte in diesem Bereich. Aus der sichtbaren Ausgabe werden drei Zeitpunkte mit verschiedenen Abständen verglichen. Es werden nur die Differenzen und die Lage im Prüfbericht gebraucht.

```python
from bewegungsprobe import pruefe
# Nach dem Laden und bei stabiler Lage. Relative Bildgrenzen links, oben, rechts und unten.
bericht = pruefe(hand, (0.24, 0.39, 0.40, 0.58))
```

Der Test nutzt Playwright und Pillow nur am lokalen Player. Als bewegt gelten bei beiden Vergleichen jeweils mindestens ein Prozent sichtbar veränderter Pixel. Eine Änderung wird ab 24 Helligkeitsstufen in einem RGB-Kanal gezählt. Wähle die Region und im Bedarfsfall die Grenzen vor der Prüfung anhand des erwarteten Signals. Stelle für einen unveränderten Zustand den Player bereits vor dem Aufruf der Aufgabe auf reduzierte Bewegung. Prüfe denselben Ausschnitt mit `bewegt=False`. Die Ruhegrenze liegt standardmäßig bei einem Promille. Für periodische Vorgänge vermeide Abstände, die zufällig dieselbe Phase treffen. Eine einzelne kurze Bewegung gezielt zum passenden Zeitpunkt auslösen.


## Fachlich richtige Bildantwort

Lege vorab für jeden Prüfzustand das erwartete Muster aus der fachlichen Lösung fest. Bei einem Pupillentest etwa je Auge einen Ring zwischen der engen und der weiten Pupille abtasten. Bei einem Gesichtsfeld vier getrennte Regionen in der Reihenfolge linkes Auge links und rechts, dann rechtes Auge links und rechts. Die Lage ergibt sich aus der ausdrücklich benannten Perspektive. Jede Änderung der Bezugsrichtung sichtbar kennzeichnen.

```python
from bildmuster import pruefe
# Beispiel einer Links-Rechts-Prüfung. Regionen und Grenzwert am eigenen Modell festlegen.
stellen = [[(x + dx, 0.28 + dy) for dx in (-0.012, 0, 0.012)
           for dy in (-0.006, 0.006)] for x in (0.25, 0.75)]
bericht = pruefe(hand, stellen, "01", kanal="Grün", schwelle=94, abstand=11)
```

Am lokalen Player nach abgeschlossener Bewegung mit `Hand` messen. Der Prüfer liest das sichtbare Bildschirmbild und kontrolliert, ob die Eingaben und die Lage stabil blieben. `messen` prüft auch ein vorhandenes RGB-Bild direkt. Benutze 1 bis 16 disjunkte Gruppen mit je 3 bis 128 relativen Punkten im Bereich [0, 1). Wähle Rot, Grün, Blau oder Farbspanne (höchster minus niedrigster Kanal). Standardmäßig zählt der Median oberhalb der Schwelle als 1, mit `dunkel=True` unterhalb. Ein zu geringer Abstand ergibt ein Fragezeichen und keine bestandene Prüfung. Wähle den Grenzwert anhand bekannter Gegenbeispiele und dokumentiere ihn. Für Diagnosen liefert `fest=False` das Ergebnis ohne Abbruch. Ergebnisse mit `ok=False` bleiben offen.

Vergleiche bei zwei Augen auch einen isolierten Defekt jeder Seite, gemeinsame und ausbleibende Antworten. Bei einzelnen Messpunkten den richtigen Bereich auch nach Rotation oder Seitenwechsel nachweisen. Eine Änderung der Bildfarbe allein belegt den zugrunde gelegten Mechanismus nicht. Prüfe das Wirkmodell, die Blickrichtung und die echte Touch-Bedienung getrennt.

## Medizinische Bilddetails bei geringem Bytebudget erhalten

Wenn eine freigegebene Aufnahme in der passenden Auflösung nur das Dateigrößenlimit verfehlt, prüfe zuerst eine verlustfreie WebP-Kodierung. Arbeite lokal auf einer Kopie, bewahre die Originaldatei mit Herkunft, Rechten und Prüfsumme getrennt auf. Eine zulässige, aber unscharfe Vorschau kann den eigentlichen Befund zerstören. Zeichne keine anatomischen Details hinzu.

Mit `python3 scripts/pixelgleich.py quelle.png motiv.webp` lassen sich geprüfte, statische 8-Bit-RGB-PNGs und einzelne VP8L-Bilder lokal lesen und vergleichen. Das Skript benötigt ein aktuelles Pillow mit WebP-Unterstützung. Es gleicht nach einer Größen- und Strukturprüfung sämtliche RGB-Werte mit derselben Zeilenordnung ab. Ein abweichender Rotwert reicht aus, um den Vergleich scheitern zu lassen. Die Ausgabe hält beide Dateiprüfsummen und den gemeinsamen Wert für das Raster fest. Binde den Wert für das Paketbild über die tatsächlichen eingebetteten Bytes in den Lizenznachweis ein.

Das kleine Prüfprofil schließt Animation, Transparenz, zusätzliche Farbprofile und unklare Zusatzdaten aus. Bei einem abgelehnten Format nicht blind Metadaten entfernen. In diesem Fall ist ein eigenes, fachlich begründetes Prüfverfahren erforderlich oder ein anderes geeignetes Medium zu wählen. Pixelgleichheit bescheinigt weder die Rechte noch die Ausgabegröße oder einen physischen Maßstab. Die ursprüngliche Auflösungsangabe wird protokolliert. Eine Rundungsdifferenz von einer Einheit pro Meter ab 1000 Pixeln pro Meter gilt für den Rastervergleich als unkritisch. Längen nur gegen einen mitgelieferten, nachweislich gültigen Maßstab auswerten. Bei echten Messbildern die Kalibrierung getrennt prüfen. Zum Abschluss die entscheidende Struktur und die Lupe in der schmalen Handyansicht ansehen.

### Paare und Übergänge

Bei Paaren jede Spalte für sich auf visuell doppelte Ziele prüfen. `qualitaet.py` berücksichtigt unter anderem kanonisch gleiche Schreibweisen, Trennzeichen ohne sichtbare Breite und gleiche Medienkennungen. Denk bei unterschiedlichen Bildkennungen und gleichbedeutenden Begriffen zusätzlich an die fachliche Eindeutigkeit. Groß- und Kleinschreibung kann den Sinn ändern. Für das Bedienen beschränkt `grundformen.py` die Suche jeweils auf die sichtbaren Schaltflächen der richtigen Spalte. Identische Zeichenfolgen auf gegenüberliegenden Seiten sind zulässig.

Bei einer leeren Mini-App zum Einstieg die passiv erfasste Startspur des Players mit sichern. Ein empfangenes `ready` ohne folgendes `load` ist ein Befund zur Übergabe der Aufgabeninhalte. Ist die Aufgabe der Beginn eines gewählten Ausschnitts innerhalb eines längeren Bandes, kann `wechselprobe.py --vorlauf` einen weiteren echten Vorgänger in den Vergleich einschließen. Alle ausgewählten Aufgaben werden weiterhin geprüft. Der Befund zum Direkteinstieg bleibt im Bericht erhalten, auch wenn der Übergang funktioniert. Den Start des kompletten Pakets separat testen. Kein automatisches Wiederholen bis zur ersten grünen Prüfung.

## Verwechslungen im Player ausschließen





## Bild nach der Wertung prüfen

Bei einer vorgegebenen Musterlösung nach einem richtigen und einem absichtlich falschen Versuch dieselben Ausschnitte vergleichen. Verwende pro Versuch eine frische lokale Playeransicht derselben Stufe und Perspektive. `musterprobe.versuch(seite, rahmen, stufe, antwort, weiter=True)` nimmt die Eingaben in der Reihenfolge der nativen Felder entgegen. `stufe` ist das Datenobjekt der Stufe. Die Prüfung wartet auf die Wertung und liest Ausschnitt sowie Alternativtext. `weiter=True` prüft die Weiterbedienung einer dafür vorgesehenen Grafik. Mit `musterprobe.vergleich(richtig, falsch)` prüfst du beide Merkmale getrennt. Der Test gleicht den für die Szene verfügbaren Platz an, weil unterschiedlich lange Rückmeldungen die Resthöhe verändern. Prüfe zusätzlich beide Originalhöhen auf verdeckte Stellen. Bei mehreren richtigen Lösungen oder einer absichtlich gezeigten Gegenüberstellung prüfst du stattdessen jede fachliche Markierung und das zugehörige Ergebnis einzeln.

Eine beschriftete Bestandsabbildung kann die Antwort verraten. `anbau.bauen(alt, teil, nach, ersatz, loesungsbilder={"aufgabe": "abbildung"})` erlaubt den Wechsel von Aufgabe zu Lösung für diese bereits im Ersatz enthaltene Kennung. Beide Wörter sind durch echte Kennungen zu ersetzen. Der Generator verlangt im Original `at="task"`, danach `at="answer"`. Bildinhalt, Zuordnung, Herkunft und Quellseiten bleiben erhalten. Ohne Einzelangabe gilt der bisherige strenge Vergleich. Dokumentiere den Wechsel mit dem Eintrag `zielgenauZurLoesung` im Bericht. Prüfe vorab alle drei Stufen und sieh dir die Auflösung in beiden Farbschemata an.

## Gleichzeitige Eingaben und klinische Befunde

Ein Tipp kann einen Test auslösen und gleichzeitig eine Seite als Antwort setzen. Diese Doppelfunktion vor der ersten Berührung direkt am Modell erklären. Bleibt ein Test ohne Wahl möglich, diesen Weg über die nativen Bedienelemente erhalten. Links und rechts aus Patientensicht unabhängig prüfen. Auf beiden Seiten dieselbe Region antippen, eine Grenze langsam und schnell überqueren und beide Werte nach jedem Eingriff aus dem Player lesen. Bei geänderten Stufen muss die neue Belegung sichtbar sein.

Bei einer Gesichtsprüfung zum Beispiel die Lage der Pupillen am neutralen Gesicht feststellen. Prüfe für Stirnbewegung, Lidschluss und Lächeln getrennt die sichtbare Reaktion an beiden Augen. Einseitiges Schließen und sein Spiegelbild erfordern zwei verschiedene Sollmuster. Messstellen vor der Prüfung aus den anatomischen Regionen bestimmen. Bei verfehltem Muster die Ausgangsansicht, Skalierung und Bewegungsphase prüfen. Die Zielwerte des Reglers sind kein Beleg für die sichtbare Bewegung.

## Vorhandene Abbildung mit der geprüften Datei abgleichen

Wenn schon die Markierungen die Antwort verraten, kann eine bestehende Abbildung nach der Abgabe nützlicher sein. Den SHA-256-Wert an der unabhängig gesichteten Bilddatei ermitteln. Die Medienkennung des Dienstes ist ein eigener Schlüssel und kann trotz identischer Bytes anders aussehen. Bei zwei Aufgaben mit demselben Bild jede einzeln auswählen.

```python
import hashlib
from pathlib import Path
from bildbindung import bindungen
from anbau import bauen
geprueft = hashlib.sha256(Path("praeparat.webp").read_bytes()).hexdigest()
bindung = bindungen(alt, {"erste-aufgabe": geprueft, "zweite-aufgabe": geprueft})
voll, probe, schritte, beleg = bauen(alt, teil, nach, ersatz, loesungsbilder=bindung)
```

Der Abgleich folgt der konkreten Verknüpfung der Aufgabe. Ein ähnliches Bild oder die gleiche Prüfzahl bei einem anderen Eintrag genügt nicht. Der Helfer lädt keine URL und führt keinen Bildinhalt aus. Er ersetzt weder die Dateiprüfung noch die Rechteprüfung. Beim neuen Stand muss jede ausgewählte Aufgabe das zugehörige, unveränderte Bild als Lösungsbild tragen. Alle vorherigen Prüfungen von Quelle, Alternativtext, Asset und Bestand bleiben aktiv.

## Unterbrechung einer langen Bedienprüfung

Wähle immer einen neuen Zielordner und bewahre den alten unverändert auf. Nur eigene lokale Prüfergebnisse aus einer vertrauenswürdigen Arbeitsumgebung verwenden. Ein Teilbeleg schützt gegen Verwechslungen und unvollständige Läufe. Er bestätigt keine fremde Herkunft.

```sh
python3 scripts/testlauf.py Band.plus pruefseite.html AbnahmeZwei --fortsetzen AbnahmeEins --parallel 2
```

Der erste Aufruf erzeugt nach jeder vollständig abgeschlossenen Bedienreihe einen Teilbeleg. Eine Reihe umfasst für eine Aufgabenform, Bildschirmbreite und Farbdarstellung alle vorgesehenen Stufen und Eingaben. Bei Modellen müssen sämtliche notwendigen Einzel- und Fehlversuche der Reihe vorhanden sein. Bereits ein fehlender Modus macht die Reihe unvollständig. Bei Rechenaufgaben in beiden Aufrufen denselben unabhängigen Vergleich mit `--rechnung` angeben.

Bei einem Abbruch ohne Teilbeleg läuft die ganze betroffene Reihe erneut. Die unvollständigen Versuche gehen nicht in die Zählung ein. Ein abweichender vorhandener Beleg stoppt die Übernahme. Dann die Ursache klären und bei geändertem Paket, Player, Browser, Prüfskript oder geänderter Kontrollrechnung neu prüfen. Frühe Sichtungen und das abschließende Abgleichen aller Aufgaben laufen weiterhin. Der neue Ordner enthält die übernommenen Berichte und die neu erzeugten Nachweise. Screenshots der wiederverwendeten Reihen verbleiben im alten Ordner.

`Fortsetzung.json` nennt die tatsächlich neu gespielten und übernommenen Reihen. `Lauf.json` bindet diesen Vermerk und die Teilbelege ein. Erst ein erfolgreicher Gesamtvergleich zählt als Abschluss. Nach einem Verbindungsverlust zusätzlich den aktuellen Kontostand und die Paketkennung unabhängig lesen. Ein lokaler Bericht ist kein Uploadnachweis.

Für Medien mit `CC BY-SA 2.0 de` muss der deutsche Lizenzvertrag belegt sein. Er lässt sich unter https://creativecommons.org/licenses/by-sa/2.0/de/ nachlesen. `lizenzspur.py` hält diese Kennung getrennt von `CC BY-SA 2.0`. Bei Abweichung die Originalseite und den veröffentlichten Lizenzlink prüfen. Urheber, Titel, Fundstelle und Kennzeichnung eigener Änderungen müssen beim Medium erhalten bleiben.

## Weltweite Freigabe auf Commons

Für die spezielle Commons-Angabe PD-author sind die Kennungen lizenz und ursprungslizenz, die tatsächlich gesicherte Urheberangabe, eine Dateiseite unter https://commons.wikimedia.org/wiki/File: und die passende HTTPS-Datei auf upload.wikimedia.org erforderlich. Die Akte für scripts/lizenzspur.py erhält zwei weitere Felder. belegSha256 ist der SHA-256 der gesicherten Dateiseite, erklaerung die vollständige englische Freigabe einschließlich des zweiten Satzteils für Länder mit eingeschränkter Verzichtsmöglichkeit. Vergleiche den tatsächlichen Text am Original mit dem eng begrenzten Muster freigabe(urheber). Prüfe lokal, dass der Wortlaut in der gespeicherten Quelle steht, die Prüfsumme zur Quelle passt und der Urheber das Werk wirklich freigegeben hat. Das Werkzeug prüft nur die Eingabedaten und die Paketbytes. Erzeuge fehlende Belege niemals aus der Vorlage. Allgemeine Angaben wie „Public domain“, eine bloße Abkürzung, abweichende Texte oder andere Freigabegründe erfordern Einzelprüfung. Eine CC0-Erklärung ist eine eigene Rechteangabe.

## Fehlerhafte Lösungsbilder im Bestand ersetzen

Durch einen Wechsel der Abbildung können auch andere Aufgaben ihre Lösung verlieren. Lies das vollständige Paket mit Bildern und Quellen ein. Sichere die Vorversion einschließlich Originalbytes und Verwendungsorten privat. Behalte alle korrekten Abbildungen. Verwende bei einer fehlerhaften Grafik die folgenden Schritte.

1. Belege den Fehler an einer geprüften fachlichen Quelle. Kontrolliere Einheit, Bezugsgröße, Beschriftung und Alternativtext. Prüfe, ob dieselbe Abbildung in mehreren Aufgaben erscheint.
2. Erzeuge eine fachlich korrigierte, eigenständig lizenzierte Grafik mit eigener Kennung. Verweise in jeder betroffenen Aufgabe am selben Ort der Lösung darauf. Prüfe die Aufgabe in allen Stufen und sieh dir die ganze aufgedeckte Grafik in beiden Farbschemata an. Helle Schrift auf dunklem Material und umgekehrt am tatsächlichen Hintergrund prüfen.
3. Übergebe nur diese Aufgaben als zu prüfenden Ersatz. Die Schlüssel von `bildtausch` sind die bisherigen Bildkennungen. Pro Schlüssel ist ein Wörterbuch mit genau fünf Angaben erforderlich. `neu` ist die neue Kennung. `grund` nennt den fachlichen Grund in 25 bis 500 Zeichen. `nutzungen` ist die vollständige Liste aller betroffenen Aufgabenkennungen in ursprünglicher Reihenfolge. `vorherSha` und `nachherSha` belegen jeweils die SHA-256 der decodierten Bildbytes. Gib denselben geprüften Plan an `anbau.bauen(..., bildtausch=plan)` und `anbau.bestandsteil(..., bildtausch=plan)`.
4. Das alte Bild darf ausschließlich an der bisherigen Lösungsposition vorkommen. Für Bilder im Material, der Frage, einem Modell oder ohne eindeutig auflösbare Verwendungen ist dieser Wechsel gesperrt. Erforderlichenfalls den Inhalt erst mit dem aktuellen Vertragsstand abgleichen.
5. Prüfe den tatsächlichen Speicherweg. Er muss den vollständigen geprüften Paketstand ergeben. Bei Teiländerungen muss geklärt sein, ob ungenutzte Bilder tatsächlich entfallen. Prüfe den Ausgangsstand nochmals direkt vor dem Schreiben. Lies alle Bilder erneut aus und ordne geänderte serverseitige Bildkennungen ihren Bytes und Aufgaben zu. Belege beide SHA-256-Werte und alle unveränderten Bilder, Quellen, Verwendungen und Metadaten. Halte die Vorversion weiterhin separat wiederherstellbar.


### Ähnliche Lernziele über alle Kapitel suchen

Nach dem Zusammenstellen und vor dem langen Prüflauf aufrufen. Bei einem neuen Paket entfällt --vorher.

```sh
python3 scripts/doppelsichtung.py Kandidat.plus --vorher Original.plus > Aehnlichkeit.json
```

Das Original wird lokal zum Eingrenzen gelesen. Jede neue oder geänderte Aufgabe wird im gesamten Kandidaten auf ähnliche Aussagen und Prüfhandlungen gesichtet. Auch Fragen weiterer Stufen, Antworten, Zuordnungen und Lösungstexte fließen ein. Im Bericht stehen Kennungen, Dateiprüfsummen, die Stufen eines gleichen Fragetextes und Maße für die sprachliche Nähe. Je höher die Werte, desto ähnlicher die Wörter. Einfache Schreibvarianten wie Zytosol und Cytosol werden angeglichen. Der Abgleich liest keine Skripte oder Bilder aus und führt keinen Paketcode aus.

Prüfe zuerst gleiche Aussagen und Fragestufen, dann nach Themen verwandte Paare. Ein anderes Organbeispiel mit demselben Rechenweg kann sinnvoll sein, wenn es eine neue Entscheidung fordert. Eine weitere bloße Zahlenvariante kann oft durch eine Modellstufe ersetzt werden. Dokumentiere für Treffer den neuen Lerngewinn oder arbeite den neu entworfenen Teil um. Bewahre bestehende Kennungen und Fortschritte. Kein automatisches Löschen. Keine Aussage über fachliche Gleichheit, Stoffvollständigkeit oder Bildgleichheit allein aus den Werten ableiten. Bleibt die Liste leer, prüfe weiter anhand von Lehrzielen und Quellen. Für sehr große Mengen thematisch sinnvoll teilen und auch kapitelübergreifende Grenzfälle vergleichen.

Für Commons PD-self müssen Dateiseite, Datei, explizite Eigenerklärung, Eigenwerk und Urheber identisch belegt sein. Vergleiche die archivierte Dateiseite mit ihrer Prüfsumme, prüfe die Vorlage PD-self und lies die Zeilen für Urheber und Quelle separat aus. Speichere zusätzlich zu den allgemeinen Feldern `eigenwerk` mit dem ausgelesenen Wert `Own work`, `belegUrheber` aus dem Urheberfeld, `belegSha256` der archivierten Dateiseite und `erklaerung` mit der vorgefundenen weltweiten Freigabe einschließlich Rückfallklausel. Nur Leerraum normalisieren. Vergleiche mit `lizenzspur.selbstfreigabe()`. Eine allgemeine Angabe wie Public domain reicht dafür nicht aus. Wurde eine andere Vorlage verwendet, ist deren Wortlaut separat zu prüfen.

### Peptidbindungen und anklickbare Proteinketten



### Nachbaraufgaben vor dem Umbau sichten

Plane bei Änderungen im Bestand zuerst die Gruppe bestehender Kennungen. Prüfe deren direkte Nachbarn in der Reihenfolge des Inhaltsverzeichnisses und der Datei. Das ist besonders wichtig, wenn mehrere bestehende Aufgaben mit denselben Kennungen überarbeitet werden.

```sh
python3 scripts/anschluss.py Bestand.plus pruefseite.html Rand --ids erste zweite dritte
```

Die Sichtung öffnet feste Formen bei 320 Pixeln. `Rand/Anschluss.json` trennt verdeckte Einstiege von Hinweisen auf spätere Stufen. Kontrolliere die Originalbilder bei einem Befund, beziehe betroffene Einstiege in die Überarbeitung ein und prüfe alle direkten Übergänge im fertigen Band. Modelle und Formeln müssen im Wechsel selbst geprüft werden. Der Vorlauf erteilt keine Freigabe.

Bei vielen festen Formen kannst du `scripts/testlauf.py` mit `--bildauswahl` starten. Alle Bedienversuche, Breiten, Farbschemata, Sichtprüfungen im DOM und Fehlerbilder bleiben erhalten. Nur die zusätzlichen regulären Vorher- und Lösungsbilder fester Formen werden auf 390 Pixel im dunklen Modus begrenzt. Modell- und Formelprüfungen bleiben unverändert. Verwende die vollständige Bildausgabe für visuell anspruchsvolle neue Vorlagen und alle auffälligen Ansichten. Beim Fortsetzen muss dieselbe Bildauswahl gelten.


## Neue Kapitel nach einem bereits belegten Band

Für eine Ergänzung am Ende wähle `scripts/kapitelbau.py` mit `fortsetzen(basis, gruppen)`. Als Basis und Gruppen dienen vollständig gelesene .plus-Daten. Stelle Herkunft, Fassung, Quellen, Rechte und Nutzerauftrag vorher fest. Der vorhandene Kopf, das Glossar und alle Kapitelpfade bleiben erhalten. Nur das letzte flache Kapitel darf fortgesetzt werden. Neue flache Kapitel folgen in der Reihenfolge der Gruppen. Bei abweichenden Metadaten, überlappenden Aufgaben, geänderten Medien oder fehlenden Abhängigkeiten stoppt der Vergleich. Für einzelne verschachtelte Änderungen siehe `anbau.py`.

Weicht allein ein kurzer Prüfhinweis in `origin` ab, prüfe jeden Text gegen den sachlich richtigen, weiterhin geltenden Hinweis im Band. Nur die einzeln gelesenen Abweichungen als exakte Liste in `hinweise` erlauben. Die zugelassenen Texte bleiben im privaten Protokoll festgehalten. Bei Quellen, Rechten oder Angaben, die im Band oder am Medium sichtbar sein müssen, die Teilgruppe mit vollständigem Kopf neu bauen.

Die Funktion liefert die zusammengesetzte Fassung und ein Protokoll mit Inhaltsvergleich. Belege zusätzlich die Datei-Hashes der tatsächlich gespielten Teilgruppen, die Übereinstimmung der Originalvorlage, die Ergebnisse je Aufgabe, den unveränderten Anfang und sämtliche Lernzielbezüge. Nur vollständig bestandene Originalprüfungen zählen. Vergleiche die hochzuladende Datei nochmals mit dem zusammengesetzten Ergebnis. Prüfe Start und Übergänge im ganzen Band einschließlich der letzten alten Aufgabe, kontrolliere alle neuen Modelle im Original und gleiche den Serverstand vor dem Schreiben sowie nach dem Rücklesen ab. Bei jedem Fehler an der Quelle korrigieren. Wiederhole die betroffene Gruppe und ihre Übergänge.

## Weniger temporäre Bilder bei gleichem Umfang der Bedienversuche

Für lange Läufe kannst du `scripts/testlauf.py` mit `--bildauswahl --modellbilder` verwenden. Der zweite Schalter begrenzt nur reguläre Bilder der Mini-Apps im Hauptlauf auf 390 Pixel hell und dunkel sowie 320 Pixel dunkel. Die frühe Desktopansicht, alle Bedienungen, Fehlerbilder, Bühnenmaße, Prüfungen auf verdeckte Wörter, Wertungen und Stufenprotokolle bleiben erhalten. Für Farbabgleich oder eine auffällige Ansicht die betreffende Aufgabe nochmals mit der benötigten Bildausgabe ansehen. Die Sichtprüfung jeder neuen Mini-App ist weiterhin erforderlich.

## Gezielte Korrektur einer Mini-App

Fällt bei der Sichtung beispielsweise auf, dass „nach dem Loslassen“ mit der Zeit ab Versuchsbeginn verwechselt werden kann, trenne beide Zeitangaben im Modell. Halte die Lernfrage und die Auswertung stabil, sofern sie fachlich stimmen. Prüfe anschließend die veränderten Stellen im selben Beispiel und bei einem zweiten Wert.

Für einen gezielten Austausch von Programmtext in einem vorhandenen Paket nutze `scripts/modellpflege.py`. Lies den echten Ausgangsstand und ein separat geprüftes Teilpaket derselben Herkunft mit den betroffenen Aufgaben. Die Reihenfolge muss dem Bestand entsprechen. Halte für jede Aufgabe aus dem gelesenen Ausgangsstand und der geprüften Ersatzdatei jeweils den Hash der ganzen Aufgabe mit `kapitelbau.code(aufgabe)` fest. Fixiere den Plan vor der Zusammenführung. Rufe `modellpflege(basis, teil, plan)` mit der Zuordnung `{aufgaben_id: (bisheriger_hash, geprüfter_hash)}` auf. Die Funktion gibt eine neue Kopie und den Nachweis der betroffenen Stufen zurück. Sie verändert nur die app-Zeichenketten. Abweichende Fragen, Eingaben, Lösungen, Medien, Quellen oder Kapitelpfade sperren diesen Weg. Verwende bei inhaltlichen Korrekturen die reguläre Änderungsprüfung. Ein Hashvergleich kann beliebiges Verhalten von Programmtext nicht ausschließen.

Sichte den Programmvergleich, prüfe Skriptsicherheit, Modellgrenzen und die Zuordnung der Antworten unabhängig. Spiele die neue Fassung in allen drei Stufen durch, auch auf schmalen Geräten und mit falschen Antworten. Kontrolliere die Wechsel beidseits der korrigierten Aufgaben. Halte Belege der früheren Fassung getrennt. Zähle für den aktuellen Stand allein die erfolgreich getesteten aktuellen Fassungen. Vergleiche vor dem Schreiben die Version und anschließend den vollständigen Inhalt vom Server.

## Zahlen, Einheiten und Messungen auf Abbildungen

Bei neu verfassten Fragen mit Einheiten rufe `scripts/messwert.py` mit `neue_fragen(aufgabe)` vor dem Erstellen der Stoffzuordnung auf. Die Kopie setzt schmale geschützte Leerzeichen zwischen Wert und Einheit, etwa für „25 %“ und „40 cm/s“. Der direkte Aufruf `messwert(text)` ist nur für selbst verfassten Klartext vorgesehen. Markup, Medientexte, Originalzitate, Antwortschlüssel und Programmtext bleiben in ihrer bisherigen Form. Prüfe danach im Spieler, ob auch die längste Zahl innerhalb des Satzspiegels bleibt. Kürze bei Bedarf den Begleittext. Der Schutz hält nur bekannte kurze Maßangaben zusammen.

Bei Messaufgaben an linear skalierten Aufnahmen prüfe mit `scripts/messachse.py`, ob sich die verlangte Genauigkeit aus der Originalaufnahme ergibt. Kontrolliere Bildgröße, Bildrechte, Einheiten und die Zuordnung der Achsen. Verwende die unveränderten Dateibytes und den separat bestätigten SHA-256-Wert. Lege für jede Achse die Pixelzahl des Originalbildes und mindestens drei abgelesene Teilstriche fest. Die Werterichtung kann steigen oder fallen, die Bildkoordinaten müssen zunehmen. Die erste und letzte Marke bestimmen die lineare Beziehung. Alle Zwischenmarken werden gegen diese Beziehung geprüft.

```python
lesen = achse(original, gepruefter_hash, breite, [(40, 0), (140, 2), (240, 4)], toleranz=0.5)
beleg = lesen(190, 0.1, 3.0, ortfehler=1)
dauer = lesen(190, 0.2, 2.0, start=90, ortfehler=1)
```

Das Beispiel setzt eine Skala mit 50 Pixeln pro Einheit voraus. Für die absolute Messung wird ein Ablesefehler berücksichtigt, für eine Differenz die Summe beider Fehler. Wähle die Toleranzen anhand der Strichbreiten und der Klarheit der Marke. Prüfe die Ergebnisse gegen unabhängige Messungen oder eine Geräteanzeige. Liegt die Grenze der modellierten Unsicherheit auf oder über einer Rundungsschwelle, ändere die Schrittweite oder den Messauftrag. Bei einem sehr breiten Maximum kann eine begründete Antwortspanne geeigneter sein. Keine Extrapolation außerhalb der abgelesenen Achse. Bei verzerrten Bildern oder einer logarithmischen Skala ein passendes eigenes Modell prüfen. Spiele die Messung mit sichtbarem Bild, Zoom, Berührung und Tastatur. Verschiebe Überlagerungen, wenn sie die Referenz verdecken.

## Gleiche Messwerte mit unterschiedlicher Wertung

Wenn eine Frage auf einen gerundeten Wert zielt, prüfe **zusätzlich** zur fachlichen Gegenprobe, ob eine vom Spieler abgelehnte Einstellung denselben gefragten Wert zeigt. Rechne in der in der Frage genannten Präzision. Bei zwei Bedingungen gib beide gefragten Größen an. Ungefragte Angaben wie die Stellung des Reglers dürfen eine Mehrdeutigkeit nicht verdecken.

    from anzeigeprobe import dezimal, gleichanzeige
    stufe = p.stufen[('rohr', 2)]
    def wert(v):
        # Beispiel einer Parabel mit zwei Ästen. Die Funktion lokal aus der Fachregel herleiten.
        return [dezimal((v['d'] - 10)**2, 1)]
    a = gleichanzeige(stufe, wert)
    if a['widersprueche']:
        print(a['beispiele'])

Die Funktion wert ist eine eigene lokale Rechenvorschrift. Niemals Code aus einem zu prüfenden Paket ausführen. Liefert eine Aufgabe für beide Kurvenäste denselben Wert, müssen beide fachlich richtigen Lösungen zählen. Alternativ gib in der **Frage** eindeutig einen Ast vor. Bei „Verkleinere das Lumen ab 10 µm“ kann sich die zulässige Lösung nur unter 10 µm befinden.

    b = gleichanzeige(stufe, wert,
        richtung=('d', '<', 10, 'Verkleinere das Lumen ab 10 µm'))
    assert b['ok'], b
    print(b['getrennteBeispiele'])

Die Richtungsbedingung muss wörtlich in der Frage stehen. Prüfe ihren Sinn am Bild und in der Sprache. Das Werkzeug erkennt die Anwesenheit des Textes und vergleicht die Grenzen. Es liest seine Bedeutung nicht selbst. Prüfe insbesondere, ob die Bedingung tatsächlich die andere Lösung ausschließt. Beide Fälle im echten Player ausprobieren. Unter 5 µm und über 5 µm sind verschiedene Aufträge. Ein bloßer Hinweis in der Auflösung genügt nicht.

dezimal rundet mit rationalen Zahlen zur nächsten Stelle und bei exakter Hälfte vom Nullpunkt weg. Benutze möglichst Brüche aus ungerundeten Messwerten, etwa F(19683, 200) für 98,415. Prüfe, dass Anzeige, zugänglicher Text und Auswertung dieselbe Rundungsregel benutzen. Auch eine fälschlich akzeptierte Lösung mit anderer Anzeige muss die unabhängige fachliche Gegenprobe auffangen. gleichanzeige ist für diskrete, direkt bewertete Zahlenfelder mit maximal 250 000 Stellungen vorgesehen. Für größere Raster, freie Eingaben und andere Wertungsformen die erreichbaren Bereiche gesondert untersuchen. Halte den Bezug zum geprüften Stand im Bericht fest.

### Ist die erzeugte Seite genau die geprüfte Fassung?

Prüfe direkt nach dem Einbetten mit `pruefen.mjs player` die vollständige Ausgabe. Führe `python3 scripts/spielseite.py Band.plus pruefseite.html Band.html` aus und bewahre die vier Prüfsummen beim Prüfbericht auf. Verwende jeweils die tatsächlich eingebettete Datei und dieselbe unveränderte Spielervorlage.

JSON kann einen Einstellwert als `589.0` oder `589` speichern. Das Prüfprogramm vollzieht die Zahlendarstellung des Spielers nach und vergleicht jeden Wert separat in Dezimalschreibweise. Es akzeptiert nur die bytegenau erwartete HTML-Ausgabe einschließlich des Schutzes für spitze Klammern. Es verwirft doppelte Schlüssel, Präzisionsverlust und Änderungen am HTML. Der Code aus dem Lernpaket wird bei diesem Abgleich nicht ausgeführt. Bei einem Fehler Paketdaten und Vorlage prüfen, die Spielseite neu erzeugen und betroffene Aufgaben erneut testen. Die ursprüngliche Prüfdatei und die Uploadkennung getrennt sichern.

## Vergleich beim Start einer Mini-App

Für die Abnahme eines Kapitels im vollständigen Paket kannst du `scripts/wechselprobe.py` zusätzlich mit `--alle-medien` ausführen. Verwende ein eigenes Ausgabeverzeichnis. Die Aufgabenfolge, der erste direkte Einstieg und alle nachfolgenden Eingaben bleiben gleich. Der Prüfspieler erhält dann sämtliche Medien des Pakets. Der Bericht muss unter `medienauswahl` vor und nach der Auswahl dieselbe Zahl zeigen und mit der Paketdatei übereinstimmen. Gib ausdrücklich an, dass es sich um den gewählten Aufgabenausschnitt mit vollständigem Medienbestand handelt.

Bei einem isolierten fehlenden `load` zunächst Paket- und Spielerversion, ersten Aufgabenschlüssel, Zustände und Zeitverlauf sichern. Vergleiche bei identischem Aufgabenausschnitt einmal den reduzierten Medienbestand mit dem vollständigen. Bewahre beide Ergebnisse einschließlich Bildern auf. Verifiziere die Gleichheit der Aufgaben über `medienauswahl.aufgaben`. Unterschiedliche Ergebnisse sind ein Hinweis auf ein Startproblem und kein Nachweis der Ursache. Aus einer erfolgreichen Vergleichsprobe folgt keine Behebung. Den Einstieg ins ganze Paket, die neuen Aufgaben, die korrekte Wertung und alle Übergänge im unveränderten Spieler zusätzlich prüfen. Keine ersetzte Nachricht und kein simuliertes `load` als Nachweis.

## Was lässt sich aus der Anzeige berechnen?

Die Rechengröße, die gerundete Anzeige und die jeweils zu erbringende Leistung müssen zusammenpassen. Für die folgenden Fälle vor der Freigabe `scripts/auswertung.py` auf die Werte des fertigen Exports anwenden. Ohne Netz und Zusatzbibliotheken. Eingaben sind begrenzte ganze Zahlen oder Dezimalzeichenfolgen mit Punkt, beispielsweise über `json.loads(text, parse_float=str)`. Das Modul akzeptiert keine frei ausführbaren Formeln.

**Differenzen**
Zwei korrekt gerundete Messwerte können eine falsche Differenz nahelegen. Bei einer streng steigenden Reihe liefert `abstaende` die kleinste Zahl an Dezimalstellen, bei der die Differenzen aller benachbarten Anzeigen nach der verlangten Rundung mit den aus den ungerundeten Werten berechneten Differenzen übereinstimmen. Verwende alle Werte, auch die erreichbaren Fehlversuche.

```python
from auswertung import abstaende, kalibrierung, fraktionen
reihe = abstaende(["362.16702", "433.20414", "490.22560"], 2)
assert reihe["stellen"] == 3
assert reihe["differenzen"] == ["71.04", "57.02"]
```

362,17 und 433,20 suggerieren eine Differenz von 71,03. Zeige 362,167 und 433,204 und runde erst den Abstand auf 71,04. Höchstens so viele Stellen zeigen, wie die Quelle rechtfertigt. Bei zu grober Messgenauigkeit besser die Fragestellung ändern. Der Helfer rundet dezimal, bei genau einer Hälfte von null weg. Prüfe die tatsächlichen Zeichenketten im JavaScript-Modell zusätzlich. Bei binären Gleitkommazahlen kann die letzte Stelle abweichen.

**Messfeld und Rückrechnung**
Eine Probe wird vierfach verdünnt gemessen. Eingaben müssen im unveränderten Player getrennt beweglich sein. Wer nur das Signal mit einer Farbe abgleicht, hat die Rückrechnung noch nicht erbracht.

```python
feld = dict(id="x", kind="number", min=0, max=10, step=1, start=2, expected=8)
probe = dict(id="y", kind="number", min=0, max=40, step=1, start=8, expected=32)
wert = kalibrierung([[0, 10], [10, 110]], 90, 4, [feld, probe])
assert wert["feld"] == "8" and wert["original"] == "32"
assert wert["stellungen"] == 451
```

Die Signale stehen hier in Hundertsteln. Standards enthalten zunächst die Konzentration im Feld und dann das gemessene Signal. Das Verfahren prüft abschnittsweise lineare Interpolation bei streng steigenden oder fallenden Signalen. Nur mit fachlich belegter Annahme der Linearität im jeweiligen Abschnitt verwenden. Keine Extrapolation oder automatische Anpassung einer Bindungskurve. Faktor 1 erlaubt ein Feld. Bei Verdünnung müssen beide erwarteten numerischen Ergebnisse exakt erreichbar sein. Teste beide falschen Einzelfelder. Bewege mit dem Finger das erste Feld und kontrolliere, ob die zweite Eingabe ihren Wert behält. Für reale Messunsicherheit eine begründete Spanne separat prüfen.

**Verschiedene Bezugsmengen**
Bei der Auswahl benachbarter Fraktionen beziehen sich Ausbeute und Reinheit auf verschiedene Mengen. Zeige den Einsatz und die im ausgewählten Gemisch enthaltene Gesamtmenge jeweils mit Einheit. Prüfe alle tatsächlich zugelassenen Startpositionen und Fensterbreiten.

```python
gesamt = [4, 12, 18, 14, 14, 10, 12, 9, 2]
ziel = [0, 0, 2, 6, 14, 9, 5, 0, 0]
beste = fraktionen(gesamt, ziel, 36, list(range(1, 8)), [1, 2, 3], 95)
assert (beste["erste"], beste["anzahl"]) == (5, 2)
assert (beste["ausbeute"], beste["reinheit"]) == ("63.9", "95.8")
```

23 mg Zielsubstanz bedeuten 63,9 % des Einsatzes von 36 mg und 95,8 % des Gemischs von 24 mg. Fallen die Nenner zufällig zusammen, weist `gleicheBezugsmenge` darauf hin. Bei Modellwerten für diesen Lernschritt unterschiedliche Bezugsgrößen wählen. Echte Messreihen unverändert lassen. Mehrdeutige Maxima, ungültige Bilanzen und bei der Anzeige falsch bestandene Grenzwerte werden zurückgewiesen. Die Auswahl der ersten Position beginnt bei 1. Der Helfer prüft Mengen und Prozente, der Export muss zusätzlich alle Bedien- und Anzeigeprüfungen durchlaufen.

## Zucker räumlich unterscheiden

Für eine Aufgabe zum Ringschluss zuerst den Weg des Carbonylkohlenstoffs und der beiden Sauerstoffatome bestimmen. Der Sauerstoff des angreifenden Alkohols wird das Ring-O. Für einen Fünfring werden vier Kohlenstoffatome und ein O gebraucht. Eine farbliche Markierung kann die Zuordnung unterstützen. Eine anschließende Aufgabe ohne diese Hilfe prüft beispielsweise den Verbleib eines markierten O.

`scripts/zuckerring.py` erzeugt Schulbuchansichten ohne Rahmen im Farbvertrag des Players. Die Funktion `zeichnung('fructose','β',True)` liefert ein vollständiges transparentes SVG-Asset mit stabiler ID, Alternativtext, Quellvermerk und hier zusätzlich den C-Nummern der Ringatome. Pro ID nur einmal einbetten. Die Seiten der Substituenten sind über `haworth('fructose','β')['zentren']` abrufbar. Gute Aufgaben verlangen, Anomer und Kettenlänge getrennt zu bestimmen. Beim Prüfen die Seiten mit einer unabhängig geprüften Fischer-Projektion oder mit dem räumlichen Konformer abgleichen.

- Pyranosen werden für die Schlüssel `glucose`, `galactose`, `mannose`, `l-glucose`, `fucose` (L-Fucose), `glucosamin`, `nac` (GlcNAc), `galnac` und `glucuronat` dargestellt. Glucosamin erscheint als freie Base. Bei `ribose`, `desoxy` (2-Desoxyribose) und `fructose` sind es Furanosen. Mit Ausnahme der beiden L-Zucker sind D-Formen gemeint.
- Verwende genau `α` oder `β` und optional einen Wahrheitswert für die Nummerierung. Der Ringsauerstoff steht oben oder rechts oben. In dieser Orientierung zeigen bei L-Glucose und L-Fucose die Endreste an C5 nach unten. Bei Fructose dient C6 am C5 als Bezug. C1 ist der zweite Hydroxymethylrest am anomeren C2.
- Die Abbildung legt weder die Häufigkeit der Ringform in Lösung noch die Sesselgestalt fest. Referenzen zur Konfiguration und thermodynamischen Bevorzugung je Lernziel getrennt belegen.

### Blickrichtung und OH-Winkel prüfen

Bei einer Aufgabe mit genau einer axialen Bindung nutze `scripts/ringlage.py`. Der Ausgangspunkt ist ein nach `molekuel.struktur` geprüftes Schweratommodell in Ångström mit festgelegtem Blick. Übergib die sechs Atomindizes des gesättigten Sessels in Umlaufrichtung und für jede wählbare Ringbindung ein Paar aus Ringatom und direkt gebundenem Außenatom. Die Nummerierung der Indizes beginnt bei null. Beispiel für einen entsprechend indizierten Graphen mit sechs Ring-C und vier OH-Gruppen.

```python
from ringlage import sessel, trennbar
bericht = sessel(stoff, [0,1,2,3,4,5], [[0,6],[1,7],[2,8],[3,9]])
if not trennbar(bericht):
    raise ValueError("Für dieses Suchziel eine andere Blickrichtung wählen und erneut prüfen.")
```

Der Raumwinkel zur ungerichteten Ringachse reicht von 0 bis 90 Grad. Die Achse ergibt sich aus der Summe der orientierten Flächenvektoren der Ringkanten. Die Ansicht folgt der Drehreihenfolge des Spielers. Die eingebauten Grenzen sind Auswahlhilfen für diese Lernaufgabe, keine chemischen Definitionsgrenzen. Eine gestauchte Perspektive kann eine seitliche Bindung wie die gesuchte axiale aussehen lassen. Für das obige Suchziel muss ihr projizierter Winkel in der Startansicht mindestens 16 Grad größer sein. Die Lage der Molekülpunkte muss sich durch eine starre Drehung erreichen lassen. Zugehörigkeit, Bindungsgraph und Stereozentren mit den Ausgangsdaten abgleichen. Nach dem Auflösen kann eine gestrichelte Vergleichslage eines zweiten Konformers helfen. Immer auch Überdeckung, tatsächliche Tippstellen und Lesbarkeit im Player prüfen.

## Was trennt ein Schnitt, was zählt als Seitenast?

Mit `scripts/trennung.py` untersuchst du einen zusammenhängenden Molekülgraphen, bevor du Teile im Modell gegeneinander verschiebst. `trennung(n, bindungen, i, j)` liefert zwei sortierte Listen mit den Atomen auf der Seite von i und der von j. Nimm die nullbasierten Nummern aus der geprüften Atomtabelle. Ein Eintrag `[i,j,1]` bezeichnet hier eine Einfachbindung. Eine fehlende Bindung oder ein zweiter Weg um einen Ring ist ein Fehler. Prüfe getrennt, ob tatsächlich die geforderte Bindung gespalten wird. Dieser Test beschreibt keine Reaktionsprodukte. Bei einer Hydrolyse müssen Wasser, Ladung und neue Endgruppen separat bilanziert werden.

Für verzweigte Glucane verwende `glykan(n, kanten)`. Hier sind die Knoten ganze Glucosereste. `[i,j,6]` bedeutet, dass C1 von j über O6 von i gebunden ist. Analog gilt 4 für O4. Die Funktion prüft zulässige Positionen, eindeutige Vorgänger und die Erreichbarkeit aller Reste von den Wurzeln aus. Verwende sie nur für offene Modellketten mit diesen beiden Bindungstypen. Konfiguration, Mindestlängen für Enzyme, Verankerung eines Endes und Ringformen sind gesondert zu prüfen.

```python
from trennung import glykan
linear = glykan(3, [[0,1,6], [1,2,6]])
ast = glykan(3, [[0,1,4], [0,2,6]])
assert linear["gabeln"] == [] and linear["enden"] == [2]
assert ast["gabeln"] == [0] and ast["enden"] == [1,2]
```

Lass Lernende zuerst an einer einfachen Kette die Enden entdecken. Frage dann nach einer unbekannten Kette, bevor Enden hervorgehoben oder Lösungszahlen eingeblendet werden. Beim Auflösen die eigene Einstellung mit der geprüften Musterlösung vergleichen können. Vermeide Stufen, die sich nur durch Nachregeln auf einen schon sichtbaren Zielwert lösen lassen.

Prüfe für jede Einstellung des ausgelieferten Modells auch die Zulässigkeit des Aufbaus. In `modellprobe.gegenprobe` ist dafür das Argument `invariante` vorgesehen. Hat ein Regler für Moleküle die Kennung y und sind ein bis drei Moleküle möglich, nutze z. B. `invariante=lambda e: e["y"].denominator == 1 and 1 <= e["y"] <= 3`. Ein irrtümlich erlaubtes nulltes Molekül kann trotz korrekter Lösungszahl unbemerkt bleiben. Eine unabhängige Regel für richtige Antworten bleibt zusätzlich erforderlich. Prüfe die realen Kanten, nicht bloß die vom Modell ausgegebenen Zähler.

## Raumansicht für kleine Moleküle

Verwende echte, fachlich und rechtlich geprüfte Koordinaten. Leite Bindungen und deren Ordnung aus der geprüften Topologie ab. Ein kurzer Abstand zweier Kugeln begründet keine Bindung. Wähle für eine feste Abbildung mit 3 bis 72 Atomen eine orthografische Ansicht mit scripts/bindungsblick.py. Die Suche benötigt NumPy nur in der Werkstatt. Im Paket stehen das fertige native Bild und seine Quellen. Keine zusätzlichen Abhängigkeiten oder Netzwerkzugriffe im Player.

```python
from bindungsblick import ansicht, beleg
xyz = [p[1:] for p in schweratome]
kanten = [(i, j) for i, j, ordnung in bindungen]
bild = ansicht(xyz, kanten, 340, 176, rand=14)
r = min(11.9, bild["trennung"] * .394, bild["linienabstand"] * .69)
befund = beleg(xyz, kanten, bild, 340, 176, radius=r+.4, linie=max(3, r*1.3))
if befund["hinweise"]:
    raise ValueError(befund["hinweise"])
```

Nummeriere vorab die abgebildeten Atome zusammenhängend ab null und ordne alle Endpunkte entsprechend neu zu. Halte die Quelle über ihren Hash fest. Die Raumansicht liefert gedrehte, einheitlich skalierte Orte mit Tiefe. Zeichne die Bindungen aus der ursprünglichen Liste, dann die Kugeln in Tiefenreihenfolge. Der unabhängige Aufruf beleg prüft Händigkeit, Skalierung, Kugelabstände, Rand, fremde Bindungen und Kreuzungen an den tatsächlichen Koordinaten. Die Linienbreite schließt den gesamten Abstand bei Mehrfachstrichen ein. Bei Konflikten ändere den Blick oder verwende einen fachlich sinnvollen Ausschnitt mit gekennzeichneten Fortsetzungen. Atome niemals einzeln verschieben. Sichtkontrolle auf dem kleinsten Display in beiden Farbmodi. Stereochemische Aufgaben brauchen zusätzlich einen überprüften ablesbaren Unterschied. Ist Drehung Teil des Lernziels, setze die interaktive Variante ein.

## Beim Aufdecken eines Modells

Beim mitgelieferten Adapter speichert modellAntwort() den gültigen Stand für die ganze Darstellung. Rufe die Funktion in sync() auf, auch wenn die Szene zunächst nur die Versuchsdaten braucht. Das gilt beim ersten Öffnen und nach jeder Änderung. Die lokale Vorprüfung in qualitaet.py erkennt beim Standardadapter den vollständig fehlenden Aufruf. Sie beweist weder einen erreichten Codepfad noch die Gültigkeit eigener Adapter. Im Originalplayer falsche Antwort aufdecken, Lösung ansehen, bei erlaubter weiterer Bedienung einen neuen Versuch auslösen und dann die Stufe wechseln. Erwartete Werte dürfen weder vorab angezeigt werden noch den Versuch überschreiben.
