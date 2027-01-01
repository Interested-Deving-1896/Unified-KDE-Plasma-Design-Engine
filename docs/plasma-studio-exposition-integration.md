# Plasma Studio and Exposition integration assessment

## Scope and decision

Track both KDE Invent projects as independent upstream references. This repository remains an orchestration and integration layer: it does not absorb upstream source, take over upstream governance, or imply that either project is a KDE Plasma runtime dependency.

| Upstream | Provisional role | Current disposition |
|---|---|---|
| [Plasma Studio](https://invent.kde.org/niccolove/plasma-studio) | Optional creative application; possible QML authoring/library reference | Early-alpha reference only; security, license, dependency, and compatibility review required |
| [Exposition](https://invent.kde.org/niccolove/exposition) | Not classified | Source inspection required before assigning a role |

## Plasma Studio

The author's [announcement](https://thelibre.news/announcing-plasma-studio/) describes a node-based multimedia authoring application spanning video editing, RAW photo development, vector graphics, animation, audio, recording/streaming, and basic 3D. It describes a QML-based `libstudio` library whose elements can be reused by other QML applications.

### Where it may fit

- **Optional creator-tool catalog:** expose Plasma Studio as a separately selectable creative application, not a component required by Plasma Desktop, Bigscreen, Mobile, Nano, or the design engine itself.
- **QML authoring reference:** study the node model, reusable QML components, type system, and integrated editing workflow as architectural prior art.
- **Design asset workflow:** evaluate whether safe, documented export formats can feed the design engine's asset pipeline. Do not assume its native project format is a safe interchange format.
- **Potential future adapter:** only after the upstream API, packaging, dependency graph, and supported Qt/Plasma versions are verified.

### Security boundary

The author's announcement explicitly warns that Plasma Studio project files are currently valid QML and can execute arbitrary code. The author recommends treating project files as executable applications and only opening files created by the user or supplied by the application. The announcement discusses a future restricted QML subset; that future mitigation must not be assumed to exist.

Accordingly:

1. Never parse, import, preview, or execute arbitrary Studio QML project files in CI or in the design engine.
2. Do not load Studio project files into Plasma shell, System Settings, or a privileged helper.
3. Treat third-party nodes/plugins and any script-capable extension mechanism as executable code.
4. Prefer a future declarative, non-executable interchange format with a strict schema, size/depth bounds, duplicate-key rejection, explicit asset references, and no embedded JavaScript.
5. Keep Studio in its own application/process and package boundary. Any future inter-process integration must use a documented, narrow protocol and least privilege.
6. Do not install Flatpak or other packages, fetch binaries, run build scripts, or copy source as part of this assessment.

The announcement calls the initial release an early alpha and says it is not intended for real work or a stable user experience. Therefore, no production-readiness or Plasma/Qt compatibility claim is made here.

## Exposition

The requested [KDE Invent repository](https://invent.kde.org/niccolove/exposition) could not be inspected through the available repository connection or public indexed material during this pass. The connection available for GitLab operations is scoped to gitlab.com and returned no matching project; it does not provide access to KDE Invent at invent.kde.org. The public page and repository contents were not retrievable through the available web access.

This is an evidence gap, not a conclusion that the repository is empty, unavailable to its owner, or unrelated to Plasma Studio. Keep it unclassified until a successful source inspection establishes:

- repository description, default branch, latest commit, tags/releases, and maintenance status;
- README and project purpose;
- source tree, build system, languages, Qt/KF/Plasma requirements;
- license files, REUSE metadata, and third-party dependency licenses;
- install, update, uninstall, plugin, script, DBus, filesystem, and network behavior;
- relationship, if any, to Plasma Studio and this design engine.

No functionality or integration role is inferred from the name “Exposition”.

## Integration architecture

If source review supports integration, preserve these boundaries:

1. **Upstream registry:** store canonical URL, default branch, pinned revision, release/tag, license evidence, and review date. Do not mirror or vendor automatically.
2. **Capability catalog:** declare whether an item is a standalone application, reusable library, design reference, plugin, or asset source. Require evidence for every classification.
3. **Design-engine adapter:** consume only documented, stable, non-executable interfaces or exported assets. Keep optional applications independent from Plasma shell runtime.
4. **Compatibility matrix:** record exact Qt, KDE Frameworks, Plasma, compiler, and platform requirements only after upstream metadata/build evidence is collected. Until then, mark them unknown/unverified.
5. **Supply-chain gate:** review source provenance, licenses, dependency licenses, binary distribution, and update channels before redistribution.
6. **Security gate:** inspect file formats, embedded scripts, plugin loading, DBus, process execution, filesystem writes, network access, and sandbox boundaries.
7. **Validation gate:** begin with metadata/schema tests and isolated, non-mutating fixtures. Do not claim a successful build or runtime integration without a reproducible build and test evidence.

## Evidence and limitations

- [Plasma Studio announcement (7 September 2026)](https://thelibre.news/announcing-plasma-studio/) — project scope, QML/libstudio concept, early-alpha status, and explicit project-file code-execution warning.
- [Plasma Studio upstream repository](https://invent.kde.org/niccolove/plasma-studio) — canonical source link; repository files and metadata were not directly retrieved in this pass.
- [Exposition upstream repository](https://invent.kde.org/niccolove/exposition) — canonical source link; contents and metadata remain unverified.

This document is an initial integration assessment, not a complete source audit, legal opinion, security certification, package recipe, or compatibility/build certification.
