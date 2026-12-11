"""Provider adapter contracts and deliberately non-mutating defaults.

No live provider adapter is registered. Integrations remain unavailable until a
provider documents an API and the project pins an independently reviewed adapter.
"""
from dataclasses import dataclass
from typing import Protocol

from .provider_catalog import resolve_providers


@dataclass(frozen=True)
class ProviderCapability:
    provider_id: str
    execution: str
    documented_operation: str
    server_verification: str
    rationale: str


class ProviderAdapter(Protocol):
    capability: ProviderCapability

    def preflight(self, context: dict) -> dict: ...
    def execute(self, context: dict) -> dict: ...
    def verify(self, context: dict) -> dict: ...


class ManualOnlyAdapter:
    """Describes a manual official surface; it never opens or changes accounts."""

    def __init__(self, provider_id: str, capability: ProviderCapability):
        self.provider_id = provider_id
        self.capability = capability

    def preflight(self, context: dict) -> dict:
        return {
            "provider": self.provider_id,
            "status": "manual_operator_required",
            "ready_for_automated_execution": False,
            "required_operator_action": "Use only the documented provider UI described in the work order.",
        }

    def execute(self, context: dict) -> dict:
        raise RuntimeError(
            f"{self.provider_id} has no approved live adapter; automated account changes are disabled."
        )

    def verify(self, context: dict) -> dict:
        return {
            "provider": self.provider_id,
            "state": "unknown",
            "independently_verified": False,
            "reason": "No trusted provider-side verification adapter is configured.",
        }


class ProviderSimulator:
    """Deterministic test double; its outputs are always labelled simulated."""

    def __init__(self, provider_id: str):
        self.provider_id = provider_id

    def execute(self, context: dict) -> dict:
        if self.provider_id not in _CAPABILITIES:
            raise ValueError(f"Unknown provider: {self.provider_id}")
        if context.get("environment") != "test" or context.get("simulation") is not True:
            raise ValueError("Simulator requires environment=test and simulation=true.")
        return {
            "provider": self.provider_id,
            "result": "SIMULATED_ONLY",
            "provider_action_executed": False,
            "server_state": "unknown",
            "independently_verified": False,
        }


_CAPABILITIES = {
    "activision": ProviderCapability(
        "activision", "manual_official_account_ui", "platform_account_unlink_only", "unavailable",
        "Public help documents unlinking certain platform accounts, not a public API for CODM social links.",
    ),
    "facebook": ProviderCapability(
        "facebook", "manual_official_permission_settings", "revoke_app_authorization_only", "unavailable",
        "Removing an app authorization is not proof that CODM removed its game-side identity mapping.",
    ),
    "google": ProviderCapability(
        "google", "manual_official_permission_settings", "remove_google_connection_only", "unavailable",
        "Google connection removal is not proof that CODM removed its game-side identity mapping.",
    ),
    "apple": ProviderCapability(
        "apple", "manual_official_permission_settings", "stop_sign_in_with_apple_only", "unavailable",
        "Stopping Sign in with Apple is not proof that CODM removed its game-side identity mapping.",
    ),
    "game_center": ProviderCapability(
        "game_center", "manual_device_account_settings", "device_account_setting_only", "unavailable",
        "Device-wide Game Center sign-out is not a per-game unlink confirmation.",
    ),
    "codm_game_link": ProviderCapability(
        "codm_game_link", "official_support_only", "not_documented_as_supported", "unavailable",
        "COD Mobile Help says an Activision account linked in-game cannot be unlinked through the documented flow.",
    ),
}


def capability_matrix(provider_id="multiple"):
    selected = resolve_providers(provider_id)
    return [
        {
            "provider": item["id"],
            "execution": _CAPABILITIES[item["id"]].execution,
            "documented_operation": _CAPABILITIES[item["id"]].documented_operation,
            "server_verification": _CAPABILITIES[item["id"]].server_verification,
            "rationale": _CAPABILITIES[item["id"]].rationale,
            "live_adapter_registered": False,
            "automated_execution_enabled": False,
        }
        for item in selected
    ]


def get_adapter(provider_id):
    """Return the safe manual adapter. There are intentionally no live adapters."""
    if provider_id not in _CAPABILITIES:
        raise ValueError(f"Unknown provider: {provider_id}")
    return ManualOnlyAdapter(provider_id, _CAPABILITIES[provider_id])
