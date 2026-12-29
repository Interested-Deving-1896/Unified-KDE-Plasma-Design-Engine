# Additional design and system-customization integrations

This inventory adds optional inputs to the Unified KDE Plasma Design Engine. It does not vendor source, install extensions, execute scripts, or make any visual style the default.

## Design-system references

- **Tokamak design specification** — [design page](https://nicco.love/tokamak/design/). Track as an experimental personal proposal covering Pastel, Frost, Glaze, Veil, motion, gestures, and iconography. It is a reference for an optional design profile and adapter, not an adopted KDE standard. The tracking-query URL is an alias of the canonical page.
- **KDE Store item 1324206** — [resource page](https://store.kde.org/p/1324206). The item page was inaccessible during this inventory pass. Its title, author, resource type, license, and supported Plasma versions are deliberately marked unknown; no asset reuse or installation is authorized by this entry.
- **Dexie-icons** — optional icon-theme candidate. The upstream README declares GPLv3 and credits the Dexter icon repository as an asset source. The GitHub repository license metadata is null and no root LICENSE file is present. Treat GPLv3 as a README declaration, not a complete provenance audit; verify the Dexter asset license, attribution chain, and maintainer intent before redistribution.
- **Koi** — optional light/dark theme scheduler. Its upstream project declares LGPL-3.0 and supports switching Plasma style, Qt color scheme, icon theme, GTK theme, wallpapers, and Konsole profiles. Source review confirms that its custom-script plugin executes the selected script through `bash -c`; the session-bus interface exposes light/dark/toggle operations that invoke the configured scripts. Treat configured scripts as arbitrary user code: do not import or enable them automatically, and require explicit user configuration and review.
- **Linexin-Launcher** — optional Plasma 6 launcher plasmoid, GPL-3.0-or-later. Its installer copies the plasmoid, icon, and translations into the current user's `~/.local/share` tree; it removes an existing installation directory before copying. Keep it user-scoped, preserve keyboard navigation and accessibility, and preview replacement/removal paths before any automated installer is offered.
- **tokamak-session** — optional session helper, MIT for the helper scripts/documentation only; it does not redistribute Tokamak binaries. Source inspection found an important mismatch in its README: the installer **does modify `/usr`**, by installing `/usr/share/wayland-sessions/tokamak.desktop`; its uninstaller removes that session entry. It also replaces `/opt/tokamak` using a privileged `rm -rf`, and optionally copies assets into `~/.local/share`. The script's `--dry-run` checks ISO contents and binary links without performing those install steps. Do not describe this as “without touching /usr”; do not execute the installer automatically or from CI. Any future adapter must display the exact privileged paths, require confirmation, check for pre-existing files, and preserve a rollback/backup path.

## System customization and provisioning

- **penguins-wardrobe** — MIT-licensed declarative collection of Linux system costumes; candidate input to image/profile assembly.
- **penguins-tailor** — Go CLI that retrieves, lists, previews, applies, and builds wardrobe costumes. Its `wear` path requires root for normal application and can alter package state, repositories, sysroot configuration, and user skeleton files. It has a `--dry-run` flag, but source review shows package-manager metadata refresh occurs before the costume simulation; do not assume dry-run is completely side-effect-free until that behavior is isolated and tested. The upstream README explicitly says “MIT License” and names Piero Proietti with 2026 copyright, but GitHub's repository license metadata is null and no root LICENSE file is present. Record this as a README license declaration, not a file-verified SPDX license; obtain maintainer confirmation and preserve the stated notice before redistribution.

Wardrobe and Tailor belong in a system-provisioning adapter, not the Plasma runtime. Treat costume definitions as untrusted input: validate schemas, show package/repository/sysroot/user-skeleton changes, default to a verified non-mutating plan, require explicit confirmation for privileged operations, and provide recovery/rollback. Never execute arbitrary wardrobe hooks from pull-request validation.

## Target separation

The shared design-token layer may feed target-specific adapters, but it must preserve independent outputs for KDE Neon, KairoOS, Plasma Desktop, Plasma Bigscreen, Plasma Mobile, Plasma Nano, and Maui. Launcher, icon, theme-scheduler, session, and system-provisioning features remain separately selectable.

## Review gates before reuse

1. Verify the canonical upstream repository, exact revision/release, branch, and license.
2. Audit build dependencies and Plasma/Qt compatibility against each target.
3. Inspect install/uninstall scripts, script execution, DBus surfaces, and all privileged operations.
4. Review external asset attribution and redistribution rights.
5. Add reproducible tests and a genuinely non-mutating validation/preview path before enabling an integration.
6. Require per-target compatibility evidence; do not infer Plasma 6 support from a project name or from Plasma 5 documentation.
