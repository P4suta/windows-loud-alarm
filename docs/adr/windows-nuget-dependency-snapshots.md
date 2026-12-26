---
date: 2026-12-26
status: proposed
---

# Submit NuGet snapshots from the main build

## Context

A restore selects runtime packages that no project file names.
GitHub's [automatic submission](https://docs.github.com/en/code-security/reference/supply-chain-security/automatic-dependency-submission#net-projects) supports .NET 8 to 10 and needs `dependabot.yml` or a root project file.
Renovate replaced `dependabot.yml`, and the build uses SDK 11.
The graph kept its July record and 44 critical alerts.

## Decision

Reuse the CodeQL build on `main`.
Scan each project's restore output with a pinned, checksum-verified Microsoft SBOM Tool.
A separate job without a checkout holds the write permission.
It requires packages in all seven records, then submits each under its project file.
[User submissions outrank automatic ones](https://docs.github.com/en/code-security/concepts/supply-chain-security/dependency-graph-data).

## Alternatives

Restoring `dependabot.yml` adds no SDK 11 support.
The [component detection action](https://github.com/advanced-security/component-detection-dependency-submission-action) downloads an unpinned scanner.
Dismissal hides the outdated graph.

## Consequences

Packages from project references appear only in the referenced project's record.
Metadata failures stop CodeQL analysis.
The tool version and checksum change together.
New projects need list entries and submission steps.
Renamed correlators leave their old records merged.
Reconsider when automatic submission supports the SDK.

## Confirmation

Before merging, run generation and validation on Windows with complete, missing, and empty records.
Afterward, check logs, graph, and alerts, because invalid results don't fail the action.
