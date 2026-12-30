# Reproducible target-build contract

## Current scope

[build-profiles.json](../manifests/build-profiles.json) defines planning records for KDE neon and KairoOS. The `profile_kind` field separates the role of a build profile from the product/runtime target name:

- `kde-neon` is classified as a `development-environment`: a candidate environment for building and validating KDE software, not a claim that this engine builds a KDE neon distribution image.
- `kairoos` remains an `unclassified-project`: the inspected repository describes a web-based OS related to Plasmium and ThoriumOS with Brunch, but the intended deliverable and authoritative build system have not been confirmed.

The allowed vocabulary also reserves `distribution-image` for a future target whose actual deliverable is a distribution image. The validator pins the currently reviewed classifications so an accidental change cannot silently promote an unclassified project into an executable distribution build.

These build profiles are distinct from the Plasma Desktop, Bigscreen, Mobile, and Nano runtime/form-factor targets in the compatibility matrix.

Both records intentionally remain `planning`. No exact distribution release, base image, image digest, toolchain, dependency closure, source lock, or build command has yet been verified. KairoOS identity and release provenance must be established before selecting a base image. The KDE neon record likewise does not infer a release from a moving upstream image tag.

## Promotion requirements

A profile may move to `pinned` only after it contains immutable, independently verifiable inputs:

- A reviewed profile kind that matches the actual deliverable.
- Distribution identity, release, and architecture, where applicable.
- Base image reference plus a SHA-256 digest (not a floating tag alone).
- Exact compiler, Qt, KDE Frameworks, Plasma, CMake, Ninja, and build dependency versions.
- A source lock recording exact repository URLs and commit IDs for every source input.
- A declared build system and reviewed build command.
- Explicit network, cache, artifact, and provenance policies.
- Evidence links identifying the source of each pin.

A profile may move to `validated` only after a clean build/test job on those pinned inputs has completed and retained logs, input inventory, and artifact checksums. A green manifest-validation workflow is not build evidence. A failed or unavailable dependency must remain visible as a blocker; it must not be silently omitted.

The validator enforces required pins and evidence for `pinned` and `validated` states. This initial planning contract deliberately keeps `execution_enabled: false` for every profile.

## Execution boundary

This change adds no image builds, package installation, privileged setup, container runtime, nested virtualization, signing, publishing, or deployment. It does not fetch or execute upstream repositories. Future build jobs must be separately reviewed for untrusted source handling, least-privilege permissions, network restrictions, reproducibility, artifact retention, and supply-chain provenance.

## Validation

Run:

```bash
python3 scripts/validate_build_profiles.py
```

The command validates the planning contract only. It does not test whether any target image exists or whether KDE Plasma can be built for either target.
