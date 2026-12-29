# samsung-apps-port
Personal build scripts that make the official Samsung Notes and Samsung My Files
APKs run on a non-Samsung phone. The workflow downloads the original APKs from
Samsung's Galaxy Store at build time, checks Samsung's signature, patches them
(see PATCHES.md) and re-signs both with one personal key.
Nothing from Samsung is stored in this repository.

Run: Actions -> port-samsung-apps -> Run workflow.
Secrets: KEYSTORE_BASE64, KEYSTORE_PASS, KEY_ALIAS, KEY_PASS.
