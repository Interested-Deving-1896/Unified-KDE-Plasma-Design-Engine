# Target input discovery: KDE neon and KairoOS

**Research date:** 2026-12-29  
**Scope:** Public metadata and documentation review only. No source repositories were cloned, no images were pulled, and no build or installer commands were executed.

## Executive findings

- KDE neon has an authoritative development environment path: its official site points contributors to daily container images, and KDE's container documentation lists the image flavours and registry names. The published tags are mutable names; this audit did not resolve or verify an immutable OCI manifest digest. They are candidate development environments, not yet pinned reproducible build inputs.
- The repository `Interested-Deving-1896/KairoOS` is a fork of `GaelRomay/KairoOS`. Its repository description and README identify it as a web-based OS based on the Plasmium interface and ThoriumOS with Brunch. It is not currently evidenced as a standalone Linux distribution with its own release image or reproducible build pipeline. The target profile must remain planning-only until its intended role and source-of-truth are confirmed.
- **KaOS is a separate project, not KairoOS.** Its official November 2026 release notes state that the Plasma desktop has been removed from the distribution repositories and the shipped desktop is Niri/Noctalia. It may still be relevant as a Qt/KDE application packaging reference, but it is not an appropriate proxy for the KairoOS target or a current Plasma desktop baseline.

## KDE neon: verified candidate environment

Official references:

- [KDE neon development page](https://neon.kde.org/develop): describes KDE neon's unstable and testing archives as packages built on its CI system directly from Git, and links to its packaging repositories and build server.
- [KDE neon download/developer page](https://neon.kde.org/download/develop): documents 64-bit User, Testing, Unstable, and Developer live images, with the Developer edition described as Unstable plus development libraries. It also says KDE neon container images are built daily.
- [KDE community container documentation](https://community.kde.org/Neon/Containers): lists these registry references:
  - `invent-registry.kde.org/neon/docker-images/plasma:unstable`
  - `invent-registry.kde.org/neon/docker-images/plasma:testing`
  - `invent-registry.kde.org/neon/docker-images/plasma:user`
  - `invent-registry.kde.org/neon/docker-images/plasma:developer`
  - corresponding `all` flavours for each tag.
- [KDE neon FAQ](https://neon.kde.org/faq.php): currently describes KDE neon as based on Ubuntu LTS 24.04.

Interpretation and remaining gates:

1. The `plasma:developer` image is the most plausible first candidate for a KDE/Qt development environment because the official page describes the Developer edition as including development libraries. This is a candidate, not a selected or verified pin.
2. The container documentation says images are built daily and uses mutable tags. A tag cannot be treated as an immutable input. Before any build profile can be pinned, resolve the exact registry manifest digest and record the retrieval time, architecture, image configuration, and provenance.
3. The live/install ISO and container images serve different purposes. Do not use a live ISO reference as a substitute for a container build environment.
4. The current Ubuntu LTS description is not sufficient to assert the exact Ubuntu package snapshot, Neon archive state, Qt/KF/Plasma versions, compiler, CMake, Ninja, or transitive dependencies. These must be captured from a chosen immutable image and explicit package/source locks.
5. KDE neon is a fast-moving continuous-deployment project. Reproducibility requires freezing the full dependency closure and package repository state, not merely pinning the container image.

No container registry digest was retrieved or verified during this research. The KDE neon profile therefore remains `planning`, with execution disabled.

## KairoOS: source identity and classification

The account's repository is:

- [Interested-Deving-1896/KairoOS](https://github.com/Interested-Deving-1896/KairoOS)
- Fork parent: [GaelRomay/KairoOS](https://github.com/GaelRomay/KairoOS)

Observed GitHub metadata for the account's fork:

- Description: "Web-based OS based on the Plasmium Interface and ThoriumOS with Brunch".
- Fork parent: `GaelRomay/KairoOS`.
- Default branch: `main`.
- Last reported push: 2025-05-20.
- No GitHub releases were listed at the time of inspection.
- The README repeats the web-based OS description.
- The `Desktop install.readme` refers to KairoOS 15.1 or newer, Plasmium 5.1 (2021 public release), a Debian Bullseye Linux environment, and Plasma shell commands. This is historical setup documentation, not a reproducible OS build specification.

These facts establish a likely project lineage but do not establish the present intended architecture, supported hardware, source ownership, upstream component revisions, release process, or a supported build command. In particular, the repository's fork status does not by itself establish that this fork is the canonical upstream for every component.

Required decisions and evidence before any build implementation:

1. Confirm whether this KairoOS project is the intended target for this engine and whether it should be represented as an OS image, a web-based interface layer, a ChromeOS/ThoriumOS customization, or a Plasma integration.
2. Identify canonical repositories and immutable commits for ThoriumOS, Brunch, Plasmium, and every additional component actually required.
3. Establish supported architectures and hardware/device constraints from authoritative project documentation.
4. Establish an officially supported release identity and reproducible build process, including licensing/provenance and artifact checksums.
5. Only then define a dedicated target contract. Do not assume that the KDE neon Ubuntu container is a valid build base for a ChromeOS/ThoriumOS-derived target.

Until those points are resolved, the KairoOS profile stays `planning` and non-executable.

## Avoiding the KaOS/KairoOS name collision

[KaOS](https://www.kaosx.us/) is a separate independent Linux distribution. Its official [KaOS 2026.11 release notes](https://www.kaosx.us/news/2026/kaos11/) state that the Plasma desktop was removed from the distribution repositories following the Plasma 6.8 release and describe Niri/Noctalia as the desktop shell. The same notes describe Qt/KDE applications and KDE Frameworks packages still being shipped.

Therefore:

- Do not silently substitute KaOS for KairoOS.
- Do not use KaOS as evidence that the account's KairoOS fork has a Linux distribution base.
- If KaOS is later added as an independent compatibility or packaging target, give it a separate target ID and an explicit scope that reflects its current desktop direction.

## Safety and validation boundary

This discovery work is documentation and manifest maintenance only. It does not:

- pull or run container images;
- clone, build, or execute KairoOS, ThoriumOS, Brunch, Plasmium, or KDE source;
- install packages or run provisioning scripts;
- enable privileged or nested-container execution;
- publish images, sign artifacts, deploy, or modify any live system.

Both build profiles remain `planning`; `execution_enabled` remains `false`. Contract validation confirms the manifest structure only and does not certify a target build.


## KairoOS source-level safety finding (2026-12-30)

A read-only inspection of the account fork's `kairo-panel.js` found a critical destructive behavior: it enumerates all current Plasma panels and calls `remove()` on each before creating a replacement bottom panel. The historical `Desktop install.readme` invokes this script through the Plasma shell scripting interface. It must not be executed or auto-imported as a theme asset. Any future panel integration must be a separate declarative, non-destructive, previewable, backup-capable, reversible, user-confirmed migration. See [KairoOS source and panel-safety audit](kairoos-source-audit.md).

The script identifies Plasmium Aggregator 5.1, Latte Dock, and Plasma 5. This is a legacy dependency clue, not evidence of current support or Plasma 6 compatibility. The account fork's inspected root paths did not include `package.json`, `index.html`, or a web-app manifest; this limited inspection does not prove those files are absent from every subdirectory, but no current web build pipeline was established.

ThoriumOS's documented `repo`/chroot workflow and Brunch's separate recovery-image/kernel/root-required build stages further demonstrate that any ChromeOS-derived target needs its own source lock, hardware/recovery matrix, toolchain and safety contract. Do not assume the KDE neon development container is a valid KairoOS build base. No such build or privileged workflow was run.

References: [ThoriumOS developer guide](https://thorium.rocks/docs/thoriumos.html), [Brunch build guide](https://github.com/sebanc/brunch/blob/main/Readme/Building.md), [Brunch project README](https://github.com/sebanc/brunch/blob/main/README.md).
