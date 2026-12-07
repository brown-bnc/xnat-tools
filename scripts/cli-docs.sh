#!/usr/bin/env bash
# Regenerates the markdown documentation for each Typer CLI
set -euo pipefail

for cli in xnat2bids dicom_export run_heudiconv bids_postprocess; do
  uv run typer "xnat_tools/$cli.py" utils docs --name "$cli" --output "docs/$cli.md"
done
