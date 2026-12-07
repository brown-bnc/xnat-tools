#!/usr/bin/env bash
set -euo pipefail

# Regenerates the markdown documentation for each Typer CLI
for cli in xnat2bids dicom_export run_heudiconv bids_postprocess; do
  uv run typer "xnat_tools/$cli.py" utils docs --name "$cli" --output "docs/$cli.md"
done
