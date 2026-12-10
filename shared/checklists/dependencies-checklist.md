# Dependencies & Supply-Chain Checklist

All commands are read-only. Do not upgrade, install new versions or modify lockfiles unless `FIX_MODE`
allows it **and** the user approves the specific upgrade.

## DP1. Inventory

Package managers and lockfiles present (npm/pnpm/yarn/bun, pip/poetry/uv, bundler, cargo, go modules,
composer, gradle/maven, CocoaPods/SPM, pub). Mixed managers or multiple lockfiles = finding.
Direct dependency count vs total.

## DP2. Known vulnerabilities

Run the native audit: `npm audit --omit=dev --json` / `pnpm audit --prod` / `yarn npm audit` /
`pip-audit` / `bundle audit` / `cargo audit` / `govulncheck ./...` / `composer audit`. Also run the
dev-dependency audit separately. Report high/critical with: package, installed version, fixed version,
dependency path, whether the vulnerable code path is reachable (if you can tell), runtime vs dev-only.

## DP3. Outdated & end-of-life

`npm outdated` / `pnpm outdated` / `pip list --outdated` etc. Table of major versions behind for
framework, runtime, auth, ORM, crypto, parser, image and PDF libraries. Runtime version vs its EOL date
(Node, Python, Ruby, PHP, Java). Framework versions with known CVEs.

## DP4. Supply-chain hygiene

- Lockfile committed and in sync with the manifest.
- `postinstall`/`preinstall`/`prepare` scripts in dependencies (list them).
- Typosquat-looking or very low-download packages; packages fetched from git URLs or tarballs.
- Unpinned CDN `<script>` tags without Subresource Integrity.
- Private registry config (`.npmrc`) with tokens committed.
- Dependabot/Renovate configured?

## DP5. Licences

List copyleft (GPL/AGPL/LGPL/SSPL) or unknown licences in production dependencies, especially for
closed-source SaaS or distributed mobile apps. List only; not legal advice.

## DP6. Unused & duplicate

Unused dependencies (`depcheck`/`knip`), duplicates of the same library at several versions, heavy
libraries with lighter alternatives.

## Output

`DEP-` findings, a vulnerability table (`package | version | severity | fixed in | path | prod/dev | reachable?`),
an outdated table, and an **upgrade plan** grouped as: safe patch/minor upgrades, major upgrades needing
code changes, runtime upgrades.
