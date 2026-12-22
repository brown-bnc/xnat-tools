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

    return Path(__file__).parent / "xnat2bids"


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
    """An XNAT session used as test data"""

    project: str
    """The project the session belongs to"""
    subject: str
    """The subject of the given session"""
    id: str
    """The XNAT id of the given session"""
    suffix: str
    """The human readable suffix of the session"""


@pytest.fixture
def demodat_session():
    """Session #1 of the legacy study "BNC Demo Dataset" """

    project = "BNC_XNATTEST"
    subject = "005"
    id = "XNAT_E03533"
    suffix = "SESSION1"

    return Session(project, subject, id, suffix)


@pytest.fixture
def demodat_session2():
    """Session #2 of the legacy study "BNC Demo Dataset" """

    project = "BNC_XNATTEST"
    subject = "005"
    id = "XNAT_E03534"
    suffix = "SESSION2"

    return Session(project, subject, id, suffix)


@pytest.fixture
def eeg_session():
    """Session with EEG data"""

    project = "BNC_XNATTEST"
    subject = "BNC_METHODS"
    id = "XNAT_E03532"
    suffix = "01"
    return Session(project, subject, id, suffix)
