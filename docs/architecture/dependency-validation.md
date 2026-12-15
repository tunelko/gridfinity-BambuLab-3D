# Dependency advisory remediation

The latest maintenance is dated 2026-12-15. Security results describe the advisories and artifacts checked on that date; earlier records below are historical.

## December 2026 remediation

The starting GitHub inventory contained **239 open alerts: 234 Code Scanning and
5 Dependabot alerts**. Container findings repeated across two builders and two
runtimes; they were not 239 independent defects in the application source.

| Area | Correction |
|---|---|
| Runtime | Nginx 1.30.9 on Alpine 3.24, pinned by digest |
| OS packages | OpenSSL 3.5.10-r0, BusyBox 1.37.0-r32 and zlib 1.4-r0 in every stage |
| Node | 24.24.0 in `.nvmrc`, manifests, CI and Docker |
| Package manager | pnpm 12.29.0, with SHA-512 verified bootstrap archives and bundled tar 8.1.8; remove npm and Yarn from builders |
| Application build | Scoped Workbox glob 14.0.9 override, minimatch 11.0.13 and Terser 5.51.4; the obsolete cross-spawn subtree is removed |
| Documentation compiler | Keep esbuild 0.25.12, rebuilt with Go 1.27.5 and x/sys 0.44.0; replace both installed binaries and discard the download cache |
| Workflow | Audit both frozen pnpm lockfiles, cache Grype's database, validate SARIF before upload, and retain reports after scanner failure |

The published npm releases still bundled affected tar 7. A direct tar 8 substitution
failed installation because its API changed; that combination was rejected.
The project now uses pnpm and committed `pnpm-lock.yaml` files instead of npm locks.
This changes developer installation commands; it does not change the browser CAD
engine or export formats. See the [upstream npm migration tracker](https://github.com/npm/cli/issues/10404),
[Nginx advisories](https://nginx.org/en/security_advisories.html) and
[Go compiler advisory](https://pkg.go.dev/vuln/GO-2026-7052).

The bootstrap supports Linux x64 and ARM64, with glibc or musl. This maintenance
exercised x64 on both libc variants; ARM64 was not executed. Build scripts are
explicitly allowed for esbuild and sharp where required. The core-js installation
notice is disabled; application code remains installed. The package manager's
archives and version are pinned independently of dependency resolution.

### Verification on 2026-12-15

- Fresh frozen installations, TypeScript checking, application and documentation builds passed.
- All 59 application tests passed, including geometry, mating, ZIP/STL/3MF export and workflow policy. The three-object fit kit was generated successfully.
- Both dependency audits reported zero vulnerabilities, including development dependencies.
- Grype 0.121.0, database built 2026-12-15, found zero vulnerabilities in the clean repository snapshot and zero high/critical findings in all four service/stage images. Each image retained three medium BusyBox package matches. No advisory was suppressed or dismissed.
- Both Dockerfiles passed Hadolint at warning severity; Actionlint passed. The SARIF regression test covered eight cases, including empty, missing, truncated and valid reports with findings.
- Chromium 159 verified four actual downloads: all-bin ZIP, selected-bin ZIP, fit-kit ZIP and direct 3MF. CRCs, STL triangle records, millimeter units and object counts passed with zero browser exceptions.
- Offline reload passed with cached HTML, JS, CSS and WASM. Documentation logos in both themes, local search, result navigation and the dimensional reference passed.

The remaining **CVE-2025-60876** affects BusyBox and appears against `busybox`,
`busybox-binsh` and `ssl_client` in each image: twelve package/image matches for
one advisory. No fixed Alpine 3.24 package was available. These medium findings
remain visible. One high or critical finding still fails the workflow, including
findings without a fix. Neither a passing scan nor this record certifies absence
of unknown vulnerabilities.

### Compatibility boundary

| Area | Verified scope |
|---|---|
| Geometry and Gridfinity mating | Automated dimensions, topology, clearance and contact tests; geometry implementation unchanged |
| ZIP, STL and 3MF | Browser downloads and structural checks; no independent 3MF certification or automated Bambu Studio/OrcaSlicer import |
| Browser and offline use | Chromium 159 on Linux; Firefox, Safari, Edge and mobile devices not re-tested |
| Printing | Physical calibration, material tolerances and printer-specific slicing still require the printable fit test |
| Runtime | Static Nginx service; Node and package managers exist only in builders |

### Nginx access review

A separate read-only review covered 5,413 retained origin requests from December 9
through December 15, UTC. There were 426 secret/repository probes rejected with
400/403, no recorded 5xx responses and no observed worker crash. The 127 suspicious
app requests returning 200 had response sizes consistent with the SPA shell;
status 200 alone does not demonstrate access to a sensitive file. Logs do not
retain response bodies and cannot establish the absence of compromise.

The origin ports remain published on all interfaces. Restricting them requires
confirming the external proxy/firewall topology first. The review did not identify
that proxy; hostname-aware logs and bounded rotation remain operational follow-ups.
No visitor IP addresses, query strings or credentials are included in this record.

## November 2026 remediation (historical)

| Finding or component | Correction |
|---|---|
| zlib: CVE-2026-4738, reported critical by Grype | Install Alpine `zlib=1.4-r0` in both service builders, both runtimes, and the temporary Go compiler stage |
| Node | Pin 24.22.3 in `.nvmrc`, package engines and both Docker builders |
| Documentation Vite: GHSA-8g5g-mxqh-grgj | Advance the existing scoped override from 6.4.4 to 6.4.5 |
| Embedded Go: GO-2026-6859 | Rebuild the existing esbuild 0.25.12 source with Go 1.27.4; retain the patched x/sys 0.44.0 module |
| Base images | Refresh the official Node, Go and Nginx digests; retain Alpine 3.24 and Nginx 1.30.6 slim |

The refreshed official base images still contained zlib 1.3.2-r1 when inspected. Updating their digests alone did not fix the finding, so every stage explicitly installs the distribution's [fixed zlib package](https://security.alpinelinux.org/vuln/CVE-2026-4738). The [Vite advisory](https://github.com/advisories/GHSA-8g5g-mxqh-grgj) concerns an exposed development server. The [Go advisory](https://pkg.go.dev/vuln/GO-2026-6859) concerns HTTP server handling in the build toolchain. Production continues to serve static assets through Nginx.

### Remaining findings and scope

- BusyBox CVE-2025-60876 remains medium severity, with no fixed Alpine package available at this check. The application does not send visitor-supplied URLs to wget.
- The application build tree and npm's own bundle retain medium `glob` and `minimatch` findings. Their published fixes require major-version replacements outside the current parent packages' dependency ranges. Neither package is shipped in the static runtime image. This maintenance does not force those dependency substitutions or downgrade the PWA plugin.
- `deepmerge` remains a low-severity dependency of the Rollup build tooling, with no published patched version. Some scanner metadata labels its alert medium. It is absent from the static runtime image.

These findings remain visible. The high/critical failure threshold, reports and scanning scope are unchanged; a passing workflow does not mean zero lower-severity findings. The Docker-specific esbuild rebuild still does not replace a binary installed by host-side `npm ci --prefix docs`.

### Verification on 2026-11-16

- Fresh lockfile installations and production builds passed for both services. The application builder passed all 59 tests and generated the three-object 3MF fit kit.
- `npm audit --audit-level=high` passed for both trees: the application retained four moderate and two low findings, including affected parent packages; documentation had zero findings.
- Grype 0.121.0 with the database built on 2026-11-16 passed `--fail-on high` for the repository snapshot and all four service/stage images. No findings were ignored. The application builder reported seven medium and one low match, the docs builder five medium matches, and each runtime three medium BusyBox matches.
- All four service/stage images reported installed `zlib-1.4-r0`; the rebuilt docs compiler reported esbuild 0.25.12. Both Dockerfiles passed Hadolint at warning severity.
- Four browser downloads passed: all-bin ZIP, selected-bin ZIP, fit-kit ZIP and direct 3MF, including CRCs, STL triangle records, units and object counts. Documentation logos in both themes, local search, result navigation and the dimensional reference passed with zero browser exceptions.

The rollback boundary is the two Dockerfiles, `.nvmrc`, manifests and lockfiles, the existing security-policy version checks, and this maintenance documentation. No geometry or export implementation changes are included. A rollback would restore the affected packages.

## October 2026 remediation (historical)

The following versions and checks describe the 2026-10-26 maintenance, not the current security status.

| Component | Updated version or control |
|---|---|
| Application tooling | Vite 8.1.6; Vitest and its mocker 4.1.12 |
| Documentation tooling | VitePress 1.6.4 retained; scoped Vite override advanced to 6.4.4 |
| Transitive dependencies | sharp 0.35.5, source-map-js 1.2.2 in both trees, fast-uri 3.1.9, serialize-javascript 7.1.4 |
| Node | 24.22.1 in `.nvmrc`, both CI workflows, and both Docker builders; package engines require the patched Node 24 line |
| Builder package manager | npm 11.21.1, with its bundled undici and ip-address replaced by compatible 6.29.1 and 10.7.4 releases before project installation |
| Documentation native compiler | The same esbuild 0.25.12 source rebuilt with Go 1.27.3 and golang.org/x/sys 0.44.0; both installed binary copies are replaced and its version checked |
| Runtime images | Nginx 1.30.6 on Alpine 3.24, using the official slim variant; both base images are pinned by digest |
| Container checks | Grype 0.121.0 scans the build and runtime stages of both services; high/critical findings fail, including those without a fix |

The previous GitHub runner selected cached Node 24.21.0 for the floating `24` request. An exact `.nvmrc` prevents that fallback. Node 24.22.1 includes the Brotli fix for [CVE-2026-111497](https://nodejs.org/en/blog/vulnerability/october-2026-security-releases); `npm audit fix` alone cannot patch a Node executable or an OS library.

The previous runtime images contained Alpine's vulnerable `brotli-libs 1.1.0-r2`, even though the active static Nginx configuration did not decode Brotli requests. The slim variant omits the unused image-processing modules and their Brotli dependencies. Runtime verification must check the actual built image rather than infer safety from the Dockerfile tag.

The first image scans also found vulnerabilities in npm's own bundled packages and the Go runtime embedded in the upstream esbuild binary. These are not fixed by auditing the project lockfiles. The Docker builders explicitly remediate them without suppressions. Recheck the temporary npm bundle replacements when upstream npm incorporates the fixes. For the rebuilt native esbuild toolchain, use the docs Docker build: a host-side `npm ci --prefix docs` still installs the upstream binary, not the Docker-specific rebuild.

The GitHub image scan additionally reported [GO-2026-5024](https://pkg.go.dev/vuln/GO-2026-5024) in esbuild's old `golang.org/x/sys` dependency. The affected function is Windows-only, but the build now uses the fixed 0.44.0 module instead of retaining an affected dependency version or suppressing the alert.

Both GitHub Grype jobs explicitly select 0.121.0, matching the local verification tool. The action's older implicit scanner default is no longer used.

All dependency updates remain within their existing major versions. The VitePress override is still a compatibility workaround: its Vite 6 peer compatibility and documentation navigation/search must be checked on every update. The sharp update follows Manifold's existing transitive dependency chain without changing the CAD library.

### Verification for this maintenance unit

- Lockfile audits for both trees: zero reported vulnerabilities after the updates.
- New policy regressions first failed against the previous workflows: missing docs lint coverage, patched Node pin, and container scans.
- Fresh installs from both lockfiles and both production builds passed.
- `npm test` in the patched application builder: 59 tests passed, including eight security-policy checks. `npm run export:fit-test` generated the three-object fit kit.
- Actual browser downloads passed for all-bin ZIP, selected-bin ZIP, fit-kit ZIP and direct 3MF. ZIP CRCs, STL triangle records, units and object counts passed, with zero browser exceptions.
- Documentation homepage logos in both themes, local search, result navigation and the dimensional reference passed browser checks against the container built with the rebuilt esbuild binary.
- Actionlint 1.7.12, Hadolint 2.14.0 on both Dockerfiles, and YAML matrix expansion checks passed.
- Grype 0.121.0 with the 2026-10-26 database passed `--fail-on high` on the repository snapshot and all four service/stage images. No findings were ignored or dismissed.
- Both runtime containers reported Nginx 1.30.6 with no Node executable or installed `brotli-libs`. Both builder images reported Node 24.22.1 and npm 11.21.1; both docs esbuild binary copies matched and reported 0.25.12.

### Remaining distribution advisory

Each image retains three medium-severity package matches for the same [BusyBox wget advisory, CVE-2025-60876](https://security.alpinelinux.org/vuln/CVE-2025-60876): `busybox`, `busybox-binsh`, and `ssl_client`, all 1.37.0-r31. Alpine lists that release as possibly vulnerable and provides no fixed package at the time of verification. The active static Nginx configuration does not pass visitor-supplied URLs to wget. This is not a zero-finding image scan: keep the advisory visible, monitor the distribution fix, and update the image pins when it becomes available. No custom suppression or severity reduction is applied.

The checks above are local evidence, not a claim that the new GitHub workflow has run or that production has been redeployed. Verify those separately during delivery. The Docker-specific esbuild rebuild does not replace the upstream binary installed by a host-side docs `npm ci`.

The rollback boundary is the two manifests/lockfiles, `.nvmrc`, both Dockerfiles, both workflows, the policy tests, and the associated documentation. Keep the geometry and export implementation unchanged. Rolling back restores vulnerable versions and is an emergency measure only.

## Previous remediation (2026-09-11)

On 2026-09-11, the application audit went from **11 reported vulnerable packages to 0**, and the documentation audit from **3 to 0**. Both full dependency trees were checked, not only production dependencies. The versions and results below are historical, not the current security status.

## Reproduce the current checks

```bash
pnpm install --frozen-lockfile
pnpm audit --audit-level=high
pnpm test
python3 scripts/test_validate_sarif.py
pnpm run build
pnpm run export:fit-test
pnpm --dir docs install --frozen-lockfile
pnpm --dir docs audit --audit-level=high
pnpm --dir docs run build
```

Use the Node release in `.nvmrc` and pnpm version in `package.json`. Commit both
`pnpm-lock.yaml` files with their workspace configuration. Use the Docker builds
to verify the OS packages and rebuilt documentation compiler as well.

## Changes and compatibility boundary

| Area | Change |
|---|---|
| Tests | Vitest 4.1.9 → 4.1.11; minimum requested version also updated |
| Image-processing transitives | `ndarray-pixels` 5.0.1 → 5.2.0, bringing `sharp` 0.35.4 and patched native libraries |
| Other transitives | Updated patched releases of `brace-expansion`, `browserslist`, `baseline-browser-mapping`, `fast-uri`, `fflate`, `nanoid`, and `postcss` within the dependency graph's accepted ranges |
| CAD/rendering | Manifold 3.3.2 and Three.js 0.170.0 unchanged |
| Documentation | VitePress 1.6.4 retained; scoped override replaces its Vite 5 dependency with Vite 6.4.3 and esbuild 0.25.12 |

The Vite override deliberately exceeds VitePress's declared Vite range, while remaining within the installed Vue plugin's Vite 5/6 peer range. It is a tested compatibility workaround, not a claim of upstream support. Remove it when a stable VitePress release declares a patched Vite dependency, after repeating build, development-server, navigation, and search checks. No prerelease VitePress upgrade or forced audit migration was used.

Upstream evidence: [Vitest's patched-version advisory](https://github.com/vitest-dev/vitest/security/advisories/GHSA-82fw-gwwq-j7x9), [Vite's patched-version advisory](https://github.com/vitejs/vite/security/advisories/GHSA-fx2h-pf6j-xcff), and the [Vite 5 → 6 migration guide](https://v6.vite.dev/guide/migration).

## Verification record

- Fresh application and docs installs from their lockfiles succeeded.
- `npm audit`, `npm audit --omit=dev`, and `npm audit --prefix docs`: zero reported vulnerabilities.
- All 40 geometry/export/cache tests passed with Vitest 4.1.11.
- Application and documentation builds passed; the application bundle hashes remained unchanged.
- `npm run export:fit-test` generated the same three printable objects; the ZIP/XML regression checks their dimensions, topology, and mating.

The browser and container checks for this maintenance unit are recorded in its commit message. The original geometry checks are in the [mating-profile verification record](./fit-validation.md).

## Blocking security policy

The Security Scan workflow fails when pnpm audit or Grype reports **one or more high or critical vulnerabilities**. Lower-severity findings remain visible without failing those scanners. Scanner execution errors also fail the job; missing reports are not treated as evidence of a clean scan.

| Check | Failure threshold and scope |
|---|---|
| pnpm audit | High or critical in either dependency tree, including development dependencies. Both use `pnpm install --frozen-lockfile --ignore-scripts` before `pnpm audit --audit-level=high`. |
| Grype | High or critical, including findings without an available fix. Scans the repository plus the build and runtime images of both services. |
| Hadolint | Error or warning in both service Dockerfiles. These are lint levels, not CVSS high/critical classifications. Info/style findings remain advisory. |

Independent jobs continue collecting findings after another job fails. Hadolint and Grype still upload a valid SARIF report after failure; missing, empty or malformed reports fail validation and are not uploaded; uploading the report does not turn the failed job green. No severity overrides, advisory dismissals, or new exclusions are added.

`pnpm test -- scripts/security-policy.test.mjs` checks the configured thresholds, both dependency roots, failure propagation, SARIF upload conditions, patched Node pins, and image-scan coverage. It is a static policy regression test, not a YAML validator or an end-to-end GitHub runner test.

Local verification on 2026-09-12:

- `npm test`: 45 tests passed; the focused policy and 3MF command (`npm test -- scripts/security-policy.test.mjs src/gridfinity/export3mf.test.ts`) passed all 6 tests.
- `npm audit --audit-level=high` and `npm audit --prefix docs --audit-level=high`: zero reported vulnerabilities, exit 0.
- `npm run build` and `npm run build --prefix docs`: passed. PyYAML parsed the workflow and verified its two-directory matrix and triggers.
- Hadolint 2.14.0, matching the pinned action, ran with `--failure-threshold warning --format json`: the root Dockerfile returned `[]` and exit 0. Harmless stdin-only fixtures with a `RUN cd /tmp` warning and an incomplete `COPY` error each returned exit 1. No fixture image was built or executed.
- These local checks preceded the first GitHub run of the new policy. Grype's high/critical failure path was checked against the pinned action's implementation and workflow settings, not exercised with a vulnerable fixture. Check GitHub Actions for the result on the published commit.

This policy does **not** add automatic deployment or change repository branch protection. A failed workflow is not itself a guarantee that GitHub prevents a merge: requiring the security checks on protected branches is a separate repository setting.

Rollback this policy by reverting `.github/workflows/security.yml`, `scripts/security-policy.test.mjs`, and this section together. Dependency versions, geometry, and exported files are unchanged; rollback restores the previous non-blocking scanner behavior.

## Remaining non-audit warnings

- The application bundle remains about 859KB before compression. This is a performance warning, not a vulnerability; no warning threshold was raised.
- Manifold's Node-only `module` import is externalized in the browser build. Browser WASM initialization and 3MF generation were checked; the warning was not suppressed.
- Transitive `glob` and `source-map` releases emit deprecation notices. They do not currently produce audit findings in the locked tree; replacing their parent tooling is a separate compatibility change.
- npm may report install-script policy notices for dependencies. No global script policy was changed to hide them.

## Rollback boundary

Revert this unit's Vitest range in `package.json`, `package-lock.json`, `docs/package.json`, `docs/package-lock.json`, `docs/Dockerfile`, and this record together. Keep the existing fit-test npm script and all geometry/UI changes. That restores the previous dependency behavior but also restores the reported advisories; it is an emergency rollback, not the preferred steady state.
