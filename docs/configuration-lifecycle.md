# Plasma Configuration Profile Lifecycle

## User-facing objective
Capture selected Plasma desktop configuration, save it as a named profile, export a portable archive, inspect/import a profile, and restore it safely. The longer-term native integration target is the Global Themes experience described by [KDE Bug 412906](https://bugs.kde.org/show_bug.cgi?id=412906).

## Prior art and integration roles
- [Konsave](https://github.com/Interested-Deving-1896/konsave) — Python CLI with named profiles and save, apply, export, and import operations. Its repository declares GPL-3.0. Candidate backend/reference; audit current code, dependencies, archive format, and Plasma 6 behavior before invoking or embedding it.
- [PlasmaConfSaver](https://github.com/Interested-Deving-1896/PlasmaConfSaver) — Plasma 5 widget for saving/restoring layouts. The fork's upstream source last changed in 2022. Historical UX/reference and compatibility research target, not a supported Plasma 6 dependency.
- [plasma-sdk](https://github.com/Interested-Deving-1896/plasma-sdk) — inspect Look-and-Feel Explorer export capabilities before designing a native adapter.
- [plasma-workspace](https://github.com/Interested-Deving-1896/plasma-workspace) and [libplasma](https://github.com/Interested-Deving-1896/libplasma) — candidate integration surfaces, subject to API review.

## Proposed lifecycle
1. **Discover** supported configuration sources using explicit allowlists and version-aware adapters.
2. **Select** categories such as panels/widgets, shortcuts, window rules, appearance, wallpapers, and application preferences.
3. **Capture** a consistent snapshot with source paths, Plasma/Framework/Qt versions, timestamps, and adapter metadata.
4. **Sanitize** by excluding credentials, private keys, certificates, tokens, browser secrets, session caches, machine-specific identifiers, and unrelated personal data.
5. **Package** a versioned archive with manifest, checksums, and provenance; do not follow symlinks outside approved roots.
6. **Inspect/import** by validating archive paths, size limits, schema, checksums, and compatibility before extraction.
7. **Preview** exact planned changes, conflicts, unsupported entries, and destructive effects.
8. **Restore** only after explicit confirmation; stage changes and preserve a rollback snapshot.
9. **Verify/rollback** expected state and offer rollback if restoration fails.

## Archive contract (proposal)
A profile contains a schema version; profile metadata; source environment metadata (Plasma, KDE Frameworks, Qt, distribution, architecture); categorized entries with relative paths, hashes, and optional adapter identifiers; compatibility constraints; and an exclusions/sanitization report.

Secrets must not be included by default. An opt-in mechanism for sensitive material would require a separate threat model and encryption design and is out of scope here.

## Restore safety
- Reject absolute paths, parent traversal, unsafe symlinks, duplicate normalized paths, archive bombs, and unsupported schemas.
- Never extract directly over the live home directory as the first step.
- Never run imported scripts, hooks, or executables automatically.
- Never apply a profile without explicit confirmation.
- Keep a pre-restore snapshot and a clear rollback path.
- Report partial compatibility honestly; do not promise cross-version equivalence.

## Compatibility matrix
Validate Plasma 5 legacy behavior separately from Plasma 6. Track Qt major version, KDE Frameworks version, shell/form factor, display protocol, and distribution packaging. Desktop, Mobile, Bigscreen, and Nano layouts are not assumed interchangeable.

## Native feature acceptance criteria
- Create a named profile from selected supported categories.
- Export and import on a compatible installation.
- Inspect contents and exclusions before applying.
- Preview, confirm, stage, and roll back restore.
- Exclude private keys, credentials, tokens, certificates, and browser secrets by default.
- Provide automated archive/path/sanitization tests and Plasma-version compatibility tests.
