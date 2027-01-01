# TALKEN Roadmap

TALKEN is a minimal, thoughtfully designed Linux-based smartphone project for everyday users and technical users. It aims to combine a simple and coherent phone experience with responsiveness, efficient resource use, privacy, and meaningful owner control.

This roadmap is the **single project-level plan**. It describes the order of work and the outcome of each stage. It is intentionally short: details belong in the code, experiments, or the small set of documents in [SPEC/](SPEC/README.md) only when they are needed.

## Project rules

- Build a working system before expanding its architecture.
- Prefer the simplest solution that meets the current need.
- Measure performance, memory use, battery use, and reliability instead of guessing.
- Keep hardware and software choices open until a real test supports them.
- Do not create a new document, process, service, abstraction, or tracking issue unless it solves an immediate problem.
- Record important decisions briefly in the relevant SPEC document or next to the implementation.
- A stage is complete when its stated result works and can be demonstrated. A green CI status is useful, but is not a substitute for a finished result.

## Stages

### 1. Product and scope — COMPLETE

**Goal:** Agree on what the first useful TALKEN device must do.

Decisions:
- Target both everyday users and technical users/developers.
- Keep the default experience simple and balanced, with useful customization and advanced control available without burdening ordinary use.
- Follow an open-first software approach: prefer open-source software and open interfaces, while allowing proprietary components when genuinely needed for practical hardware or product support.
- Adopt a Phone First direction: the intended first useful release is a smartphone with network connectivity and cellular calling/messaging, subject to platform and regional feasibility.
- Keep exact hardware, price, dimensions, resource capacities, battery targets, launch region, and application compatibility strategy open until supported by evidence.

**Result:** The product direction and first-version scope are recorded in [SPEC/product.md](SPEC/product.md).

### 2. Software prototype

**Goal:** Prove the software foundation while keeping the final phone requirements in view.

Work:
- Establish a reproducible Linux-based development image; use Yocto/OpenEmbedded as the current build direction.
- Boot it in QEMU or an equivalent virtual target.
- Bring up the minimum graphical session and TALKEN shell.
- Add a basic Settings surface and persist one real preference across restart.
- Keep the process and service architecture small. Add a separate service only when a clear boundary requires it.
- Preserve a path toward the Phone First requirements; do not treat QEMU as proof of cellular or other hardware-dependent functionality.

**Result:** A reproducible bootable image, usable graphical shell, basic Settings UI, and a preference that survives restart.

### 3. Hardware platform

**Goal:** Choose a development platform based on evidence, not speculation.

Work:
- Compare a small number of Linux-capable application processors or development boards.
- Check kernel/BSP quality, documentation, storage, display, touch, audio, power management, and modem options.
- Test the most important hardware paths on real equipment.
- Choose the first target platform only when it can support the intended phone prototype.

**Result:** A justified development-hardware choice and a working bring-up path.

### 4. Core phone system

**Goal:** Turn the software prototype into a usable phone foundation.

Work:
- Integrate display, touch, audio, Wi-Fi, Bluetooth, storage, and power management.
- Bring up cellular connectivity and basic calling/messaging where supported by the chosen modem, carrier, and region.
- Implement only the system functions needed for the first-version use cases.
- Make boot, updates, data storage, and recovery dependable.

**Result:** The essential hardware and software paths work together on the selected platform.

### 5. User experience and daily-use features

**Goal:** Deliver a coherent, responsive smartphone experience.

Work:
- Refine the shell, navigation, Settings, notifications, lock screen, and essential system apps.
- Complete the selected communication and connectivity workflows.
- Make accessibility, localization, privacy, and safe failure behavior part of the implementation.
- Avoid adding features that do not support the agreed first-version scope.

**Result:** The main TALKEN workflows can be used repeatedly on the prototype.

### 6. Optimization and device integration

**Goal:** Make the system efficient and dependable on the actual device.

Work:
- Measure boot time, idle and active memory, CPU use, wakeups, power, and thermal behavior.
- Remove unnecessary background work and dependencies.
- Tune suspend/resume, responsiveness, and battery behavior using representative workloads.
- Validate updates, backup/recovery, data integrity, and security on the integrated device.

**Result:** A measured, stable engineering prototype with known limitations.

### 7. Release preparation

**Goal:** Prepare a version that can be reproduced, tested, and responsibly shared.

Work:
- Freeze the first-release feature scope.
- Verify installation, upgrade, recovery, privacy, and core phone workflows.
- Publish build instructions, known limitations, and the exact supported hardware revision.
- Resolve release-blocking defects; defer non-essential features.

**Result:** A reproducible TALKEN release for the stated hardware and use case.

## Current focus

**Stage 2 — Software prototype.** The first concrete target is a reproducible QEMU-bootable Linux image with a minimal graphical session, TALKEN shell, basic Settings, and one persisted preference. The prototype must keep the Phone First product direction in view, but hardware-dependent phone functionality will require real hardware validation.

## How progress is tracked

Update this file when a stage or its focus changes. Use commits and pull requests to review code changes. GitHub Issues are not the project roadmap or a mandatory task tracker; create one only when a specific piece of work genuinely needs separate discussion or ownership.
