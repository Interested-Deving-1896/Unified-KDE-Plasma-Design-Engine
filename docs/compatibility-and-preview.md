# Compatibility evidence and non-mutating previews

## Compatibility matrix

[compatibility-matrix.json](../manifests/compatibility-matrix.json) records independent targets: KDE Neon, KairoOS, Plasma Desktop, Bigscreen, Mobile, Nano, and Maui. Every target currently has unknown Plasma and Qt versions and an `unverified` status. This is intentional: repository names, branch names, and marketing claims are not compatibility evidence.

A target may move out of `unverified` only when the record includes exact Plasma and Qt versions plus reproducible evidence (for example, a successful build/test workflow on the target image, pinned toolchain metadata, and logs/artifacts). Unsupported and not-tested are distinct states. System-provisioning projects must not be represented as Plasma runtime components.

## Constrained JSON preview planner

Run:

```bash
python3 scripts/preview_costume.py path/to/costume.json
```

This original planning primitive accepts schema version 1 and only declarative string-list fields: `packages_add`, `packages_remove`, `repositories_add`, `repositories_remove`, `files_write`, and `files_remove`. It rejects hooks. It performs no writes, package-manager calls, repository access, subprocess execution, or privilege escalation.

## Penguins' Wardrobe v2 read-only preview

The v2 adapter reads a real Wardrobe recipe directory and resolves its accessory references:

```bash
python3 -m pip install -r requirements-preview.txt
python3 scripts/preview_wardrobe_v2.py \
  path/to/wardrobe/v2/costumes/my-desktop \
  --wardrobe-root path/to/wardrobe/v2 \
  --distribution trixie
```

The adapter uses PyYAML's `SafeLoader` (with duplicate-key rejection). It follows the documented recipe preference: `index.yaml`, then `index.yml`; if neither exists, it selects the requested distribution's `.yaml`/ `.yml` recipe. An `index` recipe's declared `distribution` or `distributions` list is checked against the requested codename. For fallback files, the adapter first checks an exact codename filename, then inspects YAML candidates and selects only a single file whose declared distribution list includes the requested codename. This supports upstream family filenames such as `debian.yaml` declaring `trixie`; ambiguous matches fail closed. Accessory names are resolved under the supplied v2 root, recursively, with cycle and path-traversal checks.

The preview reports package intent and maps regular files under `sysroot/` to their intended absolute destination paths. It does not read/copy file contents or apply overlays. Package availability is not checked.

**Fail-closed exclusions:** the adapter refuses recipes that contain non-empty `sequence.cmds`, repository configuration/update data, `finalize` content, `branding`, `packages.yaml`/`packages.yml`, `packages.preseed`, or a `scripts/` directory. It also rejects unknown recipe/sequence keys, duplicate YAML keys, malformed lists, symlinks in `sysroot/`, unsupported distribution declarations, and accessory cycles. These surfaces can mutate system configuration or execute code and require a separate reviewed design. No Tailor command is invoked.

This is a read-only planner, not a complete Tailor implementation, installer, compatibility certification, or proof of reversibility. It does not certify Penguins Tailor's `--dry-run` as side-effect-free; the upstream guide documents an `apt-get update` before simulation. Do not feed preview output to an apply mechanism.

## Evidence used for the v2 contract

- [Wardrobe v2 README](https://github.com/pieroproietti/penguins-wardrobe/blob/main/v2/README.md) documents `costumes/`, `accessories/`, `index.yaml`, distribution-specific fallback recipes, optional `packages.yaml`, `packages.preseed`, `sysroot/`, and scripts.
- [Wardrobe and Tailor user guide](https://github.com/pieroproietti/penguins-wardrobe/blob/main/v2/DOCS/wardrobe-users-guide.md) documents recipe metadata, `sequence.packages`, `sequence.accessories`, `sequence.cmds`, `sysroot/` copying, and the current Debian-family package backend.
- The upstream `colibri/index.yaml` and `accessories/multimedia/debian.yaml` provide concrete examples of the recipe and accessory structure.

## Remaining verification gates

- Resolve Tailor and Dexie-icons license/provenance questions with upstream maintainers.
- Retrieve KDE Store item 1324206 metadata directly from the store or its authoritative API; current page access remains unavailable.
- Add target-specific build images and pinned dependency/toolchain records before claiming Plasma/Qt support.
- Design a separate reviewed policy for any future support of repository operations, preseed, branding, scripts, shell commands, or actual sysroot application.
- Keep all installers, hooks, privileged changes, and live system mutations outside pull-request CI.
