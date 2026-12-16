import os
from pathlib import Path
from typing import NamedTuple

import pytest
from dotenv import load_dotenv

# Pytest will load this file before any of the tests automatically
# The test fixtures are "asked for" by each test that needs them

load_dotenv()


@pytest.fixture
def xnat_bids_root():
    """The root directory to store the bids data"""

    return Path("data/xnat2bids")
    # return Path("tests/xnat2bids")


# -------------------- USER FIXTURES --------------------


@pytest.fixture
def xnat_user():
    """The XNAT username to authenticate with"""
    return os.environ.get("XNAT_USER", "")


@pytest.fixture
def xnat_password():
    """The XNAT password to authenticate with"""
    return os.environ.get("XNAT_PASS", "")


@pytest.fixture
def xnat_host():
    return "https://xnat.bnc.brown.edu"


@pytest.fixture
def fake_host():
    return "https://example.com/xnat"


# -------------------- SESSION FIXTURES --------------------


class Session(NamedTuple):
    """The project the session belongs to"""

    project: str
    """The subject of the given session"""
    subject: str
    """The XNAT id of the given session"""
    id: str
    """The human readable suffix of the session"""
    suffix: str


@pytest.fixture
def demodat_session():
    """Legacy BNC demo session: project, subject, session, session_suffix"""
    return (
        # TODO: The values here are UPPER_CASE in XNAT but the callers use them in globs
        # TODO: The globs should lowercase them as that's something the code actually does
        os.environ.get("XNAT_PROJECT", "bnc_demodat"),
        os.environ.get("XNAT_SUBJECT", "005"),
        os.environ.get("XNAT_SESSION", "XNAT_E00114"),
        os.environ.get("XNAT_SESSION_SUFFIX", "session1"),
    )


@pytest.fixture
def demodat_session2():
    """Legacy BNC demo session: project, subject, session, session_suffix"""
    return (
        # TODO: The values here are UPPER_CASE in XNAT but the callers use them in globs
        # TODO: The globs should lowercase them as that's something the code actually does
        os.environ.get("XNAT_PROJECT", "bnc_demodat"),
        os.environ.get("XNAT_SUBJECT", "005"),
        os.environ.get("XNAT_SESSION", "XNAT_E00152"),
        os.environ.get("XNAT_SESSION_SUFFIX", "session2"),
    )


@pytest.fixture
def eeg_session():
    """BNC Test Session with EEG data"""

    project = "BNC_XNATTEST"
    subject = "BNC_METHODS"
    id = "XNAT_E03532"
    suffix = "01"
    return Session(project, subject, id, suffix)
