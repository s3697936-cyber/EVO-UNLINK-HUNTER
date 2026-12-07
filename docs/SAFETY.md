# Safety boundaries

This project is for a bounded assessment of test accounts and assets explicitly authorized by their owner.

## Allowed in this baseline
- Local file hashing and APK archive inventory.
- Read-only ADB device discovery.
- Manual recording of UI behavior.
- Evidence integrity checks.
- Analysis of documented authentication and account-linking behavior.
- Reports that separate observation, inference, and confirmed server-side behavior.

## Not implemented
- Authentication or authorization bypass.
- Extracting, replaying, or stealing tokens, cookies, passwords, or session material.
- Account takeover or changing links on accounts not owned by the tester.
- Brute force, rate-limit evasion, denial of service, or production automation.
- Claims of a bounty finding without reproducible evidence and scope confirmation.

## Evidence handling
Do not commit APKs, traffic captures, personal data, credentials, account identifiers, or authorization documents. Use aliases in logs. Keep raw evidence local, restrict file permissions, and redact before sharing.

## Stop conditions
Stop if the target is outside written scope, a real user's account is encountered, service instability appears, or an action could change a production account. Obtain renewed written scope before expanding activities.
