# Task 120 · Guided model setup and early warning

2026-12-12, after [119](task_119_handover.md). Added [guided setup](../docs/model-endpoint.md#guided-setup)
to both installers and staged the script with the core and skills archives.
The menu uses the existing model helper for response validation. Failed checks
leave the saved profile intact. Offline prompt building now warns about missing
model prerequisites and generation checks the endpoint before writing prompts.

Inline review. The verified v2.4.0 helper and current setup script were installed
locally. The user reported a successful live response check. Offline status
confirmed GLM-5.3 with max reasoning and owner-only profile permissions. No
credential or live response is part of the checkout.

Local Dagger evidence and check passed (672 core tests passed, one skipped,
124 model tests passed, both optimizer dry runs). The extracted bundle passed
23 pytest-xdist tests. A Linux terminal replay with a local HTTP endpoint
confirmed the chat request path, model and max effort, Anthropic token budget,
and rejection of three HTTP 200 responses with invalid answers. Simulated
download tests exercised sh and PowerShell 7 on Linux. Native Windows and macOS
installer interaction remains unverified. Run hosted checks after pushing.
The v2.4.0 release and installed core binary are unchanged.

No D: mount. Workspace had 279 GiB free before testing. Removed the disposable
lc120 container and kept the 656 KiB Dagger evidence at /tmp/lc120-evidence.
