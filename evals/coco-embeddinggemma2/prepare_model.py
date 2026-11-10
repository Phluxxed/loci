"""Pin, load and smoke-test a text-only EmbeddingGemma 2 for stock CocoIndex."""
import importlib.metadata
import json
from pathlib import Path
import time

import numpy as np
from sentence_transformers import SentenceTransformer
import torch

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / '.trial-runtime'
REVISION = 'f9972ac22e696a105c482202646979e33e4b5a1e'


def main():
    RUNTIME.mkdir(exist_ok=True)
    started = time.monotonic()
    torch.set_num_threads(4)
    model = SentenceTransformer(
        'google/embeddinggemma-2', revision=REVISION, device='cpu',
        config_kwargs={'vision_config': None, 'audio_config': None},
        model_kwargs={'torch_dtype': torch.float32},
        cache_folder=str(RUNTIME / 'hf-cache'),
    )
    load_seconds = time.monotonic() - started
    query = model.encode('Reject a source read after the file has changed',
                         prompt_name='CodeRetrieval', normalize_embeddings=True)
    docs = model.encode([
        'def read_source(path, expected_hash):\n    if sha256(path.read_bytes()).hexdigest() != expected_hash:\n        raise StaleSourceError(path)',
        'def add(a, b):\n    return a + b',
    ], prompt_name='Document', normalize_embeddings=True)
    vectors = np.vstack([query, docs])
    if vectors.shape != (3, 768) or not np.isfinite(vectors).all():
        raise RuntimeError(f'Invalid embedding shape or values: {vectors.shape}')
    if not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4):
        raise RuntimeError('Embeddings are not normalized')
    scores = docs @ query
    if scores[0] <= scores[1]:
        raise RuntimeError(f'Related code ranked below unrelated control: {scores}')
    config = model[0].auto_model.config
    if config.vision_config is not None or config.audio_config is not None:
        raise RuntimeError('Unused modality encoders remain configured')
    dtypes = sorted({str(p.dtype) for p in model.parameters()})
    if dtypes != ['torch.float32']:
        raise RuntimeError(f'Unexpected model precision: {dtypes}')
    model.save_pretrained(str(RUNTIME / 'model'))
    receipt = {
        'model': 'google/embeddinggemma-2', 'revision': REVISION,
        'device': 'cpu', 'mps_available': torch.backends.mps.is_available(),
        'parameters': sum(p.numel() for p in model.parameters()),
        'dtypes': dtypes, 'modalities': ['text'], 'dimensions': 768,
        'prompts': {'query': model.prompts['CodeRetrieval'],
                    'document': model.prompts['Document']},
        'finite': True, 'unit_norm': True, 'control_scores': scores.tolist(),
        'load_seconds': load_seconds, 'total_seconds': time.monotonic() - started,
        'versions': {p: importlib.metadata.version(p) for p in
                     ['cocoindex-code', 'cocoindex', 'sentence-transformers', 'transformers', 'torch']},
    }
    (RUNTIME / 'model-smoke.json').write_text(json.dumps(receipt, indent=2) + '\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
