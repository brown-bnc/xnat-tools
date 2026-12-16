import pytest

from tests.helpers import reset_directory, run_app, series_idx
from xnat_tools.dicom_export import app as export_app
from xnat_tools.run_heudiconv import app as heudi_app


def test_dicom_export(xnat_user, xnat_password, xnat_bids_root, xnat_host, demodat_session):
    """Integration test for xnat-dicom-export"""

    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target session data
    session_id = demodat_session.id
    # TODO: Build this off of the session fixture instead of hard-coding
    export_dir = (
        xnat_bids_root / "bnc" / "study-xnattest" / "xnat-export" / "sub-005" / "sess-session1"
    )

    # ---------- Test for successful execution ----------

    run_app(
        export_app,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password}"
        f"-S {demodat_session.suffix} -i 10",
    )
    assert any(export_dir.glob("*/*.IMA")) or any(export_dir.glob("*/*.dcm"))

    subdirs = [d for d in export_dir.iterdir() if d.is_dir()]
    assert len(subdirs) == 1
    for d in subdirs:
        for f in d.iterdir():
            idx = series_idx(f)
            assert idx == "10"

    # ---------- Test that default overwrite flag is NOT wiping the xnat-export directory ----------

    run_app(
        export_app,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} -i 8 -v",
    )

    subdirs = [d for d in export_dir.iterdir() if d.is_dir()]
    assert len(subdirs) == 2
    for d in subdirs:
        for f in d.iterdir():
            idx = series_idx(f)
            assert idx in ["8", "10"]

    # ---------- Test that overwrite flag is wiping the xnat-export directory ----------

    run_app(
        export_app,
        f"{session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password}-v -i 10 --overwrite",
    )

    subdirs = [d for d in export_dir.iterdir() if d.is_dir()]
    assert len(subdirs) == 1
    for d in subdirs:
        for f in d.iterdir():
            idx = series_idx(f)
            assert idx == "10"


def test_heudiconv(xnat_bids_root, demodat_session):
    """Integration test for running the run-heudiconv executable on the output
    of xnat-dicom-export"""

    # TODO #186: This test relies on the previous test (test_dicom_export) seeding the
    # TODO #186: xnat_bids_root directory. This needs to seed its own dicom export to be independent

    # Define target session data
    project = demodat_session.project
    subject = demodat_session.subject
    session_suffix = demodat_session.suffix
    session_dir = xnat_bids_root / "bnc" / "study-xnattest" / "bids" / "sub-005" / "sess-session1"

    # ---------- Test for successful execution ----------

    run_app(
        heudi_app,
        f"{project} {subject} {xnat_bids_root} --session-suffix {session_suffix}",
    )

    assert any(session_dir.glob("*/*.json")) or any(session_dir.glob("*/*.nii.gz"))

    # ---------- Test for RuntimeError Heudiconv doesn't allow overwrite ----------

    with pytest.raises(RuntimeError, match="No DICOM directories left"):
        run_app(
            heudi_app,
            f"{project} {subject} {xnat_bids_root} --session-suffix {session_suffix}",
            catch_exceptions=False,
        )

    # ---------- Test overwrite is working ----------

    run_app(
        heudi_app,
        f"{project} {subject} {xnat_bids_root} --session-suffix {session_suffix} --overwrite",
        catch_exceptions=False,
    )
