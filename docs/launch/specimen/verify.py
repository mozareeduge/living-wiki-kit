from pathlib import Path
import hashlib, json
root = Path(__file__).parent
manifest = json.loads((root / 'manifest.json').read_text())
for path, digest in manifest.items():
    actual = hashlib.sha256((root / path).read_bytes()).hexdigest()
    assert actual == digest, f'{path}: hash mismatch'
    print(f'PASS {path}: {actual}')
