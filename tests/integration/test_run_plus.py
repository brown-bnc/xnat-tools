from typer.testing import CliRunner

from tests.helpers import reset_directory, run_app
from xnat_tools.xnat2bids import app as xnat2bids

runner = CliRunner()


def test_run_plus(xnat_user, xnat_password, xnat_bids_root, demodat_session):
    """Integration test for sequence list"""

    # Reset the xnat_bids_root directory
    reset_directory(xnat_bids_root)

    # Define target session
    # TODO: Can these be whatever? Or are they specific to a given session?
    seqlist = ["10", "11"]
    skiplist = ["6"]

    # Define target files
    exports_dir = (
        xnat_bids_root / "bnc" / "study-xnattest" / "xnat-export" / "sub-005" / "ses-session1"
    )
    task_name = "func-bold_task-checks_run"

    # Run xnat2bids
    run_app(
        xnat2bids,
        f"{demodat_session.session_id} {xnat_bids_root} -u {xnat_user} -p {xnat_password} "
        f"-i {' -i '.join(seqlist)} -s {' -s '.join(skiplist)}",
    )

    assert exports_dir.is_dir()
    for i in range(1, len(seqlist) + 1):
        assert (exports_dir / f"{task_name}-{i:02}").is_dir()
