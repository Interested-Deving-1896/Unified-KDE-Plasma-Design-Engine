# Architecture

## Design principle
Compose independently maintained KDE projects through manifests, contracts, and validation. Do not flatten the upstream ecosystem into a monolithic source tree.

## Logical layers
1. **Design foundation** — Qt styling, SVG/theme assets, Plasma libraries, and Qt platform integration.
2. **Workspace core** — shared workspace services and desktop-specific components.
3. **Form-factor shells** — desktop, mobile, Bigscreen, and minimal/nano shells remain distinct products with shared contracts where appropriate.
4. **User experience and setup** — welcome, first-run setup, developer tooling, menu editing, and package/update experiences.
5. **System integrations** — browser, systemd, package updates, and external service adapters.
6. **Configuration lifecycle** — profile capture, export/import, validation, preview, restore, and rollback.
7. **Assistance and automation** — diagnostic assistants and workspace MCP adapters with read/write boundaries.
8. **Engineering and verification** — build dependencies, cross-build utilities, tests, wallpaper assets, and CI validation.

## Integration topology
```text
KDE upstream repositories
        |
        v
Repository inventory + dependency/version manifests
        |
        v
Integration contracts and compatibility adapters
        |
        +--> Design system / workspace / form-factor shells
        +--> Configuration profile lifecycle
        +--> Setup, applications, system integrations
        |
        v
Build + static validation + compatibility test plans
        |
        v
Packaging and downstream integration (future, separately gated)
```

## Configuration feature direction
[KDE Bug 412906](https://bugs.kde.org/show_bug.cgi?id=412906) tracks the request to save the current layout as a new Global Theme package from System Settings. The desired workflow is a user-controlled export of selected configuration and Plasma layout/theme state, excluding secrets and transient or irrelevant files. This engine should eventually integrate with native Plasma Global Themes rather than silently copying a home directory.

[Konsave](https://github.com/Interested-Deving-1896/konsave) provides prior art for named profiles, save/apply, and import/export archives. [PlasmaConfSaver](https://github.com/Interested-Deving-1896/PlasmaConfSaver) provides prior art for saving/restoring a Plasma 5 desktop layout through a widget. Neither is assumed to satisfy current Plasma 6 APIs or security expectations without review.

## Dependency policy
- Record upstream repository, default branch, role, maturity, and integration mode.
- Add dependency edges only when supported by upstream build metadata or verified source inspection.
- Distinguish hard build dependencies from optional runtime integrations and documentation references.
- Pin revisions for reproducible builds in a later lock manifest; do not invent pins from repository names.
- Do not treat similarly named projects (such as plasma-framework and libplasma) as interchangeable without API/build-system evidence.

## Build strategy
Avoid a speculative superbuild. A future build engine should discover per-project build instructions, validate toolchain requirements, and build independent components in dependency order. Each project should retain its own upstream-compatible build process.

## Out of scope
- Copying upstream source into this repository.
- Changing upstream repositories or their default branches.
- Running privileged desktop configuration writes.
- Publishing packages, releases, images, or deployments.
- Triggering FSA mirror propagation.
