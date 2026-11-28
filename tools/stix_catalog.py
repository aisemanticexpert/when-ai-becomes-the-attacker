"""Inspect a local, version-pinned ATT&CK STIX bundle for defensive cataloging."""
import json, sys
from pathlib import Path
bundle=json.loads(Path(sys.argv[1]).read_text())
for obj in bundle.get('objects',[]):
    if obj.get('type')!='attack-pattern' or obj.get('revoked') or obj.get('x_mitre_deprecated'): continue
    for ref in obj.get('external_references',[]):
        if ref.get('source_name')=='mitre-attack':
            print(ref.get('external_id'),obj.get('name'))
