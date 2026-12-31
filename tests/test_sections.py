"""Both command line clients must reject the same invalid section trees before upload."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from scripts.release import PLUGIN


class SectionTree(unittest.TestCase):
    def test_clients_agree(self):
        leaf = dict(id='b', title='B', fragments=['x'])
        parent = dict(id='a', title='A', fragments=[], sections=[leaf])
        scripts = PLUGIN / 'skills/lernpaket/scripts'
        cases = [
            (True, {}), (True, dict(sections=[leaf])), (True, dict(sections=[parent])),
            (False, dict(sections=[])),
            (False, dict(sections=[{k: v for k, v in parent.items() if k != 'fragments'}])),
            (False, dict(sections=[dict(leaf, fragments='x')])),
            (False, dict(sections=[dict(leaf, title='A::B')])),
            (False, dict(sections=[dict(leaf, sections=[])])),
            (False, dict(sections=[dict(parent, id='c', sections=[parent])])),
            (False, dict(sections=[dict(parent, fragments=['x'])])),
            (False, dict(sections=[dict(leaf, title=' ')])),
            (False, dict(sections=[dict(leaf, extra=True)])),
        ]
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / 'fixture.json'
            for valid, fields in cases:
                src.write_text(json.dumps(dict(format='plus', version=2, id='p', title='P', fragments=[dict(id='x')], **fields)))
                for cli, lang in ((sys.executable, 'py'), ('node', 'mjs')):
                    with self.subTest(fields=fields, lang=lang):
                        run = subprocess.run([cli, scripts / ('pruefen.' + lang), 'lokal', src], capture_output=True, text=True)
                        self.assertEqual(valid, run.returncode == 0, run.stderr)
