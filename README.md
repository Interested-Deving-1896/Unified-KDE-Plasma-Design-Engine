# Unified KDE Plasma Design Engine

A manifest-driven integration, design-system, configuration-lifecycle, and validation framework for KDE Plasma components and related tooling.

This repository is an **orchestration and integration layer**, not a wholesale copy or replacement of KDE upstream repositories. Upstream projects remain independently versioned and retain their own contribution, licensing, release, and governance processes.

## Goals

- Maintain a machine-readable inventory of KDE Plasma repositories and their integration roles.
- Preserve upstream repository boundaries and explicit dependency relationships.
- Unify design-system, shell, application, integration, and developer-tool concerns through documented contracts.
- Establish a safe configuration profile lifecycle: discover, select, export, validate, preview, restore, and rollback.
- Evaluate Konsave and PlasmaConfSaver as prior-art/integration references.
- Track optional design inputs (Tokamak, KDE Store, Dexie icons), Plasma extensions (Koi, Linexin Launcher), and isolated session tooling.
- Evaluate Penguins wardrobe/tailor as a separate, safety-gated system-provisioning adapter.
- Translate [KDE Bug 412906](https://bugs.kde.org/show_bug.cgi?id=412906) into a testable native Global Theme export requirement.
- Provide reproducible validation without requiring a running Plasma desktop.

## Architecture

| Domain | Representative projects |
|---|---|
| Design foundation | union, plasmasvg, plasma-framework, libplasma, plasma-integration |
| Workspace and desktop | plasma-workspace, plasma-desktop, plasma-tests |
| Form factors | plasma-mobile, plasma-bigscreen, plasma-nano |
| Setup and applications | plasma-welcome, plasma-setup, plasma-sdk, kmenuedit |
| System integration | plasma-systemd-integration, plasma-browser-integration, plasma-pk-updates |
| Configuration lifecycle | Konsave, PlasmaConfSaver, plasma-workspace, plasma-sdk |
| Assistance and automation | plasma-assist, workspace-recovery-assistant, workspace-mcp-server |
| Engineering and assets | xutils, kdesdk-devenv-dependencies, plasma-wallpaper-updater, plasma-workspace-wallpapers |

See [architecture](docs/architecture.md), [configuration lifecycle](docs/configuration-lifecycle.md), [security model](docs/security-model.md), [additional integrations](docs/additional-integrations.md), [repository manifest](manifests/repositories.json), [design resources](manifests/design-resources.json), [compatibility matrix](manifests/compatibility-matrix.json), [compatibility/preview guidance](docs/compatibility-and-preview.md), and [upstream license/provenance audit](docs/upstream-license-provenance-audit.md), and [reproducible target-build contracts](docs/reproducible-target-builds.md), and [target input discovery](docs/target-input-discovery.md), and [KairoOS source/panel-safety audit](docs/kairoos-source-audit.md), and [Plasma Studio/Exposition integration assessment](docs/plasma-studio-exposition-integration.md).

## Read-only Plasma panel preview

```bash
python3 scripts/preview_plasma_panel_layout.py examples/plasma-panel-layout.json
```

This validates and prints a restricted declarative panel layout. It does not inspect or change a live Plasma session, execute scripts, call DBus, or apply configuration. See [panel-layout preview documentation](docs/plasma-panel-layout-preview.md).

## Initial validation

```bash
python3 scripts/validate_manifest.py
python3 scripts/validate_build_profiles.py
python3 -m unittest discover -s tests -v
```

The Wardrobe v2 preview has a pinned parser dependency:

```bash
python3 -m pip install -r requirements-preview.txt
python3 scripts/preview_wardrobe_v2.py path/to/wardrobe/v2/costumes/my-desktop --wardrobe-root path/to/wardrobe/v2 --distribution trixie
```

These checks validate manifests and preview-planner safety contracts. They do **not** build KDE software or prove runtime compatibility. Target-build planning is tracked in `manifests/build-profiles.json`; both distribution profiles remain planning-only until immutable images, exact toolchains, source locks, and evidence are available. Build integration requires an upstream dependency and toolchain audit first.

## Governance and safety

- Do not vendor or rewrite upstream code without a per-project decision and license review.
- Do not infer that an upstream default branch is named `master`; use the recorded branch.
- Treat configuration backups as sensitive user data. Exclude credentials, private keys, tokens, browser secrets, and unrelated personal data by default.
- Preview and validate restore operations; require explicit user confirmation before changing the live desktop.
- Keep destructive operations, privileged writes, releases, deployments, and mirror propagation separately gated.

## Status

Initial architecture and inventory with a read-only Wardrobe v2 recipe-preview adapter. The manifest is a starting inventory, not a claim that every upstream project has been fully audited, built, or integrated.
