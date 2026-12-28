# Compatibility evidence and non-mutating previews

## Compatibility matrix

[compatibility-matrix.json](../manifests/compatibility-matrix.json) records independent targets: KDE Neon, KairoOS, Plasma Desktop, Bigscreen, Mobile, Nano, and Maui. Every target currently has unknown Plasma and Qt versions and an `unverified` status. This is intentional: repository names, branch names, and marketing claims are not compatibility evidence.

A target may move out of `unverified` only when the record includes exact Plasma and Qt versions plus reproducible evidence (for example, a successful build/test workflow on the target image, pinned toolchain metadata, and logs/artifacts). Unsupported and not-tested are distinct states. System-provisioning projects must not be represented as Plasma runtime components.

## Costume preview planner

Run:

```bash
python3 scripts/preview_costume.py path/to/costume.json
```

The planner accepts schema version 1 and only the declarative string-list fields `packages_add`, `packages_remove`, `repositories_add`, `repositories_remove`, `files_write`, and `files_remove`. It rejects hooks. It prints a plan and performs no writes, package-manager calls, repository access, subprocess execution, or privilege escalation.

This is a deliberately constrained planning primitive, not a complete Penguins Wardrobe/Tailor adapter. It does not establish that a path is safe, that a package exists, or that a change is reversible. Do not feed its output to an apply mechanism. In particular, it does not certify Penguins Tailor's existing `--dry-run` as side-effect-free; the known package metadata refresh remains a separate issue.

## Remaining verification gates

- Resolve Tailor and Dexie-icons license/provenance questions with upstream maintainers.
- Retrieve KDE Store item 1324206 metadata directly from the store or its authoritative API; current page access remains unavailable.
- Add target-specific build images and pinned dependency/toolchain records before claiming Plasma/Qt support.
- Review actual wardrobe schema and file/path semantics before extending the preview planner.
- Keep all installers, hooks, privileged changes, and live system mutations outside pull-request CI.
