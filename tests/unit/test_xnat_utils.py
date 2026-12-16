from xnat_tools.xnat_utils import establish_connection, filter_scans, get_project_subject_session


def phony_scan_data(scan_count=10):
    """Generates fake scan data to be used with filter_scans"""
    return [(f"{i}", f"Scan {i}") for i in range(1, scan_count + 1)]


def test_filter_scans():
    """Test filter_scans without a seqlist or a skiplist"""
    data = phony_scan_data()

    assert data == filter_scans(data)


def test_filter_scan_seqlist():
    """Test filter_scans with a seqlist"""
    data = phony_scan_data()
    seqlist = ["2", "4", "6"]

    result = filter_scans(data, seqlist=seqlist)
    expected_result = [x for x in data if str(x[0]) in seqlist]

    assert result == expected_result


def test_filter_scan_skiplist():
    """Test filter_scans with a skiplist"""
    data = phony_scan_data()
    skiplist = ["2", "4", "6"]

    result = filter_scans(data, skiplist=skiplist)
    expected_result = [x for x in data if str(x[0]) not in skiplist]

    assert result == expected_result


def test_filter_scan_seqlist_and_skiplist():
    """Test filter_scans with both a seqlist and a skiplist. Skiplist takes priority."""
    data = phony_scan_data()
    seqlist = ["1", "2", "3", "4", "5"]
    skiplist = ["2", "4", "6"]

    result = filter_scans(data, seqlist=seqlist, skiplist=skiplist)
    expected_result = [x for x in data if str(x[0]) in set(seqlist) - set(skiplist)]

    assert result == expected_result


def test_filter_scan_seqlist_discontinuity():
    """Test filter_scans when the scans have a discontinuity in ids"""
    data = phony_scan_data()

    # Delete the second element (index 1). Phony data should now be:
    #  [(1, "Scan 1"), (3, "Scan 3"), ...]
    del data[1]

    seqlist = ["1", "2", "4"]

    result = filter_scans(data, seqlist=seqlist)
    expected_result = [x for x in data if str(x[0]) in seqlist]

    assert result == expected_result


def test_fetch_proj_subj_sess(test_session, xnat_host, xnat_user, xnat_password):
    test_session_data, _, _ = test_session
    test_project, test_subject, test_session_id, test_session_suffix = test_session_data

    connection = establish_connection(xnat_user, xnat_password)
    project, subject, session_suffix = get_project_subject_session(
        connection,
        xnat_host,
        test_session_id,
        # NOTE: Testing with -1 ensures the label-parsing works correctly
        "-1",
    )

    assert project == test_project
    assert subject == test_subject
    assert session_suffix == test_session_suffix
