import requests

from xnat_tools.xnat_utils import establish_connection, get


def test_unauthorized_user_exception_handling(xnat_host, demodat_session):
    """Test unauthorized user HTTPError response"""

    connection = establish_connection("base_user", "bad_password")
    url = f"{xnat_host}/data/experiments/{demodat_session.id}"
    try:
        get(
            connection,
            url,
            params={
                "format": "json",
                "handler": "values",
                "columns": "project,subject_ID",
            },
        )
    except requests.HTTPError as e:
        assert e.response is not None and e.response.status_code == 401


def test_xnat_reachable_exception_handling(xnat_host, xnat_user, xnat_password):
    """Test unauthorized user HTTPError response"""

    session_id = "XNAT_BAD_SESSION"

    connection = establish_connection(xnat_user, xnat_password)
    url = f"{xnat_host}/data/experiments/{session_id}"
    try:
        get(
            connection,
            url,
            params={
                "format": "json",
                "handler": "values",
                "columns": "project,subject_ID",
            },
        )
    except requests.HTTPError as e:
        assert e.response is not None and e.response.status_code == 404
