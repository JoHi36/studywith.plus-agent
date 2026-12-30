#!/usr/bin/env python3
"""Build a portable plugin from the one Claude marketplace source. No network or account required."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins' / 'lernpakete'
SCHEMA = 'https://agent-plugins.org/schemas/1.0.0/'
SKILL = Path('skills/lernpaket')
ALLOWED = re.compile(r'skills/lernpaket/(SKILL\.md|agents/openai\.yaml|references/[a-z0-9-]+\.md|scripts/(?:szene/)?[a-z0-9-]+\.(?:py|js|html|mjs))')


def encode(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode()


def files():
    data = {}
    manifest = json.loads((PLUGIN / '.claude-plugin/plugin.json').read_text(encoding='utf-8'))
    servers = json.loads((PLUGIN / '.mcp.json').read_text(encoding='utf-8'))['mcpServers']
    if len(servers) != 1 or not re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', manifest['version']):
        raise ValueError('Expected one server and a semantic release version')
    name, server = next(iter(servers.items()))
    if name != 'studywith-plus' or server != {'type': 'http', 'url': 'https://studywith.plus/app/mcp'}:
        raise ValueError('Check the service identity and transport')
    tracked = subprocess.check_output(['git', 'ls-files', '-z', 'skills'], cwd=PLUGIN).decode().split('\0')
    for key in sorted(filter(None, tracked)):
        source = PLUGIN / key
        if not ALLOWED.fullmatch(key) or source.is_symlink() or source.resolve() != source:
            raise ValueError('Unexpected skill file ' + key)
        data[key] = source.read_bytes()
        data[key].decode('utf-8')
    if not data['skills/lernpaket/SKILL.md'].startswith(b'---\nname: lernpaket\n'):
        raise ValueError('Expected the learning-package skill')
    data['assets/icon.png'] = (PLUGIN / '.claude-plugin/icon.png').read_bytes()
    data['LICENSE'] = (ROOT / 'LICENSE').read_bytes()
    interface = {
        'displayName': manifest['displayName'],
        'shortDescription': 'Interactive learning packages',
        'longDescription': 'Turn your learning materials into interactive practice in studywith.plus. Review a preview, save a private package with your own login and keep existing chapters up to date.',
        'developerName': 'Johannes Hinkel',
        'category': 'Education & Research',
        'defaultPrompt': ['Help me make a learning package from my lecture notes.', 'Check my existing studywith.plus package for missing topics.'],
        'websiteURL': manifest['repository'],
        'supportURL': manifest['supportUrl'],
        'privacyPolicyURL': manifest['privacyPolicyUrl'],
        'termsOfServiceURL': manifest['termsOfServiceUrl'],
        'logo': 'assets/icon.png',
        'composerIcon': 'assets/icon.png',
        'brandColor': '#4A8BFF',
        'brandColorDark': '#8CC0FF',
    }
    review = json.loads((ROOT / 'scripts/review.json').read_text(encoding='utf-8'))
    identity = {key: manifest[key] for key in ('version', 'description', 'homepage', 'repository', 'license', 'keywords')}
    identity.update({'name': name, 'author': {'name': interface['developerName']}})
    data['plugin.json'] = encode({'$schema': SCHEMA + 'plugin.schema.json', **identity,
                                  'extensions': {'com.openai': {'interface': interface, 'review': {'test_cases': review}}}})
    auth = {'type': 'oauth', 'client': {'mode': 'dcr'}, 'baseScopes': ['lernpakete']}
    data['mcp.json'] = encode({'$schema': SCHEMA + 'mcp.schema.json', 'mcpServers': {
        name: {'type': 'streamable-http', 'url': server['url'], 'extensions': {'com.openai': {'auth': auth}}}}})
    return identity, data


def build():
    meta, inputs = files()
    target = ROOT / 'dist' / (meta['name'] + '-' + meta['version'] + '.zip')
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, 'w') as archive:
        for path, content in sorted(inputs.items()):
            item = ZipInfo(path)
            item.external_attr = 0o100644 << 16
            archive.writestr(item, content, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(target) as archive:
        if set(archive.namelist()) != set(inputs) or any(archive.read(k) != v for k, v in inputs.items()):
            raise ValueError('Archive differs from source')
    print(hashlib.sha256(target.read_bytes()).hexdigest(), target.name)
    return target


if __name__ == '__main__':
    build()
