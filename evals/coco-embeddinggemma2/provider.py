"""Promptfoo provider invoking the installed CocoIndex Code CLI unchanged."""
import json
import math
from pathlib import Path
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def call_api(prompt, options, context):
    started = time.monotonic()
    run_id = str(time.time_ns())
    artifact = ROOT / '.trial-runtime' / f'search-{run_id}.json'
    try:
        result = subprocess.run(
            ['sh', str(HERE / 'ccc.sh'), 'search', '--json', '--limit', '5', prompt],
            capture_output=True, text=True, timeout=120,
        )
        record = {'query': prompt, 'returncode': result.returncode,
                  'stdout': result.stdout, 'stderr': result.stderr,
                  'seconds': time.monotonic() - started}
        artifact.write_text(json.dumps(record, indent=2) + '\n')
        if result.returncode:
            return {'error': f'CocoIndex exited {result.returncode}: {result.stderr[-2000:]}'}
        payload = json.loads(result.stdout)
        if (payload.get('type') != 'search' or payload.get('success') is not True
                or not isinstance(payload.get('results'), list)):
            raise ValueError('Expected a search response containing a results array')
        if not 0 < len(payload['results']) <= 5:
            raise ValueError('Expected between one and five results')
        corpus = (ROOT / '.trial-runtime/corpus').resolve()
        for item in payload['results']:
            path = (corpus / item['file_path']).resolve()
            if not path.is_relative_to(corpus) or not path.is_file():
                raise ValueError('Search returned a missing or non-corpus file')
            if not isinstance(item['score'], (int, float)) or not math.isfinite(item['score']):
                raise ValueError('Search returned a non-finite score')
            if not isinstance(item['content'], str) or not item['content']:
                raise ValueError('Search returned empty source')
            if not 1 <= item['start_line'] <= item['end_line']:
                raise ValueError('Search returned invalid line bounds')
        payload['wall_seconds'] = record['seconds']
        return {'output': json.dumps(payload)}
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        return {'error': f'{type(exc).__name__}: {exc}; evidence: {artifact}'}
