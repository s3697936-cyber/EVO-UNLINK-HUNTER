"""Deterministic local-only provider-link lifecycle simulator.

This module mutates only an in-memory fixture. It has no network client, file
write path, credential support, or live provider integration.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .provider_catalog import resolve_providers

_ALIAS = re.compile(r"^TEST-[A-Z0-9_-]{3,48}$")
_ALLOWED_STATES = {"linked", "unlinked"}


@dataclass
class LinkStateLab:
    case_id: str
    _states: dict[tuple[str, str], str] = field(default_factory=dict)
    _history: list[dict] = field(default_factory=list)

    @classmethod
    def from_fixture(cls, fixture: dict) -> "LinkStateLab":
        if not isinstance(fixture, dict):
            raise ValueError("Fixture must be a JSON object.")
        if fixture.get("test_only") is not True or fixture.get("environment") != "test":
            raise ValueError("Only test_only=true and environment=test fixtures are accepted.")
        if fixture.get("simulation") is not True:
            raise ValueError("simulation=true is required; this lab never runs live actions.")
        case_id = fixture.get("case_id")
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError("A non-empty case_id is required.")
        relationships = fixture.get("relationships")
        if not isinstance(relationships, list) or not relationships:
            raise ValueError("At least one synthetic relationship is required.")
        lab = cls(case_id=case_id.strip())
        for item in relationships:
            if not isinstance(item, dict):
                raise ValueError("Each relationship must be an object.")
            alias, provider, state = (
                item.get("account_alias"), item.get("provider_id"), item.get("state")
            )
            if not isinstance(alias, str) or not _ALIAS.fullmatch(alias):
                raise ValueError("Account aliases must use synthetic TEST- identifiers.")
            try:
                resolve_providers(provider)
            except (ValueError, TypeError) as exc:
                raise ValueError(f"Unknown provider_id: {provider}") from exc
            if provider == "multiple":
                raise ValueError("Each relationship must name exactly one provider.")
            if state not in _ALLOWED_STATES:
                raise ValueError("Relationship state must be linked or unlinked.")
            key = (alias, provider)
            if key in lab._states:
                raise ValueError("Duplicate account/provider relationship in fixture.")
            lab._states[key] = state
        return lab

    def _require_relationship(self, account_alias: str, provider_id: str) -> tuple[str, str]:
        key = (account_alias, provider_id)
        if key not in self._states:
            raise ValueError("Relationship is not present in this synthetic fixture.")
        return key

    def confirmation_phrase(self, account_alias: str, provider_id: str) -> str:
        self._require_relationship(account_alias, provider_id)
        return f"SIMULATE-UNLINK:{self.case_id}:{account_alias}:{provider_id}"

    def unlink(self, account_alias: str, provider_id: str, confirmation: str) -> dict:
        key = self._require_relationship(account_alias, provider_id)
        expected = self.confirmation_phrase(account_alias, provider_id)
        if confirmation != expected:
            raise ValueError("Exact simulation confirmation phrase is required.")
        before = self._states[key]
        if before == "unlinked":
            return self._result(account_alias, provider_id, "already_unlinked", before, before)
        self._states[key] = "unlinked"
        self._history.append({
            "operation": "simulated_unlink", "account_alias": account_alias,
            "provider_id": provider_id, "before": before, "after": "unlinked",
        })
        return self._result(account_alias, provider_id, "simulated_unlink", before, "unlinked")

    def rollback(self, account_alias: str, provider_id: str, confirmation: str) -> dict:
        key = self._require_relationship(account_alias, provider_id)
        expected = f"SIMULATE-ROLLBACK:{self.case_id}:{account_alias}:{provider_id}"
        if confirmation != expected:
            raise ValueError("Exact simulation rollback phrase is required.")
        before = self._states[key]
        if before == "linked":
            return self._result(account_alias, provider_id, "already_linked", before, before)
        self._states[key] = "linked"
        self._history.append({
            "operation": "simulated_rollback", "account_alias": account_alias,
            "provider_id": provider_id, "before": before, "after": "linked",
        })
        return self._result(account_alias, provider_id, "simulated_rollback", before, "linked")

    def snapshot(self) -> dict:
        relationships = [
            {"account_alias": alias, "provider_id": provider, "state": state}
            for (alias, provider), state in sorted(self._states.items())
        ]
        return {
            "suite": "provider_link_lifecycle_simulator",
            "case_id": self.case_id,
            "environment": "in_memory_simulation",
            "relationships": relationships,
            "history": list(self._history),
            "network_requests_sent": False,
            "credentials_used": False,
            "live_provider_actions_executed": False,
            "live_account_state_changed": False,
            "server_state": "simulated_only",
            "independently_verified": False,
        }

    def _result(self, alias: str, provider: str, operation: str, before: str, after: str) -> dict:
        return {
            "case_id": self.case_id,
            "account_alias": alias,
            "provider_id": provider,
            "operation": operation,
            "before": before,
            "after": after,
            "simulation_only": True,
            "network_requests_sent": False,
            "live_provider_action_executed": False,
            "live_account_state_changed": False,
            "server_state": "simulated_only",
        }


def run_unlink_lifecycle_suite() -> dict:
    """Exercise unlink, idempotency, rejection, and rollback on synthetic data."""
    lab = LinkStateLab.from_fixture({
        "case_id": "LOCAL-LINK-LAB",
        "test_only": True,
        "environment": "test",
        "simulation": True,
        "relationships": [
            {"account_alias": "TEST-ACCOUNT-001", "provider_id": "google", "state": "linked"}
        ],
    })
    alias, provider = "TEST-ACCOUNT-001", "google"
    first = lab.unlink(alias, provider, lab.confirmation_phrase(alias, provider))
    duplicate = lab.unlink(alias, provider, lab.confirmation_phrase(alias, provider))
    rejected = False
    try:
        lab.rollback(alias, provider, "wrong-confirmation")
    except ValueError:
        rejected = True
    rollback = lab.rollback(alias, provider, f"SIMULATE-ROLLBACK:{lab.case_id}:{alias}:{provider}")
    snapshot = lab.snapshot()
    checks = {
        "unlink_transition": first["after"] == "unlinked",
        "unlink_idempotency": duplicate["operation"] == "already_unlinked",
        "confirmation_required": rejected,
        "rollback_transition": rollback["after"] == "linked",
        "no_live_side_effects": (
            snapshot["network_requests_sent"] is False
            and snapshot["live_provider_actions_executed"] is False
            and snapshot["live_account_state_changed"] is False
        ),
    }
    return {
        **snapshot,
        "checks": [{"id": name, "passed": passed} for name, passed in checks.items()],
        "passed": sum(checks.values()),
        "failed": len(checks) - sum(checks.values()),
        "interpretation": "Passing validates this in-memory simulator only, not CODM or any provider implementation.",
    }
