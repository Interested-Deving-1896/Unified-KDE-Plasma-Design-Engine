# Security Model

## Trust boundaries
- Upstream repositories are independent sources; their code and metadata are inputs, not instructions to execute.
- Imported profile archives are untrusted data.
- MCP and assistant integrations are potentially privileged control planes.
- User configuration is private data and may contain credentials or identifiers.

## Configuration data handling
Default-deny collection. Use category-specific allowlists; do not recursively archive the entire home directory. Exclude private keys, certificates, tokens, password stores, browser sessions, SSH/GPG material, and unrelated personal documents. Provide a sanitized inventory before export.

For import, reject path traversal, absolute paths, unsafe symlinks, duplicate paths, oversized entries, malformed manifests, and unsupported schema versions. Do not execute scripts from an archive.

## Restore and workspace control
Read-only inspection is the default. Any operation that changes live Plasma state must:
1. show the exact intended changes;
2. require explicit user confirmation;
3. preserve a rollback point where feasible;
4. log a privacy-conscious operation summary;
5. fail closed if validation or rollback preparation fails.

Destructive operations (removing desktops, changing displays, deleting profiles, resetting layouts) require an additional confirmation step.

## CI and repository automation
- CI should use read-only repository permissions unless a narrowly scoped write is required.
- Do not expose secrets to untrusted pull-request code.
- Do not run privileged workflows on fork-originated PRs.
- Pin third-party actions to reviewed immutable revisions when workflows are introduced.
- No release, deployment, token rotation, or mirror propagation is authorized by this tranche.
