"""Sign the exact NSH 0.11 manifest bytes, using a separate release-only Ed25519 key."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

feed, tag = sys.argv[1:]
version = tag.split('-v')[-1]
if not re.fullmatch(r'\d+\.\d+\.\d+', version) or feed not in ('android', 'desktop'):
    raise SystemExit('invalid release')
files = {'android-aarch64': 'android-arm64.apk'} if feed == 'android' else {
    'windows-x86_64': 'windows-amd64.zip', 'linux-x86_64': 'linux-amd64.tar.gz',
    'windows-aarch64': 'windows-arm64.zip', 'linux-aarch64': 'linux-arm64.tar.gz',
    'macos-aarch64': 'macos-arm64.tar.gz', 'macos-x86_64': 'macos-amd64.tar.gz',
}
platforms = {}
for system, suffix in files.items():
    path = Path('yunn-client-' + suffix)
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    platforms[system] = dict(url=f'https://github.com/ca-x/yunn-web/releases/download/{tag}/{path}',
                             size=path.stat().st_size, sha256=digest)
manifest = json.dumps(dict(id='tech.yunn.' + feed, version=version, platforms=platforms)).encode()
with tempfile.TemporaryDirectory() as tmp:
    key = Path(tmp, 'key')
    key.write_text(os.environ.pop('UPDATE_KEY'))
    public = subprocess.check_output(['openssl','pkey','-in',key,'-pubout','-outform','DER'])
    if base64.b64encode(public[-32:]).decode() != Path(__file__).resolve().with_name('update.pub').read_text().strip():
        raise SystemExit('unexpected update key')
    message = Path(tmp, 'message')
    message.write_bytes(b'nsh-updater-manifest\0' + manifest)
    signature = subprocess.check_output(['openssl','pkeyutl','-sign','-rawin','-inkey',key,'-in',message])
Path('latest.json').write_bytes(manifest)
Path('latest.json.sig').write_bytes(base64.b64encode(signature))
