# ml-dataset-versioner

Content-addressed local dataset manifest tracker with SHA-256 lineage (parent hashing) and file-level diffing. Built with Python for classical ML, feature engineering, and model evaluation, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Datasets mutate silently. Content-addressed manifests pin exactly which bytes a model trained on, chain versions by parent hash, and diff file sets precisely.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Register a dataset version:

```bash
ml-dataset-versioner register data/ --name churn-v1 --output manifest-v1.json
```

3. Diff two versions:

```bash
ml-dataset-versioner diff manifest-v1.json manifest-v2.json --json
```

## Architecture

Manifests list per-file SHA-256 + size sorted by path; the manifest hash covers canonical `<sha256>  <path>` lines plus the parent hash, forming a tamper-evident chain. Diffs classify added/removed/changed/unchanged paths.

## Usage

```python
from ml_dataset_versioner import build_manifest, diff_manifests

manifest = build_manifest("data/", name="v1")
print(manifest["hash"])
```

CLI commands: `register PATH --name N --output FILE [--parent HASH]` and `diff OLD NEW [--json]`.

## License

Apache-2.0. See [LICENSE](LICENSE).
