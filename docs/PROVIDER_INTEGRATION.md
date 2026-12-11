# Provider integration and test gates

## Current capability status

The current implementation intentionally has no live provider adapter and no trusted server-state oracle.

| Provider | Documented operation represented in this project | Does it prove CODM game unlink? |
|---|---|---|
| Activision Account Linking | Manual unlink of platform accounts actually shown in the Activision account page | No; not the same as CODM social identity unlink |
| Facebook | Manual removal of app/site authorization | No |
| Google | Manual removal of Sign in with Google / account connection / app access | No |
| Sign in with Apple | Manual stop-use action for the selected app/developer | No |
| Game Center | Manual device/account settings | No per-game unlink proof |
| CODM in-game Activision | Official support route; public help says this link cannot be unlinked through the documented flow | No supported unlink action documented |

Official references:

- Activision account linking: https://support.activision.com/articles/managing-your-activision-profile
- COD Mobile in-game Activision link: https://activision.helpshift.com/hc/en/3-cod-mobile/faq/94-how-do-i-link-my-activision-account-in-game/
- Google connected apps: https://support.google.com/accounts/answer/13533235
- Meta connected apps: https://www.meta.com/help/connected-experiences/1613279052885559/
- Sign in with Apple: https://support.apple.com/en-me/102571

## Run the local gates

```powershell
evo-unlink capabilities --provider multiple
evo-unlink preflight --scope scope.json --provider multiple --out evidence/preflight.json
```

A state-changing test scope must explicitly include:

```json
{
  "allowed_activities": ["static_apk_analysis", "provider_unlink_test"],
  "change_authorized": true,
  "rollback_plan": "A written, account-specific recovery plan of at least 20 characters.",
  "pre_change_state_evidence": ["evidence/baseline-link-state.png"]
}
```

The private authorization reference must also be real and non-placeholder. Do not put authorization documents, account identifiers, passwords, codes, cookies, or tokens in the repository. A preflight result of `ready_for_manual_operator_review` is not permission from the provider and does not enable automated execution.

## Adapter contract

A future provider adapter must implement `preflight(context)`, `execute(context)`, and `verify(context)`. It must not be enabled unless all of these conditions are met:

1. The provider publishes a supported interface for the exact relationship and action.
2. The interface is covered by the actual authorization scope and test account.
3. The adapter is reviewed for account ownership, rate limits, confirmation, rollback, and failure handling.
4. The verification method reads an authoritative state independent of the UI action result.
5. Integration tests demonstrate both successful and rejected outcomes without using real user accounts.

The current `ManualOnlyAdapter.execute()` deliberately raises an error. The simulator runs only with `environment=test` and `simulation=true`, and never claims a real action.

## Evidence model

`evidence-receipt` computes SHA-256 and size for a selected file. `verify-receipt` checks whether those bytes later match. This does not authenticate the source. The audit JSONL chain detects modifications to records but is not signed. A trusted provider attestation or independently controlled test-server oracle is still required before any positive server-side unlink claim.

## Current hard blocker

COD Mobile Help currently says the in-game Activision account link cannot be unlinked through the documented flow. The project therefore marks that relationship as not documented as supported and routes it to official support. Do not attempt to bypass the documented restriction or infer unlinkability from a provider permission being revoked.


The scope must also contain an `authorization_scope` object listing the exact provider IDs and actions explicitly covered by the authorization. For `--provider multiple`, all six IDs must be covered individually: `activision`, `facebook`, `google`, `apple`, `game_center`, and `codm_game_link`. The `actions` list must include `unlink_test`. Approval for one provider must not be assumed to cover another provider's identity system.
