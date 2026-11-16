"""Checks against the real built index (skipped until `momir build-data` has run).

These are the per-MV count snapshot and invariant checks from momir/verify.py,
so a filter regression fails `pytest` as well as `momir verify`.
"""

import pytest

from momir import paths, verify
from momir.db import CardDB

pytestmark = pytest.mark.skipif(not paths.DB_PATH.exists(), reason="run `momir build-data` first")


@pytest.fixture(scope="module")
def db():
    d = CardDB(paths.DB_PATH)
    yield d
    d.close()


def test_invariants(db):
    assert verify.check_invariants(db) == []


def test_counts_match_snapshot(db):
    snap = verify.load_snapshot(paths.SNAPSHOT_PATH)
    if not snap:
        pytest.skip("no snapshot recorded")
    assert verify.compare_snapshot(db, snap) == []
