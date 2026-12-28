# Upstream license and provenance audit

Review date: 2026-12-28

This is a metadata and documentation review only. No upstream code or icon assets were downloaded into this repository, copied, built, installed, or executed.

## penguins-tailor

Sources:
- [Upstream repository metadata](https://api.github.com/repos/pieroproietti/penguins-tailor)
- [Upstream README](https://github.com/pieroproietti/penguins-tailor/blob/main/README.md)
- [Root LICENSE path](https://github.com/pieroproietti/penguins-tailor/blob/main/LICENSE)

Findings:
- GitHub repository metadata reports `license: null`.
- The repository root contents do not contain a `LICENSE` file; requesting that path returns 404.
- The README's License section explicitly states “MIT License” and “Copyright (c) 2026 Piero Proietti.”
- The README says the project is currently tested on Debian-family distributions, despite describing broader distro awareness.
- The README documents privileged costume application, repository configuration, package exports over SSH, and a dry-run mode. These are integration-risk surfaces, not evidence that those operations are safe for unattended use.

Disposition: record MIT as a maintainer-authored README declaration, not as a GitHub-detected or root-file-verified SPDX license. Obtain maintainer confirmation and preserve the stated copyright/license notice before redistribution. Keep Tailor in the separate system-provisioning layer; do not treat it as a Plasma runtime component. Do not execute its commands in CI or on a host as part of this design inventory.

## Dexie-icons

Sources:
- [Upstream repository metadata](https://api.github.com/repos/adhec/Dexie-icons)
- [Upstream README](https://github.com/adhec/Dexie-icons/blob/master/README.md)
- [Root LICENSE path](https://github.com/adhec/Dexie-icons/blob/master/LICENSE)
- [Dexter icon repository credited by the README](https://repositorio.deepines.com/pub/deepines/pool/main/d/dexter-icon-theme/)

Findings:
- GitHub repository metadata reports `license: null`.
- The repository root contents do not contain a `LICENSE` file; requesting that path returns 404.
- The README declares “GPLv3” and says the theme is based on Dex and Dexter icons, explicitly crediting the Dexter icon repository.
- The README declaration does not establish the license of every included upstream-derived icon or prove that the full attribution chain is complete.

Disposition: retain the GPLv3 statement as a README declaration only. Before copying or redistributing the theme, verify the license and attribution obligations for the Dexter source assets and obtain any needed clarification from maintainers. No icons have been copied into this project.

## KDE Store item 1324206

The store page and previously attempted API route remain inaccessible through the available retrieval path. Title, author, resource type, license, and Plasma compatibility remain unknown. Do not infer these fields or import/install the item until authoritative metadata is available.

## Review limits

This audit does not constitute legal advice, a complete source-code audit, a software bill of materials, or a compatibility/build certification. Re-check upstream default branches and license files before any future redistribution decision.
