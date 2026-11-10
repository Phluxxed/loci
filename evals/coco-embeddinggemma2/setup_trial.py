"""Create private CocoIndex settings and a fixed source-only trial corpus."""
import hashlib
import json
from pathlib import Path
import shutil

import yaml

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / '.trial-runtime'


def main():
    corpus = RUNTIME / 'corpus'
    if corpus.exists():
        raise RuntimeError('Corpus already exists; preserve the original trial snapshot')
    manifest = {}
    for source in sorted((ROOT / 'src/loci').rglob('*.py')):
        relative = source.relative_to(ROOT)
        target = corpus / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        manifest[str(relative)] = hashlib.sha256(source.read_bytes()).hexdigest()
    ccc_dir = RUNTIME / 'ccc'
    ccc_dir.mkdir(exist_ok=True)
    settings = {
        'embedding': {
            'provider': 'sentence-transformers', 'model': str(RUNTIME / 'model'),
            'device': 'cpu', 'indexing_params': {'prompt_name': 'Document'},
            'query_params': {'prompt_name': 'CodeRetrieval'},
        },
        'daemon': {'idle_timeout_minutes': 10, 'keep_alive_with_mcp': False},
    }
    (ccc_dir / 'global_settings.yml').write_text(yaml.safe_dump(settings))
    project = corpus / '.cocoindex_code'
    project.mkdir()
    (project / 'settings.yml').write_text(yaml.safe_dump({
        'include_patterns': ['src/loci/**/*.py'], 'exclude_patterns': ['**/__pycache__/**'],
    }))
    (RUNTIME / 'corpus-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(json.dumps({'files': len(manifest), 'corpus': str(corpus), 'settings': str(ccc_dir)}))


if __name__ == '__main__':
    main()
