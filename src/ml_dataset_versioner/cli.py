"""CLI for ml-dataset-versioner."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import build_manifest, diff_manifests, load_manifest, save_manifest


def build_parser():
    p = argparse.ArgumentParser(
        prog="ml-dataset-versioner", description="Content-addressed dataset versioning."
    )
    sub = p.add_subparsers(dest="command", required=True)
    reg = sub.add_parser("register", help="build a manifest for a dataset path")
    reg.add_argument("path", type=Path)
    reg.add_argument("--name", default="dataset")
    reg.add_argument("--parent", default=None, help="parent manifest hash")
    reg.add_argument("--output", "-o", type=Path, required=True)
    diff = sub.add_parser("diff", help="diff two manifests")
    diff.add_argument("old", type=Path)
    diff.add_argument("new", type=Path)
    diff.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "register":
            manifest = build_manifest(args.path, name=args.name, parent=args.parent)
            save_manifest(manifest, args.output)
            print(json.dumps({"hash": manifest["hash"], "files": len(manifest["files"])}))
            return 0
        report = diff_manifests(load_manifest(args.old), load_manifest(args.new))
        print(
            json.dumps(report, indent=2)
            if args.json
            else f"added={report['added']} removed={report['removed']} changed={report['changed']}"
        )
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
