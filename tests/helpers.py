import json
import shutil
import sys
from pathlib import Path

import typer
from typer.testing import CliRunner

runner = CliRunner()


def run_app(app: typer.Typer, *args, **kwargs):
    """Runs the typer app with relevant logging and assertions"""

    print(f"Running {typer.main.get_command(app).name} application:")
    r = runner.invoke(app, *args, **kwargs)
    print(r.stdout, file=sys.stdout)
    print(r.stderr, file=sys.stderr)

    assert r.exit_code == 0

    return r


def reset_directory(path: Path):
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)


def series_idx(f: Path):
    if f.suffix == ".dcm":
        return f.name.split("-")[1]
    elif f.suffix == ".IMA":
        return f.name.split(".")[3]
    return 0


def read_json_sidecar(json_file: Path) -> dict:
    return json.loads(json_file.read_text())


def write_json_sidecar(json_file: Path, data: dict):
    json_file.chmod(0o664)  # NOTE: sidecars are written read-only
    json_file.write_text(json.dumps(data, indent=4, sort_keys=True))


def read_intendedfor_key(json_file: Path):
    """Retrieves the "IntendedFor" property from the given json file"""
    return read_json_sidecar(json_file).get("IntendedFor")


def remove_intendedfor_keys(fmaps: list[Path]):
    """Removes the "IntendedFor" property from the given json files"""
    for fmap in fmaps:
        data = read_json_sidecar(fmap)
        data.pop("IntendedFor", None)
        write_json_sidecar(fmap, data)


def set_intendedfor_keys(fmaps: list[Path], value):
    """Updates the "IntendedFor property in the given json files"""
    for fmap in fmaps:
        data = read_json_sidecar(fmap)
        data["IntendedFor"] = value
        write_json_sidecar(fmap, data)


def assert_intendedfor_processed(fmaps: list[Path], expected: list[str]):
    for fmap in fmaps:
        intended_for = read_intendedfor_key(fmap)
        assert intended_for is not None
        assert sorted(intended_for) == sorted(expected)


def assert_intendedfor_not_processed(fmaps: list[Path]):
    for fmap in fmaps:
        assert "IntendedFor" not in read_json_sidecar(fmap)
