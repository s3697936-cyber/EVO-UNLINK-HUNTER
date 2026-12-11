"""Provider capability catalog for CODM account-link assessment.

This module describes supported user-facing management surfaces. It deliberately
contains no undocumented endpoints, credentials, browser automation, or unlink API.
"""
from copy import deepcopy

PROVIDERS = {
    "activision": {
        "id": "activision",
        "name": "Activision Account Linking",
        "relationship": "activision_managed_platform_link",
        "management_url": "https://support.activision.com/articles/managing-your-activision-profile",
        "automation": "manual_only",
        "authoritative_for": "Only the platform accounts visibly listed in Activision Account Linking.",
        "steps": [
            "Sign in to the Activision account belonging to the scoped test account.",
            "Open Account Linking and identify the exact platform account shown there.",
            "Use the displayed UNLINK action and review the confirmation before continuing.",
            "Record the provider's final confirmation and a redacted evidence reference.",
        ],
        "constraints": [
            "Activision documents individual platform unlinking at most once every 12 months.",
            "Active enforcement or suspicious login/unlink activity may restrict or deny a request.",
            "This procedure applies only to platform links exposed in Activision Account Linking; it does not imply that every CODM social login is managed here.",
        ],
    },
    "facebook": {
        "id": "facebook",
        "name": "Facebook",
        "relationship": "external_identity_or_app_authorization",
        "management_url": "https://www.facebook.com/settings/?tab=applications",
        "automation": "manual_only",
        "authoritative_for": "Facebook app/site authorization shown in the Facebook account settings.",
        "steps": [
            "Open Facebook Settings and review Apps and Websites.",
            "Locate the CODM/Activision entry only if it is actually listed.",
            "Review what access is being removed, then use Facebook's own removal control if appropriate.",
            "Separately verify the CODM account's in-game linked-account state; Facebook access revocation alone is not proof of game unlinking.",
        ],
        "constraints": [
            "Revoking Facebook app authorization and unlinking a CODM game identity are different operations.",
            "Do not assume an app entry exists or that removing it deletes game progress or the game-side identity mapping.",
        ],
    },
    "google": {
        "id": "google",
        "name": "Google Account / Sign in with Google",
        "relationship": "external_identity_or_app_authorization",
        "management_url": "https://myaccount.google.com/connections",
        "automation": "manual_only",
        "authoritative_for": "Google third-party app connections and Sign in with Google permissions.",
        "steps": [
            "Open Google Account > Security > Your connections to third-party apps & services.",
            "Find the exact CODM/Activision app entry and inspect its connection type.",
            "Use Google's own Stop using Sign in with Google or Remove access action only when that is the intended change.",
            "Separately verify the CODM account's in-game linked-account state; Google permission revocation alone is not proof of game unlinking.",
        ],
        "constraints": [
            "Google distinguishes Sign in with Google from Google Account Linking and other data-access grants.",
            "Removing a Google connection does not necessarily delete data already held by the game developer.",
            "Do not confuse Google Play Games profile association with OAuth app authorization.",
        ],
    },
    "apple": {
        "id": "apple",
        "name": "Apple Account / Sign in with Apple",
        "relationship": "external_identity_or_app_authorization",
        "management_url": "https://support.apple.com/en-me/102571",
        "automation": "manual_only",
        "authoritative_for": "Sign in with Apple app/developer authorization listed in Apple Account settings.",
        "steps": [
            "On an Apple device, open Settings > your name > Sign in with Apple.",
            "Select the exact app/developer entry if it is listed.",
            "Review the impact, then choose Delete / Stop Using only when intended.",
            "Separately verify the CODM account's in-game linked-account state; stopping Sign in with Apple is not proof of game-side unlinking.",
        ],
        "constraints": [
            "Stopping Sign in with Apple signs the user out of the app and may affect sign-in continuity.",
            "Some developers use one Apple sign-in across multiple apps; review the developer scope before confirming.",
            "This is not the same as Game Center.",
        ],
    },
    "game_center": {
        "id": "game_center",
        "name": "Apple Game Center",
        "relationship": "device_or_game_service_account",
        "management_url": "https://support.apple.com/en-ge/guide/iphone/iph3b2f23e83/ios",
        "automation": "manual_only",
        "authoritative_for": "Game Center sign-in and profile settings exposed by Apple OS settings.",
        "steps": [
            "Inspect the CODM in-game account/link settings first and record the exact Game Center state shown.",
            "Use Apple Settings > Game Center only to review the signed-in Game Center account and available controls.",
            "Do not treat device-wide Game Center sign-out as a per-game unlink operation.",
            "If no per-game unlink control is exposed in CODM, stop and use the game's official support route.",
        ],
        "constraints": [
            "Apple's documented Game Center settings include account sign-out and profile controls; these do not establish that a specific CODM game link was removed.",
            "Game Center and Sign in with Apple are separate services.",
        ],
    },
    "codm_game_link": {
        "id": "codm_game_link",
        "name": "CODM in-game linked-account entry",
        "relationship": "game_managed_account_link",
        "management_url": "https://activision.helpshift.com/hc/en/3-cod-mobile/",
        "automation": "manual_only",
        "authoritative_for": "Only the link state and actions explicitly exposed by the installed CODM Global client or official CODM support.",
        "steps": [
            "Open CODM Global using the scoped test account and inspect its account/link settings.",
            "Record the provider names exactly as displayed; do not infer provider identity from an icon or remembered login method.",
            "Use only a documented in-game unlink control or an official support workflow that applies to this account.",
            "Capture the provider confirmation and then obtain independent server-side confirmation if the program supplies it.",
        ],
        "constraints": [
            "COD Mobile Help says an Activision account linked in-game cannot be unlinked through the documented flow; verify current support guidance for the exact account and build.",
            "Available social sign-in providers can vary by game build, region, platform, and account history.",
            "A login button, local logout, cache clear, or removed provider permission is not proof that the game-side account association changed.",
        ],
    },
}

def list_providers():
    """Return stable provider metadata without mutable internal references."""
    return [deepcopy(PROVIDERS[key]) for key in sorted(PROVIDERS)]

def get_provider(provider_id):
    """Return one provider descriptor or raise a useful validation error."""
    if provider_id not in PROVIDERS:
        raise ValueError(
            f"Unknown provider {provider_id!r}. Choose one of: {', '.join(sorted(PROVIDERS))}, multiple."
        )
    return deepcopy(PROVIDERS[provider_id])

def resolve_providers(provider_id):
    """Resolve a single provider or the complete multi-provider assessment set."""
    if provider_id == "multiple":
        return list_providers()
    return [get_provider(provider_id)]
