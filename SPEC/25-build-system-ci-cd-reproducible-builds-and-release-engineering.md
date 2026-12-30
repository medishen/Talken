# 25 — Build System, CI/CD, Reproducible Builds and Release Engineering

> **Status:** Draft
> **Architecture decision:** ADR-0022 — PROPOSED
> **Scope:** Product build inputs, Yocto build environment, CI/CD, testing, reproducibility, software supply-chain evidence, signing and release promotion
> **Implementation maturity:** Architecture and requirements documented. The repository currently contains specifications and GitHub issue templates; no TALKEN Yocto layers, product build scripts, executable tests or GitHub Actions build workflows have been established. No product image or release pipeline has been built or validated.

## 1. Purpose

This document defines how TALKEN software is to be built, tested, verified, signed, archived and released over the product lifetime.

It extends the accepted Yocto/OpenEmbedded product build baseline and composes the security, update/recovery, trusted-key, application-runtime and device-lifecycle architectures. Its purpose is not merely to make CI green: a production release must be traceable to exact source inputs, reproducibly buildable, tested against explicit requirements, accompanied by machine-readable supply-chain evidence, and signed by an independently controlled production authority.

TALKEN is a hardware-dependent embedded product. A successful host build or emulator boot is useful evidence, but it does not prove that the selected board, boot chain, modem, RF, battery, display, audio path, thermal design or suspend behavior works. Hardware-specific evidence remains a separate release requirement.

## 2. Scope and inherited decisions

### 2.1 Inherited baseline

This architecture preserves:

- Yocto Project / OpenEmbedded as the product image build system (ADR-0002 and SPEC/05).
- A maintained Linux LTS strategy with minimal, reviewed vendor divergence.
- A project-owned distribution, product image and hardware-specific machine/BSP layers.
- Signed production boot and update artifacts, RAUC as the preferred A/B update framework, and authenticated recovery.
- SBOM generation and vulnerability review for every production release (ADR-0004 and SPEC/07).
- A separated production signing authority and device-specific provisioning; production private keys must not be stored in source control or ordinary build artifacts.
- Explicit development, factory, recovery and production security policies.
- Reproducible release builds as an existing software requirement (SW-018).
- Hardware/software claims must be supported by evidence; QEMU or other simulation does not establish hardware behavior.

### 2.2 What this document does not select

The following remain OPEN until the product has a concrete implementation target:

- Yocto release series and exact BitBake/OpenEmbedded versions.
- Build configuration/manifest manager, container engine and immutable builder image.
- CI runner provider, worker sizing, self-hosted versus managed execution and artifact storage provider.
- Exact machine/BSP layer topology and hardware matrix.
- SBOM format final selection and vulnerability scanner/tooling.
- Provenance service and target SLSA assurance level.
- Release registry, update hosting, staged rollout and telemetry provider.
- Exact HSM, PKCS#11 provider, signing ceremony, production certificate hierarchy and key-rotation mechanism.
- Build support lifetime and archive-retention durations.

No new hardware, kernel or user-space component is selected here.

## 3. Current repository maturity and implementation boundary

At the time this stage is documented, the Talken repository is a specification repository. Its root contains the project README, SPEC documentation and basic GitHub metadata. The .github directory contains issue templates and a pull-request template; there is no .github/workflows directory. The repository does not yet contain a TALKEN Yocto distribution/BSP layer, BitBake recipes, a machine configuration, an image recipe, a build manifest, an SDK build, an executable test suite or product release artifacts.

Therefore:

1. This stage defines the product build/release architecture and the implementation backlog.
2. It MUST NOT add a workflow that pretends to build a product image before a real build target and pinned layer set exist.
3. Documentation-only checks for this specification repository MAY be introduced separately, but they are not the product firmware CI pipeline.
4. No build, test, reproducibility, signature, SBOM or hardware-validation result may be claimed until the corresponding process exists and evidence is retained.

The first implementation milestone is to establish a minimal buildable Yocto project skeleton with exact layer revisions and a small development image before building a large phone image.

## 4. Architectural principles

1. **Inputs before automation:** CI must run a documented build procedure, not invent one through hidden runner state.
2. **Closed input set:** every source, layer, patch, configuration, toolchain and external artifact that can affect an output must be versioned or content-addressed.
3. **Host independence:** build output must not depend on undeclared host tools, environment variables, local paths, wall-clock time or network state.
4. **Source availability:** external source inputs must be mirrored or archived where licensing permits, so a future security rebuild does not depend on an upstream server remaining online.
5. **Separation of trust:** untrusted pull-request code, ordinary CI, release builds, production signing and device provisioning are distinct trust domains.
6. **Evidence is an artifact:** tests, SBOM, license manifest, vulnerability review, provenance and release metadata are retained and linked to exact output digests.
7. **Reproducibility is measured:** the term reproducible MUST be reserved for outputs compared under independent build conditions, not inferred from a successful second invocation using the same cache.
8. **No secret-bearing build:** normal compilation and tests do not require production private signing keys.
9. **Promotion, not mutation:** a release candidate is promoted only after required gates; the bytes being promoted are immutable.
10. **Hardware truth:** host and QEMU results are labeled separately from real hardware evidence.

## 5. Product build architecture

### 5.1 Yocto/OpenEmbedded build layers

The product build is expected to contain these logical layers:

| Layer | Responsibility | Status |
|---|---|---|
| Upstream OpenEmbedded/Yocto metadata | Core classes, recipes, BitBake and distribution mechanisms | Baseline selected; versions OPEN |
| BSP/machine layer | SoC, board, bootloader, kernel, device tree, firmware and hardware features | Hardware-dependent; not created |
| TALKEN distribution layer | Distro policy, package configuration, security defaults, system integration | Required; not created |
| TALKEN product/image layer | Product image recipes, packages, feature composition and image policy | Required; not created |
| Optional integration layers | RAUC, Flatpak, Qt, multimedia, connectivity and other upstream integrations | Each layer must be assessed and pinned |
| Vendor layers | Necessary vendor drivers, firmware and proprietary components | Conditional; minimized and reviewed |

The final layer split is not a requirement to create a large number of repositories. Layers SHOULD be separated by ownership, release cadence, trust boundary and reuse value. A single repository MAY initially host multiple TALKEN layers if that keeps the project simpler and easier to maintain.

Each layer MUST have a documented owner, upstream/source location, exact revision, license, supported Yocto release, patch inventory and maintenance status. Unmaintained or abandoned integration layers MUST NOT be accepted solely because they once worked on an older Yocto release.

### 5.2 Locked build input manifest

Every build MUST consume an explicit, reviewable manifest containing at least:

- Repository URL and immutable commit for every layer and project source.
- Exact release/tag/commit for BitBake, OpenEmbedded core and all external layers.
- Submodule or nested-repository commit identities, where used.
- Kernel, bootloader, firmware and vendor source revisions.
- Patch series and their ordering.
- Distro, machine, image, package and feature configuration.
- Kernel configuration, device-tree and firmware configuration inputs.
- Build orchestration and container/build-environment identity.
- Required host tools and their exact versions.
- External binary blobs and their checksums, license, source provenance and redistributability status.
- Build-time environment variables that legitimately affect output.
- Source archive checksums and mirrors.

Moving branch names such as main, master or a floating release branch MUST NOT be the sole identity for a production input. A release manifest must resolve every such upstream reference to a specific immutable commit or content digest.

A configuration-only change that modifies machine features, distro policy, kernel config, package selection or security hardening is a build input and must produce a reviewable diff.

### 5.3 Build environment

The build environment SHOULD be defined by an immutable, versioned environment description. A container image pinned by digest is a preferred candidate because it can make host dependencies and tool versions explicit; the container engine, image distribution and execution provider remain OPEN.

At minimum, the environment description must record:

- Host OS family/version and architecture.
- BitBake and Python versions.
- Required compiler, linker, make, patch, compression and packaging utilities.
- Locale, timezone, umask and relevant environment settings.
- Container or VM image digest, where used.
- Filesystem/path assumptions and resource requirements.
- Build orchestration version and exact configuration.

A developer workstation may use a documented convenience wrapper, but release output MUST NOT depend on undeclared workstation state. The same build definition must be usable by local developers, CI and a controlled release builder.

### 5.4 Source mirrors and network policy

Yocto source retrieval is allowed only through the defined fetch process and approved upstream/mirror locations.

- Every fetched source must be pinned and checksum-verified.
- A TALKEN-controlled source mirror SHOULD retain source archives and Git mirror objects needed for supported releases, subject to license and redistribution obligations.
- Release and reproducibility jobs SHOULD be able to run without live access to arbitrary upstream hosts after the approved inputs have been mirrored.
- The build task phase MUST NOT perform undeclared network downloads.
- Recipes MUST declare dependencies and source locations; arbitrary curl/wget calls inside build tasks are prohibited unless a documented, reviewed exception exists.
- Failed or unavailable upstream source retrieval must fail explicitly; the build must not silently substitute a newer version.
- Vendor firmware and proprietary source exceptions must carry origin, hash, license/access restrictions and maintenance contact metadata.

The exact mirror service and retention policy remain OPEN.

### 5.5 Shared-state cache and trust

Yocto shared-state (sstate) and download caches are performance mechanisms, not independent evidence that a release is reproducible or trustworthy.

- Cache namespaces MUST be separated by trust domain: untrusted pull-request jobs, trusted branch builds, release candidates and production release builders.
- Untrusted jobs MUST NOT populate caches later consumed as trusted release inputs without validation and explicit policy.
- Cache keys must include the complete effective build input identity.
- Cache deletion or loss MUST affect performance, not correctness.
- The release process MUST be able to perform a clean or independently rebuilt verification with no shared-state reuse.
- A cache hit MUST NOT replace source revision, checksum, provenance or output verification.
- Persistent cache contents MUST be treated as untrusted until their provenance and integrity policy is demonstrated.

The architecture does not require disabling sstate for every ordinary CI run. It requires a separate reproducibility check that proves output equivalence independently of a common cache.

## 6. Build profiles and artifact classes

### 6.1 Build profiles

The build system MUST distinguish at least:

| Profile | Purpose | Security and distribution posture |
|---|---|---|
| Developer | Fast local iteration, instrumentation, debug packages | Convenient; never production trusted |
| CI/test | Automated compile, static, unit, integration and emulator tests | Disposable; no production signing authority |
| Factory | Controlled provisioning and manufacturing test support | Separate authorization and credentials; not a normal retail image |
| Recovery | Minimal authenticated repair/update environment | Authenticated and minimized; no owner-data bypass |
| Production | User device image and approved firmware/update bundles | Locked-down security policy, signed artifacts, release evidence |

A profile difference must be explicit and auditable. A production artifact MUST NOT be created by merely relabeling a development image. Debug options, test credentials, permissive SELinux policy, shells and developer services must be absent or constrained according to the profile contract.

### 6.2 Build outputs

Depending on the target machine and product milestone, outputs may include:

- Boot firmware, bootloader, kernel, device tree and required firmware.
- Root filesystem and application/runtime images.
- Recovery image.
- RAUC-compatible update payload and bundle.
- SDK, cross-toolchain and sysroot.
- Package feeds or package archives, where used.
- Image and partition manifests.
- Test reports, build logs and hardware validation reports.
- SBOM, license manifests, vulnerability/VEX records and build provenance.
- Release manifest and cryptographic digests.

Each output MUST identify its product profile, target machine/hardware compatibility, source manifest, build identity and content digest. An SDK and a device image are separate deliverables and require separate SBOM/license information.

## 7. CI/CD topology

### 7.1 Logical pipeline

The pipeline SHOULD be organized as these trust-separated stages:

1. **Change validation:** formatting, metadata checks, static analysis, policy checks and fast unit tests.
2. **Build validation:** build affected components/images from pinned inputs and generate unsigned candidate artifacts.
3. **Integration validation:** boot, service, package, update and emulator tests, where supported.
4. **Hardware validation:** board-specific tests and measurements on controlled hardware; not inferred from emulator results.
5. **Supply-chain evidence:** SBOM, license manifest, vulnerability results, provenance and digest manifest.
6. **Reproducibility validation:** rebuild the same inputs independently and compare defined outputs.
7. **Release authorization:** human/role approval, release manifest review and security gate evaluation.
8. **Production signing:** an isolated signing authority creates production-signed update artifacts.
9. **Promotion and publication:** verify signature and metadata, then publish the exact immutable artifacts to the approved channel.

No stage may silently skip a required predecessor. A failed gate must block promotion, with any exception recorded, scoped, approved and time-bounded.

### 7.2 Pull-request checks

Pull requests SHOULD run inexpensive checks early:

- Documentation and machine-readable metadata lint.
- Yocto layer/configuration parsing and recipe style/QA checks once layers exist.
- Shell/Python/YAML static checks for build tooling.
- License declaration and patch-signature checks.
- Unit tests for portable code.
- Service API XML validation and compatibility checks.
- Image build or affected recipe build when the runner capacity permits.
- QEMU smoke tests for supported machine configurations.
- Security policy checks, secret scanning and dependency/action review.

A pull-request pass means the tested change passed the listed checks; it does not mean a production image is safe, fully reproducible or hardware-validated.

### 7.3 Main-branch and scheduled validation

After merge, trusted CI SHOULD repeat required checks against the exact merged commit and record a new build identity. Nightly or scheduled jobs SHOULD cover longer builds, full image matrices, vulnerability database refresh, clean-build comparisons, cache-integrity checks and test suites too expensive for every pull request.

A scheduled result must identify the exact source commit and data-set/version used by the scan. A newer vulnerability database can change scan results without any source change; this must be recorded rather than misrepresented as a changed binary.

### 7.4 Release pipeline

A production release MUST be built from an immutable source commit and an immutable resolved layer manifest. Release preparation must not fetch floating source revisions or modify source code during signing.

Before signing, the release candidate must pass:

- Build completion with archived logs and input manifest.
- Required unit, integration, emulator and hardware-specific tests.
- Image/package configuration validation for the intended hardware profile.
- SBOM and license-manifest generation.
- Vulnerability review and security exception review.
- Reproducibility checks according to the release policy.
- Provenance generation and independent verification.
- Update compatibility and recovery checks.
- Version, hardware compatibility and release-note review.

The signed release is a promotion of the approved immutable candidate, not an arbitrary rebuild performed after approval. If any build input or payload byte changes, the candidate identity and required validation must be regenerated.

## 8. GitHub Actions and workflow security

GitHub Actions is a candidate orchestration/control plane because the project is hosted on GitHub. It is not automatically the correct environment for the full Yocto build workload. Worker type, capacity, storage and isolation remain OPEN.

When workflows are introduced:

- Workflow files MUST be version-controlled and reviewed as security-sensitive code.
- Untrusted pull-request workflows MUST have read-only repository permissions and MUST NOT access secrets, production environments, deployment tokens or signing services.
- Avoid privileged pull-request triggers that execute untrusted contribution code with access to trusted credentials.
- Default GITHUB_TOKEN permissions SHOULD be read-only; each job receives only the permissions it needs.
- Third-party Actions and reusable workflows SHOULD be locked with a supported dependency lockfile; otherwise pin them to verified full-length commit SHAs and review their source.
- Build containers and external tools MUST be pinned by immutable digest/version, not mutable latest tags.
- Release environments require protected approvals and independent authorization.
- OIDC short-lived identity MAY be used to authenticate to a supported artifact/provenance service; it MUST NOT be treated as permission to expose the production firmware signing key to arbitrary build steps.
- Workflow and build-script changes SHOULD require designated code-owner review.
- Workflow logs and artifacts MUST be checked for secrets, credentials, personal data and proprietary source leakage.

### 8.1 Build worker isolation

Yocto builds execute compilers, scripts and recipe tasks from a large source supply chain. A build worker must be treated as a security boundary.

- Workers processing untrusted pull requests SHOULD be disposable and isolated from production, factory and device-provisioning networks.
- A public-PR worker MUST NOT share a writable filesystem, privileged Docker socket, credential agent, home directory or persistent cache with a production signer.
- Trusted and untrusted jobs MUST NOT share credentials or mutable caches.
- High-risk build steps SHOULD run with minimal OS privileges, constrained network access and bounded resource quotas.
- Release builders SHOULD be ephemeral or cleanly reimaged between trust domains.
- Runner images and their maintenance/patch policy must be versioned.
- No production private key may be mounted into a general-purpose CI build worker.

The final runner provider and isolation implementation remain OPEN until the actual Yocto project and resource requirements exist.

## 9. Automated testing and evidence levels

### 9.1 Test layers

| Test layer | Typical scope | Evidence limit |
|---|---|---|
| Static and metadata | Recipe parsing, format, license declarations, policy lint | Does not prove runtime behavior |
| Unit | Portable libraries, parsers, state machines, pure service logic | Does not prove full service integration |
| Integration | D-Bus APIs, service startup/restart, portals, package integration | Depends on test environment realism |
| Image/boot | Image composition, boot under supported emulator, startup targets | Does not prove physical board support |
| Update/recovery | RAUC bundle verification, install-state transitions, failure/rollback paths | Hardware bootloader behavior still needs board testing |
| Hardware-in-the-loop | Real board, radios, sensors, power, thermal, suspend, display/audio paths | Valid only for tested hardware/software revisions |
| Production qualification | Security, regulatory, operator, manufacturing and lifecycle tests | Must use approved product/market test evidence |

### 9.2 Requirement traceability

Every release-gating test MUST map to one or more stable requirements or a documented release policy. Test results must include:

- Test identifier and version.
- Exact source commit, layer manifest, build configuration and artifact digest.
- Target machine/board revision and firmware version where applicable.
- Runner/test environment identity.
- Pass/fail/blocked/skipped status and reason.
- Logs and measurements with secrets and personal data removed.
- Known limitations and whether the result is emulator-only or hardware-backed.

A skipped test is not a pass. A test unavailable due to missing hardware must remain visibly blocked or deferred, not silently counted as verified.

### 9.3 Test quality and flakiness

Flaky tests MUST be tracked and fixed. Retries may help diagnose transient infrastructure faults but MUST NOT convert an unexplained failure into a pass. A test may be quarantined only with an owner, issue, explicit risk classification and expiry/review condition.

## 10. Reproducible-build policy

### 10.1 Definition

For TALKEN, a build is reproducible when the same fully specified and available inputs produce the same defined output bytes under independent, documented build environments, except for explicitly excluded artifacts whose format or signature process is demonstrated to be non-deterministic.

A successful rebuild using the same worker, writable build directory and shared-state cache is not sufficient evidence.

The Yocto Project documents reproducibility across build time, filesystem path and host environment, and recommends addressing it before production images are finalized. TALKEN adopts that as the target definition, not as a claim that every future vendor recipe is automatically reproducible.

### 10.2 Controls

- Pin all source revisions, layers, patches, configuration and host tools.
- Control timestamps using reproducible-build mechanisms such as SOURCE_DATE_EPOCH where supported.
- Normalize build paths and debug paths; avoid embedding workstation paths.
- Control locale, timezone, file ordering, umask and archive metadata where relevant.
- Declare recipe dependencies and PACKAGECONFIG options; do not rely on host autodetection.
- Use recipe-specific sysroots and restrict unneeded host tools through the Yocto host-tools policy.
- Review compiler debug/path prefix mapping and other Yocto reproducibility mechanisms, rather than assuming that a deterministic sstate hash alone proves binary reproducibility.
- Remove undeclared network access during build tasks.
- Track and fix timestamps, random seeds, filesystem ordering, generated IDs and other nondeterministic inputs.
- Keep generated build metadata separate from target payload when it is expected to vary per run.
- Record exceptions with exact path/artifact, reason, risk and remediation owner.

### 10.3 Verification method

For a release qualification comparison:

1. Resolve one immutable build manifest and input configuration.
2. Build in at least two independent clean workspaces; preferably separate workers with distinct filesystem paths.
3. Do not reuse the same writable build directory or a shared sstate result as the only common source of output.
4. Compare the defined output payloads by cryptographic digest and, where needed, by structured unpacked content.
5. Produce a machine-readable diff report for any mismatch.
6. Identify and fix nondeterministic inputs, or document a narrow, justified exception.
7. Repeat after any relevant change to recipe, layer, toolchain, build environment or exception handling.

The comparison target must be explicit. Root filesystem, kernel, bootloader, SDK and unsigned RAUC payloads may have different reproducibility status. Signed RAUC bundle byte identity is required only if the exact bundle-generation and signature format has been shown to be deterministic. Otherwise compare the unsigned payload and manifest, verify the signature cryptographically, and record the reason the envelope bytes are excluded.

The release must not be labeled fully reproducible if critical target payloads are not compared or unexplained differences remain.

## 11. Software supply-chain inventory and SBOM

### 11.1 SBOM scope

A production release MUST contain an SBOM tied to the exact released artifacts. The inventory SHOULD cover:

- Target image packages and their direct/transitive dependencies.
- SDK and development toolchain deliverables.
- Flatpak runtime and TALKEN application packages when distributed by TALKEN.
- Kernel, bootloader, firmware and vendor components, including non-package blobs to the extent their metadata is available.
- Build tools and build dependencies relevant to provenance and vulnerability assessment.
- Build-time and runtime component relationships where the selected format/tool supports them.

SBOMs must be generated from the actual resolved build output, not reconstructed from a hand-maintained product list.

### 11.2 Format and generation

SPDX is the preferred format to evaluate first because OpenEmbedded provides a create-spdx mechanism that can produce image-level and recipe-level SPDX JSON. This output is not generated by default: the selected build configuration must explicitly enable the create-spdx class and verify the resulting top-level image SBOM, recipe-level index and supporting data. CycloneDX MAY be evaluated for downstream consumers or tooling interoperability. The final required format, version and exchange policy remain OPEN and are tracked in Issue #32.

The SBOM must record component identity, version, supplier/origin where known, license, source, relationships and checksums to the extent the tooling supports them. Unidentified or incompletely described firmware must be explicitly listed as unknown rather than omitted.

### 11.3 License and source compliance

Every recipe/component must have a reviewed license declaration and appropriate source/license metadata. The release process MUST retain the generated license manifest and required license texts/notices and MUST identify source-distribution obligations for components whose licenses require them.

The project MUST NOT claim that an SBOM by itself proves license compliance. Legal interpretation and distribution obligations require review; the build process supplies accurate component and license evidence.

## 12. Vulnerability management and VEX

Every release candidate MUST be checked against maintained vulnerability data sources and reviewed for:

- Affected component/version and exact package/image presence.
- Whether the vulnerable code/path is included and reachable in the TALKEN configuration.
- Whether the issue is relevant to the intended threat model and deployment context.
- Available upstream/vendor fixes, backports and patch provenance.
- Exploitability, severity, exposure and mitigation.
- Vendor components for which TALKEN cannot independently produce a fix.
- Required update, advisory, workaround or documented exception.

Automated scanner output is triage input, not a complete security decision. False positives, backported fixes and unreachable code require evidence. A VEX statement MAY document a not-affected or affected-with-remediation conclusion if the selected format and process support it.

Critical unresolved vulnerabilities or missing evidence MUST block production release unless an explicitly authorized, time-bounded exception is recorded with mitigation and owner. Security response targets and disclosure policy remain with Issue #32.

## 13. Build provenance and attestations

### 13.1 Provenance record

For each release artifact, TALKEN SHOULD generate a cryptographically verifiable provenance statement using an established attestation format such as SLSA build provenance v1 in the in-toto attestation model.

The statement should identify:

- Artifact subject and content digest.
- Source repository and immutable commit.
- Full resolved layer/recipe/input manifest.
- Build definition/workflow identity and version.
- Builder identity, execution environment and relevant toolchain versions.
- Build parameters and resolved external dependencies.
- Build invocation identity/time and result.
- Relevant test/validation evidence references.
- Links or digests for SBOM, license and vulnerability evidence.

The format and claims must accurately describe what the builder can prove. Do not invent trusted fields from unverified workflow input.

### 13.2 Verification

Provenance is useful only when consumers or the release gate verify it against explicit policy.

Verification must confirm the expected repository, source commit, builder identity, build definition, approved workflow, expected build parameters and artifact digest. An attestation generated by an untrusted workflow is not accepted as production provenance.

### 13.3 Separation of guarantees

Three different controls MUST remain distinct:

1. **Build provenance/attestation:** records where, how and from which inputs an artifact was built.
2. **Reproducibility evidence:** demonstrates independent builds produce the expected identical output.
3. **Device update signature:** authorizes a device to accept an update under the production trust policy.

An artifact attestation does not prove that the software is secure, reproducible or permitted by the device boot/update trust store. A RAUC bundle signature does not prove that its build inputs were safe. Each guarantee requires its own verification.

TALKEN MUST NOT claim a SLSA level or equivalent assurance level until every required control for that level is implemented and independently assessed.

## 14. Production signing architecture

### 14.1 Separate build from signing

Ordinary CI and pull-request builds MUST produce unsigned development/test artifacts. Production signing is a separate, controlled operation after release gates and approval.

Production release signing MUST NOT occur in:
- A developer workstation build.
- A public pull-request workflow.
- A general-purpose persistent CI worker.
- A container that also executes untrusted recipe or contributor code.
- An ordinary artifact build step with broadly available environment credentials.

### 14.2 Key custody

Production release private keys MUST be held by a protected signing service, HSM or equivalent controlled key facility once the production trust design is established. RAUC supports certificate/key inputs through PKCS#11 URIs, which is a candidate integration path for non-exportable signing keys.

The exact HSM/provider, PKCS#11 implementation and signing ceremony remain OPEN. The minimum policy is:

- No production private signing key in Git, CI variables, downloadable build artifacts, developer workstations or target devices.
- Separate development, test, staging and production signing authorities.
- Role-limited signer access and explicit approval for production signing.
- Key usage restricted to the intended artifact class.
- Auditable signing requests and results without exposing secret material.
- Defined rotation, expiry, revocation, compromise response and recovery procedures.
- Independent signature verification after signing.
- No universal device, factory or service credential.

Device identity and production firmware-signing keys are different key classes and MUST remain separate.

### 14.3 RAUC bundle signing and verification

The signing workflow assembles the approved update payload and RAUC manifest, signs the resulting bundle with the production authority, and verifies the bundle against the intended production trust keyring.

The bundle manifest must define compatible device/hardware variants and included image components. Bundle metadata must be checked before promotion. Signature verification by the release pipeline and by the target device are both required; successful CI verification is not a substitute for device-side trust enforcement.

A signed bundle is immutable. Any change to its payload or manifest requires a new candidate identity, signature and release evidence.

## 15. Release identity, channels and promotion

### 15.1 Release identity

Each build and release MUST have distinct identifiers:

- Product release version.
- Source commit and resolved input-manifest digest.
- Unique build/run identifier.
- Target machine and hardware compatibility identifier.
- Image and component version set.
- Artifact digests.
- Release signing certificate/key identifier.
- Provenance and evidence references.

The exact public versioning convention remains OPEN. Product version strings, build IDs and hardware compatibility identifiers must not be conflated.

Security rollback protection must use the authenticated anti-rollback mechanism defined for the selected platform. A user-visible semantic version or Git tag alone is not a secure rollback counter.

### 15.2 Release stages

The release lifecycle SHOULD distinguish:

1. **Developer build:** local and disposable; never production trusted.
2. **CI artifact:** automated result used for development and tests.
3. **Release candidate:** immutable candidate with full test, SBOM, vulnerability and provenance evidence.
4. **Signed staging release:** production-signed bundle distributed only to controlled validation devices.
5. **Pilot release:** limited approved deployment after staging validation.
6. **General availability:** published for supported devices and regions after release approval.
7. **Emergency security release:** accelerated process with documented risk review, minimized scope and post-release audit.

Whether TALKEN offers all public channels, a hosted update service or owner-controlled sideloaded signed updates remains OPEN.

### 15.3 Promotion policy

Promotion MUST refer to the exact candidate digest. It MUST NOT silently rebuild, patch or modify a release after approval.

The release manifest must state:
- Supported machine/hardware revisions and incompatibilities.
- Bootloader, recovery, kernel, modem and firmware compatibility constraints.
- Required minimum updater/bootloader versions.
- User-data and configuration migration behavior.
- Rollback/anti-rollback implications.
- Known issues and release notes.
- Test and reproducibility status.
- SBOM, license, vulnerability and provenance references.
- Signature certificate/key identifier and signature verification result.
- Support/maintenance status.

A successful A/B rollback after a failed boot is not permission for an attacker to install an arbitrarily old vulnerable release. The product anti-rollback policy and RAUC slot fallback policy must be designed together for the selected boot chain.

## 16. Artifact storage, retention and rebuildability

Release inputs, source mirrors, build definitions, output artifacts and evidence must be retained for the supported maintenance lifetime.

- Release artifacts and manifests MUST be immutable after publication.
- Artifact digests MUST be recorded and checked on download, transfer and promotion.
- Store provenance, SBOM, license manifests, vulnerability decisions, test reports and signing verification results alongside the release record.
- Back up critical build metadata and source mirror state; test restoration.
- Retain enough source and toolchain information to reproduce or investigate a historical release, subject to license restrictions.
- Track upstream source disappearance, vendor end-of-life and access-controlled binary firmware dependencies.
- Build cache retention is an optimization; it is not the authoritative release archive.
- Retention duration, storage provider, geographic redundancy and disaster-recovery targets remain OPEN.

## 17. Repository, review and change governance

Once executable build infrastructure exists:

- Build definitions, Yocto layer configuration, CI workflow files, image manifests, keyring/certificate changes and release policy are security-sensitive changes.
- Such changes SHOULD have CODEOWNERS or an equivalent explicit reviewer policy.
- Production changes require review of their effect on security, license, SBOM, reproducibility, artifact size, power, boot time and update compatibility.
- Recipe changes must include reason, upstream status, patch provenance and license review.
- The project SHOULD maintain a build-input update cadence and a process for reviewing upstream layer/kernel/BSP releases.
- Emergency changes may use an expedited path only with recorded authorization and post-change review.
- Build and release scripts are production supply-chain code and require tests, versioning and review comparable to privileged system components.

## 18. Operational ownership and support

A release must have an identified owner for build inputs, build infrastructure, vulnerability triage, signing authorization, update compatibility and artifact retention.

At minimum, the process must answer:
- Who may change a source/layer pin?
- Who approves a security backport or vendor patch?
- Who may authorize a production signature?
- Who verifies the release evidence independently?
- Who can revoke a compromised signing authority?
- Who maintains old supported release branches?
- Who responds if an upstream source or vendor artifact becomes unavailable?
- How are reproducibility regressions, SBOM gaps and vulnerable components tracked?

Role separation is a policy goal; the project must not claim separation of duties if one account or one uncontrolled workflow can perform all privileged operations.

## 19. Requirements

### Build inputs and environment
- **BLD-001:** Every product build MUST use a complete, reviewable manifest of exact layer, source, patch, configuration and toolchain revisions.
- **BLD-002:** Production inputs MUST resolve to immutable commits or content digests; floating branch names alone are prohibited.
- **BLD-003:** External source archives and binary inputs MUST be checksum-verified and carry origin/license metadata.
- **BLD-004:** The build environment MUST declare its host/toolchain dependencies and immutable environment identity.
- **BLD-005:** Product images MUST be buildable without undeclared live network downloads during build tasks.
- **BLD-006:** Supported releases SHOULD have a controlled source mirror/archive sufficient for maintenance rebuilds, subject to licensing restrictions.
- **BLD-007:** Build caches MUST be partitioned by trust domain and MUST NOT be treated as reproducibility evidence.
- **BLD-008:** Developer, CI, factory, recovery and production build profiles MUST have explicit, auditable configuration differences.

### CI and testing
- **BLD-009:** Pull-request, trusted branch, scheduled and release workflows MUST have distinct triggers and permission policies.
- **BLD-010:** Untrusted contribution code MUST NOT access production secrets, factory credentials or signing services.
- **BLD-011:** CI credentials and GITHUB_TOKEN permissions MUST follow least privilege.
- **BLD-012:** Third-party Actions/workflows and build containers MUST be pinned to immutable identities or a verified dependency-lock mechanism.
- **BLD-013:** Build workers MUST be isolated across untrusted, trusted and production-signing trust domains.
- **BLD-014:** CI MUST publish test results with exact commit, input manifest, environment and artifact identity.
- **BLD-015:** Unit, integration, emulator, hardware-in-the-loop and production qualification results MUST be distinguished.
- **BLD-016:** Skipped, blocked or hardware-unavailable tests MUST NOT be reported as passed.
- **BLD-017:** Required failed gates MUST block release promotion unless a documented, approved and time-bounded exception exists.

### Reproducibility and evidence
- **BLD-018:** Release builds MUST control or record timestamps, paths, locale, timezone, environment and other known nondeterministic inputs.
- **BLD-019:** Reproducibility MUST be checked using independent clean workspaces and defined output digests, not only repeated cache-assisted builds.
- **BLD-020:** Reproducibility exceptions MUST identify the exact artifact, reason, evidence, risk and remediation owner.
- **BLD-021:** Release artifacts MUST include a machine-readable build manifest and cryptographic digest inventory.
- **BLD-022:** Every production image and SDK MUST have a generated SBOM tied to the exact output.
- **BLD-023:** Release evidence MUST include applicable license manifests/notices and source-distribution obligations.
- **BLD-024:** Production candidates MUST receive a recorded vulnerability review, including justified false-positive/backport decisions.
- **BLD-025:** Release artifacts SHOULD have verifiable provenance binding artifact digests to source, build definition, dependencies and builder identity.
- **BLD-026:** Provenance, reproducibility evidence and device update signatures MUST be verified as separate guarantees.

### Signing, release and lifecycle
- **BLD-027:** Production signing keys MUST remain outside source control, ordinary CI workers and downloadable build artifacts.
- **BLD-028:** Development, test, staging and production signing authorities MUST be separate.
- **BLD-029:** Production signing MUST require an authorized release candidate and explicit protected approval.
- **BLD-030:** Production RAUC bundles MUST be verified against the intended release trust keyring before publication.
- **BLD-031:** Published artifacts MUST be immutable and promotion MUST preserve the exact approved content digest.
- **BLD-032:** Each release MUST include a manifest of hardware compatibility, component versions, update constraints, tests and supply-chain evidence.
- **BLD-033:** Release archives MUST retain sufficient source/build/evidence data to support incident response and maintenance rebuilds.
- **BLD-034:** No TALKEN release may be described as reproducible, signed, hardware-validated or production-qualified without corresponding recorded evidence.

## 20. Validation plan

1. Build the first minimal TALKEN Yocto image from a clean clone using only the documented manifest.
2. Repeat that build on a second independent worker and different absolute filesystem path.
3. Disable live network access after source-mirror population and prove the build completes from approved inputs.
4. Remove or corrupt a mirrored source artifact and confirm checksum/availability errors fail closed.
5. Change one layer revision, patch or distro feature and verify the resolved manifest and provenance reflect it.
6. Populate an untrusted cache and verify it cannot influence a trusted release build without the designated validation policy.
7. Test pull-request workflow permissions with a fork/untrusted contribution; prove no production secrets, signer access or trusted cache write access exists.
8. Test action/container pin updates and ensure a workflow cannot silently consume a moved tag.
9. Test unit/integration/QEMU gates and confirm hardware-only tests remain visibly blocked until actual hardware is available.
10. Compare rootfs, kernel, bootloader, SDK and update payload outputs independently; produce useful diffs for any mismatch.
11. Generate SBOM and license manifest for a representative image and SDK; compare against the resolved package inventory.
12. Introduce a known test vulnerability in a non-production fixture and verify detection, triage, VEX/exception handling and release blocking.
13. Generate and verify provenance against the exact artifact digest, source commit, build environment and approved build workflow.
14. Attempt to sign from an ordinary build job and confirm access is denied.
15. Sign a candidate through the isolated signer, independently verify its RAUC bundle against the release keyring, and reject tampered payloads and manifests.
16. Modify one byte of a signed candidate and confirm signature/digest verification fails.
17. Test release-candidate promotion without rebuilding or mutating the artifact.
18. Restore archived source/build metadata and reproduce a historical build under the documented supported environment.
19. Verify recovery/update compatibility and rollback behavior on candidate hardware before production claims.
20. Retain all test procedures, tool versions, environment identities and output digests.

No test in this plan has been performed merely by approving this specification.

## 21. Open decisions

- Exact Yocto release series, layer manifest schema/tool and supported host platforms.
- Whether kas or another manifest/orchestration tool is adopted.
- Container image build/hosting, runtime and execution isolation.
- CI provider, GitHub Actions plan constraints, worker provider and build capacity.
- Source mirror and immutable artifact/archive provider.
- Cache topology, trust, eviction and backup policy.
- SBOM required format/version and SPDX/CycloneDX interoperability profile.
- Vulnerability sources, scanner, VEX format, severity policy and response time targets.
- Provenance service, in-toto/SLSA implementation and target assurance level.
- Reproducibility scope per artifact class and permitted deterministic-signature exceptions.
- HSM/PKCS#11 provider, signer isolation and production approval ceremony.
- Release versioning, channels, deployment/rollout provider and update telemetry.
- Supported maintenance lifetime and historical source/toolchain archive obligations.

## 22. Related specifications and decisions

- [05 — Software Architecture](05-software-architecture.md)
- [07 — Security Architecture](07-security-architecture.md)
- [08 — Data and Identity Architecture](08-data-and-identity-architecture.md)
- [19 — Trusted Hardware and Key Management Architecture](19-trusted-hardware-and-key-management-architecture.md)
- [24 — Device Setup, Provisioning and Lifecycle](24-device-setup-provisioning-and-lifecycle.md)
- [ADR-0002 — Linux-Based Embedded Software Platform](decisions/ADR-0002-linux-platform.md)
- [ADR-0004 — Defense-in-Depth Security Baseline](decisions/ADR-0004-security-baseline.md)
- [ADR-0016 — Hardware-Rooted Trust and Brokered Key Management](decisions/ADR-0016-trusted-hardware-and-key-management.md)
- [ADR-0021 — Device Setup, Provisioning and Lifecycle](decisions/ADR-0021-device-setup-provisioning-and-lifecycle.md)
- [ADR-0022 — Build System, CI/CD and Release Engineering](decisions/ADR-0022-build-and-release-engineering.md)
- [Issue #23 — End-to-end Linux software prototype](https://github.com/medishen/Talken/issues/23)
- [Issue #32 — SBOM, vulnerability triage and security maintenance](https://github.com/medishen/Talken/issues/32)
- [Issue #34 — Security verification and release gates](https://github.com/medishen/Talken/issues/34)
- [Issue #44 — org.talken.Platform runtime and SDK](https://github.com/medishen/Talken/issues/44)
- [Issue #139 — Pin Yocto build inputs and establish source mirrors](https://github.com/medishen/Talken/issues/139)
- [Issue #140 — CI workflows and isolated build workers](https://github.com/medishen/Talken/issues/140)
- [Issue #141 — Independent reproducible-build qualification](https://github.com/medishen/Talken/issues/141)
- [Issue #142 — Isolated production signing and release promotion](https://github.com/medishen/Talken/issues/142)

## 23. External technical references

- [Yocto Project — Reproducible Builds](https://docs.yoctoproject.org/current/test-manual/reproducible-builds.html)
- [Yocto Project — Creating a Software Bill of Materials](https://docs.yoctoproject.org/dev/dev-manual/sbom.html)
- [GitHub Actions — Secure Use Reference](https://docs.github.com/en/actions/reference/security/secure-use)
- [GitHub Actions — Artifact Attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations)
- [SLSA — Build Provenance](https://slsa.dev/spec/v1.1/build-provenance)
- [RAUC — Using and Signing Bundles](https://rauc.readthedocs.io/en/latest/using.html)
- [RAUC — Basics](https://rauc.readthedocs.io/en/latest/basic.html)


## 24. Test execution and release evidence integration (Stage 26)

Stage 25 defines how CI builds, stores, signs and promotes artifacts. Stage 26 defines the test portfolio and evidence required by those workflows.

Build outputs SHOULD be tested through the appropriate stages: unit/component and metadata checks, Yocto package/image tests, kernel tests, QEMU integration, subsystem HIL and production qualification. Each result must identify the source commit, locked build manifest, artifact digest, target/board and execution environment. Missing or blocked hardware tests remain visible and cannot be reported as passed.

Release promotion requires the test matrix and accepted exceptions for the exact release candidate. Emulator and host-test passes do not replace physical radio, power, thermal, acoustics, battery safety, recovery or regulatory qualification. See [26 — Testing Strategy, Quality Assurance and Verification Engineering](26-testing-strategy-quality-assurance-and-verification-engineering.md), ADR-0023 (PROPOSED), and TST-001..TST-040.


## 25. Observability artifacts and release diagnostics (Stage 27)

Release engineering must archive the exact unstripped symbols/debug files, build IDs and image manifests needed to interpret production crash stack offsets. Symbol archives are restricted engineering artifacts and are mapped to the immutable source/build manifest and artifact digests.

The release process must also retain diagnostic schema versions, crash-handler configuration, relevant kernel/systemd versions and test results. Device bundles reference exact build/image/firmware identity without embedding release secrets. Diagnostic bundle schemas and tools must remain compatible with supported releases or report the incompatibility explicitly.

See [27 — Observability, Diagnostics, Logging and Crash Reporting](27-observability-diagnostics-logging-and-crash-reporting.md), ADR-0024 (PROPOSED), OBS-028..OBS-037 and Stage 25 release evidence requirements.
