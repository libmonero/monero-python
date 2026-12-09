# Security Policy

## Supported versions

Security fixes are made on `main` and included in a subsequent release. Older releases are not guaranteed to receive security fixes; use the latest release where possible.

<!-- --8<-- [start:reporting] -->
## Reporting a vulnerability

Please report vulnerabilities privately through [GitHub's private vulnerability reporting](https://github.com/libmonero/monero-python/security/advisories/new). Do not disclose vulnerability details in public issues.

If private reporting is unavailable, contact a repository maintainer privately before sharing technical details. Include the affected version, impact, and steps to reproduce, and remove secrets or personal data from any attached logs.
<!-- --8<-- [end:reporting] -->

## Verifying release provenance

<!-- --8<-- [start:provenance] -->
Release assets (the `.deb` and `.rpm` packages, the wheels and the coverage report) carry GitHub build provenance attestations, and the release lists their SHA256 sums in `SHA256SUMS`. Verify an asset with GitHub CLI:

```sh
gh attestation verify <asset-path> --repo libmonero/monero-python
```

or against the sums, of the assets that were downloaded:

```sh
sha256sum -c --ignore-missing SHA256SUMS
```
<!-- --8<-- [end:provenance] -->
