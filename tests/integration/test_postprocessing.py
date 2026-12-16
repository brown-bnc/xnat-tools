import json
import shlex
from pathlib import Path

from typer.testing import CliRunner

from tests.helpers import reset_directory
from xnat_tools.bids_postprocess import bids_postprocess
from xnat_tools.xnat2bids import app as xnat2bids_app

runner = CliRunner()


# TODO #185: This appears to be doing multiple passes at the export?
# TODO #185: They should live as their own tests
def test_postprocessing(
    xnat_user, xnat_password, xnat_bids_root, xnat_host, demodat_session, demodat_session2
):
    """Integration test for bids-postprocessing executable"""

    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target sessions
    _, _, subj5_session, _ = demodat_session
    session2_id = demodat_session2.id

    # Run xnat2bids against session 1
    xnat2bids_cmd = shlex.split(
        f"{subj5_session} {xnat_bids_root} -u {xnat_user} -p {xnat_password} -s 6"
    )
    print("Running xnat2bids application (session 1):")
    r = runner.invoke(xnat2bids_app, xnat2bids_cmd)
    print(r.stdout)

    # Run xnat2bids against session 2
    xnat2bids_split_cmd = shlex.split(
        f"{session2_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} -s 6"
    )
    print("Running xnat2bids application (session 2):")
    r = runner.invoke(xnat2bids_app, xnat2bids_split_cmd)
    print(r.stdout)

    # Define target files
    bids_dir = xnat_bids_root / "bnc" / "study-xnattest" / "bids"

    session1_fmaps_dir = bids_dir / "sub-005" / "ses-session1" / "fmap"
    session1_bold_fmaps = [
        session1_fmaps_dir / "sub-005_ses-session1_acq-boldGRE_phasediff.json",
        session1_fmaps_dir / "sub-005_ses-session1_acq-boldGRE_magnitude1.json",
        session1_fmaps_dir / "sub-005_ses-session1_acq-boldGRE_magnitude2.json",
    ]
    session1_diff_fmaps = [
        session1_fmaps_dir / "sub-005_ses-session1_acq-diffSE_dir-ap_epi.json",
        session1_fmaps_dir / "sub-005_ses-session1_acq-diffSE_dir-pa_epi.json",
    ]
    session1_fmaps = [*session1_bold_fmaps, *session1_diff_fmaps]

    session2_fmaps_dir = bids_dir / "sub-005" / "ses-session2" / "fmap"
    session2_bold_fmaps = [
        session2_fmaps_dir / "sub-005_ses-session2_acq-boldGRE_phasediff.json",
        session2_fmaps_dir / "sub-005_ses-session2_acq-boldGRE_magnitude1.json",
        session2_fmaps_dir / "sub-005_ses-session2_acq-boldGRE_magnitude2.json",
    ]
    session2_diff_fmaps = [
        session2_fmaps_dir / "sub-005_ses-session2_acq-diffSE_dir-ap_epi.json",
        session2_fmaps_dir / "sub-005_ses-session2_acq-diffSE_dir-pa_epi.json",
    ]
    session2_fmaps = [*session2_bold_fmaps, *session2_diff_fmaps]

    all_fieldmaps = [*session1_fmaps, *session2_fmaps]

    # NOTE: IntendedFor entries are strings stored in the BIDS JSON, not filesystem paths
    session1_bold_intendedfor = [
        "ses-session1/func/sub-005_ses-session1_task-checks_run-02_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-resting_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-motionloc_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-checks_run-01_bold.nii.gz",
    ]
    session1_diff_intendedfor = [
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-ap_sbref.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-ap_dwi.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-pa_sbref.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-pa_dwi.nii.gz",
    ]

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    # ---------- Test all sessions with no override ----------

    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        session="",
        includesess=[],
        includesubj=[],
        skipsubj=[],
        skipsess=[],
        log_file="",
        verbose=0,
        overwrite=False,
    )

    # Verify IntendedFor field across all fieldmaps are populated.
    for fmap in all_fieldmaps:
        assert read_intendedfor_key(fmap)

    # ---------- Test all sessions manual overwrite ----------

    # Overwrite each fieldmaps' IntendedFor property to an test string.
    override = "test string"
    set_intendedfor_keys(all_fieldmaps, override)

    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        session="",
        includesess=[],
        includesubj=[],
        skipsubj=[],
        skipsess=[],
        log_file="",
        verbose=0,
        overwrite=False,
    )

    # Verify IntendedFor field across all fieldmaps are still the test string.
    for fmap in all_fieldmaps:
        assert read_intendedfor_key(fmap) == override

    # ---------- Test all sessions with --overwrite flag ----------

    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        session="",
        includesess=[],
        includesubj=[],
        skipsubj=[],
        skipsess=[],
        log_file="",
        verbose=0,
        overwrite=True,
    )

    # Verify IntendedFor field across all fieldmaps are overwritten back to their original.
    for fmap in all_fieldmaps:
        assert read_intendedfor_key(fmap) not in ("test string", [])

    # ---------- Test skipping subject 005 ----------

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    # Run post-processing, skipping subject 005.
    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        session="",
        includesess=[],
        includesubj=[],
        skipsubj=["005"],
        skipsess=[],
        log_file="",
        verbose=0,
        overwrite=False,
    )

    # Verify IntendedFor field across all fieldmaps is missing
    for fmap in all_fieldmaps:
        assert "IntendedFor" not in read_json_sidecar(fmap)

    # ---------- Test including session1 and subject005 ----------

    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        host=xnat_host,
        session="",
        includesess=["session1"],
        includesubj=["005"],
        skipsubj=[],
        skipsess=[],
        log_file="",
        verbose=0,
        overwrite=False,
    )

    # Verify session1 bold fmaps have been processed.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    # Verify session1 diffusion fmaps have been processed.
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    # Verify IntendedFor field across session2 fieldmaps is missing
    assert_intendedfor_not_processed(session2_fmaps)

    # ---------- Test including subject005 and skipping session2 ----------

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        host=xnat_host,
        session="",
        includesess=[],
        includesubj=["005"],
        skipsubj=[],
        skipsess=["session2"],
        log_file="",
        verbose=0,
        overwrite=False,
    )

    # Verify session1 bold fmaps have been processed.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    # Verify session1 diffusion fmaps have been processed.
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    # Verify IntendedFor field across session2 fieldmaps is missing
    assert_intendedfor_not_processed(session2_fmaps)

    # ---------- Test a single session ----------

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    bids_postprocess(
        bids_dir,
        xnat_user,
        xnat_password,
        host=xnat_host,
        session="XNAT_E00114",
        includesess=[],
        includesubj=[],
        skipsubj=[],
        skipsess=[],
        log_file="",
        verbose=0,
        overwrite=False,
    )

    # Verify session1 bold fmaps have been processed.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    # Verify session1 diffusion fmaps have been processed.
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    # Verify IntendedFor field across session2 fieldmaps is missing
    assert_intendedfor_not_processed(session2_fmaps)

    # NOTE: you can locally run bids-validator
    # TODO: This belongs in the documentation somewhere else
    # bids_directory=f"{PWD}/{xnat_bids_root}/study-demodat/bids/
    # docker run -ti --rm -v ${bids_directory}:/data:ro bids/validator /data


# -------------------- HELPERS --------------------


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
        assert read_intendedfor_key(fmap) is None
