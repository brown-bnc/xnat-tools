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


def series_idx(f: Path):
    if f.suffix == ".dcm":
        return f.name.split("-")[1]
    elif f.suffix == ".IMA":
        return f.name.split(".")[3]
    return 0


def reset_directory(path: Path):
    shutil.rmtree(path, ignore_errors=True)
    path.mkdir(parents=True)
