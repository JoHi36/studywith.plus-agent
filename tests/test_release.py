import importlib.util
import json
from pathlib import Path
import struct
import unittest

from scripts.release import PLUGIN, files

spec = importlib.util.spec_from_file_location('objectives', PLUGIN / 'skills/lernpaket/scripts/lernziele.py')
goals = importlib.util.module_from_spec(spec)
spec.loader.exec_module(goals)


class Plugin(unittest.TestCase):
    def test_portable_and_marketplace_share_one_source(self):
        identity, data = files()
        self.assertNotIn('.app.json', data)
        self.assertEqual({'lernpaket'}, {Path(f).parts[1] for f in data if f.startswith('skills/')})
        for path, content in data.items():
            if path.startswith('skills/'):
                self.assertEqual(content, (PLUGIN / path).read_bytes())
            if path.endswith('.py'):
                compile(content, path, 'exec')
        info = json.loads(data['plugin.json'])
        self.assertEqual(info['version'], identity['version'])
        self.assertNotIn('apps', info)
        api = info['extensions']['com.openai']
        self.assertNotIn('apps', api)
        ui = api['interface']
        self.assertLessEqual(len(ui['shortDescription']), 30)
        for key in ('logo', 'composerIcon'):
            width, height = struct.unpack('>II', data[ui[key]][16:24])
            self.assertTrue(width == height and 256 <= width <= 4096)
        for key in ('websiteURL', 'supportURL', 'termsOfServiceURL', 'privacyPolicyURL'):
            self.assertTrue(ui[key].startswith('https://'))
        cases = api['review']['test_cases']
        self.assertEqual((len(cases['positive']), len(cases['negative'])), (5, 3))
        servers = json.loads(data['mcp.json'])['mcpServers']
        self.assertEqual(list(servers), [identity['name']])
        server = servers[identity['name']]
        self.assertEqual(server['extensions']['com.openai']['auth']['type'], 'oauth')
        self.assertEqual(server['url'], json.loads((PLUGIN / '.mcp.json').read_text())['mcpServers'][identity['name']]['url'])

    def test_open_statements_and_unmapped_sources_are_visible(self):
        index = {'fragments': [{'id': 'a'}]}
        row = dict(quelle='s', aussage='1', stand='geprüft', aufgabe='a', stufe=1, handlung='x', beleg='y')
        other = dict(quelle='s', aussage='2', stand='offen')
        evidence = goals.report(['s', 't'], [row, other], index)
        self.assertEqual(evidence['nurGepruefteAussagen'], 0)
        self.assertEqual(evidence['ohneZuordnung'], ['t'])
        self.assertEqual(evidence['offeneQuellen'], ['s'])
        for change in (dict(stufe=2), dict(aufgabe='z'), dict(beleg=''), dict(handlung='')):
            with self.assertRaises(ValueError):
                goals.report(['s'], [{**row, **change}], index)
        with self.assertRaises(ValueError):
            goals.report(['s'], [row, row], index)
