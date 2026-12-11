import pytest

from evo_unlink.unlink_lab import LinkStateLab, run_unlink_lifecycle_suite


def fixture(**overrides):
    data = {
        "case_id": "LOCAL-CASE",
        "test_only": True,
        "environment": "test",
        "simulation": True,
        "relationships": [
            {"account_alias": "TEST-ACCOUNT-001", "provider_id": "google", "state": "linked"}
        ],
    }
    data.update(overrides)
    return data


def test_simulated_unlink_requires_exact_confirmation_and_is_idempotent():
    lab = LinkStateLab.from_fixture(fixture())
    with pytest.raises(ValueError, match="confirmation"):
        lab.unlink("TEST-ACCOUNT-001", "google", "yes")
    phrase = lab.confirmation_phrase("TEST-ACCOUNT-001", "google")
    first = lab.unlink("TEST-ACCOUNT-001", "google", phrase)
    second = lab.unlink("TEST-ACCOUNT-001", "google", phrase)
    assert first["after"] == "unlinked"
    assert second["operation"] == "already_unlinked"
    assert lab.snapshot()["live_account_state_changed"] is False


def test_simulated_rollback_restores_only_fixture_state():
    lab = LinkStateLab.from_fixture(fixture())
    alias, provider = "TEST-ACCOUNT-001", "google"
    lab.unlink(alias, provider, lab.confirmation_phrase(alias, provider))
    phrase = f"SIMULATE-ROLLBACK:{lab.case_id}:{alias}:{provider}"
    result = lab.rollback(alias, provider, phrase)
    assert result["after"] == "linked"
    assert lab.snapshot()["relationships"][0]["state"] == "linked"


@pytest.mark.parametrize(
    "changes",
    [
        {"test_only": False},
        {"environment": "production"},
        {"simulation": False},
        {"relationships": [{"account_alias": "real-user", "provider_id": "google", "state": "linked"}]},
        {"relationships": [{"account_alias": "TEST-ACCOUNT-001", "provider_id": "unknown", "state": "linked"}]},
    ],
)
def test_fixture_rejects_non_test_or_invalid_relationships(changes):
    with pytest.raises(ValueError):
        LinkStateLab.from_fixture(fixture(**changes))


def test_lifecycle_suite_passes_and_has_no_live_side_effects():
    result = run_unlink_lifecycle_suite()
    assert result["failed"] == 0
    assert result["network_requests_sent"] is False
    assert result["live_provider_actions_executed"] is False
    assert result["live_account_state_changed"] is False
