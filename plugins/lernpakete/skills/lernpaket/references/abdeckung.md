# Stoffabgleich

Eine Tabelle je Auftrag genügt. Halte sie außerhalb des Lernpakets im privaten Arbeitsbereich. Das Material selbst verbleibt an der zulässigen Quelle. Eine Zeile steht für eine eigenständig überprüfbare Aussage. Pro Aussage können mehrere Belege oder mehrere Aufgaben passen.

| Spalte | Inhalt |
|---|---|
| Quelle | Quelle, Version, Seite oder stabile ID. Bei mehreren Fakten je Karte die Teilfrage ergänzen. |
| Lernziel | Was eine Person unter welchen Bedingungen erklären, messen, unterscheiden oder anwenden können soll |
| Beleg | Fachquelle und konkrete Fundstelle. Widersprüche fachlich klären und die Entscheidung festhalten. |
| Ort | Paket, Vorlesung, Abschnitt, stabile Aufgaben-ID und Stufe |
| Handlung | Was die Person eingibt, einstellt, zeigt oder begründet und welches Ergebnis bewertet wird |
| Stand | offen, Themenbezug, geprüft, begründet außerhalb des Auftrags oder unklar |

## Abgleich in beide Richtungen

1. Kontrolliere, dass jede erwartete Quelle und jede zugehörige Untereinheit vorhanden ist. Bei einem Teildeck können auch Kinddecks zurückkommen. Nutze die exakte Deckzugehörigkeit, dedupliziere nur identische Quellenkennungen und gleiche die Anzahlen ab.
2. Für jede Aussage den tatsächlichen Wortlaut der Frage und das Bewertungskriterium heranziehen. Eine richtige Information im Erklärungstext ist allein kein Abruf. Bei mehrfach belegten Fakten genügt eine passende Aufgabe. Jede noch offene Aussage braucht eine Prüfung oder einen begründeten Vermerk.
3. Bei neuen oder geänderten Aufgaben die betroffenen Zeilen fortschreiben. Alle bereits geprüften Zuordnungen behalten, sofern Inhalt und Bewertung gleich geblieben sind. Große Bestände nach Vorlesungen bearbeiten. Lege auch bei noch lückenhaftem Bestand nachvollziehbare Zwischenstände ab.
4. Vor der Aussage „vollständig“ kontrolliere den Nenner. Berichte Umfang des Materials, geprüfte Lernziele und verbleibende Lücken getrennt. Nenne einen fehlenden Quellteil, anstatt ihn zu schätzen.

## Prüfungsstoff

Bei Aufträgen zur deutschen medizinischen Vorklinik die aktuellen offiziellen [IMPP-Gegenstandskataloge GK1](https://www.impp.de/pruefungen/allgemein/gegenstandskataloge.html) mit den freigegebenen Materialien abgleichen. Katalognummer und PDF-Seite erfassen. Auch Tabellenzeilen und Unterpunkte mit abschließendem Punkt berücksichtigen. Themen außerhalb eines vorliegenden Decks ergänzen, wenn sie im Prüfungsumfang liegen. Ein Katalog strukturiert die Arbeit. Für physiologische Mechanismen, Befunde und Zahlenwerte die passende Fachliteratur belegen.

Erhalte die vom Auftrag gewünschte Tiefe. Bei einer Karte mit mehreren Bedingungen kann eine neue Fallentscheidung mehr Wissen sichtbar machen als drei fast gleiche Abfragen. Ordne im Protokoll genau die Stufen zu, die diese Bedingungen unterscheiden.

## Lokale Prüfung einer Zuordnung

Optional liest `python3 scripts/lernziele.py Zuordnung.json Fach.plus` beide Dateien lokal. Die Zuordnung ist ein JSON-Objekt mit `quellen` als vollständiger Liste der erwarteten Quellkennungen und `aussagen` als Liste der Einzelziele. Verwende stabile Kennungen mit Versionsbezug.

Jede Zeile enthält `quelle`, `aussage` (eindeutig innerhalb der Quelle) und `stand`. Für `thema` genügt als Ziel die `aufgabe`. Für `geprüft` werden außerdem die ganze Zahl `stufe` ab 1, die `handlung` und der `beleg` gebraucht. Ein begründeter Ausschluss mit `außerhalb` braucht einen `grund`. `offen` und `unklar` bleiben im Arbeitsvorrat. Ein fehlender Verweis führt zu einem Fehler. Ein gültiger Verweis belegt allein weder die fachliche Richtigkeit noch die Erfassung sämtlicher Einzelfakten.
