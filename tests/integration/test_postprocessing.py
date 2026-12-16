from typer.testing import CliRunner

from tests.helpers import (
    assert_intendedfor_not_processed,
    assert_intendedfor_processed,
    read_intendedfor_key,
    read_json_sidecar,
    remove_intendedfor_keys,
    reset_directory,
    run_app,
    set_intendedfor_keys,
)
from xnat_tools.bids_postprocess import app as bids_postprocess
from xnat_tools.xnat2bids import app as xnat2bids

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
    session1_id = demodat_session.id
    session2_id = demodat_session2.id
    # TODO: Build these off of the session fixture instead of hard-coding
    bids_dir = xnat_bids_root / "bnc" / "study-xnattest" / "bids"
    bids_postprocess_default_args = f"{bids_dir} -u {xnat_user} -p {xnat_password}"

    # ---------- Run xnat2bids application  ----------

    # Define target files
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

    # Run xnat2bids against both session session
    run_app(xnat2bids, f"{session1_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} -s 6")
    run_app(xnat2bids, f"{session2_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} -s 6")

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    # ---------- Test all sessions with no override ----------

    # Run bids_postprocess
    run_app(bids_postprocess, bids_postprocess_default_args)

    # Verify IntendedFor field across all fieldmaps are populated.
    for fmap in all_fieldmaps:
        assert read_intendedfor_key(fmap)

    # ---------- Test all sessions manual overwrite ----------

    # Overwrite each fieldmaps' IntendedFor property to an test string.
    override = "test string"
    set_intendedfor_keys(all_fieldmaps, override)

    # Run bids_postprocess
    run_app(bids_postprocess, bids_postprocess_default_args)

    # Verify IntendedFor field across all fieldmaps are still the test string.
    for fmap in all_fieldmaps:
        assert read_intendedfor_key(fmap) == override

    # ---------- Test all sessions with --overwrite flag ----------

    # Run bids_postprocess
    run_app(bids_postprocess, f"{bids_postprocess_default_args} --overwrite")

    # Verify IntendedFor field across all fieldmaps are overwritten back to their original.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    for fmap in session2_fmaps:
        intended_for = read_intendedfor_key(fmap)
        assert intended_for and intended_for != override

    # ---------- Test skipping subject 005 ----------

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    # Run post-processing, skipping subject 005.
    # Run bids_postprocess
    run_app(bids_postprocess, f"{bids_postprocess_default_args} -s 005")

    # Verify IntendedFor field across all fieldmaps is missing
    for fmap in all_fieldmaps:
        assert "IntendedFor" not in read_json_sidecar(fmap)

    # ---------- Test including session1 and subject005 ----------

    # Run bids_postprocess
    run_app(bids_postprocess, f"{bids_postprocess_default_args} -n session1 -i 005")

    # Verify session1 bold fmaps have been processed.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    # Verify session1 diffusion fmaps have been processed.
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    # Verify IntendedFor field across session2 fieldmaps is missing
    assert_intendedfor_not_processed(session2_fmaps)

    # ---------- Test including subject005 and skipping session2 ----------

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    # Run bids_postprocess
    run_app(bids_postprocess, f"{bids_postprocess_default_args} -k session2 -i 005")

    # Verify session1 bold fmaps have been processed.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    # Verify session1 diffusion fmaps have been processed.
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    # Verify IntendedFor field across session2 fieldmaps is missing
    assert_intendedfor_not_processed(session2_fmaps)

    # ---------- Test a single session ----------

    # Reset IntendedFor key from all fieldmaps.
    remove_intendedfor_keys(all_fieldmaps)

    # Run bids_postprocess
    run_app(bids_postprocess, f"{bids_postprocess_default_args} --session {session1_id}")

    # Verify session1 bold fmaps have been processed.
    assert_intendedfor_processed(session1_bold_fmaps, session1_bold_intendedfor)
    # Verify session1 diffusion fmaps have been processed.
    assert_intendedfor_processed(session1_diff_fmaps, session1_diff_intendedfor)
    # Verify IntendedFor field across session2 fieldmaps is missing
    assert_intendedfor_not_processed(session2_fmaps)

    # NOTE: You can run the bids-validator locally for additional testing
    # TODO: This belongs in the documentation somewhere else
    # bids_directory=f"{PWD}/{xnat_bids_root}/study-demodat/bids/
    # docker run -ti --rm -v ${bids_directory}:/data:ro bids/validator /data
