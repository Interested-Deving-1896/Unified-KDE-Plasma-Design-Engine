# KairoOS source and panel-safety audit

**Research date:** 2026-12-30  
**Scope:** Read-only inspection of the account's KairoOS fork and public upstream build documentation. No scripts were executed, no repositories were cloned, and no images or packages were installed.

## Findings

### 1. Current repository contents do not establish a reproducible OS build

The account's `Interested-Deving-1896/KairoOS` repository is a fork of `GaelRomay/KairoOS`. Its README describes a web-based OS based on the Plasmium interface and ThoriumOS with Brunch. The inspected root-level files include a short README, a historical `Desktop install.readme`, and `kairo-panel.js`. The inspected `package.json`, `index.html`, and web-app manifest paths are absent. This limited path inspection is not a complete tree inventory, but it provides no evidence of a current web-app build pipeline or a reproducible distribution-image pipeline.

The historical installation notes refer to KairoOS 15.1+, Plasmium 5.1 (2021 public build), a Debian Bullseye Linux environment, and Plasma shell commands. The panel script itself identifies Plasmium Aggregator 5.1, Latte Dock, and Plasma 5. These references are historical dependency clues, not proof that those versions remain supported or compatible with current Plasma.

### 2. Critical non-destructive-import blocker in `kairo-panel.js`

The script begins by obtaining all existing Plasma panels and calling `remove()` on each one. It then creates a new bottom panel and configures Kickoff, Task Manager, System Tray, and Digital Clock widgets.

The historical install notes invoke this script through the Plasma shell scripting interface. Therefore, running the documented command is not a harmless theme preview: it removes the user's existing panels before constructing a replacement. This is a destructive desktop-configuration action and can discard a user's current panel layout.

**Required handling:**

- Never execute this script automatically as part of discovery, import, preview, or CI.
- Never treat it as a passive theme asset.
- Keep the source quarantined as untrusted configuration automation until independently reviewed.
- If KairoOS panel migration is desired, implement a separate declarative importer that previews the exact target panel/widget changes, preserves existing panel state, supports backup and rollback, and requires explicit user confirmation before any live write.
- Add tests proving that the preview path does not execute JavaScript, invoke Plasma DBus methods, or mutate user configuration.

No such importer or migration is implemented by this audit.

### 3. ThoriumOS and Brunch are independent build systems

ThoriumOS's developer guide describes a ChromiumOS source workflow using the `repo` tool and a dedicated chroot. Its documented setup includes creating that chroot and building inside it. This is not a normal CMake/KDE build environment.

Brunch describes itself as a framework for producing a generic x86_64 ChromeOS image from an official recovery image. Its build documentation lists kernel preparation/build stages and a final root-required package build step. The Brunch project also documents hardware/recovery compatibility constraints and warns about data-loss risks associated with installation.

These sources establish that ThoriumOS and Brunch must be treated as distinct, separately versioned inputs and workflows if KairoOS still depends on them. They do not establish which exact revisions or release combination KairoOS intends to use.

No chroot, privileged build, recovery-image processing, disk operation, or installation was performed.

## Current classification and blockers

KairoOS remains `unclassified-project`, `planning`, and `execution_enabled: false`.

Before implementation can safely proceed, the project owner must confirm:

1. Whether the intended product is a web interface, Plasma desktop customization, ThoriumOS/ChromeOS derivative, or another deliverable.
2. Whether Plasmium, Latte Dock, Plasma 5, ThoriumOS, and Brunch remain required dependencies.
3. The canonical repositories, exact supported revisions, source ownership, license/provenance, supported hardware, and intended release artifacts.
4. Whether the panel layout should replace an existing desktop layout or be offered as an opt-in, reversible import. The default must preserve the user's existing panels.

Do not substitute KDE neon as the KairoOS build base without evidence. KDE neon remains a separate candidate development environment for KDE/Qt work.

## Evidence

- [Account KairoOS fork](https://github.com/Interested-Deving-1896/KairoOS)
- [Fork parent](https://github.com/GaelRomay/KairoOS)
- [KairoOS panel script](https://github.com/Interested-Deving-1896/KairoOS/blob/main/kairo-panel.js)
- [ThoriumOS developer guide](https://thorium.rocks/docs/thoriumos.html)
- [Brunch build guide](https://github.com/sebanc/brunch/blob/main/Readme/Building.md)
- [Brunch project README](https://github.com/sebanc/brunch/blob/main/README.md)

## Safety statement

This audit is documentation and metadata maintenance only. It did not execute untrusted scripts, change a Plasma session, alter files on a live system, install packages, pull or run container images, build an OS image, sign or publish artifacts, or deploy anything.
