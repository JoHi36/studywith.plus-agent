#!/usr/bin/env python3
"""Read a private learning-objective map locally. No network, content or example deck required."""
from pathlib import Path
import argparse
import json
import sys


def report(sources, objectives, package):
    if not sources or len(set(sources)) != len(sources) or not all(isinstance(s, str) and s.strip() for s in sources):
        raise ValueError('Die Quellliste braucht eindeutige, nicht leere Kennungen.')
    stages = {}
    for task in package['fragments']:
        if task['id'] in stages:
            raise ValueError('Aufgaben-ID doppelt vergeben.')
        stages[task['id']] = 3 if task.get('formula') else 1 + len(task.get('stufen', []))
    per_source = {source: set() for source in sources}
    seen = set()
    for row in objectives:
        source, fact = row['quelle'], row['aussage']
        if source not in per_source or not isinstance(fact, str) or not fact.strip():
            raise ValueError('Jede Aussage benötigt eine bekannte Quelle und eine eigene Kennung.')
        if (source, fact) in seen:
            raise ValueError('Aussage derselben Quelle doppelt erfasst.')
        seen.add((source, fact))
        state = row['stand']
        if state not in ('offen', 'thema', 'geprüft', 'außerhalb', 'unklar'):
            raise ValueError('Unbekannter Bearbeitungsstand.')
        if state in ('thema', 'geprüft') and row.get('aufgabe') not in stages:
            raise ValueError('Verweis auf eine fehlende Aufgabe.')
        if state == 'geprüft':
            level = row.get('stufe')
            if type(level) is not int or not 1 <= level <= stages[row['aufgabe']]:
                raise ValueError('Die gewählte Lernstufe fehlt.')
            if not all(isinstance(row.get(k), str) and row[k].strip() for k in ('handlung', 'beleg')):
                raise ValueError('Geprüft erfordert Prüfhandlung und Quellenbeleg.')
        if state == 'außerhalb' and not str(row.get('grund') or '').strip():
            raise ValueError('Ein Ausschluss braucht eine Begründung.')
        per_source[source].add(state)
    return {
        'quellen': len(per_source),
        'aussagen': len(seen),
        'ohneZuordnung': [key for key, states in per_source.items() if not states],
        'offeneQuellen': [key for key, states in per_source.items() if states & {'offen', 'unklar', 'thema'}],
        'mitAusschluss': [key for key, states in per_source.items() if 'außerhalb' in states],
        'nurGepruefteAussagen': sum(states == {'geprüft'} for states in per_source.values()),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('map', type=Path)
    parser.add_argument('package', type=Path)
    args = parser.parse_args()
    try:
        table, package = [json.loads(p.read_bytes()) for p in (args.map, args.package)]
        print(json.dumps(report(table['quellen'], table['aussagen'], package), ensure_ascii=False, indent=2))
    except (OSError, KeyError, TypeError, ValueError) as error:
        sys.exit('Zuordnung prüfen. ' + str(error)[:160])


if __name__ == '__main__':
    main()
