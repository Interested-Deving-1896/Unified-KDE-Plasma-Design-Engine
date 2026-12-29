# Reproducible target-build contract

## Current scope

[build-profiles.json](../manifests/build-profiles.json) defines planning records for KDE Neon and KairoOS. These are distribution build targets, distinct from the Plasma Desktop, Bigscreen, Mobile, and Nano runtime/form-factor targets in the compatibility matrix.

Both records intentionally remain `planning`. No exact distribution release, base image, image digest, toolchain, dependency closure, source lock, or build command has yet been verified. KairoOS identity and release provenance must be established before selecting a base image. The KDE Neon record likewise does not infer a release from a moving upstream image tag.

## Promotion requirements

A profile may move to `pinned` only after it contains immutable, independently verifiable inputs:

- Distribution identity, release, and architecture.
- Base image reference plus a SHA-256 digest (not a floating tag alone).
- Exact compiler, Qt, KDE Frameworks, Plasma, CMake, Ninja, and build dependency versions.
- A source lock recording exact repository URLs and commit IDs for every source input.
- A declared build system and reviewed build command.
- Explicit network, cache, artifact, and provenance policies.
- Evidence links identifying the source of each pin.

A profile may move to `validated` only after a clean build/test job on that pinned image has completed and retained logs, input inventory, and artifact checksums. A green manifest-validation workflow is not build evidence. A failed or unavailable dependency must remain visible as a blocker; it must not be silently omitted.

The validator enforces required pins and evidence for `pinned` and `validated` states. This initial planning contract deliberately keeps `execution_enabled: false` for every profile.

## Execution boundary

This change adds no image builds, package installation, privileged setup, container runtime, nested virtualization, signing, publishing, or deployment. It does not fetch or execute upstream repositories. Future build jobs must be separately reviewed for untrusted source handling, least-privilege permissions, network restrictions, reproducibility, artifact retention, and supply-chain provenance.

## Validation

Run:

```bash
python3 scripts/validate_build_profiles.py
```

The command validates the planning contract only. It does not test whether any target image exists or whether KDE Plasma can be built for either target.
