# Additional design and system-customization integrations

This inventory adds optional inputs to the Unified KDE Plasma Design Engine. It does not vendor source, install extensions, execute scripts, or make any visual style the default.

## Design-system references

- **Tokamak design specification** — [design page](https://nicco.love/tokamak/design/). Track as an experimental personal proposal covering Pastel, Frost, Glaze, Veil, motion, gestures, and iconography. It is a reference for an optional design profile and adapter, not an adopted KDE standard. The tracking-query URL is an alias of the canonical page.
- **KDE Store item 1324206** — [resource page](https://store.kde.org/p/1324206). The item page was inaccessible during this inventory pass. Its title, author, resource type, license, and supported Plasma versions are deliberately marked unknown; no asset reuse or installation is authorized by this entry.
- **Dexie-icons** — optional icon-theme candidate. The repository README declares GPLv3 and credits Dex/Dexter origins, but a root LICENSE file was not found. Verify exact upstream asset provenance and license before redistribution.
- **Koi** — optional light/dark theme scheduler. Its upstream project declares LGPL-3.0 and supports switching Plasma style, Qt color scheme, icon theme, GTK theme, wallpapers, and Konsole profiles. Custom shell scripts and DBus integration require a separate trust review.
- **Linexin-Launcher** — optional Plasma 6 launcher plasmoid, GPL-3.0-or-later. Keep its launcher behavior independent of the shell and preserve keyboard navigation and accessibility.
- **tokamak-session** — optional session-isolation helper, MIT for its scripts and documentation only. It describes installing a Tokamak session under /opt without modifying /usr, but it still changes session registration and user theme assets. Its installer must be audited and dry-run reviewed before use; do not run it from CI or automatically install it.

## System customization and provisioning

- **penguins-wardrobe** — MIT-licensed declarative collection of Linux system costumes; candidate input to image/profile assembly.
- **penguins-tailor** — Go CLI that retrieves, lists, previews, applies, and builds wardrobe costumes. Its documented `wear` operation can modify repositories, packages, sysroot configuration, and user skeleton files with elevated privileges. The repository root had no LICENSE file during this review, so licensing must be resolved before redistribution.

Wardrobe and Tailor belong in a system-provisioning adapter, not the Plasma runtime. Treat costume definitions as untrusted input: validate schemas, show package/repository changes, default to dry-run, require explicit confirmation for privileged operations, and provide recovery/rollback. Never execute arbitrary wardrobe hooks from pull-request validation.

## Target separation

The shared design-token layer may feed target-specific adapters, but it must preserve independent outputs for KDE Neon, KairoOS, Plasma Desktop, Plasma Bigscreen, Plasma Mobile, Plasma Nano, and Maui. Launcher, icon, theme-scheduler, session, and system-provisioning features remain separately selectable.

## Review gates before reuse

1. Verify the canonical upstream repository, commit/release, branch, and license.
2. Audit build dependencies and Plasma/Qt compatibility against each target.
3. Inspect install/uninstall scripts and all privileged operations.
4. Review external asset attribution and redistribution rights.
5. Add reproducible tests and a non-mutating validation path before enabling an integration.
