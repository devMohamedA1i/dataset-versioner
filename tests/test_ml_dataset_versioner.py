import json

from ml_dataset_versioner import build_manifest, diff_manifests
from ml_dataset_versioner.cli import main


def make_dataset(root):
    root.mkdir(parents=True, exist_ok=True)
    (root / "a.csv").write_text("x\n1\n")
    (root / "b.csv").write_text("y\n2\n")
    return root


def test_manifest_and_diff(tmp_path):
    data = make_dataset(tmp_path / "data")
    first = build_manifest(data, name="v1", now=1)
    assert first["total_bytes"] > 0 and len(first["files"]) == 2
    (data / "b.csv").write_text("y\n3\n")
    (data / "c.csv").write_text("z\n9\n")
    second = build_manifest(data, name="v2", parent=first["hash"], now=2)
    assert second["hash"] != first["hash"]
    assert second["parent"] == first["hash"]
    diff = diff_manifests(first, second)
    assert diff["added"] == ["c.csv"]
    assert diff["changed"] == ["b.csv"]
    assert diff["unchanged"] == ["a.csv"]


def test_cli(tmp_path, capsys):
    data = make_dataset(tmp_path / "data")
    manifest = tmp_path / "m.json"
    assert main(["register", str(data), "--name", "v1", "-o", str(manifest)]) == 0
    assert json.loads(capsys.readouterr().out)["files"] == 2
    assert main(["diff", str(manifest), str(manifest), "--json"]) == 0
    assert '"identical": true' in capsys.readouterr().out
