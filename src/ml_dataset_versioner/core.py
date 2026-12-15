"""Content-addressed dataset manifests with SHA-256 lineage and diffs."""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path


def _file_hash(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_manifest(root, name="dataset", parent=None, now=None):
    base = Path(root)
    targets = (
        [base]
        if base.is_file()
        else sorted(p for p in base.rglob("*") if p.is_file() and ".git" not in p.parts)
    )
    files = []
    for path in targets:
        rel = path.name if base.is_file() else str(path.relative_to(base))
        files.append({"path": rel, "sha256": _file_hash(path), "size": path.stat().st_size})
    canonical = "\n".join(
        f"{f['sha256']}  {f['path']}" for f in sorted(files, key=lambda x: x["path"])
    )
    manifest_hash = hashlib.sha256(((parent or "") + "\n" + canonical).encode()).hexdigest()
    return {
        "name": name,
        "parent": parent,
        "hash": manifest_hash,
        "created_at": time.time() if now is None else float(now),
        "files": files,
        "total_bytes": sum(f["size"] for f in files),
    }


def diff_manifests(old, new):
    old_files = {f["path"]: f for f in old.get("files", [])}
    new_files = {f["path"]: f for f in new.get("files", [])}
    added = sorted(set(new_files) - set(old_files))
    removed = sorted(set(old_files) - set(new_files))
    changed = sorted(
        path
        for path in set(old_files) & set(new_files)
        if old_files[path]["sha256"] != new_files[path]["sha256"]
    )
    unchanged = sorted(set(old_files) & set(new_files) - set(changed))
    return {
        "added": added,
        "removed": removed,
        "changed": changed,
        "unchanged": unchanged,
        "identical": not (added or removed or changed),
    }


def save_manifest(manifest, path):
    Path(path).write_text(json.dumps(manifest, indent=2, sort_keys=True), encoding="utf-8")
    return Path(path)


def load_manifest(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
