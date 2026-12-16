import os

import pydicom
from typer.testing import CliRunner

from tests.helpers import assert_intendedfor_processed, reset_directory, run_app, series_idx
from xnat_tools.xnat2bids import app as xnat2bids

runner = CliRunner()


def test_xnat2bids(xnat_user, xnat_password, xnat_bids_root, demodat_session):
    """Integration test for xnat2bids executable"""

    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target session
    session_id = demodat_session.id
    # TODO: skipseq is highly dependent on the specific session we use. Pull into the fixture?
    skipseq = ["6"]
    # TODO: Build these off of the session fixture instead of hard-coding

    # Define target files
    bids_dir = xnat_bids_root / "bnc" / "study-xnattest" / "bids" / "sub-005" / "ses-session1"
    exports_dir = (
        xnat_bids_root / "bnc" / "study-xnattest" / "xnat-export" / "sub-005" / "ses-session1"
    )
    bold_fmaps = [
        bids_dir / "fmap" / "sub-005_ses-session1_acq-boldGRE_phasediff.json",
        bids_dir / "fmap" / "sub-005_ses-session1_acq-boldGRE_magnitude1.json",
        bids_dir / "fmap" / "sub-005_ses-session1_acq-boldGRE_magnitude2.json",
    ]
    diff_fmaps = [
        bids_dir / "fmap" / "sub-005_ses-session1_acq-diffSE_dir-ap_epi.json",
        bids_dir / "fmap" / "sub-005_ses-session1_acq-diffSE_dir-pa_epi.json",
    ]

    # NOTE: IntendedFor entries are strings stored in the BIDS JSON, not filesystem paths
    bold_intendedfor = [
        "ses-session1/func/sub-005_ses-session1_task-checks_run-02_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-resting_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-motionloc_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-checks_run-01_bold.nii.gz",
    ]
    diff_intendedfor = [
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-ap_sbref.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-ap_dwi.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-pa_sbref.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-pa_dwi.nii.gz",
    ]

    # Run xnat2bids
    run_app(
        xnat2bids,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} "
        f"-s {' -s '.join(skipseq)}",
    )

    # Test for successful execution
    assert bids_dir.is_dir()
    assert exports_dir.is_dir()
    assert any(bids_dir.glob("*/*.json"))
    assert any(bids_dir.glob("*/*.nii.gz"))

    exports_subdirs = [d for d in exports_dir.iterdir() if d.is_dir()]
    for d in exports_subdirs:
        series_desc = os.path.basename(d)
        for f in d.iterdir():
            dataset = pydicom.dcmread(f)
            idx = series_idx(f)

            assert str(idx) not in skipseq
            if series_desc.__contains__("SBRef"):
                assert dataset.data_element("ProtocolName").value == series_desc.replace(
                    "_SBRef", ""
                )
                assert dataset.data_element("SeriesDescription").value == series_desc
            else:
                assert dataset.data_element("ProtocolName").value == series_desc
                assert dataset.data_element("SeriesDescription").value == series_desc

    assert_intendedfor_processed(bold_fmaps, bold_intendedfor)
    assert_intendedfor_processed(diff_fmaps, diff_intendedfor)


def test_xnat2bids_export_only(xnat_user, xnat_password, xnat_bids_root, demodat_session):
    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target session
    session_id = demodat_session.id
    # TODO: skipseq is highly dependent on the specific session we use. Pull into the fixture?
    skipseq = ["6"]
    # TODO: Build these off of the session fixture instead of hard-coding
    exports_dir = (
        xnat_bids_root / "bnc" / "study-xnattest" / "xnat-export" / "sub-005" / "ses-session1"
    )

    # Run xnat2bids
    run_app(
        xnat2bids,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} "
        f"-s {' -s '.join(skipseq)} --export-only",
    )

    # Test for successful execution
    assert exports_dir.is_dir()

    exports_subdirs = [d for d in exports_dir.iterdir() if d.is_dir()]
    for d in exports_subdirs:
        series_desc = os.path.basename(d)
        for f in d.iterdir():
            dataset = pydicom.dcmread(f)
            idx = series_idx(f)

            assert str(idx) not in skipseq
            if series_desc.__contains__("SBRef"):
                assert dataset.data_element("ProtocolName").value == series_desc.replace(
                    "_SBRef", ""
                )
                assert dataset.data_element("SeriesDescription").value == series_desc
            else:
                assert dataset.data_element("ProtocolName").value == series_desc
                assert dataset.data_element("SeriesDescription").value == series_desc


# TODO #187: This test relies on the previous test (test_xnat2bids_export_only) seeding the
# TODO #187 xnat_bids_root directory. This needs to seed its own dicom export to be independent
def test_xnat2bids_skip_export(xnat_user, xnat_password, xnat_bids_root, demodat_session):

    # Define target session
    session_id = demodat_session.id
    # TODO: skipseq is highly dependent on the specific session we use. Pull into the fixture?
    skipseq = ["6"]

    # Define target files
    # TODO: Build these off of the session fixture instead of hard-coding
    bids_dir = xnat_bids_root / "bnc" / "study-xnattest" / "bids" / "sub-005" / "ses-session1"
    bold_fmaps = [
        bids_dir / "fmap" / "sub-005_ses-session1_acq-boldGRE_phasediff.json",
        bids_dir / "fmap" / "sub-005_ses-session1_acq-boldGRE_magnitude1.json",
        bids_dir / "fmap" / "sub-005_ses-session1_acq-boldGRE_magnitude2.json",
    ]
    diff_fmaps = [
        bids_dir / "fmap" / "sub-005_ses-session1_acq-diffSE_dir-ap_epi.json",
        bids_dir / "fmap" / "sub-005_ses-session1_acq-diffSE_dir-pa_epi.json",
    ]

    # NOTE: IntendedFor entries are strings stored in the BIDS JSON, not filesystem paths
    bold_intendedfor = [
        "ses-session1/func/sub-005_ses-session1_task-checks_run-02_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-resting_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-motionloc_bold.nii.gz",
        "ses-session1/func/sub-005_ses-session1_task-checks_run-01_bold.nii.gz",
    ]
    diff_intendedfor = [
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-ap_sbref.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-ap_dwi.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-pa_sbref.nii.gz",
        "ses-session1/dwi/sub-005_ses-session1_acq-b1500_dir-pa_dwi.nii.gz",
    ]
    # Run xnat2bids
    run_app(
        xnat2bids,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} "
        f"-s {' -s '.join(skipseq)} --skip-export",
    )

    # Test for successful execution
    assert bids_dir.is_dir()
    assert any(bids_dir.glob("*/*.json"))
    assert any(bids_dir.glob("*/*.nii.gz"))

    assert_intendedfor_processed(bold_fmaps, bold_intendedfor)
    assert_intendedfor_processed(diff_fmaps, diff_intendedfor)


def test_xnat2bids_eeg(xnat_user, xnat_password, xnat_bids_root, eeg_session):
    """Integration test for xnat2bids executable converting EEG data to BIDS"""

    # Define target session
    session_id = eeg_session.id
    # TODO: skipseq is highly dependent on the specific session we use. Pull into the fixture?
    skipseq = ["6"]
    # TODO: Build these off of the session fixture instead of hard-coding
    bids_dir = xnat_bids_root / "bnc" / "study-xnattest" / "bids" / "sub-bncmethods" / "ses-01"

    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target files
    eeg_files = [
        bids_dir / "eeg" / "sub-bncmethods_ses-01_task-todo_eeg.eeg",
        bids_dir / "eeg" / "sub-bncmethods_ses-01_task-todo_eeg.json",
        bids_dir / "eeg" / "sub-bncmethods_ses-01_task-todo_eeg.vhdr",
        bids_dir / "eeg" / "sub-bncmethods_ses-01_task-todo_eeg.vmrk",
        bids_dir / "eeg" / "sub-bncmethods_ses-01_task-todo_events.json",
        bids_dir / "eeg" / "sub-bncmethods_ses-01_task-todo_events.tsv",
    ]

    # Run xnat2bids
    run_app(
        xnat2bids,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} "
        f"-s {' -s '.join(skipseq)}",
    )

    # Test for successful execution
    assert any(bids_dir.glob("*/*.json"))
    assert any(bids_dir.glob("*/*.nii.gz"))
    for eeg_file in eeg_files:
        assert eeg_file.is_file()


def test_xnat2bids_correct_dicom_header(xnat_user, xnat_password, xnat_bids_root, demodat_session):
    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target session
    session_id = demodat_session.id
    # TODO: Build these off of the session fixture instead of hard-coding
    exports_dir = (
        xnat_bids_root / "bnc" / "study-xnattest" / "xnat-export" / "sub-005" / "ses-session1"
    )

    # Run xnat2bids
    run_app(
        xnat2bids,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} "
        f"-i 17 --export-only --dicomfix-config ./tests/dicom_fix_config_invalid_value.json",
    )

    # Test for successful execution
    assert exports_dir.is_dir()

    exports_subdirs = [d for d in exports_dir.iterdir() if d.is_dir()]
    for d in exports_subdirs:
        for f in d.iterdir():
            dataset = pydicom.dcmread(f)
            # first test if we successfully changed the Patient ID to "Anonymous"
            assert dataset.data_element("PatientID").value == "Anonymous"
            # then test that we did not change the Study Date to an invalid date
            assert dataset.data_element("StudyDate").value != "20240435"
